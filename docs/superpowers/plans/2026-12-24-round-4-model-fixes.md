# Round 4: Fixes for the Library Tests: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Correct the model errors behind M31 to M41, M48 and M52, so that the tests test what they claim and run alike in Dymola, OpenModelica and Impact.

**Architecture:** One branch per subject from `upstream/master`, measured in the three tools, then merged into `dev/Impact`. The DLL fix builds on the open upstream PR 523. References of tests whose behaviour changes on purpose are stored again at the end, once.

**Tech Stack:** Modelica (MSL 4.0.0), ModCheck, Dymola 2027x and OpenModelica 1.27.1 on Windows, Modelon Impact, PyFMI 2.24.0 (`~/miniforge3/envs/modcheck-pyfmi`).

**Spec:** `docs/superpowers/specs/2026-12-23-openipsl-impact-design.md`; M numbers refer to `OpenIPSL/Resources/ModCheck/FINDINGS.md`.

## Global Constraints

- **Ask before any push, pull request or comment on GitHub.** The plan ends with drafts in `docs/superpowers/upstream/`.
- Upstream branches start from `upstream/master` in `~/GitHub/wt/OpenIPSL-fixes`. ModCheck files and these documents stay in the fork. Upstream titles follow the repository's convention (`fix: ...`).
- Before each task, look at the open upstream PRs again: the maintainer works on the same models.
- A fix must run in Dymola, OpenModelica and Impact. It may change Dymola's results if the old behaviour is likely wrong; the commit message says by how much and why. PSS/E or PSAT is the final check, and nothing here may be called verified.
- No tolerance is widened to turn a case green. Band: 1 % of range.
- Impact: workspaces `openipsl-xtool` and `openipsl-fix` only, one job at a time, no automatic resubmission, stop on an authentication error.
- 20 minutes per case at most.
- Nothing from the private test repositories goes into the fork or upstream.
- Commit by path, with the session's attribution lines.

## Review Focus

- Two DLL instances in one model, and a restart from `x_start`: each keeps its own states (Task 1).
- `WSIEG1` with `db2=0`, the default: the gate signal passes unchanged (Task 2).
- `PVModule` with `use_input_E=true`: still has as many equations as unknowns (Task 4).
- ULTC with a voltage below the band for good: the tap stops at `m_max` and does not pass it (Task 5).
- A motor with `S_b` other than 100 MVA: starts from its power flow (Task 6).

---

### Task 1: DLL models step once per sample (M34)

**Branch:** `fix/cigre-repeatable-step` from `upstream/pr523` (needs its `getStates` and `setStates`).

**Files:**
- Create: `stepFrom.mo` in `Electrical/Controls/IEEE_CIGRE/GFM/Functions/`, and `setStates.mo`, `getStates.mo`, `stepFrom.mo` as needed in `SCRX9/Functions/`; `package.order` of both
- Modify: `GFM/GFM_GFL_IBR.mo`, `SCRX9/SCRX9.mo`
- Modify: `Resources/utils/tb958mo/tb958mo.py`, then regenerate `Tests/Controls/IEEE_CIGRE/Generated`

**Interfaces:** `impure function stepFrom(Instance dll, Time t, Real u[:], Integer ny, Real xStart[:]) -> (Real y[ny], Integer status, Real x[size(xStart, 1)])`: `setStates`, `step`, `getStates`, in one algorithm. In the models: `(out, status, x) = Functions.stepFrom(dll, time, u, 12, pre(x))`. The states become discrete variables of the Modelica model, so a tool may evaluate the sample as often as it likes. No library has to be rebuilt.

- [ ] **Step 1: Record the failing case.** Baseline is the local PyFMI run of the eight `GFM_GFL_IBR` tests: 136 % to 345 % from the reference. Also count the DLL calls per sample in one of these runs, which shows whether M34's cause holds for them.
- [ ] **Step 2: Prototype in `GFM_GFL_IBR` only,** compile `GFL_FrequencyStep` in `openipsl-fix`, run it in PyFMI with explicit Euler at 1e-5 s. Expected: within 1 % of the Dymola reference. **If it is not, stop this task,** write down what the call count shows, and go on with Task 2.
- [ ] **Step 3: The rest:** `SCRX9`, the generator `tb958mo.py` and the generated packages (`--check` passes).
- [ ] **Step 4: Run** the 11 tests of M34 and the two restart tests of PR 523 in the three tools. Expected: Impact within 1 %; Dymola and OpenModelica unchanged within 1e-6 of the range. Report the change in CPU time.
- [ ] **Step 5: Commit.** The draft offers this to the maintainer as an addition to PR 523, or a PR after it.

