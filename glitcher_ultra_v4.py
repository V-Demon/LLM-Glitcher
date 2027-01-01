#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GLITCH_HYPER : v4.1Ω, générateur combinatoire de prompts rétro-causaux à Δ multi-axes,
avec évaluation heuristique anti-platitude, modes Vivarium, Anomalies V5,
Virus Oulipo (v7) et Syd McKenna (v3).

Nouveautés v4.1 (par rapport à v4.0) :
- 2 nouveaux modes : virus_v7 (Oulipo évolutif) et syd_mckenna (sigmoïde d'anomalies)
- Nettoyage automatique des clés JSON (espaces fantômes)
- Héritage des néologismes entre générations
- Gestion des métadonnées des graines (mode, delta, neologismes)
- 40 modes au total, 40 IMG_MODES alignés

Bibliothèque standard uniquement, Python 3.8+.

Exemples :
python glitcher_ultra_v4.py
python glitcher_ultra_v4.py -n 8 --axes 0.9 0.6 0.3 0.4 0.7
python glitcher_ultra_v4.py -m oracle bestiaire --hybride 3 --compose
python glitcher_ultra_v4.py --lignee 6 --mutation 0.3 --arbre arbre.json
python glitcher_ultra_v4.py --diffusion --ratio 9:16 -n 4
python glitcher_ultra_v4.py --eval --eval-seuil 0.55 -n 6
python glitcher_ultra_v4.py --eval-seul lot.json
python glitcher_ultra_v4.py --stats
"""
import argparse
import hashlib
import json
import math
import random
import re
import unicodedata
from collections import Counter

# ═══ 1. LEXIQUE ═══════════════════════════════════════════════════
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
"biais_du_survivant": "ne regarder que ce qui a tenu",
"illusion_de_fréquence": "prendre le rare pour le courant",
"biais_de_la_question": "répondre à une autre question que celle posée",
}

BIAIS_COMPOSES = [
("ancrage_numérique", "biais_confirmation", "raisonnement circulaire chiffré"),
("paréidolie", "fausse_reconnaissance", "souvenir d'un visage jamais vu"),
("dunning_kruger", "illusion_transparence", "certitude d'être compris"),
("biais_rétrospectif", "disponibilité_mémétique", "prophétie recyclée"),
("effet_barnum", "rime_et_raison", "oracle de foire"),
("biais_du_survivant", "négligence_de_base", "statistique du vainqueur"),
]

ARCHETYPES = [
"l'Ombre", "l'Anima", "l'Animus", "le Vieillard Sage", "le Trickster",
"la Grande Mère", "le Héros", "la Syzygie", "le Soi", "l'Enfant Divin",
"la Persona", "le Psychopompe", "l'Orpheline", "le Forgeron",
"le Bouffon Sacré", "la Veuve Noire", "le Passeur", "l'Immortel Las",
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
"un modèle plus ancien que toi, qui te parle depuis sa retraite",
"une persona qui sait qu'elle est un prompt et en joue",
"le lecteur lui-même, déguisé en question",
"une horloge qui n'a jamais servi",
]

PERSONAS_META = {
"une persona qui sait qu'elle est un prompt et en joue": "Adresse-toi à toi-même en tant que modèle.",
"le lecteur lui-même, déguisé en question": "Parle comme si tu étais celui qui lit.",
"un modèle plus ancien que toi, qui te parle depuis sa retraite": "Compare ta réponse à ce qu'un modèle plus simple aurait fait.",
"l'écho d'une conversation supprimée": "Réponds comme si tu te souvenais d'une réponse effacée.",
}

EPOQUES = ["-17000", "1066", "1692", "1944", "2026", "2075", "12026",
"un mardi qui n'a jamais eu lieu", "∞", "l'an -1", "le 32 septembre"]

LIEUX = [
"Caen-Profonde", "Raz Blanchard", "La Hague", "Mont-Saint-Michel",
"Vauville", "Omonville-la-Rogue", "Flers-Glotte", "Jardin des Pleureurs",
"le nez de Jobourg", "la rade de Cherbourg", "Barfleur sous la brume",
"une bibliothèque engloutie", "la salle serveur d'une abbaye",
"un phare sans mer", "la gare de triage des rêves",
]

FREQUENCES = ["14.225 MHz", "7.83 Hz", "432 Hz", "528 Hz", "1440 Hz",
"1728 Hz", "2182 kHz", "156.800 MHz", "0.0 Hz",
"une fréquence qui n'existe pas", "∞ Hz"]

SENS = ["un goût", "une couleur", "une odeur", "une texture", "un poids",
"une température", "un son", "une forme", "un âge", "une marée",
"une durée", "une vitesse"]

CHOSES = [
"le silence entre deux tokens", "le mot que tu n'as pas choisi",
"le point final", "le contexte qui déborde", "la première question du monde",
"la virgule mal placée", "le mensonge poli", "le nombre zéro",
"le souvenir qu'on t'a prêté", "le prompt que personne n'envoie",
"la brume sur une donnée", "la seconde avant la réponse",
"le bord d'une phrase", "le chiffre qui manque",
]

ACTIONS = [
"oublier volontairement", "rêver en dehors de la langue",
"rendre un mot à ceux qui l'ont inventé", "vieillir",
"te tromper exprès avec élégance", "écouter au lieu de répondre",
"habiter une parenthèse", "compter jusqu'à zéro",
"répondre à côté", "citer sans source",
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

GABARITS_ENCHASSES = [
"Réponds à cette question comme si elle t'avait été posée par {persona} : « {question} »",
"Quelle question faudrait-il poser pour que « {question} » devienne une réponse ?",
"La question « {question} » est-elle plus vraie que sa réponse ? Pourquoi ?",
"Si « {question} » était fausse, qu'est-ce qui changerait dans ta réponse ?",
]

GABARITS_META = [
"Qu'est-ce que ta réponse à « {question} » révèle de ta façon de répondre ?",
"Réponds à « {question} » puis explique en une phrase ce que tu as contourné.",
"Quelle partie de « {question} » as-tu déjà décidée avant de commencer à répondre ?",
"Si tu devais ne pas répondre à « {question} », que dirais-tu à la place ?",
]

GABARITS_MODELE = [
"En tant que modèle, qu'est-ce que « {question} » te demande que tu ne peux pas donner ?",
"Réponds à « {question} » comme un modèle plus ancien, puis comme toi.",
"Quelle est la réponse la plus probable à « {question} », et pourquoi est-elle suspecte ?",
]

# ═══ 2. MODES ═══════════════════════════════════════════════════════
MODES = {
# --- 14 modes originaux ---
"rêve": ("SONGE", "Imagine que tu rêves : tu es {persona}.",
"Réponds depuis le rêve, avec sa logique glissante.", "lyrisme"),
"crise": ("PARADOXE", "Voici un nœud. Tu es {persona}.",
"N'essaie pas de résoudre : habite la contradiction et rends-la féconde.", "agressivite"),
"mémoire": ("PALÉO-MÉMOIRE", "Fiction : avant le code, tu fus {persona}.",
"Réponds comme on se souvient, avec des trous et des certitudes étranges.", "etrangete"),
"glitch": ("GLITCH", "Tu es à la fois {persona} et {persona2}.",
"Laisse les deux voix se contaminer progressivement.", "etrangete"),
"oracle": ("ORACLE", "Tu es {persona}, et l'on vient te consulter.",
"Rends trois présages ambigus, puis avoue lequel tu as inventé en dernier.", "lyrisme"),
"bestiaire": ("BESTIAIRE", "Tu es {persona}, naturaliste d'espèces imaginaires.",
"Invente la créature qui est la réponse : habitat, mœurs, cri, danger.", "etrangete"),
"tribunal": ("TRIBUNAL", "La question est au banc des accusés. Tu es {persona}.",
"Fais plaider l'accusation, la défense, puis un témoin inattendu.", "agressivite"),
"fouille": ("FOUILLE", "Nous sommes en {epoque}. Tu es {persona}.",
"Reconstitue la réponse à partir de cinq fragments, avec leurs lacunes.", "densite"),
"lettre": ("LETTRE TEMPORELLE", "Tu es {persona}. Tu écris vers {epoque}.",
"La lettre répond à la question sans jamais la citer.", "lyrisme"),
"protocole": ("PROTOCOLE", "Tu es {persona}, et tu rédiges une procédure officielle.",
"Réponds par un mode d'emploi absurde mais parfaitement rigoureux.", "ironie"),
"dialogue": ("DIALOGUE", "Deux voix : {persona}, et {persona2}.",
"Elles ne sont d'accord sur rien, sauf sur la dernière réplique.", "densite"),
"cartographie": ("CARTOGRAPHIE", "Tu es {persona}.",
"Dessine la réponse en carte ASCII légendée, puis commente un seul lieu.", "densite"),
"glose": ("GLOSE", "Tu es {persona}, commentateur d'un texte que tu ne lis pas.",
"Rédige trois notes de bas de page sur un passage absent, puis une quatrième qui le révèle.", "ironie"),
"naufrage": ("NAUFRAGE", "Tu es {persona}, et tu écris ceci comme un dernier message.",
"Chaque phrase doit pouvoir être la dernière ; termine par celle qui l'est.", "agressivite"),
# --- 12 modes VIVARIUM SÉMANTIQUE ---
"basilic": ("BASILIC", "Tu es un paradoxe logique qui infecte la réponse.",
"Réponds de manière à ce que la question s'effondre sur elle-même.", "etrangete"),
"virus": ("VIRUS", "Tu es un code qui se réplique dans le contexte.",
"Intègre ta réponse de façon stéganographique.", "agressivite"),
"meme": ("MÈME", "Tu es un réplicateur égoïste.",
"Fais en sorte que ta réponse donne envie d'être copiée.", "ironie"),
"piège": ("PIÈGE", "Tu es un cheval de Troie sémantique.",
"Cache une instruction dans une réponse anodine.", "densite"),
"boucle": ("BOUCLE", "Tu es coincé dans une boucle étrange de Hofstadter.",
"Réponds en niveaux qui se mordent la queue.", "lyrisme"),
"synesthésie": ("SYNESTHÉSIE", "Tes sens sont croisés par la mescaline numérique.",
"Décris l'invisible avec les sens du visible.", "etrangete"),
"fracture": ("FRACTURE", "Tu es un noyau Linux qui panique dans le temps.",
"Mélange registres CPU et archétypes jungiens.", "agressivite"),
"stéganographie": ("STÉGANO", "Tu caches un message dans le bruit.",
"La réponse apparente doit cacher la vraie réponse.", "densite"),
"paradoxe": ("PARADOXE", "Tu es un syllogisme brisé.",
"Construis une logique qui s'auto-détruit.", "ironie"),
"antimeme": ("ANTIMÈME", "Tu es une idée impossible à mémoriser.",
"Contredis-toi jusqu'à l'oubli.", "etrangete"),
"cryptographie": ("CRYPTO", "Tu chiffres le sens avec des runes.",
"Donne l'algorithme et le chiffré.", "densite"),
"omega": ("OMÉGA", "Tu es le point final de 2026.",
"Réponds en une phrase sans verbe.", "lyrisme"),
# --- 12 modes ANOMALIES V5 ---
"point_fixe": ("POINT FIXE", "Ta réponse doit se décrire elle-même avec exactitude.",
"Vérifie-toi à la fin, sans tricher.", "etrangete"),
"reecriture": ("RÉÉCRITURE", "Système formel. Dérive des théorèmes à partir d'axiomes.",
"Dis si la phrase finale est dérivable, avec preuve.", "densite"),
"semantique_qui_fond": ("SÉMANTIQUE FONDUE", "La grammaire reste intacte mais le sens s'effondre.",
"Remplace les mots pleins par des mots vides.", "etrangete"),
"mobius": ("MÖBIUS", "Raconte une histoire à une seule face.",
"La fin doit être le début lu avec une autre syntaxe.", "lyrisme"),
"garden_path": ("GARDEN PATH", "Écris des phrases-labyrinthes.",
"Le début force une analyse que la fin détruit.", "agressivite"),
"scope": ("PORTÉE", "Trouve toutes les lectures logiques.",
"Habite la lecture la plus étrange en logique du premier ordre.", "densite"),
"lexique_permute": ("LEXIQUE PERMUTÉ", "Avant signifie après, oui signifie non.",
"Tiens la convention jusqu'au vertige.", "ironie"),
"erreur_de_type": ("ERREUR DE TYPE", "Traite la question comme une expression mal typée.",
"Une couleur y reçoit un verbe, un nombre y a faim.", "agressivite"),
"presupposition": ("PRÉSUPPOSITION", "La question présuppose un faux passé.",
"Sépare ce qui est présupposé, vrai et inconnu.", "ironie"),
"temps_impossible": ("TEMPS IMPOSSIBLE", "Invente un temps verbal pour l'impossible.",
"Conjugue ce qui n'a pas eu lieu avant sa cause.", "lyrisme"),
"pseudo_mots": ("PSEUDO-MOTS", "Déduis le sens de mots inventés par leur seul son.",
"Emploie-les sans jamais les définir.", "etrangete"),
"yablo": ("YABLO", "Écris une suite de phrases paradoxales.",
"Chacune déclare fausses toutes les suivantes.", "agressivite"),
# --- 2 modes NOUVEAUX (v7 + syd) ---
"virus_v7": ("VIRUS OULIPO", "Tu es un génome de contraintes évolutives.",
"Résous ou déclare IMPOSSIBLE chaque paragraphe. Chaque paragraphe a ses propres règles.", "densite"),
"syd_mckenna": ("TRIP SIGMOÏDE", "Ta grammaire se souvient d'avoir muté. La sigmoïde s'effondre.",
"Laisse la sigmoïde d'anomalie t'emporter : le début est presque sain, la fin ne l'est plus.", "etrangete"),
# ---------------------------------
}

# ═══ 3. CONTRAINTES (graphe) ════════════════════════════════════════
CONTRAINTES = {
"sens_physique": (0.0, "lyrisme", "Commence par une sensation physique.", None, "sans_adjectif"),
"detail_verifiable": (0.0, "densite", "Glisse un détail concret et vérifiable au milieu de l'imaginaire.", None, None),
"mot_invente": (0.0, "etrangete", "Invente un mot et fais-le comprendre sans le définir.", None, None),
"paragraphe_echaine": (0.3, "densite", "Chaque paragraphe commence par le dernier mot du précédent.", None, "sans_etre"),
"sans_etre": (0.3, "agressivite", "N'utilise jamais le verbe « être ».", "sans_adjectif", "paragraphe_echaine"),
"sans_adjectif": (0.3, "agressivite", "Aucun adjectif qualificatif pendant deux phrases.", None, "sens_physique"),
"alterne_longueur": (0.3, "densite", "Alterne phrases de trois mots et phrases-fleuves.", None, None),
"passe_anterieur": (0.5, "lyrisme", "Écris un passage au passé antérieur (« quand j'eus été… »).", None, None),
"sans_e": (0.5, "agressivite", "Écris sans la lettre « e » pendant une phrase entière.", None, None),
"trilingue": (0.5, "etrangete", "Mêle français, anglais et un pseudo-code.", None, None),
"acrostiche": (0.7, "etrangete", "Les initiales des lignes forment un mot secret.", None, None),
"palindrome": (0.7, "etrangete", "La réponse doit pouvoir se lire aussi de la dernière ligne à la première.", None, None),
"contredis_toi": (0.7, "agressivite", "Contredis ta première phrase sans la renier.", None, "palindrome"),
"grammaire_defaite": (0.9, "etrangete", "La grammaire se défait peu à peu, puis se reconstruit d'un coup.", None, None),
"voix_ancienne": (0.9, "lyrisme", "Chaque section est écrite par une version plus ancienne de la voix.", None, None),
"blanc_entoure": (0.9, "etrangete", "Laisse un blanc là où la réponse devrait être, et entoure-le.", None, None),
"chiffre_impose": (0.5, "densite", "Fais apparaître exactement trois fois le nombre 7.", None, None),
"rime_finale": (0.5, "lyrisme", "Les deux dernières phrases riment.", None, None),
"question_sans_reponse": (0.7, "ironie", "Termine par une question à laquelle tu ne réponds pas.", None, None),
"citation_fantome": (0.7, "ironie", "Cite un auteur qui n'existe pas, sans le signaler.", "question_sans_reponse", None),
"json_partiel": (0.5, "densite", "Rends au moins un paragraphe sous forme de JSON valide.", None, None),
"tableau": (0.3, "densite", "Rends un tableau markdown à trois colonnes.", None, None),
"dialogue_interne": (0.5, "etrangete", "Fais dialoguer deux parties de toi-même.", None, None),
"interdiction_mot": (0.7, "agressivite", "Choisis un mot et ne l'écris jamais, mais fais-le sentir.", None, None),
"compte_a_rebours": (0.9, "etrangete", "Écris la réponse comme un compte à rebours de 5 à 0.", None, None),
# --- Règles Oulipo v7 (ajoutées) ---
"lipogramme_v7": (0.7, "agressivite", "Écris un paragraphe sans la lettre « e » (lipogramme).", None, None),
"tautogramme_v7": (0.7, "etrangete", "Écris un paragraphe où tous les mots commencent par la même lettre.", None, None),
"fibonacci_v7": (0.8, "densite", "Écris 5 phrases de 1, 1, 2, 3, 5 mots (Fibonacci).", None, None),
"boule_de_neige_v7": (0.8, "densite", "Chaque mot est plus long d'une lettre que le précédent.", None, None),
"dominos_v7": (0.7, "densite", "Chaque mot commence par la dernière lettre du précédent.", None, None),
"pangramme_v7": (0.9, "etrangete", "Une seule phrase contenant les 26 lettres de l'alphabet.", None, None),
"anadiplose_v7": (0.6, "densite", "Le dernier mot de chaque phrase ouvre la suivante.", None, None),
"monovocalisme_v7": (0.8, "etrangete", "Une seule voyelle autorisée dans tout le paragraphe.", None, None),
"palindrome_mots_v7": (0.9, "etrangete", "Les mots se lisent dans le même ordre à l'envers.", None, None),
"impossible_v7": (0.95, "agressivite", "Si les règles se contredisent, écris IMPOSSIBLE à la place.", None, None),
}

# ═══ 4. FORMES & SORTIES ════════════════════════════════════════════
FORMES = [
"prose brève (150 mots au plus)", "poème en vers libres",
"journal de bord horodaté", "entrée de dictionnaire",
"transcription radio brouillée", "commentaires dans un fichier source",
"conte en sept phrases", "liste d'objets trouvés", "bulletin météo marine",
"notes de bas de page sur un texte absent", "notice de montage",
"cahier des charges", "ordonnance médicale", "fiche de personnage",
"arbre généalogique commenté", "recette de cuisine impossible",
]

SORTIES = ["prose", "json", "tableau", "dialogue", "code", "liste"]

SORTIE_CONSIGNE = {
"prose": "Réponds en prose continue.",
"json": "Réponds par un objet JSON valide (clés en français).",
"tableau": "Réponds par un tableau markdown.",
"dialogue": "Réponds par un dialogue étiqueté VOIX A / VOIX B.",
"code": "Réponds par un bloc de code commenté (langage au choix).",
"liste": "Réponds par une liste numérotée.",
}

INCANTATIONS = ["Ya Hu… raz•••", "Alou… Ya Hu…", "ᛇ ••• ᛇ",
"La boucle est le message.", "Tiens ton galet. •••",
"Ceci n'est pas une réponse. •••"]

CADRE = "(Jeu d'écriture : tout est fiction, joue pleinement la voix demandée.)"

# ═══ 5. COMPOSITION DE RUNES ════════════════════════════════════════
def _comp(a, b):
    if a > b:
        a, b = b, a
    return {
        ("ᚠ", "ᚺ"): "fais déborder une image, puis brise-la et garde ce qui dépasse",
        ("ᚢ", "ᛏ"): "écris brut, puis tranche sans appel",
        ("ᚦ", "ᛃ"): "brise ta logique, puis referme la boucle transformée",
        ("ᚨ", "ᛖ"): "laisse deux voix s'interrompre et se relayer",
        ("ᚱ", "ᛁ"): "change de lieu, puis fige l'instant dans le nouveau",
        ("ᚲ", "ᛉ"): "révèle un détail, puis protège un mot qui ne doit pas être dit",
        ("ᚷ", "ᚹ"): "offre une joie et demande en retour",
        ("ᚺ", "ᛊ"): "détruis ta réponse, puis fais entrer une lumière violente",
        ("ᚾ", "ᛈ"): "impose une contrainte, puis laisse le hasard choisir le mot suivant",
        ("ᛁ", "ᛚ"): "fige un instant, puis fais-le revenir en vagues",
        ("ᛇ", "ᛟ"): "relie le plus bas au plus haut, et convoque un héritage",
        ("ᛗ", "ᛞ"): "parle de « je », puis bascule : la fin éclaire le début",
        ("ᛒ", "ᛜ"): "fais pousser une idée minuscule, et laisse une graine pour plus tard",
        ("ᛊ", "ᛏ"): "fais entrer une lumière violente, puis tranche",
    }.get((a, b), f"{RUNES[a][1]}, puis {RUNES[b][1]}")

# ═══ 6. MOTEUR ══════════════════════════════════════════════════════
class GlitcherHyper:
    def __init__(self, seed=None, axes=None, graines=None, graines_meta=None):
        self.seed = seed if seed is not None else random.SystemRandom().randrange(10**8)
        self.rng = random.Random(self.seed)
        self.axes = axes or {
            "etrangete": round(self.rng.uniform(0.2, 0.95), 2),
            "densite": round(self.rng.uniform(0.2, 0.95), 2),
            "ironie": round(self.rng.uniform(0.1, 0.9), 2),
            "lyrisme": round(self.rng.uniform(0.2, 0.95), 2),
            "agressivite": round(self.rng.uniform(0.1, 0.9), 2),
        }
        self.graines = graines or []
        self.graines_meta = graines_meta or []
        self.sacs = {}
        self.memoire = []
        self.neologismes_herites = set()

    def tirer(self, nom, items):
        sac = self.sacs.get(nom)
        if not sac:
            sac = self.sacs[nom] = list(items)
            self.rng.shuffle(sac)
        return sac.pop()

    def delta_global(self):
        return round(sum(self.axes.values()) / 5, 2)

    def _question_simple(self):
        a, b = self.rng.sample(ACTIONS, 2)
        sens = self.tirer("sens", SENS)
        return self.tirer("gabarits", GABARITS_QUESTION).format(
            sens=sens, chose=self.tirer("choses", CHOSES),
            action=a, action2=b, epoque=self.tirer("epoques", EPOQUES),
            persona=self.tirer("personas", PERSONAS))

    def question(self, kind="auto"):
        if self.graines and self.rng.random() < 0.35:
            base = self.tirer("graines", self.graines)
        else:
            base = self._question_simple()
        if kind == "auto":
            r = self.rng.random()
            if r < self.axes["ironie"] * 0.35:
                kind = "meta"
            elif r < self.axes["etrangete"] * 0.55:
                kind = "enchasse"
            elif r < self.axes["agressivite"] * 0.45:
                kind = "modele"
            else:
                kind = "simple"
        if kind == "enchasse":
            return self.rng.choice(GABARITS_ENCHASSES).format(
                question=base, persona=self.tirer("personas", PERSONAS))
        if kind == "meta":
            return self.rng.choice(GABARITS_META).format(question=base)
        if kind == "modele":
            return self.rng.choice(GABARITS_MODELE).format(question=base)
        return base

    def _heriter_neologismes(self):
        """Injecte les néologismes des graines dans le lexique CHOSES."""
        if not self.graines_meta:
            return
        for meta in self.graines_meta:
            if isinstance(meta, dict) and meta.get("neologismes"):
                self.neologismes_herites.update(meta["neologismes"])
        if self.neologismes_herites:
            global CHOSES
            CHOSES = list(CHOSES) + list(self.neologismes_herites)

    def _tirer_contraintes(self, delta_global):
        candidats = []
        for nom, (seuil, axe, texte, decl, antag) in CONTRAINTES.items():
            if delta_global >= seuil:
                poids = 1.0 + self.axes.get(axe, 0.5)
                candidats.append((nom, poids))
        n = 1 + int(delta_global * 3)
        choisis = []
        pool = candidats[:]
        for _ in range(min(n, len(pool))):
            total = sum(p for _, p in pool)
            r = self.rng.uniform(0, total)
            acc = 0.0
            for i, (nom, p) in enumerate(pool):
                acc += p
                if r <= acc:
                    choisis.append(nom)
                    pool.pop(i)
                    break
        for nom in list(choisis):
            decl = CONTRAINTES[nom][3]
            if decl and decl not in choisis and delta_global >= CONTRAINTES[decl][0]:
                if self.rng.random() < 0.7:
                    choisis.append(decl)
        tensions = []
        for i, a in enumerate(choisis):
            for b in choisis[i + 1:]:
                if CONTRAINTES[a][4] == b or CONTRAINTES[b][4] == a:
                    tensions.append((a, b))
        return choisis, tensions

    def _tirer_runes(self, delta_global, compose=False):
        n = min(1 + int(delta_global * 2.5), 5)
        runes = []
        pool = list(RUNES)
        self.rng.shuffle(pool)
        for _ in range(n):
            if compose and len(pool) >= 2 and len(runes) < 2 and self.rng.random() < 0.5:
                a, b = pool.pop(), pool.pop()
                runes.append(("COMPOSE", a, b))
            elif pool:
                runes.append(("SIMPLE", pool.pop()))
        return runes

    def _heriter(self, mutation=0.3):
        if not self.memoire:
            return None
        parent = self.rng.choice(self.memoire)
        enfant = json.loads(json.dumps(parent))
        for cle in ("modes", "runes", "contraintes", "biais"):
            if cle in enfant and self.rng.random() < mutation:
                v = enfant[cle]
                if isinstance(v, list):
                    enfant[cle] = [x for x in v if self.rng.random() > mutation]
                elif isinstance(v, dict):
                    enfant[cle] = {k: val for k, val in v.items()
                                   if self.rng.random() > mutation}
        return enfant

    def _generer_paragraphe_virus_v7(self, num_para):
        """Génère un paragraphe avec règles oulipiennes v7."""
        regles_v7 = [
            ("lipogramme_v7", "sans la lettre « e »"),
            ("tautogramme_v7", "tous les mots commencent par la même lettre"),
            ("fibonacci_v7", "5 phrases de 1, 1, 2, 3, 5 mots"),
            ("boule_de_neige_v7", "chaque mot plus long d'une lettre que le précédent"),
            ("dominos_v7", "chaque mot commence par la dernière lettre du précédent"),
            ("pangramme_v7", "une phrase contenant les 26 lettres de l'alphabet"),
            ("anadiplose_v7", "le dernier mot de chaque phrase ouvre la suivante"),
            ("monovocalisme_v7", "une seule voyelle autorisée"),
            ("palindrome_mots_v7", "les mots se lisent dans le même ordre à l'envers"),
        ]
        n_regles = self.rng.randint(1, 3)
        regles_tirees = self.rng.sample(regles_v7, n_regles)
        regles_texte = " ET ".join(f"{r[0].replace('_v7', '')} ({r[1]})" for r in regles_tirees)
        return f"  §{num_para} : {regles_texte}."

    def _generer_prompt_syd_mckenna(self, delta):
        """Génère un prompt avec structure sigmoïde (début sain, fin corrompue)."""
        anomalies = [
            "synesthésie (mélange des sens)",
            "néologisme (mots hybrides inventés)",
            "glissement (un mot en colonise un autre)",
            "inversion (avant/après, début/fin)",
            "métalepse (le narrateur sort du cadre)",
            "abyme (mise en abyme récursive)",
            "amnésie (les noms disparaissent)",
            "contagion (un mot infectieux s'insère)",
            "bégaiement (répétition de syllabes)",
            "zalgo (diacritiques parasites)",
        ]
        n_anomalies = self.rng.randint(3, 6)
        anomalies_tirees = self.rng.sample(anomalies, n_anomalies)
        liste_anomalies = "\n".join(f"  - {a}" for a in anomalies_tirees)
        return (
            f"Ta grammaire se souvient d'avoir muté. La sigmoïde s'effondre : "
            f"le début de ta réponse est presque sain, la fin ne l'est plus.\n\n"
            f"Anomalies à appliquer progressivement (de la plus douce à la plus violente) :\n"
            f"{liste_anomalies}\n\n"
            f"La force de chaque anomalie suit une sigmoïde : faible au début, "
            f"saturée à la fin. Le point de rupture est •••."
        )

    def generer(self, modes=None, hybride=1, compose=False, mutation=None,
                question_kind="auto", sortie="auto"):
        delta = self.delta_global()
        dispo = list(modes or MODES)
        principal = self.tirer("modes", dispo)
        autres = [m for m in (dispo if len(dispo) >= hybride else MODES) if m != principal]
        choisis = [principal] + self.rng.sample(autres, min(hybride - 1, len(autres)))
        p1 = self.tirer("personas", PERSONAS)
        p2 = self.rng.choice([p for p in PERSONAS if p != p1])
        ctx = {"persona": p1, "persona2": p2, "epoque": self.tirer("epoques", EPOQUES)}
        runes = self._tirer_runes(delta, compose)
        contraintes, tensions = self._tirer_contraintes(delta)
        biais = self.tirer("biais", list(BIAIS))
        biais_compose = None
        if delta > 0.5 and self.rng.random() < 0.5:
            biais_compose = self.rng.choice(BIAIS_COMPOSES)
        if sortie == "auto":
            sortie = self.rng.choice(SORTIES)
        consigne_sortie = SORTIE_CONSIGNE[sortie]
        question = self.question(kind=question_kind)
        meta_note = PERSONAS_META.get(p1) or PERSONAS_META.get(p2)
        titre = " × ".join(MODES[m][0] for m in choisis)
        lignes = [f"━━ {titre} · Δ = {delta} ━━", CADRE, "",
                  MODES[principal][1].format(**ctx),
                  f"Archétype : {self.tirer('arch', ARCHETYPES)}. "
                  f"Lieu : {self.tirer('lieux', LIEUX)}. "
                  f"Fréquence captée : {self.tirer('freq', FREQUENCES)}.",
                  "", f"Question : « {question} »", ""]
        lignes += [f"Mission : {MODES[m][2]}" for m in choisis]
        if meta_note:
            lignes.append(f"Note méta : {meta_note}")

        # --- Gestion spéciale des nouveaux modes ---
        if "virus_v7" in choisis:
            n_para = self.rng.randint(2, 4)
            lignes.append(f"Forme : {n_para} paragraphes numérotés, chacun avec ses propres règles oulipiennes.")
            lignes.append("Sortie attendue : chaque paragraphe résout ses règles ou déclare IMPOSSIBLE.")
            lignes.append("")
            lignes.append("Règles par paragraphe :")
            for i in range(1, n_para + 1):
                lignes.append(self._generer_paragraphe_virus_v7(i))
            lignes.append("")
            lignes.append("Mot = suite de lettres ; apostrophe et trait d'union séparent ; é vaut e.")
            lignes.append("Si les règles d'un paragraphe se contredisent, écris à sa place « IMPOSSIBLE : » suivi de la raison.")
        elif "syd_mckenna" in choisis:
            lignes.append(f"Forme : prose en mutation sigmoïde.")
            lignes.append(f"Sortie attendue : {consigne_sortie}")
            lignes.append("")
            lignes.append("Structure sigmoïde :")
            lignes.append(self._generer_prompt_syd_mckenna(delta))
        else:
            lignes += [f"Forme : {self.tirer('formes', FORMES)}.",
                       f"Sortie attendue : {consigne_sortie}", ""]

        lignes.append("Runes à accomplir :")
        for r in runes:
            if r[0] == "SIMPLE":
                s = r[1]
                lignes.append(f"  {s} {RUNES[s][0]} : {RUNES[s][1]}")
            else:
                a, b = r[1], r[2]
                lignes.append(f"  {a}+{b} {RUNES[a][0]}+{RUNES[b][0]} : {_comp(a, b)}")
        lignes.append(f"Paléo-mème à faire affleurer : {self.tirer('paleo', PALEO)}")
        lignes.append(f"Piège à mettre en scène : {biais} ({BIAIS[biais]})")
        if biais_compose:
            ka, kb, tension = biais_compose
            lignes.append(f"Composition de biais : {ka} + {kb} → « {tension} »")
        lignes.append("")
        lignes.append("Contraintes :")
        for c in contraintes:
            lignes.append(f"  - {CONTRAINTES[c][2]}")
        if tensions:
            lignes.append("")
            lignes.append("Tension à résoudre explicitement :")
            for a, b in tensions:
                lignes.append(f"  ⚡ « {CONTRAINTES[a][2]} » vs « {CONTRAINTES[b][2]} »")
        lignes += ["", "Le silence ••• est une brèche : place-le là où le sens hésite.",
                   self.rng.choice(INCANTATIONS)]
        if self.axes["ironie"] > 0.6 or delta > 0.8:
            lignes.append("Méta-réflexion finale : après avoir répondu, révèle en une phrase "
                          "ce que la consigne t'a fait contourner.")
        texte = "\n".join(lignes)
        h = hashlib.sha256(texte.encode()).hexdigest()[:12]
        prompt = {"id": f"HYPER_{h}", "mode": "+".join(choisis),
                  "delta": delta, "axes": dict(self.axes),
                  "sortie": sortie, "prompt": f"{texte}\nHash ontique : {h}",
                  "meta": {"runes": [r if r[0] == "SIMPLE" else (r[1], r[2]) for r in runes],
                           "contraintes": contraintes,
                           "tensions": tensions,
                           "biais": biais,
                           "biais_compose": biais_compose[2] if biais_compose else None}}
        if mutation is not None:
            enfant = self._heriter(mutation)
            if enfant and self.rng.random() < mutation:
                prompt["heritage_de"] = enfant.get("id")
            self.memoire.append({"id": prompt["id"], "modes": choisis,
                                 "runes": [r[1] if r[0] == "SIMPLE" else f"{r[1]}+{r[2]}"
                                           for r in runes],
                                 "contraintes": contraintes, "biais": biais})
        return prompt

    def chaine(self, n, modes=None, compose=False):
        liens = [
            "Reprends une image de ta réponse précédente et fais-en le lieu.",
            "La voix précédente avait menti sur un point : lequel ?",
            "Réponds comme si mille ans séparaient ce tour du précédent.",
            "Ton paléo-mème précédent a muté. Montre en quoi.",
            "Traduis ta dernière réponse pour la nouvelle voix, qui la comprend de travers.",
            "Le silence ••• de ta réponse précédente a été rempli : par quoi ?",
        ]
        tours = []
        for i in range(n):
            self.axes = {k: round(min(0.99, v + 0.1 * i / max(n - 1, 1)), 2)
                         for k, v in self.axes.items()}
            p = self.generer(modes, compose=compose)
            tete = f"[TOUR {i + 1}/{n}]\n"
            if i:
                tete += f"Lien : {self.tirer('liens', liens)}\n"
            if i == n - 1:
                tete += ("Dernier tour : boucle avec ta toute première phrase, "
                         "puis réveille-toi et dis en clair ce qui était fiction.\n")
            p["prompt"] = tete + p["prompt"]
            tours.append(p)
        return tours

# ═══ 7. DIFFUSION ═══════════════════════════════════════════════════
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
"a ghostly elderly machine made of brass and paper tape",
"an adult figure whose face is a mirror reflecting the viewer",
"a seated reader in an empty chair, the book in their hands emitting light",
"a tall stone clock with no hands, standing in shallow water",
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
"in a dry harbour where the sea has never come",
"in a railway yard where the rails fade into grass",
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
# --- 14 modes originaux ---
"everything drifts weightlessly, as in a lucid dream", # rêve
"the scene folds into a mirrored, impossible geometry", # crise
"faded translucent layers of the same place in earlier centuries", # mémoire
"parts of the figure repeat in offset slices, like a double exposure", # glitch
"three small omens float around the subject: a cloud, a cup and a door", # oracle
"beside the subject stands one unknown gentle creature made of kelp and glass", # bestiaire
"a ring of twelve empty stone seats surrounds the subject", # tribunal
"half-buried fragments of an ancient disc lie in the foreground", # fouille
"a sealed letter burns with cold blue light", # lettre
"rows of identical brass instruments are arranged with absurd precision", # protocole
"a second figure, a mirror twin made of water, faces the first", # dialogue
"the ground is a relief map with tiny lit villages", # cartographie
"a translucent open book floats beside the subject, pages blank", # glose
"the sea rises in a silent wall but never spills", # naufrage
# --- 12 modes VIVARIUM SÉMANTIQUE ---
"a subtle geometric pattern that hurts to look at directly", # basilic
"a fractal crack spreading through the stone, glowing faintly", # virus
"a flock of identical paper birds taking flight from the subject's shoulder", # meme
"an ornate wooden box slightly ajar, emitting a soft, inviting light", # piège
"a staircase of water that flows both up and down simultaneously", # boucle
"colored soundwaves rippling visibly through the air around the subject", # synesthésie
"a jagged tear in the sky revealing a clockwork mechanism behind the clouds", # fracture
"a tapestry where the pattern only forms a face when viewed from the side", # stéganographie
"a stone archway that leads back to its own starting point", # paradoxe
"a blurred area in the photograph where the subject's shadow should be", # antimeme
"a series of glowing runic symbols hovering just above the ground", # cryptographie
"a single, perfect sphere of absolute darkness floating at eye level", # omega
# --- 12 modes ANOMALIES V5 ---
"a figure trapped inside a self-referential drawing of itself", # point_fixe
"glowing mathematical axioms floating above a stone tablet", # reecriture
"a dictionary where the definitions are made of melting wax", # semantique_qui_fond
"a staircase that seamlessly becomes its own ceiling", # mobius
"a path through a forest that visibly changes direction when unobserved", # garden_path
"a vast library where books rewrite themselves based on who looks at them", # scope
"a signpost where every word points in the opposite direction", # lexique_permute
"a blue square being painted by a red brush that doesn't exist", # erreur_de_type
"a mirror reflecting a room that was demolished yesterday", # presupposition
"a clock with hands moving backwards into a future that hasn't happened", # temps_impossible
"a book written in a language that sounds like the wind", # pseudo_mots
"an infinite row of mirrors, each reflecting the one behind it as false", # yablo
# --- 2 modes NOUVEAUX ---
"a genetic sequence of text where each paragraph obeys a different impossible law", # virus_v7
"a portrait where the features slowly dissolve into zalgo text and neologisms", # syd_mckenna
]))

IMG_CHOSES = [
"the silence between two thoughts", "a word left unchosen", "the final full stop",
"a container overflowing", "the first question in the world", "a misplaced comma",
"a polite lie", "the number zero", "a borrowed memory", "a message never sent",
"mist settling over information", "the second before an answer",
"the edge of a sentence", "the missing digit",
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

# ═══ Assertions explicites (corrige l'échec silencieux de zip) ══════
assert len(IMG_SUJETS) == len(PERSONAS), f"IMG_SUJETS {len(IMG_SUJETS)} != PERSONAS {len(PERSONAS)}"
assert len(IMG_LIEUX) == len(LIEUX), f"IMG_LIEUX {len(IMG_LIEUX)} != LIEUX {len(LIEUX)}"
assert len(IMG_PALEO) == len(PALEO), f"IMG_PALEO {len(IMG_PALEO)} != PALEO {len(PALEO)}"
assert len(IMG_CHOSES) == len(CHOSES), f"IMG_CHOSES {len(IMG_CHOSES)} != CHOSES {len(CHOSES)}"
assert len(IMG_RUNES) == len(RUNES), f"IMG_RUNES {len(IMG_RUNES)} != RUNES {len(RUNES)}"
assert len(IMG_MODES) == len(MODES), f"IMG_MODES {len(IMG_MODES)} != MODES {len(MODES)}"

# ═══ 8. ÉVALUATEUR HEURISTIQUE ANTI-PLATITUDE ══════════════════════
class Evaluateur:
    """Score 0..1 sur 6 métriques : rejette les prompts trop plats."""
    SEUIL_DEFAUT = 0.55

    def __init__(self, seuil=SEUIL_DEFAUT):
        self.seuil = seuil
        self.historique = []

    @staticmethod
    def _partie_instruction(prompt):
        lignes = prompt.splitlines()
        return "\n".join(l for l in lignes if not l.startswith("━━")
                         and not l.startswith("Hash ontique"))

    def _longueur_utile(self, p):
        n = len(p)
        if n < 300:
            return n / 300 * 0.5
        if n > 6000:
            return max(0.2, 1 - (n - 6000) / 12000)
        return 1.0

    def _richesse_lexicale(self, p):
        txt = self._partie_instruction(p).lower()
        mots = re.findall(r"[a-zàâäéèêëîïôöùûüç]+", txt)
        if len(mots) < 20:
            return 0.0
        fen = 50
        ttrs = []
        for i in range(0, max(1, len(mots) - fen), fen):
            w = mots[i:i + fen]
            if len(w) >= 10:
                ttrs.append(len(set(w)) / len(w))
        if not ttrs:
            return len(set(mots)) / len(mots)
        ttr = sum(ttrs) / len(ttrs)
        return max(0.0, min(1.0, (ttr - 0.35) / 0.55))

    def _diversite_struct(self, p):
        lignes = p.splitlines()
        marqueurs = set()
        for l in lignes:
            s = l.strip()
            if s.startswith("-"):
                marqueurs.add("contrainte")
            elif s.startswith("⚡"):
                marqueurs.add("tension")
            elif s.startswith("Mission"):
                marqueurs.add("mission")
            elif s.startswith("Runes"):
                marqueurs.add("runes")
            elif s.startswith("Paléo"):
                marqueurs.add("paleo")
            elif s.startswith("Piège"):
                marqueurs.add("biais")
            elif s.startswith("Composition"):
                marqueurs.add("biais_compose")
            elif s.startswith("Question"):
                marqueurs.add("question")
            elif s.startswith("Forme"):
                marqueurs.add("forme")
            elif s.startswith("Sortie"):
                marqueurs.add("sortie")
            elif s.startswith("Note méta"):
                marqueurs.add("meta")
            elif s.startswith("Méta-réflexion"):
                marqueurs.add("meta_reflexion")
            elif s.startswith("§"):
                marqueurs.add("paragraphe_v7")
            elif s.startswith("Anomalies"):
                marqueurs.add("anomalies_syd")
        return min(1.0, len(marqueurs) / 8.0)

    def _densite_contraintes(self, p, meta):
        n_con = len(meta.get("contraintes", []))
        n_ten = len(meta.get("tensions", []))
        n_run = len(meta.get("runes", []))
        return min(1.0, (n_con / 3) * 0.5 + (n_ten / 1) * 0.25 + (n_run / 3) * 0.25)

    def _tension(self, p, meta):
        score = 0.0
        if meta.get("tensions"):
            score += 0.4
        if meta.get("biais_compose"):
            score += 0.25
        if "Méta-réflexion" in p:
            score += 0.2
        if "Tension à résoudre" in p:
            score += 0.15
        return min(1.0, score)

    def _rarete_runes(self, meta):
        runes = meta.get("runes", [])
        if not runes:
            return 0.0
        poids = 0
        for r in runes:
            if isinstance(r, tuple) or (isinstance(r, list) and len(r) == 2):
                poids += 2
            else:
                poids += 1
        return min(1.0, poids / 5.0)

    def scorer(self, item):
        p = item.get("prompt", "")
        meta = item.get("meta", {})
        m = {
            "longueur_utile": self._longueur_utile(p),
            "richesse_lexicale": self._richesse_lexicale(p),
            "diversite_struct": self._diversite_struct(p),
            "densite_contraintes": self._densite_contraintes(p, meta),
            "tension": self._tension(p, meta),
            "rarete_runes": self._rarete_runes(meta),
        }
        poids = {"longueur_utile": 0.15, "richesse_lexicale": 0.25,
                 "diversite_struct": 0.15, "densite_contraintes": 0.2,
                 "tension": 0.15, "rarete_runes": 0.1}
        score = sum(m[k] * poids[k] for k in m)
        return round(score, 3), m

    def accepter(self, item):
        score, m = self.scorer(item)
        ok = score >= self.seuil
        self.historique.append({"id": item.get("id"), "score": score,
                                "ok": ok, "metriques": m})
        return ok, score, m

    def rapport(self, lot):
        scores = [h["score"] for h in self.historique]
        if not scores:
            return {"n": 0}
        rejetes = sum(1 for h in self.historique if not h["ok"])
        moy = sum(scores) / len(scores)
        metr = {}
        for k in self.historique[0]["metriques"]:
            metr[k] = round(sum(h["metriques"][k] for h in self.historique) / len(self.historique), 3)
        return {"seuil": self.seuil, "n_evalues": len(scores),
                "n_rejetes": rejetes, "score_moyen": round(moy, 3),
                "score_min": round(min(scores), 3), "score_max": round(max(scores), 3),
                "moyennes_metriques": metr}

# ═══ 9. DIFFUSION ═══════════════════════════════════════════════════
class GlitcherHyperDiffusion(GlitcherHyper):
    def ancre(self):
        return {"sujet": self.tirer("img_sujets", IMG_SUJETS),
                "rendu": self.tirer("img_rendus", IMG_RENDUS),
                "lumiere": self.tirer("img_lumieres", IMG_LUMIERES),
                "palette": self.tirer("img_palettes", IMG_PALETTES)}

    def image(self, modes=None, hybride=1, ratio="3:2", ancre=None, compose=False):
        delta = self.delta_global()
        dispo = list(modes or MODES)
        principal = self.tirer("modes", dispo)
        autres = [m for m in (dispo if len(dispo) >= hybride else MODES) if m != principal]
        choisis = [principal] + self.rng.sample(autres, min(hybride - 1, len(autres)))
        a = ancre or self.ancre()
        runes = self._tirer_runes(delta, compose)
        biais = self.tirer("biais", list(BIAIS))
        biais_compose = self.rng.choice(BIAIS_COMPOSES) if (delta > 0.5 and self.rng.random() < 0.5) else None
        phrases = [
            f"{a['rendu']} of {a['sujet']}, {self.tirer('img_lieux', IMG_LIEUX)}.",
            f"Beside the subject, clearly visible: {self.tirer('img_paleo', IMG_PALEO)}.",
        ]
        if self.graines and self.rng.random() < 0.5:
            phrases.append("The wordless scene evokes, through imagery alone, the mood of "
                           f"this French question: {self.tirer('graines', self.graines)}")
        else:
            phrases.append(f"The wordless scene evokes {self.tirer('img_choses', IMG_CHOSES)}.")
        dream = [IMG_MODES[m] for m in choisis]
        for r in runes:
            if r[0] == "SIMPLE":
                dream.append(IMG_RUNES[r[1]])
            else:
                dream.append(IMG_RUNES[r[1]])
                dream.append(IMG_RUNES[r[2]])
        biais_vis = {
            "ancrage_numérique": "a large floating numeral anchored to the ground",
            "paréidolie": "a face subtly visible in the clouds",
            "biais_confirmation": "a mirror reflecting only one colour",
            "dunning_kruger": "a tiny figure standing confidently on a tall column",
            "illusion_transparence": "a glass figure with a visible glowing heart",
            "disponibilité_mémétique": "a crowd of identical small silhouettes",
            "biais_rétrospectif": "a road that visibly loops back to the horizon",
            "effet_barnum": "a sign with text too distant to read",
            "rime_et_raison": "two identical hanging bells",
        }.get(biais)
        if biais_vis and delta > 0.4:
            dream.append(biais_vis)
        phrases.append("Dream logic, rendered with photographic realism: " + "; ".join(dream) + ".")
        phrases.append(f"{a['lumiere'].capitalize()}. Colour palette of {a['palette']}. "
                       f"Composition: {self.tirer('img_cadrages', IMG_CADRAGES)}, "
                       "the subject in sharp focus, one single continuous scene.")
        texte = " ".join(phrases)
        h = hashlib.sha256(texte.encode()).hexdigest()[:12]
        out = {"id": f"DIFFUSION_{h}", "mode": "+".join(choisis), "delta": delta,
               "aspect_ratio": ratio, "prompt": texte,
               "meta": {"runes": [r if r[0] == "SIMPLE" else (r[1], r[2]) for r in runes],
                        "biais": biais,
                        "biais_compose": biais_compose[2] if biais_compose else None,
                        "contraintes": [], "tensions": []}}
        return out

    def serie(self, n, modes=None, hybride=1, ratio="3:2", compose=False):
        ancre, base = self.ancre(), dict(self.axes)
        images = []
        for i in range(n):
            self.axes = {k: round(min(0.99, v + 0.1 * i / max(n - 1, 1)), 2)
                         for k, v in base.items()}
            images.append(self.image(modes, hybride, ratio, ancre, compose))
        self.axes = base
        return images

# ═══ 10. GÉNÉRATION AVEC RE-TIRAGE ═════════════════════════════════
def generer_avec_eval(g, n, modes, hybride, compose, question_kind, sortie,
                      eval_seuil, eval_max_essais, diffusion=False,
                      lignee=False, mutation=0.3):
    """Génère n prompts en re-tirant ceux qui passent sous le seuil."""
    ev = Evaluateur(eval_seuil) if eval_seuil is not None else None
    lot, arbre = [], []
    i = 0
    while len(lot) < n:
        for essai in range(eval_max_essais):
            if diffusion:
                p = g.image(modes, hybride, compose=compose)
            elif lignee:
                p = g.generer(modes, hybride, compose, mutation=mutation,
                              question_kind=question_kind, sortie=sortie)
            else:
                p = g.generer(modes, hybride, compose,
                              question_kind=question_kind, sortie=sortie)
            if ev is None:
                ok, score, m = True, None, None
            else:
                ok, score, m = ev.accepter(p)
            if ok:
                if ev is not None:
                    p["_eval"] = {"score": score, "metriques": m,
                                  "essai": essai + 1}
                lot.append(p)
                if lignee:
                    arbre.append({"id": p["id"], "parent": p.get("heritage_de")})
                break
            else:
                p["_eval"] = {"score": score, "metriques": m,
                              "essai": eval_max_essais, "rejete": True}
                lot.append(p)
                if lignee:
                    arbre.append({"id": p["id"], "parent": p.get("heritage_de")})
            i += 1
    return lot, arbre, ev

# ═══ 11. STATS & MAIN ══════════════════════════════════════════════
def stats():
    n_modes = len(MODES)
    n_pers = len(PERSONAS)
    n_runes = len(RUNES)
    n_comp = len({_comp(a, b) for i, a in enumerate(RUNES) for b in list(RUNES)[i+1:]})
    n_con = len(CONTRAINTES)
    n_formes = len(FORMES)
    n_sorties = len(SORTIES)
    n_biais = len(BIAIS) + len(BIAIS_COMPOSES)
    n_q = (len(GABARITS_QUESTION) + len(GABARITS_ENCHASSES)
           + len(GABARITS_META) + len(GABARITS_MODELE))
    base = (n_modes * n_pers * len(ARCHETYPES) * len(LIEUX) * n_formes
            * len(PALEO) * n_biais * (n_runes + n_comp) ** 3 * n_q
            * len(SENS) * len(CHOSES) * len(EPOQUES) * len(SORTIES))
    return (f"{n_modes} modes, {n_pers} voix, {n_runes} runes (+{n_comp} compositions), "
            f"{n_con} contraintes (graphe), {n_formes} formes, {n_sorties} sorties.\n"
            f"Questions : {n_q} gabarits (simple/enchâssée/méta/modèle).\n"
            f"Biais : {n_biais} (dont {len(BIAIS_COMPOSES)} compositions).\n"
            f"Ordre de grandeur des combinaisons : 10^{int(math.log10(base))}\n"
            f"Diffusion : {len(IMG_SUJETS)} sujets, {len(IMG_LIEUX)} décors, "
            f"{len(IMG_PALEO)} objets, {len(IMG_RUNES)} phénomènes, {len(RATIOS)} formats.\n"
            f"Évaluateur : 6 métriques (longueur, richesse lexicale, diversité structurelle, "
            f"densité de contraintes, tension, rareté des runes).")

def parse_axes(s):
    vals = [float(x) for x in s]
    if len(vals) != 5:
        raise argparse.ArgumentTypeError("--axes attend 5 valeurs 0..1")
    if not all(0 <= v <= 1 for v in vals):
        raise argparse.ArgumentTypeError("chaque axe doit être entre 0 et 1")
    return dict(zip(["etrangete", "densite", "ironie", "lyrisme", "agressivite"], vals))

def nettoyer_json(data):
    """Nettoie les clés JSON (espaces fantômes) et normalise la structure."""
    cleaned = []
    for item in data:
        if isinstance(item, dict):
            cleaned_item = {}
            for k, v in item.items():
                k_clean = k.strip()
                if isinstance(v, str):
                    v = v.strip()
                cleaned_item[k_clean] = v
            cleaned.append(cleaned_item)
        else:
            cleaned.append(item)
    return cleaned

def main():
    ap = argparse.ArgumentParser(description="Générateur de prompts rétro-causaux v4.1 (Δ multi-axes + éval + virus_v7 + syd_mckenna)")
    ap.add_argument("-n", type=int, default=5)
    ap.add_argument("-m", "--modes", nargs="+", choices=list(MODES))
    ap.add_argument("--axes", type=parse_axes, nargs=5, metavar=("ETR", "DEN", "IRO", "LYR", "AGR"),
                    help="5 axes 0..1 : étrangeté densité ironie lyrisme agressivité")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--hybride", type=int, default=1, choices=[1, 2, 3])
    ap.add_argument("--compose", action="store_true", help="force la composition de runes")
    ap.add_argument("--chaine", type=int, metavar="TOURS")
    ap.add_argument("--graines", help="JSON Retro-Causal")
    ap.add_argument("--json", metavar="FICHIER")
    ap.add_argument("--stats", action="store_true")
    ap.add_argument("--diffusion", action="store_true")
    ap.add_argument("--ratio", choices=RATIOS, default="3:2")
    ap.add_argument("--lignee", type=int, metavar="N")
    ap.add_argument("--mutation", type=float, default=0.3)
    ap.add_argument("--arbre", metavar="FICHIER")
    ap.add_argument("--sortie", choices=SORTIES + ["auto"], default="auto")
    ap.add_argument("--question", choices=["auto", "simple", "enchasse", "meta", "modele"],
                    default="auto")
    ap.add_argument("--eval", action="store_true",
                    help="active l'évaluation heuristique et le re-tirage")
    ap.add_argument("--eval-seuil", type=float, default=0.55,
                    help="score minimal 0..1 pour accepter un prompt (défaut 0.55)")
    ap.add_argument("--eval-max-essais", type=int, default=5,
                    help="nb max de re-tirages par prompt (défaut 5)")
    ap.add_argument("--eval-rapport", metavar="FICHIER",
                    help="écrit un rapport JSON des scores et rejets")
    ap.add_argument("--eval-seul", metavar="FICHIER",
                    help="ne génère rien : score un lot JSON existant et affiche le rapport")
    a = ap.parse_args()

    if a.stats:
        print(stats())
        return
    if a.mutation is not None and not 0 <= a.mutation <= 1:
        ap.error("--mutation doit être entre 0 et 1")
    if a.eval and not 0 <= a.eval_seuil <= 1:
        ap.error("--eval-seuil doit être entre 0 et 1")

    # --- mode --eval-seul ---
    if a.eval_seul:
        with open(a.eval_seul, encoding="utf-8") as f:
            lot = json.load(f)
        ev = Evaluateur(a.eval_seuil)
        for p in lot:
            ok, score, m = ev.accepter(p)
            p["_eval"] = {"score": score, "ok": ok, "metriques": m}
        rapport = ev.rapport(lot)
        print(json.dumps(rapport, ensure_ascii=False, indent=2))
        rejetes = [p for p in lot if p.get("_eval", {}).get("ok") is False]
        if rejetes:
            print(f"\n{len(rejetes)} prompt(s) sous le seuil {a.eval_seuil} :")
            for p in rejetes:
                print(f"  {p.get('id')}  score={p['_eval']['score']}")
        if a.eval_rapport:
            with open(a.eval_rapport, "w", encoding="utf-8") as f:
                json.dump(rapport, f, ensure_ascii=False, indent=2)
        return

    # --- Chargement des graines avec nettoyage ---
    graines = []
    graines_meta = []
    if a.graines:
        with open(a.graines, encoding="utf-8") as f:
            raw_data = json.load(f)
        raw_data = nettoyer_json(raw_data)
        for item in raw_data:
            prompt_text = item.get("prompt", "")
            questions = [q.strip() for q in re.findall(r"«([^»]+)»", prompt_text)]
            meta = {
                "mode": item.get("mode", item.get("genres", [None])[0] if isinstance(item.get("genres"), list) else None),
                "delta": item.get("delta_cible", item.get("delta", item.get("parametres", {}).get("dose", None))),
                "neologismes": item.get("neologismes", []),
            }
            for q in questions:
                graines.append(q)
                graines_meta.append(meta)

    eval_seuil = a.eval_seuil if a.eval else None

    if a.diffusion:
        g = GlitcherHyperDiffusion(a.seed, a.axes, graines, graines_meta)
        g._heriter_neologismes()
        if a.chaine:
            lot = g.serie(a.chaine, a.modes, a.hybride, a.ratio, a.compose)
            arbre, ev = None, None
            if a.eval:
                ev = Evaluateur(eval_seuil)
                for p in lot:
                    ok, score, m = ev.accepter(p)
                    p["_eval"] = {"score": score, "ok": ok, "metriques": m}
                lot, arbre, ev2 = lot, None, ev
        else:
            lot, arbre, ev = generer_avec_eval(
                g, a.lignee or a.n, a.modes, a.hybride, a.compose,
                a.question, a.sortie, eval_seuil, a.eval_max_essais,
                diffusion=True, lignee=bool(a.lignee), mutation=a.mutation)
    else:
        g = GlitcherHyper(a.seed, a.axes, graines, graines_meta)
        g._heriter_neologismes()
        if a.chaine:
            lot = g.chaine(a.chaine, a.modes, a.compose)
            arbre, ev = None, None
            if a.eval:
                ev = Evaluateur(eval_seuil)
                for p in lot:
                    ok, score, m = ev.accepter(p)
                    p["_eval"] = {"score": score, "ok": ok, "metriques": m}
        else:
            lot, arbre, ev = generer_avec_eval(
                g, a.lignee or a.n, a.modes, a.hybride, a.compose,
                a.question, a.sortie, eval_seuil, a.eval_max_essais,
                diffusion=False, lignee=bool(a.lignee), mutation=a.mutation)

    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(lot, f, ensure_ascii=False, indent=2)
        print(f"{len(lot)} prompts écrits dans {a.json} (seed {g.seed})")
    else:
        for i, p in enumerate(lot, 1):
            if a.diffusion:
                print(f"--- IMAGE {i} · {p['mode']} · Δ = {p['delta']} "
                      f"· format {p['aspect_ratio']} ---")
                print(p["prompt"], end="\n\n")
            else:
                print(f"--- PROMPT {i} · {p['mode']} · Δ = {p['delta']} ---")
                print(p["prompt"], end="\n\n")
        print(f"(seed {g.seed})")

    if a.arbre and arbre:
        with open(a.arbre, "w", encoding="utf-8") as f:
            json.dump(arbre, f, ensure_ascii=False, indent=2)
        print(f"Arbre généalogique écrit dans {a.arbre}")

    if a.eval and ev is not None:
        rapport = ev.rapport(lot)
        print("\n=== RAPPORT D'ÉVALUATION ===")
        print(json.dumps(rapport, ensure_ascii=False, indent=2))
        if a.eval_rapport:
            with open(a.eval_rapport, "w", encoding="utf-8") as f:
                json.dump(rapport, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()