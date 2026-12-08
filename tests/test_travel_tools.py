import unittest
from unittest.mock import patch

from vielle_ia.tools.travel_tools import CountryInfoTool, WeatherForecastTool


class TravelToolsTests(unittest.TestCase):
    @patch("vielle_ia.tools.travel_tools._fetch_json")
    def test_country_tool_formats_country_details(self, fetch_json):
        fetch_json.return_value = {
            "data": [{"name": "France", "capital": "Paris", "currency": "EUR"}]
        }

        result = CountryInfoTool()._run(country="France")

        self.assertIn("Capitale : Paris", result)
        self.assertIn("Monnaie : EUR", result)

    @patch("vielle_ia.tools.travel_tools._fetch_json")
    def test_weather_tool_uses_matching_city_and_limits_forecast(self, fetch_json):
        fetch_json.side_effect = [
            {
                "results": [
                    {
                        "name": "Paris",
                        "country": "France",
                        "latitude": 48.85,
                        "longitude": 2.35,
                    }
                ]
            },
            {
                "daily": {
                    "time": ["2026-12-08"],
                    "weather_code": [0],
                    "temperature_2m_min": [4],
                    "temperature_2m_max": [10],
                    "precipitation_probability_max": [5],
                }
            },
        ]

        result = WeatherForecastTool()._run(
            destination="Paris",
            country="France",
            duree=20,
        )

        self.assertIn("ciel dégagé, 4 à 10 °C", result)
        self.assertIn("Seul le premier jour est couvert", result)
        self.assertEqual(fetch_json.call_args_list[1].args[1]["forecast_days"], "16")

    @patch("vielle_ia.tools.travel_tools._fetch_json")
    def test_weather_tool_rejects_city_outside_requested_country(self, fetch_json):
        fetch_json.return_value = {
            "results": [
                {
                    "name": "Paris",
                    "country": "United States",
                    "latitude": 33.66,
                    "longitude": -95.55,
                }
            ]
        }

        with self.assertRaisesRegex(ValueError, "introuvable"):
            WeatherForecastTool()._run(
                destination="Paris",
                country="France",
                duree=3,
            )


if __name__ == "__main__":
    unittest.main()
