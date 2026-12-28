**Title:** fix: OpenCPS noise injection: active power with the conjugate of the current

**Gist.** `P` was the real part of `v*i` without the conjugate, so the injected power was too large by `1/cos(2*theta)`, `theta` being the angle of the bus voltage: twice as large at 30 degrees.

## What

`P = vr*ir + vi*ii`. At 30 degrees the power at the pin now equals that of the noise generator.

In `Network_Expanded_Noise` the angle reaches 10.8 degrees, a factor of up to 1.08. The noise there is 1e-4 pu, so its bus voltages and speeds do not change visibly.

Closes #459

## Limits

Run in Dymola 2027x and Modelon Impact. OpenModelica 1.27.1 does not start this example, with or without the change.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
