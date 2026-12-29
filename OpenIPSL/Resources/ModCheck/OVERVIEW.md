# Examples in Dymola and Modelon Impact: overview

Round 5, 2026-12-28. All 79 runnable models of `OpenIPSL.Examples` on `dev/Impact`: upstream `d8b341e6` with the maintainer's open pull
requests and our fixes (`docs/superpowers/upstream/README.md`). Dymola 2027x (Dassl) and Modelon Impact (CVode; `IEEEMicrogrid`: Radau5ODE at
1e-7), MSL 4.0.0, relative tolerance 1e-6 (`Example_1Mod`: 1e-8). Dymola's references are stored at a tenth of that. The earlier rounds are in
the git history of this file.

**Nothing here is verified. No example is checked against PSS/E or PSAT, so both tools can be wrong, also where they agree.**

## Result

Dymola runs all 79. Impact runs 76 and gives the same result for 75.

| Class | Round 1 | Round 2 | Round 5 | Meaning |
|---|---|---|---|---|
| agrees | 46 | 69 | 75 | within 1 % of the range; the largest deviation is 0.91 % |
| tolerance | 16 | 0 | 1 | `IEEEMicrogrid`: one speed signal of 7e-5 pu is 2.3 % off, 1.2 % at 1e-8; the others agree (M9) |
| wrong | 1 | 2 | 0 | solutions with zero voltage; cured by upstream PR 510 (M15) |
| no result | 11 | 3 | 3 | 2 use clocks, which Impact does not support; `Bus_Fault` does not finish in 2 h |

Five examples, `LinearizationWithDelays`, are new upstream. Nine references are new or stored again: these five and the four Campus examples
that the maintainer has reworked. Those now stand still at the start; before, their field voltages and speeds drifted. All other Dymola
results stay within 0.7 % of the stored references, those of the Nordic 44 examples within 0.05 %.

Round 6 changed start values in nine examples and gave `PSAT.Order4` its missing initial condition. All 79 were run again in Dymola and stay
within 0.4 % of the references; the 18 affected ones that run in Impact agree within 0.2 %.

## OpenModelica

Run again on 2026-12-29 in OpenModelica 1.28.0 on Windows (dassl; ida for the models with `--daeMode`, because 1.28.0 refuses dassl there, H10),
against the same references. Of the 79 examples, 70 run in ModCheck, one more than in 1.27.1. 69 of them agree within 0.5 %; `IEEEMicrogrid`
is 5.6 % off, in the speed signal of 7e-5 pu alone (M9).

| Examples | State in OpenModelica 1.28.0 |
|---|---|
| `Network`, `FifthOrder_AVRII` | run with `--tearingMethod=minimalTearing`, which their cases set; with the default they fail (M68) |
| `CampusGridB`, `Nordic44_Base_Case`, `Nordic44_Original_Case`, `Line_Opening` | needed that option in 1.27.1, no longer do (M70) |
| `Example_1Mod.Network` | runs now, with ida; failed in 1.27.1 |
| `Network_Expanded`, `Network_Expanded_Noise`, `CampusGridA` | agree within 0.3 % when run by hand with a dense nonlinear solver as well; ModCheck cannot pass that setting (H9), so they are off |
| `StateEvents`, `StateEvents2`, `StateEvents3` | the simulator does not link, probably because the command, 8477 characters long, is cut off |
| `FourthOrder_AVRII_Discretized_Continuous` | the generated code for the clocks does not compile |
| `Bus_Fault`, `Example_1.Network3` | does not finish; the integrator fails at 0.54 s, also with minimal tearing |

Two `TwoAreaOld` and two `Discretization` examples used to start from a wrong solution, up to 14 pu, without a message. The cause was a missing
initial condition in `PSAT.Order4` (M74), not the tool.

## Changes in the library in round 2, against upstream

