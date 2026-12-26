"""Pure, independently testable engineering calculations (linear scaling)."""
from dataclasses import dataclass
from math import isfinite, isclose


def number(value, name="Value"):
    """Convert a numeric input to a finite float, reporting useful errors."""
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError):
        raise ValueError(f"{name} must be a number.") from None
    if not isfinite(result):
        raise ValueError(f"{name} must be finite.")
    return result


def span(low, high, label="Range"):
    low, high = number(low, f"{label} lower limit"), number(high, f"{label} upper limit")
    if high <= low or not isfinite(high - low):
        raise ValueError(f"{label} upper limit must exceed its lower limit with a finite span.")
    return low, high


SIGNALS = {"4–20 mA": (4.0, 20.0), "0–10 V": (0.0, 10.0)}


def scale(value, input_low, input_high, output_low, output_high, *, extrapolate=False):
    """Map an input linearly between two ascending ranges."""
    a, b = span(input_low, input_high, "Input")
    c, d = span(output_low, output_high, "Output")
    value = number(value, "Input value")
    if not extrapolate and not a <= value <= b:
        raise ValueError("Input is outside its specified range. Enable extrapolation if intended.")
    fraction = number((value - a) / (b - a), "Fraction of span")
    return number(c + fraction * (d - c), "Scaled result")


def signal_to_process(signal, signal_type, low, high, *, extrapolate=False):
    if signal_type not in SIGNALS:
        raise ValueError("Unsupported signal type.")
    return scale(signal, *SIGNALS[signal_type], low, high, extrapolate=extrapolate)


def process_to_signal(value, signal_type, low, high, *, extrapolate=False):
    if signal_type not in SIGNALS:
        raise ValueError("Unsupported signal type.")
    return scale(value, low, high, *SIGNALS[signal_type], extrapolate=extrapolate)


@dataclass(frozen=True)
class Calibration:
    signed_error: float
    absolute_error: float
    percent_span: float
    percent_reading: float | None
    passed: bool


def calibration(reference, measured, low, high, tolerance_percent):
    """Compare one measured value to its reference; tolerance is ±% span."""
    low, high = span(low, high, "Instrument")
    reference, measured = number(reference, "Reference"), number(measured, "Measured")
    tolerance = number(tolerance_percent, "Tolerance")
    if tolerance < 0:
        raise ValueError("Tolerance cannot be negative.")
    if not low <= reference <= high:
        raise ValueError("Reference must be within the instrument range.")
    error = number(measured - reference, "Signed error")
    percent_span = number(error / (high - low) * 100, "Percent of span")
    percent_reading = None if reference == 0 else number(error / abs(reference) * 100, "Percent of reading")
    magnitude = abs(percent_span)
    passed = magnitude <= tolerance or isclose(magnitude, tolerance, rel_tol=1e-12, abs_tol=0.0)
    return Calibration(error, abs(error), percent_span, percent_reading, passed)


# Factors convert to the named base unit. Temperature is affine, not multiplicative.
UNIT_FACTORS = {
    "Pressure": {"Pa": 1.0, "kPa": 1e3, "MPa": 1e6, "bar": 1e5, "mbar": 100.0, "psi": 6894.757293168, "atm": 101325.0},
    "Length": {"m": 1.0, "cm": 0.01, "mm": 0.001, "µm": 1e-6, "km": 1000.0, "in": 0.0254, "ft": 0.3048},
    "Volumetric flow": {"m³/s": 1.0, "m³/h": 1/3600, "L/s": 0.001, "L/min": 0.001/60, "L/h": 0.001/3600, "US gal/min": 0.003785411784/60},
    "Current": {"A": 1.0, "mA": 1e-3, "µA": 1e-6},
    "Voltage": {"V": 1.0, "mV": 1e-3, "kV": 1e3},
    "Resistance": {"Ω": 1.0, "kΩ": 1e3, "MΩ": 1e6},
    "Frequency": {"Hz": 1.0, "kHz": 1e3, "MHz": 1e6},
    "Time": {"s": 1.0, "ms": 1e-3, "min": 60.0, "h": 3600.0},
}
UNIT_OPTIONS = {"Temperature": ("°C", "°F", "K"), **{k: tuple(v) for k, v in UNIT_FACTORS.items()}}


def convert(value, category, source, target):
    value = number(value)
    if category not in UNIT_OPTIONS or source not in UNIT_OPTIONS[category] or target not in UNIT_OPTIONS[category]:
        raise ValueError("Select compatible units from the same category.")
    if category == "Temperature":
        # Use Kelvin for absolute temperature validation.
        kelvin = {"°C": lambda x: x + 273.15, "°F": lambda x: (x - 32) * (5/9) + 273.15, "K": lambda x: x}[source](value)
        if kelvin < -1e-10:
            raise ValueError("Temperature cannot be below absolute zero.")
        kelvin = max(kelvin, 0.0)
        result = {"°C": lambda x: x - 273.15, "°F": lambda x: (x - 273.15) * (9/5) + 32, "K": lambda x: x}[target](kelvin)
    else:
        factors = UNIT_FACTORS[category]
        result = value * (factors[source] / factors[target])
    return number(result, "Converted result")
