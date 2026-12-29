# Library tests in Dymola, OpenModelica and Modelon Impact: overview

2026-12-28, after round 6; OpenModelica run again in 1.28.0 on 2026-12-29. All 274 runnable models of `OpenIPSL.Tests` on `dev/Impact`, which has the maintainer's open pull requests
and our fixes up to round 6. Dymola 2027x (Dassl), OpenModelica 1.28.0 (dassl; `EXST1`: ida) and Modelon Impact (CVode), MSL 4.0.0, relative
tolerance 1e-6 or the model's own if tighter. The tests that ask for explicit Euler at 1e-5 s run with it in all three tools. The
reference is Dymola at a tenth of the tolerance.

**Agreement is not verification.** The three tools read the same model, so they agree on its errors as well. The comparison with PSAT and
PSS/E is a separate set of 186 unit tests; on this state all of them pass in Dymola, in Impact and in OpenModelica 1.28.0.

## Result

| | Dymola | OpenModelica 1.28.0 | OpenModelica 1.27.1 | Impact | Impact, round 5 |
|---|---|---|---|---|---|
| Tests | 274 | 274 | 274 | 274 | 271 |
| Agrees with the reference within 1 % of the range | 274 references | 254 | 256 | 263 | 260 |
| Differs | | 20 | 18 | 10 | 10 |
| No result | 0 | 0 | 0 | 1 | 1 |

In 247 tests all three agree (249 with OpenModelica 1.27.1). Three tests are new: `TestBusFrequencyTwoSteps`, `ElmVac60Hz` and `PV_PlantZeroPower`.

Four tests have other results than in round 5, on purpose. `WT_Test` and `WT_GustTest` of GE now start at their power flow and hold their
reactive power (M59). `ThreeWindingTransformer_Test` and `TwoWindingTransformer_Test` run at the power of their data, a hundred times more
than before (M75). These four and the three new references were stored after looking at the curves. In 22 other references only
variables were removed that the case does not name, such as `load.v` next to `LOAD.v` (H7). Nothing else moved.

## Why OpenModelica differs, 20 tests

| Tests | Cause |
|---|---|
| 10 | Tolerance. Agrees at 1e-8 |
| 5 | Output grid: a peak after an event is stored at other instants. Three agree with ten times the output points, two are within 0.2 % at the instants both results have |
| 2 | Hidden state of `SimpleLagLim`, in `MNLEX2` and `PSSTypeI` (M39) |
| 2 | Start values: `SolarPQTest` and `SolarPVTest` start at zero power (M79). Fixed on `fix/psat-solar-start`, not merged here |
| 1 | `PSS2A`, at the limit of 1 % in both versions and in Impact (M80) |

Against 1.27.1, `PhaseShiftingTransformer_Test` and `ThreeWindingTransformer_Test` now agree; `GGOV1Diesel` (1.06 %), `PSS2A` (1.00 %) and the
two solar tests no longer do. The runs at 1e-8 and with more output points were repeated in 1.28.0 only for `GGOV1Diesel`,
`GGOV1AccelerationLimit` and `PSS2A`; the other causes are those found with 1.27.1.

`WT_Test` of GE, 3.9 % off in round 5, now agrees within 0.3 %: the limiter compared two numbers for equality (M58, M71).

Two tests run with `--tearingMethod=minimalTearing`: `IEEE4_MonoTri`, set in the case list (M50), and `tcsc_alpha_4bus`, which asks for it itself. `AVRTypeII_OEL_Test`
no longer needs it (M74).

## Why Impact differs, 10 tests, or has no result, 1 test

| Tests | Cause |
|---|---|
| 6 | Tolerance. Agrees at 1e-8 |
| 2 | Output grid: within 0.1 % at the instants both results have |
| 1 | Second solution of the network after an abrupt fault (M29); `PVBus_SMIBPSAT_SmoothFault` avoids it |
| 1 | Hidden state of `SimpleLagLim` in `MNLEX2` (M39) |
| 1 | No result: `AC7B_FEX` finds no start (M61) |

## Sensitive to the tolerance in Dymola

