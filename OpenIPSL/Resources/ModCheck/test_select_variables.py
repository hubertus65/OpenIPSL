"""Tests of select_variables.py: python -m unittest test_select_variables -v"""
import unittest

import numpy as np

from select_variables import MAX_VARIABLES, declared, inherited, is_constant, select

T = np.linspace(0, 1, 11)


def wave(k=1.0):
    return np.sin(k * T)


SOURCE = """model M
  extends OpenIPSL.Tests.BaseClasses.SMIB;
  Modelica.Blocks.Sources.Step step(height=1);
  OpenIPSL.Electrical.Controls.X ctl(K=1, redeclare model Y = Z) annotation (Placement(transformation(extent={{0,0},{1,1}})));
  parameter Real gain = 2;
equation
  connect(ctl.EFD, gen.EFD);
  annotation (Documentation(info="<html><p>Look at <code>ctl.x</code> and <code>ctl.K</code>.</p></html>"));
end M;
"""
PLAIN = SOURCE[:SOURCE.index("annotation (Documentation")] + "end M;"


class Select(unittest.TestCase):
    def test_documented_first(self):
        r = {"time": T, "B1.v": wave(), "B1.angle": wave(2), "ctl.x": wave(3), "ctl.K": 0 * T}
        self.assertEqual(select(r, SOURCE)[0], "ctl.x")
        self.assertIn("ctl.K", select(r, SOURCE))               # constant, but documented

    def test_constant_left_out(self):
        r = {"time": T, "B1.v": wave(), "B1.angle": 0 * T, "ctl.EFD": 1 + 1e-9 * T}
        self.assertEqual(select(r, PLAIN), ["B1.v"])

    def test_component_under_test_before_the_base_class(self):
        r = {"time": T, "B1.v": wave(), "B1.angle": wave(2), "ctl.EFD": wave(3), "ctl.inner": wave(4),
             "line.P12": wave(5), "step.y": wave(6)}
        self.assertEqual(select(r, PLAIN, {"EFD", "y"}), ["B1.v", "B1.angle", "ctl.EFD"])

    def test_filled_up_to_three(self):
        r = {"time": T, "ctl.EFD": wave(3), "ctl.inner": wave(4), "line.P12": wave(5), "line.Q12": wave(6)}
        self.assertEqual(select(r, PLAIN, {"EFD"}), ["ctl.EFD", "ctl.inner", "line.P12"])

    def test_at_most_twelve_and_the_component_stays(self):
        r = {"time": T}
        for k in range(20):
            r[f"B{k}.v"], r[f"B{k}.angle"] = wave(k + 1), wave(k + 30)
        r["ctl.EFD"] = wave(99)
        chosen = select(r, PLAIN, {"EFD"})
        self.assertEqual(len(chosen), MAX_VARIABLES)
        self.assertIn("ctl.EFD", chosen)

    def test_same_signal_once(self):
        r = {"time": T, "ctl.EFD": wave(), "ctl.y": wave(), "ctl.z": -wave(), "ctl.w": wave(2)}
        self.assertEqual(select(r, PLAIN, {"EFD", "y", "z", "w"}), ["ctl.EFD", "ctl.w"])

    def test_no_derivatives_or_display_units(self):
        r = {"time": T, "ctl.der(x)": wave(), "ctl.angleDisplay": wave(2), "ctl.x": wave(3)}
        self.assertEqual(select(r, PLAIN), ["ctl.x"])

    def test_cap_holds_with_many_documented(self):
        r = {"time": T, **{f"ctl.x{k}": wave(k + 1) for k in range(10)}, **{f"B{k}.v": wave(k + 30) for k in range(8)},
             **{f"B{k}.angle": wave(k + 60) for k in range(8)}}
        text = PLAIN.replace("end M;", "".join(f"<code>ctl.x{k}</code>" for k in range(10)) + "end M;")
        self.assertEqual(len(select(r, text)), MAX_VARIABLES)

    def test_sources_of_the_library_count(self):
        text = """model M
  Modelica.Blocks.Sources.Step step;
  Electrical.Sources.VoltageSourceReImInput source;
  Electrical.Sources.SourceBehindImpedance.VSource vs(M_b=1) annotation (Placement());
equation
end M;"""
        self.assertEqual(declared(text), ["source", "vs"])

    def test_components_of_a_parent_test(self):
        tests = {"OpenIPSL.Tests.A.Base": "model Base\n  extends OpenIPSL.Tests.BaseClasses.SMIB;\n  X.Y ctl;\nequation\nend Base;",
                 "OpenIPSL.Tests.A.Variant": "model Variant\n  extends Base(redeclare X.Z ctl);\nequation\nend Variant;",
                 "OpenIPSL.Tests.BaseClasses.SMIB": "model SMIB\n  X.Line line;\nequation\nend SMIB;"}
        self.assertEqual(inherited("OpenIPSL.Tests.A.Variant", tests), ["ctl"])
        r = {"time": T, "B.v": wave(), "B.angle": wave(2), "ctl.EFD": wave(3), "line.y": wave(4)}
        self.assertEqual(select(r, tests["OpenIPSL.Tests.A.Variant"], {"EFD", "y"}, own=["ctl"]), ["B.v", "B.angle", "ctl.EFD"])

    def test_only_a_documented_constant(self):
        r = {"time": T, "ctl.K": 0 * T, "ctl.EFD": 0 * T}
        self.assertEqual(select(r, SOURCE, {"EFD"}), ["ctl.K", "ctl.EFD"])

    def test_only_constants(self):
        r = {"time": T, "ctl.K": 0 * T, "ctl.EFD": 0 * T + 2}
        chosen = select(r, PLAIN, {"EFD"})
        self.assertEqual(chosen[0], "ctl.EFD")
        self.assertTrue(is_constant(r, chosen))
        self.assertFalse(is_constant({**r, "ctl.EFD": wave()}, chosen))

    def test_waveforms_left_out(self):
        r = {"time": T, "ibr.sensor_a.voltage": wave(400), "ibr.out[11]": wave(), "ibr.out[8]": wave(2)}
        text = PLAIN.replace("end M;", 'annotation (Documentation(info="<code>ibr.sensor_a.voltage</code>, <code>ibr.out[11]</code>, <code>ibr.out[8]</code>")); end M;')
        self.assertEqual(select(r, text, waveforms=False), ["ibr.out[11]", "ibr.out[8]"])
        self.assertEqual(len(select(r, text)), 3)


if __name__ == "__main__":
    unittest.main()
