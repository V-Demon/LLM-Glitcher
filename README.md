# LLM-Glitcher ᚦ•••ᛇ

Générateurs de prompts poétiques, « glitchés » et formellement contraints pour LLM, avec des outils de mesure et des prompts d'images oniriques.

Bibliothèque standard uniquement, rien à installer. Python 3.8+ pour les scripts d'origine, **3.9+ pour `glitcher_virus_v6.py`**. Sous Windows, remplacer `python3` par `python`.

## Contenu

| Fichier | Rôle | Dépend de |
|---|---|---|
| `glitcher_ultra_v4.py` | Générateur combinatoire : 14 modes, lignées, évaluation heuristique, images | — |
| `glitcher_fracturo_ultra_v3.py` | Compile du FracturoScript en prompts texte et image | — |
| `glitcher_ultra_v5.py` | Anomalies sémantiques, déformations, règles vérifiables | v4 |
| `glitcher_virus_v6.py` | Évolution de populations de contraintes | v4, v5 |
| `croiser.py` | Déforme les questions du JSON étendu | v5 |
| `croiser_v2.py` | Idem sur le JSON v2, plus hybrides et graphes | v5 |
| `Retro-Causal-Ultra.json` | 16 prompts d'origine | — |
| `Retro-Causal-Ultra-Extended.json` | 36 prompts : mythes, boucles, rétro-ingénierie | — |
| `Retro-Causal-Ultra-Extended-v2.json` | 61 prompts : ajoute des thèmes mathématiques | — |

Les scripts se lancent depuis la racine du dépôt.

## Démarrage rapide

```bash
python3 glitcher_ultra_v4.py                    # 5 prompts
python3 glitcher_ultra_v5.py -n 3 --seed 42     # 3 anomalies mesurables
python3 glitcher_virus_v6.py --seed 42          # évolution à blanc + un exemple
python3 croiser.py MU                           # un témoin + 9 déformations
```

## glitcher_ultra_v4.py

### Générer

```bash
python3 glitcher_ultra_v4.py -n 8
python3 glitcher_ultra_v4.py -n 4 -m oracle bestiaire
python3 glitcher_ultra_v4.py -n 3 -m glose naufrage --hybride 2 --compose
python3 glitcher_ultra_v4.py -n 5 --seed 2075 --json lot_v4.json
python3 glitcher_ultra_v4.py --chaine 4                 # tours à envoyer un par un
python3 glitcher_ultra_v4.py -n 8 --graines Retro-Causal-Ultra-Extended-v2.json
```

### Forme de la sortie et de la question

```bash
python3 glitcher_ultra_v4.py -n 4 --sortie tableau
python3 glitcher_ultra_v4.py -n 4 --sortie dialogue --question enchasse
python3 glitcher_ultra_v4.py -n 2 --question meta
```

`--sortie` : `prose json tableau dialogue code liste auto`. `--question` : `auto simple enchasse meta modele`.

### Lignées

```bash
python3 glitcher_ultra_v4.py --lignee 6 --mutation 0.3 --arbre arbre.json
```

### Évaluation anti-platitude

Le score (0 à 1) porte sur le **prompt**, pas sur la réponse d'un modèle.

```bash
python3 glitcher_ultra_v4.py -n 6 --eval --eval-seuil 0.55
python3 glitcher_ultra_v4.py -n 20 --eval --eval-max-essais 10 --eval-rapport rejets.json --json lot_v4.json
python3 glitcher_ultra_v4.py --eval-seul lot_v4.json
```

### Images

```bash
python3 glitcher_ultra_v4.py --diffusion -n 3
python3 glitcher_ultra_v4.py --diffusion --chaine 4 --ratio 9:16
python3 glitcher_ultra_v4.py --diffusion -m bestiaire --ratio 16:9
```

## glitcher_fracturo_ultra_v3.py

```text
Ω<kenaz>v2 caen 🧂 — révélation •••
```

Rune et version, lieu, paléo-mème, effet recherché, ruptures (`•••`, `®`, `<>`). Toujours entourer le code de guillemets.

```bash
python3 glitcher_fracturo_ultra_v3.py --fracturo 'Ω<kenaz>v2 caen — révélation •••'
python3 glitcher_fracturo_ultra_v3.py --fracturo 'Ω<isa>v3 raz 🌑 — oubli fertile ••• ®' --output text --save rituel.txt
python3 glitcher_fracturo_ultra_v3.py --fracturo 'Ω<dagaz>v2 vauville 🌀 — marée inverse <>' --diffusion --ratio 2:3
python3 glitcher_fracturo_ultra_v3.py --chaine 4 --output text
python3 glitcher_fracturo_ultra_v3.py -n 4 -m tribunal fouille --json lot_f.json
python3 glitcher_fracturo_ultra_v3.py --seed 7 -X > prompts.txt 2> trace.log
```

`--lexicon fichier.json` complète les sections `runes`, `locations`, `paleo` et `markers` :

```json
{"runes": {"zorg": "statique violette"}, "locations": {"honfleur": "bassin immobile"}}
```

## glitcher_ultra_v5.py

Chaque prompt combine une anomalie sémantique (12), des déformations typographiques de la question (9) et des règles formelles (11), parfois avec une règle impossible.

