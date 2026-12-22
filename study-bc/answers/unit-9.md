# Unit 9 practice answer key

[Return to the worksheet](../practice/unit-9.md) · [Unit 9 guide](../guides/unit-9.md)

## Derivatives of parametric curves

At \(t=2\) the point is \((8,0)\). Since \(dx/dt=3\ne0\), the slope is
\((2t-2)/3=2/3\) at \(t=2\). The tangent \(y=\tfrac23(x-8)\) passes through \((8,0)\).

## Second derivatives of parametric curves

For \(t\) near \(1\), \(dx/dt=3t^2>0\). The slope is \(2/(3t)\), so the
second derivative is \(\left(-2/(3t^2)\right)/(3t^2)=-2/(9t^4)\).
At \(t=1\) this equals \(-2/9\). The graph is concave down there, which agrees
with its slope decreasing as \(t\) and \(x\) increase.

## Arc length of a parametric curve

The derivative components are \(1\) and \(\sqrt{t+1}\). The curve is smooth
on the interval and \(x\) increases throughout, so the length is
\[\int_0^2\sqrt{1+(t+1)}\,dt=\frac23(8-2\sqrt{2}).\]
This is about \(3.45\). The speed factor is between \(\sqrt{2}\) and \(2\),
so the length should be between \(2\sqrt{2}\) and \(4\).

## Vector-valued functions

Differentiate to get acceleration \(\langle0,2\rangle\) meters per second squared.
Integrate from \(2\) to \(3\) to get \(\langle4,6\rangle\) meters of change, since
\([t^2+t]_2^3=6\). Add \(\langle1,-3\rangle\) to get \(\vec{p}(3)=\langle5,3\rangle\)
in meters. The average vertical velocity \(6\) lies between \(5\) and \(7\).

## Planar motion (velocity, speed and distance)

Integrating \(t-1\) over \([0,3]\) gives \(3/2\), so the displacement is
\(\langle9/2,6\rangle\) meters. At \(t=1\), both components go through zero and
reverse sign. The speed is \(5|t-1|\) meters per second. Integrating it on
\([0,1]\) and \([1,3]\) gives \(5/2+10=25/2\) meters. This exceeds the
displacement magnitude \(15/2\), as expected after a reversal.

## Slopes of polar curves

At \(\theta=0\), \(r=r'=1\), giving \((1,0)\). The product rule gives
\(dx/d\theta=r'\cos\theta-r\sin\theta=1\) and \(dy/d\theta=r'\sin\theta+r\cos\theta=1\).
Both rates are positive and their ratio gives slope \(1\).

## Area enclosed by a polar curve

Since \(r\ge1\), a full turn \(0\le\theta\le2\pi\) sweeps the region once.
\[A=\frac12\int_0^{2\pi}(3+2\sin\theta)^2\,d\theta
=\frac12\int_0^{2\pi}(9+12\sin\theta+4\sin^2\theta)\,d\theta=11\pi.\]
The three terms integrate to \(18\pi\), \(0\), and \(4\pi\), respectively,
before halving. The result lies between the areas of circles with radii \(1\) and \(5\).

## Area between polar curves

On \([0,\pi]\), \(r=2\sin\theta\) traces the circle of radius one
centered at \((0,1)\) once. Its radius from the pole is at least one
from \(\pi/6\) to \(5\pi/6\), with equality at the two endpoints.
Subtract the area swept out by the unit radius on those rays.
\[A=\frac12\int_{\pi/6}^{5\pi/6}(4\sin^2\theta-1)\,d\theta
=\frac12[\theta-\sin(2\theta)]_{\pi/6}^{5\pi/6}
=\frac{\pi}{3}+\frac{\sqrt3}{2}.\]
This is less than the area \(\pi\) of the first circle. Integrating through
a second half-turn would trace the same circle again.

**Calculator lab — Survey outside a planted bed**

**1. Set up by hand.** The scanner radius ranges from \(3\) to \(7\) meters,
and the bed radius ranges from \(2\) to \(6\) meters. Both radii are positive
throughout a turn. Each boundary gives one point per ray, so a common point must
use the same angle (up to a full turn) and radius. The radial difference is
\[
D(\theta)=r_S-r_B=1+2\sin\theta-2\cos\theta
=1+2\sqrt{2}\sin(\theta-\pi/4).
\]
The sine equals \(-1/(2\sqrt{2})\) twice per full period. On the positive
horizontal axis, the bed reaches farther (\(6\) m versus \(5\) m). On the
positive vertical axis the scanner reaches farther (\(7\) m versus \(4\) m).

**2. Draw and trace.** In row order, the app labels the paths `polar1` and
`polar2`. The text traces should give these radii.

| Angle (radians) | Scanner radius (m) | Bed radius (m) |
| ---: | ---: | ---: |
| 0 | 5 | 6 |
| 1 | 6.683 | 5.081 |

The order reverses, so at least one crossing lies between these two angles.
The four axis radii, starting east and turning counterclockwise, are
\((5,7,5,3)\) for the scanner and \((6,4,2,4)\) for the bed, in meters.

**3. Find the angles.** Let \(d=\arcsin(1/(2\sqrt{2}))\), with
\(0<d<\pi/4\). The roots in one turn are
\[
a=\pi/4-d\approx0.4240310395,\qquad
b=5\pi/4+d\approx4.288357941
\]
in radians. The second angle uses the other solution of the sine equation,
\(\theta-\pi/4=\pi+d\). The checks \(D(0)=-1\), \(D(\pi/2)=3\) and
\(D(2\pi)=-1\) give the signs on the three intervals. Continuity and exactly
two zeros imply that the scanner is farther out only between \(a\) and \(b\).
The zeros on the Cartesian plot give angles. Its vertical coordinate measures
the radial difference in meters.

**4. Find the area.** On those rays the strip covers radii from \(r_B\) to
\(r_S\). The wedge formula \(\tfrac12r^2\,d\theta\) gives
\[
A=\tfrac12\int_a^b[(5+2\sin\theta)^2-(4+2\cos\theta)^2]\,d\theta.
\]
After expansion, the integrand including the factor of one-half is
\(9/2+10\sin\theta-8\cos\theta-2\cos(2\theta)\). An antiderivative is
\((9/2)\theta-10\cos\theta-8\sin\theta-\sin(2\theta)\).
At these endpoints, the sine and cosine each change by \(-\sqrt{7}/2\),
and \(\sin(2b)=\sin(2a)\). Since \(b-a=\pi+2d\), the exact area is
\[
9(\pi/2+d+\sqrt{7})\ \text{m}^2.
\]
This gives \(41.2012328559\) before rounding, so the result is
\(41.201\) square meters, between zero and the enclosing disk area
\(49\pi\) square meters.

**Common mistakes.** Square each radius before subtracting. Squaring the radial
gap gives the area of a different wedge. Integrating over the whole turn counts a
negative contribution where the bed contains the scanner's reach. Use radians
throughout, keep extra root digits until the final rounding, and distinguish the
angle of a crossing from its location in the polar plot.
