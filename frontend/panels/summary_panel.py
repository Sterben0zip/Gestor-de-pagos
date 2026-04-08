from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from frontend.formatters import fmt_money


class SummaryPanel(ttk.Frame):
    def __init__(self, parent: ttk.Frame) -> None:
        super().__init__(parent, padding=12)

        self.columnconfigure(0, weight=1)
        self.rowconfigure(5, weight=1)

        ttk.Label(self, text="Resumen", font=("Segoe UI", 13, "bold")).grid(
            row=0, column=0, sticky="w"
        )

        self.summary_debtor_var = tk.StringVar(value="Sin deudor seleccionado")
        ttk.Label(self, textvariable=self.summary_debtor_var, font=("Segoe UI", 11)).grid(
            row=1, column=0, sticky="w", pady=(8, 2)
        )

        ttk.Label(self, text="Total a pagar", font=("Segoe UI", 10)).grid(
            row=2, column=0, sticky="w", pady=(8, 0)
        )
        self.selected_total_var = tk.StringVar(value="$0.00")
        ttk.Label(
            self,
            textvariable=self.selected_total_var,
            font=("Segoe UI", 24, "bold"),
            foreground="#1F6D33",
        ).grid(row=3, column=0, sticky="w", pady=(4, 10))

        ttk.Label(self, text="Totales por deudor", font=("Segoe UI", 11, "bold")).grid(
            row=4, column=0, sticky="nw"
        )
        self.totals_tree = ttk.Treeview(
            self,
            columns=("debtor", "total"),
            show="headings",
            selectmode="none",
            height=14,
        )
        self.totals_tree.heading("debtor", text="Deudor")
        self.totals_tree.heading("total", text="Total")
        self.totals_tree.column("debtor", width=170, anchor="w")
        self.totals_tree.column("total", width=100, anchor="e")
        self.totals_tree.grid(row=5, column=0, sticky="nsew", pady=(8, 0))

        self.global_total_var = tk.StringVar(value="Total general: $0.00")
        ttk.Label(
            self,
            textvariable=self.global_total_var,
            font=("Segoe UI", 11, "bold"),
        ).grid(row=6, column=0, sticky="w", pady=(12, 0))

    def set_selected_debtor_total(self, debtor_name: str | None, total: float) -> None:
        if debtor_name:
            self.summary_debtor_var.set(f"Deudor: {debtor_name}")
        else:
            self.summary_debtor_var.set("Sin deudor seleccionado")
        self.selected_total_var.set(fmt_money(total))

    def set_totals(self, totals_by_debtor: list[tuple[str, float]], global_total: float) -> None:
        self.totals_tree.delete(*self.totals_tree.get_children())
        for debtor_name, total in totals_by_debtor:
            self.totals_tree.insert("", tk.END, values=(debtor_name, fmt_money(total)))
        self.global_total_var.set(f"Total general: {fmt_money(global_total)}")

