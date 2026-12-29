**Title:** fix: PSAT.Order4: initial equation for e1d

**Gist.** The fourth order machine had no initial condition for one of its four states, so each tool chose one itself, and OpenModelica started five models from a wrong solution without a message.

## What

- `Order4`: `der(e1d) = 0` at the start, as for `e1q`, and as in `Order5_Type1`.
- `Order4test2_AVR`: `v(fixed=true)` of the regulator removed. It filled the gap and is one condition too many now.

Dymola and Modelon Impact took the start value of `e1d`, which belongs to the power flow. OpenModelica started `TwoAreaOld.FourthOrder_AVRI` from `e1d = -17.45` instead of 0.129, with 14 pu at bus 1. The same happened in `TwoAreaOld.FourthOrder_AVRII`, two `Discretization` examples and `AVRTypeII_OEL_Test`.

**A model that fixes another variable to fill this gap** now has one condition too many. Dymola reports it when it translates.

## Verification

The examples and tests with this machine run in Dymola with the same results as before. OpenModelica agrees with them within 0.05 % in the 12 examples, Modelon Impact within 0.03 % in 11; it has no clocks for the twelfth.

## Limits

Run in Dymola 2027x, OpenModelica 1.27.1 and Modelon Impact. Not compared with PSAT.

PR #560 also edits `Order4.mo` (frame and documentation). The two merge without a conflict.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
