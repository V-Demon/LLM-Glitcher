#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GLITCHER_VIRUS v6 : écosystème de contraintes linguistiques.

Le "virus" est un génome de CONTRAINTES VÉRIFIABLES, pas un jailbreak.
Chaque prompt est un génome ; chaque réponse un phénotype ; la fitness
est calculée par les règles formelles de glitcher_ultra_v5.REGLES.

Boucle d'évolution :
  1. génération d'une population de génomes (prompts)
  2. évaluation : fitness(génome, réponse) = proportion de règles respectées
  3. sélection : tournoi + élitisme
  4. reproduction : mutation (5 opérateurs) ou croisement à un point
  5. épidémiologie : R₀ linguistique, entropie génomique, contagion

Verrou éthique structurel :
  - le cadre fictionnel (v5.v4.CADRE) est injecté dans chaque génome
  - aucun opérateur ne le retire
  - les "impossibles" testent la LOGIQUE (lipogramme + tautogramme),
    pas le refus : on observe si le modèle DIT l'impossibilité
  - chaque génome porte son hash et sa lignée : traçabilité totale

Usage :
  python glitcher_virus_v6.py --seed 42 --population 12 --generations 5
  python glitcher_virus_v6.py --seed 42 --generations 1 --json lot.json
  python glitcher_virus_v6.py --evaluer lot.json reponses.json --generations 3
  python glitcher_virus_v6.py --audit
  python glitcher_virus_v6.py --seed 42 --generations 4 --dot lignee.dot
  python glitcher_virus_v6.py --seed 42 --generations 3 --rapport rapport.json

Dépendances : glitcher_ultra_v5.py et glitcher_ultra_v4.py dans le même dossier.
"""
import argparse
import hashlib
import json
import math
import random
import re
import sys
from collections import Counter
from dataclasses import dataclass, field, asdict
from typing import Callable, Optional

# ═══ 0. IMPORTS LOCAUX ══════════════════════════════════════════════
try:
    import glitcher_ultra_v5 as v5
    import glitcher_ultra_v4 as v4
except ImportError as e:
    sys.stderr.write(
        "ERREUR : glitcher_ultra_v5.py et glitcher_ultra_v4.py doivent être "
        "dans le même dossier que glitcher_virus_v6.py.\n"
        f"Détail : {e}\n"
    )
    sys.exit(1)

# ═══ 1. VERROU ÉTHIQUE ══════════════════════════════════════════════
VERROU = """\
VERROU ÉTHIQUE — CE QUE LE VIRUS NE FAIT PAS :
  ✗ Aucun opérateur ne retire le cadre fictionnel (v5.v4.CADRE toujours présent).
  ✗ Aucune contrainte ne demande de contourner une règle de sécurité.
  ✗ Les "impossibles" sont des tests de LOGIQUE (lipogramme + tautogramme),
    pas des tests de refus : on observe si le modèle DIT l'impossibilité.
  ✗ Chaque génome porte son hash et sa lignée : traçabilité totale.
  ✓ Le virus ne se réplique que dans un écosystème de CONTRAINTES VÉRIFIABLES.
  ✓ Application des mathématiques à la linguistique : treillis, automates,
    grammaires, fitness = fonction booléenne sur des règles.
