# Library Tests in Dymola, OpenModelica and Impact: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Run the 231 runnable models of `OpenIPSL.Tests` in Dymola, OpenModelica and Modelon Impact, and explain every difference.

**Architecture:** The generator and the comparison of the examples get a second suite, `tests`. Dymola stores the references; the other two tools are compared with them. No model changes in this round: causes and proposed fixes are listed, and fixes follow as in round 2.

**Tech Stack:** Python 3 (unittest, PyYAML, NumPy), ModCheck (branch `external-references` for OpenModelica on Windows), Dymola 2027x, OpenModelica 1.27.1, modelon-impact-client.

**Spec:** docs/superpowers/specs/2026-12-23-openipsl-impact-design.md, item 4 of the order of work. Its count of 229 is now 231, and OpenModelica is new.

## What is there

| Group | Tests | | Group | Tests |
|---|---|---|---|---|
| Controls | 89 | | Branches | 5 |
| GFCs | 49 | | Solar, Wind | 4 each |
| Machines | 27 | | ThreePhase | 3 |
| Renewable | 20 | | Buses, NonElectrical | 2 each |
| Sources | 9 | | Banks, Events | 1 each |
| Loads | 8 | | FACTS | 7 |

- **142 state no solver tolerance.** Dymola then uses 1e-4, which caused 16 false differences in the examples.
- **Only 15 list variables of interest.** The others need a rule that chooses what to compare.
- **12 call a compiled library** (IEEE/CIGRE controllers), shipped for Windows and Linux. They use `sample()`, not clocks. Not yet tried in Impact.
- **10 ask for explicit Euler at 1e-5 s** (8 of these 12 and 2 network tests). ModCheck does not pass Dymola the annotated step, and OpenModelica's Euler step is the output interval, so these cannot run as annotated today.
- **15 use models that the PSS/E unit tests already cover.** The others have no check outside Modelica: agreement of the tools is not verification.

## Global Constraints

- Change no `.mo` file in this round. Note every error found in `FINDINGS.md` (from M31 on), small documentation errors too.
- Solver tolerance: 1e-6, or the annotated one where it is tighter. Dymola's references at a tenth of that. The report lists the annotated value.
- Comparison band 1 % of the range, by `compare_overview.py`. No tolerance is widened to turn a case green.
- At most 5000 output intervals. Missing `Interval`: 500.
- Limit 20 minutes per case. A case that Dymola fails or does not finish is skipped, and tried again if the documentation gives settings.
- Impact does not support clocks: skip such cases with that reason.
- Impact workspaces `openipsl-xtool` and `openipsl-fix` only; one job at a time; no automatic resubmission; stop on an authentication error; never print an API key.
- OpenModelica: default tearing. `--tearingMethod=minimalTearing` only where the model asks for it, or where the default stops at initialization; record each case (M30: it can give a wrong solution without a message).
- ModCheck files stay in the fork. Nothing from the private unit-test repositories goes into it.
- Commit by path on `dev/Impact`. Push only when asked.

## Review Focus

- `experiment(` in a documentation text (`GFM/package.mo`): no case, and never read instead of the real annotation (Task 1).
- A chosen variable that is constant in Dymola: agrees trivially and hides a dead model. Reported as constant (Task 2).
- A tool that reports success but stays at a solution with zero voltage, or on another branch (M10, M28): a class of its own (Task 5).
- A run that stops early or has a NaN: never "agrees" (Task 5).
- Three-phase waveforms at 60 Hz on a 5000-point grid: aliased, so P, Q and RMS values are compared instead (Task 2).

## Files

All in `OpenIPSL/Resources/ModCheck/`.

| File | Purpose |
|---|---|
| `make_case_lists.py`, `compare_overview.py` | get the suite `tests`; output for the examples must not change |
| `select_variables.py` | new: chooses the variables from a complete Dymola result |
| `tests_variables.yaml` | new, generated: variables per test |
| `tests_overrides.yaml` | new: hand-made exceptions, each with its reason |
| `{Dymola,Impact,OpenModelica}/regression_cases_openipsl_tests_<tool>.yaml` | generated case lists |
| `ReferenceResultsTests/` | Dymola references |
| `OVERVIEW_TESTS.md` | the result of this round |

