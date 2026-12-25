within OpenIPSL.Tests.NonElectrical.Nonlinear;
model Deadband2 "Deadband2 with no, a small and a very wide deadband, driven by the same sine"
  extends Modelica.Icons.Example;
  Modelica.Blocks.Sources.Sine u(amplitude=1, f=0.05) "Input"
    annotation (Placement(transformation(extent={{-60,-10},{-40,10}})));
  OpenIPSL.NonElectrical.Nonlinear.Deadband2 none(db=0) "Output equals the input"
    annotation (Placement(transformation(extent={{0,30},{20,50}})));
  OpenIPSL.NonElectrical.Nonlinear.Deadband2 small(db=0.2) "Output follows at a distance of 0.2"
    annotation (Placement(transformation(extent={{0,-10},{20,10}})));
  OpenIPSL.NonElectrical.Nonlinear.Deadband2 wide(db=2) "Output never moves"
    annotation (Placement(transformation(extent={{0,-50},{20,-30}})));
equation
  connect(u.y, none.u)
    annotation (Line(points={{-39,0},{-20,0},{-20,40},{-2,40}}, color={0,0,127}));
  connect(u.y, small.u)
    annotation (Line(points={{-39,0},{-2,0}}, color={0,0,127}));
  connect(u.y, wide.u)
    annotation (Line(points={{-39,0},{-20,0},{-20,-40},{-2,-40}}, color={0,0,127}));
  annotation (experiment(StopTime=40, Tolerance=1e-06),
    Documentation(info="<html>
<p>The block <a href=\"modelica://OpenIPSL.NonElectrical.Nonlinear.Deadband2\">Deadband2</a> three times, driven by a
sine of amplitude 1.</p>
<p>What to plot, together with <code>u.y</code>:</p>
<ul>
<li><code>none.y</code> (<code>db = 0</code>): equal to the input.</li>
<li><code>small.y</code> (<code>db = 0.2</code>): amplitude 0.8. After each reversal of the input the output stands still
until the input has come back by 0.4.</li>
<li><code>wide.y</code> (<code>db = 2</code>): stays at its start value 0, because the input never leaves the band.</li>
</ul>
</html>"));
end Deadband2;
