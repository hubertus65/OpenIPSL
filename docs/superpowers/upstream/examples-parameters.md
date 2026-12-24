**Title:** fix: Examples and PSSE models: base voltages, literals, duplicate and start values

**Gist.** Small corrections that leave every example result unchanged in Dymola.

| Where | before | with this change |
|---|---|---|
| Nordic 44 bus 3360, two models | `V_b=135` | `V_b=135000`, as in `Nordic44_Base_Case_StateEvents` |
| OpenCPS `Network_Expanded_Noise`, `T1` | `VB2=2400` | `VB2=24000`, as `VNOM2` |
| 26 models | `2220000000`, too large for a 32-bit Integer | `2220e6` |
| `Network_Expanded_Noise` | no `GlobalSeed` | an `inner GlobalSeed` with the default settings |
| `baseMachine.QELEC` | starts from `p0`, described as electrical power | starts from `q0`, reactive power |
| AC8B, ESAC1A, ESAC2A | `Efd0` declared again | declared in `BaseExciter` only |

## Verification

Dymola 2027x: 0.00 % of the range in the variables of interest of all 74 examples; bit-identical in the tests of the exciters.

## Limits

Run in Dymola 2027x and Modelon Impact. Not run in OpenModelica or System Modeler. 

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01UmNZkR1a9GQBDoVAxwFbV9
