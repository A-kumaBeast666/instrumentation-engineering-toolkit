import unittest
from instrumentation_toolkit.calculations import (
    UNIT_OPTIONS, calibration, convert, scale, signal_to_process, process_to_signal, number,
)


class SignalTests(unittest.TestCase):
    def test_current_endpoints(self):
        for value, expected in [(4, 0), (12, 50), (20, 100)]:
            with self.subTest(value=value):
                self.assertAlmostEqual(signal_to_process(value, "4–20 mA", 0, 100), expected)

    def test_voltage_endpoints(self):
        for value, expected in [(0, -20), (5, 30), (10, 80)]:
            self.assertAlmostEqual(signal_to_process(value, "0–10 V", -20, 80), expected)

    def test_reverse_current(self):
        self.assertAlmostEqual(process_to_signal(25, "4–20 mA", 0, 100), 8)

    def test_reverse_voltage(self):
        self.assertAlmostEqual(process_to_signal(30, "0–10 V", -20, 80), 5)

    def test_negative_process_range(self):
        self.assertAlmostEqual(signal_to_process(12, "4–20 mA", -100, -20), -60)

    def test_outside_rejected(self):
        with self.assertRaises(ValueError):
            signal_to_process(22, "4–20 mA", 0, 100)

    def test_extrapolation(self):
        self.assertAlmostEqual(signal_to_process(22, "4–20 mA", 0, 100, extrapolate=True), 112.5)

    def test_reverse_extrapolation(self):
        self.assertAlmostEqual(process_to_signal(-10, "0–10 V", 0, 100, extrapolate=True), -1)

    def test_invalid_range(self):
        for low, high in [(5, 5), (10, 0)]:
            with self.assertRaises(ValueError):
                scale(5, low, high, 0, 100)

    def test_invalid_signal(self):
        with self.assertRaises(ValueError):
            signal_to_process(12, "other", 0, 100)

    def test_invalid_output_span(self):
        with self.assertRaises(ValueError):
            scale(1, 0, 2, 100, 0)


class CalibrationTests(unittest.TestCase):
    def test_positive_error(self):
        result = calibration(50, 50.3, 0, 100, .5)
        self.assertAlmostEqual(result.signed_error, .3)
        self.assertAlmostEqual(result.absolute_error, .3)
        self.assertAlmostEqual(result.percent_span, .3)
        self.assertAlmostEqual(result.percent_reading, .6)
        self.assertTrue(result.passed)

    def test_negative_error(self):
        result = calibration(50, 49, 0, 100, .5)
        self.assertEqual(result.signed_error, -1)
        self.assertEqual(result.absolute_error, 1)
        self.assertFalse(result.passed)

    def test_tolerance_boundary(self):
        self.assertTrue(calibration(50, 50.5, 0, 100, .5).passed)
        self.assertTrue(calibration(50, 49.5, 0, 100, .5).passed)

    def test_zero_reference(self):
        self.assertIsNone(calibration(0, .1, 0, 10, 2).percent_reading)

    def test_nonzero_lower_limit(self):
        self.assertAlmostEqual(calibration(50, 52, 20, 70, 5).percent_span, 4)

    def test_negative_reference(self):
        self.assertAlmostEqual(calibration(-20, -19, -50, 50, 5).percent_reading, 5)

    def test_bad_tolerance(self):
        with self.assertRaises(ValueError):
            calibration(5, 5, 0, 10, -1)

    def test_bad_reference(self):
        with self.assertRaises(ValueError):
            calibration(11, 11, 0, 10, 1)

    def test_measured_outside_range_is_evaluated(self):
        self.assertFalse(calibration(10, 12, 0, 10, 1).passed)

    def test_zero_tolerance(self):
        self.assertTrue(calibration(1, 1, 0, 10, 0).passed)
        self.assertFalse(calibration(1, 1.0000000001, 0, 10, 0).passed)


class ConversionTests(unittest.TestCase):
    def test_pressure(self):
        self.assertAlmostEqual(convert(1, "Pressure", "bar", "kPa"), 100)
        self.assertAlmostEqual(convert(1, "Pressure", "atm", "Pa"), 101325)
        self.assertAlmostEqual(convert(1, "Pressure", "psi", "Pa"), 6894.757293168)

    def test_temperature(self):
        self.assertAlmostEqual(convert(0, "Temperature", "°C", "°F"), 32)
        self.assertAlmostEqual(convert(212, "Temperature", "°F", "°C"), 100)
        self.assertAlmostEqual(convert(0, "Temperature", "K", "°C"), -273.15)
        self.assertAlmostEqual(convert(-40, "Temperature", "°C", "°F"), -40)

    def test_absolute_zero(self):
        with self.assertRaises(ValueError):
            convert(-1, "Temperature", "K", "°C")

    def test_length(self):
        self.assertAlmostEqual(convert(1, "Length", "in", "mm"), 25.4)

    def test_flow(self):
        self.assertAlmostEqual(convert(1, "Volumetric flow", "m³/h", "L/min"), 1000/60)
        self.assertAlmostEqual(convert(1, "Volumetric flow", "US gal/min", "L/min"), 3.785411784)

    def test_electrical(self):
        self.assertAlmostEqual(convert(20, "Current", "mA", "A"), .02)
        self.assertAlmostEqual(convert(10, "Voltage", "V", "mV"), 10000)
        self.assertAlmostEqual(convert(4.7, "Resistance", "kΩ", "Ω"), 4700)
        self.assertAlmostEqual(convert(1, "Frequency", "MHz", "Hz"), 1e6)

    def test_time(self):
        self.assertAlmostEqual(convert(1, "Time", "h", "s"), 3600)

    def test_roundtrip_all_units(self):
        for category, units in UNIT_OPTIONS.items():
            for source in units:
                for target in units:
                    with self.subTest(category=category, source=source, target=target):
                        middle = convert(42, category, source, target)
                        self.assertAlmostEqual(convert(middle, category, target, source), 42, places=8)

    def test_incompatible_units(self):
        with self.assertRaises(ValueError):
            convert(1, "Pressure", "bar", "V")

    def test_invalid_numbers(self):
        for x in ("", "hello", "nan", "inf", "-inf", None):
            with self.subTest(x=x), self.assertRaises(ValueError):
                number(x)

    def test_overflow(self):
        with self.assertRaises(ValueError):
            convert(1e308, "Frequency", "MHz", "Hz")


if __name__ == "__main__":
    unittest.main()
