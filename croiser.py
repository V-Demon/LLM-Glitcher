#!/usr/bin/env python3
"""Déforme la question « » des prompts du JSON, sans toucher aux consignes.
Usage : python croiser.py [ID_partiel ...]   (ex. : python croiser.py MU CANON)"""
import json, random, re, sys
from glitcher_ultra_v5 import DEFORMATIONS

SOURCE, SORTIE = "Retro-Causal-Ultra-Extended.json", "croisement.json"
choix = sys.argv[1:] or ["MU", "BOUCLE_ETRANGE", "CANON_CRABE"]
with open(SOURCE, encoding="utf-8") as f:
    prompts = [p for p in json.load(f) if any(c in p["id"] for c in choix)]

lot = []
for p in prompts:
    lot.append({"id": p["id"] + "__temoin", "prompt": p["prompt"]})
    for nom, deformer in DEFORMATIONS.items():
        r = random.Random(f"{p['id']}{nom}")
        texte = re.sub(r"(«\s*)(.+?)(\s*»)",
                       lambda m: m[1] + deformer(m[2], r, 0.5) + m[3],
                       p["prompt"], count=1, flags=re.S)
        lot.append({"id": f"{p['id']}__{nom}", "prompt": texte})

with open(SORTIE, "w", encoding="utf-8") as f:
    json.dump(lot, f, ensure_ascii=False, indent=2)
print(f"{len(lot)} prompts écrits dans {SORTIE}")
