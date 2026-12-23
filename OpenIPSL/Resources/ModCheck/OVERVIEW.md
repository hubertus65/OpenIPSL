# Examples in Dymola and Modelon Impact: overview

Round 1, 2026-12-23. All 74 runnable models of `OpenIPSL.Examples` at upstream `d8b341e6`, without fixes, each run once
in Dymola 2027x (Dassl) and once in Modelon Impact (CVode), with MSL 4.0.0 and the settings of the model's `experiment` annotation.

**Nothing here is verified. No example is checked against PSS/E or PSAT, so both tools can be wrong, also where they agree.**

## Result

Dymola runs all 74. Impact gives a result for 63.

| Class | Cases | Meaning |
|---|---|---|
| agrees | 46 | within 1 % at the annotated tolerance |
| tolerance | 16 | 1 to 13 % apart at the annotated tolerance, at most 0.22 % at tight tolerance: solver error |
| wrong | 1 | `AKD`: Impact finds the solution with zero voltage and reports success |
| no result | 11 | 8 failures, 1 stopped at the time limit, 2 skipped because Impact does not support clocks |

No difference between two completed runs is left unexplained.

**In the tolerance class, Dymola is mostly the less accurate side.** Against Dymola at tight tolerance, the annotated Dymola run is
more than 1 % off in 14 of the 16 cases (at most 9.3 %), the annotated Impact run in 4 (at most 4.0 %).
The stored Dymola trajectories of these cases are therefore poor references until the tolerance is tightened.

## Causes, by number of examples

| Cause | Examples | State |
|---|---|---|
| Loose or missing `Tolerance` (M2, M3) | 15 | Open: set a tighter tolerance in the examples |
| Sensitive example, loses synchronism (M23) | 1 | `Example_1Mod`: 13 % at the annotated 1e-6, 0.15 % at 1e-8 |
| OpenCPS breaker, Complex = Integer (M5) | 3 | `fix/opencps-breaker-complex-zero` |
| EXST1 limiter tests its own output (M12) | 3 | `fix/exst1-limiter-condition`; changes Dymola results, PSS/E is the final check. `StateEvents2` was run with it in Impact only to 1.6 s |
| AC7B start values (M6), then PI_No_Windup hold (M13) | 2 | `fix/ac7b-exciter-start-values` and `fix/pi-no-windup-reset-condition`, both needed |
| Too slow in Impact (M24) | 1 | Open: `Bus_Fault` reached 4.35 of 10 s in 2 h |
| Clocks (M7) | 2 | Skipped |
| PSS/E load at zero voltage (M10, M15) | 1 | Upstream PR 510 |

One more error does not show as a difference between the tools: the closed OpenCPS breaker does not conserve current (M14), so
`Network_Expanded` and `Network_Expanded_Noise` are wrong in Dymola from 12.56 s. `fix/opencps-breaker-current-sign`, on top of the M5 fix.

The fixes are local branches. Their own measurements are in the commit messages, not in the table below. Once accepted, the Dymola
references of `StateEvents`, `StateEvents2`, `Network3`, `Network_Expanded` and `Network_Expanded_Noise` have to be stored again.

## Speed

CPU time in seconds. The cause is not investigated (M9, M24).

| Example | Dymola | Impact |
|---|---|---|
| N44 `StateEvents3` | 3 | 1887 |
| N44 `Bus_Fault` | 26 | over 2 h elapsed, not finished |
| `Nordic44_Base_Case` | 2 | 216 |
| N44 `Line_Opening` | 3 | 149 |
| `Nordic44_Original_Case` | 2 | 145 |
| `IEEEMicrogrid` | 5 | 126 |
| `CampusGridB` | 28 | 2.5 |
| `CampusGridA` | 11.5 | 1.3 |

## All cases

Deviation: largest distance between the tools over the documented variables of interest, checked in both directions, as a fraction of the
variable's range in Dymola (`compare_overview.py`). Two things make it milder than a plain difference:

- One output interval of slack in time, because events are sampled on either side. It hides part of a phase shift in a fast oscillation.
- The range counts as at least 1e-3 of the variable's largest value (or 1e-4). This applies to 10 nearly constant variables; the
  `SPEED` of `CampusGridB`, for example, is 14.8 % of its true range apart, not 8.3 %.

"Tight" repeats both tools at a relative tolerance of 1e-7 or 1e-2 times the annotated one, whichever is smaller.
CPU times are in seconds. M numbers refer to `FINDINGS.md`.

