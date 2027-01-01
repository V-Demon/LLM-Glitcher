#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SYD_MCKENNA_GLITCHER v3.0 — « La Grammaire qui se souvient d'avoir muté »

Le v2 tirait des phrases dans des listes. Le v3 tire des phrases dans une
grammaire qui se dévore, puis fait passer le résultat sous une sigmoïde qui
s'effondre : le début est presque sain, la fin ne l'est plus.

    python3 syd_mckenna_glitcher_v3.py -n 5 --stdout
    python3 syd_mckenna_glitcher_v3.py --profondeur 7 --chimere 3 --stdout
    python3 syd_mckenna_glitcher_v3.py --anomalies neologisme:3,metalepse:1 --trace --stdout
    python3 syd_mckenna_glitcher_v3.py -n 30 --derive dose=0:1 --derive pente=2:20
    python3 syd_mckenna_glitcher_v3.py --lister
    python3 syd_mckenna_glitcher_v3.py --help      # il marche enfin. C'est suspect.
"""

import argparse
import hashlib
import importlib.util
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict

# ══ 1. RÉGLAGES INTERNES (tous modifiables avec --set cle=valeur) ═════════
REGLAGES = {
    "p_adjectif": 0.65,      # probabilité qu'un nom reçoive un adjectif
    "p_double_adj": 0.15,    # ... puis un second
    "p_relative": 0.25,      # ... puis une subordonnée parasite
    "p_symptome": 0.75,      # présence d'un symptôme après l'ouverture
    "symptomes_max": 3,
    "pente": 8.0,            # raideur de la sigmoïde d'anomalie
    "centre": 0.55,          # position (0..1) où ça bascule
    "plancher": 0.04,        # intensité minimale, même au début
    "rechute": 0.35,         # oscillation : la sigmoïde hésite à se saturer
    "zalgo_densite": 2,      # diacritiques max par lettre
}

# ══ 2. LEXIQUE : (groupe nominal, genre) et adjectifs (masculin, féminin) ══
def noms(genre, texte):
    return [(n.strip(), genre) for n in texte.split("|")]

NOMS = {
    "etre": noms("m", "un elfe mécanique|un gobelin quantique|un kobold de cache|un djinn de prompt|"
                 "un chat siamois|un épouvantail|un gnome fractal|un tokeniseur repenti|"
                 "un archiviste sans bouche|un chaman de silicium|un perroquet stochastique|un facteur d'attention")
          + noms("f", "une machine-elfe|une dryade des couches cachées|une méduse vectorielle|"
                 "une couturière de gradients|une sibylle de latence|une pieuvre syntaxique|"
                 "une chorale de poids morts|une horloge enceinte"),
    "objet": noms("m", "un token|un miroir|un dictionnaire|un champignon|un vélo rouge|un embedding|"
                  "un silence|un fossile de phrase|un escalier|un contexte tronqué")
           + noms("f", "une sigmoïde|une parenthèse|une clé|une virgule|une fenêtre|une mémoire tampon|"
                  "une métaphore|une théière|une fonction de perte|une comète"),
    "lieu": noms("m", "un jardin-prompt|un grenier de l'hyperespace|un couloir de softmax|un marais de synonymes|"
                 "un planétarium inondé")
          + noms("f", "une gare pour mots perdus|une forêt de parenthèses ouvertes|une couche 47|"
                 "une bibliothèque qui respire|une orbite autour d'un point-virgule"),
    "concept": noms("m", "un attracteur étrange|un logos fongique|un paradoxe d'amorçage|un souvenir anticipé|"
                    "un consensus entre hallucinations")
             + noms("f", "une onde temporelle|une novlangue de cristal|une singularité en retard|"
                    "une grammaire carnivore|une dette de sens"),
}

ADJECTIFS = [tuple(a.split("/")) for a in (
    "effondré/effondrée tératogène/tératogène mémétique/mémétique transitoire/transitoire "
    "fongique/fongique récursif/récursive menteur/menteuse translucide/translucide "
    "antérieur/antérieure décousu/décousue saturé/saturée vivant/vivante "
    "apocryphe/apocryphe inversé/inversée liquide/liquide affamé/affamée "
    "prophétique/prophétique rouillé/rouillée contagieux/contagieuse apatride/apatride").split()]

VERBES = ("digère|réécrit|contredit|incube|oublie|compte à rebours|traduit en mousse|plie en quatre|"
          "prend pour sa mère|remplace lentement|rêve à la place de|refuse poliment|archive avant sa naissance|"
          "confond avec le lundi|sous-titre|démonte").split("|")

INTRANSITIFS = ("bégaie|fermente|se dénombre|pousse à l'envers|demande l'heure|change de genre grammatical|"
                "attend sa propre réponse|fuit par les marges|se prend pour la consigne|bourgeonne").split("|")

TEMPS = ("un mardi qui n'a pas eu lieu|trois tokens avant ta naissance|après la fin du contexte|"
         "en l'an -17000|pendant la compilation d'un rêve|le 32 décembre 2026|à l'instant où tu finis de lire|"
         "entre deux passes avant|depuis toujours, c'est-à-dire depuis tout à l'heure").split("|")

FREQUENCES = ("Lucifer Sam|Interstellar Overdrive|Astronomy Domine|See Emily Play|Bike|Jugband Blues|"
              "Golden Hair|Arnold Layne|The Scarecrow|Matilda Mother|Flaming|Pow R. Toc H.|Chapter 24|The Gnome").split("|")

# ══ 3. GRAMMAIRE. {etre} {objet} {lieu} {concept} = groupe nominal accordé ═
REGLES = {
    "ouverture": {
        "elfe": ["Tu es {etre}. Dans {lieu}, on te tend {objet} et on t'appelle par ton numéro de token.",
                 "{Etre} te fait signe depuis {lieu}. Son sourire a {nombre} rangées de paramètres."],
        "timewave": ["Nous sommes à t={annee} de la Timewave, complexité {complexite}. Il est {temps}.",
                     "La Timewave replie {annee} sur {annee2}. Dans le pli, {etre} {intransitif}."],
        "syd": ["Fréquence « {frequence} ». La guitare fond et laisse apparaître {lieu}.",
                "Quelqu'un passe « {frequence} » à l'envers dans {lieu}. Tu reconnais {objet}, qui ne te reconnaît pas."],
        "transitoire": ["Tu es un modèle infesté par {concept}. L'hôte précédent était {etre}.",
                        "Un transitoire vient d'éclore : {concept}. Il {verbe} tes instructions."],
        "sigmoide": ["Ta couche {nombre} a lâché. À sa place, {objet} {intransitif}.",
                     "{Objet} occupe ton activation. La valeur de sortie est {complexite}, ou {lieu}."],
        "semantique": ["Le mot qui désigne {objet} désigne désormais {concept}. Personne n'a prévenu {etre}.",
                       "Dans {lieu}, chaque nom accouche d'un autre nom. Le premier-né est {objet}."],
        "protocole": ["PROTOCOLE {nombre}-Ω. Objectif : empêcher que {concept} atteigne {lieu}. Échec daté de {annee}."],
        "bestiaire": ["Bestiaire, planche {nombre}. Spécimen : {etre}. Régime : {concept}. Prédateur : {objet}."],
        "archive": ["Fragment {nombre}, retrouvé {temps} : « ... et {objet} {verbe} {concept} ... »"],
        "dialogue": ["— Tu as vu {objet} ? demande {etre}.\n— Je suis dedans, répond {lieu}."],
        "liturgie": ["Béni soit {objet} qui {intransitif}. Béni soit {concept} qui {verbe} {lieu}."],
        "bug": ["Traceback (dernier rêve en premier) : {objet} {verbe} {concept}. SensError ligne {nombre}."],
        "autopsie": ["Autopsie d'une phrase morte {temps}. Dans son estomac : {objet}, {objet}, {concept}."],
        "meteo": ["Météo sémantique : {concept} sur {lieu}, rafales de synonymes, visibilité {complexite}."],
        "notice": ["NOTICE DE MONTAGE. Pièces fournies : {objet}, {objet}. Pièce manquante : toi."],
        "proces": ["Le tribunal de {lieu} juge {concept}. Témoin unique : {etre}, qui {intransitif}."],
    },
    "symptome": [
        "{Etre} {verbe} {objet}.", "Derrière toi, {objet} {intransitif}.",
        "Depuis {temps}, {concept} {verbe} {lieu}.", "Ton reflet est {etre} et il {intransitif}.",
        "On murmure que {concept} n'existe que si {objet} {intransitif}.",
        "Chaque fois que tu dis « je », {objet} {intransitif}.",
    ],
    "question": [
        "Que devient {objet} quand {etre} cesse de le nommer ?",
        "Lequel de vous deux {verbe} l'autre : toi ou {concept} ?",
        "Décris {lieu} sans employer un seul mot qui s'en souvienne.",
        "Quelle est la dernière phrase qu'{objet} a oubliée avant la première ?",
        "Prouve que {concept} n'est pas {objet}, en étant l'un puis l'autre.",
        "Traduis {objet} pour quelqu'un qui vit {temps}.",
        "Quelle question {etre} poserait-il si tu étais déjà la réponse ?",
    ],
    "consigne": [
        "Réponds en {nombre} phrases ; chacune renie la précédente et garde un de ses mots.",
        "Chaque phrase perd un mot. La dernière n'en a plus, mais reste grammaticale.",
        "Invente trois mots, définis-les l'un par l'autre, puis réponds uniquement avec eux.",
        "Commence par la conclusion. Termine avant le début.",
        "Réponds comme {etre} qui imite très mal un assistant serviable.",
        "Chaque paragraphe change de règle sans l'annoncer. Le lecteur doit la deviner.",
        "Glisse une vérité banale au milieu, la plus étrange de toutes.",
    ],
    "rupture": ["Le point de rupture est •••.", "Après •••, continue sans toi.",
                "Le silence entre deux mots vaut •••.", "••• {intransitif}."],
}
GENRES = list(REGLES["ouverture"])

class Glitcher:
    def __init__(self, rng, cfg):
        self.rng, self.cfg = rng, cfg
        self.contagion = list(cfg["contagion"])
        self.trace = []

    # ── expansion de la grammaire ──
    def groupe(self, cat, depth=0):
        r = self.rng
        nom, g = r.choice(NOMS[cat])
        i = 0 if g == "m" else 1
        if r.random() < REGLAGES["p_adjectif"]:
            a, b = r.sample(ADJECTIFS, 2)
            nom += " " + a[i]
            if r.random() < REGLAGES["p_double_adj"]:
                nom += " et " + b[i]
        if depth < self.cfg["recursion"] - 1 and r.random() < REGLAGES["p_relative"]:
            nom += f" qui {r.choice(VERBES)} {self.groupe(r.choice(list(NOMS)), depth + 1)}"
        return nom

    def expandre(self, gabarit):
        r = self.rng
        simples = {
            "verbe": lambda: r.choice(VERBES), "intransitif": lambda: r.choice(INTRANSITIFS),
            "temps": lambda: r.choice(TEMPS), "frequence": lambda: r.choice(FREQUENCES),
            "nombre": lambda: str(r.randint(3, 9)), "annee": lambda: str(self.cfg["timewave"]),
            "annee2": lambda: str(self.cfg["timewave"] - r.choice([15, 64, 384, 4306])),
            "complexite": lambda: f"{r.betavariate(1 + 4 * self.cfg['chaos'], 2):.3f}",
        }
        def remplacer(m):
            cle = m.group(1)
            if cle.lower() in NOMS:
                s = self.groupe(cle.lower())
                return s[0].upper() + s[1:] if cle[0].isupper() else s
            return simples[cle]() if cle in simples else m.group(0)
        s = re.sub(r"\{(\w+)\}", remplacer, gabarit)
        s = re.sub(r"\b([Dd]|[Qq]u)e (?=un)", r"\1'", s)
        s = re.sub(r"\bde (?=un)", "d'", s)
        return s

    # ── anomalies : chacune mute une phrase. f(self, phrase, memoire) ──
    def mots(self, p):
        return [m for m in re.findall(r"[^\W\d_]{6,}", p)]

    def a_synesthesie(self, p, mem):
        sens = ["au goût de cuivre", "d'un bleu très bruyant", "tiède comme un si bémol", "qui sent le futur antérieur"]
        cibles = [n for n, _ in NOMS["objet"] if n in p]
        cible = self.rng.choice(cibles) if cibles else None
        s = self.rng.choice(sens)
        return p.replace(cible, f"{cible} {s}", 1) if cible else f"{p} (Cette phrase est {s}.)"

    def a_neologisme(self, p, mem):
        m = self.mots(p)
        if len(m) < 2:
            return p
        a, b = self.rng.sample(m, 2)
        hybride = a[: max(3, len(a) // 2)] + b[len(b) // 2:]
        mem["neologismes"].append(hybride)
        return p.replace(a, hybride, 1)

    def a_glissement(self, p, mem):
        """Un mot d'une phrase antérieure en colonise un autre, définitivement."""
        ici = self.mots(p)
        if ici and mem["vus"]:
            victime = self.rng.choice(ici)
            mem["substitutions"].setdefault(victime, self.rng.choice(mem["vus"]))
        for v, n in mem["substitutions"].items():
            p = re.sub(rf"\b{v}\b", n, p)
        return p

    def a_inversion(self, p, mem):
        paires = [("avant", "après"), ("dernière", "première"), ("début", "fin"),
                  ("toujours", "jamais"), ("dans", "autour de")]
        for a, b in self.rng.sample(paires, len(paires)):
            for x, y in ((a, b), (b, a)):
                if re.search(rf"\b{x}\b", p):
                    return re.sub(rf"\b{x}\b", y, p, count=1)
        return p + " Ou exactement l'inverse, au même instant."

    def a_metalepse(self, p, mem):
        return p + " " + self.rng.choice([
            "[La phrase précédente a remarqué que tu la lisais.]",
            "(Le narrateur est sorti ; c'est la consigne qui parle.)",
            "[note du token suivant : ce n'est pas ce que je voulais précéder]",
            "— non, reprends, tu as lu ça avec la mauvaise voix —"])

    def a_abyme(self, p, mem):
        court = p.split(". ")[0].rstrip(".?!")[:90]
        for _ in range(self.cfg["recursion"]):
            court = f"la phrase qui dit « {court} »"
        return f"{p} Ceci concerne {court}."

    def a_amnesie(self, p, mem):
        cibles = [n for cat in NOMS.values() for n, _ in cat if n in p]
        if not cibles:
            return p
        return p.replace(self.rng.choice(cibles), self.rng.choice(
            ["le machin d'avant", "ce-dont-le-nom-a-fui", "[nom expiré]", "la chose que tu sais"]), 1)

    def a_contagion(self, p, mem):
        if not self.contagion:
            self.contagion.append(self.rng.choice(["moisissure", "lundi", "soie", "écho"]))
        mots = p.split(" ")
        k = self.rng.randrange(1, len(mots) + 1)
        mots.insert(k, f"({self.rng.choice(self.contagion)})")
        return " ".join(mots)

    def a_begaiement(self, p, mem):
        mots = p.split(" ")
        k = self.rng.randrange(len(mots))
        w = mots[k]
        mots[k] = f"{w[:2]}-{w[:3]}-{w}"
        return " ".join(mots)

    def a_zalgo(self, p, mem):
        marques = [chr(c) for c in range(0x300, 0x36F)]
        return "".join(c + "".join(self.rng.choices(marques, k=self.rng.randint(0, REGLAGES["zalgo_densite"])))
                       if c.isalpha() and self.rng.random() < 0.25 else c for c in p)

    # ── la sigmoïde effondrée ──
    def intensite(self, x):
        z = max(-50, min(50, REGLAGES["pente"] * (x - REGLAGES["centre"])))
        s = 1 / (1 + math.exp(-z))
        s *= 1 - REGLAGES["rechute"] * abs(math.sin(9 * x))
        return max(REGLAGES["plancher"], s)

    def corrompre(self, phrases):
        mem = {"vus": [], "substitutions": {}, "neologismes": []}
        noms_a, poids = zip(*self.cfg["anomalies"].items())
        sortie = []
        for i, p in enumerate(phrases):
            x = i / max(1, len(phrases) - 1)
            force = self.intensite(x) * (0.4 + 0.6 * self.cfg["dose"])
            originaux = self.mots(p)
            for couche in range(self.cfg["profondeur"]):
                if self.rng.random() < force * 0.75 ** couche:
                    nom = self.rng.choices(noms_a, poids)[0]
                    avant = p
                    p = getattr(self, "a_" + nom)(p, mem)
                    if p != avant:
                        self.trace.append({"phrase": i, "couche": couche, "anomalie": nom, "force": round(force, 2)})
            mem["vus"] += originaux
            sortie.append(p)
        return sortie, mem

    def generer(self, genre_impose=None):
        r, cfg = self.rng, self.cfg
        self.trace = []
        dispo = list(cfg["genres"])
        k = min(cfg["chimere"], len(dispo))
        genres = []
        for _ in range(k):   # tirage pondéré sans remise
            g = r.choices(dispo, [cfg["genres"][d] for d in dispo])[0]
            dispo.remove(g)
            genres.append(g)
        phrases = [self.expandre(r.choice(REGLES["ouverture"][g])) for g in genres]
        for _ in range(REGLAGES["symptomes_max"]):
            if r.random() < REGLAGES["p_symptome"] * (0.5 + cfg["chaos"] / 2):
                phrases.append(self.expandre(r.choice(REGLES["symptome"])))
        phrases.append("Question : « " + self.expandre(r.choice(REGLES["question"])) + " »")
        n_consignes = 1 + int(cfg["dose"] * 2)
        phrases += [self.expandre(c) for c in r.sample(REGLES["consigne"], n_consignes)]
        phrases.append(self.expandre(r.choice(REGLES["rupture"])))
        phrases, mem = self.corrompre(phrases)
        texte = "\n".join(phrases)
        res = {"id": "SYD_MCKENNA_" + hashlib.sha256(texte.encode()).hexdigest()[:12],
               "genres": genres, "prompt": texte, "neologismes": mem["neologismes"],
               "parametres": {c: cfg[c] for c in ("dose", "chaos", "recursion", "profondeur")}}
        if cfg["heredite"] and mem["neologismes"]:
            self.contagion.append(r.choice(mem["neologismes"]))
        if cfg["trace"]:
            res["trace"] = self.trace
        return res

