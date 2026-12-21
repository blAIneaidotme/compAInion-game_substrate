"""Standalone local Tkinter panel for editing an in-memory companion profile.

Launch from the repository root with:

    python3 -m compainion_config.panel
"""

import tkinter as tk
from tkinter import ttk

from .model import (
    BehavioralDisposition,
    CompanionConfiguration,
    CompanionIdentity,
)


SLIDER_FIELDS = (
    ("assertiveness", "Assertiveness"),
    ("sociability", "Sociability"),
    ("curiosity", "Curiosity"),
    ("independence", "Independence"),
    ("initiative", "Initiative"),
    ("risk_tolerance", "Risk tolerance"),
)


class CompanionConfigurationPanel:
    """A small form whose controls update a local profile immediately."""

    def __init__(self, root=None, identity=None, configuration=None):
        self.root = root or tk.Tk()
        self.root.title("CompAInion Configuration")
        self.root.minsize(480, 560)
        self.identity = identity or CompanionIdentity()
        self.configuration = configuration or CompanionConfiguration()

        self._disposition_var = tk.StringVar(value=self.configuration.disposition.value)
        self._preview_var = tk.StringVar()
        self._value_vars = {}
        self._build_widgets()
        self._refresh_preview()

    def _build_widgets(self):
        body = ttk.Frame(self.root, padding=20)
        body.grid(row=0, column=0, sticky="nsew")
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)

        ttk.Label(body, text="Companion Configuration", style="Title.TLabel").grid(
            row=0, column=0, columnspan=3, sticky="w", pady=(0, 14))
        ttk.Label(body, text="Companion name").grid(row=1, column=0, sticky="w")
        ttk.Label(body, text=self.identity.name, font=("TkDefaultFont", 12, "bold")).grid(
            row=1, column=1, columnspan=2, sticky="w")

        disposition_box = ttk.LabelFrame(body, text="Behavioral disposition", padding=10)
        disposition_box.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(16, 10))
        for column, disposition in enumerate(BehavioralDisposition):
            ttk.Radiobutton(
                disposition_box,
                text=disposition.value.title(),
                value=disposition.value,
                variable=self._disposition_var,
                command=self._on_disposition_changed,
            ).grid(row=0, column=column, padx=(0, 14), sticky="w")

        values_box = ttk.LabelFrame(body, text="Personality and autonomy", padding=10)
        values_box.grid(row=3, column=0, columnspan=3, sticky="ew", pady=10)
        values_box.columnconfigure(1, weight=1)
        for row, (field_name, label) in enumerate(SLIDER_FIELDS):
            ttk.Label(values_box, text=label).grid(row=row, column=0, sticky="w", padx=(0, 12))
            value_var = tk.IntVar(value=getattr(self.configuration, field_name))
            self._value_vars[field_name] = value_var
            slider = ttk.Scale(
                values_box,
                from_=0,
                to=100,
                variable=value_var,
                command=lambda value, field=field_name: self._on_slider_changed(field, value),
            )
            slider.grid(row=row, column=1, sticky="ew", pady=4)
            ttk.Label(values_box, textvariable=value_var, width=4, anchor="e").grid(
                row=row, column=2, sticky="e", padx=(8, 0))

        preview_box = ttk.LabelFrame(body, text="Live preview", padding=10)
        preview_box.grid(row=4, column=0, columnspan=3, sticky="ew", pady=(12, 0))
        preview_box.columnconfigure(0, weight=1)
        ttk.Label(preview_box, textvariable=self._preview_var, justify="left", wraplength=440).grid(
            row=0, column=0, sticky="w")

        ttk.Label(
            body,
            text="Changes are held in memory for this session only.",
            foreground="#555555",
        ).grid(row=5, column=0, columnspan=3, sticky="w", pady=(12, 0))

    def _on_disposition_changed(self):
        self.configuration = self.configuration.updated(
            disposition=self._disposition_var.get())
        self._refresh_preview()

    def _on_slider_changed(self, field_name, value):
        level = max(0, min(100, int(round(float(value)))))
        self._value_vars[field_name].set(level)
        self.configuration = self.configuration.updated(**{field_name: level})
        self._refresh_preview()

    def _refresh_preview(self):
        c = self.configuration
        values = "\n".join(
            f"{label}: {getattr(c, field_name)}"
            for field_name, label in SLIDER_FIELDS
        )
        self._preview_var.set(
            f"{self.identity.name}\nDisposition: {c.disposition.value.title()}\n{values}")

    def run(self):
        self.root.mainloop()


def main():
    CompanionConfigurationPanel().run()


if __name__ == "__main__":
    main()