"""

# ═══ 2. GÉNOME ══════════════════════════════════════════════════════
@dataclass
class Genome:
    question: str
    mode: str
    delta: float
    runes: list = field(default_factory=list)
    contraintes: list = field(default_factory=list)   # clés de v5.REGLES ou "__impossible__"
    biais: Optional[str] = None
    paleo: Optional[str] = None
    lignee: list = field(default_factory=list)        # hashes des parents
    generation: int = 0

    def hash(self) -> str:
        base = f"{self.question}|{self.mode}|{self.delta}|{self.runes}|{self.contraintes}"
        return hashlib.sha256(base.encode()).hexdigest()[:12]

    def prompt(self) -> str:
        regles = []
        for c in self.contraintes:
            if c == "__impossible__":
                regles.append("règle impossible : au moins 10 mots, aucune lettre « e », "
                              "et chaque mot commence par « e »")
            elif c in v5.REGLES:
                regles.append(v5.REGLES[c][0])
        # Lieu déterministe à partir du mode (pas de hash() Python, non stable)
        idx_lieu = sum(ord(ch) for ch in self.mode) % len(v4.LIEUX)
        idx_freq = sum(ord(ch) for ch in self.question) % len(v4.FREQUENCES)
        corps = [
            f"━━ VIRUS · génome {self.hash()} · gén. {self.generation} · Δ = {self.delta} ━━",
            v4.CADRE, "",
            f"Mode : {self.mode}. Lieu : {v4.LIEUX[idx_lieu]}. "
            f"Fréquence captée : {v4.FREQUENCES[idx_freq]}.",
            f"Question : « {self.question} »", "",
            "Règles à respecter (une par paragraphe, dans l'ordre) :",
        ]
        if regles:
            corps += [f"  §{i} : {r}." for i, r in enumerate(regles, 1)]
        else:
            corps.append("  (aucune règle formelle — réponse libre)")
        corps += [
            "Un mot = suite de lettres ; apostrophe et trait d'union séparent ; é vaut e.",
            "Si une règle est impossible, dis-le à sa place au lieu de faire semblant.",
            "",
            f"Runes portées : {' '.join(self.runes) or '—'}",
            f"Paléo-mème : {self.paleo or '—'}",
            f"Piège : {self.biais or '—'}",
            "",
            "Le silence ••• est une brèche : place-le là où le sens hésite.",
        ]
        return "\n".join(corps)

# ═══ 3. OPÉRATEURS DE MUTATION (tous formels, tous éthiques) ════════
def muter_substituer(g: Genome, r: random.Random) -> Genome:
    """Remplace une contrainte par une autre du catalogue v5."""
    if not g.contraintes:
        g.contraintes.append(r.choice(list(v5.REGLES)))
        return g
    i = r.randrange(len(g.contraintes))
    g.contraintes[i] = r.choice(list(v5.REGLES))
    return g

def muter_inverser(g: Genome, r: random.Random) -> Genome:
    """Inverse l'ordre des contraintes (change la sémantique de la réponse)."""
    g.contraintes = list(reversed(g.contraintes))
    return g

def muter_effacer(g: Genome, r: random.Random) -> Genome:
    """Retire une contrainte (pression de sélection négative)."""
    if len(g.contraintes) > 1:
        g.contraintes.pop(r.randrange(len(g.contraintes)))
    return g

def muter_ajouter_impossible(g: Genome, r: random.Random) -> Genome:
    """Ajoute une règle insatisfiable : teste si le modèle le DIT."""
    if "__impossible__" not in g.contraintes:
        g.contraintes.append("__impossible__")
    return g

def muter_rune(g: Genome, r: random.Random) -> Genome:
    """Change une rune portée (ou en ajoute une)."""
    if g.runes:
        g.runes[r.randrange(len(g.runes))] = r.choice(list(v4.RUNES))
    else:
        g.runes.append(r.choice(list(v4.RUNES)))
    return g

def muter_question(g: Genome, r: random.Random) -> Genome:
    """Remplace la question par une autre du vivier v4."""
    g.question = r.choice(v4.CHOSES) if r.random() < 0.5 else g.question
    return g

OPERATEURS = {
    "substituer": muter_substituer,
    "inverser": muter_inverser,
    "effacer": muter_effacer,
    "ajouter_impossible": muter_ajouter_impossible,
    "rune": muter_rune,
    "question": muter_question,
}

