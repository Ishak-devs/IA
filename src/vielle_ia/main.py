#!/usr/bin/env python
import math
import sys
import warnings

from vielle_ia.crew import AnalyseVentes, PlanifVoyage, VeilleIa

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")


def _get_ingredient() -> str:
    ingredient = input("Quel est l'ingrédient principal de la recette ? ").strip()
    if not ingredient:
        raise ValueError("L'ingrédient principal ne peut pas être vide.")
    return ingredient


def run():
    """
    Run the default sales analysis crew.
    """
    run_sales()


def run_recipe():
    """Run the recipe crew."""
    inputs = {"ingredient": _get_ingredient()}

    try:
        VeilleIa().crew().kickoff(inputs=inputs)
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")


def run_sales():
    """Run the sales analysis crew."""
    try:
        AnalyseVentes().crew().kickoff()
    except Exception as e:
        raise Exception(f"An error occurred while running the sales crew: {e}")


def _get_travel_inputs() -> dict[str, str | int | float]:
    destination = input("Ville de destination : ").strip()
    if not destination:
        raise ValueError("La ville de destination ne peut pas être vide.")

    country = input("Pays (en anglais) : ").strip()
    if not country:
        raise ValueError("Le pays ne peut pas être vide.")

    try:
        duree = int(input("Durée du voyage en jours : ").strip())
    except ValueError as error:
        raise ValueError("La durée doit être un nombre entier de jours.") from error
    if duree <= 0:
        raise ValueError("La durée doit être supérieure à zéro.")

    try:
        budget = float(input("Budget en euros : ").strip().replace(",", "."))
    except ValueError as error:
        raise ValueError("Le budget doit être un montant valide en euros.") from error
    if not math.isfinite(budget) or budget <= 0:
        raise ValueError("Le budget doit être supérieur à zéro.")

    return {
        "destination": destination,
        "country": country,
        "duree": duree,
        "budget": budget,
    }


def run_planif_voyage():
    """Run the travel-planning crew."""
    inputs = _get_travel_inputs()
    return PlanifVoyage().crew().kickoff(inputs=inputs)


def train():
    """
    Train the crew for a given number of iterations.
    """
    inputs = {"ingredient": _get_ingredient()}
    try:
        VeilleIa().crew().train(n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")

def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        VeilleIa().crew().replay(task_id=sys.argv[1])

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")

def test():
    """
    Test the crew execution and returns the results.
    """
    inputs = {"ingredient": _get_ingredient()}

    try:
        VeilleIa().crew().test(n_iterations=int(sys.argv[1]), eval_llm=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while testing the crew: {e}")

def run_with_trigger():
    """
    Run the crew with trigger payload.
    """
    import json

    if len(sys.argv) < 2:
        raise Exception("No trigger payload provided. Please provide JSON payload as argument.")

    try:
        trigger_payload = json.loads(sys.argv[1])
    except json.JSONDecodeError:
        raise Exception("Invalid JSON payload provided as argument")

    ingredient = trigger_payload.get("ingredient") if isinstance(trigger_payload, dict) else None
    if not isinstance(ingredient, str) or not ingredient.strip():
        raise ValueError("Le payload du déclencheur doit contenir un ingrédient.")

    inputs = {
        "crewai_trigger_payload": trigger_payload,
        "ingredient": ingredient.strip(),
    }

    try:
        result = VeilleIa().crew().kickoff(inputs=inputs)
        return result
    except Exception as e:
        raise Exception(f"An error occurred while running the crew with trigger: {e}")
