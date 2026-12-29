**Title:** fix: GE type 3 wind turbine: the pitch control works in degrees again

**Gist.** Since 2020 the blades turned by at most 0.47 degrees, so nothing limited the power in high wind: in a gust from 14 to 20 m/s the turbine speeds up to twice its rated speed.

## What

Commit 0218cd88 changed the limits of the pitch angle from 27 to 0.471 rad, but the Cp polynomial, the gains and the rate limit expect degrees.

- `pimax` and `pimin` stay in radians and are converted inside.
- Both search functions of the start calculation assign their result also if they find no solution. They returned a value that was never assigned: 0 in Dymola, 0.47 in OpenModelica.
- If no pitch angle up to `pimax` gives the power at the start, the model stops with a message. It used to scale the power coefficient instead.
- The start angle `_Ang0` is 0.4212 rad again. The same commit had divided it by 57.3 although it was in radians, so the turbine started away from its power flow.
- The reactive power command is given in var. Since #396 it is divided by `Qbase`, but was still given per unit, so the reference was 0. The default of `Qbase` is now `GEN_base`, the base of the measured reactive power.
- `lim_exc_s1` takes the excitation voltage before the limiter. It compared the limited voltage for equality with its limit, which Dymola and OpenModelica decided differently. The integrator now stops within 0.001 pu beyond a limit.
- A `pimax` of a quarter turn or more stops the model: such a value was meant in degrees.
- New test `WT_GustTest`. The turbine now stays within 1 % of its rated speed, with a pitch angle of 9.6 to 19.2 degrees.

**This changes the results** of every model with this turbine above rated wind speed. In `WT_Test` the turbine now stays at 1.62 pu and -0.3705 pu until the fault; it used to move from 1.13 to 1.62 pu in the first 0.1 s, and the reactive power drifted to -0.107 pu.

The three tools agree within 0.4 % of the range in both tests.

## Limits

Run in Dymola 2027x, OpenModelica 1.27.1 and Modelon Impact. Not compared with a simulation in PSS/E or PSLF.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