### Task 2: Deadband2 (M33)

**Branch:** `fix/deadband2`. **Files:** `NonElectrical/Nonlinear/Deadband2.mo`; create `Tests/NonElectrical/Nonlinear/Deadband2.mo` and its `package.order` entry.

- [ ] **Step 1: Measure** in `Tests.Controls.PSSE.TG.WSIEG1` how far the gate signal `Gov_Integrator.y` moves from its start against `db2=0.01`. Correct M33 if it stays inside.
- [ ] **Step 2: Test model,** with a sine of amplitude 1 into three blocks: `db=0` (output equals input), `db=0.2` (amplitude 0.8, output held for 0.4 of input travel after each reversal), `db=2` (output stays at its start value). Run it on the present block. Expected: FAIL for the first two.
- [ ] **Step 3: Implement.** The present formulas describe backlash of half width `db`. With `e = u - y`: `y = u` for `db = 0` (`Evaluate=true`); otherwise `Tf*der(y) = if e > db then e - db elseif e < -db then e + db else 0`, with `parameter Time Tf=0.01`, and `y` starting at `u`. No `when`, no events that change `y`.
- [ ] **Step 4: Run** the test and `WSIEG1` in the three tools. Expected: agreement within 1 %, and Impact finishes (it stalled at 2.17 s). State `Tf` and its lag of 10 ms in the documentation.
- [ ] **Step 5: Commit.** The message says that PSS/E's kind of deadband is still to be confirmed.

### Task 3: GovHydroIEEE0 starts at its operating point (M52)

**Branch:** `fix/govhydroieee0-start`. **Files:** `Electrical/Controls/CGMES/TG/GovHydroIEEE0.mo`, `Tests/Controls/CGMES/TG/GovHydroIEEE0_Test.mo`.

The cause can be read from the source: the water column starts with state 0, so its output is `-2` times the gate, and the gate stands at its lower limit `Pmin=0.5`, which gives the -1.0 seen. The test also asks for 0.40, below that limit.

- [ ] **Step 1: Failing check:** `generator.PMECH` at the start is 0.40 within 1e-6, and the speed deviation stays below 0.02. Now: -1.0 and 0.070.
- [ ] **Step 2: Fix:** `initType=SteadyState` on `waterway`, `GovernorB` and the lead-lag's start; in the test `Pmin=0`. Leave the default `Pmin=0.5`, but note it as a question for the maintainer.
- [ ] **Step 3: Run** in the three tools. Expected: the check passes, the tools agree within 1 %, and the machine keeps synchronism. If it does not, find out why before committing.
- [ ] **Step 4: Commit.**

### Task 4: PowerFactory PV models (M36, M37)

**Branch:** `fix/powerfactory-pv-initialization`. **Files:** `Electrical/Solar/PowerFactory/General/ElmVac.mo`, `DIgSILENT/PVModule.mo`, `DIgSILENT/DCBusBar.mo`, `DIgSILENT/PV_Plant.mo`.

- [ ] **Step 1: Failing check:** `DIgSILENT_PV` and `PVD1` compile in Impact (now: structurally singular), and `Udc` starts at 664 V with 300 kW in Dymola (now 332 V, no power).
- [ ] **Step 2: Fix:** in `ElmVac` the input `v` without `fixed=true`; in `PVModule` without the initial equation `der(local_E) = 0`, whose `local_E` follows from the algebraic equation `P = Impp*Umpp`; in `DCBusBar` a parameter `U_start`, set by `PV_Plant` to the voltage at the maximum power point.
- [ ] **Step 3: Check** the balance of equations with `use_input_E=true` (a temporary model with a constant irradiance compiles in the three tools).
- [ ] **Step 4: Run** both tests in the three tools. Expected: agreement within 1 % from the start; `PVD1` unchanged in Dymola.
- [ ] **Step 5: Commit.** `DIgSILENT_PV` gets a reference again.

### Task 5: ULTC moves one step at a time (M35)

**Branch:** `fix/ultc-single-step`. **Files:** `Electrical/Branches/Generic/ULTC.mo`.

