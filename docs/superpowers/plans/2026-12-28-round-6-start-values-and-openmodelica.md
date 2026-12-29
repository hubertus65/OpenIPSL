# Round 6: Start Values and OpenModelica: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close the findings of round 5 that need no answer from others, search the whole library for start values of the same kind of error, and run the examples in OpenModelica for the first time.

**Architecture:** Follow-up fixes go as new commits onto our own open pull requests, because they change the same files. A new script compares every start value with the solution at t = 0 and replaces finding such errors by chance. Causes that are not known get a diagnosis with a time limit before any fix. ModCheck gets a branch of its own.

**Tech Stack:** Modelica (MSL 4.0.0), ModCheck, Dymola 2027x and OpenModelica 1.27.1 on Windows, Modelon Impact, PyFMI, pytest.

**Spec:** `docs/superpowers/specs/2026-12-23-openipsl-impact-design.md`; M and H numbers refer to `OpenIPSL/Resources/ModCheck/FINDINGS.md`.

## State on 2026-12-28

Our pull requests 519 to 521, 524, 527 to 531 and 545 to 555 are open without a review. ModCheck PR 77 is reviewed and merged. `dev/Impact` contains all of them and the maintainer's open ones. Impact agrees in 260 of 271 tests and 75 of 79 examples; the 186 unit tests pass in Dymola and Impact.

Found while writing this plan:

| Finding | What was found | How sure |
|---|---|---|
| M59 GE turbine does not start in steady state | Commit 0218cd88 (2020) divided `_Ang0` by 57.3, although it was in radians: 0.4212 became 0.00735. With 0.4212 a power flow by hand gives 1.06000 pu at 0 rad at the infinite bus, as the test says; with 0.00735 it gives -0.414 rad | calculated, not simulated |
| M58 and M71, one cause? | `lim_exc_s1` holds an integrator when the field voltage reaches a limit, but it receives the voltage already cut to that limit, so it tests for equality. OpenModelica's Q departs exactly when the fault is cleared and returns slowly, as an integrator does that was not held | likely, not tested |
| M61 `AC7B_FEX` in Impact | `EFD` of the exciter starts its iteration from `Efd0`; the solution is `VE0`, which is far from it with `K_C = 1.1` | likely, not tested |

## Global Constraints

- **Ask before any push, pull request or comment on GitHub.** This holds for ModCheck too, and for new commits on open pull requests. The plan ends with local commits and drafts.
- Look at the open upstream pull requests before each task: the maintainer works on the same models. A model that one of them changes is not fixed on a branch of ours; the result goes to the maintainer as a comment, after the owner's yes.
- A fix must run in Dymola, OpenModelica and Impact, unless a tool cannot run the model before the fix either; then say so. It may change Dymola's results if the old behaviour is likely wrong; the commit message says by how much and why.
- PSS/E or PSAT is the final check, and nothing here may be called verified.
- A change of behaviour is described in the class documentation in the same commit, with a "Last update" and a "Revisions" row.
- No tolerance is widened to turn a case green. Band: 1 % of range.
- Impact: workspaces `openipsl-xtool` and `openipsl-fix` only, one job at a time, no automatic resubmission, stop on an authentication error. Clocks: skip.
- 20 minutes per case at most; 90 minutes per diagnosis (Tasks 3 and 6).
- Nothing from the private repositories goes into the fork or upstream; only conclusions.
- Commit by path, with the session's attribution lines.

## Review Focus

- A model with a GE turbine whose `_Ang0` the user has set in radians: keeps that value (Task 1).
- A GE turbine whose field voltage stays at the limit and then gets a reference in the other direction: leaves the limit at once (Task 1).
- A bus that is meant to start away from its given voltage, such as a motor start-up: the start check lists it as expected, not as an error (Task 5).
- `PVD1` with frequency and voltage both outside their curves: trips (Task 2).
- A ModCheck case that names both `Load.v` and `load.v`: both are stored, on Windows and on Linux (Task 7).

