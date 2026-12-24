**Title:** fix: AC7B: the exciter voltage starts from Efd0, not from an unknown of its own block

**Gist.** AC7B gives two variables start values that are solved in the same block of initial equations (the situation of #368). Modelon Impact refuses to compile that. `EFD` now starts from `Efd0`.

## What

- `EFD(start=VE0)` becomes `EFD(start=Efd0)`, as ESST1A does (#493).
- The start value of `outMax` and its parameter `max_lim0`, which had no other use, are removed.
- `Efd0` is declared in `BaseExciter` only.

Only the first guess of the solver changes, not the equations.

## Verification

- **Modelon Impact:** Tests AC7B and CampusA `CTG2` and `STG2` did not compile; they do now. To run past the fault they also need the PI_No_Windup pull request.
- **Dymola 2027x:** identical in Tests AC7B, `STG2` and CampusGridA. `CTG2` moves by 0.13 % of the range at a tolerance of 1e-4 and by 2e-10 % at 1e-7.

## Limits

Run in Dymola 2027x and Modelon Impact. Not run in OpenModelica or System Modeler. Not compared with PSS/E.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
