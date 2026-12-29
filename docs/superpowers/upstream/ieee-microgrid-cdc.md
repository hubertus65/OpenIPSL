**Draft issue for OpenIPSL/OpenIPSL** (not posted)

**Title:** Examples.Microgrids.IEEEMicrogrid: is `Cdc = 1e-6` F intended?

Both motor drives of the example set `Cdc=0.000001`. The default of `AC2DCandDC2AC` is 0.02 F.

With `Ldc = 0.001` H the DC link then resonates at 5 kHz, with almost no damping (`Rdc = 0.01` Ohm). With the default capacitance it
would be 36 Hz. The resonance decides how long the simulation takes: Modelon Impact with CVode needs 945,779 steps at a tolerance of 1e-4,
Dymola with Dassl 11,404.

Is the value intended, or was 0.001 F, or the default, meant? If it is intended, a sentence in the documentation of the example would help,
with a recommendation for an implicit solver such as Radau IIa.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