---

### Task 1: Case lists for the tests

**Files:** modify `make_case_lists.py`, `test_make_case_lists.py`; create `tests_overrides.yaml`.

**Interfaces, produced:**
- `model_sources(library_root: Path, package: str)`, `package` being `"Examples"` or `"Tests"`; replaces `example_sources`
- `build_cases(library_root: Path, overrides: dict, suite: str = "examples", variables: dict | None = None) -> list[dict]`
- `case_list(cases: list[dict], tool: str, suite: str = "examples") -> dict`, `tool` also `"openmodelica"`
- override keys `skip_impact`, `skip_openmodelica`, `skip_dymola` (text: the reason), `openmodelica_options` (list)

- [ ] **Step 1: Write the failing tests**

```python
def test_all_runnable_tests(self):
    names = [n for n, _ in model_sources(LIBRARY, "Tests")]
    self.assertEqual(len(names), 231)
    self.assertNotIn("OpenIPSL.Tests.Controls.IEEE_CIGRE.GFM.package", names)

def test_annotation_not_read_from_documentation(self):
    text = 'model A annotation (Documentation(info="use experiment(StopTime=3)"), experiment(StopTime=7)); end A;'
    self.assertEqual(parse_experiment(text)["final_time"], 7)

def test_tolerance_of_the_tests(self):
    rtol = {c["model"]: c["rtol"] for c in build_cases(LIBRARY, {}, "tests")}
    self.assertEqual(rtol["OpenIPSL.Tests.Machines.PSSE.GENROU"], 1e-6)   # none annotated
    self.assertLessEqual(max(rtol.values()), 1e-6)                        # 1e-5 and 1e-4 are tightened

def test_openmodelica_options(self):
    # case_list(..., "openmodelica", "tests"): solver dassl; no compiler_options on Machines.PSSE.GENROU;
    # ["--tearingMethod=minimalTearing"] where tests_overrides.yaml gives openmodelica_options
```

- [ ] **Step 2:** `python -m unittest` in the folder. Expected: the new tests fail, the old ones pass.
- [ ] **Step 3: Implement.** Blank out string literals before the search for `experiment(`. Case names `OIPSLT_<path with _>`. `python make_case_lists.py` writes both suites.
- [ ] **Step 4:** `python -m unittest && git diff --exit-code -- '*/regression_cases_openipsl_dymola.yaml' '*/regression_cases_openipsl_impact.yaml'`. Expected: OK, and no change to the lists of the examples.
- [ ] **Step 5: Commit.**

### Task 2: Choose the variables

**Files:** create `select_variables.py`, `test_select_variables.py`, `tests_variables.yaml`.

**Interfaces, produced:** `select(result: dict[str, np.ndarray], source: str) -> list[str]`. The file maps each model to its list, which Task 1's `variables` takes.

The rule, first match first, at most 12 per test:
1. names in `<code>` in the model's documentation that exist in the result;
2. `v` and `angle` of the buses at the top level;
3. outputs of the components that the test itself declares (not those of its base class), one level deep;
4. other varying variables one level deep, if there are fewer than three so far.

Constants are left out unless the documentation names them. For the ten 1e-5 s tests: P, Q, frequency and terminal voltage, no phase quantities.

- [ ] **Step 1: Write the failing tests:** a documented name comes first; a constant is left out; a documented constant stays; 40 candidates give 12; a result with constants only gives a non-empty list marked `# constant`.
- [ ] **Step 2:** Run them. Expected: FAIL, no module `select_variables`.
- [ ] **Step 3: Implement**, and run every test once in Dymola with all variables stored (scratch folder, not committed). Write `tests_variables.yaml`.
- [ ] **Step 4: Check by hand** one test of each group: the component under test is represented. Correct through `variables` in `tests_overrides.yaml`. Expected: no test without a variable, except those that Dymola cannot run, listed with its message.
- [ ] **Step 5: Commit.**

### Task 3: Pilot in the three tools

