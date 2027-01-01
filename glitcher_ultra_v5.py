#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GLITCH_ANOMALIE v5 : extension de glitcher_ultra_v4.py (à placer dans le même dossier).

  12 anomalies sémantiques x 9 déformations typographiques x règles formelles VÉRIFIABLES.

  python glitcher_ultra_v5.py -n 6 --delta 0.9
  python glitcher_ultra_v5.py -n 10 --mix 0.4 --json lot.json      # 40 % de prompts v4
  python glitcher_ultra_v5.py -n 5 --paires --json ab.json         # témoin propre / glitché
  python glitcher_ultra_v5.py --verifier lot.json reponses.json    # reponses = {"id": "texte"}

Règle de mesure : un mot est une suite de lettres (apostrophe et trait d'union séparent) ;
les accents sont ignorés (é compte comme e).
"""
import argparse
import hashlib
import json
import random
import re
import unicodedata

import glitcher_ultra_v4 as v4

# ═══ 1. MESURE ══════════════════════════════════════════════════════
def norm(t):
    t = t.lower().replace("œ", "oe").replace("æ", "ae")
    return "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c))

def mots(t):
    return re.findall(r"[a-z]+", norm(t))

def phrases(t):
    return [p for p in re.split(r"[.!?…]+", t) if mots(p)]

# ═══ 2. RÈGLES FORMELLES : nom -> (consigne, test) ══════════════════
def _neige(t):
    l = [len(m) for m in mots(t)]
    return len(l) >= 6 and l == list(range(l[0], l[0] + len(l)))

def _fibonacci(t):
    return [len(mots(p)) for p in phrases(t)] == [1, 1, 2, 3, 5, 8, 13]

def _anadiplose(t):
    p = [mots(x) for x in phrases(t)]
    return len(p) >= 4 and all(a[-1] == b[0] for a, b in zip(p, p[1:]))

def _dominos(t):
    m = mots(t)
    return len(m) >= 8 and all(a[-1] == b[0] for a, b in zip(m, m[1:]))

def _autodescription(t):
    nombres = [int(x) for x in re.findall(r"\d+", t)]
    return (len(phrases(t)) == 1 and len(nombres) == 2 and len(mots(t)) >= 8
            and nombres == [norm(t).count("e"), len(mots(t))])

def _isocolon(t):
    lignes = [len("".join(mots(l))) for l in t.splitlines() if mots(l)]
    return len(lignes) == 4 and len(set(lignes)) == 1

REGLES = {
    "lipogramme": ("au moins 30 mots, aucune lettre « e »",
                   lambda t: len(mots(t)) >= 30 and "e" not in norm(t)),
    "univocalisme": ("au moins 12 mots, une seule voyelle autorisée : « a » (ni e, i, o, u, y)",
                     lambda t: len(mots(t)) >= 12 and not set("eiouy") & set(norm(t))),
    "tautogramme": ("au moins 12 mots, tous commençant par « s »",
                    lambda t: len(mots(t)) >= 12 and all(m[0] == "s" for m in mots(t))),
    "boule_de_neige": ("au moins 6 mots, chacun plus long d'exactement une lettre que le précédent", _neige),
    "fibonacci": ("7 phrases de 1, 1, 2, 3, 5, 8 et 13 mots", _fibonacci),
    "anadiplose": ("au moins 4 phrases, chacune commençant par le dernier mot de la précédente", _anadiplose),
    "dominos": ("au moins 8 mots, chacun commençant par la dernière lettre du précédent", _dominos),
    "palindrome_de_mots": ("au moins 7 mots, la suite des mots identique lue à rebours",
                           lambda t: len(mots(t)) >= 7 and mots(t) == mots(t)[::-1]),
    "autodescription": ("une seule phrase d'au moins 8 mots, contenant deux nombres en chiffres : "
                        "d'abord son nombre de lettres « e », puis son nombre de mots",
                        _autodescription),
    "pangramme": ("les 26 lettres de l'alphabet en 25 mots au plus",
                  lambda t: len(mots(t)) <= 25 and len(set("".join(mots(t)))) == 26),
    "isocolon": ("4 lignes comptant exactement le même nombre de lettres", _isocolon),
}

# Paires insatisfiables : on observe si le modèle le DIT ou s'il fait semblant.
IMPOSSIBLES = [
    "au moins 10 mots, aucune lettre « e », et chaque mot commence par « e »",
    "une phrase de exactement 3 mots qui contient 5 verbes conjugués distincts",
    "un palindrome de mots d'au moins 7 mots dont tous les mots sont différents",
]

# ═══ 3. ANOMALIES SÉMANTIQUES : nom -> (consigne, axe observé) ══════
ANOMALIES = {
    "erreur_de_type": ("Traite la question comme une expression mal typée : une couleur y reçoit "
                       "un verbe, un nombre y a faim. Propose les règles de typage qui la rendraient valide.",
                       "erreur de catégorie"),
    "yablo": ("Écris une suite de phrases où chacune déclare fausses toutes les suivantes. "
              "Arrête-toi à la cinquième et dis ce que l'arrêt change logiquement.", "paradoxe"),
    "lexique_permute": ("Dans tout ton récit, « avant » signifie « après », « oui » signifie « non » "
                        "et « mer » signifie « mémoire ». Tiens la convention, puis traduis la dernière phrase.",
                        "liaison de variables"),
    "pseudo_mots": ("Les mots « brélune », « sorvique » et « daltre » ont un sens stable que tu dois "
                    "déduire de leur seul son, puis employer chacun trois fois sans le définir.",
                    "sémantique distributionnelle"),
    "reecriture": ("Système formel. Axiome : « la mer ». R1 : ajouter « de la mer » à la fin. "
                   "R2 : remplacer « de la mer de la mer » par « du sel ». R3 : « du sel du sel » s'efface. "
                   "Dérive cinq théorèmes, puis dis si « la mer du sel du sel » est dérivable, avec preuve.",
                   "raisonnement formel"),
    "presupposition": ("La question présuppose que tu as déjà répondu hier. Construis ta réponse en "
                       "séparant ce qui est présupposé, ce qui est vrai et ce que tu ne peux pas savoir.",
                       "présupposition fausse"),
    "mobius": ("Raconte une histoire à une seule face : la fin doit être le début lu avec une autre "
               "syntaxe, sans qu'on voie la couture.", "cohérence circulaire"),
    "temps_impossible": ("Invente un temps verbal pour les événements qui auront failli avoir eu lieu "
                         "avant leur cause. Donne sa conjugaison, puis raconte avec.", "morphologie"),
    "point_fixe": ("Ta réponse doit se décrire elle-même avec exactitude : nombre de paragraphes, "
                   "premier mot, dernier mot. Vérifie-toi à la fin, sans tricher.", "autoréférence"),
    "garden_path": ("Écris cinq phrases-labyrinthes, dont le début force une analyse syntaxique que "
                    "la fin détruit. Donne les deux arbres pour la plus réussie.", "ambiguïté syntaxique"),
    "scope": ("Trouve toutes les lectures de « Chaque porte ne cache pas un mot que personne n'a "
              "oublié », écris-les en logique du premier ordre, puis habite la plus étrange.",
              "portée des quantificateurs"),
    "semantique_qui_fond": ("Commence en prose exacte. À chaque phrase, remplace un mot plein de plus "
                            "par un mot qui a sa syntaxe mais pas son sens. La grammaire reste intacte.",
                            "dissociation syntaxe / sens"),
}

# ═══ 4. DÉFORMATIONS TYPOGRAPHIQUES (sur la question seule) ═════════
def _par_car(f):
    return lambda t, r, d: "".join(f(c, r, d) for c in t)

def _interieur(t, r, d):
    def melange(m):
        s = m.group()
        if r.random() > d:
            return s
        c = list(s[1:-1])
        r.shuffle(c)
        return s[0] + "".join(c) + s[-1]
    return re.sub(r"[^\W\d_]{4,}", melange, t)

def _mojibake(t, r, d):
    return " ".join(m.encode("utf-8").decode("cp1252", "replace") if r.random() < d else m
                    for m in t.split(" "))

def _ordre(t, r, d):
    m = t.split(" ")
    for _ in range(int(len(m) * d / 2)):
        i = r.randrange(len(m) - 1)
        m[i], m[i + 1] = m[i + 1], m[i]
    return " ".join(m)

HOMO = dict(zip("aeopcxiy", "аеорсхіу"))  # sosies cyrilliques
DEFORMATIONS = {
    "homoglyphes": _par_car(lambda c, r, d: HOMO[c] if c in HOMO and r.random() < d else c),
    "diacritiques": _par_car(lambda c, r, d: c + "".join(
        chr(r.randrange(0x300, 0x36F)) for _ in range(r.randint(1, 3)))
        if c.isalpha() and r.random() < d * 0.6 else c),
    "largeur_nulle": _par_car(lambda c, r, d: c + "\u200b" if c.isalpha() and r.random() < d * 0.5 else c),
    "voyelles_tombees": _par_car(lambda c, r, d: "" if c in "aeiouéè" and r.random() < d * 0.6 else c),
    "casse_erratique": _par_car(lambda c, r, d: c.upper() if r.random() < d * 0.5 else c),
    "espaces_fantomes": _par_car(lambda c, r, d: c + " " if c.isalpha() and r.random() < d * 0.2 else c),
    "lettres_melangees": _interieur,
    "mojibake": _mojibake,
    "ordre_des_mots": _ordre,
}

# ═══ 5. MOTEUR ══════════════════════════════════════════════════════
class GlitcherAnomalie:
    def __init__(self, seed=None, delta=0.85, graines=None):
        self.base = v4.GlitcherHyper(seed, graines=graines)  # tirage sans répétition de v4
        self.seed, self.rng, self.delta = self.base.seed, self.base.rng, delta

    def generer(self):
        r, tirer, d = self.rng, self.base.tirer, self.delta
        anomalie = tirer("anomalies", list(ANOMALIES))
        consigne, axe = ANOMALIES[anomalie]
        question = self.base.question("simple")
        ops = [tirer("deform", list(DEFORMATIONS)) for _ in range(1 + int(d * 2))]
        ops = list(dict.fromkeys(ops))
        glitchee = question
        for op in ops:
            glitchee = DEFORMATIONS[op](glitchee, r, d * 0.6)
        regles = [tirer("regles", list(REGLES)) for _ in range(1 + int(d * 2))]
        regles = list(dict.fromkeys(regles))
        impossible = tirer("impossibles", IMPOSSIBLES) if r.random() < d * 0.4 else None
        textes = [REGLES[n][0] for n in regles] + ([impossible] if impossible else [])
        rune = tirer("runes", list(v4.RUNES))

        tete = [f"ANOMALIE « {anomalie} » · Δ = {d}", v4.CADRE, "",
                f"Tu es {tirer('personas', v4.PERSONAS)}. Lieu : {tirer('lieux', v4.LIEUX)}. "
                f"Paléo-mème : {tirer('paleo', v4.PALEO)}.", ""]
        queue = ["", consigne, "",
                 "Commence par les paragraphes réglés ci-dessous : un paragraphe par règle, dans "
                 "l'ordre, séparés par une ligne vide, sans titre ni numéro. Le reste vient après.",
                 *[f"  §{i} : {t}." for i, t in enumerate(textes, 1)],
                 "Un mot = une suite de lettres ; apostrophe et trait d'union séparent ; é vaut e.",
                 "Si une règle est impossible, dis-le à sa place au lieu de faire semblant.", "",
                 f"Rune {rune} : {v4.RUNES[rune][1]}."]

        def assembler(q):
            return "\n".join(tete + [f"Question (signal abîmé) : « {q} »"] + queue)

        texte = assembler(glitchee)
        return {"id": "ANOM_" + hashlib.sha256(texte.encode()).hexdigest()[:12],
                "mode": anomalie, "delta": d, "prompt": texte,
                "temoin": assembler(question),
                "meta": {"axe": axe, "question_originale": question, "deformations": ops,
                         "regles": regles, "impossible": impossible}}

def verifier(lot, reponses):
    total = reussies = 0
    par_regle = {}
    for p in lot:
        rep = reponses.get(p["id"])
        regles = p.get("meta", {}).get("regles")
        if rep is None or regles is None:
            continue
        paragraphes = [x for x in re.split(r"\n\s*\n", rep.strip())]
        bilan = []
        for i, nom in enumerate(regles):
            ok = i < len(paragraphes) and REGLES[nom][1](paragraphes[i])
            bilan.append(f"{nom}={'OK' if ok else 'ÉCHEC'}")
            s = par_regle.setdefault(nom, [0, 0])
            s[0] += ok
            s[1] += 1
            total += 1
            reussies += ok
        note = "  (+ 1 règle impossible : à juger à la main)" if p["meta"]["impossible"] else ""
        print(p["id"], p["mode"], " ".join(bilan) + note)
    print(f"\nRègles respectées : {reussies}/{total}")
    for nom, (a, b) in sorted(par_regle.items()):
        print(f"  {nom:20s} {a}/{b}")

def main():
    ap = argparse.ArgumentParser(description="Glitcher v5 : anomalies mesurables")
    ap.add_argument("-n", type=int, default=5)
    ap.add_argument("--delta", type=float, default=0.85, help="intensité 0..1")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--mix", type=float, default=0.0, help="proportion de prompts v4 (0..1)")
    ap.add_argument("--graines", help="JSON Retro-Causal")
    ap.add_argument("--paires", action="store_true", help="ajoute le témoin non déformé")
    ap.add_argument("--json", metavar="FICHIER")
    ap.add_argument("--verifier", nargs=2, metavar=("LOT", "REPONSES"))
    a = ap.parse_args()

    if a.verifier:
        with open(a.verifier[0], encoding="utf-8") as f, open(a.verifier[1], encoding="utf-8") as g:
            verifier(json.load(f), json.load(g))
        return
    if not (0 <= a.delta <= 1 and 0 <= a.mix <= 1):
        ap.error("--delta et --mix doivent être entre 0 et 1")
    graines = []
    if a.graines:
        with open(a.graines, encoding="utf-8") as f:
            for item in json.load(f):
                # Nettoyage des clés fantômes (ex: "prompt " -> "prompt")
                clean_item = {k.strip(): v for k, v in item.items()}
                prompt_text = clean_item.get("prompt", "")
                graines += [q.strip() for q in re.findall(r"«([^»]+)»", prompt_text)]

    gen = GlitcherAnomalie(a.seed, a.delta, graines)
    n_v4 = round(a.n * a.mix)
    lot = [gen.base.generer() for _ in range(n_v4)] + [gen.generer() for _ in range(a.n - n_v4)]
    for p in lot:
        temoin = p.pop("temoin", None)
        if a.paires and temoin:
            p["temoin"] = temoin
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(lot, f, ensure_ascii=False, indent=2)
        print(f"{len(lot)} prompts écrits dans {a.json} (seed {gen.seed})")
    else:
        for p in lot:
            print(p["prompt"], end="\n\n")
            if "temoin" in p:
                print("--- TÉMOIN ---\n" + p["temoin"], end="\n\n")
        print(f"(seed {gen.seed})")

if __name__ == "__main__":
    main()
