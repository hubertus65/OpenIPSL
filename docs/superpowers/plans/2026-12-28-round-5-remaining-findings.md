# Round 5: Remaining Findings: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close the findings that nobody has fixed yet and that need no answer from others, and find out which ones the maintainer's open pull requests already cure.

**Architecture:** First merge the maintainer's open pull requests into a local trial branch and run the affected tests again: this shortens the list. Then one branch per subject, as in round 4. Causes that are not known get a diagnosis with a time limit before any fix. ModCheck gets one branch of its own.

**Tech Stack:** Modelica (MSL 4.0.0), ModCheck, Dymola 2027x and OpenModelica 1.27.1 on Windows, Modelon Impact, PyFMI 2.24.0 (`~/miniforge3/envs/modcheck-pyfmi`).

**Spec:** `docs/superpowers/specs/2026-12-23-openipsl-impact-design.md`; M and H numbers refer to `OpenIPSL/Resources/ModCheck/FINDINGS.md`.

## State on 2026-12-28

Our pull requests 519, 520, 521, 524 and 527 to 531 are open without a review. ModCheck PR 72 is merged. The maintainer has opened pull requests that cover some of our findings:

| Finding | Upstream PR | What is left for us |
|---|---|---|
| M10, M15 zero voltage in AKD and `Two_Areas_PSSE_AVR` | 510 | run again, remove `skip_impact` |
| M42 zero voltage in the `REGFMA1` and current source tests | 510, perhaps | test: `Tests.BaseClasses.SMIB` uses the load that 510 rewrites |
| M17 `ESURRY` | 539 | run again |
| M21 `FEX` | 525 | run again |
| M47 `WT4E1` | 538 | run again |
| M47 `PSS2A` in OpenModelica | 534, perhaps | run again |
| M43 `REECA1` stops in the voltage dip | 504, perhaps | run again |
| M9 `IEEEMicrogrid` | 504, 532, perhaps | count the steps again |
| M31 folder `Limiters` | 537 | nothing: 537 and our 528 delete the same files and merge cleanly |

All of them merge into `dev/Impact` one after the other without a conflict, except 533, which conflicts in one `package.order`.

## Global Constraints

- **Ask before any push, pull request or comment on GitHub.** This holds for ModCheck too. The plan ends with drafts.
- Upstream branches start from `upstream/master`, or from our own open branch where the same file is changed there. ModCheck files and these documents stay in the fork. Upstream titles follow the repository's convention (`fix: ...`).
- Before each task, look at the open upstream PRs again: the maintainer works on the same models.
- A fix must run in Dymola, OpenModelica and Impact. It may change Dymola's results if the old behaviour is likely wrong; the commit message says by how much and why. PSS/E or PSAT is the final check, and nothing here may be called verified.
- **A change of behaviour is described in the class documentation in the same commit,** with a "Last update" and a "Revisions" row.
- No tolerance is widened to turn a case green. Band: 1 % of range.
- Impact: workspaces `openipsl-xtool` and `openipsl-fix` only, one job at a time, no automatic resubmission, stop on an authentication error. Clocks are not supported: skip.
- 20 minutes per case at most.
- Nothing from the private repositories (unit tests, PSAT source) goes into the fork or upstream; only conclusions.
- Commit by path, with the session's attribution lines.

## Review Focus

- A plant at 60 Hz with `ElmVac`: the source angle stands still at nominal frequency (Task 2).
- `PV_Plant` with `P_0=0`: starts, without a division by zero (Task 2).
- `ULTC_VoltageControl` whose voltage comes back after a long time at the limit: the tap leaves the limit at once (Task 4).
- `BusFrequency` with two angle jumps in quick succession, and with a jump just above the threshold (Task 5).
- A ModCheck batch in which one case has no reference: the other cases still run, and the batch is not reported as passed (Task 9).

---

### Task 1: What the maintainer's pull requests cure

**Branch:** `trial/upstream-open-prs`, local, from `dev/Impact`. **Files:** no model is edited; `FINDINGS.md` and `case_overrides.yaml` on `dev/Impact`.

