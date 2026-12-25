**Title:** fix: PSAT induction motors start at the operating point with the small slip

**Gist.** An induction motor has two steady states with the same torque. Dymola started `MotorTypeI`, and every tool started `MotorTypeV`, near the one with the large slip.

## What

- `MotorTypeV`: the start currents use `P_0/S_b` and `Q_0/S_b`, as in types I and III.
- `MotorTypeI`: start values for `Re` (`v_0^2/P_0`, for a small slip) and for the slip.
- The three tests: `P_0` and `Q_0` were 100 times too small, and types III and V had the voltage of type I. They now state the operating point of their own load torque.
- The documentation of both motors says what `P_0` and `Q_0` are used for, at which of the two steady states they start, and what changed.

**This changes the results** of type V in every tool and of type I in Dymola.

## Verification

- Voltage at the start: type I 1.0335 pu (Dymola before: 0.895), type III 1.0379 (unchanged), type V 1.0388 (before: 0.824). The three tools agree within 0.1 %.
- Type I also at a torque of -0.5, 0.001 and 1.5 pu, and with a wrong `P_0` (0 and 2.5 pu): Dymola and OpenModelica find the small slip in all of them, Modelon Impact in the four it was run at. Before, Dymola found the other solution in all of them.
- PSAT looks for the power flow of a running motor from slip zero, so from the same side.

## Limits

Run in Dymola 2027x, OpenModelica 1.27.1 and Modelon Impact. `P_0 = 2.5` pu not in Modelon Impact. Results not compared with PSAT.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
