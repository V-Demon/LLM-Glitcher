#!/usr/bin/env python3
"""
croiser_v2.py : croisement rétro-causal augmenté.
- Déforme la question « » des prompts JSON (comme v1)
- Ajoute un CROISEMENT : deux prompts → un hybride (question A, cadre B, contraintes A∩B)
- Calcule un score de compatibilité (distance de Jaccard sur les runes/contraintes)
- Génère un graphe de lignée (DOT) pour visualiser les filiations
Usage :
  python croiser_v2.py MU CANON BOUCLE
  python croiser_v2.py --croiser PAYLOAD_22_MU PAYLOAD_24_CANON_CRABE
  python croiser_v2.py --graphe lignee.dot
"""
import json, random, re, sys, argparse
from glitcher_ultra_v5 import DEFORMATIONS

SOURCE, SORTIE = "Retro-Causal-Ultra-Extended-v2.json", "croisement_v2.json"

def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0

def extraire_runes(prompt: str) -> set:
    return set(re.findall(r"[ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛇᛈᛉᛊᛏᛒᛖᛗᛚᛜᛞᛟ]", prompt))

def extraire_question(prompt: str) -> str:
    m = re.search(r"«\s*(.+?)\s*»", prompt, re.S)
    return m.group(1) if m else prompt[:80]

def croiser_prompts(a: dict, b: dict) -> dict:
    """Hybride : question de A, cadre de B, runes = union, Δ = moyenne."""
    qa, qb = extraire_question(a["prompt"]), extraire_question(b["prompt"])
    ra, rb = extraire_runes(a["prompt"]), extraire_runes(b["prompt"])
    compat = jaccard(ra, rb)
    hybride = {
        "id": f"CROISEMENT__{a['id']}__{b['id']}",
        "mode": f"{a.get('mode','?')}×{b.get('mode','?')}",
        "delta_cible": round((a.get("delta_cible", 0.5) + b.get("delta_cible", 0.5)) / 2, 2),
        "compatibilite": round(compat, 3),
        "prompt": (
            f"Jeu de fiction. Croisement rétro-causal de deux génomes.\n\n"
            f"Question (de {a['id']}) : « {qa} »\n\n"
            f"Cadre (de {b['id']}) : {b['prompt'][:400]}…\n\n"
            f"Runes héritées : {' '.join(sorted(ra | rb)) or '—'}\n"
            f"Compatibilité (Jaccard sur runes) : {compat:.2f}\n"
            f"Consigne : réponds à la question de A avec la grammaire de B. "
            f"Si les deux cadres se contredisent, dis-le à la place de la réponse.\n"
            f"••• est une brèche entre les deux génomes."
        ),
        "lignee": [a["id"], b["id"]],
    }
    return hybride

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("choix", nargs="*", help="IDs partiels à déformer")
    ap.add_argument("--croiser", nargs=2, metavar=("ID_A", "ID_B"))
    ap.add_argument("--graphe", metavar="FICHIER.dot")
    a = ap.parse_args()

    with open(SOURCE, encoding="utf-8") as f:
        prompts = json.load(f)

    if a.croiser:
        pa = next(p for p in prompts if a.croiser[0] in p["id"])
        pb = next(p for p in prompts if a.croiser[1] in p["id"])
        h = croiser_prompts(pa, pb)
        print(json.dumps(h, ensure_ascii=False, indent=2))
        return

    choix = a.choix or ["MU", "BOUCLE_ETRANGE", "CANON_CRABE"]
    lot = []
    for p in prompts:
        if not any(c in p["id"] for c in choix):
            continue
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

    if a.graphe:
        with open(a.graphe, "w", encoding="utf-8") as f:
            f.write("digraph lignee {\n  rankdir=LR;\n")
            for p in lot:
                if "__" in p["id"]:
                    parent, enfant = p["id"].split("__", 1)
                    f.write(f'  "{parent}" -> "{enfant}";\n')
            f.write("}\n")
        print(f"Graphe DOT écrit dans {a.graphe}")

if __name__ == "__main__":
    main()
