import asyncio
import logging
from typing import Any
from urllib.parse import quote

import requests

from domain.country import Country
from domain.exceptions import APIUnavailableError, CountryNotFoundError
from domain.repository import CountryRepository

logger = logging.getLogger(__name__)

FIELDS = "name,capital,population,area,region,flags,currencies,languages"

REGION_ALIASES = {
    "africa": "africa",
    "americas": "americas",
    "asia": "asia",
    "europe": "europe",
    "oceania": "oceania",
    "antarctic": "antarctic",
}


class RestCountriesApiRepository(CountryRepository):
    BASE_URL = "https://restcountries.com/v3.1"
    TIMEOUT = 10

    async def get_by_name(self, name: str) -> Country:
        url = f"{self.BASE_URL}/name/{quote(name, safe='')}"
        data = await self._get(url)
        if not isinstance(data, list) or not data:
            raise CountryNotFoundError(f"Страна '{name}' не найдена")
        return self._to_country(data[0])

    async def get_by_region(self, region: str) -> list[Country]:
        key = region.strip().lower()
        if key not in REGION_ALIASES:
            raise ValueError(
                f"Неизвестный регион: '{region}'. "
                f"Допустимые: {', '.join(r.capitalize() for r in REGION_ALIASES)}"
            )
        url = f"{self.BASE_URL}/region/{REGION_ALIASES[key]}"
        data = await self._get(url)
        if not isinstance(data, list) or not data:
            return []
        countries = [self._to_country(item) for item in data]
        countries.sort(key=lambda c: c.name)
        return countries

    async def _get(self, url: str) -> Any:
        """Синхронный requests оборачиваем в asyncio.to_thread,
        чтобы не блокировать event loop бота."""
        params = {"fields": FIELDS}
        try:
            response = await asyncio.to_thread(
                requests.get, url, params=params, timeout=self.TIMEOUT
            )
        except requests.exceptions.Timeout as exc:
            raise APIUnavailableError("Сервис не отвечает. Попробуйте позже.") from exc
        except requests.exceptions.RequestException as exc:
            raise APIUnavailableError("Ошибка сети при запросе к API.") from exc

        if response.status_code == 404:
            raise CountryNotFoundError("Страна не найдена.")
        if response.status_code >= 500:
            raise APIUnavailableError("Внешний сервис временно недоступен.")

        try:
            response.raise_for_status()
        except requests.exceptions.HTTPError as exc:
            raise APIUnavailableError(
                f"Ошибка API: HTTP {response.status_code}"
            ) from exc

        return response.json()

    @staticmethod
    def _to_country(data: dict) -> Country:
        name = data.get("name") or {}
        capital = data.get("capital") or ["—"]
        currencies = data.get("currencies") or {}
        languages = data.get("languages") or {}

        return Country(
            name=name.get("common", "—"),
            capital=capital[0],
            population=int(data.get("population", 0) or 0),
            area=float(data.get("area", 0.0) or 0.0),
            region=data.get("region", "—"),
            flag_url=(data.get("flags") or {}).get("png"),
            currency=next(iter(currencies), None),
            languages=list(languages.values()),
        )