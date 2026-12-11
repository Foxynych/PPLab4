"""Доменная сущность «Страна»."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Country:
    name: str
    capital: str
    population: int
    area: float
    region: str
    flag_url: Optional[str] = None
    currency: Optional[str] = None
    languages: list[str] = field(default_factory=list)
    