- [ ] **Step 1: Merge** 510, 465, 500, 504, 512, 516, 518, 522, 525, 526, 532 to 539, 541 and 542, and new commits of 514, 515, 517 and 523 if there are any. Resolve 533 by keeping both lists of names in `Tests/Controls/PSSE/ES/package.order`. Expected: the library loads in Dymola and OpenModelica.
- [ ] **Step 2: Run in Impact** the 14 tests without a result, the 10 that differ, `AKD`, `Two_Areas_PSSE_AVR`, `CTG2` and `IEEEMicrogrid`. Run in OpenModelica `ESURRY`, `PSS2A` and `WT4E1`.
- [ ] **Step 3: Separate the effect of 510** for the tests of M42: if they are cured, repeat one of them with 510 alone, so that the finding names the right pull request.
- [ ] **Step 4: Run all 232 tests and the 74 examples in Dymola** against the stored references. Expected: changes only where a pull request says so. List any other change: that is feedback for the maintainer.
- [ ] **Step 5: Update** M9, M10, M15, M17, M21, M31, M42, M43 and M47 in `FINDINGS.md` with what was measured, and commit. Drop from Tasks 7 and 8 what is cured.

### Task 2: PowerFactory PV: trip, 60 Hz, zero power (M54, M53, M57)

**Branch:** `fix/powerfactory-pv-trip`, from `fix/powerfactory-pv-initialization` (PR 530 changes the same files); submit after 530. **Files:** `Electrical/Solar/PowerFactory/WECC/PVD1/Controller.mo`, `General/ElmVac.mo`, `DIgSILENT/PV_Plant.mo`, `DIgSILENT/DCBusBar.mo`.

- [ ] **Step 1: Failing checks.** `Tests.Solar.PowerFactory.PVD1`: the power falls at 1.014 s (now 1.10 s in Dymola and OpenModelica). A temporary model with `ElmVac` at `fn=60`, `f0=1`: `phiu` stays at `angle_0` within 1e-6 rad for 10 s (now it drifts by -75 rad/s). `DIgSILENT_PV` with `P_0=0` starts.
- [ ] **Step 2: Fix.** `greaterThreshold(threshold=1e-6)`; `der(phiu) = 2*C.pi*fn*(f0 - 1)`, after a look at every user of `ElmVac` to confirm that `f0` is in per unit; a start voltage at zero power that is the open-circuit voltage of the array, not 0.
- [ ] **Step 3: Run** both PowerFactory tests in the three tools. Expected: agreement within 1 %, `DIgSILENT_PV` unchanged. `PVD1` gets a reference.
- [ ] **Step 4: Commit,** one commit per finding, with documentation.

### Task 3: Small corrections (M25, M27, M51)

Three branches from `upstream/master`.

