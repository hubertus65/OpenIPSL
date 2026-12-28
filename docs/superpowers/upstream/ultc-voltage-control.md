**Title:** fix: ULTC_VoltageControl: the tap ratio leaves its limits

**Gist.** Once the tap ratio had reached a limit it could stay there for good, although the voltage asked for the other direction.

## What

- The condition of a limit tested `der(m)`, and the branch behind it set `der(m)` to zero. The rate without limits is now a variable of its own.
- Beyond a limit an outward rate falls to zero over `T_aw` times that rate, as in `PIwithVariableLimiter`. New parameter `T_aw = 0.01` s.
- New test `ULTC_VoltageControlLimits`: the voltage of the source moves the tap ratio to both limits and back.
- As in PSAT, the limit holds only as long as that rate points outwards.

In the new test OpenModelica kept the tap ratio at `m_min` from 80 s on, 0.047 pu above the reference; Dymola left the limit. The three tools now agree within 0.1 %. In `ULTC_Test` the tap ratio passes its limits by up to 2.2e-5; the voltages do not change.

## Limits

Run in Dymola 2027x, OpenModelica 1.27.1 and Modelon Impact. Not compared with a simulation in PSAT.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
