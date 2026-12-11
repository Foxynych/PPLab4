import json
import logging
from pathlib import Path

from domain.country import Country
from domain.exceptions import CountryNotFoundError
from domain.repository import CountryRepository

logger = logging.getLogger(__name__)


class LocalCountryRepository(CountryRepository):
    def __init__(self, json_path: Path):
        self.json_path = Path(json_path)
        self._countries: list[dict] = []
        self._load()

    def _load(self) -> None:
        if not self.json_path.exists():
            raise FileNotFoundError(
                f"Файл данных не найден: {self.json_path}. "
                f"Скачайте countries.json и положите в data/."
            )
        with self.json_path.open("r", encoding="utf-8") as f:
            self._countries = json.load(f)
        logger.info("Загружено %d стран из %s", len(self._countries), self.json_path)

    async def get_by_name(self, name: str) -> Country:
        query = name.strip().lower()
        if not query:
            raise CountryNotFoundError("Название страны не задано.")

        for item in self._countries:
            names = item.get("name") or {}
            common = (names.get("common") or "").lower()
            official = (names.get("official") or "").lower()
            if query == common or query == official:
                return self._to_country(item)

        for item in self._countries:
            names = item.get("name") or {}
            common = (names.get("common") or "").lower()
            if query in common:
                return self._to_country(item)

        raise CountryNotFoundError(f"Страна '{name}' не найдена.")

    async def get_by_region(self, region: str) -> list[Country]:
        query = region.strip().lower()
        valid = {"africa", "americas", "asia", "europe", "oceania", "antarctic"}
        if query not in valid:
            raise ValueError(
                f"Неизвестный регион: '{region}'. "
                f"Допустимые: {', '.join(sorted(valid))}"
            )
        result = [
            self._to_country(item)
            for item in self._countries
            if (item.get("region") or "").lower() == query
        ]
        result.sort(key=lambda c: c.name)
        return result

    @staticmethod
    def _to_country(data: dict) -> Country:
        names = data.get("name") or {}
        capital = data.get("capital") or ["—"]
        currencies = data.get("currencies") or {}
        languages = data.get("languages") or {}
        flags = data.get("flags") or {}

        flag_url = None
        if isinstance(flags, dict):
            flag_url = flags.get("png") or flags.get("svg")
            if not flag_url:
                for value in flags.values():
                    if isinstance(value, str) and value.startswith("http"):
                        flag_url = value
                        break

        return Country(
            name=names.get("common", "—"),
            capital=capital[0] if capital else "—",
            population=int(data.get("population", 0) or 0),
            area=float(data.get("area", 0.0) or 0.0),
            region=data.get("region", "—") or "—",
            flag_url=flag_url,
            currency=next(iter(currencies), None),
            languages=list(languages.values()),
        )
