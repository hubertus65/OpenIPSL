within OpenIPSL.NonElectrical.Nonlinear;
model Deadband2 "Deadband with hysteresis (backlash)"
  extends Modelica.Blocks.Interfaces.SISO;
  parameter Real db=0.1 "Half width of the deadband; 0 passes the input through" annotation (Evaluate=true);
  parameter Types.Time Tf=0.01 "Time constant with which the output follows the input outside the deadband";
protected
  Real e=u - y "Distance between input and output";
initial equation
  if db > 0 then
    y = u;
  end if;
equation
  if db > 0 then
    Tf*der(y) = noEvent(if e > db then e - db elseif e < -db then e + db else 0);
  else
    y = u;
  end if;
  annotation (Documentation(info="<html>
<p>
The output stands still as long as the input is within <code>db</code> of it. When the input moves further away, the
output follows it at the distance <code>db</code>. After a reversal, the input has to travel <code>2*db</code> before the
output moves again. With <code>db = 0</code> the output equals the input.
</p>
<p>
The output is a continuous state: outside the deadband it approaches the input with the time constant <code>Tf</code>, so
that it lags the input by <code>Tf</code> (10 ms by default) while it moves. It starts at the value of the input.
</p>
</html>", revisions="<html>
<table cellspacing=\"1\" cellpadding=\"1\" border=\"1\">
<tr>
<td><p>Last update</p></td>
<td><p>2026-12-25 by <a href=\"https://github.com/hubertus65\">@hubertus65</a>, see Revisions</p></td>
</tr>
<tr>
<td><p>Revisions</p></td>
<td><p>2026-12-25: the output follows the input outside the deadband, as described here. Before, it was assigned only at
the instant the input crossed the edge of the band, where the new value equals the old one, so that with <code>db > 0</code> it never moved. The output is now a state, with the new parameter
<code>Tf</code>.</p></td>
</tr>
</table>
</html>"));
end Deadband2;
