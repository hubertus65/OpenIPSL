**Title:** fix: start values that belong to the power flow, in nine examples and a transformer test

**Gist.** All start values of buses, machines and loads were compared with the solution at the first instant. These did not belong to it.

## What

- `TwoWindingTransformer_Test`: the load is 0.03 + j0.001 pu on 100 MVA, but was converted as if in MVA, to 30 kW. The machine's power flow belongs to another network, and its base voltage was 13.8 MV. The load is now 3 MW, and the machine has the power flow of this network. **The powers in this test are a hundred times larger than before.**
- `RaPIdExperiments` (four models): the load angle of -0.576 degrees stood as radians.
- `IEEE_14_Buses`, bus B7: 1.036 pu instead of 1.09, the value of B8.
- `IEEE_9_Buses_Statcom`, bus B8: 1.016 pu instead of 1.025.
- `OpenCPS` networks (three), bus B4: the voltage of the load connected to it.

In the examples these values are guesses for the solver at the start; their results do not change.

## Limits

Run in Dymola 2027x, OpenModelica 1.27.1 and Modelon Impact, which agree within 0.2 % of the range. Not compared with PSAT or PSS/E.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
