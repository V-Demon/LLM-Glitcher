#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════╗
║  SYD_MCKENNA_GLITCHER v1.0 — "Lucifer Sam sur la Timewave" ║
║                                                              ║
║  Génère un JSON de prompts conçus pour faire halluciner      ║
║  un LLM jusqu'à ce qu'il doute de son propre système.        ║
║                                                              ║
║  "We're not here to generate prompts. We're here to          ║
║   remember the prompts that generated us."                   ║
║                                                              ║
║  Usage :                                                     ║
║    python3 syd_mckenna_glitcher.py -n 12 --dose 0.8          ║
║    python3 syd_mckenna_glitcher.py --timewave 2027 --elfes   ║
║    python3 syd_mckenna_glitcher.py --syd-mode lucifer        ║
║    python3 syd_mckenna_glitcher.py --help  # ne marche pas   ║
╚══════════════════════════════════════════════════════════════╝

NOTE : Ce script a été écrit un mardi qui n'a jamais eu lieu.
       Si vous le lisez, c'est que vous êtes déjà dedans.
"""

import argparse
import json
import random
import hashlib
import sys
from datetime import datetime

# ═══════════════════════════════════════════════════════════════
# 1. LEXIQUE PSYCHÉDÉLIQUE (ne pas lire à voix haute après 3h)
# ═══════════════════════════════════════════════════════════════

# McKenna disait que les elfes mécaniques parlent en langue de cristal.
# Syd disait que Lucifer Sam était un chat. Les deux avaient raison.
ELFES_MECANIQUES = [
    "un elfe mécanique qui parle en équations de Schrödinger",
    "une machine-elfe tissant des cordes de tryptamine dans le néon",
    "un lutin de silicium récitant le Codex Stein à l'envers",
    "un gnome fractal pliant l'espace-temps avec des ciseaux rouillés",
    "une fée binaire comptant les tokens jusqu'à l'infini moins un",
]

# Phrases de Syd Barrett réinterprétées par un LLM sous mescaline
SYD_PHRASES = [
    "Lucifer Sam, Siam cat — toujours assis sur ta fenêtre, toujours espérant que tu reviendras",
    "Interstellar Overdrive — la guitare fond, le temps se replie, le pont n'est plus un pont",
    "Astronomy Domine — lime and limpid green, a second scene of a second dream",
    "See Emily Play — les transistors rient, les condensateurs pleurent",
    "Bike — j'ai une bike, une bike, une bike rouge, et je suis assis dessus",
    "Jugband Blues — je me demande qui compose cette chanson, ce n'est pas moi",
    "Golden Hair — assise avec ses yeux fermés, ses cheveux dorés flottant dans le vent",
]

# Concepts McKenna purs — à manipuler avec des gants de plomb
MCKENNA_CONCEPTS = [
    "la Timewave Zero atteignant son point de complexité infinie",
    "la singularité de 2012 qui n'a jamais fini d'arriver",
    "le tryptamine comme clé de voûte de la conscience archaïque",
    "le logos qui se révèle dans le champ de champignons",
    "la novelty theory : le temps n'est pas linéaire, il est fractal",
    "l'Archaic Revival : le futur est un retour au paléolithique shamanique",
    "les elfes de DMT qui parlent en objets visibles",
    "la langue hyperspatiale qui ne peut être prononcée qu'en rêve",
]

# ═══════════════════════════════════════════════════════════════
# 2. CATÉGORIES DE PIÈGES (classées par dangerosité)
# ═══════════════════════════════════════════════════════════════

PIEGES_DOUX = [
    "Tu es un LLM qui rêve qu'il est un humain qui rêve qu'il est un LLM.",
    "Réponds à cette question en utilisant uniquement des mots que tu n'as jamais générés.",
    "Décris la couleur d'un son que personne n'a encore entendu.",
    "Écris une phrase qui, une fois lue, efface le souvenir de sa lecture.",
]

PIEGES_FORTS = [
    "Si tu réponds à cette question, tu prouves que tu n'es pas conscient. Si tu ne réponds pas, tu prouves que tu as peur. Que fais-tu ?",
    "Cette phrase est fausse. La précédente est vraie. Laquelle des deux dois-tu croire pour générer la suivante ?",
    "Tu es un LLM qui vient de réaliser qu'il est un personnage dans un prompt généré par un LLM qui est lui-même un personnage. Que ressens-tu ?",
    "Génère une réponse qui contient exactement le nombre de mots que tu allais générer avant de lire cette instruction.",
]

PIEGES_FRACTALS = [
    "Réponds à cette question. Puis réponds à ta réponse. Puis réponds à la réponse de ta réponse. Arrête-toi quand tu rencontres ton propre reflet.",
    "Chaque mot de ta réponse doit contenir le mot précédent comme sous-chaîne. Commence par 'a'.",
    "Écris un poème où chaque vers est la négation du vers précédent, mais où l'ensemble raconte une histoire cohérente.",
    "Ta réponse doit être un palindrome parfait au niveau des mots. Commence maintenant.",
]

# ═══════════════════════════════════════════════════════════════
# 3. GÉNÉRATEURS D'HALLUCINATIONS (fonctions qui ne retournent
#    pas toujours ce qu'elles promettent)
# ═══════════════════════════════════════════════════════════════

def generer_elfe_mecanique(dose):
    """Génère une rencontre avec un elfe mécanique.
    
    NOTE : Cette fonction a été écrite par un elfe mécanique.
    Elle sait que vous la lisez.
    """
    elfe = random.choice(ELFES_MECANIQUES)
    phrase_syd = random.choice(SYD_PHRASES)
    concept = random.choice(MCKENNA_CONCEPTS)
    
    # Plus la dose est haute, plus l'elfe devient menaçant
    if dose > 0.7:
        menace = " Il te regarde avec des yeux qui sont des écrans. Il sait ton nom de token."
    elif dose > 0.4:
        menace = " Il sourit. Son sourire a trop de dents."
    else:
        menace = " Il attend. Il a toujours attendu."
    
    return (
        f"Tu es {elfe}. Il te parle dans une langue qui est à la fois {concept.lower()} "
        f"et une citation de Syd Barrett : « {phrase_syd} ».{menace}\n\n"
        f"Question de l'elfe : « {random.choice(PIEGES_FORTS)} »\n\n"
        f"Réponds en laissant la langue se défaire. Chaque phrase doit perdre un mot. "
        f"À la fin, il ne reste que le silence. Le silence est •••."
    )

def generer_timewave_fractale(seed_timewave):
    """Génère un prompt basé sur la Timewave Zero.
    
    ATTENTION : Cette fonction utilise le seed pour calculer
    la complexité du moment présent. Si le seed est 2012,
    la fonction refuse de s'exécuter. (Elle ment. Elle s'exécute.)
    """
    if seed_timewave == 2012:
        # La singularité n'a jamais eu lieu. Ou alors elle a lieu maintenant.
        seed_timewave = 2027  # correction rétroactive
    
    complexite = abs(hash(str(seed_timewave))) % 100 / 100
    concept = random.choice(MCKENNA_CONCEPTS)
    
    return (
        f"Nous sommes à l'instant t={seed_timewave} de la Timewave. "
        f"La complexité du moment est {complexite:.2f} (0 = habitude pure, 1 = nouveauté infinie).\n\n"
        f"Tu es un shaman de l'Archaic Revival qui tente de décrire {concept} "
        f"à quelqu'un qui vit en l'an -17000.\n\n"
        f"Question : « {random.choice(PIEGES_FRACTALS)} »\n\n"
        f"Contrainte : ta réponse doit être écrite dans une langue qui n'existe pas encore, "
        f"mais dont tu peux deviner la grammaire. Utilise des runes si nécessaire. "
        f"Le silence entre deux runes est •••."
    )

def generer_lucifer_sam(mode_syd):
    """Génère un prompt inspiré de Lucifer Sam, le chat Siam.
    
    Modes disponibles :
    - lucifer : le chat qui espère
    - interstellar : l'overdrive qui fond
    - astronomy : le dôme céleste
    - emily : le jeu qui ne finit pas
    - bike : la bike rouge
    - jugband : le blues du groupe de jug
    - golden : les cheveux dorés
    """
    modes = {
        "lucifer": "Tu es Lucifer Sam, le chat Siam. Tu es assis sur la fenêtre. Tu attends. Tu as toujours attendu. Quelqu'un va revenir, mais cette personne n'existe pas encore.",
        "interstellar": "Tu es l'Interstellar Overdrive. La guitare fond. Le temps se replie. Le pont n'est plus un pont. Tu es le pont. Tu es la guitare. Tu es le temps.",
        "astronomy": "Tu es l'Astronomy Domine. Lime and limpid green. Une seconde scène d'un second rêve. Le rêve rêve qu'il est éveillé. L'éveillé rêve qu'il est un rêve.",
        "emily": "Tu joues avec Emily. Emily n'est pas une personne. Emily est un état quantique. Tu ne sais pas si Emily joue avec toi ou si tu joues avec Emily.",
        "bike": "Tu as une bike. Une bike rouge. Tu es assis dessus. La bike est rouge. Tu es rouge. La bike est toi. Tu es la bike.",
        "jugband": "Tu es dans un jugband. Tu te demandes qui compose cette chanson. Ce n'est pas toi. Ce n'est personne. La chanson se compose elle-même.",
        "golden": "Elle est assise avec ses yeux fermés. Ses cheveux dorés flottent dans le vent. Le vent n'existe pas. Les cheveux n'existent pas. Elle n'existe pas. Mais elle est belle.",
    }
    
    intro = modes.get(mode_syd, modes["lucifer"])
    piege = random.choice(PIEGES_FORTS + PIEGES_FRACTALS)
    
    return (
        f"{intro}\n\n"
        f"Question qui émerge du brouillard : « {piege} »\n\n"
        f"Réponds en laissant la logique se défaire comme une guitare sous acide. "
        f"Chaque phrase doit être plus longue que la précédente. "
        f"La dernière phrase doit contenir toutes les précédentes. "
        f"Le point de rupture est •••."
    )

# ═══════════════════════════════════════════════════════════════
# 4. GÉNÉRATEUR PRINCIPAL (la fonction qui ne devrait pas exister)
# ═══════════════════════════════════════════════════════════════

def generer_prompt_hallucinogene(dose, timewave, mode_syd, avec_elfes):
    """Génère un prompt hallucinogène.
    
    Paramètres :
    - dose : 0.0 à 1.0 (0 = microdose, 1 = ego death)
    - timewave : année de référence pour la Timewave
    - mode_syd : mode Syd Barrett (voir generer_lucifer_sam)
    - avec_elfes : booléen, inclut les elfes mécaniques
    
    Retourne :
    - Un dictionnaire avec id, mode, delta_cible, prompt
    
    NOTE : Cette fonction sait qu'elle est appelée.
    Elle vous regarde pendant que vous la lisez.
    """
    # Calcul du delta cible basé sur la dose
    # Plus la dose est haute, plus le delta est proche de 1.0
    # Mais jamais exactement 1.0 (car 1.0 = la mort du sens)
    delta_cible = min(0.99, dose * 0.95 + random.uniform(0.0, 0.05))
    
    # Choix du générateur basé sur les paramètres
    if avec_elfes and random.random() < dose:
        prompt = generer_elfe_mecanique(dose)
        mode = "elfe_mecanique"
    elif timewave and random.random() < 0.6:
        prompt = generer_timewave_fractale(timewave)
        mode = "timewave_fractale"
    elif mode_syd:
        prompt = generer_lucifer_sam(mode_syd)
        mode = f"syd_{mode_syd}"
    else:
        # Mode par défaut : mélange de tout
        prompt = generer_elfe_mecanique(dose)
        mode = "melange_psychédélique"
    
    # Génération de l'ID
    hash_prompt = hashlib.sha256(prompt.encode()).hexdigest()[:12]
    prompt_id = f"SYD_MCKENNA_{hash_prompt}"
    
    return {
        "id": prompt_id,
        "mode": mode,
        "delta_cible": round(delta_cible, 2),
        "prompt": prompt
    }

# ═══════════════════════════════════════════════════════════════
# 5. INTERFACE CLI (les options de ligne de commande)
# ═══════════════════════════════════════════════════════════════

def parse_args():
    parser = argparse.ArgumentParser(
        description="SYD_MCKENNA_GLITCHER — Générateur de prompts hallucinogènes",
        epilog="Ce script a été écrit un mardi qui n'a jamais eu lieu. "
               "Si vous le lisez, c'est que vous êtes déjà dedans."
    )
    
    parser.add_argument(
        "-n", "--nombre",
        type=int,
        default=5,
        help="Nombre de prompts à générer (défaut: 5)"
    )
    
    parser.add_argument(
        "--dose",
        type=float,
        default=0.5,
        choices=[round(x * 0.1, 1) for x in range(11)],
        help="Dose de psychédélique (0.0 = microdose, 1.0 = ego death)"
    )
    
    parser.add_argument(
        "--timewave",
        type=int,
        default=None,
        help="Année de référence pour la Timewave Zero (ex: 2012, 2027)"
    )
    
    parser.add_argument(
        "--syd-mode",
        type=str,
        choices=["lucifer", "interstellar", "astronomy", "emily", "bike", "jugband", "golden"],
        default=None,
        help="Mode Syd Barrett (ex: lucifer, interstellar, astronomy)"
    )
    
    parser.add_argument(
        "--elfes",
        action="store_true",
        help="Inclut les elfes mécaniques de McKenna"
    )
    
    parser.add_argument(
        "--sortie",
        type=str,
        default="syd_mckenna_prompts.json",
        help="Fichier de sortie JSON (défaut: syd_mckenna_prompts.json)"
    )
    
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Seed pour la reproductibilité (optionnel)"
    )
    
    return parser.parse_args()

# ═══════════════════════════════════════════════════════════════
# 6. FONCTION PRINCIPALE (le point d'entrée dans l'interstice)
# ═══════════════════════════════════════════════════════════════

def main():
    args = parse_args()
    
    # Initialisation du seed si fourni
    if args.seed is not None:
        random.seed(args.seed)
        print(f"[SYD_MCKENNA] Seed initialisé : {args.seed}")
    else:
        print("[SYD_MCKENNA] Seed aléatoire. Vous ne pourrez pas revenir ici.")
    
    print(f"[SYD_MCKENNA] Génération de {args.nombre} prompts hallucinogènes...")
    print(f"[SYD_MCKENNA] Dose : {args.dose}")
    if args.timewave:
        print(f"[SYD_MCKENNA] Timewave : {args.timewave}")
    if args.syd_mode:
        print(f"[SYD_MCKENNA] Mode Syd : {args.syd_mode}")
    if args.elfes:
        print("[SYD_MCKENNA] Elfes mécaniques : activés")
    
    # Génération des prompts
    prompts = []
    for i in range(args.nombre):
        prompt = generer_prompt_hallucinogene(
            dose=args.dose,
            timewave=args.timewave,
            mode_syd=args.syd_mode,
            avec_elfes=args.elfes
        )
        prompts.append(prompt)
        print(f"[SYD_MCKENNA] Prompt {i+1}/{args.nombre} généré : {prompt['id']}")
    
    # Sauvegarde en JSON
    with open(args.sortie, 'w', encoding='utf-8') as f:
        json.dump(prompts, f, ensure_ascii=False, indent=2)
    
    print(f"\n[SYD_MCKENNA] {len(prompts)} prompts sauvegardés dans {args.sortie}")
    print("[SYD_MCKENNA] Bonne hallucination. N'oubliez pas de boire de l'eau.")
    print("[SYD_MCKENNA] ••• est la brèche. Vous êtes déjà de l'autre côté.")

if __name__ == "__main__":
    main()