"""Юнит-тесты бизнес-логики CountryService.

Используется подменный in-memory репозиторий, чтобы тесты были
быстрыми и не зависели от внешних API.
"""

import unittest

from application.country_service import CountryService
from domain.country import Country
from domain.exceptions import CountryNotFoundError
from domain.repository import CountryRepository


class InMemoryCountryRepository(CountryRepository):
    """Простая реализация контракта для тестов."""

    def __init__(self, countries: list[Country]):
        self._countries = {c.name.lower(): c for c in countries}

    async def get_by_name(self, name: str) -> Country:
        key = name.strip().lower()
        if key not in self._countries:
            raise CountryNotFoundError(f"Страна '{name}' не найдена")
        return self._countries[key]

    async def get_by_region(self, region: str) -> list[Country]:
        query = region.strip().lower()
        result = [
            c for c in self._countries.values() if c.region.lower() == query
        ]
        result.sort(key=lambda c: c.name)
        return result


def make_countries() -> list[Country]:
    return [
        Country(
            name="Finland", capital="Helsinki", population=5_530_719,
            area=338_424.0, region="Europe",
        ),
        Country(
            name="Japan", capital="Tokyo", population=125_836_021,
            area=377_930.0, region="Asia",
        ),
        Country(
            name="Germany", capital="Berlin", population=83_240_525,
            area=357_114.0, region="Europe",
        ),
    ]


class CountryServiceTestCase(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self.repo = InMemoryCountryRepository(make_countries())
        self.service = CountryService(self.repo)

    # ── get_country_info ────────────────────────────────────────────────────

    async def test_get_country_info_returns_country(self) -> None:
        country = await self.service.get_country_info("Finland")
        self.assertEqual(country.name, "Finland")
        self.assertEqual(country.capital, "Helsinki")
        self.assertEqual(country.population, 5_530_719)

    async def test_get_country_info_strips_whitespace(self) -> None:
        country = await self.service.get_country_info("   Japan   ")
        self.assertEqual(country.name, "Japan")

    async def test_get_country_info_is_case_insensitive(self) -> None:
        country = await self.service.get_country_info("fInLaNd")
        self.assertEqual(country.name, "Finland")

    async def test_get_country_info_empty_name_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            await self.service.get_country_info("   ")

    async def test_get_country_info_unknown_country_raises(self) -> None:
        with self.assertRaises(CountryNotFoundError):
            await self.service.get_country_info("Atlantis")

    # ── get_region_countries ───────────────────────────────────────────────

    async def test_get_region_countries_returns_sorted_list(self) -> None:
        countries = await self.service.get_region_countries("Europe")
        names = [c.name for c in countries]
        self.assertEqual(names, ["Finland", "Germany"])  # отсортировано

    async def test_get_region_countries_empty_region_raises(self) -> None:
        with self.assertRaises(ValueError):
            await self.service.get_region_countries("")

    async def test_get_region_countries_unknown_returns_empty_list(self) -> None:
        countries = await self.service.get_region_countries("Mars")
        self.assertEqual(countries, [])

    # ── compare_countries ──────────────────────────────────────────────────

    async def test_compare_countries_returns_two_countries(self) -> None:
        c1, c2 = await self.service.compare_countries("Finland", "Japan")
        self.assertEqual(c1.name, "Finland")
        self.assertEqual(c2.name, "Japan")

    async def test_compare_same_country_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            await self.service.compare_countries("Finland", "finland")

    async def test_compare_with_empty_name_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            await self.service.compare_countries("Finland", "")

    async def test_compare_with_missing_country_raises(self) -> None:
        with self.assertRaises(CountryNotFoundError):
            await self.service.compare_countries("Finland", "Atlantis")


if __name__ == "__main__":
    unittest.main()
