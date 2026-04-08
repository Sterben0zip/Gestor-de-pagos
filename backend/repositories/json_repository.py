from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from backend.exceptions import DataLoadError, DataSaveError
from backend.models import AppData, Charge, Debtor, Product
from backend.repositories.legacy_loader import load_legacy_data


class JsonDataRepository:
    def __init__(self, data_file: Path, legacy_files: list[Path] | None = None) -> None:
        self.data_file = data_file
        self.legacy_files = legacy_files or []

    def load(self) -> AppData:
        if not self.data_file.exists():
            migrated = self._try_migrate_legacy()
            if migrated is not None:
                return migrated
            return AppData()

        try:
            loaded = json.loads(self.data_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise DataLoadError(
                "No fue posible leer el archivo de datos. Se usaran datos vacios."
            ) from exc

        if not isinstance(loaded, dict):
            return AppData()

        return AppData(
            debtor_section_title=self._parse_title(loaded.get("debtor_section_title")),
            debtors=self._parse_debtors(loaded.get("debtors")),
            products=self._parse_products(loaded.get("products")),
            debts=self._parse_debts(loaded.get("debts")),
        )

    def save(self, data: AppData) -> None:
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "debtor_section_title": data.debtor_section_title,
            "debtors": [{"id": debtor.id, "name": debtor.name} for debtor in data.debtors],
            "products": [
                {"id": product.id, "name": product.name, "price": product.price}
                for product in data.products
            ],
            "debts": {
                debtor_id: [
                    {"product_id": charge.product_id, "qty": charge.qty}
                    for charge in charges
                ]
                for debtor_id, charges in data.debts.items()
            },
        }
        try:
            self.data_file.write_text(
                json.dumps(payload, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        except OSError as exc:
            raise DataSaveError(
                "No fue posible guardar los datos. Revisa permisos de escritura."
            ) from exc

    def _try_migrate_legacy(self) -> AppData | None:
        for legacy_file in self.legacy_files:
            if not legacy_file.exists():
                continue
            legacy_data = load_legacy_data(legacy_file)
            if legacy_data is None:
                continue
            self.save(legacy_data)
            return legacy_data
        return None

    @staticmethod
    def _parse_title(title: Any) -> str:
        if isinstance(title, str) and title.strip():
            return title.strip()
        return "Deudores"

    @staticmethod
    def _parse_debtors(value: Any) -> list[Debtor]:
        if not isinstance(value, list):
            return []
        debtors: list[Debtor] = []
        for row in value:
            if not isinstance(row, dict):
                continue
            debtor_id = row.get("id")
            name = row.get("name")
            if not (isinstance(debtor_id, str) and isinstance(name, str) and name.strip()):
                continue
            debtors.append(Debtor(id=debtor_id, name=name.strip()))
        return debtors

    @staticmethod
    def _parse_products(value: Any) -> list[Product]:
        if not isinstance(value, list):
            return []
        products: list[Product] = []
        for row in value:
            if not isinstance(row, dict):
                continue
            product_id = row.get("id")
            name = row.get("name")
            if not (isinstance(product_id, str) and isinstance(name, str) and name.strip()):
                continue
            try:
                price = round(float(row.get("price")), 2)
            except (TypeError, ValueError):
                continue
            if price <= 0:
                continue
            products.append(Product(id=product_id, name=name.strip(), price=price))
        return products

    @staticmethod
    def _parse_debts(value: Any) -> dict[str, list[Charge]]:
        if not isinstance(value, dict):
            return {}
        debts: dict[str, list[Charge]] = {}
        for debtor_id, charges in value.items():
            if not (isinstance(debtor_id, str) and isinstance(charges, list)):
                continue
            clean_charges: list[Charge] = []
            for charge in charges:
                if not isinstance(charge, dict):
                    continue
                product_id = charge.get("product_id")
                if not isinstance(product_id, str):
                    continue
                try:
                    qty = int(charge.get("qty"))
                except (TypeError, ValueError):
                    continue
                if qty <= 0:
                    continue
                clean_charges.append(Charge(product_id=product_id, qty=qty))
            debts[debtor_id] = clean_charges
        return debts