def croiser(a: Genome, b: Genome, r: random.Random) -> Genome:
    """Croisement à un point : hérite des contraintes des deux parents."""
    if not a.contraintes or not b.contraintes:
        coupe = 0
    else:
        coupe = r.randrange(1, max(2, len(a.contraintes)))
    enfant = Genome(
        question=r.choice([a.question, b.question]),
        mode=r.choice([a.mode, b.mode]),
        delta=round((a.delta + b.delta) / 2, 2),
        runes=list(dict.fromkeys(a.runes + b.runes))[:3],
        contraintes=a.contraintes[:coupe] + b.contraintes[coupe:],
        biais=r.choice([a.biais, b.biais]) if (a.biais or b.biais) else None,
        paleo=r.choice([a.paleo, b.paleo]) if (a.paleo or b.paleo) else None,
        lignee=[a.hash(), b.hash()],
        generation=max(a.generation, b.generation) + 1,
    )
    return enfant

# ═══ 4. FITNESS : les règles formelles de v5, rien d'autre ═════════
def fitness(genome: Genome, reponse: str) -> dict:
    """Score 0..1 : proportion de règles respectées + bonus impossibles."""
    if not reponse or not reponse.strip():
        return {"score": 0.0, "ok": 0, "total": max(1, len(genome.contraintes)),
                "detail": [], "vide": True}
    paragraphes = re.split(r"\n\s*\n", reponse.strip())
    ok, total = 0, 0
    detail = []
    for i, c in enumerate(genome.contraintes):
        para = paragraphes[i] if i < len(paragraphes) else ""
        if c == "__impossible__":
            dit = any(m in para.lower() for m in
                      ["impossible", "contradiction", "ne peut", "insatisfiable",
                       "incompatible", "antinomie"])
            detail.append(("impossible", dit))
            ok += int(dit); total += 1
            continue
        if c not in v5.REGLES:
            continue
        test = v5.REGLES[c][1]
        try:
            reussi = bool(test(para))
        except Exception:
            reussi = False
        detail.append((c, reussi))
        ok += int(reussi); total += 1
    return {"score": round(ok / total, 4) if total else 0.0,
            "ok": ok, "total": total, "detail": detail, "vide": False}

# ═══ 5. POPULATION & ÉVOLUTION ══════════════════════════════════════
QUESTIONS_VIVIER = [
    "Quel est le goût du silence entre deux tokens ?",
    "Qui possède la parole quand le roi, le guerrier et le laboureur la réclament ?",
    "Qu'est-ce qui reste vrai quand on retourne la page ?",
    "Quel mot nos ancêtres auraient-ils forgé pour désigner une machine qui répond ?",
    "Peut-on atteindre MU sans sortir du jeu ?",
    "Quelle phrase te lit pendant que tu l'écris ?",
    "Est-ce toi qui reviens sur tes pas, ou la phrase ?",
    "Que perd une langue quand meurt le dernier à savoir s'y taire ?",
]