- [ ] **Step 1: Failing check** in Impact on `Tests.Branches.Generic.ULTC`: every change of `ultc.m` is 0.0125 and `m` never exceeds 1.1. Now 0.025 and 1.1125.
- [ ] **Step 2: Fix:** `when x1 > Ttap and pre(y2l0)` in place of `zeroCrossing.y`, which reacts to both directions and so also to the reset of the timer; remove the block `zeroCrossing` and `y5` if nothing else uses them.
- [ ] **Step 3: Run** in the three tools. Expected: Dymola and OpenModelica as before within 1 %, Impact agrees. Run `Tests.Branches.PSAT.ULTC_Test` too if it uses the same class.
- [ ] **Step 4: Commit.**

### Task 6: PSAT motors start from their power flow (M48)

**Branch:** `fix/psat-motor-start`. **Files:** `Electrical/Machines/PSAT/MotorTypeV.mo`, `MotorTypeI.mo`, the two `InductiveMotor*_SIMBOpenline_Test.mo`.

- [ ] **Step 1: Failing check:** at the start `v` is 1.0336 within 0.001 in both tests, in the three tools. Now 0.824 (V, all tools) and 0.895 (I, Dymola).
- [ ] **Step 2: Type V:** `/S_b` in `ir0` and `ii0`, as in types I and III. In the test `P_0` and `Q_0` 100 times larger. Compare the slip with the formula of type III.
- [ ] **Step 3: Type I:** the start slip `S0` from the formula of type III, and the same correction of the test. Correcting the values alone does not help Dymola (tested). If Dymola still picks the high-slip solution, solve the initial slip in an `initial equation` for a parameter with bounds `0` and the slip of maximum torque.
- [ ] **Step 4: Check against PSAT's source** (private; run in Octave, only the conclusion is written down) that PSAT starts on the low-slip side.
- [ ] **Step 5: Run and commit.** `InductiveMotorI` gets a reference again.

### Task 7: Test data (M31, M32, M40, M41)

**Branch:** `fix/tests-data`. **Files:** as listed.

- [ ] **Step 1: M31:** remove `Tests/GFCs/GFMs/Limiters/`; first compare both files with the versions in `REGFMA1/Components/PQLimitersAndCntrlSchemes`.
- [ ] **Step 2: M32:** `Tests/Events/TestBreaker.mo` with impedance loads. Expected: runs to 1.0 s in the three tools.
- [ ] **Step 3: M40:** `dQ1` in var: `3.2*S_b` in `AVRTypeII_OEL_Test`, `0.01*S_b` and `-0.01*S_b` in `ThreeWindingTransformer_Test`. Expected: the over-excitation limiter acts. If the system has no solution at 3.2 pu, take the largest load that does and say so.
- [ ] **Step 4: M41:** the fault in `Tests/BaseClasses/SMIB.mo` with `R = X = 1e-6`. Expected: OpenModelica clears the fault in all five `SourcesWithRealInputs` tests, and every test that extends `SMIB` changes by less than 0.1 % in Dymola.
- [ ] **Step 5: Commit,** one commit per finding.

### Task 8: Merge, references, review, report

- [ ] **Step 1: Merge** the branches into `dev/Impact`; regenerate the case lists. Expected: unit tests pass, with `skip_dymola` gone for `InductiveMotorI` and `DIgSILENT_PV`.
- [ ] **Step 2: Run all library tests** in the three tools, and the 74 examples in Dymola. Expected: nothing changes by more than 1 % except the tests named in Tasks 1 to 7.
- [ ] **Step 3: Store references** again for exactly those tests, after looking at each new curve. List old and new values in `OVERVIEW_TESTS.md`, and update the tables and `FINDINGS.md`.
- [ ] **Step 4: Run the private PSAT and PSS/E unit tests again.** Expected: as before.
- [ ] **Step 5: Independent review** by a fresh subagent: the diffs, the drafts, the claims. Correct what it confirms.
- [ ] **Step 6: Report,** and ask which branches to submit upstream.

## Not in this round

M29 and M42 (second network solution in Impact), M43, M44, M46, M47 and M49 (causes not known or tool-specific), M38 (start of the GE turbine), M39 and M50 (documented behaviour, a setting), M51 (a setting), and the six weak load tests of M40.