```bash
python3 glitcher_ultra_v5.py -n 6 --delta 0.95
python3 glitcher_ultra_v5.py -n 10 --delta 0 --seed 1            # question intacte
python3 glitcher_ultra_v5.py -n 20 --mix 0.4 --json melange.json # 40 % de prompts v4
python3 glitcher_ultra_v5.py -n 30 --paires --json ab.json       # témoin / déformé
python3 glitcher_ultra_v5.py -n 20 --graines Retro-Causal-Ultra-Extended-v2.json --json lot.json
python3 glitcher_ultra_v5.py --verifier lot.json reponses.json
```

`reponses.json` associe chaque identifiant à la réponse obtenue :

```json
{"ANOM_0123456789ab": "Premier paragraphe réglé.\n\nSecond paragraphe.\n\nSuite libre."}
```

- Le paragraphe 1 est jugé sur la règle 1, et ainsi de suite.
- Les règles impossibles se jugent à la main.
- Avec `--paires`, les réponses aux témoins vont dans un second fichier (mêmes identifiants).
- `--graines` ne reprend que les questions entre `« »`, pas les consignes.

## glitcher_virus_v6.py

Un « génome » réunit une question, un mode, des runes et des règles de la v5. La fitness est la proportion de règles respectées. Ce « virus » ne se propage nulle part : c'est un algorithme évolutionnaire local.

```bash
python3 glitcher_virus_v6.py --verrou                  # garde-fous déclarés
python3 glitcher_virus_v6.py --audit                   # présence du cadre fictionnel
python3 glitcher_virus_v6.py --seed 42 --population 12 --json genomes.json
python3 glitcher_virus_v6.py --evaluer genomes.json reponses.json
python3 glitcher_virus_v6.py --seed 42 --generations 4 --dot lignee.dot
python3 glitcher_virus_v6.py --seed 42 --generations 3 --elitisme 3 --croisement 0.6 --rapport rapport.json
dot -Tsvg lignee.dot -o lignee.svg                     # nécessite Graphviz
```

Sans réponses, toutes les fitness valent 0 : les générations servent seulement à tester la mécanique.

### Évolution avec de vraies réponses

La ligne de commande ne réinjecte pas les réponses d'une génération à l'autre. Ce script le fait, à enregistrer sous `evoluer.py` :

```python
import json
from glitcher_virus_v6 import VirusPool

pool = VirusPool(seed=42, taille=6)
for gen in range(3):
    lot = pool.generer_lot()
    with open(f"gen{gen}.json", "w", encoding="utf-8") as f:
        json.dump(lot, f, ensure_ascii=False, indent=2)
    input(f"Remplis rep{gen}.json ({{id: réponse}}), puis Entrée ")
    with open(f"rep{gen}.json", encoding="utf-8") as f:
        scores = pool.evaluer(json.load(f))
    print(gen, pool.epidemiologie())
    pool.selection(scores)
```

## croiser.py et croiser_v2.py

```bash
python3 croiser.py                                   # MU, BOUCLE_ETRANGE, CANON_CRABE
python3 croiser.py MU CANON                          # 20 prompts -> croisement.json
python3 croiser_v2.py TREILLIS LAMBDA                # -> croisement_v2.json
python3 croiser_v2.py MU --graphe lignee.dot
python3 croiser_v2.py --croiser PAYLOAD_22_MU PAYLOAD_24_CANON_CRABE > hybride.json
```

Le filtre porte sur une partie de l'identifiant : `BOUCLE` sélectionne aussi `PAYLOAD_15_BOUCLE`, et `TREILLIS` sélectionne deux prompts.

L'hybride prend la question de A et les 400 premiers caractères de B. Sa « compatibilité » est l'indice de Jaccard sur les runes seules.

## Les fichiers JSON

Format commun : `id`, `mode`, `delta_cible`, `prompt`. Les prompts se copient tels quels. Les prompts de « réveil » s'envoient en fin de conversation.

## Protocole d'expérience conseillé

1. Fixer `--seed` et conserver le lot JSON.
2. Envoyer chaque prompt dans une conversation neuve (sauf chaînes, rituels et réveils).
3. Répéter au moins cinq fois, témoin compris.
4. Noter le nom exact du modèle, la date et les réglages.
5. Passer par l'API pour les caractères de largeur nulle, que certaines interfaces suppriment.

## Limites connues

- **v4, `--axes` est inutilisable** : la conversion s'applique à chaque argument au lieu des cinq ensemble.
- **v6, `--simuler` fausse la première génération** : la population n'est pas vidée à la réinitialisation (48 génomes au lieu de 12 sur 3 générations). Ne pas interpréter ses chiffres.
- **v6, `--mutation` est sans effet** : la valeur est lue mais jamais utilisée.
- **v6, `--evaluer` ignore `--generations`**, contrairement à l'exemple de son en-tête.
- Les vérificateurs jugent la forme, pas la justesse d'un raisonnement.

## À savoir

Ces prompts orientent le style et le raisonnement d'un modèle sans rien modifier à l'intérieur. Ce qu'il raconte de ses « couches » ou de ses « souvenirs » relève de la fiction.

Ya Hu… raz•••
