**Title:** fix: Examples: state a solver tolerance of 1e-6

**Gist.** 46 of the 74 runnable examples stated no `Tolerance`, so each tool used its own default, and 7 stated a loose one. They now state 1e-6, as the other 21 do. Only `Tolerance` changes.

## Why

At 1e-4, Dymola's default, many results are not converged. 17 examples move by more than 1 % of the range with the new tolerance, at most 9.2 % (CampusGridB). Two tools then differ by several percent although the model is the same in both.

`DAEMode.SMIB_Examples.Example_1Mod.Network` gets 1e-8. Its machine loses synchronism, so solver errors grow: at 1e-6 Dymola and Modelon Impact end 13 % of the range apart in `G1.P`, at 1e-8 0.15 %.

## Verification

Dymola 2027x, all 74 examples: the new results are within 0.48 % of a run at a tenth of the tolerance. The CPU time together rises from 231 s to 261 s; IEEEMicrogrid takes 23 s instead of 5 s.

## Limits

This makes the results reproducible, not correct: they are not compared with PSAT or PSS/E here.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
