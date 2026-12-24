# Examples in Dymola and Modelon Impact: overview

Round 2, 2026-12-24. All 74 runnable models of `OpenIPSL.Examples` on `dev/Impact`: upstream `d8b341e6` with the changes listed
below. Dymola 2027x (Dassl) and Modelon Impact (CVode), MSL 4.0.0, relative tolerance 1e-6 (`Example_1Mod`: 1e-8). Dymola's
references are stored at a tenth of that. Round 1, without fixes and at the annotated tolerances, is in the git history of this file.

**Nothing here is verified. No example is checked against PSS/E or PSAT, so both tools can be wrong, also where they agree.**

## Result

Dymola runs all 74. Impact gives the same result for 69.

| Class | Round 1 | Round 2 | Meaning |
|---|---|---|---|
| agrees | 46 | 69 | within 1 % of the range; the largest deviation is 0.91 % |
| tolerance | 16 | 0 | solver error at loose tolerance |
| wrong | 1 | 2 | `AKD`, `Two_Areas_PSSE_AVR`: Impact finds a solution with zero voltage and reports success |
| no result | 11 | 3 | 2 use clocks, which Impact does not support; `Bus_Fault` does not finish in 2 h |

- **The two wrong cases** share one cause: the PSS/E load has a second solution at zero voltage (M15). With upstream PR 510, which is
  not in `dev/Impact`, both agree with Dymola within 0.01 %. Until then they are left out in Impact.
- `Two_Areas_PSSE_AVR` agreed in round 1, at 1e-3. Which solution Impact finds depends on the tolerance.

## Changes in the library, against upstream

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
| `StateEvents` | 63 | 1000 |
| `StateEvents2` | 63 | 988 |
| `StateEvents3` | 8.9 | 291 |
| `Nordic44_Base_Case` | 3.0 | 240 |
| `Nordic44_Original_Case_Line_Opening` | 2.0 | 148 |
| `Nordic44_Original_Case_Bus_Fault` | 26 | over 2 h elapsed, not finished |
| `IEEEMicrogrid` | 48 | 136 |
| `CampusGridB` | 30 | 1.4 |
| `CampusGridA` | 9.9 | 1.4 |

The Nordic 44 models have 1294 states. Dymola solves them in DAE mode; without it, the base case takes 1050 s instead of about 2 s.
Impact solves them as an ODE, and each dense Jacobian by finite differences takes 15 to 24 s (M24). The cause for `IEEEMicrogrid` is
not known (M9).

## All cases

Deviation: largest distance between the tools over the documented variables of interest, checked in both directions, as a fraction of the
variable's range in Dymola (`compare_overview.py`). Two things make it milder than a plain difference:

- One output interval of slack in time, because events are sampled on either side. It hides part of a phase shift in a fast oscillation.
- The range counts as at least 1e-3 of the variable's largest value (or 1e-4), which applies to nearly constant variables.

CPU times are in seconds, Dymola's at a tenth of the tolerance. M numbers refer to `FINDINGS.md`.

