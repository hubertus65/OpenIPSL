**Title:** fix: PowerFactory PV models: trip instant, start without power, source at 60 Hz

**Gist.** `PVD1` tripped up to 0.1 s late in Dymola and OpenModelica, `PV_Plant` could not start without power, and the angle of `ElmVac` ran away at 60 Hz.

## What

- `PVD1`: the trip factor becomes exactly 0 inside `noEvent`, and the block tested `u > 0`. It now tests against 1e-6. In the test the frequency passes `Ft0` at 1.014 s; the power fell at 1.10 s, the next unrelated event, and now falls at 1.014 s.
- `PV_Plant`: with `P_0 = 0` the DC voltage started at 0 V, and the current is power divided by voltage. It now starts at `U_min` at least.
- `PVD1`: with a fixed step the tracked minimum and maximum can pass the trip thresholds. Two factors could both become negative, and their positive product connected the plant again; with `recov = 0.5` only 7 % or 20 % came back. The values now count as the thresholds then.
- `PV_Plant`: the documentation says from which power on it starts in steady state, 0.2 % of the rated power.
- New tests `PV_PlantZeroPower` and `ElmVac60Hz`.
- `ElmVac`: the angle equation subtracted `fn/50` from the frequency in per unit. It now subtracts 1. Nothing changes at 50 Hz.

**This changes the results** of every model in which `PVD1` trips.

## Limits

Contains the commits of PR 530 and needs it first.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
