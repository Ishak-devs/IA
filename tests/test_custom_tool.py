import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from vielle_ia.tools.custom_tool import SalesRevenueTool


class SalesRevenueToolTests(unittest.TestCase):
    def test_calculates_total_and_breakdowns(self):
        csv_content = (
            "date,produit,region,quantite,prix_unitaire\n"
            "2026-01-01,Clavier,Nord,2,10.00\n"
            "2026-01-02,Clavier,Sud,1,15.50\n"
            "2026-01-03,Souris,Nord,3,4.00\n"
        )

        with tempfile.TemporaryDirectory() as directory:
            csv_path = Path(directory) / "ventes.csv"
            csv_path.write_text(csv_content, encoding="utf-8")
            with patch("vielle_ia.tools.custom_tool.SALES_CSV_PATH", csv_path):
                result = SalesRevenueTool()._run(analyze=True)

        self.assertIn("CA total : 47,50 €", result)
        self.assertIn("CA par produit :\n- Clavier : 35,50 €\n- Souris : 12,00 €", result)
        self.assertIn("CA par région :\n- Nord : 32,00 €\n- Sud : 15,50 €", result)

    def test_rejects_csv_missing_required_columns(self):
        with tempfile.TemporaryDirectory() as directory:
            csv_path = Path(directory) / "ventes.csv"
            csv_path.write_text("produit,region\nClavier,Nord\n", encoding="utf-8")
            with patch("vielle_ia.tools.custom_tool.SALES_CSV_PATH", csv_path):
                with self.assertRaisesRegex(ValueError, "colonnes"):
                    SalesRevenueTool()._run(analyze=True)

    def test_requires_explicit_analysis(self):
        with self.assertRaisesRegex(ValueError, "explicitement"):
            SalesRevenueTool()._run(analyze=False)


if __name__ == "__main__":
    unittest.main()
