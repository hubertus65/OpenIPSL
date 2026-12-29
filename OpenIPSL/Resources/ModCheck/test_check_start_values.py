"""Tests of check_start_values.py: python -m unittest test_check_start_values -v"""
import math
import unittest

from check_start_values import EXPECTED, reason_for, start_mismatches

S_B = 100e6


class Mismatches(unittest.TestCase):
    def rows(self, params, start):
        return [(r.component, r.quantity, r.kind) for r in start_mismatches(params, start, S_B)]

    def test_a_bus_that_fits(self):
        self.assertEqual(self.rows({"B1.v_0": 1.02, "B1.angle_0": 0.1}, {"B1.v": 1.0203, "B1.angle": 0.1004}), [])

    def test_an_angle_divided_twice(self):
        rows = start_mismatches({"B1.angle_0": 0.4212 / 57.3}, {"B1.angle": 0.4212}, S_B)
        self.assertEqual([(r.component, r.quantity, r.kind) for r in rows], [("B1", "angle", "differs")])
        self.assertEqual((rows[0].given, rows[0].found), (0.4212 / 57.3, 0.4212))

    def test_a_full_turn_is_no_difference(self):
        self.assertEqual(self.rows({"B1.angle_0": -math.pi + 1e-5}, {"B1.angle": math.pi}), [])

    def test_power_in_per_unit_and_in_watt(self):
        params = {"G1.P_0": 40e6, "G1.Q_0": 5e6, "L1.P_0": 50e6}
        self.assertEqual(self.rows(params, {"G1.P": 0.4, "G1.Q": 0.05, "L1.P": 50e6}), [])
        self.assertEqual(self.rows(params, {"G1.P": 0.5, "G1.Q": 0.05, "L1.P": 40e6}),
                         [("G1", "P", "differs"), ("L1", "P", "differs")])

    def test_the_base_of_the_component(self):
        self.assertEqual(self.rows({"G1.P_0": 40e6, "G1.S_b": 10e6}, {"G1.P": 4.0}), [])

    def test_a_default_is_marked(self):
        params = {"B1.v_0": 1.0, "B1.angle_0": 0.0, "L1.P_0": 1e6, "L1.Q_0": 0.0}
        start = {"B1.v": 0.97, "B1.angle": 0.2, "L1.P": 0.5, "L1.Q": 0.1}
        self.assertEqual({k for *_, k in self.rows(params, start)}, {"default"})
        self.assertEqual(len(self.rows(params, start)), 4)

    def test_a_parameter_the_component_does_not_offer(self):
        self.assertEqual(self.rows({"I1.P_0": 1e6, "I1.enableP_0": 0.0}, {"I1.P": 0.4}), [])

    def test_the_names_of_the_ge_turbine(self):
        params = {"T._P0": 162e6, "T._Ang0": 0.00735, "T.SYS_base": 100e6}
        self.assertEqual(self.rows(params, {"T.P": 1.126, "T.generator1.Anglet": 0.263}),
                         [("T", "P", "differs"), ("T", "angle", "differs")])

    def test_a_component_without_the_result(self):
        self.assertEqual(self.rows({"A.v_0": 1.0, "v_0": 1.1}, {"v": 1.0, "B.v": 1.0}), [("", "v", "differs")])


class Expected(unittest.TestCase):
    LIST = ({"case": "*_CIM?Startup", "reason": "starts from standstill"},
            {"case": "*_ULTC", "component": "load", "quantity": "P", "reason": "default voltage"})

    def test_a_motor_start_is_expected(self):
        self.assertEqual(reason_for("OIPSLT_Machines_PSSE_CIM5Startup", "LOAD", "v", self.LIST), "starts from standstill")

    def test_only_the_named_quantity_of_the_named_component(self):
        self.assertEqual(reason_for("T_ULTC", "load", "P", self.LIST), "default voltage")
        self.assertIsNone(reason_for("T_ULTC", "load", "Q", self.LIST))
        self.assertIsNone(reason_for("T_ULTC", "B1", "P", self.LIST))

    def test_another_model_is_not_expected(self):
        self.assertIsNone(reason_for("OIPSLT_Wind_GE_WT_Test", "WT", "angle", self.LIST))

    def test_the_file_has_a_reason_for_every_entry(self):
        self.assertTrue(EXPECTED)
        for entry in EXPECTED:
            self.assertTrue(entry["case"] and entry["reason"], entry)
            self.assertLessEqual(set(entry), {"case", "component", "quantity", "reason"})


if __name__ == "__main__":
    unittest.main()
