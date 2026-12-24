# Draft: fix: PwFaultSmooth: apply the fault as gradually as it is cleared

Branch `fix/smooth-fault-application`, from `upstream/master` d8b341e6. Not submitted.

**Gist.** `PwFaultSmooth` now applies its fault gradually too, with the time constant `Tc` it already uses to clear it.

## The defect

`Tests.Buses.PVBus_SMIBPSAT_SmoothFault` has no states besides the fault itself, and its equations have two solutions
while the fault is on. The fault was applied with `reinit(k, 1)`, and after such a jump a tool may land on either one.
Modelon Impact landed on the wrong one, stayed there after the clearing and reported success.

| `PVBus_SMIBPSAT_SmoothFault` | Dymola | Impact before | Impact with this change |
|---|---|---|---|
| `GEN1.angle` in the fault (2.1 s) | 0.258 rad | 2.843 rad | 0.258 rad |
| `GEN1.angle` after the clearing (3 s) | 0.071 rad | 3.014 rad | 0.071 rad |
| `LOAD.v` after the clearing (3 s) | 0.992 pu | 0.336 pu | 0.992 pu |

Dymola gives PSAT's solution before and after this change.

## The change

`der(k) = if time < t1 then 0 elseif time < t2 then (1 - k)/Tc else -k/Tc`; the `when` with `reinit` is gone. The
fault admittance is within 1e-8 of its full value 2 ms after `t1` (`Tc = 0.1 ms`). Parameters and their checks are unchanged.

## Checked

- Dymola 2027x (Dassl) and Modelon Impact (CVode): the test above.
- Not checked: OpenModelica and System Modeler; the cases `d_014_statcom` and `d_014_twt` named in the documentation.
- `PVBus_SMIBPSAT`, with the abrupt `PwFault`, still reaches the second solution in Impact.
