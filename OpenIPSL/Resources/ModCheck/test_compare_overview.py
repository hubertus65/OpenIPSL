"""Tests of compare_overview.py."""
import unittest

import numpy as np

from compare_overview import compare, compare_case, suite_row

T = np.linspace(0.0, 10.0, 501)


class Compare(unittest.TestCase):
    def test_identical(self):
        r = compare(T, np.sin(T), T, np.sin(T))
        self.assertEqual((r["deviation"], r["onset"]), (0.0, None))

    def test_offset_from_start(self):
        r = compare(T, np.sin(T), T, np.sin(T) + 0.1)
        self.assertGreater(r["deviation"], 0.01)
        self.assertEqual(r["onset"], 0.0)

    def test_later_drift(self):
        r = compare(T, np.sin(T), T, np.sin(T) + np.where(T > 5, 0.2 * (T - 5), 0))
        self.assertTrue(5.0 < r["onset"] < 5.4)

    def test_step_one_sample_apart_agrees(self):
        r = compare(T, (T >= 5.0) * 1.0, T, (T >= 5.02) * 1.0)
        self.assertEqual(r["deviation"], 0.0)

    def test_missing_oscillation_is_seen(self):
        r = compare(T, 0.1 * np.sin(5 * T), T, 0 * T)
        self.assertGreater(r["deviation"], 0.3)

    def test_spike_only_in_reference_is_seen(self):
        y = np.zeros_like(T)
        y[250] = 1.0
        self.assertGreater(compare(T, y, T, 0 * T)["deviation"], 0.9)

    def test_smaller_amplitude_at_few_samples_per_period_is_seen(self):
        y = np.sin(2 * np.pi * T / 0.2)  # 10 samples per period
        self.assertGreater(compare(T, y, T, 0.7 * y)["deviation"], 0.05)

    def test_nan_is_no_agreement(self):
        y = np.sin(T)
        bad = y.copy()
        bad[100] = np.nan
        for r in (compare(T, bad, T, y), compare(T, y, T, bad)):
            self.assertEqual(r["deviation"], np.inf)
            self.assertIsNotNone(r["onset"])

    def test_noise_on_a_constant_agrees(self):
        r = compare(T, 1 + 1e-7 * np.sin(T), T, np.ones_like(T))
        self.assertLess(r["deviation"], 0.01)

    def test_short_run_is_reported(self):
        r = compare(T, np.sin(T), T[:250], np.sin(T[:250]))
        self.assertLess(r["end"], 5.0)


class Outcome(unittest.TestCase):
    CASE = {"name": "c", "final_time": 10.0, "variables": ["time", "B.v", "g.P"], "enabled": True}

    def result(self, **changes):
        return {"time": T, "B.v": 1 + 0.1 * np.sin(T), "g.P": np.cos(T), **changes}

    def outcome(self, cur, ref=None):
        return compare_case(self.CASE, ref or self.result(), cur)["outcome"]

    def test_agrees_and_differs(self):
        self.assertEqual(self.outcome(self.result()), "agrees")
        row = compare_case(self.CASE, self.result(), self.result(**{"g.P": 1.1 * np.cos(T)}))
        self.assertEqual((row["outcome"], row["variable"], row["outside"]), ("differs", "g.P", "1/2"))

    def test_short_nan_missing(self):
        short = {k: v[:250] for k, v in self.result().items()}
        self.assertEqual(self.outcome(short), "stopped early")
        self.assertEqual(self.outcome(self.result(), short), "stopped early in Dymola")
        self.assertEqual(self.outcome(self.result(**{"g.P": np.full_like(T, np.nan)})), "differs")
        gone = self.result()
        del gone["g.P"]
        self.assertEqual(self.outcome(gone), "missing: g.P")
        self.assertEqual(self.outcome(self.result(), gone), "missing: g.P")

    def test_zero_voltage_in_one_tool(self):
        dead = self.result(**{"B.v": np.where(T > 3, 0.0, 1.0)})
        self.assertEqual(self.outcome(dead), "zero voltage")
        self.assertEqual(self.outcome(self.result(), dead), "zero voltage in Dymola")
        self.assertEqual(self.outcome(dead, dead), "agrees")

    def test_constant_only(self):
        flat = {"time": T, "B.v": 1 + 0 * T, "g.P": 2 + 0 * T}
        self.assertEqual(self.outcome(flat, flat), "agrees, constant")

    def test_two_against_one(self):
        other = self.result(**{"g.P": 1.1 * np.cos(T)})
        row = suite_row(self.CASE, self.result(), {"openmodelica": other, "impact": other})
        self.assertEqual((row["openmodelica"], row["impact"], row["alone"]), ("differs", "differs", "dymola"))
        row = suite_row(self.CASE, self.result(), {"openmodelica": self.result(), "impact": other})
        self.assertEqual(row["alone"], "impact")
        row = suite_row(self.CASE, self.result(), {"openmodelica": self.result(), "impact": None})
        self.assertEqual((row["impact"], row["alone"]), ("no result", ""))
        row = suite_row(self.CASE, None, {"openmodelica": other, "impact": other})
        self.assertEqual((row["dymola"], row["openmodelica"], row["alone"]), ("no result", "runs", ""))
        self.assertEqual(row["om_impact"], "agrees")


if __name__ == "__main__":
    unittest.main()
