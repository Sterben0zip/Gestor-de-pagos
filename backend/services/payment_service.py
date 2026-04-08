from __future__ import annotations

import uuid
from dataclasses import dataclass

from backend.models import AppData, Charge, Debtor, Product
from backend.repositories import JsonDataRepository


@dataclass(frozen=True, slots=True)
class ChargeDetail:
    product_name: str
    qty: int
    unit_price: float
    subtotal: float


class PaymentService:
    def __init__(self, repository: JsonDataRepository) -> None:
        self.repository = repository
        self.data = AppData()

    def load(self) -> None:
        self.data = self.repository.load()

    def get_section_title(self) -> str:
        return self.data.debtor_section_title

    def update_section_title(self, title: str) -> str:
        value = title.strip() or "Deudores"
        self.data.debtor_section_title = value
        self._save()
        return value

    def get_debtors(self) -> list[Debtor]:
        return list(self.data.debtors)

    def get_products(self) -> list[Product]:
        return list(self.data.products)

    def get_debtor(self, debtor_id: str | None) -> Debtor | None:
        if not debtor_id:
            return None
        for debtor in self.data.debtors:
            if debtor.id == debtor_id:
                return debtor
        return None

    def get_product(self, product_id: str | None) -> Product | None:
        if not product_id:
            return None
        for product in self.data.products:
            if product.id == product_id:
                return product
        return None

    def add_debtor(self, name: str) -> Debtor:
        clean_name = name.strip()
        if not clean_name:
            raise ValueError("Escribe el nombre del deudor.")

        debtor = Debtor(id=uuid.uuid4().hex, name=clean_name)
        self.data.debtors.append(debtor)
        self.data.debts.setdefault(debtor.id, [])
        self._save()
        return debtor

    def remove_debtor(self, debtor_id: str | None) -> None:
        debtor = self.get_debtor(debtor_id)
        if debtor is None:
            raise ValueError("Selecciona un deudor para eliminar.")

        self.data.debtors = [row for row in self.data.debtors if row.id != debtor.id]
        self.data.debts.pop(debtor.id, None)
        self._save()

    def add_product(self, name: str, price_text: str) -> Product:
        clean_name = name.strip()
        if not clean_name:
            raise ValueError("Completa nombre y precio del producto.")
        if not price_text.strip():
            raise ValueError("Completa nombre y precio del producto.")

        try:
            price = float(price_text)
        except ValueError as exc:
            raise ValueError("El precio debe ser numerico.") from exc
        if price <= 0:
            raise ValueError("El precio debe ser mayor a 0.")

        product = Product(id=uuid.uuid4().hex, name=clean_name, price=round(price, 2))
        self.data.products.append(product)
        self._save()
        return product

    def remove_product(self, product_id: str | None) -> None:
        product = self.get_product(product_id)
        if product is None:
            raise ValueError("Selecciona un producto para eliminar.")

        self.data.products = [row for row in self.data.products if row.id != product.id]
        for debtor_id, charges in list(self.data.debts.items()):
            self.data.debts[debtor_id] = [
                charge for charge in charges if charge.product_id != product.id
            ]
        self._save()

    def add_charge(
        self, debtor_id: str | None, product_id: str | None, qty_text: str
    ) -> None:
        debtor = self.get_debtor(debtor_id)
        if debtor is None:
            raise ValueError("Primero agrega o selecciona un deudor.")

        product = self.get_product(product_id)
        if product is None:
            raise ValueError("Agrega al menos un producto para asignar un cargo.")

        try:
            qty = int(qty_text)
        except ValueError as exc:
            raise ValueError("La cantidad debe ser un entero.") from exc
        if qty <= 0:
            raise ValueError("La cantidad debe ser mayor a 0.")

        charges = self.data.debts.setdefault(debtor.id, [])
        charges.append(Charge(product_id=product.id, qty=qty))
        self._save()

    def remove_charge(self, debtor_id: str | None, charge_index: int) -> None:
        debtor = self.get_debtor(debtor_id)
        if debtor is None:
            raise ValueError("Selecciona un deudor primero.")

        charges = self.data.debts.setdefault(debtor.id, [])
        if charge_index < 0 or charge_index >= len(charges):
            raise ValueError("Selecciona un cargo para eliminar.")
        charges.pop(charge_index)
        self._save()

    def get_charge_details_for_debtor(self, debtor_id: str | None) -> list[ChargeDetail]:
        debtor = self.get_debtor(debtor_id)
        if debtor is None:
            return []

        details: list[ChargeDetail] = []
        for charge in self.data.debts.get(debtor.id, []):
            product = self.get_product(charge.product_id)
            if product is None:
                continue
            subtotal = round(product.price * charge.qty, 2)
            details.append(
                ChargeDetail(
                    product_name=product.name,
                    qty=charge.qty,
                    unit_price=product.price,
                    subtotal=subtotal,
                )
            )
        return details

    def calculate_total_for_debtor(self, debtor_id: str | None) -> float:
        total = 0.0
        for detail in self.get_charge_details_for_debtor(debtor_id):
            total += detail.subtotal
        return round(total, 2)

    def get_totals_by_debtor(self) -> list[tuple[str, float]]:
        totals: list[tuple[str, float]] = []
        for debtor in self.data.debtors:
            totals.append((debtor.name, self.calculate_total_for_debtor(debtor.id)))
        return totals

    def get_global_total(self) -> float:
        total = 0.0
        for _name, debtor_total in self.get_totals_by_debtor():
            total += debtor_total
        return round(total, 2)

    def _save(self) -> None:
        self.repository.save(self.data)