| Change | Upstream | Effect on the Dymola results |
|---|---|---|
| Solver tolerance 1e-6 in the examples | PR 520 | 16 examples move by 1 to 9.3 % (references, at a tenth of the tolerance; at 1e-6 itself 17, at most 9.2 %) |
| OpenCPS breaker: current sign, Complex constant | PR 519 | up to 120 % in the two examples whose breakers close |
| EXST1 limiter tests its input | PR 515, by the maintainers | up to 19 % in `StateEvents` and `StateEvents2` |
| AC7B, AC8B, ESST2A start values | PR 514, by the maintainers | none above 0.01 % |
| PI_No_Windup, PID_No_Windup: anti-windup | PR 517, by the maintainers | none above 0.01 % |
| Base voltages, literals, duplicate and start values | PR 521 | none |
| Documentation | not submitted, waits for PR 520 | none |

The three PRs by the maintainers replace our own versions since the references were stored. The nine examples that use those models
were run again in both tools, the other 60 results predate the replacement: Dymola stays within 0.001 % of the stored references. The tests of AC7B, AC8B, DC4B, ESST2A, EXST1,
EXST1Limits and PI_No_Windup agree between the tools within 0.01 %.

## Speed

CPU time in seconds.

| Example | Dymola | Impact |
|---|---|---|
| `StateEvents` | 63 | 585 |
| `StateEvents2` | 63 | 584 |
| `StateEvents3` | 8.9 | 163 |
| `Nordic44_Base_Case` | 3.0 | 143 |
| `Nordic44_Original_Case` | 2.0 | 98 |
| `Nordic44_Original_Case_Line_Opening` | 2.0 | 97 |
| `Nordic44_Original_Case_Bus_Fault` | 26 | over 2 h elapsed, not finished |
| `IEEEMicrogrid` | 48 | 16 |

The Nordic 44 models have 1294 states. Dymola solves them in DAE mode; without it, the base case takes 1050 s instead of about 2 s.
Impact solves them as an ODE, and each dense Jacobian by finite differences takes 15 to 24 s (M24). `IEEEMicrogrid` has a resonance of
5 kHz with almost no damping: CVode needed 136 s, Radau5ODE needs 16 s (M9).

## All cases

Deviation: largest distance between the tools over the documented variables of interest, checked in both directions, as a fraction of the
variable's range in Dymola (`compare_overview.py`). Two things make it milder than a plain difference:

- One output interval of slack in time, because events are sampled on either side. It hides part of a phase shift in a fast oscillation.
- The range counts as at least 1e-3 of the variable's largest value (or 1e-4), which applies to nearly constant variables.

CPU times are in seconds, Dymola's at a tenth of the tolerance. M numbers refer to `FINDINGS.md`.

