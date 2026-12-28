**Title:** fix: N44 generators: remove connections of a connector to itself

**Gist.** Four generators of the Nordic 44 base case connect their pin to itself. The statement has no effect, and Modelon Impact warns about it.

## What

The four `connect` statements are removed. The pin is also connected to the machine; the models do not change.

## Limits

Run in Dymola 2027x. OpenModelica 1.27.1 does not start the Nordic 44 base case, with or without the change.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