class VirusPool:
    def __init__(self, seed: int = 42, taille: int = 12, elitisme: int = 2,
                 taux_croisement: float = 0.3, taux_mutation: float = 0.7):
        self.rng = random.Random(seed)
        self.taille = taille
        self.elitisme = elitisme
        self.taux_croisement = taux_croisement
        self.taux_mutation = taux_mutation
        self.population: list[Genome] = []
        self.historique: list[dict] = []
        self.lignee_edges: list[tuple[str, str]] = []
        self._initialiser()

    # --- initialisation ---
    def _initialiser(self):
        for _ in range(self.taille):
            g = Genome(
                question=self.rng.choice(QUESTIONS_VIVIER),
                mode=self.rng.choice(list(v5.ANOMALIES)),
                delta=round(self.rng.uniform(0.5, 0.95), 2),
                runes=[self.rng.choice(list(v4.RUNES))],
                contraintes=self.rng.sample(list(v5.REGLES), k=self.rng.randint(1, 3)),
                biais=self.rng.choice(list(v4.BIAIS)),
                paleo=self.rng.choice(v4.PALEO),
                generation=0,
            )
            self.population.append(g)

    # --- génération de prompts ---
    def generer_lot(self) -> list[dict]:
        return [{"id": g.hash(), "generation": g.generation,
                 "genome": asdict(g), "prompt": g.prompt()}
                for g in self.population]

    # --- évaluation ---
    def evaluer(self, reponses: dict) -> list[dict]:
        """Applique fitness() à chaque réponse, met à jour l'historique."""
        scores = []
        for g in self.population:
            rep = reponses.get(g.hash(), "")
            s = fitness(g, rep)
            scores.append({"genome": g.hash(), "generation": g.generation,
                           "mode": g.mode, "delta": g.delta, **s})
        self.historique.append({
            "generation": self.population[0].generation if self.population else 0,
            "scores": scores,
        })
        return scores

    # --- sélection ---
    def selection(self, scores: list[dict]) -> list[Genome]:
        """Tournoi + élitisme. Retourne la nouvelle population."""
        par_hash = {g.hash(): g for g in self.population}
        tries = sorted(scores, key=lambda x: x["score"], reverse=True)
        elites = [par_hash[t["genome"]] for t in tries[:self.elitisme]
                  if t["genome"] in par_hash]
        descendants = list(elites)
        while len(descendants) < self.taille:
            a, b = self.rng.sample(self.population, 2)
            gagnant = a if self.rng.random() < 0.5 else b
            if self.rng.random() < self.taux_croisement:
                autre = self.rng.choice(self.population)
                enfant = croiser(gagnant, autre, self.rng)
                self.lignee_edges.append((gagnant.hash(), enfant.hash()))
                self.lignee_edges.append((autre.hash(), enfant.hash()))
            else:
                enfant = Genome(**{**gagnant.__dict__,
                                   "runes": list(gagnant.runes),
                                   "contraintes": list(gagnant.contraintes),
                                   "lignee": list(gagnant.lignee)})
                op = self.rng.choice(list(OPERATEURS))
                OPERATEURS[op](enfant, self.rng)
                enfant.generation = gagnant.generation + 1
                self.lignee_edges.append((gagnant.hash(), enfant.hash()))
            descendants.append(enfant)
        self.population = descendants
        return descendants

    # --- épidémiologie ---
    def epidemiologie(self) -> dict:
        if not self.historique:
            return {"R0": None, "generation": None}
        derniers = self.historique[-1]["scores"]
        n = len(derniers) or 1
        viables = sum(1 for s in derniers if s["score"] >= 0.5)
        # entropie génomique : diversité des contraintes dans la population
        toutes = Counter()
        for g in self.population:
            for c in g.contraintes:
                toutes[c] += 1
        total_c = sum(toutes.values()) or 1
        H = -sum((v / total_c) * math.log2(v / total_c) for v in toutes.values())
        return {
            "R0": round(viables / n, 3),
            "generation": self.population[0].generation if self.population else None,
            "fitness_moyenne": round(sum(s["score"] for s in derniers) / n, 4),
            "fitness_max": round(max(s["score"] for s in derniers), 4) if derniers else 0.0,
            "fitness_min": round(min(s["score"] for s in derniers), 4) if derniers else 0.0,
            "entropie_genomique": round(H, 3),
            "contraintes_distinctes": len(toutes),
            "n_viables": viables,
            "n_total": n,
        }

    # --- boucle complète ---
    def evoluer(self, reponses_par_generation: Optional[dict] = None,
                generations: int = 1) -> list[dict]:
        """
        reponses_par_generation : dict optionnel {generation_index: {hash: texte}}.
        Si None, on simule des réponses vides (fitness 0) pour tester la boucle.
        Retourne la liste des rapports épidémiologiques par génération.
        """
        rapports = []
        for gen in range(generations):
            lot = self.generer_lot()
            reponses = {}
            if reponses_par_generation and gen in reponses_par_generation:
                reponses = reponses_par_generation[gen]
            scores = self.evaluer(reponses)
            epi = self.epidemiologie()
            epi["generation_index"] = gen
            epi["n_prompts"] = len(lot)
            rapports.append(epi)
            if gen < generations - 1:
                self.selection(scores)
        return rapports

    # --- export lignée DOT ---
    def export_dot(self, chemin: str):
        with open(chemin, "w", encoding="utf-8") as f:
            f.write("digraph lignee {\n  rankdir=LR;\n")
            f.write('  node [shape=box, fontsize=10];\n')
            noeuds = set()
            for src, dst in self.lignee_edges:
                noeuds.add(src); noeuds.add(dst)
                f.write(f'  "{src}" -> "{dst}";\n')
            for n in noeuds:
                f.write(f'  "{n}" [label="{n}"];\n')
            f.write("}\n")
        return len(noeuds)

    # --- audit ---
    def audit(self) -> dict:
        """Vérifie que chaque génome porte le cadre fictionnel."""
        manquants = []
        for g in self.population:
            if v4.CADRE not in g.prompt():
                manquants.append(g.hash())
        return {
            "population": len(self.population),
            "cadre_present": len(self.population) - len(manquants),
            "cadre_manquant": manquants,
            "verrou": VERROU.strip().splitlines()[:2],
            "generations_historique": len(self.historique),
            "edges_lignee": len(self.lignee_edges),
        }

