# Examples in Dymola and Modelon Impact: overview

Round 1, 2026-12-23. All 74 runnable models of `OpenIPSL.Examples` at upstream `d8b341e6`, without fixes, each run once
in Dymola 2027x (Dassl) and once in Modelon Impact (CVode), with MSL 4.0.0 and the settings of the model's `experiment` annotation.

**Nothing here is verified. No example is checked against PSS/E or PSAT, so both tools can be wrong, also where they agree.**

## Result

Dymola runs all 74. Impact gives a result for 62.

| Class | Cases | Meaning |
|---|---|---|
| agrees | 46 | within 1 % at the annotated tolerance |
| tolerance | 15 | 1 to 8 % apart at the annotated tolerance, at most 0.22 % at tight tolerance: solver error |
| wrong | 1 | `AKD`: Impact finds the solution with zero voltage and reports success |
| no result | 12 | 8 failures, 2 stopped at the time limit, 2 skipped because Impact does not support clocks |

No difference between two completed runs is left unexplained.

## Causes, by number of examples

| Cause | Examples | State |
|---|---|---|
| Loose or missing `Tolerance` (M2, M3) | 15 | Open: set a tighter tolerance in the examples |
| OpenCPS breaker, Complex = Integer (M5) | 3 | `fix/opencps-breaker-complex-zero` |
| EXST1 limiter tests its own output (M12) | 3 | `fix/exst1-limiter-condition`; changes Dymola results, PSS/E is the final check |
| AC7B start values (M6), then PI_No_Windup hold (M13) | 2 | `fix/ac7b-exciter-start-values` and `fix/pi-no-windup-reset-condition`, both needed |
| Time limit of 30 min in Impact | 2 | Being rerun with 2 h; time in the server's queue may count |
| Clocks (M7) | 2 | Skipped |
| PSS/E load at zero voltage (M10, M15) | 1 | Upstream PR 510 |

The fixes are local branches. Their own measurements are in the commit messages, not in the table below.

## Speed

The two `N44` base models take 145 and 216 s of CPU time in Impact and about 2 s in Dymola. `IEEEMicrogrid` takes 126 s
against 5 s. `CampusGridB` is the reverse: 2.5 s in Impact, 28 s in Dymola. Not investigated.

## All cases

Deviation: largest distance between the tools over the documented variables of interest, as a fraction of the variable's
range in Dymola, with one output interval of slack in time (`compare_overview.py`). "Tight" repeats both tools at a relative
tolerance of 1e-7 or 1e-2 times the annotated one, whichever is smaller. CPU times are in seconds. M numbers refer to `FINDINGS.md`.

