# Draft: fix: PwFaultSmooth: apply the fault as gradually as it is cleared

Branch `fix/smooth-fault-application`, from `upstream/master` d8b341e6. Submitted 2026-12-24, PR 527.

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
fault admittance is within 1e-8 of its full value 2 ms after `t1` (`Tc = 0.1 ms`). The parameters are unchanged.

**Checked against PSAT's source** (2.1.11, run in GNU Octave 11.1, the network of `PVBus_SMIBPSAT_SmoothFault`): PSAT switches the fault
`1/(R + jX)` on in one step and starts from the point before the fault. Its result (GEN1 0.2578 rad, LOAD 0.5004 pu in the fault) is
the one PSAT also reaches when this model's `k(t)` replaces its 0/1 switch, and the one Dymola, Impact and OpenModelica reach with this change. The
other solution (2.843 rad, 0.075 pu) satisfies PSAT's equations as well, to 1e-14: the network has two solutions in the fault.

**Behaviour change:** the fault reaches the fraction `1 - exp(-(t2 - t1)/Tc)` of its admittance, where it was 1 before. For a 0.15 s fault that is
1 with the default `Tc`, 0.95 with `Tc = 0.05` and 0.63 with `Tc = 0.15`. The model warns when the fault is shorter than `10*Tc`.

## Checked

- Dymola 2027x (Dassl), Modelon Impact (CVode) and OpenModelica 1.27.1 (dassl, with and without `--tearingMethod=minimalTearing`): the test above.
- Not checked: System Modeler; the cases `d_014_statcom` and `d_014_twt` named in the documentation.
- `PVBus_SMIBPSAT`, with the abrupt `PwFault`, still reaches the second solution in Impact.
