# Findings to fix after the examples overview

Everything noticed during rounds 1 and 2, small documentation errors included. Paths are relative to `OpenIPSL/`.
**No example of this round is checked against PSS/E or PSAT. Dymola and Impact agreeing is not verification: both can be wrong.**

Status is *open* unless stated. *Fixed on* a branch means a local branch with a draft in `docs/superpowers/upstream/`, merged into `dev/Impact`; which are submitted is listed there. "Upstream" items go to OpenIPSL; the others concern tools or this harness.

## Upstream: documentation

| # | Where | Finding |
|---|---|---|
| D1 | `Examples/IEEE9/IEEE_9_Buses.mo`, `IEEE_9_Buses_Statcom.mo` | Variables of interest `Bus7.v`, `Bus8.v`, `Bus9.v` do not exist; the buses are `B7`, `B8`, `B9` *Fixed on `docs/examples-corrections`.* |
| D2 | `Examples/DAEMode/N44_Base_Case_Systems/Nordic44_Base_Case_StateEvents.mo:3367`, `..._StateEvents2.mo:3370` | "a fault occurring at bus ,": the bus number is missing *Fixed on `docs/examples-corrections`.* |
| D3 | `..._StateEvents.mo:3374`, `..._StateEvents2.mo:3376` | Refer to `Nordic44_Base_Case_Bus_StateEvents2` and `Nordic44_Base_Case_Bus_StateEvents`; the classes have no `Bus_` *Fixed on `docs/examples-corrections`.* |
| D4 | `..._StateEvents2.mo:3376` | "Simulate Compare with": stray word *Fixed on `docs/examples-corrections`.* |
| D5 | `..._StateEvents.mo:3368` | "an fixed time-step solver" *Fixed on `docs/examples-corrections`.* |
| D6 | `Examples/DAEMode/SMIB_Examples/Example_1/Network1.mo:81`, `Network2.mo:60`, `Network3.mo:80`, `Example_2/Network.mo:62` | Refer to `Example_1Mode`; the package is `Example_1Mod` *Fixed on `docs/examples-corrections`.* |
| D7 | `package.mo:41-46` | Six links lack `UsersGuide.`: Overview, Conventions, GettingStarted, Testing, Publications, References *Fixed on `docs/examples-corrections`.* |
| D8 | `UsersGuide/GettingStarted.mo:19` | Link to `UsersGuide.LibraryTesting`, which does not exist (it is `Testing`) *Fixed on `docs/examples-corrections`.* |
| D9 | `package.mo:22` | "fork of of the" *Fixed on `docs/examples-corrections`.* |
| D10 | `UsersGuide/Testing.mo:23` | Mentions Travis CI; the repository uses GitHub Actions *Fixed on `docs/examples-corrections`.* |
| D11 | `Examples/TwoAreas/Data/package.mo:7` | Refers to `Two_Area_PSSE_AVR`; the class is `Two_Areas_PSSE_AVR` *Fixed on `docs/examples-corrections`.* |
| D12 | `Examples/Tutorial/Example_4/Instructions/PopulatingRecords.mo:8` | Link to `Resources/utils/pfRecordCreator/models/_new/SMIB`, which does not exist *Fixed on `docs/examples-corrections`.* |
| D13 | `Examples/PSATSystems/Discretization/package.mo:6` | Names `Modelica_Synchronous`; the models use `Modelica.Clocked` *Fixed on `docs/examples-corrections`.* |
| D15 | `Examples/Tutorial/Example_3/Example_3.mo:269-271` | Variables of interest `Gen1.gen.delta` to `Gen3.gen.delta`; the components are `gen1` to `gen3` *Fixed on `docs/examples-corrections`.* |
| D14 | 10 examples (first group in `case_overrides.yaml`) | No variables of interest in the documentation *Fixed on `docs/examples-corrections`.* |
| D16 | both `GenEventTest.mo:2` (`DAEMode/SMIB_Examples/Example_1/Generator`, `DAEMode/N44_Base_Case_Systems/Generators`) | The description names SCRX; the model uses EXST1 *Fixed on `docs/examples-corrections`.* |
| D17 | `Examples/OpenCPS/Network.mo:189,197` | "shows how the preparation for" is broken; the text describes the connection of G2, but the breaker never closes within the 10 s *Fixed on `docs/examples-corrections`.* |
| D18 | `Electrical/Events/Breaker.mo:70` | Stray `>` after "(i.e., Trigger=true)" *Fixed on `docs/examples-corrections`.* |
| D19 | `Examples/AKD/System/AKD.mo:441` | "represents small portion": "a" is missing *Fixed on `docs/examples-corrections`.* |
| D20 | `Electrical/Machines/PSSE/BaseClasses/baseMachine.mo:158` | The icon says XADIFD0; the connector is XADIFD *Fixed on `docs/examples-corrections`.* |

