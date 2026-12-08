import unittest
from unittest.mock import patch

from vielle_ia.main import _get_travel_inputs


class TravelInputTests(unittest.TestCase):
    @patch("builtins.input", side_effect=["Paris", "France", "3", "500,50"])
    def test_reads_and_normalizes_travel_inputs(self, _input):
        self.assertEqual(
            _get_travel_inputs(),
            {
                "destination": "Paris",
                "country": "France",
                "duree": 3,
                "budget": 500.5,
            },
        )

    @patch("builtins.input", side_effect=["Paris", "France", "0"])
    def test_rejects_non_positive_duration(self, _input):
        with self.assertRaisesRegex(ValueError, "durée doit être supérieure"):
            _get_travel_inputs()

    @patch("builtins.input", side_effect=["Paris", "France", "3", "NaN"])
    def test_rejects_non_finite_budget(self, _input):
        with self.assertRaisesRegex(ValueError, "budget doit être supérieur"):
            _get_travel_inputs()


if __name__ == "__main__":
    unittest.main()
