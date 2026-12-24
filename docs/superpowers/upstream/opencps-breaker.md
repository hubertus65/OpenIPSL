**Title:** fix: OpenCPS Breaker: conserve current when closed, and set the open currents with a Complex constant

**Gist.** The closed breaker of the OpenCPS examples set `ir = is`. Both are currents into the component, so the same current flowed into both pins. It is now `is = -ir`, as in `Electrical.Events.Breaker`. The results of two examples change a lot once their breakers close.

## What

| | before | with this change |
|---|---|---|
| closed | `ir = is` | `is = -ir` |
| open | `is = 0 + j*0` (Complex = Integer after folding; Modelon Impact refuses it) | `is = complexZero` |

## Verification

Breakers close at 12.56 s in `Network_Expanded` and `Network_Expanded_Noise`:

| Dymola 2027x | before | with this change |
|---|---|---|
| sum of the currents into the two pins | 1.6 pu | 0 |
| largest current through a breaker | 0.80 pu | 0.40 pu |

- Largest change of the documented variables: 114 % of the range in `Network_Expanded`, 119 % in the noise variant. `Network` does not change; its breaker never closes.
- All three examples now compile and run in Modelon Impact, within 0.8 % of Dymola at tight tolerance.

## Limits

Run in Dymola 2027x and Modelon Impact. Not run in OpenModelica or System Modeler. The new results are not compared with a reference tool. The noise of `Network_Expanded_Noise` is still affected by #459.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
