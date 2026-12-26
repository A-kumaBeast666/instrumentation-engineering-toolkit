"""Tkinter desktop application. All calculations live in calculations.py."""
import tkinter as tk
from tkinter import ttk
from . import __version__
from .calculations import (
    SIGNALS, UNIT_OPTIONS, calibration, convert, process_to_signal, signal_to_process, span, number,
)

NAVY = "#13263c"
TEAL = "#087e82"
LIGHT = "#eef3f7"
INK = "#162b40"
MUTED = "#526678"


def fmt(value):
    return f"{value:.9g}"


class Panel(ttk.Frame):
    def __init__(self, parent, title, description, action):
        super().__init__(parent, padding=(24, 18), style="Panel.TFrame")
        self.columnconfigure(1, weight=1)
        self.row = 0
        self.fields = {}
        self.defaults = {}
        ttk.Label(self, text=title, style="Title.TLabel").grid(row=self.row, column=0, columnspan=2, sticky="w")
        self.row += 1
        ttk.Label(self, text=description, style="Muted.TLabel", wraplength=680).grid(row=self.row, column=0, columnspan=2, sticky="w", pady=(5, 15))
        self.row += 1
        self.action = action

    def field(self, key, label, default, options=None):
        var = tk.StringVar(value=default)
        self.fields[key] = var
        self.defaults[key] = default
        ttk.Label(self, text=label, style="Panel.TLabel").grid(row=self.row, column=0, sticky="w", padx=(0, 18), pady=4)
        widget = ttk.Entry(self, textvariable=var) if options is None else ttk.Combobox(self, textvariable=var, values=options, state="readonly")
        widget.grid(row=self.row, column=1, sticky="ew", pady=4)
        self.row += 1
        return widget

    def check(self, key, label):
        var = tk.BooleanVar(value=False)
        self.fields[key] = var
        self.defaults[key] = False
        ttk.Checkbutton(self, text=label, variable=var, style="Panel.TCheckbutton").grid(row=self.row, column=1, sticky="w", pady=4)
        self.row += 1

    def get(self, key):
        return self.fields[key].get()

    def finish(self, reset_extra=None):
        self.reset_extra = reset_extra
        buttons = ttk.Frame(self, style="Panel.TFrame")
        buttons.grid(row=self.row, column=0, columnspan=2, sticky="ew", pady=(12, 8))
        ttk.Button(buttons, text="Calculate", command=self.calculate, style="Accent.TButton").pack(side="left")
        ttk.Button(buttons, text="Reset", command=self.reset).pack(side="left", padx=8)
        self.row += 1
        self.result = tk.StringVar(value="Enter your values and select Calculate.")
        self.result_label = tk.Label(self, textvariable=self.result, justify="left", anchor="nw", bg="#e9f5f3", fg=INK, font=("TkDefaultFont", 11), padx=16, pady=12, wraplength=620)
        self.result_label.grid(row=self.row, column=0, columnspan=2, sticky="nsew")
        self.result_label.bind("<Configure>", lambda e: self.result_label.configure(wraplength=max(100, e.width - 32)))
        self.rowconfigure(self.row, weight=1)
        self.bind("<Map>", lambda _: self.update_idletasks())

    def calculate(self):
        try:
            result = self.action(self)
        except ValueError as exc:
            self.result_label.configure(bg="#fff0ee", fg="#a12c24")
            self.result.set(str(exc))
        else:
            self.result_label.configure(bg="#e9f5f3", fg=INK)
            self.result.set(result)

    def reset(self):
        for key, value in self.defaults.items():
            self.fields[key].set(value)
        if self.reset_extra:
            self.reset_extra()
        self.result_label.configure(bg="#e9f5f3", fg=INK)
        self.result.set("Enter your values and select Calculate.")


def signal_result(p):
    kind = p.get("signal")
    low, high = span(p.get("low"), p.get("high"), "Process")
    value = number(p.get("value"), "Input value")
    allow = p.get("extrapolate")
    unit = p.get("unit").strip() or "engineering units"
    output_unit = "mA" if kind == "4–20 mA" else "V"
    if p.get("direction") == "Signal → Process":
        out = signal_to_process(value, kind, low, high, extrapolate=allow)
        a, b = SIGNALS[kind]
        fraction = (value-a)/(b-a)
        output = f"{fmt(out)} {unit}"
    else:
        out = process_to_signal(value, kind, low, high, extrapolate=allow)
        fraction = (value-low)/(high-low)
        output = f"{fmt(out)} {output_unit}"
    note = "\nOutside nominal range — extrapolated result." if fraction < 0 or fraction > 1 else ""
    return f"RESULT   {output}\nPosition: {fmt(fraction*100)}% of span{note}"


