"""Tests of make_case_lists.py: python -m unittest test_make_case_lists -v"""
import unittest
from pathlib import Path

from make_case_lists import build_cases, case_list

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
        self.assertEqual(CASES["TwoAreas.Two_Areas_PSSE"]["rtol"], 1e-3)
        c = CASES["Microgrids.UniversityCampus.CampusA.CampusGridA"]
        self.assertEqual((c["ncp"], c["solver"]), (1000, "Dassl"))

    def test_defaults(self):
        c = CASES["AKD.System.AKD"]
        self.assertEqual((c["rtol"], c["ncp"]), (1e-4, 500))

    def test_dae_mode(self):
        self.assertEqual(sum(c["dae"] for c in CASES.values()), 12)

    def test_variables(self):
        self.assertEqual(CASES["Tutorial.Example_1.Example_1"]["variables"],
                         ["time", "B1.v", "B2.v", "G1.machine.delta"])
        self.assertEqual(sum(c["variables"] == ["time"] for c in CASES.values()), 10)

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
