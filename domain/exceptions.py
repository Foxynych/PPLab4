"""Исключения доменного слоя."""


class CountryNotFoundError(Exception):
    """Страна не найдена в источнике данных."""
    pass


class APIUnavailableError(Exception):
    """Внешний API временно недоступен (таймаут, сеть, 5xx)."""
    pass
