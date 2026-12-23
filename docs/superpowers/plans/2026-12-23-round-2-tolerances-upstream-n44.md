# Round 2: Tolerances, Upstream Fixes and N44 Speed: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Give the examples tolerances that make their results reproducible, store trustworthy Dymola references, have every fix ready to submit upstream, and find out why the N44 examples are slow in Impact.

**Architecture:** Every `.mo` change is made on a branch from `upstream/master`, measured in both tools, then merged into `dev/Impact`. The references are stored once, on `dev/Impact`, after the merge. The N44 work is an investigation with a written result.

**Tech Stack:** Modelica 3.4 sources, Python 3 (unittest, PyYAML), ModCheck, Dymola 2027x on Windows from WSL, modelon-impact-client.

**Spec:** `docs/superpowers/specs/2026-12-23-openipsl-impact-design.md`. Inputs: `OVERVIEW.md` and `FINDINGS.md` in `OpenIPSL/Resources/ModCheck/`; D and M numbers below refer to `FINDINGS.md`.

## Global Constraints

- **Ask before any push, pull request, or comment on GitHub.** This plan ends with drafts.
- Upstream branches start from `upstream/master`, in the worktree `~/GitHub/wt/OpenIPSL-fixes`. ModCheck files and these documents stay in the fork.
- A fix may change Dymola results if the old behaviour is likely wrong. The commit message says by how much and why. PSS/E or PSAT is the final check, and no text may call these results verified.
- No comparison tolerance is widened to turn a case green. Band: 1 % of range.
- Impact: workspaces `openipsl-xtool` and `openipsl-fix` only, never `openipsl`. One harness run at a time per workspace, because each start purges its FMUs. Other runs of the owner share the server.
- A recreated workspace needs MSL 4.0.0 attached (H1).
- Dymola limit per case: 20 minutes. Clocked examples are skipped in Impact.
- Never print or copy an API key. Leave the Windows ModCheck clone alone.
- Commit by path, with the session's attribution lines.

## Review Focus

- An example with no `Tolerance`, or a loose one, added later: the suite must fail (Task 1 test).
- `Tolerance=1e-006` and `Tolerance = 1e-6` spellings: parsed to the same number, not edited (Task 1 test).
- An edited annotation that loses `Interval`, `StopTime` or a `__Dymola_` argument: no key but `Tolerance` may change (Task 1, Step 4).
- A reference stored from a run that stopped early: rejected before commit (Task 3, Step 3).
- `AKD` "agreeing" in Impact at zero voltage: it stays out of the Impact list until PR 510 is merged (Task 3 test).

---

### Task 1: Tolerances in the examples

**Branch:** `fix/examples-tolerance` from `upstream/master`.

**Files:** 54 `.mo` files under `OpenIPSL/Examples/`; on `dev/Impact`: `test_make_case_lists.py`.

**Produces:** every runnable example has `Tolerance` of at most 1e-6.

The values:

| Examples | Now | New |
|---|---|---|
| 46 without `Tolerance` (M2) | tool default | 1e-6 |
| `Two_Areas_PSSE`, `Two_Areas_PSSE_AVR`, `FourthOrder_AVRII_Discrete` (M3) | 1e-3 | 1e-6 |
| `Nordic44_Base_Case_StateEvents`, `StateEvents2`, `StateEvents3`; `Nordic44_Original_Case_Bus_Fault` | 5e-5; 1e-4 | 1e-6 |
| `Example_1Mod.Network` (M23) | 1e-6 | 1e-8 |

1e-6 is what 21 examples already use. `Example_1Mod` loses synchronism and needs 1e-8 for the tools to agree (0.15 %; 13 % at 1e-6).

- [ ] **Step 1: Write the failing test** on `dev/Impact`:

```python
def test_every_example_has_a_tight_tolerance(self):
    loose = [m for m, text in example_sources() if (tolerance(text) or 1.0) > 1e-6]
    self.assertEqual(loose, [])
```

  `example_sources()` yields model name and text of the 74 runnable examples; `tolerance(text) -> float | None` returns the annotated value, None if missing. Both go in `make_case_lists.py`; `build_cases` and `parse_experiment` use them. Add `tolerance` assertions for `1e-006` and `Tolerance = 1e-6`.
