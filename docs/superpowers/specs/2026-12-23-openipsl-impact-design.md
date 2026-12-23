# OpenIPSL on Modelon Impact: design

Date: 2026-12-23. Branch: `dev/Impact` of the fork. Status: approved in conversation, with the order of work below.

## Intent

Make OpenIPSL, so far tested mostly in Dymola, run correctly in Modelon Impact. Final verification is against PSAT
and PSS/E, the tools whose models the library implements. Until then Dymola is the source of truth, compared with ModCheck.

## Order of work

1. **Round 1, overview (planned now).** Run every runnable example once in Dymola and once in Impact with the settings
   of its own `experiment` annotation. Report the differences. No model is changed.
2. **Round 2, fixes (planned from round 1's result).** Triage each difference: compilation, then initialization, then
   trajectory. Rerun a mismatch at tight tolerance in both tools before touching a model.
3. **PSAT and PSS/E unit tests (planned after round 2).** Sources:
   https://github.com/ALSETLab/PSAT-2-Modelica/tree/master/UnitTests/Modelica and
   https://github.com/ALSETLab/PSSE-2-Modelica/tree/master/UnitTests. Both are still changing. They come before the
   library tests because they are fully verified and the library tests are not (owner, 2026-12-23).
4. **Library tests.** As round 1, for the 229 models with an `experiment` annotation in `OpenIPSL.Tests`.

## Scope of round 1

The 74 non-partial models under `OpenIPSL.Examples` with an `experiment` annotation, DAEMode and N44 included.
Failures, timeouts and refusals are results of the overview, not obstacles to it.

## Decisions

Decided by the owner:
- Dymola is the reference tool; ModCheck does the comparison.
- Settings come from the models' annotations.
- A model fix goes upstream if the model runs in both tools with it.

Calls made here:
- **Missing `Tolerance`** (46 of 74 models): 1e-4 in both tools, Dymola's default and so what the annotation means there today.
- **Missing `Interval`**: 500 intervals. **Output grid** capped at 5000 intervals. This limits stored points only;
  the solvers choose their own steps.
- **Solver**: Dymola uses the annotated algorithm, else Dassl. Impact uses its default, CVode.
- **DAE mode** (12 models): on in Dymola through `Advanced.Define.DAEsolver`, as annotated. Impact runs them as ODEs.
- **Variables**: the "variables of interest" in each model's documentation (64 of 74). The other 10 are chosen by hand.
- **Comparison band**: 1 % of range, same solver tolerance in both tools (`--rtol-factor 1`).
- The round-1 references are a baseline for the overview. They are replaced by tighter ones in round 2.

## Constraints

- ModCheck files and these documents stay in the fork. Upstream receives model fixes only, each on a small branch
  from `master`, checked in both tools, then merged into `dev/Impact`.
- The existing Impact workspace `openipsl` is not touched. Runs use a throwaway workspace, `openipsl-xtool`.
- No tolerance is widened to turn a case green.

## Approaches considered

- **Dymola first, then Impact, all examples (chosen).** Shows shared faults early and says whether results agree.
- **Impact compilation first.** Finds syntax problems sooner but says nothing about results.
- **One example family at a time.** Slower to reveal faults shared between families.

## Done

Round 1: one overview with a row for each of the 74 examples, giving its outcome in each tool, the worst deviation and
a class of difference. Overall: every example matches Dymola within a stated tolerance or has a documented reason.
