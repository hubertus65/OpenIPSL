"""Tests of make_case_lists.py: python -m unittest test_make_case_lists -v"""
import unittest
from pathlib import Path

import yaml

from make_case_lists import TOOLS, build_cases, case_list, model_sources, parse_experiment, tolerance

ROOT = Path(__file__).resolve().parents[2]          # the OpenIPSL library folder
CASES = {c["model"].removeprefix("OpenIPSL.Examples."): c for c in build_cases(ROOT, {})}

class Generator(unittest.TestCase):
    def test_all_runnable_examples(self):
        self.assertEqual(len(CASES), 79)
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
        loose = [m for m, text in model_sources(ROOT, "Examples") if (tolerance(text) or 1.0) > 1e-6]
        self.assertEqual(loose, [])

    def test_defaults(self):
        c = parse_experiment("annotation(experiment(StopTime=10));")
        self.assertEqual((c["rtol"], c["ncp"]), (1e-4, 500))

    def test_dae_mode(self):
        self.assertEqual(sum(c["dae"] for c in CASES.values()), 12)

    def test_variables(self):
        self.assertEqual(CASES["Tutorial.Example_1.Example_1"]["variables"],
                         ["time", "B1.v", "B2.v", "G1.machine.delta"])
        overrides = yaml.safe_load((Path(__file__).parent / "case_overrides.yaml").read_text())
        self.assertEqual([c["model"] for c in build_cases(ROOT, overrides) if c["variables"] == ["time"]], [])

    def test_overrides(self):
        m = "OpenIPSL.Examples.AKD.System.AKD"
        cs = build_cases(ROOT, {m: {"variables": ["x.v"], "timeout_seconds": 1800}})
        c = next(c for c in cs if c["model"] == m)
        self.assertEqual((c["variables"], c["timeout_seconds"]), (["time", "x.v"], 1800))

    def test_examples_for_openmodelica(self):
        overrides = yaml.safe_load((Path(__file__).parent / "case_overrides.yaml").read_text())
        cs = build_cases(ROOT, overrides)
        listed = case_list(cs, "openmodelica")
        self.assertEqual((len(listed["cases"]), listed["sources"]["default"]["backend"]), (79, "openmodelica"))
        self.assertIn("openmodelica", TOOLS["examples"])
        self.assertEqual({c["model"] for c in listed["cases"] if not c["enabled"]},
                         {m for m, o in overrides.items() if o.get("skip_openmodelica")})
        self.assertFalse(any("compiler_options" in c for c in listed["cases"]
                             if not overrides.get(c["model"], {}).get("openmodelica_options")))

    def test_ida_for_dae_mode_in_openmodelica(self):       # OpenModelica 1.28 refuses dassl for --daeMode
        for suite, count in (("examples", 12), ("tests", 1)):
            cs = build_cases(ROOT, {}, suite)
            ida = {c["model"] for c in case_list(cs, "openmodelica", suite)["cases"] if c.get("solver") == "ida"}
            asks = {m for m, text in model_sources(ROOT, suite.capitalize()) if '"--daeMode"' in text}
            self.assertEqual((ida, len(ida)), (asks, count))
            for tool in ("dymola", "impact"):
                self.assertFalse(any(c.get("solver") == "ida" for c in case_list(cs, tool, suite)["cases"]))

    def test_skip_in_impact_only(self):
        m = "OpenIPSL.Examples.AKD.System.AKD"
        cs = build_cases(ROOT, {m: {"skip_impact": "no clocks"}})
        enabled = {t: next(c for c in case_list(cs, t)["cases"] if c["model"] == m)["enabled"]
                   for t in ("dymola", "impact")}
        self.assertEqual(enabled, {"dymola": True, "impact": False})
        self.assertFalse(any("skip_impact" in c for t in enabled for c in case_list(cs, t)["cases"]))

    def test_solver_in_impact_only(self):
        m = "OpenIPSL.Examples.Microgrids.IEEEMicrogrid.IEEEMicrogrid"
        cs = build_cases(ROOT, {m: {"impact_solver": "Radau5ODE", "impact_rtol": 1e-7}})
        case = {t: next(c for c in case_list(cs, t)["cases"] if c["model"] == m) for t in ("dymola", "impact")}
        self.assertEqual((case["impact"]["solver"], case["impact"]["rtol"]), ("Radau5ODE", 1e-7))
        self.assertNotEqual(case["dymola"].get("solver"), "Radau5ODE")
        self.assertGreater(case["dymola"]["rtol"], 1e-7)
        self.assertFalse(any(k.startswith("impact_") for c in case.values() for k in c))

    def test_cases_left_out(self):
        overrides = yaml.safe_load((Path(__file__).parent / "case_overrides.yaml").read_text())
        off = {t: [c["model"].rsplit(".", 1)[1] for c in case_list(build_cases(ROOT, overrides), t)["cases"]
                   if not c["enabled"]] for t in ("dymola", "impact")}
        self.assertEqual(off, {"dymola": [], "impact": [
            "Nordic44_Original_Case_Bus_Fault", "FourthOrder_AVRII_Discrete", "FourthOrder_AVRII_Discretized_Continuous"]})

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