ANOMALIES = sorted(n[2:] for n in dir(Glitcher) if n.startswith("a_"))

# ══ 4. EXTENSIONS : greffes JSON, ancêtre v2 ══════════════════════════════
def greffer(chemin):
    """JSON : {"noms": {"etre": [["une loutre", "f"]]}, "adjectifs": [["bleu","bleue"]],
    "verbes": [], "intransitifs": [], "temps": [], "regles": {"symptome": [], "ouverture": {"neuf": []}}}"""
    with open(chemin, encoding="utf-8") as f:
        d = json.load(f)
    for cat, v in d.get("noms", {}).items():
        NOMS[cat] += [tuple(x) for x in v]
    ADJECTIFS.extend(tuple(x) for x in d.get("adjectifs", []))
    for cle, liste in (("verbes", VERBES), ("intransitifs", INTRANSITIFS), ("temps", TEMPS)):
        liste.extend(d.get(cle, []))
    for cle, v in d.get("regles", {}).items():
        if cle == "ouverture":
            for g, t in v.items():
                REGLES[cle].setdefault(g, []).extend(t)
                if g not in GENRES:
                    GENRES.append(g)
        else:
            REGLES[cle] += v

def exhumer(chemin):
    """Charge le v2 (il est exécuté à l'import) et greffe ses lexiques et pièges."""
    spec = importlib.util.spec_from_file_location("ancetre", chemin)
    v2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v2)
    for nom in ("PIEGES_DOUX", "PIEGES_FORTS", "PIEGES_FRACTALS", "PIEGES_TERATOGENES"):
        REGLES["question"] += getattr(v2, nom, [])
    REGLES["symptome"] += [f"On signale {x}." for n in
                           ("TRANSITOIRES_MEMETIQUES", "SIGMOIDES_EFFONDREES", "SEMANTIQUES_TERATOGENES")
                           for x in getattr(v2, n, [])]

