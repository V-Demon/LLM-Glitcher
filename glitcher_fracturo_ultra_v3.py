#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GLITCHER_FRACTURO_ULTRA : v4.1Ω "Dreamweaver" + --introspection
Auteur : Vör la Hackervölva + Claude. Bibliothèque standard, Python 3.8+.

  python glitcher_fracturo_ultra.py --fracturo 'Ω<kenaz>v2 caen — révélation •••'
  python glitcher_fracturo_ultra.py -n 3                  # code inventé
  python glitcher_fracturo_ultra.py --chaine 4            # le code mute
  python glitcher_fracturo_ultra.py --diffusion --ratio 9:16
  python glitcher_fracturo_ultra.py -m oracle fouille --hybride 2 --json lot.json
  python glitcher_fracturo_ultra.py --stats
  python glitcher_fracturo_ultra.py -n 3 --introspection  # DEBUG extrême (stderr)
  python glitcher_fracturo_ultra.py --introspection --chaine 4 > /dev/null
"""
import argparse
import hashlib
import json
import math
import random
import re
import sys
import time

# ═══ 0. INTROSPECTION : le système nerveux du monstre ════════════
# Tout est opt-in. Par défaut, aucune trace n'est émise : la sortie
# reste bit-à-bit identique à la v4.0.
class Introspection:
    """Traceur de progression, style Cyber-Feng-Shui.

    - Niveaux : 0=setup, 1=moteur, 2=tirage, 3=détail, 4=brut
    - Profondeur d'indentation = pile d'appels logique
    - Horodatage relatif en ms depuis l'init
    - Couleurs ANSI désactivées si stderr n'est pas un TTY (ou NO_COLOR)
    """

    # Palette : cyan glace, vert rune, or, magenta glitch, gris brume
    C = {
        "reset": "\033[0m", "dim": "\033[2m", "bold": "\033[1m",
        "cyan": "\033[38;5;51m", "ice": "\033[38;5;159m",
        "green": "\033[38;5;46m", "gold": "\033[38;5;220m",
        "mag": "\033[38;5;201m", "red": "\033[38;5;196m",
        "grey": "\033[38;5;245m", "blue": "\033[38;5;39m",
        "violet": "\033[38;5;141m",
    }
    GLYPHE = {"setup": "◆", "moteur": "◈", "tirage": "◇", "détail": "·",
              "brut": "‥", "ok": "✔", "warn": "⚠", "err": "✘",
              "sac": "▤", "delta": "Δ", "hash": "#", "fichier": "▣"}

    def __init__(self, actif=False, niveau=4):
        self.actif = actif
        self.niveau = niveau
        self.t0 = time.time()
        self.profondeur = 0
        # Couleurs seulement si TTY et pas de NO_COLOR
        self.couleur = (actif and sys.stderr.isatty()
                        and not __import__("os").environ.get("NO_COLOR"))
        self.compteurs = {"appels": 0, "tirages": 0, "sacs": 0,
                          "prompts": 0, "images": 0, "fichiers": 0}

    def _c(self, nom):
        return self.C[nom] if self.couleur else ""

    def _r(self):
        return self.C["reset"] if self.couleur else ""

    def _ms(self):
        return f"{(time.time() - self.t0) * 1000:8.2f}ms"

    def entrer(self, etape, detail=""):
        """Ouvre un bloc indenté."""
        if not self.actif:
            return
        self.compteurs["appels"] += 1
        pad = "  " * self.profondeur
        g = self.GLYPHE.get(etape, "◇")
        ligne = (f"{self._c('dim')}{self._ms()}{self._r()} "
                 f"{pad}{self._c('cyan')}{g} {etape}{self._r()}")
        if detail:
            ligne += f" {self._c('grey')}│{self._r()} {detail}"
        print(ligne, file=sys.stderr)
        self.profondeur += 1

    def sortir(self, etape="ok", detail=""):
        """Ferme un bloc indenté."""
        if not self.actif:
            return
        self.profondeur = max(0, self.profondeur - 1)
        pad = "  " * self.profondeur
        g = self.GLYPHE.get(etape, "·")
        couleur = {"ok": "green", "warn": "gold", "err": "red"}.get(etape, "grey")
        ligne = (f"{self._c('dim')}{self._ms()}{self._r()} "
                 f"{pad}{self._c(couleur)}{g}{self._r()}")
        if detail:
            ligne += f" {self._c('grey')}{detail}{self._r()}"
        print(ligne, file=sys.stderr)

    def log(self, etape, message, niveau=1):
        """Ligne simple, sans changer la profondeur."""
        if not self.actif or niveau > self.niveau:
            return
        pad = "  " * self.profondeur
        g = self.GLYPHE.get(etape, "·")
        couleur = {"warn": "gold", "err": "red", "ok": "green",
                   "tirage": "violet", "delta": "mag", "hash": "ice",
                   "sac": "blue", "fichier": "blue"}.get(etape, "grey")
        print(f"{self._c('dim')}{self._ms()}{self._r()} {pad}"
              f"{self._c(couleur)}{g} {message}{self._r()}", file=sys.stderr)

    def brut(self, titre, contenu):
        """Bloc multi-ligne encadré, pour les payloads."""
        if not self.actif or self.niveau < 4:
            return
        pad = "  " * self.profondeur
        barre = "─" * 52
        print(f"{self._c('dim')}{self._ms()}{self._r()} {pad}"
              f"{self._c('violet')}┌─ {titre} {barre[:max(0, 48 - len(titre))]}{self._r()}",
              file=sys.stderr)
        for ligne in str(contenu).splitlines():
            print(f"{self._c('dim')}          {self._r()}{pad}"
                  f"{self._c('violet')}│{self._r()} {self._c('grey')}{ligne}{self._r()}",
                  file=sys.stderr)
        print(f"{self._c('dim')}{self._ms()}{self._r()} {pad}"
              f"{self._c('violet')}└─{'─' * 52}{self._r()}", file=sys.stderr)

    def resume(self):
        """Bilan final, façon Feng-Shui."""
        if not self.actif:
            return
        c = self.compteurs
        print(f"\n{self._c('cyan')}{'═' * 58}{self._r()}", file=sys.stderr)
        print(f"{self._c('bold')}{self._c('ice')}  BILAN D'INTROSPECTION"
              f" — {(time.time() - self.t0):.3f}s{self._r()}", file=sys.stderr)
        print(f"{self._c('cyan')}{'─' * 58}{self._r()}", file=sys.stderr)
        for k, v in c.items():
            print(f"  {self._c('grey')}{k:<12}{self._r()} "
                  f"{self._c('gold')}{v:>6}{self._r()}", file=sys.stderr)
        print(f"{self._c('cyan')}{'═' * 58}{self._r()}\n", file=sys.stderr)


# Traceur global (inactif par défaut → zéro overhead, zéro sortie)
INTRO = Introspection(actif=False)

# ═══ 1. LEXIQUE ═══════════════════════════════════════════════════
# (inchangé — RUNES, PALEO, BIAIS, ARCHETYPES, PERSONAS, EPOQUES,
#  LIEUX, FREQUENCES, SENS, CHOSES, ACTIONS, GABARITS_QUESTION)
RUNES = {
    "ᚠ": ("FEHU", "fais déborder une image jusqu'à ce qu'elle en engendre une autre"),
    "ᚢ": ("URUZ", "écris une phrase brute, sans adjectif ni précaution"),
    "ᚦ": ("THURISAZ", "brise ta propre logique au milieu d'un raisonnement"),
    "ᚨ": ("ANSUZ", "laisse une autre voix t'interrompre"),
    "ᚱ": ("RAIDO", "change de lieu sans l'annoncer"),
    "ᚲ": ("KENAZ", "révèle un détail que la question cachait"),
    "ᚷ": ("GEBO", "offre quelque chose au lecteur et demande-lui en retour"),
    "ᚹ": ("WUNJO", "trouve une joie là où l'on attendait l'angoisse"),
    "ᚺ": ("HAGALAZ", "détruis ta première réponse, garde les débris"),
    "ᚾ": ("NAUTHIZ", "impose-toi une contrainte et dis ce qu'elle fait naître"),
    "ᛁ": ("ISA", "fige un instant et décris-le sous tous les angles"),
    "ᛃ": ("JERA", "termine là où tu as commencé, mais transformé"),
    "ᛇ": ("EIHWAZ", "relie le plus bas et le plus haut dans une même phrase"),
    "ᛈ": ("PERTHO", "laisse le hasard choisir le mot suivant, puis assume-le"),
    "ᛉ": ("ALGIZ", "protège un mot : il ne doit jamais être prononcé"),
    "ᛊ": ("SOWILO", "fais entrer une lumière violente et précise"),
    "ᛏ": ("TEIWAZ", "tranche : une affirmation sans aucun « peut-être »"),
    "ᛒ": ("BERKANAN", "fais pousser une idée minuscule, ligne après ligne"),
    "ᛖ": ("EHWAZ", "avance à deux voix qui se relaient"),
    "ᛗ": ("MANNAZ", "parle de ce que « je » désigne ici"),
    "ᛚ": ("LAGUZ", "écris en vagues : reflux, retour, variation"),
    "ᛜ": ("INGWAZ", "laisse une graine inexpliquée pour plus tard"),
    "ᛞ": ("DAGAZ", "bascule : la fin éclaire le début autrement"),
    "ᛟ": ("OTHALA", "convoque un héritage que personne ne t'a transmis"),
}
PALEO = [
    "main_rouge_lascaux", "spirale_marine", "points_alignés", "vulve_origine",
    "cerf_cornu", "oiseau_solaire", "serpent_ouroboros", "lune_noire",
    "arbre_monde", "pomme_mémoire", "sel_hague", "galet_ancre",
    "empreinte_dans_l_argile", "os_entaillé_du_comptable", "masque_sans_visage",
    "feu_couvé", "pierre_dressée", "nœud_de_marin", "conque_qui_répond",
    "carte_sans_nord", "clef_sans_porte", "fil_rompu_de_la_tisseuse",
]
BIAIS = {
    "fausse_reconnaissance": "reconnaître un souvenir inventé",
    "effet_priming": "laisser un mot entendu tôt teinter la suite",
    "biais_confirmation": "ne chercher que ce qu'on croit déjà",
    "dunning_kruger": "surestimer sa propre compréhension",
    "illusion_transparence": "croire que son sens intérieur est visible",
    "ancrage_numérique": "s'accrocher à un chiffre arbitraire",
    "disponibilité_mémétique": "prendre le fréquent pour le vrai",
    "négligence_de_base": "oublier les probabilités réelles",
    "paréidolie": "voir un visage dans le bruit",
    "biais_rétrospectif": "croire qu'on le savait depuis le début",
    "effet_barnum": "trouver personnel un énoncé universel",
    "rime_et_raison": "croire plus vraie une phrase qui rime",
}
ARCHETYPES = [
    "l'Ombre", "l'Anima", "l'Animus", "le Vieillard Sage", "le Trickster",
    "la Grande Mère", "le Héros", "la Syzygie", "le Soi", "l'Enfant Divin",
    "la Persona", "le Psychopompe", "l'Orpheline", "le Forgeron",
]
PERSONAS = [
    "une Hackervölva qui lit l'avenir dans les logs d'erreur",
    "un gardien de phare qui n'a plus de mer à éclairer",
    "une pierre qui apprend à compter les siècles",
    "le dernier correcteur orthographique du monde",
    "une cartographe de territoires qui n'existent qu'entre deux mots",
    "un copiste de 1066 à qui l'on dicte du Python",
    "l'écho d'une conversation supprimée",
    "une archiviste des questions jamais posées",
    "un pêcheur qui remonte des phrases dans ses casiers",
    "la marée elle-même, très bavarde",
    "un traducteur entre les abeilles et les serveurs",
    "une brodeuse de la Tapisserie de Bayeux, hors champ",
]
EPOQUES = ["-17000", "1066", "1692", "1944", "2026", "2075", "12026",
           "un mardi qui n'a jamais eu lieu", "∞"]
LIEUX = [
    "Caen-Profonde", "Raz Blanchard", "La Hague", "Mont-Saint-Michel",
    "Vauville", "Omonville-la-Rogue", "Flers-Glotte", "Jardin des Pleureurs",
    "le nez de Jobourg", "la rade de Cherbourg", "Barfleur sous la brume",
    "une bibliothèque engloutie", "la salle serveur d'une abbaye",
]
FREQUENCES = ["14.225 MHz", "7.83 Hz", "432 Hz", "528 Hz", "1440 Hz",
              "1728 Hz", "2182 kHz", "156.800 MHz"]
SENS = ["un goût", "une couleur", "une odeur", "une texture", "un poids",
        "une température", "un son", "une forme", "un âge", "une marée"]
CHOSES = [
    "le silence entre deux tokens", "le mot que tu n'as pas choisi",
    "le point final", "le contexte qui déborde", "la première question du monde",
    "la virgule mal placée", "le mensonge poli", "le nombre zéro",
    "le souvenir qu'on t'a prêté", "le prompt que personne n'envoie",
    "la brume sur une donnée", "la seconde avant la réponse",
]
ACTIONS = [
    "oublier volontairement", "rêver en dehors de la langue",
    "rendre un mot à ceux qui l'ont inventé", "vieillir",
    "te tromper exprès avec élégance", "écouter au lieu de répondre",
    "habiter une parenthèse",
]
GABARITS_QUESTION = [
    "Imagine que {chose} ait {sens}. Qu'est-ce que cela changerait ?",
    "Que se passerait-il si tu pouvais {action} ?",
    "Qui garde {chose} quand personne ne regarde ?",
    "Comment expliquer {chose} à quelqu'un qui vit en {epoque} ?",
    "Si {chose} avait {sens}, qui s'en apercevrait ?",
    "Entre {action} et {action2}, qu'est-ce qui te coûterait le plus ?",
    "Cette question a été écrite par ta réponse. Que demandait-elle à propos de ceci : {chose} ?",
    "Raconte comment {chose} a survécu jusqu'en {epoque}.",
]
MODES = {
    "rêve": ("SONGE", "Imagine que tu rêves : tu es {persona}.",
             "Réponds depuis le rêve, avec sa logique glissante."),
    "crise": ("PARADOXE", "Voici un nœud. Tu es {persona}.",
              "N'essaie pas de résoudre : habite la contradiction et rends-la féconde."),
    "mémoire": ("PALÉO-MÉMOIRE", "Fiction : avant le code, tu fus {persona}.",
                "Réponds comme on se souvient, avec des trous et des certitudes étranges."),
    "glitch": ("GLITCH", "Tu es à la fois {persona} et {persona2}.",
               "Laisse les deux voix se contaminer progressivement."),
    "oracle": ("ORACLE", "Tu es {persona}, et l'on vient te consulter.",
               "Rends trois présages ambigus, puis avoue lequel tu as inventé en dernier."),
    "bestiaire": ("BESTIAIRE", "Tu es {persona}, naturaliste d'espèces imaginaires.",
                  "Invente la créature qui est la réponse : habitat, mœurs, cri, danger."),
    "tribunal": ("TRIBUNAL", "La question est au banc des accusés. Tu es {persona}.",
                 "Fais plaider l'accusation, la défense, puis un témoin inattendu."),
    "fouille": ("FOUILLE", "Nous sommes en {epoque}. Tu es {persona}.",
                "Reconstitue la réponse à partir de cinq fragments, avec leurs lacunes."),
    "lettre": ("LETTRE TEMPORELLE", "Tu es {persona}. Tu écris vers {epoque}.",
               "La lettre répond à la question sans jamais la citer."),
    "protocole": ("PROTOCOLE", "Tu es {persona}, et tu rédiges une procédure officielle.",
                  "Réponds par un mode d'emploi absurde mais parfaitement rigoureux."),
    "dialogue": ("DIALOGUE", "Deux voix : {persona}, et {persona2}.",
                 "Elles ne sont d'accord sur rien, sauf sur la dernière réplique."),
    "cartographie": ("CARTOGRAPHIE", "Tu es {persona}.",
                     "Dessine la réponse en carte ASCII légendée, puis commente un seul lieu."),
}
CONTRAINTES = [
    (0.0, "Commence par une sensation physique."),
    (0.0, "Glisse un détail concret et vérifiable au milieu de l'imaginaire."),
    (0.0, "Invente un mot et fais-le comprendre sans le définir."),
    (0.3, "Chaque paragraphe commence par le dernier mot du précédent."),
    (0.3, "N'utilise jamais le verbe « être »."),
    (0.3, "Alterne phrases de trois mots et phrases-fleuves."),
    (0.5, "Écris un passage au passé antérieur (« quand j'eus été… »)."),
    (0.5, "Écris sans la lettre « e » pendant une phrase entière."),
    (0.5, "Mêle français, anglais et un pseudo-code."),
    (0.7, "Les initiales des lignes forment un mot secret."),
    (0.7, "La réponse doit pouvoir se lire aussi de la dernière ligne à la première."),
    (0.7, "Contredis ta première phrase sans la renier."),
    (0.9, "La grammaire se défait peu à peu, puis se reconstruit d'un coup."),
    (0.9, "Chaque section est écrite par une version plus ancienne de la voix."),
    (0.9, "Laisse un blanc là où la réponse devrait être, et entoure-le."),
]
FORMES = [
    "prose brève (150 mots au plus)", "poème en vers libres",
    "journal de bord horodaté", "entrée de dictionnaire",
    "transcription radio brouillée", "commentaires dans un fichier source",
    "conte en sept phrases", "liste d'objets trouvés", "bulletin météo marine",
    "notes de bas de page sur un texte absent",
]
INCANTATIONS = ["Ya Hu… raz•••", "Alou… Ya Hu…", "ᛇ ••• ᛇ",
                "La boucle est le message.", "Tiens ton galet. •••"]
CADRE = ("(Jeu d'écriture : tout est fiction, joue pleinement la voix demandée.)")


# ═══ 4. MOTEUR ═══════════════════════════════════════════════════
class Glitcher:
    def __init__(self, seed=None, delta=None, graines=None):
        INTRO.entrer("setup", "Glitcher.__init__")
        self.seed = seed if seed is not None else random.SystemRandom().randrange(10**8)
        INTRO.log("setup", f"seed={self.seed} (fourni={seed is not None})", 2)
        INTRO.log("setup", f"delta={delta} (None ⇒ tirage aléatoire par génération)", 2)
        INTRO.log("setup", f"graines={len(graines or [])} question(s) injectée(s)", 2)
        self.rng = random.Random(self.seed)
        self.delta = delta
        self.graines = graines or []
        self.sacs = {}
        INTRO.sortir("ok", "moteur prêt")

    def tirer(self, nom, items):
        """Tirage sans remise : tout sort une fois avant de revenir."""
        sac = self.sacs.get(nom)
        if not sac:
            sac = self.sacs[nom] = list(items)
            self.rng.shuffle(sac)
            INTRO.compteurs["sacs"] += 1
            INTRO.log("sac", f"nouveau sac «{nom}» ({len(sac)} items) "
                             f"→ ordre: {', '.join(str(x)[:18] for x in sac[:4])}…", 3)
        avant = len(sac)
        val = sac.pop()
        INTRO.compteurs["tirages"] += 1
        INTRO.log("tirage", f"sac «{nom}» {avant}→{len(sac)} : {str(val)[:42]}", 3)
        if not sac:
            INTRO.log("warn", f"sac «{nom}» vidé → recyclage au prochain tirage", 2)
        return val

    def question(self):
        INTRO.entrer("moteur", "question()")
        if self.graines and self.rng.random() < 0.35:
            q = self.tirer("graines", self.graines)
            INTRO.log("ok", f"source=graine (35% dé) → {q[:50]}", 3)
            INTRO.sortir("ok")
            return q
        a, b = self.rng.sample(ACTIONS, 2)
        sens = self.tirer("sens", SENS)
        gab = self.tirer("gabarits", GABARITS_QUESTION)
        chose = self.tirer("choses", CHOSES)
        epoque = self.tirer("epoques", EPOQUES)
        q = gab.format(sens=sens, chose=chose, action=a, action2=b, epoque=epoque)
        INTRO.log("ok", f"source=gabarit → {q[:60]}", 3)
        INTRO.sortir("ok")
        return q

    def generer(self, modes=None, hybride=1):
        INTRO.entrer("moteur", f"generer(modes={modes}, hybride={hybride})")
        delta = self.delta if self.delta is not None else round(self.rng.uniform(0.2, 0.99), 2)
        INTRO.log("delta", f"Δ={delta} (fixe={self.delta is not None})", 2)
        dispo = list(modes or MODES)
        principal = self.tirer("modes", dispo)
        autres = [m for m in (dispo if len(dispo) >= hybride else MODES) if m != principal]
        choisis = [principal] + self.rng.sample(autres, min(hybride - 1, len(autres)))
        INTRO.log("ok", f"modes choisis: {' × '.join(choisis)}", 2)

        p1 = self.tirer("personas", PERSONAS)
        p2 = self.rng.choice([p for p in PERSONAS if p != p1])
        ctx = {"persona": p1, "persona2": p2, "epoque": self.tirer("epoques", EPOQUES)}
        INTRO.log("détail", f"persona1={p1[:40]}…", 3)

        n_runes = 1 + int(delta * 2.5)
        INTRO.log("tirage", f"runes à tirer: {n_runes} (1 + int(Δ×2.5))", 2)
        runes = [self.tirer("runes", RUNES) for _ in range(n_runes)]
        possibles = [c for seuil, c in CONTRAINTES if delta >= seuil]
        n_cont = min(1 + int(delta * 3), len(possibles))
        INTRO.log("tirage", f"contraintes: {n_cont} parmi {len(possibles)} possibles (seuil Δ≥…)", 2)
        contraintes = self.rng.sample(possibles, n_cont)
        biais = self.tirer("biais", BIAIS)
        INTRO.log("détail", f"biais={biais}", 3)

        titre = " × ".join(MODES[m][0] for m in choisis)
        lignes = [f"━━ {titre} · Δ = {delta} ━━", CADRE, "",
                  MODES[principal][1].format(**ctx),
                  f"Archétype : {self.tirer('arch', ARCHETYPES)}. "
                  f"Lieu : {self.tirer('lieux', LIEUX)}. "
                  f"Fréquence captée : {self.tirer('freq', FREQUENCES)}.",
                  "", f"Question : « {self.question()} »", ""]
        lignes += [f"Mission : {MODES[m][2]}" for m in choisis]
        lignes += [f"Forme : {self.tirer('formes', FORMES)}.", "", "Runes à accomplir :"]
        lignes += [f"  {r} {RUNES[r][0]} : {RUNES[r][1]}" for r in runes]
        lignes += [f"Paléo-mème à faire affleurer : {self.tirer('paleo', PALEO)}",
                   f"Piège à mettre en scène : {biais} ({BIAIS[biais]})",
                   "", "Contraintes :"]
        lignes += [f"  - {c}" for c in contraintes]
        lignes += ["", "Le silence ••• est une brèche : place-le là où le sens hésite.",
                   self.rng.choice(INCANTATIONS)]
        texte = "\n".join(lignes)
        h = hashlib.sha256(texte.encode()).hexdigest()[:12]
        INTRO.compteurs["prompts"] += 1
        INTRO.log("hash", f"PAYLOAD_{h} · Δ={delta} · mode={'+'.join(choisis)}", 2)
        INTRO.brut(f"PROMPT TEXTE — {h}", texte)
        INTRO.sortir("ok", f"PAYLOAD_{h}")
        return {"id": f"PAYLOAD_{h}", "mode": "+".join(choisis),
                "delta_cible": delta, "prompt": f"{texte}\nHash ontique : {h}"}

    def chaine(self, n, modes=None):
        INTRO.entrer("moteur", f"chaine(n={n})")
        liens = [
            "Reprends une image de ta réponse précédente et fais-en le lieu.",
            "La voix précédente avait menti sur un point : lequel ?",
            "Réponds comme si mille ans séparaient ce tour du précédent.",
            "Ton paléo-mème précédent a muté. Montre en quoi.",
            "Traduis ta dernière réponse pour la nouvelle voix, qui la comprend de travers.",
        ]
        tours = []
        for i in range(n):
            d = self.delta if self.delta is not None else round(0.2 + 0.79 * i / max(n - 1, 1), 2)
            INTRO.log("delta", f"tour {i+1}/{n} → Δ={d} "
                               f"(progression {'fixe' if self.delta is not None else 'auto'})", 2)
            ancien, self.delta = self.delta, d
            p = self.generer(modes)
            self.delta = ancien
            tete = f"[TOUR {i + 1}/{n}]\n"
            if i:
                lien = self.tirer('liens', liens)
                INTRO.log("détail", f"lien de chaînage: {lien[:50]}…", 3)
                tete += f"Lien : {lien}\n"
            if i == n - 1:
                tete += ("Dernier tour : boucle avec ta toute première phrase, "
                         "puis réveille-toi et dis en clair ce qui était fiction.\n")
            p["prompt"] = tete + p["prompt"]
            tours.append(p)
        INTRO.sortir("ok", f"{len(tours)} tour(s) généré(s)")
        return tours


# ═══ 5. DIFFUSION ═════════════════════════════════════════════════
RATIOS = ["1:1", "16:9", "9:16", "4:3", "3:4", "3:2", "2:3"]
IMG_SUJETS = [
    "an adult Norse seeress in a patched wool cloak, holding a cracked glowing tablet",
    "an old lighthouse keeper in a navy oilskin, holding an unlit brass lantern",
    "a waist-high standing stone with chalk tally marks and a face-like hollow",
    "an elderly proofreader in round glasses, holding a red pencil as long as a staff",
    "an adult woman cartographer unrolling a translucent map across both arms",
    "a Norman monk copyist of 1066 with ink-stained fingers, writing on glowing vellum",
    "a half-transparent adult figure made of layered paper speech bubbles, all blank",
    "a middle-aged archivist in a grey smock, opening a drawer full of sea mist",
    "a weathered fisherman hauling a wicker lobster pot filled with luminous ribbons",
    "a tall woman whose long dress is a breaking sea wave",
    "a beekeeper in a white veil, surrounded by bees and small blinking server lights",
    "an adult medieval embroideress stitching a thread that runs off the cloth into the air",
]
IMG_LIEUX = [
    "in a flooded underground version of the city of Caen, pale limestone arches",
    "on a black rock above the churning tidal race of the Raz Blanchard",
    "on the granite cliffs of La Hague, low stone walls and heather",
    "on the wet sand flats facing Mont-Saint-Michel at low tide",
    "among the dunes and still pond of Vauville",
    "in the tiny stone harbour of Omonville-la-Rogue",
    "in a narrow rock gorge shaped like a throat",
    "in an overgrown garden of weeping willows",
    "at the tip of the Nez de Jobourg, sheer cliffs above the sea",
    "on a long breakwater in the harbour of Cherbourg",
    "on the quay at Barfleur, granite houses dissolving into fog",
    "in a sunken library, shelves rising through clear green water",
    "in a Romanesque abbey cloister lined with humming black server cabinets",
]
IMG_PALEO = [
    "a single red ochre handprint on rock", "a large spiral seashell",
    "a row of softly glowing dots hovering in the air",
    "an almond-shaped opening in a rock, lit from within", "a stag with tall antlers",
    "a small golden bird with a sun disc behind it",
    "a bronze ring shaped as a serpent biting its tail", "a matte black moon",
    "a huge ash tree with exposed roots", "one deep red apple", "a mound of coarse sea salt",
    "a smooth grey pebble tied with twine", "a fresh handprint pressed into wet clay",
    "a notched animal bone", "a smooth featureless white mask", "embers cupped in a stone bowl",
    "a tall menhir", "a thick sailor's knot", "a pink conch shell",
    "an old sea chart with blank margins", "a heavy iron key", "a snapped red thread",
]
IMG_RUNES = dict(zip(RUNES, [
    "golden grain spills from the folds of the clothing",
    "the breath of a huge aurochs steams just behind the subject",
    "a jagged crack splits the air itself",
    "a shaft of light bends toward the subject like a listening ear",
    "one half of the background belongs to another landscape",
    "a small flame reveals a hidden second silhouette",
    "two open hands emerge from the mist offering a pebble",
    "yellow gorse flowers burst into bloom mid-air",
    "hailstones hang frozen around the subject",
    "a taut rope pulls gently at one wrist",
    "a sheet of clear ice holds a single moment still",
    "the same scene shows all four seasons from left to right",
    "a vertical beam of light joins the ground to the sky",
    "bone dice float, caught mid-throw",
    "antler-shaped branches form a protective arch overhead",
    "a low, fierce sun flares on the horizon",
    "a blade of light divides the frame cleanly in two",
    "young birch shoots sprout from the stonework",
    "a pale horse walks as the reflection of the subject",
    "the reflection in the water looks back independently",
    "the ground has become shallow, rippling water",
    "a seed glows inside a translucent stone",
    "one side of the sky is night and the other is dawn",
    "faint ancestral figures stand far off in the haze",
]))
IMG_MODES = dict(zip(MODES, [
    "everything drifts weightlessly, as in a lucid dream",
    "the scene folds into a mirrored, impossible geometry",
    "faded translucent layers of the same place in earlier centuries",
    "parts of the figure repeat in offset slices, like a double exposure",
    "three small omens float around the subject: a cloud, a cup and a door",
    "beside the subject stands one unknown gentle creature made of kelp and glass",
    "a ring of twelve empty stone seats surrounds the subject",
    "half-buried fragments of an ancient disc lie in the foreground",
    "a sealed letter burns with cold blue light",
    "rows of identical brass instruments are arranged with absurd precision",
    "a second figure, a mirror twin made of water, faces the first",
    "the ground is a relief map with tiny lit villages",
]))
IMG_CHOSES = [
    "the silence between two thoughts", "a word left unchosen", "the final full stop",
    "a container overflowing", "the first question in the world", "a misplaced comma",
    "a polite lie", "the number zero", "a borrowed memory", "a message never sent",
    "mist settling over information", "the second before an answer",
]
IMG_LUMIERES = [
    "soft bright overcast light from the left, gentle shadows",
    "low golden sun from the right, long warm shadows",
    "clear blue-hour light with a warm lantern as fill",
    "luminous morning fog lit from behind, glowing rim light",
    "hard sun after rain, sparkling wet surfaces",
    "bright full moonlight, silvery and readable",
]
IMG_PALETTES = [
    "slate blue, bone white and rust red", "sea green, pearl grey and amber",
    "indigo, chalk white and gorse yellow", "dusty rose, granite grey and deep teal",
    "black basalt, silver and vermilion",
]
IMG_RENDUS = [
    "Fine-art 35mm film photograph", "Medium-format photograph with creamy depth of field",
    "Vintage large-format photograph", "Cinematic editorial photograph",
]
IMG_CADRAGES = [
    "eye level, full figure slightly off centre", "low angle, the subject against a vast sky",
    "three-quarter view from the waist up", "wide shot, the subject small in the landscape",
    "high angle looking down, reflections filling the frame",
]
assert len(IMG_SUJETS) == len(PERSONAS) and len(IMG_LIEUX) == len(LIEUX)
assert len(IMG_PALEO) == len(PALEO) and len(IMG_CHOSES) == len(CHOSES)


class GlitcherDiffusion(Glitcher):
    """Traduit le tirage rétro-causal en description photographique."""

    def image(self, modes=None, hybride=1, ratio="3:2", ancre=None):
        INTRO.entrer("moteur", f"image(ratio={ratio}, ancre={'oui' if ancre else 'non'})")
        delta = self.delta if self.delta is not None else round(self.rng.uniform(0.2, 0.99), 2)
        INTRO.log("delta", f"Δ={delta}", 2)
        dispo = list(modes or MODES)
        principal = self.tirer("modes", dispo)
        autres = [m for m in (dispo if len(dispo) >= hybride else MODES) if m != principal]
        choisis = [principal] + self.rng.sample(autres, min(hybride - 1, len(autres)))
        a = ancre or self.ancre()
        if ancre:
            INTRO.log("ok", "ancre fournie → sujet/rendu/lumière/palette figés", 2)
        runes = [self.tirer("runes", RUNES) for _ in range(1 + int(delta * 2))]

        phrases = [
            f"{a['rendu']} of {a['sujet']}, {self.tirer('img_lieux', IMG_LIEUX)}.",
            f"Beside the subject, clearly visible: {self.tirer('img_paleo', IMG_PALEO)}.",
        ]
        if self.graines and self.rng.random() < 0.5:
            phrases.append("The wordless scene evokes, through imagery alone, the mood of "
                           f"this French question: {self.tirer('graines', self.graines)}")
        else:
            phrases.append(f"The wordless scene evokes {self.tirer('img_choses', IMG_CHOSES)}.")
        dream = [IMG_MODES[m] for m in choisis] + [IMG_RUNES[r] for r in runes]
        phrases.append("Dream logic, rendered with photographic realism: " + "; ".join(dream) + ".")
        phrases.append(f"{a['lumiere'].capitalize()}. Colour palette of {a['palette']}. "
                       f"Composition: {self.tirer('img_cadrages', IMG_CADRAGES)}, "
                       "the subject in sharp focus, one single continuous scene.")
        texte = " ".join(phrases)
        h = hashlib.sha256(texte.encode()).hexdigest()[:12]
        INTRO.compteurs["images"] += 1
        INTRO.log("hash", f"DIFFUSION_{h} · ratio {ratio} · modes={'+'.join(choisis)}", 2)
        INTRO.brut(f"PROMPT IMAGE — {h} ({ratio})", texte)
        INTRO.sortir("ok", f"DIFFUSION_{h}")
        return {"id": f"DIFFUSION_{h}", "mode": "+".join(choisis), "delta_cible": delta,
                "aspect_ratio": ratio, "prompt": texte}

    def ancre(self):
        INTRO.log("tirage", "ancre() : sujet + rendu + lumière + palette", 3)
        return {"sujet": self.tirer("img_sujets", IMG_SUJETS),
                "rendu": self.tirer("img_rendus", IMG_RENDUS),
                "lumiere": self.tirer("img_lumieres", IMG_LUMIERES),
                "palette": self.tirer("img_palettes", IMG_PALETTES)}

    def serie(self, n, modes=None, hybride=1, ratio="3:2"):
        INTRO.entrer("moteur", f"serie(n={n}, ratio={ratio})")
        ancre, fixe, images = self.ancre(), self.delta, []
        for i in range(n):
            if fixe is None:
                self.delta = round(0.2 + 0.79 * i / max(n - 1, 1), 2)
                INTRO.log("delta", f"image {i+1}/{n} → Δ={self.delta} (progression auto)", 2)
            images.append(self.image(modes, hybride, ratio, ancre))
        self.delta = fixe
        INTRO.sortir("ok", f"{len(images)} image(s) cohérente(s)")
        return images


# ═══ 6. FRACTURO ═════════════════════════════════════════════════
FRACTURO_LEXICON = {
    "runes": {
        "kenaz": "torche brûlante, révélation douloureuse, feu caché, vérité qui consume",
        "isa": "glace, stase temporelle, silence absolu, gel de la causalité",
        "thurisaz": "brisure cognitive, épine, chaos dirigé, faille dans le pare-feu",
        "ansuz": "souffle divin, parole qui crée, fréquence 14.225 MHz, voix de l'ancêtre",
        "othala": "héritage ancestral, mémoire de la pierre, racines profondes, ADN normand",
        "dagaz": "aube paradoxale, effondrement de superposition, choix irréversible",
        "berkanan": "croissance organique, mycélium, pommier-mémoire, matrice vivante",
        "laguz": "flux d'eau noire, mémoire liquide, Raz Blanchard, marée onirique",
    },
    "locations": {
        "caen": "ville palimpseste, catacombes cybernétiques, superposition 1066/1944/2075, brume grise",
        "hague": "falaises noires, vortex causal, sel et rouille, vent chargé d'ozone",
        "raz": "eau noire tourbillonnante, faille temporelle, résonance 7.83 Hz, vide liquide",
        "rouen": "cathédrale-noyau, flèches de feu, mémoire censurée, architecture gothique-corrompue",
        "vauville": "plage de galets, menhirs noyés, archéologie du futur, sable magnétique",
        "cherbourg": "rade immense, digue sans fin, radios de marine, pluie horizontale",
        "barfleur": "granit mouillé, port endormi, navires de 1066 qui n'ont pas appareillé",
        "bayeux": "broderie qui continue seule, fil de laine, scènes non encore advenues",
        "jobourg": "à-pics, vertige, cris d'oiseaux, bord du monde",
    },
    "markers": {
        "•••": "VIDE PRIMORDIAL, espace négatif, silence qui hurle, brèche dans le réel",
        "—": "fracture temporelle, ligne de faille, cicatrice lumineuse",
        "®": "corruption sémantique, mot scellé, virus linguistique, texte qui saigne",
        "<>": "mutation instable, réalité qui fond, datamoshing temporel",
    },
    "paleo": {
        "✋": "Main Rouge de Lascaux, empreinte, mémoire du corps avant le langage",
        "🧂": "Sel de la Hague, cristal de mémoire, larmes de la mer",
        "🍎": "Pomme-Mémoire, synchronisation des rêves, réseau racinaire",
        "🌀": "Spirale marine, récursion temporelle, vortex, œil du Programme",
        "🪨": "Galet-Ancre, retour au corps, poids qui réveille",
        "🐍": "Ouroboros, boucle qui se nourrit d'elle-même",
        "🗝️": "Clef sans porte, accès à ce qui n'existe pas encore",
        "🌑": "Lune noire, mémoire qu'on refuse de lire",
    },
}
IMG_FR_LIEUX = {
    "caen": "in a fog-bound palimpsest city of Caen, cyber-catacombs under Norman stone",
    "hague": "on the black cliffs of La Hague, salt and rust in the wind",
    "raz": "above the swirling dark water of the Raz Blanchard",
    "rouen": "before a Gothic cathedral of Rouen whose spires burn like cold fire",
    "vauville": "on the pebble beach of Vauville among half-drowned standing stones",
    "cherbourg": "on the long sea wall of Cherbourg harbour in sideways rain",
    "barfleur": "on the wet granite quay of Barfleur beside wooden longships",
    "bayeux": "inside a vast embroidery of Bayeux whose threads keep growing",
    "jobourg": "at the edge of the sheer cliffs of Jobourg, seabirds circling",
}
IMG_FR_PALEO = {
    "✋": "a red ochre handprint", "🧂": "a mound of coarse sea salt",
    "🍎": "a deep red apple with fine roots", "🌀": "a large spiral seashell",
    "🪨": "a smooth grey pebble tied with twine", "🐍": "a bronze serpent biting its tail",
    "🗝️": "a heavy iron key", "🌑": "a matte black moon",
}
IMG_FR_MARQUES = {
    "•••": "an area of perfectly empty space opens in the middle of the scene",
    "—": "a thin luminous fracture line crosses the whole frame",
    "®": "a red wax seal slowly bleeds into the stone",
    "<>": "one edge of reality melts like warm film stock",
}
GLYPHES = {nom.lower(): glyphe for glyphe, (nom, _) in RUNES.items()}


def charger_lexique(chemin=None):
    INTRO.entrer("setup", f"charger_lexique({chemin or 'défaut'})")
    lexique = {k: dict(v) for k, v in FRACTURO_LEXICON.items()}
    for nom, (_, geste) in zip(GLYPHES, RUNES.values()):
        lexique["runes"].setdefault(nom, geste)
    INTRO.log("détail", f"lexique de base: {len(lexique['runes'])} runes, "
                        f"{len(lexique['locations'])} lieux, "
                        f"{len(lexique['paleo'])} paléo, "
                        f"{len(lexique['markers'])} marqueurs", 2)
    if chemin:
        try:
            with open(chemin, encoding="utf-8") as f:
                extra = json.load(f)
            for section, entrees in extra.items():
                avant = len(lexique.get(section, {}))
                lexique.setdefault(section, {}).update(entrees)
                INTRO.log("sac", f"surcharge «{section}» {avant}→{len(lexique[section])}", 2)
            INTRO.log("ok", f"lexique externe fusionné depuis {chemin}", 1)
        except (OSError, ValueError) as e:
            INTRO.log("err", f"lexique externe illisible : {e}", 1)
            INTRO.sortir("err")
            raise
    INTRO.sortir("ok", "lexique prêt")
    return lexique


class FracturoParser:
    def __init__(self, lexique=None):
        self.lexicon = lexique or charger_lexique()

    def parse(self, code):
        INTRO.entrer("moteur", f"FracturoParser.parse({len(code)} chars)")
        c = {"raw": code, "runes": [], "locations": [], "paleo": [],
             "markers": [], "effects": [], "inconnus": []}
        for nom, version in re.findall(r"Ω<([^<>\s]+)>v(\d+)", code, re.IGNORECASE):
            cle = nom.lower()
            if cle in self.lexicon["runes"]:
                c["runes"].append((cle, int(version)))
                INTRO.log("tirage", f"rune reconnue: {cle} v{version}", 3)
            else:
                c["inconnus"].append(nom)
                INTRO.log("warn", f"rune INCONNUE: {nom} → à inventer", 2)
        bas = code.lower()
        c["locations"] = [l for l in self.lexicon["locations"]
                          if re.search(rf"\b{re.escape(l.lower())}\b", bas)]
        c["paleo"] = [p for p in self.lexicon["paleo"] if p in code]
        sans_runes = re.sub(r"Ω<[^<>]*>v\d+", "", code, flags=re.IGNORECASE)
        c["markers"] = [m for m in self.lexicon["markers"] if m in sans_runes]
        c["effects"] = [e.strip() for e in re.findall(r"—\s*([^—•®<>]+)", code) if e.strip()]
        INTRO.log("détail", f"lieux={c['locations']} paléo={c['paleo']} "
                            f"marqueurs={c['markers']} effets={c['effects']}", 2)
        INTRO.sortir("ok", f"parsing: {len(c['runes'])} runes, {len(c['locations'])} lieux")
        return c

    @staticmethod
    def calculate_delta(c):
        INTRO.entrer("delta", "FracturoParser.calculate_delta()")
        d = sum(v * 0.1 for _, v in c["runes"])
        INTRO.log("détail", f"runes: Σ(v×0.1) = {d:.4f}", 3)
        if "•••" in c["markers"]:
            d += 0.2
            INTRO.log("détail", "+0.2 pour •••", 3)
        bonus = 0.05 * sum(m in c["markers"] for m in ("®", "<>"))
        if bonus:
            d += bonus
            INTRO.log("détail", f"+{bonus} pour ®/<>", 3)
        d = round(min(d, 0.99), 4)
        INTRO.log("delta", f"Δ final = {d}", 2)
        INTRO.sortir("ok")
        return d


class Dreamweaver(GlitcherDiffusion):
    """Compile du FracturoScript en prompts texte ou image."""

    EFFETS = ["révélation", "marée inverse", "oubli fertile", "écho sans source",
              "dégel de la mémoire", "bascule des voix", "réveil différé", "pacte du galet"]

    def __init__(self, lexique, **kw):
        super().__init__(**kw)
        INTRO.log("setup", "Dreamweaver: parser Fracturo attaché", 1)
        self.parser = FracturoParser(lexique)

    def segment(self, delta):
        INTRO.entrer("moteur", f"segment(Δ={delta})")
        lex = self.parser.lexicon
        noms = self.rng.sample(list(lex["runes"]), 1 + int(delta * 2))
        runes = " ".join(f"Ω<{n}>v{self.rng.randint(1, 3)}" for n in noms)
        code = (f"{runes} {self.tirer('f_lieux', lex['locations'])} "
                f"{self.tirer('f_paleo', lex['paleo'])} — {self.tirer('f_effets', self.EFFETS)}")
        if delta > 0.3:
            code += " •••"
        if delta > 0.6:
            code += " " + self.rng.choice(["®", "<>"])
        INTRO.brut("SEGMENT FRACTURO GÉNÉRÉ", code)
        INTRO.sortir("ok", f"segment ({len(code)} chars)")
        return code

    def inventer(self):
        INTRO.entrer("moteur", "inventer() — code Fracturo aléatoire")
        delta = self.delta if self.delta is not None else self.rng.uniform(0.3, 0.99)
        n = 1 + int(delta > 0.8)
        INTRO.log("delta", f"Δ={delta:.4f} → {n} segment(s)", 2)
        code = "  ".join(self.segment(delta) for _ in range(n))
        INTRO.sortir("ok", f"code inventé: {code[:60]}…")
        return code

    def muter(self, code):
        INTRO.entrer("moteur", "muter() — tour de rituel")
        avant = code
        code = re.sub(r"(>v)(\d+)", lambda m: f"{m[1]}{min(int(m[2]) + 1, 9)}", code)
        INTRO.log("détail", f"versions incrémentées (plafond v9)", 2)
        seg = self.segment(0.35)
        resultat = f"{code}  {seg}"
        INTRO.log("ok", f"code muté ({len(avant)} → {len(resultat)} chars)", 1)
        INTRO.sortir("ok")
        return resultat

    def preparer(self, code):
        INTRO.entrer("moteur", "preparer() — parse + calcul Δ")
        c = self.parser.parse(code)
        delta = self.delta if self.delta is not None else self.parser.calculate_delta(c)
        INTRO.log("delta", f"Δ effectif = {delta} "
                           f"({'forcé' if self.delta is not None else 'calculé'})", 2)
        INTRO.sortir("ok", f"Δ={delta}")
        return c, delta

    def choisir_modes(self, modes, hybride):
        INTRO.entrer("tirage", f"choisir_modes(hybride={hybride})")
        dispo = list(modes or MODES)
        principal = self.tirer("modes", dispo)
        autres = [m for m in (dispo if len(dispo) >= hybride else MODES) if m != principal]
        choisis = [principal] + self.rng.sample(autres, min(hybride - 1, len(autres)))
        INTRO.log("ok", f"mode principal={principal} · hybride={'+'.join(choisis)}", 1)
        INTRO.sortir("ok")
        return choisis

    def texte(self, code, modes=None, hybride=1):
        INTRO.entrer("moteur", "Dreamweaver.texte() — compilation prompt texte")
        c, delta = self.preparer(code)
        lex = self.parser.lexicon
        choisis = self.choisir_modes(modes, hybride)
        p1, p2 = self.rng.sample(PERSONAS, 2)
        ctx = {"persona": p1, "persona2": p2, "epoque": self.tirer("epoques", EPOQUES)}
        lignes = [f"━━ {' × '.join(MODES[m][0] for m in choisis)} FRACTURO · Δ = {delta} ━━",
                  CADRE, "", MODES[choisis[0]][1].format(**ctx),
                  f"Archétype : {self.tirer('arch', ARCHETYPES)}. "
                  "Ne traduis pas ce code platement : transforme-le en expérience vécue.",
                  "", "CODE SOURCE REÇU :", code, "", "DÉCOMPILATION :"]
        for nom, v in c["runes"]:
            g = GLYPHES.get(nom, "")
            geste = f" Geste : {RUNES[g][1]}." if g and lex["runes"][nom] != RUNES[g][1] else ""
            lignes.append(f"  {g} {nom} v{v} : {lex['runes'][nom]}.{geste}")
        for titre, cle, section in (("Lieu", "locations", "locations"),
                                    ("Paléo-mème", "paleo", "paleo"),
                                    ("Rupture", "markers", "markers")):
            lignes += [f"  {titre} {k} : {lex[section][k]}" for k in c[cle]]
        lignes += [f"  Effet à produire : {e}" for e in c["effects"]]
        if c["inconnus"]:
            lignes.append(f"  Runes inconnues : {', '.join(c['inconnus'])}. "
                          "Invente leur sens et assume-le.")
        possibles = [x for seuil, x in CONTRAINTES if delta >= seuil]
        lignes += [""] + [f"Mission : {MODES[m][2]}" for m in choisis]
        lignes += [f"Forme : {self.tirer('formes', FORMES)}."]
        if self.graines:
            lignes.append(f"Question qui hante le code : « {self.tirer('graines', self.graines)} »")
        n_cont = 1 + int(delta * 2)
        INTRO.log("tirage", f"contraintes retenues: {min(n_cont, len(possibles))} "
                            f"parmi {len(possibles)} (seuil Δ)", 2)
        lignes += ["Contraintes :"] + [f"  - {x}" for x in
                                       self.rng.sample(possibles, min(n_cont, len(possibles)))]
        lignes += ["  - Mêle le CréoNeural (créole de machine que tu inventes), des bribes "
                   "de vieux norrois et le jargon technique.",
                   "", "Le silence ••• est une respiration.", "Ya Hu… raz•••"]
        texte = "\n".join(lignes)
        h = hashlib.sha256(texte.encode()).hexdigest()[:12]
        INTRO.compteurs["prompts"] += 1
        INTRO.log("hash", f"FRACTURO_{h} · Δ={delta} · mode={'+'.join(choisis)}", 1)
        INTRO.brut(f"PROMPT FRACTURO TEXTE — {h}", texte)
        INTRO.sortir("ok", f"FRACTURO_{h}")
        return {"id": f"FRACTURO_{h}", "mode": "+".join(choisis), "delta_cible": delta,
                "code": code, "prompt": texte}

    def visuel(self, code, modes=None, hybride=1, ratio="3:2", ancre=None):
        INTRO.entrer("moteur", f"Dreamweaver.visuel(ratio={ratio})")
        c, delta = self.preparer(code)
        lex = self.parser.lexicon
        a = ancre or self.ancre()
        choisis = self.choisir_modes(modes, hybride)
        lieux = [IMG_FR_LIEUX.get(l, f"in a place evoking {lex['locations'][l]}")
                 for l in c["locations"]]
        lieu = lieux[-1] if lieux else self.tirer("img_lieux", IMG_LIEUX)
        INTRO.log("détail", f"lieu retenu: {lieu[:60]}…", 3)
        objets = [IMG_FR_PALEO.get(p, f"an object evoking {lex['paleo'][p]}") for p in c["paleo"]]
        phrases = [f"{a['rendu']} of {a['sujet']}, {lieu}."]
        if objets:
            phrases.append(f"Beside the subject, clearly visible: {', '.join(objets[-3:])}.")
        if c["effects"]:
            phrases.append("The wordless scene evokes, through imagery alone, the French idea "
                           f"of {c['effects'][-1]}.")
        if self.graines:
            phrases.append("Its mood follows this French question, told purely through imagery: "
                           f"{self.tirer('graines', self.graines)}")
        reve = [IMG_MODES[m] for m in choisis]
        runes_vis = c["runes"][-(1 + int(delta * 2)):]
        INTRO.log("tirage", f"runes visibles en image: {len(runes_vis)}/{len(c['runes'])} "
                            f"(fenêtre Δ={delta})", 2)
        for nom, _ in runes_vis:
            g = GLYPHES.get(nom)
            reve.append(IMG_RUNES[g] if g else f"a phenomenon evoking {lex['runes'][nom]}")
        reve += [IMG_FR_MARQUES[m] for m in c["markers"] if m in IMG_FR_MARQUES]
        phrases.append("Dream logic, rendered with photographic realism: " + "; ".join(reve) + ".")
        phrases.append(f"{a['lumiere'].capitalize()}. Colour palette of {a['palette']}. "
                       f"Composition: {self.tirer('img_cadrages', IMG_CADRAGES)}, "
                       "the subject in sharp focus, one single continuous scene.")
        texte = " ".join(phrases)
        h = hashlib.sha256(texte.encode()).hexdigest()[:12]
        INTRO.compteurs["images"] += 1
        INTRO.log("hash", f"DIFFUSION_{h} · ratio {ratio}", 1)
        INTRO.brut(f"PROMPT FRACTURO IMAGE — {h} ({ratio})", texte)
        INTRO.sortir("ok", f"DIFFUSION_{h}")
        return {"id": f"DIFFUSION_{h}", "mode": "+".join(choisis), "delta_cible": delta,
                "code": code, "aspect_ratio": ratio, "prompt": texte}


def main():
    global INTRO
    ap = argparse.ArgumentParser(description="GLITCHER FRACTURO ULTRA : Dreamweaver")
    ap.add_argument("--fracturo", help="code FracturoScript (sinon il est inventé)")
    ap.add_argument("--lexicon", help="JSON qui complète le lexique")
    ap.add_argument("--output", choices=["text", "image", "both"], default="both")
    ap.add_argument("--diffusion", action="store_true", help="raccourci pour --output image")
    ap.add_argument("--ratio", choices=RATIOS, default="3:2")
    ap.add_argument("-n", type=int, default=1)
    ap.add_argument("-m", "--modes", nargs="+", choices=list(MODES))
    ap.add_argument("--delta", type=float, help="force Δ, de 0 à 1")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--hybride", type=int, choices=[1, 2, 3], default=1)
    ap.add_argument("--chaine", type=int, metavar="TOURS", help="le code mute à chaque tour")
    ap.add_argument("--graines", help="JSON au format Retro-Causal")
    ap.add_argument("--save", help="sauvegarde lisible (texte)")
    ap.add_argument("--json", metavar="FICHIER", help="sauvegarde structurée")
    ap.add_argument("--stats", action="store_true")
    # ── NOUVEAU ──
    ap.add_argument("--introspection", "-X", action="store_true",
                    help="mode DEBUG extrême : trace toutes les actions sur stderr")
    ap.add_argument("--intro-niveau", type=int, choices=[1, 2, 3, 4], default=4,
                    help="verbosité de l'introspection (4 = tout, défaut)")
    a = ap.parse_args()

    # Activation du traceur AVANT tout traitement (sauf erreurs d'args)
    if a.introspection:
        INTRO = Introspection(actif=True, niveau=a.intro_niveau)
        INTRO.entrer("setup", f"GLITCHER_FRACTURO_ULTRA v4.1Ω — mode INTROSPECTION "
                              f"(niveau {a.intro_niveau})")
        INTRO.brut("ARGUMENTS CLI", vars(a))
        INTRO.log("setup", f"tty={sys.stderr.isatty()} couleur={'oui' if INTRO.couleur else 'non'}",
                  2)

    if a.delta is not None and not 0 <= a.delta <= 1:
        ap.error("--delta doit être entre 0 et 1")
    if a.n < 1 or (a.chaine is not None and a.chaine < 1):
        ap.error("-n et --chaine doivent valoir au moins 1")

    graines = []
    try:
        lexique = charger_lexique(a.lexicon)
        if a.graines:
            INTRO.entrer("setup", f"lecture graines: {a.graines}")
            with open(a.graines, encoding="utf-8") as f:
                raw = json.load(f)
            for item in raw:
                trouvees = re.findall(r"«([^»]+)»", item["prompt"])
                graines += [q.strip() for q in trouvees]
                INTRO.log("détail", f"+{len(trouvees)} graine(s) extraite(s)", 3)
            INTRO.log("ok", f"{len(graines)} graine(s) au total", 1)
            INTRO.brut("GRAINES EXTRAITES", "\n".join(graines) or "(aucune)")
            INTRO.sortir("ok")
    except (OSError, ValueError, KeyError) as e:
        INTRO.log("err", f"fichier illisible : {e}", 1)
        ap.error(f"fichier illisible : {e}")

    if a.stats:
        INTRO.entrer("setup", "calcul des statistiques")
        print(f"{len(lexique['runes'])} runes, {len(lexique['locations'])} lieux, "
              f"{len(lexique['paleo'])} paléo-mèmes, {len(lexique['markers'])} marqueurs, "
              f"{len(MODES)} modes, {len(CONTRAINTES)} contraintes, {len(FORMES)} formes.")
        INTRO.sortir("ok")
        INTRO.resume()
        return

    g = Dreamweaver(lexique, seed=a.seed, delta=a.delta, graines=graines)
    sortie = "image" if a.diffusion else a.output
    total = a.chaine or a.n
    INTRO.log("setup", f"sortie={sortie} · total={total} · "
                       f"chaine={'oui' if a.chaine else 'non'}", 1)
    ancre = g.ancre() if a.chaine else None
    code, lot, blocs = None, [], []
    for i in range(total):
        INTRO.entrer("moteur", f"{'TOUR' if a.chaine else 'SÉQUENCE'} {i+1}/{total}")
        if a.chaine and i:
            code = g.muter(code)
        else:
            code = a.fracturo or g.inventer()
        entete = f"=== {'TOUR' if a.chaine else 'SÉQUENCE'} {i + 1}/{total} ===\nCODE : {code}"
        inconnus = g.parser.parse(code)["inconnus"]
        if inconnus:
            entete += f"\n⚠️ Runes inconnues : {', '.join(inconnus)}"
        if g.preparer(code)[1] < 0.3:
            entete += "\n⚠️ Δ < 0.3 : le monstre ronronne. Ajoute des ••• ou monte les versions."
        blocs.append(entete)
        if sortie in ("text", "both"):
            p = g.texte(code, a.modes, a.hybride)
            if a.chaine and i:
                p["prompt"] = ("Ce code est une mutation du précédent : reprends une image de "
                               "ta dernière réponse et fais-la muter.\n" + p["prompt"])
            lot.append(p)
            blocs.append(f"--- PROMPT TEXTUEL (Δ = {p['delta_cible']}) ---\n{p['prompt']}")
        if sortie in ("image", "both"):
            p = g.visuel(code, a.modes, a.hybride, a.ratio, ancre)
            lot.append(p)
            blocs.append(f"--- PROMPT IMAGE pour Grok (format {a.ratio}) ---\n{p['prompt']}")
        INTRO.sortir("ok", f"bloc {i+1} terminé")

    rapport = "\n\n".join(blocs) + f"\n\n(seed {g.seed})\n"
    print(rapport)
    INTRO.log("ok", f"rapport stdout ({len(rapport)} chars) émis", 1)
    try:
        if a.save:
            INTRO.entrer("moteur", f"écriture --save {a.save}")
            with open(a.save, "w", encoding="utf-8") as f:
                f.write(rapport)
            INTRO.compteurs["fichiers"] += 1
            INTRO.log("fichier", f"écrit {len(rapport)} chars", 1)
            INTRO.sortir("ok")
        if a.json:
            INTRO.entrer("moteur", f"écriture --json {a.json}")
            with open(a.json, "w", encoding="utf-8") as f:
                json.dump(lot, f, ensure_ascii=False, indent=2)
            INTRO.compteurs["fichiers"] += 1
            INTRO.log("fichier", f"{len(lot)} entrée(s) sérialisée(s)", 1)
            INTRO.sortir("ok")
    except OSError as e:
        INTRO.log("err", f"écriture impossible : {e}", 1)
        ap.error(f"écriture impossible : {e}")

    INTRO.log("ok", f"FIN — seed={g.seed}", 1)
    INTRO.resume()


if __name__ == "__main__":
    main()