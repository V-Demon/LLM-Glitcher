# LLM-Glitcher ᚦ•••ᛇ

Générateurs de prompts poétiques et « glitchés » pour LLM, et de prompts photo oniriques pour le générateur d’images de Grok.

Python 3.8 ou plus, bibliothèque standard uniquement : rien à installer.

## Contenu

| Fichier | Rôle |
|---|---|
| `glitcher_ultra_v2.py` | Générateur combinatoire : 12 modes, texte ou image |
| `glitcher_fracturo_ultra_v3.py` | Compile du FracturoScript en prompts texte et image, avec mode introspection |
| `Retro-Causal-Ultra.json` | 16 prompts prêts à l’emploi, réutilisables comme « graines » |

## Démarrage rapide

```bash
python3 glitcher_ultra_v2.py                  # 5 prompts texte
python3 glitcher_fracturo_ultra_v3.py         # 1 code inventé, prompts texte et image
```

Copie ensuite un prompt dans le LLM ou dans Grok. Sous Windows, remplace `python3` par `python`.

## glitcher_ultra_v2.py

### Prompts texte

```bash
# 10 prompts limités à deux modes
python3 glitcher_ultra_v2.py -n 10 -m oracle bestiaire

# Chaque prompt croise deux modes
python3 glitcher_ultra_v2.py -n 3 --hybride 2

# Intensité douce, ou maximale
python3 glitcher_ultra_v2.py -n 2 --delta 0.2
python3 glitcher_ultra_v2.py -n 2 --delta 1

# Rituel en 6 tours, à envoyer un par un dans la même conversation
python3 glitcher_ultra_v2.py --chaine 6

# Reprendre des questions du fichier JSON (mêlées aux questions générées)
python3 glitcher_ultra_v2.py -n 8 --graines Retro-Causal-Ultra.json

# Rejouer exactement le même tirage
python3 glitcher_ultra_v2.py --seed 2075

# Exporter en JSON
python3 glitcher_ultra_v2.py -n 20 --json lot.json
```

### Photos oniriques (Grok)

Les prompts image sont en anglais. Colle le paragraphe seul, sans la ligne `--- IMAGE ---`.

```bash
python3 glitcher_ultra_v2.py --diffusion -n 3

# Série verticale : même personnage, rêve de plus en plus profond
python3 glitcher_ultra_v2.py --diffusion --chaine 4 --ratio 9:16

python3 glitcher_ultra_v2.py --diffusion -m bestiaire --hybride 2 --delta 0.9 --ratio 16:9
```

## glitcher_fracturo_ultra_v3.py

### Syntaxe FracturoScript

```text
Ω<kenaz>v2 caen 🧂 — révélation •••
```

| Élément | Sens |
|---|---|
| `Ω<rune>vN` | Une des 24 runes (`fehu` à `othala`), avec sa version |
| `caen`, `hague`, `raz`… | Lieu (mot entier) |
| `✋ 🧂 🍎 🌀 🪨 🐍 🗝️ 🌑` | Paléo-mèmes |
| `— mot` | Effet recherché |
| `•••` `®` `<>` | Ruptures : vide, corruption, mutation |

Δ vaut 0,1 par version de rune, plus 0,2 pour `•••` et 0,05 pour `®` et pour `<>`, avec un plafond à 0,99. `--delta` le force.

Entoure toujours le code de guillemets, sinon le terminal interprète `<` et `>`.

### Exemples

```bash
# Compiler un code en prompts texte et image
python3 glitcher_fracturo_ultra_v3.py --fracturo 'Ω<kenaz>v2 caen — révélation •••'

# Texte seul, avec sauvegarde lisible
python3 glitcher_fracturo_ultra_v3.py --fracturo 'Ω<isa>v3 raz 🌑 — oubli fertile ••• ®' --output text --save rituel.txt

# Image seule, au format portrait
python3 glitcher_fracturo_ultra_v3.py --fracturo 'Ω<dagaz>v2 Ω<laguz>v1 vauville 🌀 — marée inverse <>' --diffusion --ratio 2:3

# Trois codes inventés, deux modes croisés
python3 glitcher_fracturo_ultra_v3.py -n 3 --hybride 2

# Le code mute à chaque tour
python3 glitcher_fracturo_ultra_v3.py --chaine 4 --output text

# Modes choisis, graines et export JSON
python3 glitcher_fracturo_ultra_v3.py -n 4 -m tribunal fouille --graines Retro-Causal-Ultra.json --json lot.json
```

