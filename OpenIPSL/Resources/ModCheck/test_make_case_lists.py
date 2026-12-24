"""Tests of make_case_lists.py: python -m unittest test_make_case_lists -v"""
import unittest
from pathlib import Path

import yaml

from make_case_lists import build_cases, case_list, example_sources, parse_experiment, tolerance

ROOT = Path(__file__).resolve().parents[2]          # the OpenIPSL library folder
CASES = {c["model"].removeprefix("OpenIPSL.Examples."): c for c in build_cases(ROOT, {})}

class Generator(unittest.TestCase):
    def test_all_runnable_examples(self):
        self.assertEqual(len(CASES), 74)
        self.assertNotIn("KundurSMIB.SMIB_Partial", CASES)

    def test_annotated_settings(self):
        c = CASES["Tutorial.Example_1.Example_1"]
        self.assertEqual((c["final_time"], c["rtol"], c["ncp"]), (10.0, 1e-6, 5000))
        self.assertEqual(CASES["KundurSMIB.SMIB"]["rtol"], 1e-6)            # written 1e-006
        self.assertEqual(CASES["DAEMode.SMIB_Examples.Example_1Mod.Network"]["rtol"], 1e-8)
        c = CASES["Microgrids.UniversityCampus.CampusA.CampusGridA"]
        self.assertEqual((c["ncp"], c["solver"]), (1000, "Dassl"))

    def test_tolerance_spellings(self):
        for text, value in (("experiment(StopTime=1, Tolerance=1e-006)", 1e-6),
                            ("experiment(StopTime = 1, Tolerance = 1e-6)", 1e-6),
                            ("experiment(StopTime=1)", None), ("Real Tolerance=1;", None)):
            self.assertEqual(tolerance(text), value)

    def test_every_example_has_a_tight_tolerance(self):
        loose = [m for m, text in example_sources(ROOT) if (tolerance(text) or 1.0) > 1e-6]
        self.assertEqual(loose, [])

    def test_defaults(self):
        c = parse_experiment("annotation(experiment(StopTime=10));")
        self.assertEqual((c["rtol"], c["ncp"]), (1e-4, 500))

    def test_dae_mode(self):
        self.assertEqual(sum(c["dae"] for c in CASES.values()), 12)

    def test_variables(self):
        self.assertEqual(CASES["Tutorial.Example_1.Example_1"]["variables"],
                         ["time", "B1.v", "B2.v", "G1.machine.delta"])
        self.assertEqual([m for m, c in CASES.items() if c["variables"] == ["time"]], [])

    def test_overrides(self):
        m = "OpenIPSL.Examples.AKD.System.AKD"
        cs = build_cases(ROOT, {m: {"variables": ["x.v"], "timeout_seconds": 1800}})
        c = next(c for c in cs if c["model"] == m)
        self.assertEqual((c["variables"], c["timeout_seconds"]), (["time", "x.v"], 1800))

    def test_skip_in_impact_only(self):
        m = "OpenIPSL.Examples.AKD.System.AKD"
        cs = build_cases(ROOT, {m: {"skip_impact": "no clocks"}})
        enabled = {t: next(c for c in case_list(cs, t)["cases"] if c["model"] == m)["enabled"]
                   for t in ("dymola", "impact")}
        self.assertEqual(enabled, {"dymola": True, "impact": False})
        self.assertFalse(any("skip_impact" in c for t in enabled for c in case_list(cs, t)["cases"]))

    def test_cases_left_out(self):
        overrides = yaml.safe_load((Path(__file__).parent / "case_overrides.yaml").read_text())
        off = {t: [c["model"].rsplit(".", 1)[1] for c in case_list(build_cases(ROOT, overrides), t)["cases"]
                   if not c["enabled"]] for t in ("dymola", "impact")}
        self.assertEqual(off, {"dymola": [], "impact": [
            "AKD", "Nordic44_Original_Case_Bus_Fault", "FourthOrder_AVRII_Discrete", "FourthOrder_AVRII_Discretized_Continuous",
            "Two_Areas_PSSE_AVR"]})

    def test_two_lists_same_cases(self):
        cs = build_cases(ROOT, {})
        d, i = case_list(cs, "dymola"), case_list(cs, "impact")
        self.assertEqual([c["name"] for c in d["cases"]], [c["name"] for c in i["cases"]])
        for lst in (d, i):
            self.assertEqual((lst["reference_tool"], lst["reference_dir"], lst["tolerance"]),
                             ("dymola", "../ReferenceResults", 0.01))
        flag = {"dymola": {"Advanced.Define.DAEsolver": True}}
        self.assertEqual(sum(c.get("compiler_options") == flag for c in d["cases"]), 12)
        self.assertFalse(any("solver" in c or "compiler_options" in c for c in i["cases"]))


if __name__ == "__main__":
    unittest.main()
