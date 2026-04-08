from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from backend.models import AppData, Charge, Debtor, Product


def load_legacy_data(path: Path) -> AppData | None:
    suffix = path.suffix.lower()
    if suffix == ".json":
        return _load_legacy_json(path)
    if suffix in {".db", ".sqlite", ".sqlite3"}:
        return _load_legacy_sqlite(path)
    return None


def _load_legacy_json(path: Path) -> AppData | None:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(payload, dict):
        return None

    title = _first_str(payload, ["debtor_section_title", "titulo_deudores", "section_title"])
    debtors_raw = _first_list(payload, ["debtors", "deudores", "clientes"])
    products_raw = _first_list(payload, ["products", "productos", "items"])
    debts_raw = _first_dict(payload, ["debts", "deudas", "charges", "cargos"])

    debtors = _parse_legacy_debtors(debtors_raw)
    products = _parse_legacy_products(products_raw)
    debts = _parse_legacy_debts(debts_raw)

    # Formato legado alterno: deudas embebidas dentro del deudor.
    if not debts and isinstance(debtors_raw, list):
        debts = _extract_embedded_debts(debtors_raw)

    if not debtors and not products and not debts and not title:
        return None

    return AppData(
        debtor_section_title=(title or "Deudores"),
        debtors=debtors,
        products=products,
        debts=debts,
    )


def _load_legacy_sqlite(path: Path) -> AppData | None:
    try:
        conn = sqlite3.connect(path)
    except sqlite3.Error:
        return None

    try:
        conn.row_factory = sqlite3.Row
        tables = _get_tables(conn)
        if not tables:
            return None

        debtors = _read_debtors_from_sqlite(conn, tables)
        products = _read_products_from_sqlite(conn, tables)
        debts = _read_debts_from_sqlite(conn, tables)

        if not debtors and not products and not debts:
            return None
        return AppData(debtor_section_title="Deudores", debtors=debtors, products=products, debts=debts)
    except sqlite3.Error:
        return None
    finally:
        conn.close()


def _get_tables(conn: sqlite3.Connection) -> set[str]:
    rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()
    tables: set[str] = set()
    for row in rows:
        tables.add(str(row["name"]).lower())
    return tables


def _pick_table(tables: set[str], candidates: list[str]) -> str | None:
    for table_name in candidates:
        if table_name.lower() in tables:
            return table_name
    return None


def _read_debtors_from_sqlite(conn: sqlite3.Connection, tables: set[str]) -> list[Debtor]:
    table = _pick_table(tables, ["debtors", "deudores", "clientes"])
    if not table:
        return []
    rows = conn.execute(f"SELECT * FROM {table}").fetchall()
    debtors: list[Debtor] = []
    for row in rows:
        debtor_id = _pick_value(row, ["id", "debtor_id", "deudor_id", "cliente_id"])
        name = _pick_value(row, ["name", "nombre", "debtor_name"])
        if not (isinstance(debtor_id, (str, int)) and isinstance(name, str) and name.strip()):
            continue
        debtors.append(Debtor(id=str(debtor_id), name=name.strip()))
    return debtors


def _read_products_from_sqlite(conn: sqlite3.Connection, tables: set[str]) -> list[Product]:
    table = _pick_table(tables, ["products", "productos", "items"])
    if not table:
        return []
    rows = conn.execute(f"SELECT * FROM {table}").fetchall()
    products: list[Product] = []
    for row in rows:
        product_id = _pick_value(row, ["id", "product_id", "producto_id", "item_id"])
        name = _pick_value(row, ["name", "nombre", "product_name", "producto"])
        price_value = _pick_value(row, ["price", "precio", "unit_price", "valor"])
        if not (isinstance(product_id, (str, int)) and isinstance(name, str) and name.strip()):
            continue
        try:
            price = round(float(price_value), 2)
        except (TypeError, ValueError):
            continue
        if price <= 0:
            continue
        products.append(Product(id=str(product_id), name=name.strip(), price=price))
    return products


def _read_debts_from_sqlite(
    conn: sqlite3.Connection, tables: set[str]
) -> dict[str, list[Charge]]:
    table = _pick_table(tables, ["debts", "deudas", "charges", "cargos"])
    if not table:
        return {}

    rows = conn.execute(f"SELECT * FROM {table}").fetchall()
    debts: dict[str, list[Charge]] = {}
    for row in rows:
        debtor_id = _pick_value(row, ["debtor_id", "deudor_id", "cliente_id", "id_deudor"])
        product_id = _pick_value(row, ["product_id", "producto_id", "item_id", "id_producto"])
        qty_value = _pick_value(row, ["qty", "cantidad", "quantity", "cant"])

        if not (isinstance(debtor_id, (str, int)) and isinstance(product_id, (str, int))):
            continue
        try:
            qty = int(qty_value)
        except (TypeError, ValueError):
            continue
        if qty <= 0:
            continue

        key = str(debtor_id)
        debts.setdefault(key, []).append(Charge(product_id=str(product_id), qty=qty))

    return debts