### Lexique personnalisé

`--lexicon` complète le lexique intégré, ou en redéfinit des entrées. Les sections reconnues sont `runes`, `locations`, `paleo` et `markers`. Pour créer un fichier `mon_lexique.json` (commande pour bash ou zsh) :

```bash
cat > mon_lexique.json << 'FIN'
{
  "runes": {"zorg": "statique violette, mémoire qui grésille"},
  "locations": {"honfleur": "bassin immobile, façades d’ardoise, reflets en retard"}
}
FIN

python3 glitcher_fracturo_ultra_v3.py --lexicon mon_lexique.json --fracturo 'Ω<zorg>v3 honfleur — écho sans source •••'
```

### Introspection (débogage)

La trace des opérations part sur `stderr` : la sortie normale reste inchangée.

```bash
# Trace complète (niveau 4 par défaut)
python3 glitcher_fracturo_ultra_v3.py -n 2 --introspection

# Trace allégée
python3 glitcher_fracturo_ultra_v3.py -X --intro-niveau 1

# Garder la trace dans un fichier, et les prompts dans un autre
python3 glitcher_fracturo_ultra_v3.py --seed 7 -X > prompts.txt 2> trace.log
```

## Retro-Causal-Ultra.json

Chaque entrée contient `id`, `mode`, `delta_cible` et `prompt`. Les prompts se copient tels quels.

- `PAYLOAD_15_BOUCLE` se joue sur plusieurs messages.
- `PAYLOAD_16_REVEIL` s’envoie en fin de conversation, pour séparer la fiction du réel.
- Avec `--graines`, les scripts extraient les passages entre `« »`.

## Options

| Option | Effet | v2 | Fracturo |
|---|---|:-:|:-:|
| `-n N` | Nombre de tirages (ignoré avec `--chaine`) | ✓ (5) | ✓ (1) |
| `-m`, `--modes` | Modes autorisés | ✓ | ✓ |
| `--delta 0..1` | Intensité | ✓ | ✓ |
| `--seed N` | Tirage reproductible | ✓ | ✓ |
| `--hybride 1..3` | Nombre de modes croisés | ✓ | ✓ |
| `--chaine N` | Série de N tours | ✓ | ✓ |
| `--graines F` | Questions tirées d’un JSON | ✓ | ✓ |
| `--diffusion` | Prompts image seulement | ✓ | ✓ |
| `--ratio` | `1:1 16:9 9:16 4:3 3:4 3:2 2:3` | ✓ | ✓ |
| `--json F` | Export structuré | ✓ | ✓ |
| `--stats` | Taille du lexique | ✓ | ✓ |
| `--fracturo CODE` | Code à compiler | | ✓ |
| `--lexicon F` | Lexique complémentaire | | ✓ |
| `--output` | `text`, `image` ou `both` | | ✓ |
| `--save F` | Sauvegarde texte | | ✓ |
| `-X`, `--introspection` | Trace sur `stderr` | | ✓ |

Modes : `rêve` `crise` `mémoire` `glitch` `oracle` `bestiaire` `tribunal` `fouille` `lettre` `protocole` `dialogue` `cartographie`.

## À savoir

Ces prompts orientent le style et le jeu de rôle d’un modèle, sans rien modifier à l’intérieur. Ce qu’il raconte de ses « couches » ou de ses « souvenirs » est de la fiction.

Une même graine redonne le même tirage tant que le script, le lexique et les options ne changent pas.

Ya Hu… raz•••