| Example | Class | Variable | Deviation | rtol | Dymola CPU | Impact CPU | Note |
|---|---|---|---|---|---|---|---|
| AKD.System.AKD | wrong |  |  | 1e-06 |  |  | zero voltage in Impact (M10, M15); run in round 1 |
| DAEMode.N44_Base_Case_Systems.Nordic44_Base_Case_StateEvents | agrees | genEventTest.gENSAL.SPEED | 0.01% | 1e-06 | 62.7 | 1000 |  |
| DAEMode.N44_Base_Case_Systems.Nordic44_Base_Case_StateEvents2 | agrees | genEventTest.gENSAL.SPEED | 0.01% | 1e-06 | 63.2 | 988 |  |
| DAEMode.N44_Base_Case_Systems.Nordic44_Base_Case_StateEvents3 | agrees | genEventTest.eXST1_1.EFD | 0.02% | 1e-06 | 8.88 | 291 |  |
| DAEMode.N44_Original_Systems.Nordic44_Original_Case_Bus_Fault | no result |  |  | 1e-06 | 26.4 |  | not finished after 2 h, skipped (M24) |
| DAEMode.N44_Original_Systems.Nordic44_Original_Case_Line_Opening | agrees | G1_bus6500.gENSAL.SPEED | 0.00% | 1e-06 | 2.02 | 148 |  |
| DAEMode.SMIB_Examples.Example_1Mod.Network | agrees | G1.P | 0.10% | 1e-08 | 0.874 | 1.91 |  |
| DAEMode.SMIB_Examples.Example_1.Network1 | agrees | G1.order6.w | 0.00% | 1e-06 | 0.029 | 0.614 |  |
| DAEMode.SMIB_Examples.Example_1.Network2 | agrees | G1.order6.w | 0.00% | 1e-06 | 0.041 | 0.593 |  |
| DAEMode.SMIB_Examples.Example_1.Network3 | agrees | G1.gENSAL.SPEED | 0.03% | 1e-06 | 0.044 | 1.06 |  |
| DAEMode.SMIB_Examples.Example_2.Network | agrees | G1.order6.w | 0.00% | 1e-06 | 0.013 | 0.0847 |  |
| IEEE14.IEEE_14_Buses | agrees | B1.v | 0.00% | 1e-06 | 11.1 | 10.5 |  |
| IEEE9.IEEE_9_Buses | agrees | B7.v | 0.00% | 1e-06 | 0.527 | 2.73 |  |
| IEEE9.IEEE_9_Buses_Statcom | agrees | B8.v | 0.00% | 1e-06 | 0.668 | 2.94 |  |
| KundurSMIB.SMIB | agrees | B1.v | 0.46% | 1e-06 | 0.054 | 0.622 |  |
| KundurSMIB.SMIB_AVR | agrees | B1.v | 0.20% | 1e-06 | 0.402 | 1.54 |  |
| KundurSMIB.SMIB_AVR_PSS | agrees | G1.machine.delta | 0.00% | 1e-06 | 0.032 | 0.569 |  |
| Microgrids.IEEEMicrogrid.IEEEMicrogrid | agrees | Diesel.gENROE.SPEED | 0.22% | 1e-06 | 47.9 | 136 |  |
| Microgrids.UniversityCampus.CampusA.CampusGridA | agrees | STGA.machine.SPEED | 0.44% | 1e-06 | 9.95 | 1.38 |  |
| Microgrids.UniversityCampus.CampusA.GUnitTest.CTG1 | agrees | genUnit.machine.SPEED | 0.00% | 1e-06 | 0.224 | 1.02 |  |
| Microgrids.UniversityCampus.CampusA.GUnitTest.CTG2 | agrees | genUnit.machine.SPEED | 0.01% | 1e-06 | 0.367 | 1.16 |  |
| Microgrids.UniversityCampus.CampusA.GUnitTest.STG1 | agrees | genUnit.machine.SPEED | 0.00% | 1e-06 | 0.284 | 1 |  |
| Microgrids.UniversityCampus.CampusA.GUnitTest.STG2 | agrees | genUnit.machine.SPEED | 0.01% | 1e-06 | 0.247 | 1.03 |  |
| Microgrids.UniversityCampus.CampusB.CampusGridB | agrees | GT1.machine.EFD | 0.09% | 1e-06 | 30.3 | 1.37 |  |
| N44.Base_Case.Nordic44_Base_Case | agrees | G1_bus6500.gENSAL.SPEED | 0.01% | 1e-06 | 2.95 | 240 |  |
| N44.Original.Nordic44_Original_Case | agrees | G1_bus6500.gENSAL.SPEED | 0.00% | 1e-06 | 2.03 | 148 |  |
| NamsskoganGrid.Grid_Model | agrees | B11.v | 0.01% | 1e-06 | 17.3 | 10.7 |  |
| OpenCPS.Network | agrees | G2.gen.SPEED | 0.02% | 1e-06 | 0.103 | 0.159 |  |
| OpenCPS.Network_Expanded | agrees | B3.v | 0.04% | 1e-06 | 0.967 | 1.39 |  |
| OpenCPS.Network_Expanded_Noise | agrees | BG1.v | 0.19% | 1e-06 | 34.2 | 27.8 |  |
| PSATSystems.Discretization.FourthOrder_AVRII_Continuous | agrees | aVRTypeII.vf | 0.02% | 1e-06 | 0.021 | 0.112 |  |
| PSATSystems.Discretization.FourthOrder_AVRII_Discrete | no result |  |  | 1e-06 | 1.01 |  | clocks, skipped (M7) |
| PSATSystems.Discretization.FourthOrder_AVRII_Discretized_Continuous | no result |  |  | 1e-06 | 1.2 |  | clocks, skipped (M7) |
| PSATSystems.ThreeArea.FifthOrder_AVRI | agrees | order3_2.w | 0.00% | 1e-06 | 0.857 | 1.3 |  |
| PSATSystems.ThreeArea.FifthOrder_AVRII | agrees | order2.w | 0.00% | 1e-06 | 0.3 | 0.171 |  |
| PSATSystems.ThreeArea.FifthOrder_AVRIII | agrees | order2.w | 0.00% | 1e-06 | 0.331 | 0.147 |  |
| PSATSystems.ThreeArea.FourthOrder_AVRI | agrees | order3_2.w | 0.00% | 1e-06 | 0.808 | 1.25 |  |
| PSATSystems.ThreeArea.FourthOrder_AVRII | agrees | order2.w | 0.00% | 1e-06 | 0.274 | 0.143 |  |
| PSATSystems.ThreeArea.FourthOrder_AVRIII | agrees | order2.w | 0.00% | 1e-06 | 0.304 | 0.145 |  |
| PSATSystems.ThreeArea.SixthOrder_AVRI | agrees | order3_2.w | 0.00% | 1e-06 | 0.847 | 1.31 |  |
| PSATSystems.ThreeArea.SixthOrder_AVRII | agrees | order2.w | 0.00% | 1e-06 | 0.279 | 0.149 |  |
| PSATSystems.ThreeArea.SixthOrder_AVRIII | agrees | order2.w | 0.00% | 1e-06 | 0.318 | 0.141 |  |
| PSATSystems.ThreeArea.ThirdOrder_AVRI | agrees | order2.w | 0.00% | 1e-06 | 0.307 | 0.143 |  |
| PSATSystems.ThreeArea.ThirdOrder_AVRII | agrees | order2.w | 0.00% | 1e-06 | 0.271 | 0.147 |  |
| PSATSystems.ThreeArea.ThirdOrder_AVRIII | agrees | order2.w | 0.00% | 1e-06 | 0.293 | 0.137 |  |
| PSATSystems.TwoAreaOld.FifthOrder_AVRI | agrees | order2.w | 0.02% | 1e-06 | 0.022 | 0.0821 |  |
| PSATSystems.TwoAreaOld.FifthOrder_AVRII | agrees | order2.w | 0.03% | 1e-06 | 0.025 | 0.0853 |  |
| PSATSystems.TwoAreaOld.FourthOrder_AVRI | agrees | order4.w | 0.01% | 1e-06 | 0.021 | 0.0809 |  |
| PSATSystems.TwoAreaOld.FourthOrder_AVRII | agrees | order4.w | 0.01% | 1e-06 | 0.022 | 0.099 |  |
| PSATSystems.TwoAreaOld.SixthOrder_AVRI | agrees | order6.w | 0.01% | 1e-06 | 0.021 | 0.078 |  |
| PSATSystems.TwoAreaOld.SixthOrder_AVRII | agrees | order6.w | 0.01% | 1e-06 | 0.022 | 0.0854 |  |
| PSATSystems.TwoAreaOld.ThirdOrder_AVRI | agrees | order3.w | 0.15% | 1e-06 | 0.031 | 0.0785 |  |
| PSATSystems.TwoAreaOld.ThirdOrder_AVRII | agrees | order3.w | 0.23% | 1e-06 | 0.028 | 0.0795 |  |
| PSATSystems.TwoArea.FifthOrder_AVRI | agrees | order3.w | 0.02% | 1e-06 | 0.46 | 0.274 |  |
| PSATSystems.TwoArea.FifthOrder_AVRII | agrees | order3.w | 0.02% | 1e-06 | 0.484 | 0.274 |  |
| PSATSystems.TwoArea.FourthOrder_AVRI | agrees | order4.w | 0.02% | 1e-06 | 0.449 | 0.257 |  |
| PSATSystems.TwoArea.FourthOrder_AVRII | agrees | order4.w | 0.01% | 1e-06 | 0.489 | 0.257 |  |
| PSATSystems.TwoArea.SixthOrder_AVRI | agrees | order3.w | 0.01% | 1e-06 | 0.66 | 0.25 |  |
| PSATSystems.TwoArea.SixthOrder_AVRII | agrees | order3.w | 0.01% | 1e-06 | 0.473 | 0.263 |  |
| PSATSystems.TwoArea.ThirdOrder_AVRI | agrees | order3_1.w | 0.04% | 1e-06 | 0.511 | 0.256 |  |
| PSATSystems.TwoArea.ThirdOrder_AVRII | agrees | order3_1.w | 0.02% | 1e-06 | 0.496 | 0.266 |  |
| RaPIdExperiments.Generator_Aggregation.Aggregated_system | agrees | gENROE.SPEED | 0.00% | 1e-06 | 0.022 | 0.111 |  |
| RaPIdExperiments.Generator_Aggregation.Reference_system | agrees | gENROE.SPEED | 0.00% | 1e-06 | 0.03 | 0.134 |  |
| RaPIdExperiments.Line_Aggregation.Reference_system | agrees | gENROE.SPEED | 0.00% | 1e-06 | 0.028 | 0.123 |  |
| RaPIdExperiments.Mostar | agrees | sT5B.EFD | 0.00% | 1e-06 | 0.012 | 0.0821 |  |
| SevenBus.Network | agrees | GEN3.iEESGO.SPEED | 0.08% | 1e-06 | 3.18 | 1.23 |  |
| Tutorial.Example_1.Example_1 | agrees | G1.machine.delta | 0.91% | 1e-06 | 0.054 | 0.621 |  |
| Tutorial.Example_2.Example_2 | agrees | G1.machine.delta | 0.00% | 1e-06 | 0.031 | 0.579 |  |
| Tutorial.Example_3.Example_3 | agrees | gen1.gen.delta | 0.01% | 1e-06 | 0.515 | 2.67 |  |
| Tutorial.Example_4.Experiments.SMIB | agrees | genunit.gENROE.SPEED | 0.01% | 1e-06 | 0.136 | 1.12 |  |
| Tutorial.Example_4.Experiments.SMIBVarLoad | agrees | genunit.gENROE.EFD | 0.05% | 1e-06 | 0.111 | 1.1 |  |
| TwoAreas.Two_Areas_PSAT | agrees | g3.order6_1.w | 0.01% | 1e-06 | 0.5 | 2.43 |  |
| TwoAreas.Two_Areas_PSSE | agrees | g4.gENSAL.SPEED | 0.00% | 1e-06 | 0.503 | 0.447 |  |
| TwoAreas.Two_Areas_PSSE_AVR | wrong |  |  | 1e-06 |  |  | zero voltage at bus 9 in Impact from the fault at 3 s (M15) |

Trajectories: `ReferenceResults/` (Dymola), `Impact/Overview/` (Impact; none for the wrong cases and those without a result).