- [ ] **Step 2: Run it.** Expected: FAIL, listing 53 models.
- [ ] **Step 3: Edit the 54 annotations** on the branch with a throwaway script. `Tolerance` goes after `StopTime` or `Interval`, in the file's own spacing.
- [ ] **Step 4: Check the diff.** `git diff --stat` shows 54 files. Parsing each file before and after gives the same start, stop, ncp, solver and DAE flag; only `rtol` differs.
- [ ] **Step 5: Merge the branch into `dev/Impact`,** adjust the older tests that expect 1e-4, regenerate the case lists. Expected: suite OK.
- [ ] **Step 6: Measure whether 1e-6 is enough.** Run the full Dymola list twice into `logs/`: `--store-rtol-factor 1` and `--store-rtol-factor 0.1`. Compare with `compare_overview.py --dymola-dir <0.1> --impact-dir <1>`. Expected: every case within 0.5 %. A case above that gets 1e-7 and is run again; if that is not enough, note it as sensitive, like M23.
- [ ] **Step 7: Commit** on the branch: `fix: Examples: state a solver tolerance of 1e-6`. The message gives the largest change of results and the CPU time before and after.

### Task 2: Corrections from FINDINGS.md

**Branches:** `docs/examples-corrections` and `fix/examples-parameters`, both from `upstream/master`.

- [ ] **Step 1: Documentation branch:** D1 to D13 and D15 to D20 as listed. D14: add "Variables of interest" to the 10 examples, with the variables in `case_overrides.yaml`. For D12, remove the link if no replacement exists. Check each corrected link target exists.
- [ ] **Step 2: Parameter branch:** M4 (Integer literals above 2^31 become `2220e6` style), M8 (add `inner Modelica.Blocks.Noise.GlobalSeed` with a fixed seed), M18 (`V_b=135` to `135e3`), M19 (`QELEC` starts from `q0`, and its description), M22 (duplicate `Efd0`). Before M18, read how the component uses `V_b`.
- [ ] **Step 3: Measure the parameter branch in Dymola** on every example and test that uses a changed class. M4, M19 and M22 must leave results unchanged (below 1e-6 of range). M8 changes the noise. For M18, report the change; if it moves results by more than 1 %, give it its own branch.
- [ ] **Step 4: Run upstream's CI checks** on both branches: `.CI/check_html.py tidyHTML` and `checkTags`, `.CI/check_deprecated_line_color.py`, and `moparser -v 3.4 -r OpenIPSL`. Expected: no new message against `upstream/master`.
- [ ] **Step 5: Commit** each branch, merge both into `dev/Impact`. The D1, D14 and D15 entries in `case_overrides.yaml` are then redundant: remove them. The regenerated lists must not change.

