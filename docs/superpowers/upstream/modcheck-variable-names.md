**Repository:** MBILLC/ModCheck, branch `exact-variable-names`

**Title:** Variable names: exact letter case, and only the names a case asks for

**Gist.** On Windows a case that asked for `LOAD.v` also got `load.v`, and three kinds of Impact runs kept variables that nobody asked for.

- **Letter case:** variable names are compared exactly on every system, in `variables:` and `exclude_variables:`. Names of artifact files are compared as before.
- **Impact:** the request for `a[11].b` also sends `a?11?.b`, because the server reads the brackets as a set of characters. What only that pattern matched is now removed for steady state, optimization and `compact` too, not only for dynamic simulations.
- A comment said that the server takes `channel[1]` literally. It does not; measured with four requests and corrected.

**This changes a run:** a name in the wrong letter case matched on Windows, and is now an error when the case is stored.

Tests: eight new checks in `case_errors_acceptance.py`. Checked live: 17 OpenIPSL tests with array elements on Impact.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
