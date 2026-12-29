**Title:** fix: PSAT PQ1, PV1: fixed start values of the states

**Gist.** The two PSAT solar generators had no initial condition for their states, so each tool chose one itself, and OpenModelica 1.28.0 starts them at zero power without a message.

## What

- `PQ1`: `id` and `iq` start at the values from the power flow (`fixed=true`).
- `PV1`: the same, and the integrator `x` of the voltage controller.

**A model that fixes another variable to fill this gap** now has one condition too many.

## Verification

`SolarPQTest` and `SolarPVTest` give the same results in Dymola and in Modelon Impact as before. OpenModelica 1.28.0 differed from them by 113 % and 18 % of the range at the start; now it agrees within 0.02 %.

## Limits

Run in Dymola 2027x, OpenModelica 1.28.0 and Modelon Impact; the run in Modelon Impact was made on a branch that also has the other open pull requests. Not compared with PSAT.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
