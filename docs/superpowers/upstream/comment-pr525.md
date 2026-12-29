**Draft comment for upstream PR 525** (not posted)

`Tests.Controls.PSSE.ES.AC7B_FEX` does not start in Modelon Impact, while Dymola and OpenModelica run it and agree. The cause is the start value
of the exciter voltage in `AC7B`: `EFD(start=Efd0)` in `rotatingExciterWithDemagnetizationVarLim`. With `K_C = 1.1` it is 1.317 pu, so the input
of `FEX` begins at u = 1.1, where the characteristic is 0 and flat, and the Newton iteration finds no direction. The solution is 2.261 pu.

A start value that is also known before the initialization block, as PR 514 needs it for System Modeler:

```modelica
EFD(start=BaseClasses.invFEX(K_C=K_C, Efd0=Efd0, Ifd0=Efd0)),
```

In steady state `XADIFD` equals `EFD`, so this is the solution here (2.2607), and with `K_C = 0` it is `Efd0` as before.

Checked: Impact runs `AC7B_FEX` and agrees with Dymola within 0.01 % of the range. `AC7B`, `CTG2` and `STG2` give the same results as before in
Dymola, and agree within 0.04 % in Dymola, OpenModelica and Impact. Not run in System Modeler.