class LibraryTests(unittest.TestCase):
    """The second suite, OpenIPSL.Tests."""
    @classmethod
    def setUpClass(cls):
        cls.cases = {c["model"].removeprefix("OpenIPSL.Tests."): c for c in build_cases(ROOT, {}, "tests")}

    def test_all_runnable_tests(self):
        self.assertEqual(len(self.cases), 274)
        self.assertNotIn("Controls.IEEE_CIGRE.GFM.package", self.cases)

    def test_annotation_not_read_from_documentation(self):
        text = 'annotation (Documentation(info="use \\"x\\" experiment(StopTime=3)"), experiment(StopTime=7));'
        self.assertEqual(parse_experiment(text)["final_time"], 7)

    def test_tolerance(self):
        self.assertEqual(self.cases["Machines.PSSE.GENROU"]["rtol"], 1e-6)       # none annotated
        self.assertEqual(max(c["rtol"] for c in self.cases.values()), 1e-6)      # 1e-5 and 1e-4 are tightened
        self.assertEqual(min(c["rtol"] for c in self.cases.values()), 1e-12)

    def test_fixed_step(self):
        fixed = {m: c["fixed_step"] for m, c in self.cases.items() if c["fixed_step"]}
        self.assertEqual((len(fixed), set(fixed.values())), (12, {1e-5}))
        for tool in ("dymola", "impact", "openmodelica"):
            c = self.listed("Controls.IEEE_CIGRE.GFM.GFL_Fault", tool)
            self.assertEqual((c["solver"], c["fixed_step"]), ("explicit_euler", 1e-5))
            self.assertNotIn("fixed_step", self.listed("Machines.PSSE.GENROU", tool))
        self.assertNotIn("solver", self.listed("Controls.PSSE.UEL.MNLEX2", "dymola"))   # Rkfix2: Dassl instead

    def test_fixed_steps_fit_the_output_interval(self):
        for c in self.cases.values():
            if c["fixed_step"]:
                n = (c["final_time"] - c["start_time"]) / c["ncp"] / c["fixed_step"]
                self.assertAlmostEqual(n, round(n), 6, c["model"])

    def test_every_enabled_test_has_variables(self):
        here = Path(__file__).parent
        chosen, overrides = (yaml.safe_load((here / f).read_text()) for f in ("tests_variables.yaml", "tests_overrides.yaml"))
        cases = case_list(build_cases(ROOT, overrides, "tests", chosen), "dymola", "tests")["cases"]
        self.assertEqual([c["model"] for c in cases if c["enabled"] and len(c["variables"]) < 2], [])
        self.assertEqual([c["model"] for c in cases if len(c["variables"]) > 13], [])
        self.assertEqual([c["model"] for c in cases if not c["enabled"]], [])

    def listed(self, model, tool, overrides=None):
        model = "OpenIPSL.Tests." + model
        cases = case_list(build_cases(ROOT, overrides or {}, "tests"), tool, "tests")["cases"]
        return next(c for c in cases if c["model"] == model)

    def test_openmodelica(self):
        lst = case_list(list(self.cases.values()), "openmodelica", "tests")
        self.assertEqual(lst["sources"]["default"]["solver"], "dassl")
        self.assertNotIn("compiler_options", self.listed("Machines.PSSE.GENROU", "openmodelica"))
        m, o = "Machines.PSSE.GENROU", {"openmodelica_options": ["--tearingMethod=minimalTearing"]}
        c = self.listed(m, "openmodelica", {"OpenIPSL.Tests." + m: o})
        self.assertEqual(c["compiler_options"], ["--tearingMethod=minimalTearing"])
        self.assertNotIn("compiler_options", self.listed(m, "impact", {"OpenIPSL.Tests." + m: o}))

    def test_array_elements_in_every_tool(self):            # ModCheck finds a.out[11] in Impact since its PR 77
        m = "OpenIPSL.Tests.Machines.PSSE.GENROU"
        for tool in ("impact", "dymola", "openmodelica"):
            cs = case_list(build_cases(ROOT, {}, "tests", {m: ["a.out[11]"]}), tool, "tests")["cases"]
            self.assertEqual(next(c for c in cs if c["model"] == m)["variables"], ["time", "a.out[11]"])

    def test_skip_per_tool(self):
        m = "Machines.PSSE.GENROU"
        for tool in ("dymola", "impact", "openmodelica"):
            o = {"OpenIPSL.Tests." + m: {"skip_" + tool: "reason"}}
            self.assertEqual([self.listed(m, t, o)["enabled"] for t in ("dymola", "impact", "openmodelica")],
                             [t != tool for t in ("dymola", "impact", "openmodelica")])

    def test_variables(self):
        m = "OpenIPSL.Tests.Machines.PSSE.GENROU"
        cs = build_cases(ROOT, {}, "tests", {m: ["GEN1.v"]})
        self.assertEqual(next(c for c in cs if c["model"] == m)["variables"], ["time", "GEN1.v"])

    def test_list_settings(self):
        lst = case_list(list(self.cases.values()), "impact", "tests")
        self.assertEqual((lst["reference_dir"], lst["timeout_seconds"]), ("../ReferenceResultsTests", 1200))


if __name__ == "__main__":
    unittest.main()