---

### Task 1: GE turbine: start angle, limiter, pitch limit (M59, M58, M71, M65)

**Branch:** `fix/ge-turbine-start` (PR 553), one commit per finding. **Files:** `Electrical/Wind/GE/Type_3/GE_WT.mo`, `Electrical_Control/lim_exc_s1.mo`, `Electrical_Control/Electrical_Control.mo`, `Tests/Wind/GE/WT_Test.mo`.

- [ ] **Step 1: Failing check for M59.** `WT_Test` before the fault: `GE_WT_init.P` stays at 1.62 pu and `Q` at -0.3705 pu within 1 % from 0 to 9.9 s. Now P starts at 1.13 in the three tools. Expected: FAIL.
- [ ] **Step 2: Fix.** `_Ang0 = 0.421202138172605`, the value before 0218cd88. Compare every other number that this commit changed with its old value and unit; list the result in the commit message.
- [ ] **Step 3: Run Step 1 again.** Expected: PASS in the three tools. If Q still drifts, look at `KQi` and the droop reference before changing anything else.
- [ ] **Step 4: Failing check for M58.** Record `lim_exc_s11.y` and `integrator1.y` in `WT_Test` from 10.0 to 10.5 s in Dymola and OpenModelica. Expected: OpenModelica integrates while the voltage is at the limit, Dymola does not. If both agree, M58 is not the cause of M71: record that and go to Step 6.
- [ ] **Step 5: Fix.** Test the value before the limit (`integrator1.y`), not the one after it, and let the rate fall to zero over a short range as in `ULTC_VoltageControl` (PR 549), so that no equality decides. Expected: the three tools agree within 1 % in `WT_Test` and `WT_GustTest`.
- [ ] **Step 6: M65.** `assert(pimax < Modelica.Constants.pi/2, ...)` with a message that names the unit. Check: `pimax=27` stops with it; the default runs.
- [ ] **Step 7: Commit** with documentation.

### Task 2: PowerFactory PV: trip factors, small power, tests (M63, M64, M69)

**Branch:** `fix/powerfactory-pv-trip` (PR 545). **Files:** `Electrical/Solar/PowerFactory/WECC/PVD1/GenerationTripping.mo`, `DIgSILENT/PV_Plant.mo`, new tests in `Tests/Solar/PowerFactory/`.

- [ ] **Step 1: New permanent tests.** `PV_PlantZeroPower` (`P_0=0`: `Udc` stays at 200 V) and `ElmVac60Hz` (`fn=60`: the angle stays within 1e-6 rad for 10 s). Both pass on the branch; show with `upstream/master` that they fail there.
- [ ] **Step 2: Failing check for M63.** `GenerationTripping` alone, with an input that falls from 1 to just above `Lv0` faster than `Tfilter`. Record the smallest `TrpLow`. Expected: below 0. If it never is, close M63 as not possible and skip Step 3.
- [ ] **Step 3: Fix.** Both outputs at least 0. Expected: `PVD1` unchanged.
- [ ] **Step 4: M64.** One sentence in the documentation of `PV_Plant`: below which power the start is not steady, measured with `P_0` at 0.1 %, 0.2 % and 0.5 % of `M_b`.
- [ ] **Step 5: Run** the PowerFactory tests in the three tools and commit.

### Task 3: `AC7B_FEX` in Impact (M61)

**No branch:** the maintainer's PRs 514 and 525 change this model. Time limit 90 minutes. **Files:** none; the FMU goes to `logs/`.

- [ ] **Step 1: Test the likely cause.** In a copy, start `EFD` from the value of `VE0` that Dymola finds. Expected: Impact starts and agrees with Dymola within 1 %.
- [ ] **Step 2: Find a start value that is known before the initialization** and works for `AC7B`, `AC7B_FEX`, `CTG2` and `STG2` in Impact. PR 514 rules out `VE0` itself, because Wolfram System Modeler refuses it.
- [ ] **Step 3: Draft a comment for PR 525** with the cause, the value and the results. If Step 1 fails, note what was excluded and stop.

