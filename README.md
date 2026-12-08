# Vielle IA — recettes, nutrition et ventes

Ce projet utilise [CrewAI](https://crewai.com) pour faire collaborer des agents IA. Une crew crée une recette et en estime les valeurs nutritionnelles; une crew séparée analyse les ventes du fichier `data/ventes.csv`.

## Installation

Le projet nécessite Python >=3.10 et <3.14 ainsi que [uv](https://docs.astral.sh/uv/).

Installez les dépendances avec :

```bash
uv sync
```

Ajoutez votre clé API et le nom du modèle dans le fichier `.env` (par exemple `OPENAI_API_KEY` et `MODEL`).

## Lancer le projet

Depuis la racine du projet :

```bash
crewai run
```

Lancez `crewai run` pour analyser les ventes et créer `ventes.md`.

Pour créer une recette, lancez `uv run run_recipe`; le programme demande l'ingrédient principal et écrit le résultat dans `recette.md`.

Le fichier `data/ventes.csv` doit être présent pour l'analyse des ventes.

## Configuration

- `src/vielle_ia/config/agents.yaml` définit les rôles et objectifs des agents.
- `src/vielle_ia/config/tasks.yaml` décrit les tâches de chaque crew.
- `src/vielle_ia/tools/custom_tool.py` calcule le chiffre d'affaires total et ses répartitions par produit et région.
- `src/vielle_ia/crew.py` contient les deux crews : la recette en hiérarchique et l'analyse des ventes en séquentiel.
