within OpenIPSL.Tests.Controls.IEEE_CIGRE.Generated.GFM_GFL_IBR_PWM_Model.Functions;
impure function stepStates "Advance the DLL by one base sample from given states, and read the states after it"
  input Instance dll "DLL instance";
  input Modelica.Units.SI.Time t "Simulation time handed to the DLL";
  input Real u[:] "The 12 scalar inputs in the DLL's order and units, as for step";
  input Integer ny "Number of scalar outputs to read (12)";
  input Real xBefore[:] "The 36 states the step starts from";
  output Real y[ny] "The 12 scalar outputs in the DLL's order and units, as for step";
  output Integer status "Status of step, or that of setStates or getStates if one of them fails";
  output Real x[size(xBefore, 1)] "States after the step: the states the next step starts from";
protected
  Integer statusStates "Status of setStates, then of getStates";
algorithm
  statusStates := setStates(dll, xBefore, size(xBefore, 1));
  (y, status) := step(dll, t, u, ny);
  if statusStates <> 0 then
    status := statusStates;
  end if;
  (x, statusStates) := getStates(dll, size(xBefore, 1));
  if statusStates <> 0 and (status == 0 or status == 1) then
    status := statusStates;
  end if;
  annotation (Documentation(info="<html>
<p>
<a href=\"modelica://OpenIPSL.Tests.Controls.IEEE_CIGRE.Generated.GFM_GFL_IBR_PWM_Model.Functions.setStates\">setStates</a>, <a href=\"modelica://OpenIPSL.Tests.Controls.IEEE_CIGRE.Generated.GFM_GFL_IBR_PWM_Model.Functions.step\">step</a>, then <a href=\"modelica://OpenIPSL.Tests.Controls.IEEE_CIGRE.Generated.GFM_GFL_IBR_PWM_Model.Functions.getStates\">getStates</a>, in this order.
</p>
<p>
A call may be repeated and gives the same result again. A tool is free to evaluate a <code>when</code>-equation more than once at one event, and some do; with <code>step</code> alone every evaluation would advance the DLL by one more base sample. Call it with <code>pre(x)</code> as <code>xBefore</code>. A model that keeps state outside the state arrays of the standard, or reads its own previous outputs, cannot be repeated this way.
</p>
</html>"));
end stepStates;