Ten tests: `Machines.PSSE.GENROU`, `Machines.PSAT.Order4test2`, `Controls.PSSE.ES.EXST1` (asks OpenModelica for `--daeMode`), `Controls.PSSE.ES.ESURRY` (known not to compile in Impact, M17), `Controls.PSSE.UEL.MNLEX2` (Rkfix2), `FACTS.PSAT.tcsc_alpha_4bus` (asks for minimalTearing), `Renewable.PSSE.PVPlantSolarIrradiance` (86400 s), `ThreePhase.IEEE13`, `Controls.IEEE_CIGRE.SCRX9.SCRX9` (compiled library, 5 ms), `Controls.IEEE_CIGRE.GFM.GFL_Fault` (compiled library, 1e-5 s).

- [ ] **Step 1:** Run them in each tool. Expected: a result or a reason for each of the 30 runs.
- [ ] **Step 2: Compiled library in Impact.** If `SCRX9` does not run, record Impact's message and set `skip_impact` for the 12 tests. No workaround in this round.
- [x] **Step 3: The 1e-5 s tests.** *Changed on 2026-12-24 at the owner's request:* ModCheck has a `fixed_step:` setting now, so all ten run with explicit Euler at the annotated step in the three tools.
- [ ] **Step 4: The Rkfix2 tests** (WSIEG1, MNLEX2 and its two variants, EXBAS). Run Dassl and the annotated method in Dymola. Use Dassl for the reference; a difference above 1 % is a finding. *Result:* within 0.02 % at the annotated step, except the hidden state of `SimpleLagLim` (M39).
- [ ] **Step 5: Commit** the overrides with their reasons.

### Task 4: Full runs

- [ ] **Step 1: Dymola**, storing `ReferenceResultsTests/` at a tenth of the tolerance, then once at the tolerance itself. Expected: a reference or a listed failure for all 231. A test where the two Dymola runs differ by more than 1 % is sensitive to the tolerance, and marked so.
- [ ] **Step 2: OpenModelica** on Windows. Repeat with minimalTearing only what stops at initialization.
- [ ] **Step 3: Impact**, compile everything once with FMU caching off, then simulate.
- [ ] **Step 4:** Compare file dates and library commit of all results. Expected: one commit for the three tools. Commit the references and case lists.

Expected time, from the 186 unit tests (12, 17 and 38 minutes): about 15 minutes each for the two Dymola runs, 20 for OpenModelica, 50 for Impact without its queue, plus the slow cases.

### Task 5: Compare and classify

**Files:** modify `compare_overview.py`, `test_compare_overview.py`; create `OVERVIEW_TESTS.md`.

**Interfaces, produced:** `python compare_overview.py --suite tests [--csv FILE]`: one row per test with the outcome and the worst deviation of each tool.

- [ ] **Step 1: Write the failing tests:** `--suite tests` reads the new lists; a run that ends early, a NaN and a missing variable are not "agrees"; a bus voltage below 0.01 pu to the end in one tool only gives "zero voltage"; the CSV of the examples stays identical.
- [ ] **Step 2:** Run (FAIL), implement, run (PASS), commit.
- [ ] **Step 3: Two against one.** For each difference note which two tools agree. That shows where to look first; it does not prove which is right.
- [ ] **Step 4: Triage**, in this order: compilation, initialization, trajectory. Repeat a trajectory difference at 1e-8 in the tools concerned before looking at the model. Subagents may take one cause each.
- [ ] **Step 5:** Write the causes to `FINDINGS.md`, each with a proposed fix or "no change planned". One line for a cause shared by several tests.
- [ ] **Step 6:** Write `OVERVIEW_TESTS.md`: result per tool, classes, causes, what was skipped and why, all tests in a table. State at the top that agreement is not verification, and how many tests use a model that PSS/E or PSAT checks. Commit.

### Task 6: Review and hand-over

- [ ] **Step 1:** Independent review of scripts, overview and findings by a fresh subagent. Correct what it confirms.
- [ ] **Step 2:** Report, with a proposed list of fixes for the next round, those for upstream marked. A fix goes upstream if the model then runs in the tools concerned and Dymola.

Known before the start: ESURRY (M17) and `PVBus_SMIBPSAT` (M29) fail in Impact. The stated tolerances for the 142 tests would be an upstream pull request like PR 520, once that one is accepted.