### Task 4: Bus frequency and PSAT wind test (M62, M69, M66)

**Branches:** `fix/bus-frequency-jump` (PR 550), `fix/psat-wind-test` (PR 551). **Files:** `Electrical/Controls/PSSE/Relays/BaseClasses/BusFrequency.mo`, a new test `Tests/Controls/PSSE/Relays/TestBusFrequencyTwoSteps.mo`, `Tests/Wind/PSAT/WT_Test.mo`.

- [ ] **Step 1: New permanent test** with angle steps of 0.3 and 0.0056 rad in one event: `f` returns to 60 Hz within 1e-4 Hz. Passes on the branch, fails on `upstream/master`.
- [ ] **Step 2: Measure M62:** a bus whose angle turns at 5, 7, 9 and 12 Hz. Expected: right up to `dthJump/(2*pi*Tj)` = 7.96 Hz, too small above.
- [ ] **Step 3: Documentation** of that limit and of the way to raise it (`dthJump`, `Tj`). No change of the model: relays act long before 8 Hz.
- [ ] **Step 4: M66.** The base voltage of the network in `WT_Test` instead of 1 V. Expected: results identical.
- [ ] **Step 5: Run** in the three tools and commit on both branches.

### Task 5: Search for start values that do not fit

M45, M46, M48, M52 and M59 have one thing in common: the start values given in the model do not belong to the solution at t = 0, and all three tools agree on the result. Nothing reports this now.

**Files:** create `OpenIPSL/Resources/ModCheck/check_start_values.py` and `test_check_start_values.py` on `dev/Impact`; result in `START_VALUES.md` beside `OVERVIEW_TESTS.md`.

**Interfaces:** `start_mismatches(params: dict[str, float], start: dict[str, float], s_b: float) -> list[Row]`, where `Row` has `component`, `quantity` (`v`, `angle`, `P`, `Q`), `given`, `found`. It pairs `x.v_0` with `x.v`, `x.angle_0` with `x.angle`, and `x.P_0`, `x.Q_0` with `x.P`, `x.Q`, each in the unit of the parameter.

- [ ] **Step 1: Failing tests** with small dictionaries: a bus that fits gives no row; an angle wrong by 57.3 gives one; angles that differ by a full turn give none; `P_0` in W against `P` in per unit fits; default values that nobody set (`v_0=1`, `angle_0=0`) are marked `default`, not as an error.
- [ ] **Step 2: Implement.** Bands: 1e-3 pu, 1e-3 rad, 1e-3 of `S_b`.
- [ ] **Step 3: Run** all 271 tests and 79 examples in Dymola to 1 ms with all variables stored. Check the script on known cases: it must find M59 on `upstream/master` and must not find it after Task 1.
- [ ] **Step 4: Sort** the rows: default value, intended (start-ups, open lines), rounding of the power flow, error. For every error look at the commits of the SI change of 2020 (`git log -S`). Add each as a finding.
- [ ] **Step 5: Fix** what is a wrong number in a test or example, on one new branch `fix/start-values` from `upstream/master`. Anything that needs a change in a model becomes a finding for the next round.

### Task 6: The examples in OpenModelica (M68, M70)

**Files:** `make_case_lists.py`, `OpenModelica/regression_cases_openipsl_openmodelica.yaml` (new), `OVERVIEW.md`.

- [ ] **Step 1: Extend** `case_list(cases, "openmodelica")` to the examples, test first in `test_make_case_lists.py`. Expected: 79 examples, the clocked ones and those over 20 minutes disabled with a reason.
- [ ] **Step 2: Run** with the default tearing, then the failures with `--tearingMethod=minimalTearing`. Compare with the stored references.
- [ ] **Step 3: Diagnose** `Network_Expanded_Noise` and `Nordic44_Base_Case`, 90 minutes together: which equation fails (`-lv LOG_NLS`), and whether `Network_Expanded` without noise starts.
- [ ] **Step 4: Record** the cause per class in `OVERVIEW.md`, as for the tests. A fix only if it is a start value or a wrong number; settings go into the case list.

