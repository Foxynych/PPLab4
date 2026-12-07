from domain.repository import CountryRepository
from domain.country import Country

class CountryService:
    """Бизнес-правила и оркестрация для работы со странами."""

    def __init__(self, repository: CountryRepository):
        self.repository = repository

    async def get_country_info(self, name: str) -> Country:
        name = name.strip()
        if not name:
            raise ValueError("Название страны не может быть пустым")
        return await self.repository.get_by_name(name)

    async def compare_countries(self, name1: str, name2: str) -> tuple[Country, Country]:
        if name1.strip().lower() == name2.strip().lower():
            raise ValueError("Нельзя сравнивать страну с самой собой")
        country1 = await self.repository.get_by_name(name1)
        country2 = await self.repository.get_by_name(name2)
        return country1, country2