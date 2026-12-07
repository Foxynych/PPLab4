import requests
from domain.repository import CountryRepository
from domain.country import Country

class RestCountriesApiRepository(CountryRepository):
    BASE_URL = "https://restcountries.com/v3.1"

    async def get_by_name(self, name: str) -> Country:
        url = f"{self.BASE_URL}/name/{name}?fields=name,capital,population,area,region,flags,currencies,languages"
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                raise CountryNotFoundError(f"Страна '{name}' не найдена") from e
            raise APIUnavailableError("Ошибка при запросе к API") from e
        except requests.exceptions.Timeout as e:
            raise APIUnavailableError("Сервис не отвечает") from e

        data = response.json()[0]
        return Country(
            name=data["name"]["common"],
            capital=data.get("capital", ["—"])[0],
            population=data.get("population", 0),
            area=data.get("area", 0.0),
            region=data.get("region", "—"),
            flag_url=data.get("flags", {}).get("png"),
            currency=list(data.get("currencies", {}).keys())[0] if data.get("currencies") else None,
            languages=list(data.get("languages", {}).values()) if data.get("languages") else None,
        )