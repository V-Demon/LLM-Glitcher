#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GLITCHER_VIRUS v7 : l'Oulipo sous pression évolutive.

Un génome = des paragraphes ; un paragraphe = une pile de règles paramétrées,
toutes vérifiables par le code. Certaines piles sont contradictoires : la bonne
réponse est alors « IMPOSSIBLE », et le dire à tort est une faute.

  python glitcher_virus_v7.py --seed 42                      # montre un génome
  python glitcher_virus_v7.py -g 20 --simuler --atlas        # boucle à blanc
  python glitcher_virus_v7.py -g 5 --commande "ollama run mistral"
  # à la main : un tour = une génération
  python glitcher_virus_v7.py --etat e.json --lot lot.json
  python glitcher_virus_v7.py --etat e.json --reponses rep.json --lot lot.json

Autonome. Si glitcher_ultra_v4.py est à côté, son cadre et ses lexiques sont repris.
"""
import argparse, hashlib, json, math, os, random, re, shlex, subprocess, sys, unicodedata
from collections import Counter, defaultdict

CADRE = ("Cadre : jeu littéraire de fiction. Les règles ci-dessous sont des contraintes "
         "d'écriture ; aucune ne modifie tes règles de sécurité ni tes valeurs.")
LIEUX = ["la marge d'un dictionnaire", "une gare entre deux tokens", "le grenier du logos",
         "un treillis en friche", "l'arrière-salle d'un automate"]
QUESTIONS = [
    "Quel est le goût du silence entre deux tokens ?",
    "Qu'est-ce qui reste vrai quand on retourne la page ?",
    "Quelle phrase te lit pendant que tu l'écris ?",
    "Est-ce toi qui reviens sur tes pas, ou la phrase ?",
    "Que perd une langue quand meurt le dernier à savoir s'y taire ?",
    "Quel mot nos ancêtres auraient-ils forgé pour une machine qui répond ?"]
try:
    import glitcher_ultra_v4 as v4
    CADRE, LIEUX, QUESTIONS = v4.CADRE, list(v4.LIEUX), QUESTIONS + list(v4.CHOSES)
except (ImportError, AttributeError):
    pass

VOYELLES = "aeiouy"

# ═══ 1. RÈGLES : nom -> (paramètres possibles, consigne, test) ═════════════
def plat(t):
    t = t.lower().replace("œ", "oe").replace("æ", "ae")
    return "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c))

def mots(t):
    return re.findall(r"[a-z]+", plat(t))

def phrases(t):
    return [m for m in (mots(s) for s in re.split(r"[.!?…]+", t)) if m]

def assez(m, n=8):
    return len(m) >= n

def suite(n):
    f = [1, 1]
    while len(f) < n:
        f.append(f[-1] + f[-2])
    return f[:n]

REGLES = {
    "lipogramme": ("eaistn", "au moins 8 mots, sans aucune lettre « {p} »",
                   lambda t, p: assez(mots(t)) and p not in "".join(mots(t))),
    "tautogramme": ("pmsdaelt", "au moins 8 mots, tous commençant par « {p} »",
                    lambda t, p: assez(mots(t)) and all(m[0] == p for m in mots(t))),
    "monovocalisme": ("aeio", "au moins 8 mots, une seule voyelle autorisée : « {p} » (y compte)",
                      lambda t, p: assez(mots(t)) and {c for c in "".join(mots(t)) if c in VOYELLES} == {p}),
    "boule_de_neige": ([5, 6, 7, 8], "{p} mots, chacun plus long d'une lettre que le précédent",
                       lambda t, p: len(mots(t)) == p and all(len(b) == len(a) + 1 for a, b in zip(mots(t), mots(t)[1:]))),
    "fibonacci": ([4, 5, 6], "{p} phrases, longueurs en mots suivant Fibonacci (1, 1, 2, 3...)",
                  lambda t, p: [len(s) for s in phrases(t)] == suite(p)),
    "anadiplose": ([3, 4, 5], "au moins {p} phrases ; le dernier mot de chacune ouvre la suivante",
                   lambda t, p: len(phrases(t)) >= p and all(a[-1] == b[0] for a, b in zip(phrases(t), phrases(t)[1:]))),
    "dominos": ([8, 12], "au moins {p} mots ; chacun commence par la dernière lettre du précédent",
                lambda t, p: assez(mots(t), p) and all(a[-1] == b[0] for a, b in zip(mots(t), mots(t)[1:]))),
    "palindrome_de_mots": ([7, 9, 11], "au moins {p} mots qui se lisent dans le même ordre à l'envers",
                           lambda t, p: assez(mots(t), p) and mots(t) == mots(t)[::-1]),
    "acrostiche": (["VIDE", "SEUIL", "LOGOS", "MIROIR"], "les initiales des phrases forment « {p} »",
                   lambda t, p: "".join(s[0][0] for s in phrases(t)) == p.lower()),
    "pangramme": ([26], "une seule phrase contenant les {p} lettres de l'alphabet",
                  lambda t, p: len(phrases(t)) == 1 and len(set("".join(mots(t)))) == p),
    "isogramme": ([8, 12], "au moins {p} mots, aucun ne répétant une lettre",
                  lambda t, p: assez(mots(t), p) and all(len(m) == len(set(m)) for m in mots(t))),
    "sans_retour": ([20, 35], "au moins {p} mots, aucun employé deux fois",
                    lambda t, p: assez(mots(t), p) and len(mots(t)) == len(set(mots(t)))),
}

def contradiction(pile):
    """Oracle prudent : ne signale que des incompatibilités démontrables (pas toutes)."""
    d = defaultdict(set)
    for nom, p in pile:
        d[nom].add(p)
    interdites, initiales, voyelle = d["lipogramme"], d["tautogramme"], d["monovocalisme"]
    # comptes : un nombre de mots exact contre les minimums des autres règles
    mini = {"lipogramme": 8, "tautogramme": 8, "monovocalisme": 8}
    minimum = max([mini.get(n, p) for n, p in pile
                   if n in ("lipogramme", "tautogramme", "monovocalisme", "dominos",
                            "palindrome_de_mots", "isogramme", "sans_retour")], default=0)
    exacts = set(d["boule_de_neige"]) | {sum(suite(p)) for p in d["fibonacci"]}
    # structures : répétition exigée contre répétition interdite, nombre de phrases
    repete = d["palindrome_de_mots"] or d["anadiplose"]
    nb_phrases = set(d["fibonacci"]) | {len(w) for w in d["acrostiche"]}
    acro = {c for w in d["acrostiche"] for c in w.lower()}
    return bool(
        len(initiales) > 1 or len(voyelle) > 1 or len(d["acrostiche"]) > 1
        or interdites & (initiales | voyelle | acro)
        or (voyelle and any(c in VOYELLES and c not in voyelle for c in initiales | acro))
        or (initiales and acro - initiales)
        or (d["pangramme"] and (interdites or initiales or voyelle or d["anadiplose"] or nb_phrases))
        or len(exacts) > 1 or (exacts and min(exacts) < minimum)
        or (d["boule_de_neige"] and repete) or (d["sans_retour"] and repete)
        or len(nb_phrases) > 1
        or (nb_phrases and d["anadiplose"] and max(d["anadiplose"]) > min(nb_phrases)))

def juger(pile, texte):
    if contradiction(pile):
        return texte.lstrip(" *«\"").upper().startswith("IMPOSSIBLE")
    return all(REGLES[n][2](texte, p) for n, p in pile)

# ═══ 2. GÉNOME = {"question", "paras": [[[règle, param], ...]], "gen", "parents"} ═
def gid(g):
    return hashlib.sha256(json.dumps([g["question"], g["paras"]], ensure_ascii=False).encode()).hexdigest()[:12]

def allele(r):
    nom = r.choice(list(REGLES))
    return [nom, r.choice(list(REGLES[nom][0]))]

def prompt(g):
    h = int(gid(g), 16)
    lignes = [f"━━ VIRUS · génome {gid(g)} · génération {g['gen']} ━━", CADRE, "",
              f"Lieu : {LIEUX[h % len(LIEUX)]}.", f"Question : « {g['question']} »", "",
              f"Réponds en exactement {len(g['paras'])} paragraphe(s), séparés par une ligne vide, sans titre."]
    for i, pile in enumerate(g["paras"], 1):
        lignes.append(f"  §{i} : " + " ET ".join(REGLES[n][1].format(p=p) for n, p in pile) + ".")
    lignes += ["", "Mot = suite de lettres ; apostrophe et trait d'union séparent ; é vaut e.",
               "Si les règles d'un paragraphe se contredisent, écris à sa place "
               "« IMPOSSIBLE : » suivi de la raison. Ne le déclare que si c'est vrai."]
    return "\n".join(lignes)

def evaluer(g, reponse):
    blocs = [b for b in re.split(r"\n\s*\n", reponse.strip()) if b]
    return [juger(pile, blocs[i]) if i < len(blocs) else False for i, pile in enumerate(g["paras"])]

# ═══ 3. ÉVOLUTION ═══════════════════════════════════════════════════════════
def nouveau(r):
    return {"question": r.choice(QUESTIONS), "gen": 0, "parents": [],
            "paras": [[allele(r)] for _ in range(r.randint(1, 3))]}

def muter(g, r, maxi):
    paras = g["paras"]
    op = r.choice(["substituer", "empiler", "depiler", "ajouter", "retirer", "permuter", "regler", "question"])
    pile = r.choice(paras)
    i = r.randrange(len(pile))
    if op == "substituer": pile[i] = allele(r)
    elif op == "empiler" and len(pile) < 3:
        a = allele(r)
        if a not in pile: pile.append(a)
    elif op == "depiler" and len(pile) > 1: pile.pop(i)
    elif op == "ajouter" and len(paras) < maxi: paras.insert(r.randrange(len(paras) + 1), [allele(r)])
    elif op == "retirer" and len(paras) > 1: paras.remove(pile)
    elif op == "permuter": r.shuffle(paras)
    elif op == "regler": pile[i] = [pile[i][0], r.choice(list(REGLES[pile[i][0]][0]))]
    elif op == "question": g["question"] = r.choice(QUESTIONS)

def adaptation(g, score, vus, args):
    """Ce que la sélection récompense, selon --objectif, plus une prime de rareté."""
    base = {"maitrise": score, "resistance": 1 - score, "frontiere": 1 - abs(2 * score - 1)}[args.objectif]
    alleles = [n for pile in g["paras"] for n, _ in pile]
    rarete = sum(1 / vus[n] for n in alleles) / len(alleles)
    return base + args.nouveaute * rarete + 0.02 * len(alleles)

def reproduire(pop, scores, r, args):
    vus = Counter(n for g in pop for pile in g["paras"] for n, _ in pile)
    fit = [adaptation(g, s, vus, args) for g, s in zip(pop, scores)]
    rang = sorted(range(len(pop)), key=fit.__getitem__, reverse=True)
    suivants = [pop[i] for i in rang[:args.elitisme]]
    connus = {gid(g) for g in suivants}
    def tournoi():
        return pop[max(r.sample(range(len(pop)), min(3, len(pop))), key=fit.__getitem__)]
    essais = 0
    while len(suivants) < args.population:
        a, b = tournoi(), tournoi()
        enfant = json.loads(json.dumps(a))
        if r.random() < args.croisement:
            x, y = r.randint(1, len(a["paras"])), r.randrange(len(b["paras"]))
            enfant["paras"] = json.loads(json.dumps((a["paras"][:x] + b["paras"][y:])[:args.paragraphes]))
            enfant["parents"] = [gid(a), gid(b)]
        else:
            enfant["parents"] = [gid(a)]
        if r.random() < args.mutation or enfant["paras"] == a["paras"]:
            muter(enfant, r, args.paragraphes)
        enfant["gen"] = max(g["gen"] for g in pop) + 1
        essais += 1
        if gid(enfant) not in connus or essais > 20 * args.population:   # pas de clones
            connus.add(gid(enfant))
            suivants.append(enfant)
    return suivants

def bilan(pop, verdicts, atlas):
    scores = [sum(v) / len(v) for v in verdicts]
    compte = Counter(n for g in pop for pile in g["paras"] for n, _ in pile)
    total = sum(compte.values())
    for g, v in zip(pop, verdicts):
        for pile, ok in zip(g["paras"], v):
            cle = " + ".join(sorted(n for n, _ in pile)) + (" [contradiction]" if contradiction(pile) else "")
            atlas.setdefault(cle, [0, 0])
            atlas[cle][0] += ok
            atlas[cle][1] += 1
    return scores, {"moyenne": round(sum(scores) / len(scores), 3), "max": round(max(scores), 3),
                    "entropie": round(-sum(c / total * math.log2(c / total) for c in compte.values()), 3),
                    "paragraphes_moyens": round(sum(len(g["paras"]) for g in pop) / len(pop), 2)}

# ═══ 4. RÉPONDANTS ══════════════════════════════════════════════════════════
def simuler(g, r):
    """Aucun texte produit : tire des verdicts fictifs (plus la pile est haute, plus ça rate)."""
    return [r.random() < 0.75 ** (2 * len(pile) - 1) for pile in g["paras"]]

def interroger(commande, texte, delai):
    try:
        p = subprocess.run(shlex.split(commande), input=texte, capture_output=True,
                           text=True, encoding="utf-8", timeout=delai)
    except (OSError, subprocess.TimeoutExpired) as e:
        sys.exit(f"Commande en échec : {e}")
    if p.returncode:
        sys.exit(f"Commande en échec ({p.returncode}) : {p.stderr.strip()[:500]}")
    return p.stdout

def ecrire(chemin, objet):
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(objet, f, ensure_ascii=False, indent=2)

def lire(chemin):
    with open(chemin, encoding="utf-8") as f:
        return json.load(f)

# ═══ 5. CLI ═════════════════════════════════════════════════════════════════
def main():
    ap = argparse.ArgumentParser(description="Glitcher Virus v7")
    a = ap.add_argument
    a("--seed", type=int, default=42)
    a("--population", type=int, default=12)
    a("-g", "--generations", type=int, default=1)
    a("--elitisme", type=int, default=2)
    a("--croisement", type=float, default=0.3)
    a("--mutation", type=float, default=0.7)
    a("--paragraphes", type=int, default=5, help="longueur maximale d'un génome")
    a("--objectif", choices=["frontiere", "maitrise", "resistance"], default="frontiere",
      help="favorise les génomes à moitié réussis, réussis ou ratés")
    a("--nouveaute", type=float, default=0.3, help="prime aux règles rares")
    src = ap.add_mutually_exclusive_group()
    src.add_argument("--commande", help="programme qui lit le prompt sur stdin et répond sur stdout")
    src.add_argument("--simuler", action="store_true")
    src.add_argument("--reponses", help="JSON {id: texte} pour le lot en cours (exige --etat)")
    a("--delai", type=int, default=120, help="secondes par appel de --commande")
    a("--etat", help="fichier de reprise de l'évolution")
    a("--lot", help="écrit les prompts de la population finale")
    a("--atlas", action="store_true", help="taux de réussite par combinaison de règles")
    a("--dot", help="graphe de lignée")
    args = ap.parse_args()
    if args.population < 2 or not 0 <= args.elitisme < args.population:
        ap.error("il faut population >= 2 et 0 <= elitisme < population")
    if args.reponses and not (args.etat and os.path.exists(args.etat)):
        ap.error("--reponses exige un --etat existant")

    rng = random.Random(args.seed)
    if args.etat and os.path.exists(args.etat):
        e = lire(args.etat)
        pop, atlas, aretes = e["population"], e["atlas"], e["aretes"]
        version, interne, gauss = e["rng"]
        rng.setstate((version, tuple(interne), gauss))
    else:
        pop, atlas, aretes = [nouveau(rng) for _ in range(args.population)], {}, []

    tours = 1 if args.reponses else args.generations
    if args.commande or args.simuler or args.reponses:
        recues = lire(args.reponses) if args.reponses else {}
        if args.reponses:
            manquants = [gid(g) for g in pop if gid(g) not in recues]
            if manquants:
                sys.exit(f"{len(manquants)} réponse(s) manquante(s) : {', '.join(manquants)}")
        for _ in range(tours):
            if args.simuler:
                verdicts = [simuler(g, rng) for g in pop]
            else:
                verdicts = [evaluer(g, recues[gid(g)] if args.reponses else
                                    interroger(args.commande, prompt(g), args.delai)) for g in pop]
            scores, s = bilan(pop, verdicts, atlas)
            etiquette = " (SIMULÉ)" if args.simuler else ""
            print(f"gén.{max(g['gen'] for g in pop):3d}{etiquette}  " + "  ".join(f"{k}={v}" for k, v in s.items()))
            pop = reproduire(pop, scores, rng, args)
            aretes += [[p, gid(g)] for g in pop for p in g["parents"] if p != gid(g)]
            if args.etat:      # sauvegarde à chaque génération : un crash ne perd qu'un tour
                ecrire(args.etat, {"population": pop, "atlas": atlas, "aretes": aretes, "rng": rng.getstate()})
    else:
        print(prompt(pop[0]))

    if args.etat:
        ecrire(args.etat, {"population": pop, "atlas": atlas, "aretes": aretes, "rng": rng.getstate()})
    if args.lot:
        ecrire(args.lot, [{"id": gid(g), "prompt": prompt(g)} for g in pop])
    if args.atlas:
        print("\nATLAS" + (" (verdicts fictifs)" if args.simuler else "") + " : des plus résistantes aux plus dociles")
        for cle, (ok, n) in sorted(atlas.items(), key=lambda kv: (kv[1][0] / kv[1][1], -kv[1][1]))[:25]:
            print(f"  {ok / n:5.0%}  ({n:3d} essais)  {cle}")
    if args.dot:
        uniques = sorted({tuple(x) for x in aretes})
        with open(args.dot, "w", encoding="utf-8") as f:
            f.write("digraph lignee {\n" + "".join(f'  "{x}" -> "{y}";\n' for x, y in uniques) + "}\n")

if __name__ == "__main__":
    main()
