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

State on 2026-12-25. Four are submitted; three wait, on the owner's decision. All seven are merged into `dev/Impact`. They start from
`upstream/master` d8b341e6, except the last one, which starts from the branch of upstream PR 523.

| Branch | Draft | Findings | State |
|---|---|---|---|
| `fix/deadband2` | `deadband2.md` | M33 | waits: kind of PSS/E's deadband `db2` |
| `fix/govhydroieee0-start` | `govhydroieee0.md` | M52 | waits: is the default `Pmin = 0.5` intended |
| `fix/powerfactory-pv-initialization` | `powerfactory-pv.md` | M36, M37 | PR 530 |
| `fix/ultc-single-step` | `ultc.md` | M35 | PR 529 |
| `fix/psat-motor-start` | `psat-motors.md` | M48 | PR 531 |
| `fix/tests-data` | `tests-data.md` | M31, M32, M40, M41 | PR 528 |
| `fix/cigre-repeatable-step` | `cigre-repeatable-step.md` | M34 | waits for PR 523 |

`dev/Impact` has the three upstream pull requests 514, 515 and 517, not our versions of these fixes.

## Round 5

State on 2026-12-28. All are submitted and merged into `dev/Impact`, which also has the maintainer's open pull requests
(`trial/upstream-open-prs`). They start from `upstream/master` d8b341e6, except the two that need an earlier branch.

| Branch | Draft | Findings | State |
|---|---|---|---|
| `fix/powerfactory-pv-trip` | `powerfactory-pv-trip.md` | M53, M54, M57 | PR 545; starts from the branch of PR 530 |
| `fix/opencps-noise-conjugate` | `opencps-noise.md` | M25 | PR 546; closes issue #459 |
| `fix/self-connections` | `self-connections.md` | M27 | PR 547 |
| `fix/ggov1-test-interval` | `ggov1-interval.md` | M51 | PR 548 |
| `fix/ultc-voltage-control-limits` | `ultc-voltage-control.md` | M16 | PR 549 |
| `fix/bus-frequency-jump` | `bus-frequency.md` | M49 | PR 550 |
| `fix/psat-wind-test` | `psat-wind-test.md` | M46 | PR 551 |
| `docs/psat-motor-startup` | `psat-motors-sup.md` | M55 | PR 552; starts from the branch of PR 531 |
| `fix/ge-turbine-start` | `ge-turbine.md` | M38 | PR 553 |
| `fix/three-phase-test-units` | `three-phase-units.md` | M45 | PR 554 |
| `fix/cim-start-speed` | `cim-start.md` | M44 | PR 555 |

`modcheck-openipsl-findings.md` is ModCheck PR 77, `openipsl-findings` (H1 to H6), merged.

## Round 6

State on 2026-12-29. All are merged into `dev/Impact` and submitted.

| Branch | Draft | Findings | State |
|---|---|---|---|
| `fix/ge-turbine-start` | `ge-turbine.md` | M58, M59, M65, M71 | PR 553, 5 new commits |
| `fix/powerfactory-pv-trip` | `powerfactory-pv-trip.md` | M63, M64, M69 | PR 545, 4 new commits |
| `fix/bus-frequency-jump` | `bus-frequency.md` | M62, M69 | PR 550, 2 new commits |
| `fix/psat-wind-test` | `psat-wind-test.md` | M66 | PR 551, 1 new commit |
| `fix/tests-data` | `tests-data.md` | M75 | PR 528, 1 new commit |
| `fix/psat-order4-start` | `psat-order4.md` | M74, M50 | PR 561 |
| `fix/start-values` | `start-values.md` | M75, M77 | PR 562 |
| none | `ieee-microgrid-cdc.md` | M60 | issue 563, a question to the author of the example |
| none | `comment-pr525.md` | M61 | comment on PR 525, posted |

`modcheck-variable-names.md` is for ModCheck, branch `exact-variable-names` (H7, H8): ModCheck PR 78.

## After round 6

State on 2026-12-29. Local only: not pushed, not submitted, not merged into `dev/Impact`. Starts from `upstream/master` d8b341e6.

| Branch | Draft | Findings | State |
|---|---|---|---|
| `fix/psat-solar-start` | `psat-solar-start.md` | M79 | ready; not run in Impact yet |