| Example | Class | Variable | Deviation | Tight | rtol | Dymola CPU | Impact CPU | Note |
|---|---|---|---|---|---|---|---|---|
| AKD.System.AKD | wrong | bus_58563.angle |  |  | 1e-04 | 0.139 | 2.48 | zero voltage in Impact (M10, M15) |
| DAEMode.N44_Base_Case_Systems.Nordic44_Base_Case_StateEvents | no result |  |  |  | 5e-05 | 73.6 |  | stops at the fault, 1.05 s (M12) |
| DAEMode.N44_Base_Case_Systems.Nordic44_Base_Case_StateEvents2 | no result |  |  |  | 5e-05 | 69.6 |  | stops at the fault, 1.05 s (M12) |
| DAEMode.N44_Base_Case_Systems.Nordic44_Base_Case_StateEvents3 | agrees | genEventTest.eXST1_1.EFD | 0.02% |  | 5e-05 | 3.04 | 1.89e+03 |  |
| DAEMode.N44_Original_Systems.Nordic44_Original_Case_Bus_Fault | no result |  |  |  | 1e-04 | 26.1 |  | 4.35 of 10 s after 2 h (M24) |
| DAEMode.N44_Original_Systems.Nordic44_Original_Case_Line_Opening | agrees | G1_bus6500.gENSAL.SPEED | 0.04% |  | 1e-06 | 2.98 | 149 |  |
| DAEMode.SMIB_Examples.Example_1Mod.Network | tolerance | G1.P | 13.15% | 0.15% | 1e-06 | 0.489 | 1.49 | from t = 7.018 s |
| DAEMode.SMIB_Examples.Example_1.Network1 | agrees | G1.order6.w | 0.00% |  | 1e-06 | 0.036 | 0.652 |  |
| DAEMode.SMIB_Examples.Example_1.Network2 | agrees | G1.order6.w | 0.01% |  | 1e-06 | 0.063 | 0.585 |  |
| DAEMode.SMIB_Examples.Example_1.Network3 | no result |  |  |  | 1e-06 | 0.048 |  | stops at 0.5 s (M12) |
| DAEMode.SMIB_Examples.Example_2.Network | agrees | G1.order6.w | 0.18% |  | 1e-04 | 0.011 | 0.0716 |  |
| IEEE14.IEEE_14_Buses | agrees | B1.v | 0.00% |  | 1e-06 | 11.5 | 13.4 |  |
| IEEE9.IEEE_9_Buses | agrees | B7.v | 0.00% |  | 1e-06 | 0.547 | 3.5 |  |
| IEEE9.IEEE_9_Buses_Statcom | agrees | B7.v | 0.00% |  | 1e-06 | 0.612 | 3.58 |  |
| KundurSMIB.SMIB | agrees | B1.v | 0.68% |  | 1e-06 | 0.048 | 0.595 |  |
| KundurSMIB.SMIB_AVR | agrees | B1.v | 0.37% |  | 1e-06 | 0.385 | 1.53 |  |
| KundurSMIB.SMIB_AVR_PSS | agrees | G1.machine.delta | 0.00% |  | 1e-06 | 0.034 | 0.672 |  |
| Microgrids.IEEEMicrogrid.IEEEMicrogrid | tolerance | Diesel.gENROE.SPEED | 6.45% | 0.22% | 1e-04 | 4.57 | 126 | from t = 0.2 s |
| Microgrids.UniversityCampus.CampusA.CampusGridA | agrees | CTA.machine.SPEED | 0.70% |  | 1e-06 | 11.5 | 1.27 |  |
| Microgrids.UniversityCampus.CampusA.GUnitTest.CTG1 | agrees | genUnit.machine.SPEED | 0.10% |  | 1e-04 | 0.224 | 1.7 |  |
| Microgrids.UniversityCampus.CampusA.GUnitTest.CTG2 | no result |  |  |  | 1e-04 | 0.354 |  | does not compile (M6) |
| Microgrids.UniversityCampus.CampusA.GUnitTest.STG1 | tolerance | genUnit.machine.SPEED | 1.01% | 0.00% | 1e-04 | 0.264 | 1.28 | from t = 2.826 s |
| Microgrids.UniversityCampus.CampusA.GUnitTest.STG2 | no result |  |  |  | 1e-04 | 0.252 |  | does not compile (M6) |
| Microgrids.UniversityCampus.CampusB.CampusGridB | tolerance | ST.baseMachine.SPEED | 8.26% | 0.04% | 1e-04 | 27.6 | 2.47 | from t = 0.34 s |
| N44.Base_Case.Nordic44_Base_Case | tolerance | G1_bus6500.gENSAL.SPEED | 2.04% | 0.01% | 1e-04 | 2.23 | 216 | from t = 4.22 s |
| N44.Original.Nordic44_Original_Case | tolerance | G1_bus6500.gENSAL.SPEED | 1.98% | 0.00% | 1e-04 | 1.6 | 145 | from t = 5.08 s |
| NamsskoganGrid.Grid_Model | agrees | B11.v | 0.01% |  | 1e-06 | 14.5 | 12.2 |  |
| OpenCPS.Network | no result |  |  |  | 1e-04 | 0.078 |  | does not compile (M5) |
| OpenCPS.Network_Expanded | no result |  |  |  | 1e-04 | 0.693 |  | does not compile (M5) |
| OpenCPS.Network_Expanded_Noise | no result |  |  |  | 1e-04 | 29 |  | does not compile (M5) |
| PSATSystems.Discretization.FourthOrder_AVRII_Continuous | tolerance | aVRTypeII.vf | 2.31% | 0.00% | 1e-04 | 0.013 | 0.0908 | from t = 17.36 s |
| PSATSystems.Discretization.FourthOrder_AVRII_Discrete | no result |  |  |  | 1e-03 | 0.748 |  | clocks, skipped (M7) |
| PSATSystems.Discretization.FourthOrder_AVRII_Discretized_Continuous | no result |  |  |  | 1e-04 | 0.908 |  | clocks, skipped (M7) |
| PSATSystems.ThreeArea.FifthOrder_AVRI | agrees | order2.w | 0.61% |  | 1e-04 | 0.696 | 1.25 |  |
| PSATSystems.ThreeArea.FifthOrder_AVRII | agrees | order2.w | 0.62% |  | 1e-04 | 0.158 | 0.134 |  |
| PSATSystems.ThreeArea.FifthOrder_AVRIII | agrees | order2.w | 0.45% |  | 1e-04 | 0.16 | 0.137 |  |
| PSATSystems.ThreeArea.FourthOrder_AVRI | agrees | order2.w | 0.44% |  | 1e-04 | 0.69 | 1.29 |  |
| PSATSystems.ThreeArea.FourthOrder_AVRII | agrees | order2.w | 0.57% |  | 1e-04 | 0.157 | 0.175 |  |
| PSATSystems.ThreeArea.FourthOrder_AVRIII | agrees | order2.w | 0.57% |  | 1e-04 | 0.185 | 0.144 |  |
| PSATSystems.ThreeArea.SixthOrder_AVRI | agrees | order2.w | 0.67% |  | 1e-04 | 0.7 | 1.28 |  |
| PSATSystems.ThreeArea.SixthOrder_AVRII | agrees | order2.w | 0.47% |  | 1e-04 | 0.152 | 0.136 |  |
| PSATSystems.ThreeArea.SixthOrder_AVRIII | agrees | order2.w | 0.50% |  | 1e-04 | 0.159 | 0.132 |  |
| PSATSystems.ThreeArea.ThirdOrder_AVRI | agrees | order2.w | 0.67% |  | 1e-04 | 0.167 | 0.134 |  |
| PSATSystems.ThreeArea.ThirdOrder_AVRII | agrees | order2.w | 0.68% |  | 1e-04 | 0.15 | 0.137 |  |
| PSATSystems.ThreeArea.ThirdOrder_AVRIII | agrees | order2.w | 0.63% |  | 1e-04 | 0.156 | 0.132 |  |
| PSATSystems.TwoAreaOld.FifthOrder_AVRI | tolerance | order2.w | 1.67% | 0.01% | 1e-04 | 0.011 | 0.0767 | from t = 9.92 s |
| PSATSystems.TwoAreaOld.FifthOrder_AVRII | agrees | order2.w | 0.80% |  | 1e-04 | 0.013 | 0.0768 |  |
| PSATSystems.TwoAreaOld.FourthOrder_AVRI | agrees | order4.w | 0.50% |  | 1e-04 | 0.012 | 0.0758 |  |
| PSATSystems.TwoAreaOld.FourthOrder_AVRII | agrees | order4.w | 0.52% |  | 1e-04 | 0.013 | 0.0784 |  |
| PSATSystems.TwoAreaOld.SixthOrder_AVRI | agrees | order6.w | 0.40% |  | 1e-04 | 0.011 | 0.0756 |  |
| PSATSystems.TwoAreaOld.SixthOrder_AVRII | agrees | order6.w | 0.60% |  | 1e-04 | 0.011 | 0.0777 |  |
| PSATSystems.TwoAreaOld.ThirdOrder_AVRI | tolerance | order3.w | 5.56% | 0.01% | 1e-04 | 0.014 | 0.0744 | from t = 14.84 s |
| PSATSystems.TwoAreaOld.ThirdOrder_AVRII | tolerance | order3.w | 8.18% | 0.03% | 1e-04 | 0.015 | 0.0791 | from t = 8.16 s |
| PSATSystems.TwoArea.FifthOrder_AVRI | tolerance | order3.w | 1.91% | 0.01% | 1e-04 | 0.254 | 0.228 | from t = 11.52 s |
| PSATSystems.TwoArea.FifthOrder_AVRII | tolerance | order3.w | 1.09% | 0.01% | 1e-04 | 0.32 | 0.227 | from t = 14.12 s |
| PSATSystems.TwoArea.FourthOrder_AVRI | tolerance | order4.w | 1.14% | 0.00% | 1e-04 | 0.244 | 0.244 | from t = 5.24 s |
| PSATSystems.TwoArea.FourthOrder_AVRII | agrees | order4.w | 0.88% |  | 1e-04 | 0.271 | 0.242 |  |
| PSATSystems.TwoArea.SixthOrder_AVRI | agrees | order3.w | 0.97% |  | 1e-04 | 0.245 | 0.258 |  |
| PSATSystems.TwoArea.SixthOrder_AVRII | agrees | order3.w | 0.67% |  | 1e-04 | 0.253 | 0.234 |  |
| PSATSystems.TwoArea.ThirdOrder_AVRI | tolerance | order3_1.w | 4.98% | 0.03% | 1e-04 | 0.268 | 0.224 | from t = 8.96 s |
| PSATSystems.TwoArea.ThirdOrder_AVRII | tolerance | order3_1.w | 4.64% | 0.01% | 1e-04 | 0.279 | 0.242 | from t = 14.6 s |
| RaPIdExperiments.Generator_Aggregation.Aggregated_system | agrees | gENROE.SPEED | 0.24% |  | 1e-04 | 0.018 | 0.105 |  |
| RaPIdExperiments.Generator_Aggregation.Reference_system | agrees | gENROE.SPEED | 0.31% |  | 1e-04 | 0.023 | 0.118 |  |
| RaPIdExperiments.Line_Aggregation.Reference_system | agrees | gENROE.SPEED | 0.00% |  | 1e-06 | 0.024 | 0.111 |  |
| RaPIdExperiments.Mostar | agrees | sT5B.EFD | 0.00% |  | 1e-06 | 0.009 | 0.0781 |  |
| SevenBus.Network | agrees | GEN3.iEESGO.SPEED | 0.34% |  | 1e-04 | 1.11 | 1.34 |  |
| Tutorial.Example_1.Example_1 | agrees | B1.v | 0.96% |  | 1e-06 | 0.047 | 0.651 |  |
| Tutorial.Example_2.Example_2 | agrees | G1.machine.delta | 0.00% |  | 1e-06 | 0.029 | 0.621 |  |
| Tutorial.Example_3.Example_3 | agrees | gen1.gen.delta | 0.03% |  | 1e-06 | 0.507 | 3.01 |  |
| Tutorial.Example_4.Experiments.SMIB | agrees | genunit.gENROE.SPEED | 0.03% |  | 1e-06 | 0.131 | 1.07 |  |
| Tutorial.Example_4.Experiments.SMIBVarLoad | agrees | genunit.gENROE.SPEED | 0.18% |  | 1e-06 | 0.118 | 1.11 |  |
| TwoAreas.Two_Areas_PSAT | agrees | g3.order6_1.w | 0.02% |  | 1e-06 | 0.502 | 2.55 |  |
| TwoAreas.Two_Areas_PSSE | tolerance | g4.gENSAL.SPEED | 7.81% | 0.00% | 1e-03 | 0.293 | 0.439 | from t = 3.64 s |
| TwoAreas.Two_Areas_PSSE_AVR | agrees | g2.g2.SPEED | 0.94% |  | 1e-03 | 0.884 | 0.656 |  |

Models with the DAEsolver flag ran in DAE mode in Dymola and as ODE in Impact. A missing `Tolerance` was taken as 1e-4 and a
missing `Interval` as 500 intervals; at most 5000 intervals were stored. Trajectories: `ReferenceResults/` (Dymola), `Impact/Overview/`.