| Example | Class | Variable | Deviation | rtol | Dymola CPU | Impact CPU | Note |
|---|---|---|---|---|---|---|---|
| AKD.System.AKD | agrees | bus_58563.v | 0.01% | 1e-06 | 0.202 | 0.175 |  |
| DAEMode.N44_Base_Case_Systems.Nordic44_Base_Case_StateEvents | agrees | genEventTest.gENSAL.SPEED | 0.01% | 1e-06 | 62.7 | 585 |  |
| DAEMode.N44_Base_Case_Systems.Nordic44_Base_Case_StateEvents2 | agrees | genEventTest.gENSAL.SPEED | 0.01% | 1e-06 | 63.2 | 584 |  |
| DAEMode.N44_Base_Case_Systems.Nordic44_Base_Case_StateEvents3 | agrees | genEventTest.eXST1_1.EFD | 0.02% | 1e-06 | 8.88 | 163 |  |
| DAEMode.N44_Original_Systems.Nordic44_Original_Case_Bus_Fault | no result |  |  | 1e-06 | 26.4 |  | not finished after 2 h, skipped (M24) |
| DAEMode.N44_Original_Systems.Nordic44_Original_Case_Line_Opening | agrees | G1_bus6500.gENSAL.SPEED | 0.00% | 1e-06 | 2.02 | 96.7 |  |
| DAEMode.SMIB_Examples.Example_1.Network1 | agrees | G1.order6.w | 0.00% | 1e-06 | 0.029 | 0.59 |  |
| DAEMode.SMIB_Examples.Example_1.Network2 | agrees | G1.order6.w | 0.00% | 1e-06 | 0.041 | 0.609 |  |
| DAEMode.SMIB_Examples.Example_1.Network3 | agrees | G1.gENSAL.SPEED | 0.03% | 1e-06 | 0.044 | 0.628 |  |
| DAEMode.SMIB_Examples.Example_1Mod.Network | agrees | G1.P | 0.10% | 1e-08 | 0.874 | 1.84 |  |
| DAEMode.SMIB_Examples.Example_2.Network | agrees | G1.order6.w | 0.00% | 1e-06 | 0.013 | 0.0775 |  |
| IEEE14.IEEE_14_Buses | agrees | B1.v | 0.00% | 1e-06 | 11.1 | 10.7 |  |
| IEEE9.IEEE_9_Buses | agrees | B7.v | 0.00% | 1e-06 | 0.527 | 2.67 |  |
| IEEE9.IEEE_9_Buses_Statcom | agrees | B8.v | 0.00% | 1e-06 | 0.668 | 2.82 |  |
| KundurSMIB.SMIB | agrees | B1.v | 0.46% | 1e-06 | 0.054 | 0.549 |  |
| KundurSMIB.SMIB_AVR | agrees | B1.v | 0.20% | 1e-06 | 0.402 | 1.71 |  |
| KundurSMIB.SMIB_AVR_PSS | agrees | G1.machine.delta | 0.00% | 1e-06 | 0.032 | 0.67 |  |
| LinearizationWithDelays.CompareDelayVariants | agrees | plantPadeDelay.PMECH | 0.10% | 1e-06 | 0.274 | 1.29 |  |
| LinearizationWithDelays.LinearVsNonlinear | agrees | yLinear[2].y | 0.07% | 1e-06 | 0.37 | 1.35 |  |
| LinearizationWithDelays.LinearVsNonlinearDeadband | agrees | yNonlinear[2] | 0.74% | 1e-06 | 0.365 | 5.02 |  |
| LinearizationWithDelays.PlantFixedDelay | agrees | PELEC | 0.00% | 1e-06 | 0.115 | 1.35 |  |
| LinearizationWithDelays.PlantPadeDelay | agrees | PELEC | 0.00% | 1e-06 | 0.119 | 1.43 |  |
| Microgrids.IEEEMicrogrid.IEEEMicrogrid | differs | Diesel.gENROE.SPEED | 2.31% | 1e-07 | 47.9 | 16.1 | Radau5ODE; one signal of 7e-5 pu, 1.2 % at 1e-8 (M9) |
| Microgrids.UniversityCampus.CampusA.CampusGridA | agrees | CTA.machine.EFD | 0.16% | 1e-06 | 8.72 | 0.868 |  |
| Microgrids.UniversityCampus.CampusA.GUnitTest.CTG1 | agrees | genUnit.machine.SPEED | 0.00% | 1e-06 | 0.185 | 1.02 |  |
| Microgrids.UniversityCampus.CampusA.GUnitTest.CTG2 | agrees | genUnit.machine.SPEED | 0.03% | 1e-06 | 0.367 | 1.13 |  |
| Microgrids.UniversityCampus.CampusA.GUnitTest.STG1 | agrees | genUnit.machine.SPEED | 0.00% | 1e-06 | 0.25 | 0.999 |  |
| Microgrids.UniversityCampus.CampusA.GUnitTest.STG2 | agrees | genUnit.machine.SPEED | 0.03% | 1e-06 | 0.247 | 0.992 |  |
| Microgrids.UniversityCampus.CampusB.CampusGridB | agrees | GT1.machine.EFD | 0.00% | 1e-06 | 21.6 | 1.1 |  |
| N44.Base_Case.Nordic44_Base_Case | agrees | G1_bus6500.gENSAL.SPEED | 0.01% | 1e-06 | 2.95 | 143 |  |
| N44.Original.Nordic44_Original_Case | agrees | G1_bus6500.gENSAL.SPEED | 0.00% | 1e-06 | 2.03 | 97.6 |  |
| NamsskoganGrid.Grid_Model | agrees | B11.v | 0.01% | 1e-06 | 17.3 | 10.5 |  |
| OpenCPS.Network | agrees | G2.gen.SPEED | 0.01% | 1e-06 | 0.103 | 0.139 |  |
| OpenCPS.Network_Expanded | agrees | B3.v | 0.04% | 1e-06 | 0.967 | 0.907 |  |
| OpenCPS.Network_Expanded_Noise | agrees | BG1.v | 0.19% | 1e-06 | 34.2 | 25 |  |
| PSATSystems.Discretization.FourthOrder_AVRII_Continuous | agrees | aVRTypeII.vf | 0.02% | 1e-06 | 0.021 | 0.0852 |  |
| PSATSystems.Discretization.FourthOrder_AVRII_Discrete | no result |  |  | 1e-06 | 1.01 |  | clocks, skipped (M7) |
| PSATSystems.Discretization.FourthOrder_AVRII_Discretized_Continuous | no result |  |  | 1e-06 | 1.2 |  | clocks, skipped (M7) |
| PSATSystems.ThreeArea.FifthOrder_AVRI | agrees | order3_2.w | 0.00% | 1e-06 | 0.857 | 1.29 |  |
| PSATSystems.ThreeArea.FifthOrder_AVRII | agrees | order2.w | 0.00% | 1e-06 | 0.3 | 0.149 |  |
| PSATSystems.ThreeArea.FifthOrder_AVRIII | agrees | order2.w | 0.00% | 1e-06 | 0.331 | 0.142 |  |
| PSATSystems.ThreeArea.FourthOrder_AVRI | agrees | order3_2.w | 0.00% | 1e-06 | 0.808 | 1.23 |  |
| PSATSystems.ThreeArea.FourthOrder_AVRII | agrees | order2.w | 0.00% | 1e-06 | 0.274 | 0.146 |  |
| PSATSystems.ThreeArea.FourthOrder_AVRIII | agrees | order2.w | 0.00% | 1e-06 | 0.304 | 0.144 |  |
| PSATSystems.ThreeArea.SixthOrder_AVRI | agrees | order3_2.w | 0.00% | 1e-06 | 0.847 | 1.32 |  |
| PSATSystems.ThreeArea.SixthOrder_AVRII | agrees | order2.w | 0.00% | 1e-06 | 0.279 | 0.142 |  |
| PSATSystems.ThreeArea.SixthOrder_AVRIII | agrees | order2.w | 0.00% | 1e-06 | 0.318 | 0.148 |  |
| PSATSystems.ThreeArea.ThirdOrder_AVRI | agrees | order2.w | 0.00% | 1e-06 | 0.307 | 0.14 |  |
| PSATSystems.ThreeArea.ThirdOrder_AVRII | agrees | order2.w | 0.00% | 1e-06 | 0.271 | 0.146 |  |
| PSATSystems.ThreeArea.ThirdOrder_AVRIII | agrees | order2.w | 0.00% | 1e-06 | 0.293 | 0.139 |  |
| PSATSystems.TwoArea.FifthOrder_AVRI | agrees | order3.w | 0.02% | 1e-06 | 0.46 | 0.237 |  |
| PSATSystems.TwoArea.FifthOrder_AVRII | agrees | order3.w | 0.02% | 1e-06 | 0.484 | 0.261 |  |
| PSATSystems.TwoArea.FourthOrder_AVRI | agrees | order4.w | 0.02% | 1e-06 | 0.449 | 0.262 |  |
| PSATSystems.TwoArea.FourthOrder_AVRII | agrees | order4.w | 0.01% | 1e-06 | 0.489 | 0.251 |  |
| PSATSystems.TwoArea.SixthOrder_AVRI | agrees | order3.w | 0.01% | 1e-06 | 0.66 | 0.245 |  |
| PSATSystems.TwoArea.SixthOrder_AVRII | agrees | order3.w | 0.01% | 1e-06 | 0.473 | 0.258 |  |
| PSATSystems.TwoArea.ThirdOrder_AVRI | agrees | order3_1.w | 0.04% | 1e-06 | 0.511 | 0.248 |  |
| PSATSystems.TwoArea.ThirdOrder_AVRII | agrees | order3_1.w | 0.02% | 1e-06 | 0.496 | 0.25 |  |
| PSATSystems.TwoAreaOld.FifthOrder_AVRI | agrees | order2.w | 0.02% | 1e-06 | 0.022 | 0.0752 |  |
| PSATSystems.TwoAreaOld.FifthOrder_AVRII | agrees | order2.w | 0.03% | 1e-06 | 0.025 | 0.0863 |  |
| PSATSystems.TwoAreaOld.FourthOrder_AVRI | agrees | order4.w | 0.01% | 1e-06 | 0.021 | 0.0778 |  |
| PSATSystems.TwoAreaOld.FourthOrder_AVRII | agrees | order4.w | 0.01% | 1e-06 | 0.022 | 0.0832 |  |
| PSATSystems.TwoAreaOld.SixthOrder_AVRI | agrees | order6.w | 0.01% | 1e-06 | 0.021 | 0.0794 |  |
| PSATSystems.TwoAreaOld.SixthOrder_AVRII | agrees | order6.w | 0.01% | 1e-06 | 0.022 | 0.0884 |  |
| PSATSystems.TwoAreaOld.ThirdOrder_AVRI | agrees | order3.w | 0.15% | 1e-06 | 0.031 | 0.0794 |  |
| PSATSystems.TwoAreaOld.ThirdOrder_AVRII | agrees | order3.w | 0.23% | 1e-06 | 0.028 | 0.0821 |  |
| RaPIdExperiments.Generator_Aggregation.Aggregated_system | agrees | gENROE.SPEED | 0.00% | 1e-06 | 0.022 | 0.101 |  |
| RaPIdExperiments.Generator_Aggregation.Reference_system | agrees | gENROE.SPEED | 0.00% | 1e-06 | 0.03 | 0.101 |  |
| RaPIdExperiments.Line_Aggregation.Reference_system | agrees | gENROE.SPEED | 0.00% | 1e-06 | 0.028 | 0.0928 |  |
| RaPIdExperiments.Mostar | agrees | sT5B.EFD | 0.00% | 1e-06 | 0.012 | 0.077 |  |
| SevenBus.Network | agrees | GEN3.iEESGO.SPEED | 0.08% | 1e-06 | 3.18 | 0.845 |  |
| Tutorial.Example_1.Example_1 | agrees | G1.machine.delta | 0.91% | 1e-06 | 0.054 | 0.739 |  |
| Tutorial.Example_2.Example_2 | agrees | G1.machine.delta | 0.00% | 1e-06 | 0.031 | 0.586 |  |
| Tutorial.Example_3.Example_3 | agrees | gen1.gen.delta | 0.01% | 1e-06 | 0.515 | 2.79 |  |
| Tutorial.Example_4.Experiments.SMIB | agrees | genunit.gENROE.SPEED | 0.01% | 1e-06 | 0.136 | 1.03 |  |
| Tutorial.Example_4.Experiments.SMIBVarLoad | agrees | genunit.gENROE.EFD | 0.33% | 1e-06 | 0.111 | 0.984 |  |
| TwoAreas.Two_Areas_PSAT | agrees | g3.order6_1.w | 0.01% | 1e-06 | 0.5 | 2.56 |  |
| TwoAreas.Two_Areas_PSSE | agrees | g4.gENSAL.SPEED | 0.00% | 1e-06 | 0.503 | 0.328 |  |
| TwoAreas.Two_Areas_PSSE_AVR | agrees | g1.g1.SPEED | 0.00% | 1e-06 | 2.01 | 0.664 |  |

Trajectories: `ReferenceResults/` (Dymola), `Impact/Overview/` (Impact; none for those without a result).
