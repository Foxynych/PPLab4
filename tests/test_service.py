import unittest
from application.country_service import CountryService
from domain.exceptions import CountryNotFoundError
from domain.repository import CountryRepository
from domain.country import Country

class InMemoryCountryRepository(CountryRepository):
    def __init__(self):
        self.countries = {
            "finland": Country("Finland", "Helsinki", 5_500_000, 338_000, "Europe"),
            "japan": Country("Japan", "Tokyo", 125_000_000, 377_000, "Asia"),
        }

    async def get_by_name(self, name: str) -> Country:
        key = name.lower()
        if key not in self.countries:
            raise CountryNotFoundError(f"Страна '{name}' не найдена")
        return self.countries[key]

class CountryServiceTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.service = CountryService(InMemoryCountryRepository())

    async def test_get_country_info(self):
        country = await self.service.get_country_info("Finland")
        self.assertEqual(country.capital, "Helsinki")

    async def test_empty_name_is_rejected(self):
        with self.assertRaises(ValueError):
            await self.service.get_country_info("   ")

    async def test_country_not_found(self):
        with self.assertRaises(CountryNotFoundError):
            await self.service.get_country_info("Atlantis")