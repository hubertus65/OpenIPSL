**Repository:** MBILLC/ModCheck, branch `openipsl-findings`

**Title:** Errors that hid themselves: six findings from the OpenIPSL runs

**Gist.** Six cases in which a run went on, or stopped, without saying what was wrong.

- **CI workspace on Impact:** the library versions that `uses(...)` names are attached. Impact attached the newest installed one, and every model then failed with misleading errors. A version, or a library, that the server does not have is an error. Installed libraries are attached as dependencies, so that deleting the workspace leaves them alone.
- **Failed Impact case:** its text holds the first error of the log and its end, instead of the last 2000 characters, which were often only warnings.
- **No stored reference:** an error of that case (`MISSING`, with the reason, exit code 1). It used to end the whole run.
- **Variable not in the result:** storing the case fails and names it. The reference was stored without the variable.
- **Array elements on Impact:** `a[11].b` works as it is written in `variables:`.
- **OpenModelica:** of several rows at one instant the first and the last are kept, not the steps of the event iteration.

**This changes a run:** a case list with a misspelt variable no longer stores that case.

Tests: `case_errors_acceptance.py` and `impact_ci_workspace_acceptance.py`, both in `ci.yml`. Checked live as well: the workspace script against an Impact server (with a left-over workspace), array elements in three Impact tests, and four OpenModelica cases that had three rows at one instant.

Not covered: names that were not requested are removed only for dynamic simulations, not for steady state, optimization and `compact`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
