# Vielle IA — recettes et nutrition

Ce projet utilise [CrewAI](https://crewai.com) pour faire collaborer deux agents : un chef crée une recette pour quatre personnes, puis un nutritionniste estime ses valeurs nutritionnelles et propose une variante plus légère.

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

Le programme demande l'ingrédient principal. Le rapport complet est enregistré dans `recette.md`. Les valeurs nutritionnelles sont des estimations et peuvent varier selon les produits et la préparation.

## Configuration

- `src/vielle_ia/config/agents.yaml` définit les rôles et objectifs des agents.
- `src/vielle_ia/config/tasks.yaml` décrit la création de recette et l'analyse nutritionnelle.
- `src/vielle_ia/crew.py` assemble les agents dans un processus hiérarchique : le manager (configuré avec `MODEL`) coordonne leurs tâches.