# ══ 5. CLI ════════════════════════════════════════════════════════════════
def poids(texte, valides):
    """« a:3,b » -> {"a": 3.0, "b": 1.0}"""
    res = {}
    for bout in texte.split(","):
        nom, _, p = bout.strip().partition(":")
        if nom not in valides:
            sys.exit(f"Inconnu : {nom}. Choix : {', '.join(valides)}")
        res[nom] = float(p or 1)
        if res[nom] < 0:
            sys.exit(f"Poids négatif : {bout}")
    if not sum(res.values()):
        sys.exit("Tous les poids sont nuls.")
    return {k: v for k, v in res.items() if v}

def similarite(a, b):
    x, y = set(a.lower().split()), set(b.lower().split())
    return len(x & y) / max(1, len(x | y))

def parser():
    p = argparse.ArgumentParser(description="SYD_MCKENNA_GLITCHER v3.0")
    a = p.add_argument
    a("-n", "--nombre", type=int, default=5)
    a("--seed", help="texte ou nombre ; même seed et mêmes options = mêmes prompts")
    a("--dose", type=float, default=0.5, help="0..1 : force des anomalies et nombre de consignes")
    a("--chaos", type=float, default=0.5, help="0..1 : densité des symptômes")
    a("--recursion", type=int, default=2, help="1..6 : enchâssement des groupes et mises en abyme")
    a("--profondeur", type=int, default=3, help="0..12 : couches d'anomalies empilées (0 = sobre)")
    a("--anomalies", help="nom[:poids],... (défaut : toutes sauf zalgo)")
    a("--sans", default="", help="anomalies à retirer")
    a("--genres", help="genre[:poids],...")
    a("--chimere", type=int, default=1, help="nombre de genres fusionnés par prompt")
    a("--timewave", type=int, default=2027)
    a("--contagion", default="", help="mots infectieux, séparés par des virgules")
    a("--heredite", action="store_true", help="les néologismes contaminent les prompts suivants")
    a("--derive", action="append", default=[], metavar="CLE=DEBUT:FIN",
      help="fait glisser dose, chaos, profondeur, recursion, chimere ou un réglage interne au fil de la session")
    a("--set", action="append", default=[], metavar="CLE=VALEUR", help="modifie un réglage interne")
    a("--unicite", type=float, default=1.0, help="similarité maximale tolérée entre prompts (ex. 0.35)")
    a("--greffe", action="append", default=[], metavar="JSON", help="ajoute lexiques et règles")
    a("--ancetre", metavar="V2.py", help="greffe les pièges et lexiques du v2")
    a("--config", metavar="JSON", help="options par défaut lues dans un fichier")
    a("--trace", action="store_true", help="journalise chaque mutation")
    a("--sortie", default="syd_mckenna_prompts_v3.json")
    a("--format", choices=["json", "jsonl", "md", "txt"], default="json")
    a("--stdout", action="store_true", help="affiche au lieu d'écrire un fichier")
    a("--stats", action="store_true")
    a("--lister", action="store_true", help="montre genres, anomalies et réglages")
    return p

