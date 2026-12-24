**Title:** fix: EXST1: decide the output limit on the regulator signal, not on the limited output

**Gist.** EXST1 tests `EFD` against its limit and then sets `EFD` to that limit. While the limit is active, neither branch of the `if` is consistent. The test now uses `EFD1`, the regulator signal before the limit. **Dymola results change** in models that reach the limit.

## What

| | before | with this change |
|---|---|---|
| upper limit | `if EFD > limit then EFD = limit` | `if EFD1 > limit then EFD = limit` |
| lower limit | `elseif EFD < limit` | `elseif EFD1 < limit` |

## Why

- **Modelon Impact** stops when the fault takes `EFD` to the limit: "infinite loop in enhanced fixed point iteration".
- **Dymola 2027x** completes the run, but `EFD` stays at the limit after `EFD1` has returned below it, from 1.371 s to 1.493 s in `Nordic44_Base_Case_StateEvents`. At 1.491 s `EFD` is 4.613 and `EFD1` is 2.816. The stored results do not satisfy the model equations there. Why Dymola releases late was not investigated.

## Verification

Dymola, new against old, largest deviation in percent of the range:

| Model | `EFD` | other variables |
|---|---|---|
| Nordic 44 StateEvents, StateEvents2 | 18.4 | 0.60 (`SPEED`) |
| DAEMode Example_1.Network3 | 3.5 | 0.91 (`Q`) |
| Tests EXST1, StateEvents3, CampusGridB | below 1e-6 | below 1e-6 |

With this change `EFD` equals `EFD1` clipped to the limits at every output point. Modelon Impact completes StateEvents and Network3; its results are within 0.91 % and 0.05 % of Dymola.

## Limits

Run in Dymola 2027x and Modelon Impact. Not run in OpenModelica or System Modeler. **Not compared with PSS/E.** A maintainer with access to it should check a case that reaches the limit.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
