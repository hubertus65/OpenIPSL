**Title:** fix: Deadband2 follows its input outside the deadband

**Gist.** The gate deadband of `WSIEG1` never let anything through, so the governor did not regulate. The block is now a backlash with a continuous output.

## What

- `Deadband2` assigned its output only at the instant the input crossed the edge of the band, where the new value equals the old one. In `Tests.Controls.PSSE.TG.WSIEG1` the gate moves by up to 0.080 against `db2 = 0.01`, and `PMECH` stayed constant within 1e-13.
- The old formulas describe a backlash of half width `db`. The block now is one: outside the band the output follows with a lag of 10 ms (`Tf`). With `db = 0`, the default of `WSIEG1`, the output equals the input.
- New test `Tests.NonElectrical.Nonlinear.Deadband2`.

**This changes the results of `WSIEG1`**, the only user of the block. With `db2 > 0` the governor has one state more.

The documentation of `WSIEG1` and `Deadband2` describes the deadband and lists the change under Revisions.

## Verification

- The new test follows the ideal backlash within 0.4 % of the input amplitude in the three tools. The old block fails it.
- `WSIEG1`: the three tools agree within 0.03 %, except one point of the terminal current at fault clearing (3.2 % between Dymola and OpenModelica). Before, OpenModelica ended elsewhere and Modelon Impact stopped advancing at 2.17 s.

## Limits

Run in Dymola 2027x, OpenModelica 1.27.1 and Modelon Impact. **Not compared with PSS/E.** Question: is the gate deadband of PSS/E's WSIEG1 one with hysteresis, and is `db2` its half width?

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
