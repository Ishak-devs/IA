import csv
import math
from collections import defaultdict
from pathlib import Path
from typing import Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field


SALES_CSV_PATH = Path(__file__).resolve().parents[3] / "data" / "ventes.csv"


class SalesAnalysisInput(BaseModel):
    """Input for analyzing the configured sales CSV."""

    analyze: bool = Field(
        ...,
        description="Set to true to analyze the project's configured sales CSV.",
    )


class SalesRevenueTool(BaseTool):
    name: str = "Calculer le chiffre d'affaires"
    description: str = (
        "Lit data/ventes.csv et calcule le chiffre d'affaires total, "
        "par produit et par région."
    )
    args_schema: Type[BaseModel] = SalesAnalysisInput

    def _run(self, analyze: bool) -> str:
        if not analyze:
            raise ValueError("L'analyse du fichier doit être explicitement demandée.")

        total = 0.0
        par_produit: defaultdict[str, float] = defaultdict(float)
        par_region: defaultdict[str, float] = defaultdict(float)
        row_count = 0

        with SALES_CSV_PATH.open(encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            required_columns = {"produit", "region", "quantite", "prix_unitaire"}
            missing_columns = required_columns - set(reader.fieldnames or [])
            if missing_columns:
                raise ValueError(
                    "Le CSV doit contenir les colonnes : "
                    + ", ".join(sorted(required_columns))
                )

            for row_number, row in enumerate(reader, start=2):
                try:
                    quantity = int(row["quantite"])
                    unit_price = float(row["prix_unitaire"])
                except (TypeError, ValueError) as error:
                    raise ValueError(
                        f"Quantité ou prix invalide à la ligne {row_number} du CSV."
                    ) from error

                product = (row["produit"] or "").strip()
                region = (row["region"] or "").strip()
                if not product or not region:
                    raise ValueError(
                        f"Produit ou région manquant à la ligne {row_number} du CSV."
                    )
                if quantity < 0 or not math.isfinite(unit_price) or unit_price < 0:
                    raise ValueError(
                        f"Quantité ou prix négatif/invalide à la ligne {row_number} du CSV."
                    )

                revenue = quantity * unit_price
                total += revenue
                par_produit[product] += revenue
                par_region[region] += revenue
                row_count += 1

        if row_count == 0:
            raise ValueError("Le CSV ne contient aucune ligne de vente.")

        def formater(montants: dict[str, float]) -> str:
            lignes = sorted(
                montants.items(),
                key=lambda item: (-item[1], item[0].casefold()),
            )
            return "\n".join(
                f"- {nom} : {_formater_euros(montant)} €"
                for nom, montant in lignes
            )

        return (
            f"CA total : {_formater_euros(total)} €\n\n"
            f"CA par produit :\n{formater(par_produit)}\n\n"
            f"CA par région :\n{formater(par_region)}"
        )


def _formater_euros(montant: float) -> str:
    return f"{montant:,.2f}".replace(",", " ").replace(".", ",")