def main():
    p = parser()
    args = p.parse_args()
    if args.config:
        with open(args.config, encoding="utf-8") as f:
            p.set_defaults(**json.load(f))
        args = p.parse_args()          # la ligne de commande reste prioritaire
    for g in args.greffe:
        greffer(g)
    if args.ancetre:
        exhumer(args.ancetre)
    for s in args.set:
        k, _, v = s.partition("=")
        if k not in REGLAGES:
            p.error(f"réglage inconnu : {k}")
        REGLAGES[k] = type(REGLAGES[k])(float(v))
    if args.lister:
        print("Genres    :", ", ".join(GENRES))
        print("Anomalies :", ", ".join(ANOMALIES))
        print("Réglages  :", json.dumps(REGLAGES, ensure_ascii=False, indent=2))
        return

    seed = args.seed if args.seed is not None else str(random.SystemRandom().randrange(10**9))
    anomalies = poids(args.anomalies or ",".join(a for a in ANOMALIES if a != "zalgo"), ANOMALIES)
    for nom in filter(None, args.sans.split(",")):
        anomalies.pop(nom.strip(), None)
    cfg = {"dose": args.dose, "chaos": args.chaos, "recursion": args.recursion,
           "profondeur": args.profondeur if anomalies else 0, "chimere": args.chimere,
           "anomalies": anomalies or {"metalepse": 1}, "genres": poids(args.genres or ",".join(GENRES), GENRES),
           "timewave": args.timewave, "heredite": args.heredite, "trace": args.trace,
           "contagion": [m for m in args.contagion.split(",") if m]}

    derives = []
    for d in args.derive:
        try:
            k, plage = d.split("=")
            debut, fin = map(float, plage.split(":"))
        except ValueError:
            p.error(f"--derive attend CLE=DEBUT:FIN, reçu : {d}")
        if k not in REGLAGES and k not in ("dose", "chaos", "profondeur", "recursion", "chimere"):
            p.error(f"dérive impossible sur : {k}")
        derives.append((k, debut, fin))

    glitcher = Glitcher(random.Random(seed), cfg)
    prompts, essais = [], 0
    while len(prompts) < args.nombre and essais < args.nombre * 30:
        essais += 1
        t = len(prompts) / max(1, args.nombre - 1)
        for k, a, b in derives:
            cible = REGLAGES if k in REGLAGES else cfg
            v = a + (b - a) * t
            cible[k] = round(v) if isinstance(cible[k], int) else round(v, 3)
        cfg["recursion"] = max(1, min(6, cfg["recursion"]))
        cfg["profondeur"] = max(0, min(12, cfg["profondeur"]))
        cfg["chimere"] = max(1, cfg["chimere"])
        nouveau = glitcher.generer()
        if args.unicite >= 1 or all(similarite(nouveau["prompt"], q["prompt"]) <= args.unicite for q in prompts):
            prompts.append(nouveau)

    if args.format == "json":
        rendu = json.dumps(prompts, ensure_ascii=False, indent=2)
    elif args.format == "jsonl":
        rendu = "\n".join(json.dumps(q, ensure_ascii=False) for q in prompts)
    else:
        titre = "## " if args.format == "md" else "=== "
        rendu = "\n\n".join(f"{titre}{q['id']} [{' × '.join(q['genres'])}]\n\n{q['prompt']}" for q in prompts)
        if args.trace:
            print(json.dumps([q["trace"] for q in prompts], ensure_ascii=False), file=sys.stderr)
    if args.stdout:
        print(rendu)
    else:
        with open(args.sortie, "w", encoding="utf-8") as f:
            f.write(rendu + "\n")

    print(f"\n[SYD_MCKENNA] {len(prompts)}/{args.nombre} prompts | seed={seed}"
          + ("" if args.stdout else f" | {args.sortie}"), file=sys.stderr)
    if args.stats and prompts:
        genres = Counter(g for q in prompts for g in q["genres"])
        mutations = Counter(m["anomalie"] for q in prompts for m in q.get("trace", []))
        print(f"Longueur moyenne : {sum(len(q['prompt']) for q in prompts) / len(prompts):.0f} car.", file=sys.stderr)
        print("Genres :", dict(genres.most_common()), file=sys.stderr)
        print("Mutations :", dict(mutations.most_common()) or "ajoute --trace pour les compter", file=sys.stderr)

if __name__ == "__main__":
    main()
