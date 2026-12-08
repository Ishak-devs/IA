# Vielle IA — recettes, nutrition et ventes

Ce projet utilise [CrewAI](https://crewai.com) pour faire collaborer des agents IA. Une crew crée une recette et en estime les valeurs nutritionnelles, une crew analyse les ventes du fichier `data/ventes.csv`, et une crew prépare un carnet de voyage.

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

Pour planifier un voyage, lancez `uv run planif_voyage`; le programme demande la ville, le pays (en anglais), la durée en jours et le budget en euros, puis écrit le carnet dans `voyage.md`. La crew utilise CountriesNow et Open-Meteo pour les informations du pays et la météo; aucun compte API n'est requis. Les prévisions météo sont limitées à 16 jours.

Le fichier `data/ventes.csv` doit être présent pour l'analyse des ventes.

## Configuration

- `src/vielle_ia/config/agents.yaml` définit les rôles et objectifs des agents.
- `src/vielle_ia/config/tasks.yaml` décrit les tâches de chaque crew.
- `src/vielle_ia/config/travel_agents.yaml` et `travel_tasks.yaml` définissent les agents et tâches de planification de voyage.
- `src/vielle_ia/tools/custom_tool.py` calcule le chiffre d'affaires total et ses répartitions par produit et région.
- `src/vielle_ia/tools/travel_tools.py` récupère les informations pays et météo utilisées par la crew voyage.
- `src/vielle_ia/crew.py` contient les crews recette, analyse des ventes et planification de voyage.
