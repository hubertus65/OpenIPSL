**Title:** fix: PI_No_Windup: decide the integrator hold on the input, not on the held rate

**Gist.** `PI_No_Windup` decides whether to hold its integrator from `der(integral.y)`, which the hold itself sets to zero. The equations have no consistent solution at a limit, so each tool does something else. The condition now uses `K_I*u`, as suggested in #483.

## What

| | before | with this change |
|---|---|---|
| upper limit | `y` at `V_RMAX` and `der(integral.y) > 0` | `y` at `V_RMAX` and `K_I*u > 0` |
| lower limit | the same with `< 0` | the same with `< 0` |

`PID_No_Windup` extends the block and is corrected with it. Users: AC7B, AC8B, DC4B.

## Verification

The reproducer of #483, input step at 1 s:

| Tool | before | with this change |
|---|---|---|
| Modelon Impact | stops at 1 s, "infinite loop in enhanced fixed point iteration" | `integral.y` = 0 to the end |
| Dymola 2027x | `integral.y` = 0 | the same |
| OpenModelica 1.27.1 | `integral.y` = 4 at 3 s (from the issue) | not run |

- Dymola results are bit-identical in Tests AC7B, AC8B and DC4B, CampusA CTG2 and STG2, and CampusGridA.
- Modelon Impact completes Tests AC7B, CTG2 and STG2, which stopped at the fault (these three also need the AC7B pull request to compile).

## Limits

Run in Dymola 2027x and Modelon Impact. Not run in OpenModelica or System Modeler. Not compared with PSS/E.

Fixes #483

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
