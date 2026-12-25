**Title:** fix: ULTC moves the tap by one step at a time

**Gist.** In Modelon Impact the tap moves by two steps at once and past `m_max` (1.1125 instead of 1.1).

## What

The tap moved on `Modelica.Blocks.Logical.ZeroCrossing`, which reports crossings in both directions; the reset of the timer at a tap change is one as well. It now moves when the timer exceeds `Ttap`. The variables `y5` and `zeroCrossing` are gone.

The class documentation now describes the timer and the tap limits, and says where the linked PDF describes the earlier version. The link to the PDF is corrected.

## Verification

`Tests.Branches.Generic.ULTC`: ten steps of 0.0125, never above 1.1, in the three tools. Dymola and OpenModelica are unchanged (within 0.001 %).

## Limits

Run in Dymola 2027x, OpenModelica 1.27.1 and Modelon Impact. The code listing in `Resources/docs/ULTC` still shows the old version. The tap stops exactly at `m_max` only if the range is a whole number of steps, as before.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
