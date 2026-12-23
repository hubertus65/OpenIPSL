# Examples Overview, Dymola against Impact: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Run all 74 runnable examples once in Dymola and once in Modelon Impact at their annotated settings, and report the differences.

**Architecture:** A small generator reads the `.mo` files and writes two ModCheck case lists with the same cases. The Dymola list stores the reference set; the Impact list is checked against it. An overview document classifies each case.

**Tech Stack:** Python 3 (unittest, PyYAML), ModCheck, Dymola 2027x on Windows driven from WSL, modelon-impact-client.

**Spec:** docs/superpowers/specs/2026-12-23-openipsl-impact-design.md

## Global Constraints

- Change no `.mo` file in this round.
- Missing `Tolerance` = 1e-4; missing `Interval` = 500 intervals; at most 5000 intervals.
- Funnel tolerance 0.01; every checking run uses `--rtol-factor 1`.
- Impact workspace `openipsl-xtool` only. Never touch `openipsl`.
- Impact: one job at a time. Repeat a failed result fetch at most 5 times; stop on an authentication error; never resubmit automatically.
- Never print or copy an API key.
- Work on `dev/Impact`; commit by path; do not push unless asked.
- Leave the Windows ModCheck clone alone (it has local work). Use `~/GitHub/ModCheck` (main) from both sides.

## Review Focus

- A documented variable that does not exist in the model: reported MISSING, never dropped silently (Task 3).
- An `experiment` annotation with nested vendor arguments or `1e-006` spelling: parsed to the right number (Task 1).
- A partial model with an annotation (`KundurSMIB.SMIB_Partial`): no case (Task 1).
- A case the Dymola license refuses: SKIPPED with Dymola's words, visible in the overview (Tasks 3 and 5).
- A case with no reference because Dymola failed: still run in Impact and listed (Tasks 4 and 5).

## Files

All under `OpenIPSL/Resources/ModCheck/` unless noted.

| File | Purpose |
|---|---|
| `make_case_lists.py` | generator |
| `test_make_case_lists.py` | its tests |
| `case_overrides.yaml` | hand-chosen variables and time limits, keyed by model |
| `Dymola/regression_cases_openipsl_dymola.yaml` | generated; stores the references |
| `Impact/regression_cases_openipsl_impact.yaml` | generated; checked against them |
| `ReferenceResults/` | the one reference set |
| `OVERVIEW.md` | the result of this round |
| `.gitignore` (repository root) | add `OpenIPSL/Resources/HtmlReports/` and `OpenIPSL/Resources/ModCheck/logs/` |

---

### Task 1: Case-list generator

**Files:** create `make_case_lists.py`, `test_make_case_lists.py`, `case_overrides.yaml` (content `{}`).

**Interfaces, produced:**
- `parse_experiment(text: str) -> dict` with keys `start_time`, `final_time`, `ncp`, `rtol`, `solver` (str or None), `dae` (bool)
- `variables_of_interest(text: str) -> list[str]`
- `build_cases(library_root: Path, overrides: dict) -> list[dict]`
- `case_list(cases: list[dict], tool: str) -> dict`, `tool` being `"dymola"` or `"impact"`
- Command line: `python make_case_lists.py` writes both YAML files.

ModCheck's `generate_cases_from_experiment.py` is not used: it turns a missing tolerance into 1e-6 and has no source for the variables.

- [ ] **Step 1: Write the failing tests**

```python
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
```

- [ ] **Step 2: Run them and see them fail**

Run in `OpenIPSL/Resources/ModCheck`: `~/.venvs/modcheck/bin/python -m unittest test_make_case_lists -v`. Expected: import error.

- [ ] **Step 3: Implement the generator**

  - Case name: `OIPSL_` plus the class path after `OpenIPSL.Examples.`, dots as underscores. Order: by name.
  - Find the closing parenthesis of `experiment(` by counting, not by regex. Variables: the `<code>` items between "Variables of interest" and the next `</ul>`.
  - Common list keys: `library: OpenIPSL`, `workspace: openipsl-xtool`, `custom_function: dynamic`, `report_root: ../..`, `timeout_seconds: 600`, plus those in the test.
  - Dymola source: `{backend: dymola, method: Dassl, compile_64bit: true, libraries: [../../../package.mo]}`. Impact source: `{backend: impact, workspace: openipsl-xtool}`.
  - `dae` is internal: write it only as the Dymola flag. Write `enabled: true` and `modifiers: {}` on every case.

- [ ] **Step 4: Run the tests.** Expected: 7 tests, OK.
- [ ] **Step 5: Commit** the three files and the `.gitignore` change: `Add ModCheck case-list generator for the examples`.

### Task 2: Variables for the ten undocumented examples

**Files:** modify `case_overrides.yaml`; generate both case lists.

