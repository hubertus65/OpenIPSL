**Title:** fix: three GGOV1 tests: output interval shorter than the transport lag

**Gist.** `GGOV1Diesel`, `GGOV1LoadLimit` and `GGOV1DULoadLimit` have a transport lag of 0.01 s and stored a point every 0.02 s. OpenModelica's result depends on that interval.

## What

`Interval=0.002`. The difference between OpenModelica and Dymola after the fault falls from 1.4 to 1.5 % of the range to 0.6 to 0.9 %; 0.005 is not enough. The models do not change.

## Limits

Run in Dymola 2027x, OpenModelica 1.27.1 and Modelon Impact.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
