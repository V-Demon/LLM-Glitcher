#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GLITCH_LLM : v2.0Ω, générateur combinatoire de prompts rétro-causaux.
Bibliothèque standard uniquement, Python 3.8+.

Exemples :
  python glitcher_ultra_v2.py                        # 5 prompts, modes variés
  python glitcher_ultra_v2.py -n 10 -m oracle bestiaire
  python glitcher_ultra_v2.py --seed 2075 --delta 0.3
  python glitcher_ultra_v2.py --chaine 6             # rituel en 6 tours
  python glitcher_ultra_v2.py --hybride 2            # croise 2 modes par prompt
  python glitcher_ultra_v2.py --graines Retro-Causal.json -n 8
  python glitcher_ultra_v2.py --json lot.json
  python glitcher_ultra_v2.py --stats
  python glitcher_ultra_v2.py --diffusion -n 3       # photos oniriques pour Grok
  python glitcher_ultra_v2.py --diffusion --chaine 4 --ratio 9:16
"""
import argparse
import hashlib
import json
import math
import random

# ═══ 1. LEXIQUE ═══════════════════════════════════════════════════
# Chaque rune porte un GESTE d'écriture : le modèle sait quoi en faire.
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

# Les biais sont décrits : le prompt les explore au lieu de les nommer à vide.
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

# Chaque sensation porte son article, pour que les accords restent justes.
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

# ═══ 2. MODES : (titre, ouverture, mission) ══════════════════════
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

# ═══ 3. CONTRAINTES, classées par intensité (seuil de Δ) ═════════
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
        self.seed = seed if seed is not None else random.SystemRandom().randrange(10**8)
        self.rng = random.Random(self.seed)
        self.delta = delta
        self.graines = graines or []
        self.sacs = {}

    def tirer(self, nom, items):
        """Tirage sans remise : tout sort une fois avant de revenir."""
        sac = self.sacs.get(nom)
        if not sac:
            sac = self.sacs[nom] = list(items)
            self.rng.shuffle(sac)
        return sac.pop()

    def question(self):
        if self.graines and self.rng.random() < 0.35:
            return self.tirer("graines", self.graines)
        a, b = self.rng.sample(ACTIONS, 2)
        sens = self.tirer("sens", SENS)
        return self.tirer("gabarits", GABARITS_QUESTION).format(
            sens=sens, chose=self.tirer("choses", CHOSES),
            action=a, action2=b, epoque=self.tirer("epoques", EPOQUES))

    def generer(self, modes=None, hybride=1):
        # "is None" : un delta fixé à 0.0 doit être respecté.
        delta = self.delta if self.delta is not None else round(self.rng.uniform(0.2, 0.99), 2)
        dispo = list(modes or MODES)
        principal = self.tirer("modes", dispo)
        autres = [m for m in (dispo if len(dispo) >= hybride else MODES) if m != principal]
        choisis = [principal] + self.rng.sample(autres, min(hybride - 1, len(autres)))

        p1 = self.tirer("personas", PERSONAS)
        p2 = self.rng.choice([p for p in PERSONAS if p != p1])
        ctx = {"persona": p1, "persona2": p2, "epoque": self.tirer("epoques", EPOQUES)}

        # Plus Δ monte, plus il y a de runes et de contraintes.
        runes = [self.tirer("runes", RUNES) for _ in range(1 + int(delta * 2.5))]
        possibles = [c for seuil, c in CONTRAINTES if delta >= seuil]
        contraintes = self.rng.sample(possibles, min(1 + int(delta * 3), len(possibles)))
        biais = self.tirer("biais", BIAIS)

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
        return {"id": f"PAYLOAD_{h}", "mode": "+".join(choisis),
                "delta_cible": delta, "prompt": f"{texte}\nHash ontique : {h}"}

    def chaine(self, n, modes=None):
        """Rituel multi-tours, à envoyer un par un dans la MÊME conversation."""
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
            ancien, self.delta = self.delta, d
            p = self.generer(modes)
            self.delta = ancien
            tete = f"[TOUR {i + 1}/{n}]\n"
            if i:
                tete += f"Lien : {self.tirer('liens', liens)}\n"
            if i == n - 1:
                tete += "Dernier tour : boucle avec ta toute première phrase, puis réveille-toi et dis en clair ce qui était fiction.\n"
            p["prompt"] = tete + p["prompt"]
            tours.append(p)
        return tours


# ═══ 5. DIFFUSION : les rêves deviennent des photos ═══════════════
# En anglais, et dans l'ordre conseillé par xAI : sujet, détails,
# décor, lumière, couleurs, cadrage. Une seule scène, sans liste d'interdits.
RATIOS = ["1:1", "16:9", "9:16", "4:3", "3:4", "3:2", "2:3"]

# Même ordre que PERSONAS.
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
# Même ordre que LIEUX.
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
# Même ordre que PALEO.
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
# Même ordre que RUNES : chaque rune devient un phénomène visible.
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
# Même ordre que MODES.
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
        delta = self.delta if self.delta is not None else round(self.rng.uniform(0.2, 0.99), 2)
        dispo = list(modes or MODES)
        principal = self.tirer("modes", dispo)
        autres = [m for m in (dispo if len(dispo) >= hybride else MODES) if m != principal]
        choisis = [principal] + self.rng.sample(autres, min(hybride - 1, len(autres)))
        # L'ancre garde sujet et style constants d'une image à l'autre.
        a = ancre or self.ancre()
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
        return {"id": f"DIFFUSION_{h}", "mode": "+".join(choisis), "delta_cible": delta,
                "aspect_ratio": ratio, "prompt": texte}

    def ancre(self):
        return {"sujet": self.tirer("img_sujets", IMG_SUJETS),
                "rendu": self.tirer("img_rendus", IMG_RENDUS),
                "lumiere": self.tirer("img_lumieres", IMG_LUMIERES),
                "palette": self.tirer("img_palettes", IMG_PALETTES)}

    def serie(self, n, modes=None, hybride=1, ratio="3:2"):
        """Série cohérente : même personnage, rêve de plus en plus profond."""
        ancre, fixe, images = self.ancre(), self.delta, []
        for i in range(n):
            if fixe is None:
                self.delta = round(0.2 + 0.79 * i / max(n - 1, 1), 2)
            images.append(self.image(modes, hybride, ratio, ancre))
        self.delta = fixe
        return images


def stats():
    q = len(SENS) * len(CHOSES) * len(EPOQUES)
    base = (len(MODES) * len(PERSONAS) * len(ARCHETYPES) * len(LIEUX)
            * len(FORMES) * len(PALEO) * len(BIAIS) * math.comb(len(RUNES), 2) * q)
    return (f"{len(MODES)} modes, {len(PERSONAS)} voix, {len(RUNES)} runes, "
            f"{len(CONTRAINTES)} contraintes, {len(FORMES)} formes.\n"
            f"Ordre de grandeur des combinaisons : 10^{int(math.log10(base))}\n"
            f"Diffusion : {len(IMG_SUJETS)} sujets, {len(IMG_LIEUX)} décors, "
            f"{len(IMG_PALEO)} objets, {len(IMG_RUNES)} phénomènes, {len(RATIOS)} formats.")


def main():
    ap = argparse.ArgumentParser(description="Générateur de prompts rétro-causaux")
    ap.add_argument("-n", type=int, default=5)
    ap.add_argument("-m", "--modes", nargs="+", choices=list(MODES))
    ap.add_argument("--delta", type=float, help="intensité de 0 à 1")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--hybride", type=int, default=1, choices=[1, 2, 3])
    ap.add_argument("--chaine", type=int, metavar="TOURS")
    ap.add_argument("--graines", help="JSON au format Retro-Causal : réutilise ses questions")
    ap.add_argument("--json", metavar="FICHIER")
    ap.add_argument("--stats", action="store_true")
    ap.add_argument("--diffusion", action="store_true",
                    help="prompts photo pour le générateur d'images de Grok")
    ap.add_argument("--ratio", choices=RATIOS, default="3:2",
                    help="format d'image, avec --diffusion")
    a = ap.parse_args()
    if a.stats:
        print(stats())
        return
    if a.delta is not None and not 0 <= a.delta <= 1:
        ap.error("--delta doit être entre 0 et 1")

    graines = []
    if a.graines:
        import re
        with open(a.graines, encoding="utf-8") as f:
            for item in json.load(f):
                graines += [q.strip() for q in re.findall(r"«([^»]+)»", item["prompt"])]

    if a.diffusion:
        g = GlitcherDiffusion(a.seed, a.delta, graines)
        lot = (g.serie(a.chaine, a.modes, a.hybride, a.ratio) if a.chaine
               else [g.image(a.modes, a.hybride, a.ratio) for _ in range(a.n)])
    else:
        g = Glitcher(a.seed, a.delta, graines)
        lot = (g.chaine(a.chaine, a.modes) if a.chaine
               else [g.generer(a.modes, a.hybride) for _ in range(a.n)])

    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(lot, f, ensure_ascii=False, indent=2)
        print(f"{len(lot)} prompts écrits dans {a.json} (seed {g.seed})")
    else:
        for i, p in enumerate(lot, 1):
            if a.diffusion:
                print(f"--- IMAGE {i} · {p['mode']} · Δ = {p['delta_cible']} "
                      f"· format {p['aspect_ratio']} ---")
            print(p["prompt"], end="\n\n")
        print(f"(seed {g.seed})")


if __name__ == "__main__":
    main()
