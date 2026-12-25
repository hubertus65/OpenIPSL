# Library tests in Dymola, OpenModelica and Modelon Impact: overview

2026-12-25, after the fixes of round 4. All 232 runnable models of `OpenIPSL.Tests` on `dev/Impact`. Dymola 2027x (Dassl),
OpenModelica 1.27.1 (dassl) and Modelon Impact (CVode), MSL 4.0.0, relative tolerance 1e-6 or the model's own if tighter. The twelve
tests that ask for explicit Euler at 1e-5 s run with it in all three tools. The reference is Dymola at a tenth of the tolerance.

**Agreement is not verification.** The three tools read the same model, so they agree on its errors as well. 62 of the 231 tests of
2026-12-24 use only component classes that a comparison with PSAT or PSS/E covers (a search by name); of the 184 classes the tests use, 50 are covered.

## Result

| | Dymola | OpenModelica | Impact | Impact before the fixes |
|---|---|---|---|---|
| Result, compared with the reference | 229 references | 226 | 217 | 210 |
| - agrees within 1 % of the range | | 209 | 207 | 188 |
| - differs | | 17 | 6 | 18 |
| - differs, and a bus stays at zero voltage | | 0 | 4 | 4 |
| Runs, but there is no reference | 1 | 2 | 1 | 1 |
| No result | 2 | 4 | 14 | 20 |

In 191 tests all three agree; before the fixes it was 168 of 231. Dymola has no result for `IEEE13` (M45) and `WT_Test` of PSAT (M46).
It runs `PVD1` but trips the plant late (M54), so that result is not kept as a reference.

What the fixes changed: the compiled IEEE/CIGRE models (M34), the `WSIEG1` deadband (M33), the start of `GovHydroIEEE0` (M52), of the PSAT
motors (M48) and of the PowerFactory PV plant (M36, M37), the tap changer (M35), and the data of four tests or test bases (M31, M32, M40, M41).

## Why OpenModelica differs, 17 tests

| Tests | Cause |
|---|---|
| 4 | Output grid. OpenModelica stores a peak after an event at other instants. With ten times the output points it agrees |
| 3 | `GGOV1` with a transport lag shorter than the output interval (M51). Agrees with ten times the output points |
| 7 | Tolerance. Agrees at 1e-8 |
| 2 | Hidden state of `SimpleLagLim`, in `MNLEX2` and `PSSTypeI` (M39) |
| 1 | GE turbine start (M38) |

Three more agree only with `--tearingMethod=minimalTearing`, which the case list sets: `IEEE4`, `IEEE4_MonoTri`, `AVRTypeII_OEL_Test` (M50).
The checks with more output points and at 1e-8 are those of 2026-12-24; these tests did not change since.

## Why Impact differs, 10 tests, or has no result, 14 tests

| Tests | Cause |
|---|---|
| 11 | Second solution of the network after a fault, or no solution found there (M29, M42) |
| 3 | `REECA1` and a relay test stop during the voltage dip (M43) |
| 2 | Does not compile: `ESURRY` (M17), `WT4E1` (M47) |
| 3 | Tolerance: `TCSC_Test`, `Order3test2_TG`, and `SCRX9_vs_SCRX` in the difference of two bus voltages (range 0.003 pu). Agree at 1e-8 |
| 1 | A `when` with `reinit` that depends on the event iteration: bus frequency (M49) |
| 4 | Others: M39, M44, M45, M46 |

## Sensitive to the tolerance in Dymola

Four tests move by more than 1 % between 1e-6 and 1e-7, with the slack described below: `TCSC_Test` 3.3 %, `LoadTestZipJimma` 2.8 %, `Order5Type2test2_AVR` 1.9 %, and the
hidden state in `MNLEX2_SimpleLagLim` (M39).

The five tests annotated with Rkfix2 agree with Dassl within 0.02 % at the annotated step, with the same exception.

## All tests