- [ ] **Step 1: Choose variables** for `DAEMode.N44_Base_Case_Systems.Nordic44_Base_Case_StateEvents3`, `Tutorial.Example_4.Experiments.{SMIB,SMIBVarLoad}`, `Microgrids.IEEEMicrogrid.IEEEMicrogrid`, `Microgrids.UniversityCampus.CampusA.{CampusGridA,GUnitTest.CTG1,GUnitTest.CTG2,GUnitTest.STG1,GUnitTest.STG2}` and `Microgrids.UniversityCampus.CampusB.CampusGridB`. Take 3 to 6 each, read from the source and its base classes: the voltage of the faulted or main bus, then speed and field voltage of one or two machines. StateEvents3 extends StateEvents, so use that model's two.
- [ ] **Step 2: Set `timeout_seconds: 1800`** for the 12 DAE-mode models, `CampusGridA`, `CampusGridB` and `NamsskoganGrid.Grid_Model`.
- [ ] **Step 3: Generate and check.** Run the generator. Then `grep -c 'model:'` gives 74 in each list, and no case has only `time`.
- [ ] **Step 4: Commit:** `Add Dymola and Impact case lists for the examples`.

### Task 3: Dymola run (stores the references)

**Files:** create `ReferenceResults/`.

- [ ] **Step 1: Check the route on one case.** From `/tmp`, with paths converted by `wslpath -w`:

```bash
PY=/mnt/c/Users/HubertusTummescheit/.venvs/modcheck-dymola/Scripts/python.exe
H=$(wslpath -w ~/GitHub/ModCheck/ModCheck/Resources/ModCheck/regression_testing.py)
L=~/GitHub/OpenIPSL/OpenIPSL/Resources/ModCheck; mkdir -p $L/logs
C=$(wslpath -w $L/Dymola/regression_cases_openipsl_dymola.yaml)
"$PY" -u "$H" --config "$C" --store --case OIPSL_Tutorial_Example_1_Example_1 > $L/logs/dymola_one.log 2>&1
```

  Expected: exit 0, and an `.npz` holding `time`, `B1.v`, `B2.v` and `G1.machine.delta`. Check `regression_testing.py --help` in that environment first; if pyfunnel is older than 2.1.2, stop and report it.
- [ ] **Step 2: Check DAE mode takes effect** on `OIPSL_DAEMode_SMIB_Examples_Example_1_Network1`: the log must not say "Undeclared variable". If it does, record it and ask before running these 12 as ODEs.
- [ ] **Step 3: Run the full list** with `--store --error-log` into `logs/`, in the background, output to a file and not piped. If it is stopped, end only the Dymola process it started.
- [ ] **Step 4: Account for all 74:** stored, failed, timed out or SKIPPED. For a MISSING variable, correct the name in `case_overrides.yaml`, note the documentation error for upstream, regenerate and rerun that case.
- [ ] **Step 5: Commit** `ReferenceResults/`: `Store Dymola overview references for the examples`. If it exceeds 50 MB, ask first.

### Task 4: Impact run

- [ ] **Step 1: Create the workspace.** Confirm `openipsl-xtool` does not exist (`create` replaces a workspace of that name). Then, in ModCheck's script folder: `~/.venvs/modcheck/bin/python impact_ci_workspace.py create openipsl-xtool ~/GitHub/OpenIPSL/OpenIPSL`. Expected: "wrapped library OpenIPSL", dependencies `Modelica 4.0.0` and `Complex 4.0.0`. If Impact cannot resolve `Complex` as a project of its own, report it: that is the first compatibility finding.
- [ ] **Step 2: Check one case**, `OIPSL_Tutorial_Example_1_Example_1`, with `--rtol-factor 1`. Expected: it runs to t = 10 s and is compared on three variables. PASS is not required.
- [ ] **Step 3: Run the full list** with `--rtol-factor 1 --error-log logs/impact_errors.log --summary-json logs/impact_summary.json`, in the background. Cases without a reference must still be compiled and run; if the harness skips them, run them through the Impact MCP tools with `final_time` given explicitly.
- [ ] **Step 4: Account for all 74**, as in Task 3. Commit nothing but corrected case lists.

### Task 5: The overview

**Files:** create `OVERVIEW.md`.

- [ ] **Step 1: Write one row per case:** case, Dymola outcome, Impact outcome, worst variable, worst deviation, class. The classes:

| Class | Meaning |
|---|---|
| agrees | every variable inside the 1 % band |
| differs from t = 0 | initialization differs |
| differs at events | matches except around fault or switching instants |
| differs later | matches at first, then drifts |
| Impact compile / init / run failure | with the first error line |
| no Dymola reference | failed, timed out or refused, with Dymola's words |
| expected | `Network_Expanded_Noise`, if the noise realizations differ |

- [ ] **Step 2: Group the causes.** Above the table: the counts per class, then each shared cause with its error text, the source file and line, and the cases it affects. Order by number of cases affected.
- [ ] **Step 3: Check it.** 74 rows; the counts add up to 74; every FAIL in `impact_summary.json` is a row that does not say "agrees".
- [ ] **Step 4: Commit:** `Add Dymola against Impact overview of the examples`. Report to the owner and stop. Round 2 is planned from this document. Keep `openipsl-xtool` for it.
