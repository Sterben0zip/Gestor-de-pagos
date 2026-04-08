from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable

from backend.models import Product
from frontend.formatters import fmt_money


class ProductsPanel(ttk.Frame):
    def __init__(
        self,
        parent: ttk.Frame,
        on_add_product: Callable[[], None],
        on_remove_product: Callable[[], None],
        on_add_charge: Callable[[], None],
        on_remove_charge: Callable[[], None],
    ) -> None:
        super().__init__(parent, padding=12)

        self.product_option_to_id: dict[str, str] = {}

        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)
        self.rowconfigure(6, weight=1)

        ttk.Label(self, text="Productos", font=("Segoe UI", 13, "bold")).grid(
            row=0, column=0, sticky="w"
        )

        self.products_tree = ttk.Treeview(
            self,
            columns=("name", "price"),
            show="headings",
            selectmode="browse",
            height=8,
        )
        self.products_tree.heading("name", text="Producto")
        self.products_tree.heading("price", text="Precio")
        self.products_tree.column("name", width=210, anchor="w")
        self.products_tree.column("price", width=90, anchor="e")
        self.products_tree.grid(row=1, column=0, sticky="nsew", pady=(8, 8))

        product_form = ttk.LabelFrame(self, text="Agregar producto", padding=10)
        product_form.grid(row=2, column=0, sticky="ew")
        product_form.columnconfigure(0, weight=1)
        product_form.columnconfigure(1, weight=1)
        product_form.columnconfigure(2, weight=0)

        self.new_product_name_var = tk.StringVar()
        self.new_product_price_var = tk.StringVar()
        ttk.Entry(product_form, textvariable=self.new_product_name_var).grid(
            row=0, column=0, sticky="ew", padx=(0, 8)
        )
        ttk.Entry(product_form, textvariable=self.new_product_price_var).grid(
            row=0, column=1, sticky="ew", padx=(0, 8)
        )
        ttk.Button(product_form, text="Agregar", command=on_add_product).grid(
            row=0, column=2
        )

        ttk.Button(self, text="Eliminar producto", command=on_remove_product).grid(
            row=3, column=0, sticky="ew", pady=(8, 0)
        )

        ttk.Separator(self, orient=tk.HORIZONTAL).grid(row=4, column=0, sticky="ew", pady=12)

        self.charges_title_var = tk.StringVar(value="Cargos del deudor")
        ttk.Label(
            self,
            textvariable=self.charges_title_var,
            font=("Segoe UI", 13, "bold"),
        ).grid(row=5, column=0, sticky="nw")

        charges_body = ttk.Frame(self)
        charges_body.grid(row=6, column=0, sticky="nsew", pady=(8, 0))
        charges_body.columnconfigure(0, weight=1)
        charges_body.rowconfigure(0, weight=1)

        self.charges_tree = ttk.Treeview(
            charges_body,
            columns=("product", "qty", "unit", "subtotal"),
            show="headings",
            selectmode="browse",
            height=9,
        )
        self.charges_tree.heading("product", text="Producto")
        self.charges_tree.heading("qty", text="Cant")
        self.charges_tree.heading("unit", text="Precio")
        self.charges_tree.heading("subtotal", text="Subtotal")
        self.charges_tree.column("product", width=180, anchor="w")
        self.charges_tree.column("qty", width=52, anchor="center")
        self.charges_tree.column("unit", width=80, anchor="e")
        self.charges_tree.column("subtotal", width=95, anchor="e")
        self.charges_tree.grid(row=0, column=0, sticky="nsew")

        assign_box = ttk.LabelFrame(charges_body, text="Agregar cargo", padding=10)
        assign_box.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        assign_box.columnconfigure(0, weight=1)
        assign_box.columnconfigure(1, weight=0)
        assign_box.columnconfigure(2, weight=0)
        assign_box.columnconfigure(3, weight=0)

        self.selected_product_option_var = tk.StringVar()
        self.product_combo = ttk.Combobox(
            assign_box,
            textvariable=self.selected_product_option_var,
            state="readonly",
        )
        self.product_combo.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        ttk.Label(assign_box, text="Cantidad").grid(row=0, column=1, padx=(0, 6))
        self.charge_qty_var = tk.StringVar(value="1")
        ttk.Spinbox(
            assign_box,
            from_=1,
            to=999,
            increment=1,
            textvariable=self.charge_qty_var,
            width=6,
        ).grid(row=0, column=2, padx=(0, 8))

        ttk.Button(assign_box, text="Agregar", command=on_add_charge).grid(row=0, column=3)
        ttk.Button(charges_body, text="Eliminar cargo", command=on_remove_charge).grid(
            row=2, column=0, sticky="ew", pady=(8, 0)
        )

    def get_new_product_name(self) -> str:
        return self.new_product_name_var.get()

    def get_new_product_price(self) -> str:
        return self.new_product_price_var.get()

    def clear_new_product_inputs(self) -> None:
        self.new_product_name_var.set("")
        self.new_product_price_var.set("")

    def set_products(self, products: list[Product]) -> None:
        self.products_tree.delete(*self.products_tree.get_children())
        for product in products:
            self.products_tree.insert(
                "",
                tk.END,
                iid=product.id,
                values=(product.name, fmt_money(product.price)),
            )

    def get_selected_product_id(self) -> str | None:
        selected = self.products_tree.selection()
        if not selected:
            return None
        return selected[0]

    def set_product_options(self, products: list[Product]) -> None:
        self.product_option_to_id.clear()
        options: list[str] = []
        for product in products:
            option = f"{product.name} ({fmt_money(product.price)})"
            options.append(option)
            self.product_option_to_id[option] = product.id

        self.product_combo["values"] = options
        current = self.selected_product_option_var.get()
        if current not in self.product_option_to_id:
            self.selected_product_option_var.set(options[0] if options else "")

    def get_selected_charge_product_id(self) -> str | None:
        option = self.selected_product_option_var.get()
        return self.product_option_to_id.get(option)

    def get_charge_qty(self) -> str:
        return self.charge_qty_var.get()

    def reset_charge_qty(self) -> None:
        self.charge_qty_var.set("1")

    def get_selected_charge_index(self) -> int | None:
        selected = self.charges_tree.selection()
        if not selected:
            return None
        return int(selected[0])

    def set_charges(
        self, debtor_name: str | None, rows: list[tuple[str, int, float, float]]
    ) -> None:
        if debtor_name:
            self.charges_title_var.set(f"Cargos de: {debtor_name}")
        else:
            self.charges_title_var.set("Cargos del deudor")

        self.charges_tree.delete(*self.charges_tree.get_children())
        for index, row in enumerate(rows):
            product_name, qty, unit_price, subtotal = row
            self.charges_tree.insert(
                "",
                tk.END,
                iid=str(index),
                values=(product_name, qty, fmt_money(unit_price), fmt_money(subtotal)),
            )

