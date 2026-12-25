**Title:** fix: PowerFactory PV models have a consistent initialization

**Gist.** Modelon Impact refuses `Tests.Solar.PowerFactory.DIgSILENT_PV` and `PVD1` as structurally singular, and Dymola starts `DIgSILENT_PV` at 332 V without power instead of 664 V and 300 kW.

## What

- `ElmVac`: no fixed start value on the input `v`.
- `PVModule`: a start value for the irradiance instead of `der(local_E) = 0`; without the input it is an algebraic variable.
- `DCBusBar`: the DC voltage starts at the array's maximum power point (new parameter `U_start`, set by `PV_Plant`). The steady state asked for before is a double root, because `P_0` is the largest power of the array.

A model outside the library that uses `DCBusBar` directly has to set `U_start`.

The documentation of `DCBusBar`, `PVModule` and `PV_Plant` describes the start and lists the change under Revisions.

## Verification

`DIgSILENT_PV` starts in steady state at 664 V and 300 kW in the three tools and agrees within 0.01 %. `PVD1` is unchanged in Dymola and compiles in Modelon Impact.

## Limits

Run in Dymola 2027x, OpenModelica 1.27.1 and Modelon Impact. Not compared with PowerFactory. `PVD1` shows another difference, not touched here: in Dymola and OpenModelica the underfrequency trip comes 0.085 s late, because `greaterThreshold` in `Controller` tests `u > 0` on a signal that becomes exactly 0. A threshold of 1e-6 gives the same result in Dymola and Modelon Impact.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
