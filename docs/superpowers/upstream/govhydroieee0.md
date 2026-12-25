**Title:** fix: GovHydroIEEE0 starts at its operating point

**Gist.** The turbine started with a state of zero, so `PMECH` began at -1.0 instead of 0.4 pu and the machine of the test lost synchronism.

## What

- Turbine and gate actuator start in steady state.
- The test sets `Pmin = 0` (its 0.4 pu is below the default 0.5) and connects `PMECH0` to `Pref`, as the other governor tests do, instead of the electrical power.
- The class documentation describes the start and the choice of `Pref` and `Pmin`.

**This changes the results** of every model that uses the governor. No example does.

## Verification

`PMECH` starts at 0.4, the speed deviation stays below 0.006 (before: 0.070). Dymola, OpenModelica and Modelon Impact agree within 0.01 %.

## Limits

Run in Dymola 2027x, OpenModelica 1.27.1 and Modelon Impact. Not compared with another implementation of the CGMES model. Question: is the default `Pmin = 0.5` intended? It allows no operating point below half load; with `Pref` below it, the governor starts at the limit.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
