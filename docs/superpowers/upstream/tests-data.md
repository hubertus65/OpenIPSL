**Title:** fix: data of four tests

**Gist.** One test had no solution, two gave load steps in per unit where the parameter is in var, one test base used a fault impedance that OpenModelica never clears, and one folder is not part of the library.

## What

- `Tests.Events.TestBreaker`: impedances instead of constant-power loads. With the breaker open a constant-power load has no solution, and the test stopped at 0.1 s in every tool.
- `AVRTypeII_OEL_Test` and `ThreeWindingTransformer_Test`: load steps in var instead of per unit. The over-excitation limiter now acts. Its step is 9 Mvar; the 3.2 pu written there has no solution for a 20 MVA machine.
- `ThreeWindingTransformer_Test`: loads and machine in MW. Their values are per unit on 100 MVA and were converted as if in MVA, so the test ran at a hundredth of its power. The machine now starts at exactly the power flow given for it, 0.0801245 + j0.0592517 pu.
- `Tests.BaseClasses.SMIB`: fault impedance 1e-6 instead of `eps`.
- `Tests/GFCs/GFMs/Limiters` is removed: no `package.mo`, not in `package.order`, and the same tests are in `REGFMA1.Components.PQLimitersAndCntrlSchemes`.
- The changed tests describe their loads, load steps and fault impedance.

## Verification

- `TestBreaker` runs to 1.0 s with the same result in the three tools.
- OpenModelica now clears the fault in the five tests of `SourcesWithRealInputs` and agrees with Dymola.
- 89 tests extend `SMIB`. Run again in Dymola, they stay within 0.6 % of the range of the earlier results, nearly all below 0.05 %; the largest effect of the new impedance is 1.3e-5 rad in one bus angle during the fault.

## Limits

Run in Dymola 2027x, OpenModelica 1.27.1 and Modelon Impact. In `CurrentSourceReImInputConstant` Modelon Impact still stays at zero voltage after the fault, as before.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
