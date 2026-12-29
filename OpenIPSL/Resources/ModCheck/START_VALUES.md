# Start values that do not belong to the solution

2026-12-28. `check_start_values.py` compares the voltage, angle and power given to each bus, machine, load and source (`v_0`, `angle_0`,
`P_0`, `Q_0`) with the solution at the first instant, in all 350 examples and tests that Dymola runs. A wrong value has one of three
effects: none, because it is only a guess for the solver; a run that does not start in steady state; or no solution at all in one of
the tools.

**350 models, 132 rows that differ, in 30 models.** The reasons below are also in `start_values_expected.yaml`, so that the check ends with an
error only for a new difference. In 241 models some component keeps the default of the library (1 pu at 0 rad); nearly all are buses, where it
is a guess and does no harm.

## Errors

| Models | What was wrong | State |
|---|---|---|
| `Tests.Wind.GE.WT_Test`, `WT_GustTest` | start angle divided by 57.3, reactive power reference 0 (M59) | fixed, `fix/ge-turbine-start` |
| `Tests.Branches.PSAT.ThreeWindingTransformer_Test`, `TwoWindingTransformer_Test` | per unit values converted as MW: a hundredth of the power (M75) | fixed, `fix/tests-data` and `fix/start-values` |
| `Examples.RaPIdExperiments` | load angle in degrees (M77) | fixed, `fix/start-values` |
| `Examples.IEEE14` bus B7, `IEEE_9_Buses_Statcom` bus B8, `OpenCPS` bus B4 | voltage of another bus or another network (M77) | fixed, `fix/start-values` |
| `Examples.Tutorial.Example_4` | load at B03 in the model, at B04 in the power flow (M76) | open, for the author |

The state in `Order4` that had no initial condition at all (M74) does not show here, because Dymola takes its start value; it showed in OpenModelica.

## Differences with a reason

| Models | Reason |
|---|---|
| `CIM5Startup`, `CIM6Startup` | the motor starts from standstill, the power flow is without it |
| `SourcesWithRealInputs` (5) | the source under test replaces the machine of the test base |
| `SolarPQTest` | the load is half of that of the test base |
| `SolarPQTest`, `SolarPVTest`, `Tests.Wind.PSAT.WT_Test` | `P_0` and `Q_0` of these models are per unit by declaration; the check takes them for W. They agree (M78) |
| `LoadBusFaultVariants` | one load is switched off at the start |
| `ULTC` | the load has the default voltage of 1 pu, the solution is 1.0016 |
| `IEEEMicrogrid` | its two motors stand still at the start |
| `SevenBus`, `DAEMode.SMIB_Examples` | rounding of the given data: angles by 0.002 rad, powers by at most 0.02 % |

## To run it again

Store the results of all models for 1 ms with all variables (`variables: ["time", "*"]`), then `python check_start_values.py <directory>`.