| Example | Class | Variable | Deviation | Tight | rtol | Dymola CPU | Impact CPU | Note |
|---|---|---|---|---|---|---|---|---|
| AKD.System.AKD | wrong | bus_58563.angle |  |  | 1e-04 | 0.139 | 2.48 | zero voltage in Impact (M10, M15) |
| DAEMode.N44_Base_Case_Systems.Nordic44_Base_Case_StateEvents | no result |  |  |  | 5e-05 | 73.6 |  | stops at the fault, 1.05 s (M12) |
| DAEMode.N44_Base_Case_Systems.Nordic44_Base_Case_StateEvents2 | no result |  |  |  | 5e-05 | 69.6 |  | stops at the fault, 1.05 s (M12) |
| DAEMode.N44_Base_Case_Systems.Nordic44_Base_Case_StateEvents3 | no result |  |  |  | 5e-05 | 3.04 |  | stopped at the time limit |
| DAEMode.N44_Original_Systems.Nordic44_Original_Case_Bus_Fault | no result |  |  |  | 1e-04 | 26.1 |  | stopped at the time limit |
| DAEMode.N44_Original_Systems.Nordic44_Original_Case_Line_Opening | agrees | G1_bus6500.gENSAL.SPEED | 0.02% |  | 1e-06 | 2.98 | 149 |  |
| DAEMode.SMIB_Examples.Example_1Mod.Network | tolerance | G1.P | 3.04% | 0.07% | 1e-06 | 0.489 | 1.49 | from t = 7.076 s |
| DAEMode.SMIB_Examples.Example_1.Network1 | agrees | G1.order6.w | 0.00% |  | 1e-06 | 0.036 | 0.652 |  |
| DAEMode.SMIB_Examples.Example_1.Network2 | agrees | G1.order6.w | 0.01% |  | 1e-06 | 0.063 | 0.585 |  |
| DAEMode.SMIB_Examples.Example_1.Network3 | no result |  |  |  | 1e-06 | 0.048 |  | stops at 0.5 s (M12) |
| DAEMode.SMIB_Examples.Example_2.Network | agrees | G1.order6.v | 0.02% |  | 1e-04 | 0.011 | 0.0716 |  |
| IEEE14.IEEE_14_Buses | agrees | B1.v | 0.00% |  | 1e-06 | 11.5 | 13.4 |  |
| IEEE9.IEEE_9_Buses | agrees | B7.v | 0.00% |  | 1e-06 | 0.547 | 3.5 |  |
| IEEE9.IEEE_9_Buses_Statcom | agrees | B7.v | 0.00% |  | 1e-06 | 0.612 | 3.58 |  |
| KundurSMIB.SMIB | agrees | B1.v | 0.48% |  | 1e-06 | 0.048 | 0.595 |  |
| KundurSMIB.SMIB_AVR | agrees | B1.v | 0.27% |  | 1e-06 | 0.385 | 1.53 |  |
| KundurSMIB.SMIB_AVR_PSS | agrees | G1.machine.delta | 0.00% |  | 1e-06 | 0.034 | 0.672 |  |
| Microgrids.IEEEMicrogrid.IEEEMicrogrid | tolerance | Diesel.gENROE.SPEED | 5.13% | 0.22% | 1e-04 | 4.57 | 126 | from t = 0.8578 s |
| Microgrids.UniversityCampus.CampusA.CampusGridA | agrees | CTA.machine.SPEED | 0.54% |  | 1e-06 | 11.5 | 1.27 |  |
| Microgrids.UniversityCampus.CampusA.GUnitTest.CTG1 | agrees | genUnit.machine.SPEED | 0.08% |  | 1e-04 | 0.224 | 1.7 |  |
| Microgrids.UniversityCampus.CampusA.GUnitTest.CTG2 | no result |  |  |  | 1e-04 | 0.354 |  | does not compile (M6) |
| Microgrids.UniversityCampus.CampusA.GUnitTest.STG1 | agrees | genUnit.machine.SPEED | 1.00% |  | 1e-04 | 0.264 | 1.28 |  |
| Microgrids.UniversityCampus.CampusA.GUnitTest.STG2 | no result |  |  |  | 1e-04 | 0.252 |  | does not compile (M6) |
| Microgrids.UniversityCampus.CampusB.CampusGridB | tolerance | ST.baseMachine.SPEED | 8.26% | 0.04% | 1e-04 | 27.6 | 2.47 | from t = 0.36 s |
| N44.Base_Case.Nordic44_Base_Case | tolerance | G1_bus6500.gENSAL.SPEED | 2.04% | 0.01% | 1e-04 | 2.23 | 216 | from t = 4.24 s |
| N44.Original.Nordic44_Original_Case | tolerance | G1_bus6500.gENSAL.SPEED | 1.85% | 0.00% | 1e-04 | 1.6 | 145 | from t = 5.1 s |
| NamsskoganGrid.Grid_Model | agrees | B11.v | 0.01% |  | 1e-06 | 14.5 | 12.2 |  |
| OpenCPS.Network | no result |  |  |  | 1e-04 | 0.078 |  | does not compile (M5) |
| OpenCPS.Network_Expanded | no result |  |  |  | 1e-04 | 0.693 |  | does not compile (M5) |
| OpenCPS.Network_Expanded_Noise | no result |  |  |  | 1e-04 | 29 |  | does not compile (M5) |
| PSATSystems.Discretization.FourthOrder_AVRII_Continuous | tolerance | aVRTypeII.vf | 2.31% | 0.00% | 1e-04 | 0.013 | 0.0908 | from t = 17.36 s |
| PSATSystems.Discretization.FourthOrder_AVRII_Discrete | no result |  |  |  | 1e-03 | 0.748 |  | clocks, skipped (M7) |
| PSATSystems.Discretization.FourthOrder_AVRII_Discretized_Continuous | no result |  |  |  | 1e-04 | 0.908 |  | clocks, skipped (M7) |
| PSATSystems.ThreeArea.FifthOrder_AVRI | agrees | order3_2.w | 0.55% |  | 1e-04 | 0.696 | 1.25 |  |
| PSATSystems.ThreeArea.FifthOrder_AVRII | agrees | order2.w | 0.61% |  | 1e-04 | 0.158 | 0.134 |  |
| PSATSystems.ThreeArea.FifthOrder_AVRIII | agrees | order2.w | 0.34% |  | 1e-04 | 0.16 | 0.137 |  |
| PSATSystems.ThreeArea.FourthOrder_AVRI | agrees | order2.w | 0.44% |  | 1e-04 | 0.69 | 1.29 |  |
| PSATSystems.ThreeArea.FourthOrder_AVRII | agrees | order2.w | 0.57% |  | 1e-04 | 0.157 | 0.175 |  |
| PSATSystems.ThreeArea.FourthOrder_AVRIII | agrees | order2.w | 0.54% |  | 1e-04 | 0.185 | 0.144 |  |
| PSATSystems.ThreeArea.SixthOrder_AVRI | agrees | order3_2.w | 0.63% |  | 1e-04 | 0.7 | 1.28 |  |
| PSATSystems.ThreeArea.SixthOrder_AVRII | agrees | order2.w | 0.47% |  | 1e-04 | 0.152 | 0.136 |  |
| PSATSystems.ThreeArea.SixthOrder_AVRIII | agrees | order2.w | 0.39% |  | 1e-04 | 0.159 | 0.132 |  |
| PSATSystems.ThreeArea.ThirdOrder_AVRI | agrees | order2.w | 0.57% |  | 1e-04 | 0.167 | 0.134 |  |
| PSATSystems.ThreeArea.ThirdOrder_AVRII | agrees | order2.w | 0.62% |  | 1e-04 | 0.15 | 0.137 |  |
| PSATSystems.ThreeArea.ThirdOrder_AVRIII | agrees | order2.w | 0.54% |  | 1e-04 | 0.156 | 0.132 |  |
| PSATSystems.TwoAreaOld.FifthOrder_AVRI | tolerance | order2.w | 1.56% | 0.00% | 1e-04 | 0.011 | 0.0767 | from t = 10.4 s |
| PSATSystems.TwoAreaOld.FifthOrder_AVRII | agrees | order2.w | 0.72% |  | 1e-04 | 0.013 | 0.0768 |  |
| PSATSystems.TwoAreaOld.FourthOrder_AVRI | agrees | order4.w | 0.50% |  | 1e-04 | 0.012 | 0.0758 |  |
| PSATSystems.TwoAreaOld.FourthOrder_AVRII | agrees | order4.w | 0.52% |  | 1e-04 | 0.013 | 0.0784 |  |
| PSATSystems.TwoAreaOld.SixthOrder_AVRI | agrees | order6.w | 0.40% |  | 1e-04 | 0.011 | 0.0756 |  |
| PSATSystems.TwoAreaOld.SixthOrder_AVRII | agrees | order6.w | 0.60% |  | 1e-04 | 0.011 | 0.0777 |  |
| PSATSystems.TwoAreaOld.ThirdOrder_AVRI | tolerance | order3.w | 4.69% | 0.01% | 1e-04 | 0.014 | 0.0744 | from t = 15.96 s |
| PSATSystems.TwoAreaOld.ThirdOrder_AVRII | tolerance | order3.w | 7.11% | 0.03% | 1e-04 | 0.015 | 0.0791 | from t = 9.28 s |
| PSATSystems.TwoArea.FifthOrder_AVRI | tolerance | order3.w | 1.91% | 0.00% | 1e-04 | 0.254 | 0.228 | from t = 11.56 s |
| PSATSystems.TwoArea.FifthOrder_AVRII | tolerance | order3.w | 1.05% | 0.00% | 1e-04 | 0.32 | 0.227 | from t = 18 s |
| PSATSystems.TwoArea.FourthOrder_AVRI | tolerance | order4.w | 1.14% | 0.00% | 1e-04 | 0.244 | 0.244 | from t = 5.24 s |
| PSATSystems.TwoArea.FourthOrder_AVRII | agrees | order4.w | 0.88% |  | 1e-04 | 0.271 | 0.242 |  |
| PSATSystems.TwoArea.SixthOrder_AVRI | agrees | order3.w | 0.94% |  | 1e-04 | 0.245 | 0.258 |  |
| PSATSystems.TwoArea.SixthOrder_AVRII | agrees | order3.w | 0.67% |  | 1e-04 | 0.253 | 0.234 |  |
| PSATSystems.TwoArea.ThirdOrder_AVRI | tolerance | order3_1.w | 4.77% | 0.01% | 1e-04 | 0.268 | 0.224 | from t = 8.96 s |
| PSATSystems.TwoArea.ThirdOrder_AVRII | tolerance | order3_1.w | 4.26% | 0.00% | 1e-04 | 0.279 | 0.242 | from t = 18.28 s |
| RaPIdExperiments.Generator_Aggregation.Aggregated_system | agrees | gENROE.SPEED | 0.24% |  | 1e-04 | 0.018 | 0.105 |  |
| RaPIdExperiments.Generator_Aggregation.Reference_system | agrees | gENROE.SPEED | 0.31% |  | 1e-04 | 0.023 | 0.118 |  |
| RaPIdExperiments.Line_Aggregation.Reference_system | agrees | gENROE.SPEED | 0.00% |  | 1e-06 | 0.024 | 0.111 |  |
| RaPIdExperiments.Mostar | agrees | sT5B.EFD | 0.00% |  | 1e-06 | 0.009 | 0.0781 |  |
| SevenBus.Network | agrees | GEN3.iEESGO.SPEED | 0.34% |  | 1e-04 | 1.11 | 1.34 |  |
| Tutorial.Example_1.Example_1 | agrees | G1.machine.delta | 0.93% |  | 1e-06 | 0.047 | 0.651 |  |
| Tutorial.Example_2.Example_2 | agrees | B1.v | 0.00% |  | 1e-06 | 0.029 | 0.621 |  |
| Tutorial.Example_3.Example_3 | agrees | gen1.gen.delta | 0.03% |  | 1e-06 | 0.507 | 3.01 |  |
| Tutorial.Example_4.Experiments.SMIB | agrees | genunit.gENROE.SPEED | 0.03% |  | 1e-06 | 0.131 | 1.07 |  |
| Tutorial.Example_4.Experiments.SMIBVarLoad | agrees | genunit.gENROE.SPEED | 0.18% |  | 1e-06 | 0.118 | 1.11 |  |
| TwoAreas.Two_Areas_PSAT | agrees | g3.order6_1.w | 0.02% |  | 1e-06 | 0.502 | 2.55 |  |
| TwoAreas.Two_Areas_PSSE | tolerance | g4.gENSAL.SPEED | 7.81% | 0.00% | 1e-03 | 0.293 | 0.439 | from t = 3.64 s |
| TwoAreas.Two_Areas_PSSE_AVR | agrees | g2.g2.SPEED | 0.93% |  | 1e-03 | 0.884 | 0.656 |  |

Models with the DAEsolver flag ran in DAE mode in Dymola and as ODE in Impact. A missing `Tolerance` was taken as 1e-4 and a
missing `Interval` as 500 intervals; at most 5000 intervals were stored. Trajectories: `ReferenceResults/` (Dymola), `Impact/Overview/`.
