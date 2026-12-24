**Title:** docs: Examples and User's Guide: correct names, links and variables of interest

**Gist.** Corrections found while running every example in two tools. No equation or parameter changes.

- **Variables of interest that do not exist:** `Bus7.v` to `Bus9.v` in the IEEE 9 bus examples (`B7` to `B9`), `Gen1` to `Gen3` in Tutorial Example_3 (`gen1` to `gen3`).
- **Variables of interest added** to the ten examples that named none.
- **Nordic 44 StateEvents and StateEvents2:** the faulted bus (5603) and the names of the models to compare with.
- **Links:** six on the front page into the User's Guide, one to Testing; one to a folder that does not exist is removed.
- **Wrong names:** `GenEventTest` uses EXST1, not SCRX; the discrete AVR examples use `Modelica.Clocked`, not `Modelica_Synchronous`; the `baseMachine` icon.
- **OpenCPS Network:** its breaker does not close within the 10 s.

The HTML, syntax and deprecation checks of the CI pass.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
