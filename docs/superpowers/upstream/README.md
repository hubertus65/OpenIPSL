# Upstream pull requests

State on 2026-12-24. All branches start from `upstream/master` d8b341e6.

| Branch | Draft | State |
|---|---|---|
| `fix/opencps-breaker` | `opencps-breaker.md` | submitted, PR 519 |
| `fix/examples-tolerance` | `examples-tolerance.md` | submitted, PR 520 |
| `fix/examples-parameters` | `examples-parameters.md` | submitted, PR 521 |
| `ci/label-fork-prs` | none | submitted, PR 524: the label check fails for pull requests from forks |
| `fix/smooth-fault-application` | `smooth-fault.md` | submitted, PR 527; in `dev/Impact` |
| `docs/examples-corrections` | `examples-docs.md` | held: contains the commit of PR 520; submit after 520 is merged |
| `fix/exst1-limiter-condition` | `exst1.md` | not submitted: upstream PR 515 makes the same change, checked against PSS/E |
| `fix/ac7b-exciter-start-values` | `ac7b.md` | not submitted: upstream PR 514 covers the start values; the unused `max_lim0` and the second `Efd0` remain |
| `fix/pi-no-windup-reset-condition` | `pi-no-windup.md` | not submitted: upstream PR 517 replaces the switched hold, and reports that a corrected condition makes `AC7B2` stop advancing |

## Round 4

State on 2026-12-25. All seven are local, not pushed and not submitted; all are merged into `dev/Impact`. They start from
`upstream/master` d8b341e6, except the last one, which starts from the branch of upstream PR 523.

| Branch | Draft | Findings |
|---|---|---|
| `fix/deadband2` | `deadband2.md` | M33; question about PSS/E's deadband |
| `fix/govhydroieee0-start` | `govhydroieee0.md` | M52; question about `Pmin` |
| `fix/powerfactory-pv-initialization` | `powerfactory-pv.md` | M36, M37 |
| `fix/ultc-single-step` | `ultc.md` | M35 |
| `fix/psat-motor-start` | `psat-motors.md` | M48 |
| `fix/tests-data` | `tests-data.md` | M31, M32, M40, M41 |
| `fix/cigre-repeatable-step` | `cigre-repeatable-step.md` | M34; needs PR 523 first |

`dev/Impact` has the three upstream pull requests 514, 515 and 517, not our versions of these fixes.
