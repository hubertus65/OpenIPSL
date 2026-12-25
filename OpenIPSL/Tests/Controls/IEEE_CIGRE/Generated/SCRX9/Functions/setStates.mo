within OpenIPSL.Tests.Controls.IEEE_CIGRE.Generated.SCRX9.Functions;
impure function setStates "Write the DLL states of an instance: the states its next step starts from"
  input Instance dll "DLL instance";
  input Real x[:] "The 6 double, 0 float and 0 int states, as Real, in this order";
  input Integer n "Number of states to write (6)";
  output Integer status "0 ok, -1 NULL instance, -2 size mismatch (nothing is then written)";
  external "C" status = SCRX9_oipsl_setStates(dll, x, n)
    annotation (Library="SCRX9", LibraryDirectory="modelica://OpenIPSL/Resources/Library");
  annotation (Documentation(info="<html>
<p>
The counterpart of <a href=\"modelica://OpenIPSL.Tests.Controls.IEEE_CIGRE.Generated.SCRX9.Functions.getStates\">getStates</a>: copies <code>x</code> into the state arrays of the instance. The function is <code>impure</code> because it changes the instance.
</p>
</html>"));
end setStates;
