from domain.country import Country
from domain.repository import CountryRepository


class CountryService:
    def __init__(self, repository: CountryRepository):
        self.repository = repository

    async def get_country_info(self, name: str) -> Country:
        name = name.strip()
        if not name:
            raise ValueError("Название страны не может быть пустым")
        return await self.repository.get_by_name(name)

    async def get_region_countries(self, region: str) -> list[Country]:
        region = region.strip()
        if not region:
            raise ValueError("Название региона не может быть пустым")
        return await self.repository.get_by_region(region)

    async def compare_countries(
        self, name1: str, name2: str
    ) -> tuple[Country, Country]:
        name1 = name1.strip()
        name2 = name2.strip()
        if not name1 or not name2:
            raise ValueError("Оба названия должны быть заполнены")
        if name1.lower() == name2.lower():
            raise ValueError("Нельзя сравнивать страну с самой собой")
        country1 = await self.repository.get_by_name(name1)
        country2 = await self.repository.get_by_name(name2)
        return country1, country2
    