Not in this round: M16, M17, M20, M21 (need PSS/E or PSAT, or belong to the tests round); M1 (the maintainers' version number).

### Task 3: Merge the fixes and store new references

**Files:** `ReferenceResults/`, `case_overrides.yaml`, both case lists, `test_make_case_lists.py`.

**Consumes:** Tasks 1 and 2 merged. **Produces:** 74 references at a tenth of the annotated tolerance.

- [ ] **Step 1: Merge** the five fix branches into `dev/Impact`: both breaker branches, `fix/ac7b-exciter-start-values`, `fix/pi-no-windup-reset-condition`, `fix/exst1-limiter-condition`. Expected: no conflict.
- [ ] **Step 2: Take `AKD` out of the Impact list** with `skip_impact: zero-voltage solution until upstream PR 510 is merged`. Test first: the Impact list has exactly 3 disabled cases, `AKD` and the two clocked ones, and the Dymola list has none.
- [ ] **Step 3: Store the references** with the Dymola list and `--store --store-rtol-factor 0.1` into a new folder in `logs/`. Accept them only if there are 74, each ends at its `final_time`, and none holds a NaN or lacks a variable. Then copy them over `ReferenceResults/` (git keeps the old ones).
- [ ] **Step 4: Explain every change.** Compare old and new references. Each case that moves by more than 1 % must be in Task 1's list of loose tolerances or use a merged fix. Anything else is a finding: stop and look at it.
- [ ] **Step 5: Run the Impact list without the N44 examples** (`openipsl-xtool`, check mode, `--rtol-factor 1`), after replacing the library in the workspace. Expected: every case inside the 1 % band. For a failure, load both arrays first, then compare at tight tolerance.
- [ ] **Step 6: Commit:** `Store Dymola references with tight tolerances and the candidate fixes`.

### Task 4: Prepare the upstream pull requests

**Files:** `docs/superpowers/upstream/<branch>.md`, one draft per pull request, on `dev/Impact`.

| Pull request | Content | Order |
|---|---|---|
| OpenCPS breaker | both breaker commits on one branch, as the second needs the first | any |
| PI_No_Windup | closes issue #483 | before AC7B |
| AC7B | needs PI_No_Windup to run past the fault | after |
| EXST1 | changes Dymola results by up to 18 % of range | any |
| Tolerances; documentation; parameters | Tasks 1 and 2 | last, they touch many files |

- [ ] **Step 1: PI_No_Windup against issue #483.** Run the issue's reproducer in Dymola and Impact, before and after. Expected after: `integral.y` stays 0 while the output is at the limit. The issue reports windup in OpenModelica, where our Dymola results did not change: state what Dymola does with the old equations. Amend the commit message with this and the issue number.
- [ ] **Step 2: Complete the messages.** Add the Impact evidence to the complex-zero commit (all three OpenCPS examples run), and rebase the current-sign commit on it.
- [ ] **Step 3: Rebase all branches** on the current `upstream/master` and rerun the CI checks of Task 2, Step 4. If a rebase brings changes to a class a fix touches, repeat its Dymola measurement.
- [ ] **Step 4: Write the drafts** in the style of PR 510: gist, what changes (before and after), why, verification, limits. Titles in Conventional Commits form. Each says which tools were run and that no reference tool was.
- [ ] **Step 5: Commit the drafts.** Opening the pull requests is the owner's decision, as is signing the CLA.

### Task 5: Why N44 is slow in Impact

Known from round 1 (M24):

| Example | Intervals | Impact steps | CPU per step | Dymola steps |
|---|---|---|---|---|
| `Nordic44_Base_Case` | 500 | 509 | 0.42 s | 120 |
| `Nordic44_Original_Case` | 500 | 511 | 0.28 s | 123 |
| `Line_Opening` | 500 | 535 | 0.28 s | 266 |
| `StateEvents3` | 5000 | 5009 | 0.38 s | 23 |

So there are two separate hypotheses: **(A)** Impact takes at least one step per output interval; **(B)** one evaluation is expensive, because Impact solves the network inside each one while Dymola runs these examples in DAE mode.

- [ ] **Step 1: Test A.** Run `Nordic44_Base_Case` in Impact with 50 intervals instead of 500. If A holds, steps and CPU time drop by a factor of 4 or more, and the trajectory stays within 0.1 % at the common points.
- [ ] **Step 2: Test B in Dymola.** Run `Nordic44_Base_Case` with `Advanced.Define.DAEsolver` off. If B holds, its CPU time per evaluation rises by a factor of 10 or more.
- [ ] **Step 3: Find the blocks.** From the Impact compile log and model diagnostics, list the size of each linear and nonlinear block before and after tearing, with the classes the largest one comes from.
- [ ] **Step 4: Try at most three remedies,** each alone on `Nordic44_Base_Case`, chosen from what Step 3 shows. Candidates: Impact compiler or solver options, read from its documentation first; `Evaluate=true` on parameters that keep the block from simplifying, as in upstream PR 369. A model change needs its own branch and a Dymola run.
- [ ] **Step 5: Run the open cases** with what helped: `Bus_Fault`, `StateEvents`, `StateEvents2` to the end with the EXST1 fix, then the other N44 examples. If only A helps, set `ncp: 500` for them in `case_overrides.yaml` and store those references again. Limit 2 h each; a case that exceeds it gets `skip_impact` with the reason.
- [ ] **Step 6: Write the result** in M24 and add the `StateEvents2` measurement to the EXST1 commit and draft.

`IEEEMicrogrid` (M9) is a different problem: 945,779 cheap steps. Dymola also needs 174,980 at 1e-7, so the model itself is probably stiff or chattering. It is not part of this task.

### Task 6: Close the round

- [ ] **Step 1: Update `OVERVIEW.md`:** new table from `compare_overview.py` against the new references, new counts (they add up to 74), what is left open. Keep the statement that nothing is verified.
- [ ] **Step 2: Update `FINDINGS.md`:** state of each D and M entry; add M25, issue #459 (`OpenCPS/NoiseInjections/BaseClass.mo`: the P equation lacks the conjugate, so the noise in `Network_Expanded_Noise` is scaled wrongly).
- [ ] **Step 3: Final review** by a fresh reviewer, then report and stop. Next in the agreed order: the PSAT and PSS/E unit tests.
