import json
import unicodedata
from json import JSONDecodeError
from typing import Type
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class CountryInfoInput(BaseModel):
    country: str = Field(..., description="Nom du pays en anglais.")


class CountryInfoTool(BaseTool):
    name: str = "Informations sur un pays"
    description: str = (
        "Récupère la capitale et la monnaie d'un pays à partir de son nom anglais."
    )
    args_schema: Type[BaseModel] = CountryInfoInput

    def _run(self, country: str) -> str:
        if not country.strip():
            raise ValueError("Le nom du pays ne peut pas être vide.")

        payload = _fetch_json(
            "https://countriesnow.space/api/v0.1/countries/info",
            {"returns": "currency,capital"},
        )
        countries = payload.get("data") if isinstance(payload, dict) else None
        if not isinstance(countries, list):
            raise ValueError(f"Aucune information trouvée pour le pays « {country} ».")

        matches = [
            item
            for item in countries
            if isinstance(item, dict)
            and _normalize(item.get("name", "")) == _normalize(country)
        ]
        if not matches:
            raise ValueError(f"Aucune information trouvée pour le pays « {country} ».")

        info = matches[0]
        capital = info.get("capital") or "non renseignée"
        currency = info.get("currency") or "non renseignée"
        return f"Pays : {info['name']}\nCapitale : {capital}\nMonnaie : {currency}"


class WeatherForecastInput(BaseModel):
    destination: str = Field(..., description="Ville de destination.")
    country: str = Field(..., description="Nom du pays en anglais.")
    duree: int = Field(..., gt=0, description="Durée du voyage en jours.")


class WeatherForecastTool(BaseTool):
    name: str = "Prévisions météo de la destination"
    description: str = (
        "Récupère les prévisions météo quotidiennes disponibles pour une ville "
        "et un pays; la prévision est limitée à 16 jours."
    )
    args_schema: Type[BaseModel] = WeatherForecastInput

    def _run(self, destination: str, country: str, duree: int) -> str:
        if not destination.strip() or not country.strip():
            raise ValueError("La ville et le pays doivent être renseignés.")
        if duree <= 0:
            raise ValueError("La durée du voyage doit être supérieure à zéro.")

        locations = _fetch_json(
            "https://geocoding-api.open-meteo.com/v1/search",
            {
                "name": destination.strip(),
                "count": "10",
                "language": "en",
                "format": "json",
            },
        )
        results = locations.get("results") if isinstance(locations, dict) else None
        if not isinstance(results, list):
            raise ValueError("Aucune donnée de géolocalisation n'a été trouvée.")
        results = [item for item in results if isinstance(item, dict)]
        matching_country = [
            item
            for item in (results or [])
            if _normalize(item.get("country", "")) == _normalize(country)
        ]
        exact_city = [
            item
            for item in matching_country
            if _normalize(item.get("name", "")) == _normalize(destination)
        ]
        candidates = exact_city or matching_country
        if not candidates:
            raise ValueError(
                f"Ville « {destination} » introuvable dans le pays « {country} »."
            )
        if len(candidates) > 1:
            raise ValueError(
                f"Plusieurs lieux correspondent à « {destination} » dans "
                f"« {country} »; précisez davantage la destination."
            )

        location = candidates[0]
        forecast_days = min(duree, 16)
        forecast = _fetch_json(
            "https://api.open-meteo.com/v1/forecast",
            {
                "latitude": str(location["latitude"]),
                "longitude": str(location["longitude"]),
                "daily": (
                    "weather_code,temperature_2m_max,temperature_2m_min,"
                    "precipitation_probability_max"
                ),
                "forecast_days": str(forecast_days),
                "timezone": "auto",
            },
        )
        daily = forecast.get("daily") if isinstance(forecast, dict) else None
        if not isinstance(daily, dict) or not daily.get("time"):
            raise ValueError("Les prévisions météo ne sont pas disponibles.")

        lines = []
        for index, date in enumerate(daily["time"]):
            low = _at(daily.get("temperature_2m_min"), index, "indisponible")
            high = _at(daily.get("temperature_2m_max"), index, "indisponible")
            rain = _at(daily.get("precipitation_probability_max"), index, None)
            code = _at(daily.get("weather_code"), index, None)
            rain_text = f"{rain} %" if rain is not None else "indisponible"
            condition = _weather_description(code)
            lines.append(
                f"- {date} : {condition}, {low} à {high} °C, "
                f"risque de précipitations {rain_text}"
            )

        result = (
            f"Météo pour {location.get('name', destination)}, "
            f"{location.get('country', country)} — prévisions du "
            f"{daily['time'][0]} au {daily['time'][-1]} "
            f"({len(daily['time'])} jours) :\n"
            + "\n".join(lines)
        )
        if duree > len(daily["time"]):
            coverage_note = (
                "Seul le premier jour est couvert par ces prévisions; "
                "la suite n'est pas disponible."
                if len(daily["time"]) == 1
                else f"Seuls les {len(daily['time'])} premiers jours sont couverts "
                "par ces prévisions; la suite n'est pas disponible."
            )
            result += (
                f"\n{coverage_note}"
            )
        return result


def _fetch_json(url: str, params: dict[str, str]) -> object:
    request = Request(
        f"{url}?{urlencode(params)}",
        headers={"User-Agent": "vielle-ia/0.1"},
    )
    try:
        with urlopen(request, timeout=10) as response:
            return json.load(response)
    except (HTTPError, URLError, TimeoutError, JSONDecodeError) as error:
        raise RuntimeError(f"Impossible de récupérer les données depuis {url}.") from error


def _normalize(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value).casefold()
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def _at(values: object, index: int, default: object) -> object:
    if isinstance(values, list) and index < len(values):
        return values[index]
    return default


def _weather_description(code: object) -> str:
    if code is None:
        return "conditions indisponibles"
    if code == 0:
        return "ciel dégagé"
    if code in (1, 2):
        return "partiellement nuageux"
    if code == 3:
        return "couvert"
    if code in (45, 48):
        return "brouillard"
    if code in (51, 53, 55, 56, 57):
        return "bruine"
    if code in (61, 63, 65, 66, 67, 80, 81, 82):
        return "pluie ou averses"
    if code in (71, 73, 75, 77, 85, 86):
        return "neige"
    if code in (95, 96, 99):
        return "orage"
    return f"code météo {code}"
