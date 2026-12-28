**Title:** fix: CIM5 and CIM6: start value for the speed, so that the motor starts forwards

**Gist.** With `der(s) = 0` a motor with a quadratic load torque has a second steady state in which it runs backwards. Modelon Impact started there.

## What

`Omegar` starts at 1 pu, or at 0 for a start-up from standstill. The test `CIM6` gives the slip a start value, but a tool may iterate on `Omegar`, whose start value was zero. Impact started at a slip of 1.478 and stopped at 5.15 s, when the backward speed grew without limit.

Dymola and OpenModelica start at 0.00723 as before; the results of the four tests do not change. The documentation of both motors says at which of the two solutions they start.

## Limits

Run in Dymola 2027x, OpenModelica 1.27.1 and Modelon Impact. Not compared with PSS/E.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
