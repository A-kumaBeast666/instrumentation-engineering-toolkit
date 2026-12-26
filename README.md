# Instrumentation Engineering Toolkit

An offline desktop application for electronics, instrumentation and field-service engineering. It provides linear analog signal scaling, single-point calibration error calculations and engineering unit conversions in a standalone Python/Tkinter interface.

Project prepared for **Hassan Riabi**, Electronics & Instrumentation Engineer. Version 1.0.0.

## Application Preview

![Instrumentation Engineering Toolkit](Screenshot 2026-12-26 184800 python.png)

## Features

- **4–20 mA and 0–10 V scaling:** convert signals to engineering values and back, for configurable ascending process ranges.
- **Calibration:** signed and absolute error, percentage of span, percentage of reading and a pass/fail tolerance check.
- **Unit converter:** temperature, pressure, length, volumetric flow, current, voltage, resistance, frequency and time.
- Offline operation, input validation, optional extrapolation, keyboard Enter shortcut and reset controls.
- Independent calculation library, automated tests and GitHub Actions workflow.

## Getting started

Requires Python 3.10 or newer with Tkinter. No third-party Python packages are needed.

1. Download or clone the repository and open a terminal in its root directory.
2. Launch the application:

   ```bash
   python app.py
   ```

   On systems where Python is named `python3`, use `python3 app.py`. You can also run `python -m instrumentation_toolkit`.

Windows users can install Python from [python.org](https://www.python.org/downloads/) with Tcl/Tk support. On Debian/Ubuntu, install the system Tkinter package if needed:

```bash
sudo apt install python3-tk
```

On macOS, use a Python distribution that includes Tk support. To check it, run `python -m tkinter` (a small test window should open).

## Example calculations

| Tool | Input | Expected result |
| --- | --- | --- |
| 4–20 mA scaling | 12 mA, 0–100 bar | 50 bar |
| Reverse current scaling | 25 bar, 0–100 bar | 8 mA |
| 0–10 V scaling | 5 V, −20 to 80 °C | 30 °C |
| Calibration | Reference 50, measured 50.3, range 0–100, tolerance ±0.5% span | +0.3% span, PASS |
| Pressure conversion | 1 bar | 100 kPa |
| Temperature conversion | 68 °F | 20 °C |

In the Signal scaling tab, the process unit is a label: the program does not change physical units automatically. Out-of-range inputs are rejected by default; select extrapolation only when a linear extrapolation is intentional.

## Calculation model

For ascending signal limits Smin and Smax, and process limits Pmin and Pmax:

- Process value = Pmin + (Signal − Smin) / (Smax − Smin) × (Pmax − Pmin)
- Signal value = Smin + (Process − Pmin) / (Pmax − Pmin) × (Smax − Smin)
- Signed error = Measured − Reference
- Absolute error = |Signed error|
- Error (% span) = 100 × Signed error / (Upper limit − Lower limit)
- Error (% reading) = 100 × Signed error / |Reference| (undefined at zero)
- PASS when |Error (% span)| ≤ tolerance, allowing tiny floating-point rounding at the boundary.

Temperature conversion uses absolute readings, not temperature differences. Other conversions use fixed unit factors, including 1 US gallon = 3.785411784 L. Pressure units are converted numerically; no gauge-to-absolute pressure transformation is implied.

## Testing

```bash
python -m unittest discover -v
```

Calculation tests run without a display. GUI smoke tests require Tkinter and a graphical display; they are skipped when no display is available. On Linux with Xvfb and xauth installed, use:

```bash
xvfb-run -a python -m unittest discover -v
```

The included GitHub Actions workflow is configured to test Python 3.10, 3.12 and 3.13 on pushes and pull requests.

## Project structure

```text
instrumentation-engineering-toolkit/
├── .github/workflows/tests.yml
├── .gitignore
├── app.py
├── instrumentation_toolkit/
│   ├── __init__.py
│   ├── __main__.py
│   ├── calculations.py
│   └── gui.py
├── tests/
│   ├── __init__.py
│   ├── test_calculations.py
│   └── test_gui.py
├── LICENSE
└── README.md
```

## Scope and limitations

This is an educational and general engineering calculation aid, not a certified calibration system or medical-device service tool. It assumes linear ascending ranges, not nonlinear sensor response, and its single-point tolerance check does not establish instrument accuracy, measurement uncertainty or conformity across a full calibration range. Verify values and procedures independently before using results in field work. No employer, customer, patient, proprietary equipment or site data are included. All examples are synthetic.

## Contributing

Issues and pull requests are welcome. Keep calculation logic independent from the GUI and add tests for new or modified behavior.

## License

MIT — see [LICENSE](LICENSE).