def calibration_result(p):
    c = calibration(p.get("reference"), p.get("measured"), p.get("low"), p.get("high"), p.get("tolerance"))
    unit = p.get("unit").strip() or "units"
    relative = "N/A (zero reference)" if c.percent_reading is None else f"{fmt(c.percent_reading)}%"
    return (f"{'PASS' if c.passed else 'FAIL'}   |   Single-point tolerance check\n"
            f"Signed error: {fmt(c.signed_error)} {unit}    Absolute error: {fmt(c.absolute_error)} {unit}\n"
            f"Error (% span): {fmt(c.percent_span)}%    Error (% reading): {relative}")


def unit_result(p):
    result = convert(p.get("value"), p.get("category"), p.get("source"), p.get("target"))
    return f"RESULT   {fmt(result)} {p.get('target')}\nInput: {fmt(number(p.get('value')))} {p.get('source')}"


def build(root):
    root.title("Instrumentation Engineering Toolkit")
    root.geometry("900x670")
    root.minsize(740, 640)
    root.configure(bg=LIGHT)
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("TButton", padding=(14, 7), font=("TkDefaultFont", 10))
    style.configure("Accent.TButton", background=TEAL, foreground="white", borderwidth=0)
    style.map("Accent.TButton", background=[("active", "#07686c"), ("pressed", "#075b5e")])
    style.configure("Panel.TFrame", background="white")
    style.configure("Panel.TLabel", background="white", foreground=INK, font=("TkDefaultFont", 10))
    style.configure("Panel.TCheckbutton", background="white", foreground=INK)
    style.configure("Title.TLabel", background="white", foreground=INK, font=("TkDefaultFont", 17, "bold"))
    style.configure("Muted.TLabel", background="white", foreground=MUTED, font=("TkDefaultFont", 10))
    style.configure("TNotebook", background=LIGHT, borderwidth=0)
    style.configure("TNotebook.Tab", background="#dbe5ec", foreground=INK, padding=(16, 10))
    style.map("TNotebook.Tab", background=[("selected", "white")], foreground=[("selected", TEAL)])
    header = tk.Frame(root, bg=NAVY, padx=24, pady=17)
    header.pack(fill="x")
    tk.Label(header, text="Instrumentation Engineering Toolkit", bg=NAVY, fg="white", font=("TkDefaultFont", 19, "bold"), anchor="w").pack(fill="x")
    tk.Label(header, text="Signal scaling  •  Calibration checks  •  Engineering units", bg=NAVY, fg="#b7dce2", font=("TkDefaultFont", 10), anchor="w").pack(fill="x", pady=(4, 0))
    book = ttk.Notebook(root)
    book.pack(fill="both", expand=True, padx=18, pady=(15, 8))
    p = Panel(book, "Linear signal scaling", "Convert current or voltage signals to physical process values, or reverse the calculation.", signal_result)
    book.add(p, text="Signal scaling")
    p.field("signal", "Signal standard", "4–20 mA", tuple(SIGNALS))
    p.field("direction", "Direction", "Signal → Process", ("Signal → Process", "Process → Signal"))
    p.field("low", "Process lower limit", "0")
    p.field("high", "Process upper limit", "100")
    p.field("unit", "Process unit (label)", "bar")
    p.field("value", "Input value", "12")
    p.check("extrapolate", "Allow values outside the nominal range")
    p.finish()

    c = Panel(book, "Calibration error", "Compare a single measured reading to a reference. Acceptance is based on ±% of full instrument span.", calibration_result)
    book.add(c, text="Calibration")
    c.field("low", "Instrument lower limit", "0")
    c.field("high", "Instrument upper limit", "100")
    c.field("reference", "Reference value", "50")
    c.field("measured", "Measured value", "50.3")
    c.field("tolerance", "Tolerance (±% span)", "0.5")
    c.field("unit", "Measurement unit (label)", "bar")
    c.finish()

    u = Panel(book, "Unit conversions", "Convert compatible engineering units. Temperature values are absolute readings, not temperature differences.", unit_result)
    book.add(u, text="Unit converter")
    category = u.field("category", "Quantity", "Pressure", tuple(UNIT_OPTIONS))
    source = u.field("source", "From", "bar", UNIT_OPTIONS["Pressure"])
    target = u.field("target", "To", "kPa", UNIT_OPTIONS["Pressure"])
    u.field("value", "Input value", "1")

    def change_category(_=None):
        options = UNIT_OPTIONS[u.get("category")]
        source.configure(values=options)
        target.configure(values=options)
        u.fields["source"].set(options[0])
        u.fields["target"].set(options[1])

    def reset_units():
        change_category()
        u.fields["source"].set("bar")
        u.fields["target"].set("kPa")

    category.bind("<<ComboboxSelected>>", change_category)
    u.finish(reset_units)
    root.bind("<Return>", lambda _: root.nametowidget(book.select()).calculate())
    footer = tk.Label(root, text=f"v{__version__}   •   Hassan Riabi   |   Offline engineering aid — verify results before field use.", bg=LIGHT, fg=MUTED, anchor="w", padx=20, pady=5, font=("TkDefaultFont", 9))
    footer.pack(fill="x")


def main():
    root = tk.Tk()
    build(root)
    root.mainloop()