### Task 7: ModCheck: letter case, unrequested names (H7, H8)

**Branch:** `exact-variable-names` from `main`, which has PR 77. **Files:** `backends/fmi.py`, `backends/impact.py`, `regression_testing.py`, `case_errors_acceptance.py`, `Documentation.md`.

- [ ] **Step 1: Failing tests.** With `os.path.normcase` replaced by `str.lower`, as on Windows: `expand_globs(["LOAD.v"], ["LOAD.v", "load.v"])` gives `LOAD.v` alone, and `_excluded("load.v", ["LOAD.*"])` is false. For the steady-state, optimization and `compact` paths: a result with `a[11].b` and `a_11_.b` keeps the first only.
- [ ] **Step 2: Fix.** `fnmatch.fnmatchcase` for every variable name (`fmi.py:210`, `regression_testing.py:1131, 2331, 2360, 2362`); not for file names. `requested_only()` wherever `server_filter()` is used.
- [ ] **Step 3: Correct the comment** in `expand_globs`, which says that Impact takes `channel[1]` literally, after one request to the server with each form.
- [ ] **Step 4: Run** all acceptance scripts of `ci.yml` and ruff. Expected: exit 0. Store `TCSC_Test` and `PVBus_SMIBPSAT` again: no more `tCSC.B` and `load.v`.
- [ ] **Step 5: Remove the `?11?` rewriting** in `make_case_lists.py` on `dev/Impact`: ModCheck's `main` now takes `a[11].b` as written. Change `test_array_elements_in_impact` first. Expected: `GFL_SteadyStart`, `PNNL_Fault01s` and `LinearVsNonlinearDeadband` give the same results in Impact.

### Task 8: Merge, run, review, report

- [ ] **Step 1: Merge** the branches into `dev/Impact`.
- [ ] **Step 2: Run** all tests in the three tools, the examples in Dymola, the affected ones in Impact, and the 186 unit tests in Dymola and Impact. Expected: changes above 1 % only in tests named above.
- [ ] **Step 3: Store references** for exactly those tests, after looking at each curve. Update `OVERVIEW_TESTS.md`, `OVERVIEW.md` and `FINDINGS.md`.
- [ ] **Step 4: Drafts:** new text for the pull requests 545, 550, 551 and 553, a pull request for `fix/start-values`, the comment for PR 525, the ModCheck pull request.
- [ ] **Step 5: Independent review** by a fresh subagent; one pass of corrections, each with a test that failed before.
- [ ] **Step 6: Report,** and ask what to push and submit.

## Not in this round

**Waits for an answer from others:** the deadband of `WSIEG1` (M33), the default `Pmin` of `GovHydroIEEE0` (M52), the default `V_IMIN=0` of `EXST1` (M20).

**Waits for an upstream merge:** `fix/cigre-repeatable-step` (PR 523), `docs/examples-corrections` (PR 520), the second `Efd0` in `AC7B` (M22, PR 514), a stated tolerance for the 147 tests without one, and the six weak load tests (M40): both follow the pattern of PR 520.

**No fix proposed:** M1 (version number), M7 (clocks), M24 (Nordic 44 is slow in Impact because of its solver), M29, M30, M39, M50 (known properties or settings), M56 (stated in the documentation with PR 529).

## Questions for the owner

1. The follow-up commits go onto our open pull requests 545, 550, 551 and 553, which nobody has reviewed yet. Recommended, because separate pull requests would conflict with them.
2. M60, `Cdc = 1e-6` F in `IEEEMicrogrid`: may an issue be drafted that asks the author for the intended value? Recommended.
3. Execution: natively, with subagents only for the diagnoses in Tasks 3 and 6 and for the final review. Recommended, as in round 5: the tasks share one Impact queue and one Dymola.
