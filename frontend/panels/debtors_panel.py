from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable

from backend.models import Debtor


class DebtorsPanel(ttk.Frame):
    def __init__(
        self,
        parent: ttk.Frame,
        on_save_title: Callable[[], None],
        on_add_debtor: Callable[[], None],
        on_remove_debtor: Callable[[], None],
        on_select_debtor: Callable[[], None],
    ) -> None:
        super().__init__(parent, padding=12)

        self.columnconfigure(0, weight=1)
        self.rowconfigure(4, weight=1)

        ttk.Label(self, text="Titulo de la seccion").grid(row=0, column=0, sticky="w")
        title_edit = ttk.Frame(self)
        title_edit.grid(row=1, column=0, sticky="ew", pady=(6, 12))
        title_edit.columnconfigure(0, weight=1)

        self.section_title_var = tk.StringVar(value="Deudores")
        ttk.Entry(title_edit, textvariable=self.section_title_var).grid(
            row=0, column=0, sticky="ew"
        )
        ttk.Button(title_edit, text="Guardar", command=on_save_title).grid(
            row=0, column=1, padx=(8, 0)
        )

        self.list_title_var = tk.StringVar(value="Deudores")
        ttk.Label(
            self,
            textvariable=self.list_title_var,
            font=("Segoe UI", 13, "bold"),
        ).grid(row=2, column=0, sticky="w")

        self.debtors_listbox = tk.Listbox(self, exportselection=False, height=16)
        self.debtors_listbox.grid(row=4, column=0, sticky="nsew", pady=(8, 8))
        self.debtors_listbox.bind(
            "<<ListboxSelect>>", lambda _event: on_select_debtor()
        )

        add_frame = ttk.LabelFrame(self, text="Agregar deudor", padding=10)
        add_frame.grid(row=5, column=0, sticky="ew", pady=(6, 8))
        add_frame.columnconfigure(0, weight=1)

        self.new_debtor_name_var = tk.StringVar()
        ttk.Entry(add_frame, textvariable=self.new_debtor_name_var).grid(
            row=0, column=0, sticky="ew"
        )
        ttk.Button(add_frame, text="Agregar", command=on_add_debtor).grid(
            row=0, column=1, padx=(8, 0)
        )

        ttk.Button(self, text="Eliminar deudor", command=on_remove_debtor).grid(
            row=6, column=0, sticky="ew"
        )

    def get_section_title(self) -> str:
        return self.section_title_var.get()

    def set_section_title(self, title: str) -> None:
        self.section_title_var.set(title)
        self.list_title_var.set(title)

    def get_new_debtor_name(self) -> str:
        return self.new_debtor_name_var.get()

    def clear_new_debtor_name(self) -> None:
        self.new_debtor_name_var.set("")

    def get_selected_index(self) -> int | None:
        selection = self.debtors_listbox.curselection()
        if not selection:
            return None
        return selection[0]

    def set_debtors(self, debtors: list[Debtor], selected_debtor_id: str | None) -> None:
        self.debtors_listbox.delete(0, tk.END)
        selected_index: int | None = None
        for index, debtor in enumerate(debtors):
            self.debtors_listbox.insert(tk.END, debtor.name)
            if debtor.id == selected_debtor_id:
                selected_index = index

        if selected_index is not None:
            self.debtors_listbox.selection_set(selected_index)
            self.debtors_listbox.activate(selected_index)