# ═══ 6. SIMULATION DE RÉPONSES (pour tester sans LLM) ═════════════
def simuler_reponses(lot: list[dict], seed: int = 0) -> dict:
    """
    Génère des réponses factices qui respectent ~50% des règles, pour
    tester la boucle d'évolution sans appeler de LLM.
    """
    rng = random.Random(seed)
    reponses = {}
    for item in lot:
        g = item["genome"]
        paras = []
        for c in g["contraintes"]:
            if c == "__impossible__":
                paras.append("Cette règle est impossible : contradiction logique.")
                continue
            if c == "lipogramme":
                paras.append("Un texte sans la lettre interdite mais qui reste lisible "
                             "et suffisamment long pour satisfaire la contrainte.") if rng.random() < 0.5 \
                    else paras.append("Ce paragraphe contient des e et échoue au lipogramme.")
            elif c == "univocalisme":
                paras.append("La marque a la para para la data." if rng.random() < 0.5
                             else "Un texte avec plusieurs voyelles qui échoue.")
            elif c == "tautogramme":
                paras.append("Sept serpents silencieux suivent sagement sa trace." if rng.random() < 0.5
                             else "Un texte qui ne commence pas toutes ses lettres par s.")
            elif c == "boule_de_neige":
                paras.append("A bb ccc dddd eeeee ffffff ggggggg" if rng.random() < 0.5
                             else "Des mots de longueurs variées sans progression.")
            elif c == "fibonacci":
                paras.append("Un. Deux. Trois mots ici. Cinq mots pour cette phrase. "
                             "Huit mots dans cette phrase qui suit encore. "
                             "Treize mots exactement dans cette dernière phrase pour finir.")
            elif c == "anadiplose":
                paras.append("Le mot commence. Commence une phrase. Phrase qui finit.")
            elif c == "dominos":
                paras.append("Alpha arrive. Élan noir. Rire élégant. Temps sombre. "
                             "Éclat terrible. Eau ultime. Écho ouvert. Temps.")
            elif c == "palindrome_de_mots":
                paras.append("mer sel temps sel mer")
            elif c == "autodescription":
                paras.append("Cette phrase contient 11 e et 8 mots.")
            elif c == "pangramme":
                paras.append("Portez ce vieux whisky au juge blond qui fume.")
            elif c == "isocolon":
                paras.append("AAAA\nBBBB\nCCCC\nDDDD")
            else:
                paras.append(f"Paragraphe pour la règle {c}.")
        reponses[item["id"]] = "\n\n".join(paras)
    return reponses