- [ ] **Step 1: `fix/opencps-noise-conjugate`** (M25, upstream issue #459): `P = pin.vr*pin.ir + pin.vi*pin.ii` in `Examples/OpenCPS/NoiseInjections/BaseClass.mo`. Check: at the pin, the power calculated from voltage and current equals `noise_gen.y` within 1e-9. It does not now. State how much `Network_Expanded_Noise` changes.
- [ ] **Step 2: `fix/self-connections`** (M27): nine `connect(x, x)`, not four as noted: four in `Examples/N44/Base_Case/Generators`, five in `Electrical/Controls/IEEE_CIGRE/GFM/Components` (`EMTPTransformerZeroSeq`, `EMTPTransformer`, `SmoothShortFault`, `EMTPGrid`, `ShortFault`). For each, look at the diagram first: if a different connection was meant, correct it, otherwise remove the line. Expected after a removal: identical results in Dymola, and no warning in Impact.
- [ ] **Step 3: `fix/ggov1-test-interval`** (M51): `Interval=0.005` in `GGOV1Diesel`, `GGOV1LoadLimit` and `GGOV1DULoadLimit`, whose lag `Teng` is 0.01 s. Expected: OpenModelica within 1 % (now 1.4 % to 1.5 %). If not, try 0.002; if that fails too, the assumed cause is wrong: leave the tests alone and correct M51.
- [ ] **Step 4: Commit** each.

### Task 4: ULTC_VoltageControl at its limits (M16)

**Branch:** `fix/ultc-voltage-control-limits`. **Files:** `Electrical/Branches/PSAT/ULTC_VoltageControl.mo`; create `Tests/Branches/PSAT/ULTC_VoltageControlLimits.mo` and its `package.order` entry.

- [ ] **Step 1: Test model.** The voltage of the controlled side is raised until `m` passes `m_max`, held for 20 s, then lowered. Expected values: `m` never leaves `m_min` to `m_max` by more than 1e-4, and starts to move back within 0.1 s after the rate changes sign.
- [ ] **Step 2: Run it on the present model** in the three tools. Expected by reading: chattering, a stop, or a tap beyond the limit, because the condition tests `der(m)`, which the branch sets to zero. If it passes in all three, correct M16 and stop this task.
- [ ] **Step 3: Fix** with the limit the maintainer uses in `PIwithVariableLimiter`: with `dm = -H*m + K*(vm - vref)`, `der(m) = min(max(dm, min(0, dm + (m_min - m)/T_aw)), max(0, dm + (m_max - m)/T_aw))`, `T_aw=1e-4`, and one set of network equations with `m` limited to the range.
- [ ] **Step 4: Check against PSAT's source** (private, only the conclusion is written down) that PSAT holds the tap in the same way.
- [ ] **Step 5: Run** the new test and the other tests that use the class, in the three tools, and commit with documentation.

### Task 5: Bus frequency after an angle jump (M49)

**Branch:** `fix/bus-frequency-jump`. **Files:** `Electrical/Controls/PSSE/Relays/BaseClasses/BusFrequency.mo`.

- [ ] **Step 1: Failing check** in Impact on `TestFRQTPATSyncGen`: directly after the fault the bus frequency is within 0.001 Hz of Dymola's (now 0.022 Hz off).
- [ ] **Step 2: Diagnose** before a fix: record `ej`, `phi`, `psi` and `dJump` around the fault in Impact. M49 expects a remainder of the jump just above `dthJump` = 0.005 rad. If the record shows something else, follow that.
- [ ] **Step 3: Fix.** The `reinit` must not depend on when the tool evaluates it: set `phi` and `psi` from the voltage angle after the event, not by adding a jump taken during the iteration. `Tf`, `Tj` and `dthJump` keep their meaning.
- [ ] **Step 4: Run** all relay tests in the three tools, and a temporary model with two jumps 1 ms apart. Expected: Dymola and OpenModelica as before within 0.1 %, Impact agrees, trip times unchanged.
- [ ] **Step 5: Commit** with documentation.

### Task 6: PSAT wind turbine and motor parameters (M46, M55)

**Branches:** `fix/psat-wind-test` from `upstream/master`; `docs/psat-motor-startup` from `fix/psat-motor-start` (PR 531), submit after 531.

- [ ] **Step 1: M46.** `Tests/Wind/PSAT/WT_Test.mo` sets `Pnom=10`, which looks like MVA; the parameter is in VA and its default is 10000000. The machine impedances are then a million times too large. Not tested yet. Try `Pnom=10e6`. Expected: the test starts in the three tools.
- [ ] **Step 2:** If it does not start, look at the initial equations of `ElecDynBlk`, `MechaBlk` and `PitchControl` for one session of diagnosis, then write down what is known and stop.
- [ ] **Step 3:** If it starts, compare the initial values with the power flow given in the test, and store a reference.
- [ ] **Step 4: M55.** The descriptions and the documentation of `MotorTypeI`, `III` and `V` say that `Sup` and `tup` have no effect. Implementing the start-up of PSAT is a new function, not a correction, and is not done here.
- [ ] **Step 5: Commit** each.

### Task 7: Start of the GE turbine (M38)

**Branch:** `fix/ge-turbine-start`. **Files:** `Electrical/Wind/GE/Type_3/GE_WT.mo`.

By reading: `get_theta` assigns its output only when its search ends inside the range. If the loop runs to `pimax`, the result is undefined, and a tool may return anything. That may explain 0 in Dymola and 0.47 rad, the upper limit, in OpenModelica. Not tested.

- [ ] **Step 1: Diagnose:** call `get_theta` with the arguments of `Tests.Wind.GE.WT_Test` in Dymola and OpenModelica, and print the error of the search at each step. Say whether the condition `pmech >= 1.0` or the undefined output decides.
- [ ] **Step 2: Failing check:** at the start `der` of every turbine state is below 1e-3 per second, in the three tools. Neither tool passes now.
- [ ] **Step 3: Fix** what Step 1 shows: a defined output for every path, and an assertion with a clear message when no pitch angle gives the power. If a steady start needs other data than the test has, say so and fix only the undefined output.
- [ ] **Step 4: Run** in the three tools. Expected: agreement within 1 %. Commit with documentation.

### Task 8: Causes not known yet (M43, M44, M45, M9)

Diagnosis with superpowers:systematic-debugging, only for what Task 1 did not cure. Independent of each other, so subagents can work on them in parallel; the Impact jobs still run one at a time. **Limit: at most 5 Impact runs per finding.** Result: a cause with evidence and a proposed fix, or a note of what was excluded. A fix of a few lines is made on its own branch; a larger one is proposed to the owner.

- [ ] **M43 `REECA1`, 3 tests:** which variable toggles in block of the "infinite loop" message during the dip. First suspects: `Voltage_dip`, computed from the unfiltered `Vt`, and the loop from `Iqcmd` through the current limit back to `Iqmax`.
- [ ] **M44 `CIM6`:** Impact stops at 5.1524 s. First suspect: `Tpp0 = 1e-7` for a motor with one cage, a state that is far faster than the rest. Test: `Tpp0 = 1e-4` in a local copy. `CIM5` has the same line and runs, so this may be wrong.
- [ ] **M45 `IEEE13`:** Dymola reports conflicting start values, Impact finds no solution. List the conflicts. Note that the capacitor banks in it have no current equations (upstream issue #458), so its result cannot be right before that is fixed.
- [ ] **M9 `IEEEMicrogrid`:** 945,779 steps in Impact against 11,404 in Dymola. From the solver log: which states limit the step, and from what time on.

### Task 9: ModCheck (H1 to H6)

**Branch:** `openipsl-findings` in `~/GitHub/wt/ModCheck-external`, from `origin/main`. The clone on Windows is left alone. First check for each point that `main` still has it.

- [ ] **Step 1: Failing tests,** one per point:
  - H1: with `uses(Modelica(version="4.0.0"))` the workspace gets MSL 4.0.0, also when 4.1.0 is installed; if 4.0.0 is missing, an error says so.
  - H2: the stored compile log of a failed Impact case contains the first error.
  - H3: a case without a stored reference is reported as an error of that case; the others run, and the exit code is not 0.
  - H4: storing a case in which a requested variable is missing fails for that case and names the variable.
  - H5: the variable `a[11].b` arrives in the result, without a pattern written by hand.
  - H6: of several rows at one instant, the first and the last are kept.
- [ ] **Step 2: Implement** each, run the whole suite and `ruff`. Expected: all pass.
- [ ] **Step 3: Simplify our side:** remove the `?11?` patterns in `make_case_lists.py` and the row filter in `compare_overview.py` only if the results of three affected tests stay identical.
- [ ] **Step 4: Commit** and write the draft of the pull request.

### Task 10: Merge, references, review, report

- [ ] **Step 1: Merge** the new branches into `dev/Impact`. The trial branch only if the owner has said yes (question 1).
- [ ] **Step 2: Run all library tests** in the three tools, the 74 examples in Dymola, and the private PSAT and PSS/E unit tests in Dymola and Impact. Expected: nothing changes by more than 1 % except the tests named above; unit tests as before.
- [ ] **Step 3: Store references** again for exactly those tests, after looking at each new curve. Update `OVERVIEW_TESTS.md` and `FINDINGS.md`.
- [ ] **Step 4: Drafts** in `docs/superpowers/upstream/`, and the README table.
- [ ] **Step 5: Independent review** by a fresh subagent: diffs, documentation, drafts, claims. Correct what it confirms.
- [ ] **Step 6: Report,** and ask which branches to submit.

## Not in this round

**Waits for an answer from others:** the kind of deadband of `WSIEG1` (M33), the default `Pmin` of `GovHydroIEEE0` (M52), and the default `V_IMIN=0` of `EXST1` with its PSS/E check (M20).

**Waits for an upstream merge:** `fix/cigre-repeatable-step` (PR 523), `docs/examples-corrections` (PR 520), the second `Efd0` in `AC7B` (M22, PR 514).

**No fix proposed:**
- M1: `3.2.0-dev` only gives a warning, and the version is the maintainer's to choose.
- M7: clocks, not supported by Impact.
- M24: N44 is slow in Impact because of its solver, not because of the models; four settings were tried in round 2.
- M29: a second solution of the network after an abrupt fault; the documentation recommends the smooth fault.
- M30, M50: settings of OpenModelica.
- M39: documented behaviour of `SimpleLagLim`.
- M56: stated in the documentation of `ULTC` with PR 529.
- The six weak load tests of M40, and stated tolerances for the 142 tests without one: improvements of the tests, better offered after PR 520 has been reviewed.