Deviation: as in `OVERVIEW.md`, the largest distance from the reference over at most 12 variables per test, as a fraction of the range.
The variables are chosen by `select_variables.py`. Two rules make it milder: one output interval of slack in time, and a floor on the
range of a nearly constant variable. Without the slack, at the instants both results have, the only tests listed as agreeing that are more
than 1 % off are the two with a hidden `SimpleLagLim` state (M39); the CSV of `compare_overview.py` has both figures. M numbers refer to `FINDINGS.md`.

| Test | Dymola | OpenModelica | Impact | Cause |
|---|---|---|---|---|
| Banks.PSSE.CSVGN1 | reference | agrees 0.01% | agrees 0.01% |  |
| Branches.Generic.ULTC | reference | agrees 0.00% | agrees 0.00% |  |
| Branches.PSAT.PhaseShiftingTransformer_Test | reference | differs 1.51% | agrees 0.00% | OpenModelica, tolerance: agrees at 1e-8 |
| Branches.PSAT.ThreeWindingTransformer_Test | reference | agrees 0.46% | agrees 0.07% |  |
| Branches.PSAT.TwoWindingTransformer_Test | reference | agrees 0.00% | agrees 0.00% |  |
| Branches.PSSE.TwoWindingTransformer | reference | agrees 0.01% | agrees 0.01% |  |
| Buses.PVBus_SMIBPSAT | reference | agrees 0.00% | differs 1500.05% | M29 |
| Buses.PVBus_SMIBPSAT_SmoothFault | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.CGMES.ES.ExcSEXS | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.CGMES.TG.GovHydroIEEE0_Test | reference | agrees 0.01% | agrees 0.00% |  |
| Controls.IEEE_CIGRE.GFM.Components.EMTPTransformerZeroSeq | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.IEEE_CIGRE.GFM.Components.SmoothShortFault | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.IEEE_CIGRE.GFM.GFL_Fault | reference | agrees 0.08% | agrees 0.08% |  |
| Controls.IEEE_CIGRE.GFM.GFL_FaultPSCAD | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.IEEE_CIGRE.GFM.GFL_FaultRestart | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.IEEE_CIGRE.GFM.GFL_FrequencyStep | reference | agrees 0.04% | agrees 0.04% |  |
| Controls.IEEE_CIGRE.GFM.GFL_POCFault | reference | agrees 0.03% | agrees 0.03% |  |
| Controls.IEEE_CIGRE.GFM.GFL_PowerRamp | reference | agrees 0.04% | agrees 0.04% |  |
| Controls.IEEE_CIGRE.GFM.GFL_SteadyStart | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.IEEE_CIGRE.GFM.GFL_VoltageStep | reference | agrees 0.04% | agrees 0.04% |  |
| Controls.IEEE_CIGRE.GFM.GFM_EMTPFault | reference | agrees 0.04% | agrees 0.04% |  |
| Controls.IEEE_CIGRE.GFM.GFM_EMTPFull | reference | agrees 0.06% | agrees 0.06% |  |
| Controls.IEEE_CIGRE.Generated.GFM_GFL_IBR_PWM_Model.Examples.OpenLoop | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.IEEE_CIGRE.Generated.SCRX9.Examples.OpenLoop | reference | agrees, constant | agrees, constant |  |
| Controls.IEEE_CIGRE.SCRX9.SCRX9 | reference | agrees 0.01% | agrees 0.17% |  |
| Controls.IEEE_CIGRE.SCRX9.SCRX9_vs_SCRX | reference | agrees 0.11% | differs 1.64% | Impact tolerance: agrees at 1e-8 |
| Controls.PSAT.AVR.AVRTypeIII_BusFed_off | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSAT.AVR.AVRTypeIII_BusFed_on | reference | agrees 0.01% | agrees 0.00% |  |
| Controls.PSAT.AVR.AVRTypeII_LagLimWindupGuard | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.PSAT.AVR.AVRTypeII_SimpleLagLim | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.PSAT.AVR.AVRTypeII_Test | reference | agrees 0.02% | agrees 0.01% |  |
| Controls.PSAT.AVR.AVRTypeI_Test | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.PSAT.OEL.AVRTypeII_OEL_Test | reference | agrees 0.00% | agrees 0.02% |  |
| Controls.PSAT.PSS.PSSTypeIII_LagLimWindupGuard | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.PSAT.PSS.PSSTypeIII_SimpleLagLim | reference | agrees 0.01% | agrees 0.00% |  |
| Controls.PSAT.PSS.PSSTypeI_LagLimWindupGuard | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.PSAT.PSS.PSSTypeI_SimpleLagLim | reference | differs 8.77% | agrees 0.12% | M39, hidden state only (Impact 40 % at single instants) |
| Controls.PSAT.TG.TGTypeIII_test | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.PSAT.TG.TGTypeII_test | reference | agrees 0.01% | agrees 0.04% |  |
| Controls.PSAT.TG.TGTypeIV_test | reference | agrees 0.01% | agrees 0.02% |  |
| Controls.PSAT.TG.TGTypeI_test | reference | agrees 0.00% | agrees 0.02% |  |
| Controls.PSAT.TG.TGTypeVI_test | reference | agrees 0.02% | agrees 0.07% |  |
| Controls.PSAT.TG.TGTypeV_test | reference | agrees 0.01% | agrees 0.02% |  |
| Controls.PSSE.COMP.IEEEVC | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.ES.AC7B | reference | agrees 0.01% | agrees 0.04% |  |
| Controls.PSSE.ES.AC8B | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.ES.DC4B | reference | agrees 0.77% | agrees 0.01% |  |
| Controls.PSSE.ES.ESAC1A | reference | agrees 0.69% | agrees 0.01% |  |
| Controls.PSSE.ES.ESAC2A | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.ES.ESDC1A | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.ES.ESDC2A | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.ES.ESST1A | reference | agrees 0.83% | agrees 0.01% |  |
| Controls.PSSE.ES.ESST2A | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.ES.ESST4B | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.ES.ESURRY | reference | no result | no result | M17, M47 |
| Controls.PSSE.ES.EXAC1 | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.ES.EXAC2 | reference | agrees 0.44% | agrees 0.01% |  |
| Controls.PSSE.ES.EXBAS | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.ES.EXNI | reference | differs 4.19% | agrees 0.01% | OpenModelica, output grid: agrees with ten times the output points |
| Controls.PSSE.ES.EXST1 | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.ES.EXST1Limits | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.ES.IEEET1 | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.ES.IEEET2 | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.ES.IEEEX1 | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.ES.SCRX | reference | agrees 0.52% | agrees 0.01% |  |
| Controls.PSSE.ES.SEXS | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.ES.ST5B | reference | differs 8.65% | agrees 0.09% | OpenModelica, output grid: agrees with ten times the output points |
| Controls.PSSE.ES.URST5T | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.PSS.IEEEST | reference | differs 3.79% | agrees 0.12% | OpenModelica, output grid: agrees with ten times the output points |
| Controls.PSSE.PSS.PSS2A | reference | no result | agrees 0.02% | M47 |
| Controls.PSSE.PSS.PSS2B | reference | agrees 0.92% | agrees 0.01% |  |
| Controls.PSSE.Relays.TestFRQTPATLogic | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.PSSE.Relays.TestFRQTPATSyncGen | reference | agrees 0.01% | differs 23.78% | M49, frequency signal only |
| Controls.PSSE.Relays.TestVTGTPATGeneratorBreaker | reference | agrees 0.00% | no result | M43 |
| Controls.PSSE.Relays.TestVTGTPATLogic | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.PSSE.Relays.TestVTGTPATSyncGen | reference | agrees 0.02% | agrees 0.02% |  |
| Controls.PSSE.TG.GAST | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.TG.GGOV1 | reference | agrees 0.07% | agrees 0.02% |  |
| Controls.PSSE.TG.GGOV1DU | reference | agrees 0.02% | agrees 0.01% |  |
| Controls.PSSE.TG.GGOV1DUDroopGovernorOutput | reference | agrees 0.02% | agrees 0.01% |  |
| Controls.PSSE.TG.GGOV1DULoadLimit | reference | differs 1.46% | agrees 0.12% | M51 |
| Controls.PSSE.TG.GGOV1DUPade | reference | agrees 0.02% | agrees 0.01% |  |
| Controls.PSSE.TG.GGOV1DUTurbineRating | reference | agrees 0.09% | agrees 0.03% |  |
| Controls.PSSE.TG.GGOV1Diesel | reference | differs 1.41% | agrees 0.06% | M51 |
| Controls.PSSE.TG.GGOV1DroopValveStroke | reference | agrees 0.02% | agrees 0.01% |  |
| Controls.PSSE.TG.GGOV1LoadLimit | reference | differs 1.45% | agrees 0.12% | M51 |
| Controls.PSSE.TG.GGOV1Pade | reference | agrees 0.02% | agrees 0.01% |  |
| Controls.PSSE.TG.GGOV1TurbineRating | reference | agrees 0.04% | agrees 0.03% |  |
| Controls.PSSE.TG.HYGOV | reference | agrees 0.33% | agrees 0.25% |  |
| Controls.PSSE.TG.IEEEG1 | reference | agrees 0.04% | agrees 0.04% |  |
| Controls.PSSE.TG.IEEEG2 | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.TG.IEESGO | reference | agrees 0.18% | agrees 0.01% |  |
| Controls.PSSE.TG.TGOV1 | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.TG.WEHGOV | reference | agrees 0.07% | agrees 0.03% |  |
| Controls.PSSE.TG.WPIDHY | reference | agrees 0.02% | agrees 0.01% |  |
| Controls.PSSE.TG.WSIEG1 | reference | agrees 0.02% | agrees 0.01% |  |
| Controls.PSSE.UEL.MNLEX2 | reference | agrees 0.02% | agrees 0.02% |  |
| Controls.PSSE.UEL.MNLEX2_LagLimWindupGuard | reference | agrees 0.02% | agrees 0.02% |  |
| Controls.PSSE.UEL.MNLEX2_SimpleLagLim | reference | differs 60.21% | differs 60.21% | M39, hidden state only |
| Events.TestBreaker | reference | agrees 0.00% | agrees 0.00% |  |
| FACTS.PSAT.STATCOM_LagLimWindupGuard | reference | agrees 0.06% | agrees 0.10% |  |
| FACTS.PSAT.STATCOM_SimpleLagLim | reference | agrees 0.01% | agrees 0.06% |  |
| FACTS.PSAT.TCSC_LagLimWindupGuard | reference | agrees 0.01% | agrees 0.09% |  |
| FACTS.PSAT.TCSC_SimpleLagLim | reference | agrees 0.04% | agrees 0.07% |  |
| FACTS.PSAT.tcsc_alpha_4bus | reference | agrees 0.02% | agrees 0.02% |  |
| FACTS.STATCOM_Test | reference | agrees 0.00% | agrees 0.00% |  |
| FACTS.TCSC_Test | reference | differs 2.32% | differs 12.23% | sensitive: Dymola moves by 3.3 % between two tolerances; both agree at 1e-8 |
| GFCs.GFMs.REGFMA1.Components.BasicComponentsAndCntrlSchemes.LPFilt | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Components.BasicComponentsAndCntrlSchemes.PFdrpScheme | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Components.BasicComponentsAndCntrlSchemes.Pfbasic | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Components.BasicComponentsAndCntrlSchemes.QVqvflag0vflag0 | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Components.BasicComponentsAndCntrlSchemes.QVqvflag0vflag1 | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Components.BasicComponentsAndCntrlSchemes.QVqvflag1vflag0 | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Components.BasicComponentsAndCntrlSchemes.QVqvflag1vflag1 | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Components.CurrentLimiters.ClampCalc | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Components.CurrentLimiters.ClampLimitedVoltageCalc | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Components.CurrentLimiters.ClampOrVirtualResistorCalc | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Components.CurrentLimiters.CurrentLimValueCalc | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Components.CurrentLimiters.VReVdrop | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Components.CurrentLimiters.VSwithClampInGrid | reference | agrees 0.00% | zero voltage 1595.68% | M42 |
| GFCs.GFMs.REGFMA1.Components.CurrentLimiters.VSwithFCLInGrid | reference | agrees 0.00% | zero voltage 157.86% | M42 |
| GFCs.GFMs.REGFMA1.Components.CurrentLimiters.VSwithVReInGrid | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Components.CurrentLimiters.VirtualResistorCalc | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Components.CurrentLimiters.VirtualResistorLimitedVoltageCalc | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Components.PQLimitersAndCntrlSchemes.Plimiter | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Components.PQLimitersAndCntrlSchemes.Qlimiter | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.PNNL.Fault01s | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.PNNL.Fault05s | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.PNNL.Fault05sHI | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.PNNL.FreqStepDown | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.PNNL.FreqStepUp | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.PNNL.VoltStepDown | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.PNNL.VoltStepUp | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Variants.Light.CombiningComponents | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Variants.Light.ComponentEncapsulation | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLimsAndClamp.CombiningComponents | reference | agrees 0.10% | agrees 0.01% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLimsAndClamp.Fault | reference | agrees 0.00% | no result | M42 |
| GFCs.GFMs.REGFMA1.Variants.PQLimsAndFCL.CombiningComponents | reference | agrees 0.10% | agrees 0.01% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLimsAndFCL.FaultClamp | reference | agrees 0.00% | no result | M42 |
| GFCs.GFMs.REGFMA1.Variants.PQLimsAndFCL.FaultVirtualResistor | reference | agrees 0.00% | no result | M42 |
| GFCs.GFMs.REGFMA1.Variants.PQLimsAndVR.CombiningComponents | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLimsAndVR.Fault | reference | agrees 0.00% | agrees 0.01% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLims.CombiningComponents | reference | differs 3.39% | agrees 0.03% | OpenModelica, output grid: agrees with ten times the output points |
| GFCs.GFMs.REGFMA1.Variants.PQLims.ComponentEncapsulation | reference | agrees 0.00% | agrees 0.76% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLims.FlagsQV0V0 | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLims.FlagsQV0V1 | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLims.FlagsQV1V0 | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLims.FlagsQV1V1 | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Variants.REGFMA1.CombiningComponents | reference | agrees 0.10% | agrees 0.01% |  |
| GFCs.GFMs.REGFMA1.Variants.REGFMA1.FaultClamp | reference | agrees 0.00% | no result | M42 |
| GFCs.GFMs.REGFMA1.Variants.REGFMA1.FaultNoLimit | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Variants.REGFMA1.FaultSwitchClamp | reference | agrees 0.00% | no result | M42 |
| GFCs.GFMs.REGFMA1.Variants.REGFMA1.FaultSwitchVirtualResistor | reference | agrees 0.00% | no result | M42 |
| GFCs.GFMs.REGFMA1.Variants.REGFMA1.FaultVirtualResistor | reference | agrees 0.00% | zero voltage 574.55% | M42 |
| Loads.PSAT.LoadTestExpRecovery | reference | agrees 0.37% | agrees 0.17% |  |
| Loads.PSAT.LoadTestFreqDependent | reference | differs 1.19% | agrees 0.05% | OpenModelica, tolerance: agrees at 1e-8 |
| Loads.PSAT.LoadTestMixed | reference | agrees 0.18% | agrees 0.05% |  |
| Loads.PSAT.LoadTestPQ | reference | agrees 0.53% | agrees 0.36% |  |
| Loads.PSAT.LoadTestThLoad | reference | differs 1.24% | agrees 0.17% | OpenModelica, tolerance: agrees at 1e-8 |
| Loads.PSAT.LoadTestVoltDependant | reference | agrees 0.40% | agrees 0.07% |  |
| Loads.PSAT.LoadTestZip | reference | agrees 0.23% | agrees 0.15% |  |
| Loads.PSAT.LoadTestZipJimma | reference | differs 3.13% | agrees 0.20% | OpenModelica, tolerance: agrees at 1e-8; Dymola moves by 2.8 % too |
| Machines.PSAT.InductiveMotorIII_SIMBOpenline_Test | reference | agrees 0.00% | agrees 0.00% |  |
| Machines.PSAT.InductiveMotorI_SIMBOpenline_Test | reference | agrees 0.02% | agrees 0.03% |  |
| Machines.PSAT.InductiveMotorV_SIMBOpenline_Test | reference | agrees 0.00% | agrees 0.00% |  |
| Machines.PSAT.Order2test2 | reference | agrees 0.00% | agrees 0.00% |  |
| Machines.PSAT.Order2test2_perturbation | reference | agrees 0.04% | agrees 0.27% |  |
| Machines.PSAT.Order3test2 | reference | agrees 0.07% | agrees 0.94% |  |
| Machines.PSAT.Order3test2_AVR | reference | agrees 0.00% | agrees 0.01% |  |
| Machines.PSAT.Order3test2_TG | reference | agrees 0.16% | differs 1.44% | Impact tolerance: agrees at 1e-8 |
| Machines.PSAT.Order3test2_perturbation | reference | differs 1.19% | agrees 0.08% | OpenModelica, tolerance: agrees at 1e-8 |
| Machines.PSAT.Order4test2 | reference | agrees 0.00% | agrees 0.02% |  |
| Machines.PSAT.Order4test2_AVR | reference | agrees 0.03% | agrees 0.06% |  |
| Machines.PSAT.Order4test2_TG | reference | agrees 0.09% | agrees 0.12% |  |
| Machines.PSAT.Order4test2_perturbation | reference | agrees 0.41% | agrees 0.72% |  |
| Machines.PSAT.Order5Type2_AVR_SMIBPSAT | reference | agrees 0.02% | agrees 0.02% |  |
| Machines.PSAT.Order5Type2test2_AVR | reference | differs 1.41% | agrees 0.36% | OpenModelica, tolerance: agrees at 1e-8; Dymola moves by 1.9 % too |
| Machines.PSAT.Order5test2 | reference | agrees 0.02% | agrees 0.02% |  |
| Machines.PSAT.Order6test2 | reference | agrees 0.00% | agrees 0.01% |  |
| Machines.PSSE.CIM5 | reference | agrees 0.01% | agrees 0.01% |  |
| Machines.PSSE.CIM5Startup | reference | agrees 0.01% | agrees 0.01% |  |
| Machines.PSSE.CIM6 | reference | agrees 0.01% | no result | M44 |
| Machines.PSSE.CIM6Startup | reference | agrees 0.01% | agrees 0.01% |  |
| Machines.PSSE.GENCLS | reference | agrees 0.03% | agrees 0.07% |  |
| Machines.PSSE.GENROE | reference | agrees 0.01% | agrees 0.01% |  |
| Machines.PSSE.GENROU | reference | agrees 0.01% | agrees 0.01% |  |
| Machines.PSSE.GENSAE | reference | agrees 0.01% | agrees 0.01% |  |
| Machines.PSSE.GENSAL | reference | agrees 0.01% | agrees 0.01% |  |
| Machines.PSSE.GENTPJ | reference | agrees 0.02% | agrees 0.01% |  |
| NonElectrical.Continuous.LagLimWindupGuard | reference | agrees 0.00% | agrees 0.00% |  |
| NonElectrical.Continuous.PI_No_Windup | reference | agrees 0.00% | agrees 0.00% |  |
| NonElectrical.Nonlinear.Deadband2 | reference | agrees 0.00% | agrees 0.00% |  |
| Renewable.PSSE.BESSPlant | reference | agrees 0.28% | agrees 0.01% |  |
| Renewable.PSSE.PVPlant | reference | agrees 0.01% | agrees 0.01% |  |
| Renewable.PSSE.PVPlantSolarIrradiance | reference | agrees 0.01% | agrees 0.16% |  |
| Renewable.PSSE.UnitTests.REECA1.REECA1CurrentLimitCircle | reference | agrees 0.00% | agrees 0.00% |  |
| Renewable.PSSE.UnitTests.REECA1.REECA1CurrentLimitP | reference | agrees 0.00% | no result | M43 |
| Renewable.PSSE.UnitTests.REECA1.REECA1CurrentLimitQ | reference | agrees 0.34% | agrees 0.34% |  |
| Renewable.PSSE.UnitTests.REECA1.REECA1VoltageControl | reference | agrees 0.01% | agrees 0.02% |  |
| Renewable.PSSE.UnitTests.REECA1.REECA1VoltageControlP | reference | agrees 0.03% | agrees 0.01% |  |
| Renewable.PSSE.UnitTests.REECA1.REECA1VoltageDipInjection | reference | agrees 0.00% | agrees 0.00% |  |
| Renewable.PSSE.UnitTests.REECA1.REECA1VoltageDipTiqHold | reference | agrees 0.00% | no result | M43 |
| Renewable.PSSE.UnitTests.REECA1.REECA1VoltageQControl | reference | agrees 0.06% | agrees 0.08% |  |
| Renewable.PSSE.UnitTests.REECB1.REECB1VoltageControl | reference | agrees 0.01% | agrees 0.02% |  |
| Renewable.PSSE.UnitTests.REECB1.REECB1VoltageControlP | reference | agrees 0.03% | agrees 0.01% |  |
| Renewable.PSSE.UnitTests.REECB1.REECB1VoltageQControl | reference | agrees 0.11% | agrees 0.08% |  |
| Renewable.PSSE.UnitTests.REGCA1.REGCA1HighVoltage | reference | agrees 0.00% | agrees 0.00% |  |
| Renewable.PSSE.UnitTests.REGCA1.REGCA1HighVoltageInactive | reference | agrees 0.00% | agrees 0.00% |  |
| Renewable.PSSE.UnitTests.REGCA1.REGCA1IqRateLimit | reference | agrees 0.00% | agrees 0.01% |  |
| Renewable.PSSE.UnitTests.REGCA1.REGCA1IqRateLimitNeg | reference | agrees 0.00% | agrees 0.00% |  |
| Renewable.PSSE.UnitTests.REGCA1.REGCA1RampLimit | reference | agrees 0.00% | agrees 0.00% |  |
| Renewable.PSSE.WindPlant | reference | agrees 0.02% | agrees 0.00% |  |
| Solar.PSAT.SolarPQTest | reference | agrees 0.04% | agrees 0.12% |  |
| Solar.PSAT.SolarPVTest | reference | agrees 0.13% | agrees 0.13% |  |
| Solar.PowerFactory.DIgSILENT_PV | reference | agrees 0.00% | agrees 0.00% |  |
| Solar.PowerFactory.PVD1 | runs late | runs late | runs | M54: Dymola and OpenModelica trip late, Impact is right |
| Sources.SourcesBehindImpedance.VSource | reference | agrees 0.00% | agrees 0.00% |  |
| Sources.SourcesBehindImpedance.VSourceIO | reference | agrees 0.00% | agrees 0.00% |  |
| Sources.SourcesBehindImpedance.VSourceIO_StartFromExternal_using_RealExpression | reference | agrees 0.00% | agrees 0.00% |  |
| Sources.SourcesBehindImpedance.VSourceIO_StartFromExternal_using_VSIO_outputs | reference | agrees 0.00% | agrees 0.00% |  |
| Sources.SourcesWithRealInputs.CurrentSourceReImInputConstant | reference | agrees 0.03% | zero voltage 536.90% | M42 |
| Sources.SourcesWithRealInputs.VoltageSourceReImInputConstant | reference | agrees 0.00% | agrees 0.00% |  |
| Sources.SourcesWithRealInputs.VoltageSourceReImInputVaryImag | reference | agrees 0.01% | agrees 0.01% |  |
| Sources.SourcesWithRealInputs.VoltageSourceReImInputVaryReal | reference | agrees 0.00% | agrees 0.00% |  |
| Sources.SourcesWithRealInputs.VoltageSourceReImInputVaryRealAndImag | reference | agrees 0.01% | agrees 0.01% |  |
| ThreePhase.IEEE13 | no result | runs | no result | M45 |
| ThreePhase.IEEE4 | reference | agrees, constant | agrees, constant |  |
| ThreePhase.IEEE4_MonoTri | reference | agrees, constant | agrees, constant |  |
| Wind.GE.WT_Test | reference | differs 3.81% | agrees 0.03% | M38 |
| Wind.PSAT.WT_Test | no result | no result | no result | M46 |
| Wind.PSSE.WT4G.WT4E1 | reference | no result | no result | M47 |
| Wind.PSSE.WT4G.WT4G1 | reference | agrees 0.00% | agrees 0.00% |  |