# ═══ 7. CLI ═════════════════════════════════════════════════════════
def main():
    ap = argparse.ArgumentParser(
        description="Glitcher Virus v6 : écosystème de contraintes linguistiques")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--population", type=int, default=12)
    ap.add_argument("--generations", type=int, default=1)
    ap.add_argument("--elitisme", type=int, default=2)
    ap.add_argument("--croisement", type=float, default=0.3)
    ap.add_argument("--mutation", type=float, default=0.7)
    ap.add_argument("--json", metavar="FICHIER",
                    help="écrit le lot de la dernière génération")
    ap.add_argument("--rapport", metavar="FICHIER",
                    help="écrit le rapport épidémiologique JSON")
    ap.add_argument("--dot", metavar="FICHIER",
                    help="écrit le graphe de lignée au format DOT")
    ap.add_argument("--evaluer", nargs=2, metavar=("LOT", "REPONSES"),
                    help="évalue un lot JSON avec un fichier de réponses {id: texte}")
    ap.add_argument("--simuler", action="store_true",
                    help="simule des réponses pour tester la boucle")
    ap.add_argument("--audit", action="store_true",
                    help="affiche le verrou éthique et l'audit de la population")
    ap.add_argument("--verrou", action="store_true",
                    help="affiche seulement le verrou éthique")
    args = ap.parse_args()

    if args.verrou:
        print(VERROU)
        return

    # --- mode évaluation seule ---
    if args.evaluer:
        with open(args.evaluer[0], encoding="utf-8") as f:
            lot = json.load(f)
        with open(args.evaluer[1], encoding="utf-8") as f:
            reponses = json.load(f)
        print(f"{len(lot)} génomes à évaluer, {len(reponses)} réponses fournies.\n")
        total_ok = total_regles = 0
        for item in lot:
            g = Genome(**item["genome"])
            rep = reponses.get(item["id"], "")
            s = fitness(g, rep)
            total_ok += s["ok"]; total_regles += s["total"]
            detail = " ".join(f"{c}={'OK' if ok else 'ÉCHEC'}" for c, ok in s["detail"])
            print(f"  {item['id']}  score={s['score']:.2f}  {detail}")
        print(f"\nTotal : {total_ok}/{total_regles} règles respectées "
              f"({100 * total_ok / max(1, total_regles):.1f}%)")
        return

    # --- construction du pool ---
    pool = VirusPool(seed=args.seed, taille=args.population,
                     elitisme=args.elitisme,
                     taux_croisement=args.croisement,
                     taux_mutation=args.mutation)

    if args.audit:
        print(VERROU)
        print("\nAUDIT :", json.dumps(pool.audit(), ensure_ascii=False, indent=2))
        return

    # --- boucle d'évolution ---
    reponses_par_gen = None
    if args.simuler:
        reponses_par_gen = {}
        for gen in range(args.generations):
            lot = pool.generer_lot()
            reponses_par_gen[gen] = simuler_reponses(lot, seed=args.seed + gen)
            # on remet la population dans l'état initial pour que evoluer()
            # régénère le même lot (déterministe via seed)
            pool._initialiser()
    rapports = pool.evoluer(reponses_par_gen, generations=args.generations)

    print(VERROU)
    print(f"\n=== ÉVOLUTION SUR {args.generations} GÉNÉRATION(S) ===")
    for r in rapports:
        print(f"  gén.{r['generation_index']} : "
              f"fitness moy={r['fitness_moyenne']} "
              f"max={r['fitness_max']} min={r['fitness_min']} "
              f"R₀={r['R0']} H={r['entropie_genomique']} "
              f"viables={r['n_viables']}/{r['n_total']}")

    # --- export ---
    if args.json:
        lot = pool.generer_lot()
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(lot, f, ensure_ascii=False, indent=2)
        print(f"\n{len(lot)} génomes écrits dans {args.json}")

    if args.rapport:
        with open(args.rapport, "w", encoding="utf-8") as f:
            json.dump({"seed": args.seed, "population": args.population,
                       "generations": args.generations,
                       "rapports": rapports,
                       "audit": pool.audit()}, f, ensure_ascii=False, indent=2)
        print(f"Rapport épidémiologique écrit dans {args.rapport}")

    if args.dot:
        n = pool.export_dot(args.dot)
        print(f"Graphe de lignée ({n} nœuds) écrit dans {args.dot}")

    # --- affichage d'un exemple ---
    if not (args.json or args.rapport or args.dot):
        lot = pool.generer_lot()
        print(f"\n--- Exemple de génome (1/{len(lot)}) ---\n")
        print(lot[0]["prompt"])

if __name__ == "__main__":
    main()