def _pick_value(row: sqlite3.Row, candidates: list[str]) -> Any:
    row_dict = dict(row)
    for key in candidates:
        if key in row_dict:
            return row_dict[key]
    # Búsqueda case-insensitive para esquemas no estándar.
    lower_map = {str(k).lower(): v for k, v in row_dict.items()}
    for key in candidates:
        if key.lower() in lower_map:
            return lower_map[key.lower()]
    return None


def _parse_legacy_debtors(value: Any) -> list[Debtor]:
    if not isinstance(value, list):
        return []
    debtors: list[Debtor] = []
    for row in value:
        if not isinstance(row, dict):
            continue
        debtor_id = _first_any(row, ["id", "debtor_id", "deudor_id", "uid"])
        name = _first_str(row, ["name", "nombre", "debtor_name"])
        if not (debtor_id is not None and name):
            continue
        debtors.append(Debtor(id=str(debtor_id), name=name))
    return debtors


def _parse_legacy_products(value: Any) -> list[Product]:
    if not isinstance(value, list):
        return []
    products: list[Product] = []
    for row in value:
        if not isinstance(row, dict):
            continue
        product_id = _first_any(row, ["id", "product_id", "producto_id", "uid"])
        name = _first_str(row, ["name", "nombre", "producto", "item_name"])
        price_value = _first_any(row, ["price", "precio", "valor", "unit_price"])
        if not (product_id is not None and name):
            continue
        try:
            price = round(float(price_value), 2)
        except (TypeError, ValueError):
            continue
        if price <= 0:
            continue
        products.append(Product(id=str(product_id), name=name, price=price))
    return products


def _parse_legacy_debts(value: Any) -> dict[str, list[Charge]]:
    if not isinstance(value, dict):
        return {}
    debts: dict[str, list[Charge]] = {}
    for debtor_id, charges in value.items():
        if not isinstance(charges, list):
            continue
        clean_charges: list[Charge] = []
        for charge in charges:
            if not isinstance(charge, dict):
                continue
            product_id = _first_any(charge, ["product_id", "producto_id", "id_producto"])
            qty_value = _first_any(charge, ["qty", "cantidad", "quantity", "cant"])
            if product_id is None:
                continue
            try:
                qty = int(qty_value)
            except (TypeError, ValueError):
                continue
            if qty <= 0:
                continue
            clean_charges.append(Charge(product_id=str(product_id), qty=qty))
        debts[str(debtor_id)] = clean_charges
    return debts


def _extract_embedded_debts(debtors_raw: list[Any]) -> dict[str, list[Charge]]:
    debts: dict[str, list[Charge]] = {}
    for row in debtors_raw:
        if not isinstance(row, dict):
            continue
        debtor_id = _first_any(row, ["id", "debtor_id", "deudor_id", "uid"])
        charges = _first_list(row, ["debts", "deudas", "charges", "cargos"])
        if debtor_id is None or not isinstance(charges, list):
            continue

        clean: list[Charge] = []
        for charge in charges:
            if not isinstance(charge, dict):
                continue
            product_id = _first_any(charge, ["product_id", "producto_id", "id_producto"])
            qty_value = _first_any(charge, ["qty", "cantidad", "quantity", "cant"])
            if product_id is None:
                continue
            try:
                qty = int(qty_value)
            except (TypeError, ValueError):
                continue
            if qty <= 0:
                continue
            clean.append(Charge(product_id=str(product_id), qty=qty))

        debts[str(debtor_id)] = clean
    return debts


def _first_str(payload: dict[str, Any], keys: list[str]) -> str | None:
    value = _first_any(payload, keys)
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None


def _first_list(payload: dict[str, Any], keys: list[str]) -> list[Any] | None:
    value = _first_any(payload, keys)
    if isinstance(value, list):
        return value
    return None


def _first_dict(payload: dict[str, Any], keys: list[str]) -> dict[str, Any] | None:
    value = _first_any(payload, keys)
    if isinstance(value, dict):
        return value
    return None


def _first_any(payload: dict[str, Any], keys: list[str]) -> Any:
    for key in keys:
        if key in payload:
            return payload[key]
    # fallback case-insensitive
    normalized = {str(k).lower(): v for k, v in payload.items()}
    for key in keys:
        if key.lower() in normalized:
            return normalized[key.lower()]
    return None

