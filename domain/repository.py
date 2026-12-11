from abc import ABC, abstractmethod
from domain.country import Country

class CountryRepository(ABC):
    """Контракт получения данных о странах. Бизнес-логика не знает об API."""

    @abstractmethod
    async def get_by_name(self, name: str) -> Country:
        ...

    @abstractmethod
    async def get_by_region(self, region: str) -> list[Country]:
        ...