Three tests move by more than 1 % between 1e-6 and 1e-7, with the slack described below: `TCSC_Test` 3.3 %, `LoadTestZipJimma` 2.8 %,
`Order5Type2test2_AVR` 1.9 %; also the hidden state in `MNLEX2_SimpleLagLim` (M39).

## All tests

Deviation: as in `OVERVIEW.md`, the largest distance from the reference over at most 12 variables per test, as a fraction of the range.
The variables are chosen by `select_variables.py`. Two rules make it milder: one output interval of slack in time, and a floor on the
range of a nearly constant variable. Without the slack, at the instants both results have, the only tests listed as agreeing that are more
than 1 % off are the two with a hidden `SimpleLagLim` state (M39); the CSV of `compare_overview.py` has both figures. M numbers refer to `FINDINGS.md`.

| Test | Dymola | OpenModelica | Impact | Cause |
|---|---|---|---|---|
| Banks.PSSE.CSVGN1 | reference | agrees 0.01% | agrees 0.00% |  |
| Branches.Generic.ULTC | reference | agrees 0.00% | agrees 0.00% |  |
| Branches.PSAT.PhaseShiftingTransformer_Test | reference | agrees 0.69% | agrees 0.00% |  |
| Branches.PSAT.ThreeWindingTransformer_Test | reference | agrees 0.82% | agrees 0.28% |  |
| Branches.PSAT.TwoWindingTransformer_Test | reference | agrees, constant | agrees, constant |  |
| Branches.PSAT.ULTC_VoltageControlLimits | reference | agrees 0.00% | agrees 0.01% |  |
| Branches.PSSE.TwoWindingTransformer | reference | agrees 0.34% | agrees 0.33% |  |
| Buses.PVBus_SMIBPSAT | reference | agrees 0.00% | differs 1500.05% | M29 |
| Buses.PVBus_SMIBPSAT_SmoothFault | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.CGMES.ES.ExcSEXS | reference | agrees 0.29% | agrees 0.29% |  |
| Controls.CGMES.TG.GovHydroIEEE0_Test | reference | agrees 0.29% | agrees 0.29% |  |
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
| Controls.IEEE_CIGRE.SCRX9.SCRX9 | reference | agrees 0.20% | agrees 0.19% |  |
| Controls.IEEE_CIGRE.SCRX9.SCRX9_vs_SCRX | reference | agrees 0.11% | differs 1.64% | Impact, tolerance: agrees at 1e-8 |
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
| Controls.PSAT.PSS.PSSTypeI_SimpleLagLim | reference | differs 8.77% | agrees 0.12% | M39, hidden state only |
| Controls.PSAT.TG.TGTypeIII_test | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.PSAT.TG.TGTypeII_test | reference | agrees 0.01% | agrees 0.04% |  |
| Controls.PSAT.TG.TGTypeIV_test | reference | agrees 0.01% | agrees 0.02% |  |
| Controls.PSAT.TG.TGTypeI_test | reference | agrees 0.00% | agrees 0.02% |  |
| Controls.PSAT.TG.TGTypeVI_ThreeRatings | reference | agrees 0.18% | agrees 0.01% |  |
| Controls.PSAT.TG.TGTypeVI_test | reference | agrees 0.02% | agrees 0.07% |  |
| Controls.PSAT.TG.TGTypeV_test | reference | agrees 0.01% | agrees 0.02% |  |
| Controls.PSSE.COMP.IEEEVC | reference | agrees 0.22% | agrees 0.22% |  |
| Controls.PSSE.ES.AC7B | reference | agrees 0.11% | agrees 0.11% |  |
| Controls.PSSE.ES.AC7B_FEX | reference | agrees 0.01% | no result | M61 |
| Controls.PSSE.ES.AC8B | reference | agrees 0.24% | agrees 0.24% |  |
| Controls.PSSE.ES.DC4B | reference | agrees 0.16% | agrees 0.16% |  |
| Controls.PSSE.ES.DC4BMovingLimit | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.PSSE.ES.ESAC1A | reference | agrees 0.69% | agrees 0.31% |  |
| Controls.PSSE.ES.ESAC2A | reference | agrees 0.20% | agrees 0.20% |  |
| Controls.PSSE.ES.ESDC1A | reference | agrees 0.29% | agrees 0.29% |  |
| Controls.PSSE.ES.ESDC2A | reference | agrees 0.29% | agrees 0.29% |  |
| Controls.PSSE.ES.ESDC2AMovingLimit | reference | agrees 0.04% | agrees 0.00% |  |
| Controls.PSSE.ES.ESST1A | reference | agrees 0.84% | agrees 0.30% |  |
| Controls.PSSE.ES.ESST2A | reference | agrees 0.17% | agrees 0.17% |  |
| Controls.PSSE.ES.ESST4B | reference | agrees 0.18% | agrees 0.18% |  |
| Controls.PSSE.ES.ESST4BLimits | reference | agrees 0.01% | agrees 0.00% |  |
| Controls.PSSE.ES.ESST4BNoInnerIntegral | reference | differs 1.41% | agrees 0.00% | OpenModelica, output grid: agrees with ten times the output points |
| Controls.PSSE.ES.ESURRY | reference | agrees 0.92% | agrees 0.92% |  |
| Controls.PSSE.ES.EXAC1 | reference | agrees 0.28% | agrees 0.28% |  |
| Controls.PSSE.ES.EXAC2 | reference | agrees 0.44% | agrees 0.30% |  |
| Controls.PSSE.ES.EXBAS | reference | agrees 0.06% | agrees 0.06% |  |
| Controls.PSSE.ES.EXNI | reference | differs 4.19% | agrees 0.27% | OpenModelica, output grid: agrees with ten times the output points |
| Controls.PSSE.ES.EXST1 | reference | agrees 0.25% | agrees 0.25% |  |
| Controls.PSSE.ES.EXST1Limits | reference | agrees 0.25% | agrees 0.25% |  |
| Controls.PSSE.ES.IEEET1 | reference | agrees 0.29% | agrees 0.29% |  |
| Controls.PSSE.ES.IEEET2 | reference | agrees 0.29% | agrees 0.29% |  |
| Controls.PSSE.ES.IEEEX1 | reference | agrees 0.28% | agrees 0.28% |  |
| Controls.PSSE.ES.SCRX | reference | agrees 0.52% | agrees 0.20% |  |
| Controls.PSSE.ES.SEXS | reference | agrees 0.19% | agrees 0.19% |  |
| Controls.PSSE.ES.ST5B | reference | agrees 0.00% | differs 1.52% | Impact, output grid: within 0.1 % at common instants |
| Controls.PSSE.ES.ST5BMovingLimit | reference | agrees 0.00% | agrees 0.01% |  |
| Controls.PSSE.ES.ST5BOEL | reference | agrees 0.01% | agrees 0.05% |  |
| Controls.PSSE.ES.ST5BUEL | reference | agrees 0.01% | agrees 0.02% |  |
| Controls.PSSE.ES.URST5T | reference | agrees 0.21% | agrees 0.21% |  |
| Controls.PSSE.ES.URST5TMovingLimit | reference | agrees 0.01% | agrees 0.01% |  |
| Controls.PSSE.PSS.IEEEST | reference | differs 3.79% | agrees 0.30% | OpenModelica, output grid: agrees with ten times the output points |
| Controls.PSSE.PSS.PSS2A | reference | differs 1.00% | agrees 1.00% | M80 |
| Controls.PSSE.PSS.PSS2B | reference | agrees 0.93% | agrees 0.30% |  |
| Controls.PSSE.PSS.RampTrackingFilter.FilterRamp | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.PSSE.PSS.RampTrackingFilter.PSS2A_Bypass | reference | agrees 0.02% | agrees 0.00% |  |
| Controls.PSSE.PSS.RampTrackingFilter.PSS2A_M1N2 | reference | agrees 0.02% | agrees 0.00% |  |
| Controls.PSSE.PSS.RampTrackingFilter.PSS2A_M2N2 | reference | agrees 0.04% | agrees 0.00% |  |
| Controls.PSSE.PSS.RampTrackingFilter.PSS2A_M3N1 | reference | agrees 0.04% | agrees 0.00% |  |
| Controls.PSSE.PSS.RampTrackingFilter.PSS2A_M4N2 | reference | agrees 0.04% | agrees 0.00% |  |
| Controls.PSSE.PSS.RampTrackingFilter.PSS2A_M5N1 | reference | agrees 0.04% | agrees 0.01% |  |
| Controls.PSSE.PSS.RampTrackingFilter.PSS2B_M2N2 | reference | agrees 0.11% | agrees 0.00% |  |
| Controls.PSSE.PSS.RampTrackingFilter.PSS2B_M2N4 | reference | agrees 0.24% | agrees 0.01% |  |
| Controls.PSSE.PSS.RampTrackingFilter.PSS2B_M5N1 | reference | agrees 0.04% | agrees 0.00% |  |
| Controls.PSSE.Relays.TestBusFrequencyTwoSteps | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.PSSE.Relays.TestFRQTPATLogic | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.PSSE.Relays.TestFRQTPATSyncGen | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.PSSE.Relays.TestTripAtBreakerExpiry | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.PSSE.Relays.TestVTGTPATGeneratorBreaker | reference | agrees 0.41% | agrees 0.41% |  |
| Controls.PSSE.Relays.TestVTGTPATLogic | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.PSSE.Relays.TestVTGTPATSyncGen | reference | agrees 0.00% | agrees 0.00% |  |
| Controls.PSSE.TG.GAST | reference | agrees 0.19% | agrees 0.19% |  |
| Controls.PSSE.TG.GGOV1 | reference | agrees 0.20% | agrees 0.21% |  |
| Controls.PSSE.TG.GGOV1AccelerationLimit | reference | differs 2.70% | differs 1.26% | both, tolerance: agrees at 1e-8 |
| Controls.PSSE.TG.GGOV1DU | reference | agrees 0.20% | agrees 0.20% |  |
| Controls.PSSE.TG.GGOV1DUAccelerationLimit | reference | agrees 0.52% | differs 13.62% | Impact, tolerance: agrees at 1e-8 |
| Controls.PSSE.TG.GGOV1DUDroopGovernorOutput | reference | agrees 0.20% | agrees 0.20% |  |
| Controls.PSSE.TG.GGOV1DULoadLimit | reference | differs 1.25% | agrees 0.20% | OpenModelica, tolerance: agrees at 1e-8 (M51) |
| Controls.PSSE.TG.GGOV1DUPade | reference | agrees 0.20% | agrees 0.20% |  |
| Controls.PSSE.TG.GGOV1DUTurbineRating | reference | agrees 0.14% | agrees 0.14% |  |
| Controls.PSSE.TG.GGOV1Diesel | reference | differs 1.06% | agrees 0.20% | OpenModelica, tolerance: agrees at 1e-8 (M51) |
| Controls.PSSE.TG.GGOV1DroopValveStroke | reference | agrees 0.20% | agrees 0.21% |  |
| Controls.PSSE.TG.GGOV1LoadLimit | reference | differs 1.48% | agrees 0.20% | OpenModelica, tolerance: agrees at 1e-8 (M51) |
| Controls.PSSE.TG.GGOV1Pade | reference | agrees 0.20% | agrees 0.20% |  |
| Controls.PSSE.TG.GGOV1TurbineRating | reference | agrees 0.14% | agrees 0.14% |  |
| Controls.PSSE.TG.HYGOV | reference | agrees 0.30% | agrees 0.27% |  |
| Controls.PSSE.TG.IEEEG1 | reference | agrees 0.19% | agrees 0.19% |  |
| Controls.PSSE.TG.IEEEG2 | reference | agrees 0.16% | agrees 0.16% |  |
| Controls.PSSE.TG.IEESGO | reference | agrees 0.18% | agrees 0.17% |  |
| Controls.PSSE.TG.TGOV1 | reference | agrees 0.31% | agrees 0.31% |  |
| Controls.PSSE.TG.WEHGOV | reference | agrees 0.31% | agrees 0.09% |  |
| Controls.PSSE.TG.WPIDHY | reference | agrees 0.19% | agrees 0.19% |  |
| Controls.PSSE.TG.WSIEG1 | reference | agrees 0.06% | agrees 0.06% |  |
| Controls.PSSE.UEL.MNLEX2 | reference | agrees 0.04% | agrees 0.04% |  |
| Controls.PSSE.UEL.MNLEX2_LagLimWindupGuard | reference | agrees 0.04% | agrees 0.04% |  |
| Controls.PSSE.UEL.MNLEX2_SimpleLagLim | reference | differs 60.21% | differs 60.21% | M39, hidden state only |
| Events.TestBreaker | reference | agrees 0.00% | agrees 0.00% |  |
| FACTS.PSAT.STATCOM_LagLimWindupGuard | reference | agrees 0.06% | agrees 0.10% |  |
| FACTS.PSAT.STATCOM_SimpleLagLim | reference | agrees 0.01% | agrees 0.06% |  |
| FACTS.PSAT.TCSC_LagLimWindupGuard | reference | agrees 0.01% | agrees 0.09% |  |
| FACTS.PSAT.TCSC_SimpleLagLim | reference | agrees 0.35% | agrees 0.07% |  |
| FACTS.PSAT.tcsc_alpha_4bus | reference | agrees 0.02% | agrees 0.02% |  |
| FACTS.STATCOM_Test | reference | agrees 0.00% | agrees 0.00% |  |
| FACTS.TCSC_Test | reference | differs 2.32% | differs 12.23% | both, tolerance: agrees at 1e-8 |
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
| GFCs.GFMs.REGFMA1.Components.CurrentLimiters.VSwithClampInGrid | reference | agrees 0.09% | agrees 0.09% |  |
| GFCs.GFMs.REGFMA1.Components.CurrentLimiters.VSwithFCLInGrid | reference | agrees 0.01% | agrees 0.01% |  |
| GFCs.GFMs.REGFMA1.Components.CurrentLimiters.VSwithVReInGrid | reference | agrees 0.06% | agrees 0.06% |  |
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
| GFCs.GFMs.REGFMA1.Variants.Light.CombiningComponents | reference | agrees 0.14% | agrees 0.14% |  |
| GFCs.GFMs.REGFMA1.Variants.Light.ComponentEncapsulation | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLims.CombiningComponents | reference | differs 3.40% | agrees 0.67% | OpenModelica, output grid: within 0.2 % at common instants |
| GFCs.GFMs.REGFMA1.Variants.PQLims.ComponentEncapsulation | reference | differs 1.21% | differs 1.20% | both, output grid: within 0.1 % at common instants |
| GFCs.GFMs.REGFMA1.Variants.PQLims.FlagsQV0V0 | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLims.FlagsQV0V1 | reference | agrees 0.53% | agrees 0.53% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLims.FlagsQV1V0 | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLims.FlagsQV1V1 | reference | agrees 0.02% | agrees 0.02% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLimsAndClamp.CombiningComponents | reference | agrees 0.11% | agrees 0.02% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLimsAndClamp.Fault | reference | agrees 0.03% | agrees 0.03% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLimsAndFCL.CombiningComponents | reference | agrees 0.11% | agrees 0.06% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLimsAndFCL.FaultClamp | reference | agrees 0.03% | agrees 0.03% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLimsAndFCL.FaultVirtualResistor | reference | agrees 0.14% | agrees 0.14% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLimsAndVR.CombiningComponents | reference | agrees 0.10% | agrees 0.10% |  |
| GFCs.GFMs.REGFMA1.Variants.PQLimsAndVR.Fault | reference | agrees 0.30% | agrees 0.29% |  |
| GFCs.GFMs.REGFMA1.Variants.REGFMA1.CombiningComponents | reference | agrees 0.11% | agrees 0.02% |  |
| GFCs.GFMs.REGFMA1.Variants.REGFMA1.FaultClamp | reference | agrees 0.67% | agrees 0.67% |  |
| GFCs.GFMs.REGFMA1.Variants.REGFMA1.FaultNoLimit | reference | agrees 0.00% | agrees 0.00% |  |
| GFCs.GFMs.REGFMA1.Variants.REGFMA1.FaultSwitchClamp | reference | agrees 0.67% | agrees 0.67% |  |
| GFCs.GFMs.REGFMA1.Variants.REGFMA1.FaultSwitchVirtualResistor | reference | agrees 0.14% | agrees 0.14% |  |
| GFCs.GFMs.REGFMA1.Variants.REGFMA1.FaultVirtualResistor | reference | agrees 0.14% | agrees 0.14% |  |
| Loads.PSAT.LoadTestExpRecovery | reference | agrees 0.36% | agrees 0.17% |  |
| Loads.PSAT.LoadTestFreqDependent | reference | differs 1.17% | agrees 0.05% | OpenModelica, tolerance: agrees at 1e-8 |
| Loads.PSAT.LoadTestMixed | reference | agrees 0.19% | agrees 0.05% |  |
| Loads.PSAT.LoadTestPQ | reference | agrees 0.49% | agrees 0.36% |  |
| Loads.PSAT.LoadTestThLoad | reference | differs 1.20% | agrees 0.17% | OpenModelica, tolerance: agrees at 1e-8 |
| Loads.PSAT.LoadTestVoltDependant | reference | agrees 0.38% | agrees 0.07% |  |
| Loads.PSAT.LoadTestZip | reference | agrees 0.23% | agrees 0.15% |  |
| Loads.PSAT.LoadTestZipJimma | reference | differs 2.83% | agrees 0.20% | OpenModelica, tolerance: agrees at 1e-8 |
| Loads.PSSE.LoadBusFault | reference | agrees 0.00% | agrees 0.00% |  |
| Loads.PSSE.LoadBusFaultCharacteristic1 | reference | agrees 0.40% | agrees 0.00% |  |
| Loads.PSSE.LoadBusFaultConstantCurrent | reference | agrees 0.41% | agrees 0.00% |  |
| Loads.PSSE.LoadBusFaultConstantPower | reference | agrees 0.38% | agrees 0.00% |  |
| Loads.PSSE.LoadBusFaultVariants | reference | agrees 0.41% | agrees 0.00% |  |
| Machines.PSAT.InductiveMotorIII_SIMBOpenline_Test | reference | agrees 0.00% | agrees 0.00% |  |
| Machines.PSAT.InductiveMotorI_SIMBOpenline_Test | reference | agrees 0.01% | agrees 0.03% |  |
| Machines.PSAT.InductiveMotorV_SIMBOpenline_Test | reference | agrees 0.00% | agrees 0.00% |  |
| Machines.PSAT.Order2test2 | reference | agrees 0.00% | agrees 0.00% |  |
| Machines.PSAT.Order2test2_perturbation | reference | agrees 0.04% | agrees 0.27% |  |
| Machines.PSAT.Order3test2 | reference | agrees 0.06% | agrees 0.94% |  |
| Machines.PSAT.Order3test2_AVR | reference | agrees 0.00% | agrees 0.01% |  |
| Machines.PSAT.Order3test2_TG | reference | agrees 0.16% | differs 1.44% | Impact, tolerance: agrees at 1e-8 |
| Machines.PSAT.Order3test2_perturbation | reference | differs 1.11% | agrees 0.08% | OpenModelica, tolerance: agrees at 1e-8 |
| Machines.PSAT.Order4test2 | reference | agrees 0.00% | agrees 0.02% |  |
| Machines.PSAT.Order4test2_AVR | reference | agrees 0.03% | agrees 0.25% |  |
| Machines.PSAT.Order4test2_TG | reference | agrees 0.09% | agrees 0.06% |  |
| Machines.PSAT.Order4test2_perturbation | reference | agrees 0.36% | agrees 0.72% |  |
| Machines.PSAT.Order5Type2_AVR_SMIBPSAT | reference | agrees 0.02% | agrees 0.02% |  |
| Machines.PSAT.Order5Type2test2_AVR | reference | differs 1.38% | agrees 0.36% | OpenModelica, tolerance: agrees at 1e-8 |
| Machines.PSAT.Order5test2 | reference | agrees 0.02% | agrees 0.02% |  |
| Machines.PSAT.Order6test2 | reference | agrees 0.00% | agrees 0.01% |  |
| Machines.PSSE.CIM5 | reference | agrees 0.29% | agrees 0.29% |  |
| Machines.PSSE.CIM5Startup | reference | agrees 0.29% | agrees 0.29% |  |
| Machines.PSSE.CIM6 | reference | agrees 0.29% | agrees 0.29% |  |
| Machines.PSSE.CIM6Startup | reference | agrees 0.26% | agrees 0.26% |  |
| Machines.PSSE.GENCLS | reference | agrees 0.03% | agrees 0.07% |  |
| Machines.PSSE.GENROE | reference | agrees 0.31% | agrees 0.31% |  |
| Machines.PSSE.GENROU | reference | agrees 0.31% | agrees 0.31% |  |
| Machines.PSSE.GENSAE | reference | agrees 0.27% | agrees 0.27% |  |
| Machines.PSSE.GENSAL | reference | agrees 0.27% | agrees 0.27% |  |
| Machines.PSSE.GENTPJ | reference | agrees 0.15% | agrees 0.15% |  |
| NonElectrical.Continuous.LagLimWindupGuard | reference | agrees 0.00% | agrees 0.00% |  |
| NonElectrical.Continuous.PI_No_Windup | reference | agrees 0.00% | agrees 0.00% |  |
| NonElectrical.Continuous.SimpleLagLimVar | reference | agrees 0.10% | differs 2.26% | Impact, tolerance: agrees at 1e-8 |
| NonElectrical.Nonlinear.Deadband2 | reference | agrees 0.00% | agrees 0.00% |  |
| Renewable.PSSE.BESSPlant | reference | agrees 0.28% | agrees 0.01% |  |
| Renewable.PSSE.PVPlant | reference | agrees 0.01% | agrees 0.01% |  |
| Renewable.PSSE.PVPlantSolarIrradiance | reference | agrees 0.00% | agrees 0.16% |  |
| Renewable.PSSE.UnitTests.REECA1.REECA1CurrentLimitCircle | reference | agrees 0.36% | agrees 0.36% |  |
| Renewable.PSSE.UnitTests.REECA1.REECA1CurrentLimitP | reference | agrees 0.87% | agrees 0.87% |  |
| Renewable.PSSE.UnitTests.REECA1.REECA1CurrentLimitQ | reference | agrees 0.62% | agrees 0.62% |  |
| Renewable.PSSE.UnitTests.REECA1.REECA1PowerFactorReference | reference | agrees, constant | agrees, constant |  |
| Renewable.PSSE.UnitTests.REECA1.REECA1VoltageControl | reference | agrees 0.48% | agrees 0.47% |  |
| Renewable.PSSE.UnitTests.REECA1.REECA1VoltageControlP | reference | agrees 0.60% | agrees 0.60% |  |
| Renewable.PSSE.UnitTests.REECA1.REECA1VoltageDipInjection | reference | agrees 0.00% | agrees 0.00% |  |
| Renewable.PSSE.UnitTests.REECA1.REECA1VoltageDipTiqHold | reference | agrees 0.30% | agrees 0.30% |  |
| Renewable.PSSE.UnitTests.REECA1.REECA1VoltageQControl | reference | agrees 0.47% | agrees 0.47% |  |
| Renewable.PSSE.UnitTests.REECA1.REECA1VoltageReference | reference | agrees 0.02% | agrees 0.03% |  |
| Renewable.PSSE.UnitTests.REECB1.REECB1VoltageControl | reference | agrees 0.48% | agrees 0.47% |  |
| Renewable.PSSE.UnitTests.REECB1.REECB1VoltageControlInjection | reference | agrees 0.03% | agrees 0.00% |  |
| Renewable.PSSE.UnitTests.REECB1.REECB1VoltageControlP | reference | agrees 0.60% | agrees 0.60% |  |
| Renewable.PSSE.UnitTests.REECB1.REECB1VoltageInjection | reference | agrees 0.37% | agrees 0.09% |  |
| Renewable.PSSE.UnitTests.REECB1.REECB1VoltageQControl | reference | agrees 0.47% | agrees 0.47% |  |
| Renewable.PSSE.UnitTests.REECB1.REECB1VoltageReference | reference | agrees 0.02% | agrees 0.03% |  |
| Renewable.PSSE.UnitTests.REECCU1.REECCU1VoltageControlInjection | reference | agrees 0.05% | agrees 0.00% |  |
| Renewable.PSSE.UnitTests.REECCU1.REECCU1VoltageInjection | reference | agrees 0.61% | agrees 0.04% |  |
| Renewable.PSSE.UnitTests.REECCU1.REECCU1VoltageReference | reference | agrees 0.02% | agrees 0.00% |  |
| Renewable.PSSE.UnitTests.REGCA1.REGCA1HighVoltage | reference | agrees 0.00% | agrees 0.00% |  |
| Renewable.PSSE.UnitTests.REGCA1.REGCA1HighVoltageInactive | reference | agrees 0.00% | agrees 0.00% |  |
| Renewable.PSSE.UnitTests.REGCA1.REGCA1IqRateLimit | reference | agrees 0.18% | agrees 0.18% |  |
| Renewable.PSSE.UnitTests.REGCA1.REGCA1IqRateLimitNeg | reference | agrees 0.39% | agrees 0.39% |  |
| Renewable.PSSE.UnitTests.REGCA1.REGCA1RampLimit | reference | agrees 0.78% | agrees 0.78% |  |
| Renewable.PSSE.WindPlant | reference | agrees 0.02% | agrees 0.00% |  |
| Solar.PSAT.SolarPQTest | reference | differs 113.44% | agrees 0.12% | OpenModelica, start values (M79) |
| Solar.PSAT.SolarPVTest | reference | differs 17.59% | agrees 0.14% | OpenModelica, start values (M79) |
| Solar.PowerFactory.DIgSILENT_PV | reference | agrees 0.00% | agrees 0.00% |  |
| Solar.PowerFactory.ElmVac60Hz | reference | agrees, constant | agrees, constant |  |
| Solar.PowerFactory.PVD1 | reference | agrees 0.00% | agrees 0.00% |  |
| Solar.PowerFactory.PV_PlantZeroPower | reference | agrees, constant | agrees, constant |  |
| Sources.SourcesBehindImpedance.VSource | reference | agrees 0.12% | agrees 0.12% |  |
| Sources.SourcesBehindImpedance.VSourceIO | reference | agrees 0.04% | agrees 0.04% |  |
| Sources.SourcesBehindImpedance.VSourceIO_StartFromExternal_using_RealExpression | reference | agrees 0.01% | agrees 0.01% |  |
| Sources.SourcesBehindImpedance.VSourceIO_StartFromExternal_using_VSIO_outputs | reference | agrees 0.01% | agrees 0.01% |  |
| Sources.SourcesWithRealInputs.CurrentSourceReImInputConstant | reference | agrees 0.45% | agrees 0.45% |  |
| Sources.SourcesWithRealInputs.VoltageSourceReImInputConstant | reference | agrees 0.00% | agrees 0.00% |  |
| Sources.SourcesWithRealInputs.VoltageSourceReImInputVaryImag | reference | agrees 0.18% | agrees 0.18% |  |
| Sources.SourcesWithRealInputs.VoltageSourceReImInputVaryReal | reference | agrees 0.00% | agrees 0.00% |  |
| Sources.SourcesWithRealInputs.VoltageSourceReImInputVaryRealAndImag | reference | agrees 0.19% | agrees 0.19% |  |
| ThreePhase.IEEE13 | reference | agrees, constant | agrees, constant |  |
| ThreePhase.IEEE4 | reference | agrees, constant | agrees, constant |  |
| ThreePhase.IEEE4_MonoTri | reference | agrees, constant | agrees, constant |  |
| Wind.GE.WT_GustTest | reference | agrees 0.01% | agrees 0.01% |  |
| Wind.GE.WT_Test | reference | agrees 0.29% | agrees 0.01% |  |
| Wind.PSAT.WT_Test | reference | agrees 0.04% | agrees 0.74% |  |
| Wind.PSSE.WT4G.WT4E1 | reference | agrees 0.32% | agrees 0.00% |  |
| Wind.PSSE.WT4G.WT4G1 | reference | agrees 0.00% | agrees 0.00% |  |
