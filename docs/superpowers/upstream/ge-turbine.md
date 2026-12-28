**Title:** fix: GE type 3 wind turbine: the pitch control works in degrees again

**Gist.** Since 2020 the blades turned by at most 0.47 degrees, so nothing limited the power in high wind: in a gust from 14 to 20 m/s the turbine speeds up to twice its rated speed.

## What

Commit 0218cd88 changed the limits of the pitch angle from 27 to 0.471 rad, but the Cp polynomial, the gains and the rate limit expect degrees.

- `pimax` and `pimin` stay in radians and are converted inside.
- Both search functions of the start calculation assign their result also if they find no solution. They returned a value that was never assigned: 0 in Dymola, 0.47 in OpenModelica.
- If no pitch angle up to `pimax` gives the power at the start, the model stops with a message. It used to scale the power coefficient instead.
- New test `WT_GustTest`. The turbine now stays within 1 % of its rated speed, with a pitch angle of 9.6 to 19.2 degrees.

**This changes the results** of every model with this turbine above rated wind speed. In `WT_Test` they change by a few percent.

The three tools agree within 0.02 % in the new test.

## Limits

Run in Dymola 2027x, OpenModelica 1.27.1 and Modelon Impact. In `WT_Test` OpenModelica differs from the other two by 3.9 % in the reactive power after the fault, before and after this change. Not compared with a simulation in PSS/E or PSLF.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
