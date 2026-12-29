**Title:** fix: BusFrequency removes every angle step of an event, not only the first

**Gist.** If the angle of a bus steps twice in one event, because something switches in response to the first step, the second step stayed in the frequency that the relays see.

## What

The `when` clause became active once per event. It now becomes active again as long as a step above `dthJump` is left. `dthJump` has a lower bound of 1e-6 instead of 0, because with 0 the rounding of the angle would count as a step.

With steps of 0.3 and 0.0056 rad in one event the frequency was 0.022 Hz off afterwards, in all three tools. The new test `TestBusFrequencyTwoSteps` has these steps: 60.022 Hz before, 60 Hz now. A single step, two steps 1 ms apart and a step of 0.0051 rad give the same frequency as before.

## Limits

More than 8 Hz off the nominal frequency the block takes the turning of the angle for steps and reads too little, as before. The documentation now says so, and how to raise the limit with `dthJump`.

Run in Dymola 2027x, OpenModelica 1.27.1 and Modelon Impact. Not compared with PSS/E.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
