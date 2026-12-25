**Title:** fix: IEEE/CIGRE DLL wrappers give the same result when a sample is evaluated twice

**Gist.** Every call of a DLL advances it by one sample, and a tool may evaluate a `when`-equation more than once at one event. Modelon Impact does it twice, so the DLLs ran at twice their speed there. Based on #523, whose state functions make the correction possible.

## What

- `stepStates` takes the states to start from (`pre` of the last ones), writes them with the new `setStates`, steps, and reads the new states. `GFM_GFL_IBR`, `SCRX9` and the generator `tb958mo` (0.6.0) use it. The shipped binaries already export the function and are unchanged.
- `x` is no longer declared `discrete`: it is a copy outside the `when`-clause.
- Four tests left the start voltage of three filter capacitors open; they are 0 V now, Dymola's choice.
- The documentation of both models, the README and the generated packages describe the repeatable step; the four tests name the start voltage.

## Verification

- `GFL_FrequencyStep` in Modelon Impact's FMU: 192 % of the range off Dymola before, 0.04 % now.
- All 16 tests of `Tests.Controls.IEEE_CIGRE` with Modelon Impact's FMUs: within 0.2 % of Dymola, except `SCRX9_vs_SCRX` (1.6 % in `dV`, the difference of two bus voltages with a range of 0.003 pu; it agrees at a tolerance of 1e-8).
- Dymola is identical before and after in the four tests compared, the two restart tests included.
- `tb958mo --check` reproduces both generated packages.

## Limits

Run in Dymola 2027x, OpenModelica 1.27.1 and Modelon Impact. A DLL that keeps state outside the state arrays of the standard, or reads its own previous outputs, cannot be repeated this way; the documentation says so. Packages generated without the state functions still call plain `step`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