## Upstream: models and annotations

| # | Where | Finding |
|---|---|---|
| M1 | `package.mo` | `version="3.2.0-dev"`: Impact warns that it is not a valid version number |
| M2 | 46 examples | No `Tolerance` in the `experiment` annotation, so each tool uses its own default *Fixed on `fix/examples-tolerance`.* |
| M3 | `TwoAreas.Two_Areas_PSSE`, `Two_Areas_PSSE_AVR`, `PSATSystems.Discretization.FourthOrder_AVRII_Discrete` | `Tolerance=1e-3` is loose for comparisons *Fixed on `fix/examples-tolerance`.* |
| M4 | e.g. `Examples/KundurSMIB/SMIB_Partial.mo:10`, the DAEMode SMIB examples, N44 generators | Literals such as `Sn=2220000000` do not fit a 32-bit Integer; Impact warns and uses Real. `2220e6` avoids it *Fixed on `fix/examples-parameters`.* |
| M5 | `Examples/OpenCPS/Breakers/Breaker.mo:19-20` | `is = 0 + j*0` equates a Complex with an Integer (the constant folds). *Submitted: PR 519.* Impact refuses it; 3 OpenCPS examples do not compile. `Electrical/Events/Breaker.mo:3` already avoids it with `complexZero = Complex(0, 0)` |
| M6 | `Electrical/Controls/PSSE/ES/AC7B.mo:82-85` | `EFD(start=VE0)`, where `VE0` is computed in the initial equations of the same block. *Upstream PR 514 (open), in `dev/Impact`; CTG2 and STG2 run in Impact with it and PR 517.* Impact refuses it: "start value depends on variables which are computed in the same block". Fails `GUnitTest.CTG2` and `STG2` |
| M7 | `Examples/PSATSystems/Discretization/FourthOrder_AVRII_Discrete.mo`, `..._Discretized_Continuous.mo`, `DiscreteAVR/AVRTypeII_discrete.mo` | Use `Modelica.Clocked` and `previous()`. Impact does not support clocks. *No fix: skipped in Impact by decision of the owner, 2026-12-23* |
| M8 | `Examples/OpenCPS/Network_Expanded_Noise.mo` | No `inner Modelica.Blocks.Noise.GlobalSeed`; the tool adds a default one, so the seed is not set by the model *Fixed on `fix/examples-parameters`.* |
| M9 | `Examples/Microgrids/IEEEMicrogrid/IEEEMicrogrid.mo` | 945,779 steps and 126 s CPU in Impact (CVode), against 11,404 steps and 4.6 s in Dymola, both at 1e-4. Cause not yet known |
| M10 | `Examples/AKD/System/AKD.mo` | Impact initializes to the trivial solution: `bus_58563.v` = 0 for the whole run (Dymola: 1.0024). The run reports success. Cause: M15 |
| M11 | `DAEMode.N44_Base_Case_Systems.Nordic44_Base_Case_StateEvents` | Impact compiles and initializes it, then stops at the fault, t = 1.05 s: "Detected infinite loop in enhanced fixed point iteration in block 2". The log also lists many iteration variables without start values, e.g. `G2_bus7100.sTAB2A.transferFunction3.x_scaled[1]` *Cause: M12; runs to the end with PR 515.* |
| M12 | `Electrical/Controls/PSSE/ES/EXST1.mo:60-66` | The limiter tests the output it has itself limited, so the condition has no consistent solution at the limit. Likely cause of M11 and of the same failure in `DAEMode.SMIB_Examples.Example_1.Network3` (t = 0.5 s). *Upstream PR 515 (open) makes the change we had made and compares it with PSS/E; in `dev/Impact`.* |
| M13 | `NonElectrical/Continuous/PI_No_Windup.mo:27-30` | The integrator hold is switched by the rate that the hold sets to zero: the same defect as M12. *Upstream PR 517 (open, issue #483) replaces the hold by a continuous taper; in `dev/Impact` instead of our corrected condition, which PR 517 reports to stop a case from advancing.* |
| M14 | `Examples/OpenCPS/Breakers/Breaker.mo:22` | Closed breaker: `ir = is` should be `is = -ir` (as in `Electrical/Events/Breaker.mo:45`); current is not conserved. The results of `Network_Expanded` and `Network_Expanded_Noise` are wrong from 12.56 s, when the breakers close. *Submitted: PR 519; the two Dymola references are stored with it* |
| M15 | `Examples/AKD`, `Electrical/Loads/PSSE/Load.mo:5-6` | Cause of M10: the load equations hold for any current at zero voltage, so v = 0 is a second solution. *Upstream PR 510 (open) rewrites the load and cures AKD in Impact. Tested here on AKD only* *Round 2: it also cures `Two_Areas_PSSE_AVR`, where bus 9 stays at zero voltage after the fault at 3 s.* |
| M16 | `Electrical/Branches/PSAT/ULTC_VoltageControl.mo:62` ff. | The limit condition uses `der(m)`, which the branch sets to zero: looks like the defect of M13. Not tested |
| M17 | `Tests` ESURRY | Does not compile in Impact: 240 initial equations for 239 unknowns. Likely cause, not tested: `ESURRY.mo:96,106` repeats both the declaration of `Efd0` and its initial equation from `BaseExciter` |
| M18 | `DAEMode/N44_Base_Case_Systems/Nordic44_Base_Case_StateEvents2.mo:784,787`, `N44/Original/Nordic44_Original_Case.mo:650,653` | `V_b=135`, probably 135000 V *Fixed on `fix/examples-parameters`.* |
| M19 | `Electrical/Machines/PSSE/BaseClasses/baseMachine.mo:94-95` | `QELEC` is reactive power but starts from `p0` and is described as electrical power *Fixed on `fix/examples-parameters`.* |
| M20 | `Electrical/Controls/PSSE/ES/EXST1.mo:6` | Default `V_IMIN=0` prevents a negative regulator input. To check against PSS/E |
| M21 | `NonElectrical/Nonlinear/FEX.mo` | `sqrt(0.75 - u^2)` is evaluated outside its range during event iteration: hundreds of warnings in CTG2 |
| M22 | `AC7B.mo:164`, `AC8B.mo:117`, `ESAC1A.mo:74`, `ESAC2A.mo:109` | `Efd0` is declared again although the base class has it. *AC8B, ESAC1A and ESAC2A: submitted, PR 521. AC7B is open: commit dd16b6c6 on `fix/ac7b-exciter-start-values`* |
| M23 | `DAEMode.SMIB_Examples.Example_1Mod.Network` | The machine loses synchronism, so small solver errors grow: the tools end 13 % of the range apart in `G1.P` at `Tolerance=1e-6`, 0.15 % at 1e-8. The annotated tolerance is not loose; the example is sensitive *Fixed on `fix/examples-tolerance`.* |
| M24 | `N44` examples, with and without DAEMode | Very slow in Impact: `StateEvents3` 1887 s CPU against 3 s in Dymola, `Bus_Fault` at 4.35 of 10 s after 2 h, the others 145 to 216 s against 2 to 3 s. Cause: 1294 states, solved as an ODE with a dense Jacobian from finite differences, 15 to 24 s each. Dymola without its DAE mode needs 1050 s instead of 2 s for `Nordic44_Base_Case`. A symbolic Jacobian, a sparse block Jacobian and `usejac=false` did not help; fewer output intervals did, 1887 to 261 s in `StateEvents3`. `Bus_Fault` does not finish in 2 h and is skipped |
| M25 | `Examples/OpenCPS/Network_Expanded_Noise.mo`, noise block (upstream issue #459, open) | The equation for `P` lacks the conjugate of the current, as reported in the issue. Not changed here |
| M26 | `Examples/OpenCPS/Network_Expanded_Noise.mo`, `T1` | `VB2=2400`, while `VNOM2` and `Network_Expanded` say 24000. No effect on the results with `CW=1`. *Fixed on `fix/examples-parameters`.* |
| M27 | `Examples/N44/Base_Case/Generators/`: `Gen1_bus_3000.mo:77`, `Gen2_bus_3245.mo:54`, `Gen2_bus_3249.mo:54`, `Gen2_bus_5600.mo:54` | A connector is connected to itself. Impact warns and ignores it |
| M28 | `Electrical/Events/PwFaultSmooth.mo` | The fault is cleared gradually but was applied with a jump. In `Tests.Buses.PVBus_SMIBPSAT_SmoothFault` Impact then lands on the second solution of the network equations (`GEN1` at 2.84 rad instead of 0.26 rad, `LOAD.v` 0.34 instead of 0.99 after the clearing), stays there and reports success. Dymola finds PSAT's solution. *Upstream PR 527 (`fix/smooth-fault-application`): the fault also rises with the time constant `Tc`; both tools then agree with PSAT* |
| M29 | `Tests/Buses/PVBus_SMIBPSAT.mo` | The same second solution in Impact with the abrupt `PwFault`. A property of the network, which has no states; the documentation of `PVBus` recommends `PwFaultSmooth`. No change planned |
| M30 | `Tests/BaseClasses/SMIB.mo` with a PSS/E machine and a bolted `PwFault` | In OpenModelica 1.27.1 the option `--tearingMethod=minimalTearing` gives another solution during the fault than PSS/E, Dymola and Impact, without a message; with the default tearing it agrees with PSS/E. The networks compared with PSAT need the option. A setting, not a model error. No change planned |
| M31 | `Tests/GFCs/GFMs/Limiters/` | No `package.mo`, so `Plimiter` and `Qlimiter` are not in the library and no tool finds them. Versions of both exist in `REGFMA1/Components/PQLimitersAndCntrlSchemes`. Proposed: remove the folder |
| M32 | `Tests/Events/TestBreaker.mo` | A constant-power load stays connected behind the breaker when it opens at 0.1 s: no solution exists. Dymola, OpenModelica and Impact all stop there. Proposed: an impedance load |
| M33 | `NonElectrical/Nonlinear/Deadband2.mo`, used by `WSIEG1` | The output is assigned only inside `when`, at the instant of the crossing, where the new value equals the old one. It never follows the input afterwards, so `WSIEG1` does not regulate: in `Tests.Controls.PSSE.TG.WSIEG1` PMECH stays constant within 5e-14 while the speed moves by 0.003. OpenModelica treats the crossings differently and ends elsewhere (`gENROU.ANGLE` 130 % of the range); Impact stops advancing at 2.17 s and was stopped after 20 minutes. Proposed: a continuous deadband or a backlash with a state, whichever PSS/E has; to check against PSS/E |
| M34 | `Tests/Controls/IEEE_CIGRE`: `SCRX9`, `SCRX9_vs_SCRX`; adapter `Resources/C-Sources/IEEE_CIGRE` | Impact calls the compiled model many times in one sample, and each call advances it by one step. In `SCRX9_vs_SCRX` Impact's native exciter agrees with Dymola and OpenModelica and its compiled one does not: `EFD` is 5.70 at 2.02 s instead of 2.95. OpenModelica with 40 or more calls per sample gives Impact's values up to 2.1 s. Proposed: the adapter keeps the state before a step and starts from it again when it is called twice at the same time |
| M35 | `Electrical/Branches/Generic/ULTC.mo:58-64` | Impact moves the tap by two steps (0.025) where Dymola and OpenModelica move one (0.0125), so `ultc.m` differs by 60 % of the range from 40 s. Likely cause, not tested: `ZeroCrossing` reacts in both directions, and the `reinit` of the timer makes it cross again in the same instant. Proposed: trigger on `x1 > Ttap` |
| M36 | `Electrical/Solar/PowerFactory/General/ElmVac.mo` | The input `v` has `fixed=true`, one initial equation too many when a source is connected to it. Impact refuses `Tests.Solar.PowerFactory.DIgSILENT_PV` and `PVD1` as structurally singular. Proposed: remove `fixed=true` |
| M37 | `Electrical/Solar/PowerFactory/DIgSILENT/DCBusBar.mo:30` | The DC voltage is initialized in steady state from a start value of 1e-16 V, and the current is P/U. Dymola starts `DIgSILENT_PV` with no power, OpenModelica at the operating point (664 V, `id_ref` 0.6); they agree from 0.1 s. Proposed: the voltage at the maximum power point as start value |
| M38 | `Tests/Wind/GE/WT_Test.mo`, `Electrical/Wind/GE/Type_3/GE_WT.mo:276-320` | The pitch angle starts at 0 in Dymola and at 0.47 rad, its upper limit, in OpenModelica; the active power then differs by about 1 %. It comes from the initial algorithm, which branches on `pmech >= 1.0` where `pmech` is exactly 1. The exact cause is not traced. Neither run starts in steady state |
| M39 | `NonElectrical/Continuous/SimpleLagLim.mo` | The hidden state is reset at the limits by `reinit`, at instants that depend on the solver: in `MNLEX2_SimpleLagLim` it differs by 60 % between tolerances and tools, while the outputs agree. The library documents this and offers `LagLimWindupGuard`. No change planned; compare the output, not the state |
| M40 | `Tests/Controls/PSAT/OEL/AVRTypeII_OEL_Test.mo:7`, `Tests/Branches/PSAT/ThreeWindingTransformer_Test.mo:47` | `dQ1=3.2` and `dQ1=0.01` look like values in per unit; the parameter is in var. The load step is nothing and the over-excitation limiter is never reached. Proposed: the values in var |
| M41 | `Tests/Sources/SourcesWithRealInputs` (5 tests) | `PwFault` with R = X = 2e-16. In OpenModelica the fault stays on in all five after 2.15 s, without a message; with 1e-6 it agrees with Dymola. Proposed: 1e-6 in `Tests/BaseClasses/SMIB.mo`, or the smooth fault |
| M42 | `Tests/GFCs/GFMs/REGFMA1`, faults | Impact keeps the low- or zero-voltage solution after the fault in `VSwithClampInGrid`, `VSwithFCLInGrid` and `REGFMA1.FaultVirtualResistor`, and `CurrentSourceReImInputConstant` (as M29), and reports success. In six further fault tests its Newton solver fails, at 4.122 s or 8.34 s. Dymola and OpenModelica agree in all of them |
| M43 | `Electrical/Renewables/PSSE`, `REECA1` | Impact: "infinite loop in enhanced fixed point iteration" during the voltage dip in `REECA1CurrentLimitP`, `REECA1VoltageDipTiqHold` and `Relays.TestVTGTPATGeneratorBreaker`. Cause not yet known; the message is that of M12 |
| M44 | `Tests/Machines/PSSE/CIM6.mo` | Impact stops at 5.1524 s with a step size of 1e-16; Dymola and OpenModelica run through and agree. Cause not yet known |
| M45 | `Tests/ThreePhase/IEEE13.mo` | Dymola stops at initialization with conflicting start values, Impact finds no solution, OpenModelica runs. Its result has nothing to be compared with |
| M46 | `Tests/Wind/PSAT/WT_Test.mo` | The initialization fails in all three tools, in OpenModelica also with minimal tearing. Cause not yet known |
| M47 | `Controls.PSSE.ES.ESURRY`, `Controls.PSSE.PSS.PSS2A`, `Wind.PSSE.WT4G.WT4E1` (tests) | OpenModelica: ESURRY fails at initialization (Impact: M17), PSS2A divides by zero in the initialization of a lead-lag with equal time constants, WT4E1 is not built (index reduction). Impact also has no result for WT4E1 |
| M48 | `Tests/Machines/PSAT/InductiveMotorI_SIMBOpenline_Test.mo`, `Electrical/Machines/PSAT/MotorTypeI.mo` | Dymola starts from the high-slip solution of `der(s) = 0` (v 0.895, Q 2.73 pu). Impact and OpenModelica start from the power flow given in the model (v 1.0336, Q 0.286). **Dymola's result is wrong and is not kept as a reference.** `P_0=500000` and `Q_0=286000` are also 100 times smaller than the 0.5 and 0.286 pu the motor takes; correcting them does not change Dymola's solution (tested). Proposed: a start value or initial condition that selects the low-slip solution. `InductiveMotorIII` starts from its power flow. **`InductiveMotorV` starts from the high-slip side in all three tools** (v 0.824, Q 3.68 pu; the model states 1.0336 and, after the same factor of 100, 0.227): the tools agree and are probably all wrong |

M28 to M30 were found on 2026-12-24 in the comparison with stored PSAT and PSS/E results, not with the examples.
M31 to M48 were found on 2026-12-24 in `OpenIPSL.Tests`, run in three tools (`OVERVIEW_TESTS.md`). Nothing is fixed yet.
M15, M17 and M21 come from the debugging session of 2026-12-23; its logs are not stored here.

## Tools and harness

| # | Where | Finding |
|---|---|---|
| H1 | ModCheck `impact_ci_workspace.py` | Attached MSL 4.1.0 although the library's `uses` says 4.0.0. Every model then fails with hundreds of misleading errors. Attached 4.0.0 by hand |
| H2 | ModCheck error log | Keeps only the tail of an Impact compile log, which is all warnings; the errors are at the top |
| H3 | ModCheck check mode | A case without a stored reference ends the whole batch (`FileNotFoundError`) |
| H4 | ModCheck store | A variable missing from the result only gives a log line; the case is stored without it and counts as stored (D1 was stored with `time` alone) |
| H5 | ModCheck, Impact source | The result filter reads `[11]` as a set of characters, so array elements go missing without an error. `make_case_lists.py` writes `?11?` for the tests |
| H6 | ModCheck, OpenModelica source | OpenModelica stores the rows of its event iteration. `compare_overview.py` now keeps the first and last row of an instant |
