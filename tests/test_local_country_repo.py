"""Юнит-тесты LocalCountryRepository на мини-фикстуре.

Проверяет, что локальный JSON-репозиторий корректно реализует контракт
CountryRepository: поиск по названию, частичное совпадение, регионы,
а также корректное преобразование JSON в доменную сущность.
"""

import json
import tempfile
import unittest
from pathlib import Path

from domain.exceptions import CountryNotFoundError
from infrastructure.local_country_repo import LocalCountryRepository

FIXTURE = Path(__file__).parent / "countries.json"


class LocalCountryRepositoryTestCase(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.repo = LocalCountryRepository(FIXTURE)

    # ── get_by_name ────────────────────────────────────────────────────────

    async def test_get_by_name_exact(self) -> None:
        country = await self.repo.get_by_name("Finland")
        self.assertEqual(country.name, "Finland")
        self.assertEqual(country.capital, "Helsinki")
        self.assertEqual(country.population, 5_530_719)
        self.assertEqual(country.region, "Europe")
        self.assertIsNotNone(country.flag_url)

    async def test_get_by_name_official(self) -> None:
        country = await self.repo.get_by_name("Republic of Finland")
        self.assertEqual(country.name, "Finland")

    async def test_get_by_name_case_insensitive(self) -> None:
        country = await self.repo.get_by_name("jApAn")
        self.assertEqual(country.name, "Japan")

    async def test_get_by_name_partial_match(self) -> None:
        # "Germ" — вхождение в "Germany"
        country = await self.repo.get_by_name("Germ")
        self.assertEqual(country.name, "Germany")

    async def test_get_by_name_not_found_raises(self) -> None:
        with self.assertRaises(CountryNotFoundError):
            await self.repo.get_by_name("Atlantis")

    async def test_get_by_name_empty_raises(self) -> None:
        with self.assertRaises(CountryNotFoundError):
            await self.repo.get_by_name("   ")

    # ── get_by_region ──────────────────────────────────────────────────────

    async def test_get_by_region_returns_only_that_region(self) -> None:
        countries = await self.repo.get_by_region("Europe")
        names = [c.name for c in countries]
        self.assertEqual(names, ["Finland", "Germany"])

    async def test_get_by_region_is_case_insensitive(self) -> None:
        countries = await self.repo.get_by_region("asia")
        names = [c.name for c in countries]
        self.assertEqual(names, ["Japan"])

    async def test_get_by_region_unknown_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            await self.repo.get_by_region("Mars")

    async def test_get_by_region_empty_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            await self.repo.get_by_region("   ")

    async def test_get_by_region_no_countries_returns_empty_list(self) -> None:
        countries = await self.repo.get_by_region("Antarctic")
        self.assertEqual(countries, [])

    # ── Конверсия полей ────────────────────────────────────────────────────

    async def test_conversion_preserves_currency_and_languages(self) -> None:
        country = await self.repo.get_by_name("Finland")
        self.assertEqual(country.currency, "EUR")
        self.assertIn("Finnish", country.languages)
        self.assertIn("Swedish", country.languages)


class LocalCountryRepositoryFileErrorsTestCase(unittest.IsolatedAsyncioTestCase):
    async def test_missing_file_raises_file_not_found(self) -> None:
        with self.assertRaises(FileNotFoundError):
            LocalCountryRepository(Path("does_not_exist.json"))

    async def test_empty_json_works(self) -> None:
        with tempfile.NamedTemporaryFile(
            "w", suffix=".json", delete=False, encoding="utf-8"
        ) as f:
            json.dump([], f)
            tmp_path = Path(f.name)
        try:
            repo = LocalCountryRepository(tmp_path)
            with self.assertRaises(CountryNotFoundError):
                await repo.get_by_name("Finland")
        finally:
            tmp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
