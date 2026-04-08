from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from backend.exceptions import DataLoadError, DataSaveError
from backend.services import PaymentService
from frontend.panels import DebtorsPanel, ProductsPanel, SummaryPanel


class PaymentManagerApp(tk.Tk):
    def __init__(self, payment_service: PaymentService) -> None:
        super().__init__()

        self.payment_service = payment_service
        self.selected_debtor_id: str | None = None

        self.title("Gestor de pagos")
        self.geometry("1220x720")
        self.minsize(1020, 620)

        self._load_data()
        self._build_ui()
        self._refresh_all()

    def _load_data(self) -> None:
        try:
            self.payment_service.load()
        except (DataLoadError, DataSaveError) as exc:
            messagebox.showwarning("Datos", str(exc))

    def _build_ui(self) -> None:
        container = ttk.Frame(self, padding=12)
        container.pack(fill=tk.BOTH, expand=True)

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        paned = ttk.Panedwindow(container, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)

        left_panel = ttk.Frame(paned)
        middle_panel = ttk.Frame(paned)
        right_panel = ttk.Frame(paned)
        paned.add(left_panel, weight=28)
        paned.add(middle_panel, weight=42)
        paned.add(right_panel, weight=30)

        self.debtors_panel = DebtorsPanel(
            left_panel,
            on_save_title=self._on_save_section_title,
            on_add_debtor=self._on_add_debtor,
            on_remove_debtor=self._on_remove_debtor,
            on_select_debtor=self._on_select_debtor,
        )
        self.debtors_panel.pack(fill=tk.BOTH, expand=True)

        self.products_panel = ProductsPanel(
            middle_panel,
            on_add_product=self._on_add_product,
            on_remove_product=self._on_remove_product,
            on_add_charge=self._on_add_charge,
            on_remove_charge=self._on_remove_charge,
        )
        self.products_panel.pack(fill=tk.BOTH, expand=True)

        self.summary_panel = SummaryPanel(right_panel)
        self.summary_panel.pack(fill=tk.BOTH, expand=True)

    def _refresh_all(self) -> None:
        self._ensure_valid_selected_debtor()
        self._refresh_debtors_panel()
        self._refresh_products_panel()
        self._refresh_summary_panel()

    def _ensure_valid_selected_debtor(self) -> None:
        debtors = self.payment_service.get_debtors()
        if not debtors:
            self.selected_debtor_id = None
            return

        selected_exists = any(debtor.id == self.selected_debtor_id for debtor in debtors)
        if not selected_exists:
            self.selected_debtor_id = debtors[0].id

    def _refresh_debtors_panel(self) -> None:
        title = self.payment_service.get_section_title()
        self.debtors_panel.set_section_title(title)
        self.debtors_panel.set_debtors(
            self.payment_service.get_debtors(), self.selected_debtor_id
        )

    def _refresh_products_panel(self) -> None:
        products = self.payment_service.get_products()
        self.products_panel.set_products(products)
        self.products_panel.set_product_options(products)

        debtor = self.payment_service.get_debtor(self.selected_debtor_id)
        if debtor is None:
            self.products_panel.set_charges(None, [])
            return

        rows: list[tuple[str, int, float, float]] = []
        for detail in self.payment_service.get_charge_details_for_debtor(debtor.id):
            rows.append(
                (
                    detail.product_name,
                    detail.qty,
                    detail.unit_price,
                    detail.subtotal,
                )
            )
        self.products_panel.set_charges(debtor.name, rows)

    def _refresh_summary_panel(self) -> None:
        debtor = self.payment_service.get_debtor(self.selected_debtor_id)
        if debtor is None:
            self.summary_panel.set_selected_debtor_total(None, 0.0)
        else:
            total = self.payment_service.calculate_total_for_debtor(debtor.id)
            self.summary_panel.set_selected_debtor_total(debtor.name, total)

        self.summary_panel.set_totals(
            self.payment_service.get_totals_by_debtor(),
            self.payment_service.get_global_total(),
        )

    def _on_save_section_title(self) -> None:
        try:
            self.payment_service.update_section_title(self.debtors_panel.get_section_title())
        except DataSaveError as exc:
            messagebox.showerror("Error al guardar", str(exc))
            return
        self._refresh_debtors_panel()

    def _on_select_debtor(self) -> None:
        index = self.debtors_panel.get_selected_index()
        debtors = self.payment_service.get_debtors()
        if index is None or index >= len(debtors):
            return
        self.selected_debtor_id = debtors[index].id
        self._refresh_products_panel()
        self._refresh_summary_panel()

    def _on_add_debtor(self) -> None:
        name = self.debtors_panel.get_new_debtor_name()
        try:
            debtor = self.payment_service.add_debtor(name)
        except ValueError as exc:
            messagebox.showwarning("Dato faltante", str(exc))
            return
        except DataSaveError as exc:
            messagebox.showerror("Error al guardar", str(exc))
            return

        self.selected_debtor_id = debtor.id
        self.debtors_panel.clear_new_debtor_name()
        self._refresh_all()

    def _on_remove_debtor(self) -> None:
        debtor = self.payment_service.get_debtor(self.selected_debtor_id)
        if debtor is None:
            messagebox.showinfo("Sin seleccion", "Selecciona un deudor para eliminar.")
            return

        should_delete = messagebox.askyesno(
            "Eliminar deudor",
            f"Se eliminara '{debtor.name}' y todos sus cargos. Continuar?",
        )
        if not should_delete:
            return

        try:
            self.payment_service.remove_debtor(debtor.id)
        except (ValueError, DataSaveError) as exc:
            messagebox.showerror("Error", str(exc))
            return

        self.selected_debtor_id = None
        self._refresh_all()

    def _on_add_product(self) -> None:
        name = self.products_panel.get_new_product_name()
        price = self.products_panel.get_new_product_price()
        try:
            self.payment_service.add_product(name, price)
        except ValueError as exc:
            messagebox.showwarning("Datos invalidos", str(exc))
            return
        except DataSaveError as exc:
            messagebox.showerror("Error al guardar", str(exc))
            return

        self.products_panel.clear_new_product_inputs()
        self._refresh_products_panel()
        self._refresh_summary_panel()

    def _on_remove_product(self) -> None:
        product_id = self.products_panel.get_selected_product_id()
        if product_id is None:
            messagebox.showinfo("Sin seleccion", "Selecciona un producto para eliminar.")
            return

        product = self.payment_service.get_product(product_id)
        if product is None:
            messagebox.showinfo("Sin seleccion", "Selecciona un producto para eliminar.")
            return

        should_delete = messagebox.askyesno(
            "Eliminar producto",
            (
                f"Se eliminara '{product.name}' del catalogo y de todos los cargos "
                "existentes. Continuar?"
            ),
        )
        if not should_delete:
            return

        try:
            self.payment_service.remove_product(product.id)
        except (ValueError, DataSaveError) as exc:
            messagebox.showerror("Error", str(exc))
            return

        self._refresh_products_panel()
        self._refresh_summary_panel()

    def _on_add_charge(self) -> None:
        product_id = self.products_panel.get_selected_charge_product_id()
        qty = self.products_panel.get_charge_qty()
        try:
            self.payment_service.add_charge(self.selected_debtor_id, product_id, qty)
        except ValueError as exc:
            messagebox.showwarning("Datos invalidos", str(exc))
            return
        except DataSaveError as exc:
            messagebox.showerror("Error al guardar", str(exc))
            return

        self.products_panel.reset_charge_qty()
        self._refresh_products_panel()
        self._refresh_summary_panel()

    def _on_remove_charge(self) -> None:
        charge_index = self.products_panel.get_selected_charge_index()
        if charge_index is None:
            messagebox.showinfo("Sin seleccion", "Selecciona un cargo para eliminar.")
            return

        try:
            self.payment_service.remove_charge(self.selected_debtor_id, charge_index)
        except ValueError as exc:
            messagebox.showwarning("Datos invalidos", str(exc))
            return
        except DataSaveError as exc:
            messagebox.showerror("Error al guardar", str(exc))
            return

        self._refresh_products_panel()
        self._refresh_summary_panel()
