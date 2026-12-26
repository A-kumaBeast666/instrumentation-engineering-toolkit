"""Exercise widgets when a graphical display is available."""
import tkinter as tk
import unittest
from tkinter import ttk
from instrumentation_toolkit.gui import build


class GuiSmokeTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            if "display" in str(exc).lower():
                self.skipTest("No graphical display available")
            raise
        self.addCleanup(self.root.destroy)
        build(self.root)
        self.root.update_idletasks()
        self.book = next(w for w in self.root.winfo_children() if isinstance(w, ttk.Notebook))
        self.panels = [self.root.nametowidget(tab) for tab in self.book.tabs()]

    def test_default_calculations(self):
        for panel, expected in zip(self.panels, ("50 bar", "PASS", "100 kPa")):
            panel.calculate()
            self.assertIn(expected, panel.result.get())

    def test_error_and_reset(self):
        panel = self.panels[0]
        panel.fields["value"].set("bad")
        panel.calculate()
        self.assertIn("must be a number", panel.result.get())
        panel.reset()
        panel.calculate()
        self.assertIn("50 bar", panel.result.get())


class FormLogicTests(unittest.TestCase):
    """Validate the GUI calculation handlers without needing a display."""

    def test_signal_handler(self):
        from instrumentation_toolkit.gui import signal_result
        values = {"signal": "4–20 mA", "low": "0", "high": "100",
                  "value": "12", "extrapolate": False, "unit": "bar",
                  "direction": "Signal → Process"}
        self.assertIn("50 bar", signal_result(values))
        values.update(direction="Process → Signal", value="25")
        self.assertIn("8 mA", signal_result(values))

    def test_calibration_handler(self):
        from instrumentation_toolkit.gui import calibration_result
        values = {"reference": "50", "measured": "50.3", "low": "0",
                  "high": "100", "tolerance": "0.5", "unit": "bar"}
        self.assertIn("PASS", calibration_result(values))
        values["measured"] = "52"
        self.assertIn("FAIL", calibration_result(values))

    def test_converter_handler(self):
        from instrumentation_toolkit.gui import unit_result
        values = {"value": "1", "category": "Pressure", "source": "bar", "target": "kPa"}
        self.assertIn("100 kPa", unit_result(values))
