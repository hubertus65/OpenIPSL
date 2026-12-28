**Title:** fix: three-phase tests IEEE13 and IEEE4: values in SI units, sign of Q at the buses

**Gist.** The IEEE 13 node feeder now gives the published solution. Its angles were in degrees and its loads in MW, while the parameters have been in radians and W since 2020.

## What

- `IEEE13`: angles and loads in SI units. Dymola and Modelon Impact found no solution before, OpenModelica one without load.
- `IEEE4`: the start angles of two buses are removed. The transformer does not shift the phase, and in radians they lead Dymola to a second solution with 0.19 pu at the load. The result does not change.
- Three-phase `InfiniteBus` and `MeasurementBus`: the reactive power had the opposite sign of the one in the positive-sequence `InfiniteBus`.

| IEEE13 | published | three tools |
|---|---|---|
| active power of the source | 3577.2 kW | 3576.9 kW |
| reactive power | 1724.8 kvar | 1724.6 kvar |
| voltages at the compared buses | | within 0.0001 pu and 0.02 degrees |

**This changes the results** of every model that reads `Q` of the two buses.

## Limits

Run in Dymola 2027x, OpenModelica 1.27.1 and Modelon Impact.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
