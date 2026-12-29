**Title:** fix: PSAT WT_Test starts: rating in VA, line charging as half susceptance

**Gist.** The test failed at initialization in Dymola, OpenModelica and Modelon Impact, because `Pnom=10` was meant as 10 MVA and the parameter is in VA.

## What

- `Pnom=10000000` in the test. The defaults of the two electrical blocks had the same value; `PSAT_WT` always sets them.
- `PwLine.B` is half the susceptance of the line, and the test gave the whole one. With half of 0.001 the turbine starts at P=0.01599 and Q=-0.002086 pu, as the power flow in the test says.

- `V_b=1`, a base voltage of 1 V, is removed. It has no effect on the results.

Dymola and OpenModelica agree within 0.13 %.

## Limits

Run in Dymola 2027x, OpenModelica 1.27.1 and Modelon Impact. Modelon Impact differs by 5.9 % of the range in one controller state at one instant, otherwise by less than 0.8 %. Not compared with PSAT.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
