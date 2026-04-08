from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class Debtor:
    id: str
    name: str


@dataclass(slots=True)
class Product:
    id: str
    name: str
    price: float


@dataclass(slots=True)
class Charge:
    product_id: str
    qty: int


@dataclass(slots=True)
class AppData:
    debtor_section_title: str = "Deudores"
    debtors: list[Debtor] = field(default_factory=list)
    products: list[Product] = field(default_factory=list)
    debts: dict[str, list[Charge]] = field(default_factory=dict)
