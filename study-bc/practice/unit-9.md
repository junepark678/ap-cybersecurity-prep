# Unit 9 practice worksheet

Write a setup, a reason for the method and a check for each result. Give exact
values unless you choose a decimal to check your work. Use a separate sheet for
your calculations.

[Unit 9 guide](../guides/unit-9.md) · [Open the separate answer key after attempting the worksheet](../answers/unit-9.md)

## Derivatives of parametric curves

A sensor head moves along \(x=3t+2,\ y=t^2-2t\). At \(t=2\), give the point
and the equation of the tangent. Explain why the slope formula applies.

## Second derivatives of parametric curves

For \(x=t^3,\ y=t^2\) near \(t=1\), find \(d^2y/dx^2\) at \(t=1\).
Use its sign to state the concavity there.

## Arc length of a parametric curve

Find the exact length of \(x=t,\ y=\tfrac23(t+1)^{3/2}\) on \(0\le t\le2\).
Write the length integral in \(t\) before evaluating it.

## Vector-valued functions

A cart has velocity \(\vec{v}(t)=\langle4,2t+1\rangle\) in meters per second
and position \(\vec{p}(2)=\langle1,-3\rangle\) in meters. Find its acceleration
and its position at \(t=3\).

## Planar motion (velocity, speed and distance)

A trolley has velocity \(\vec{v}(t)=\langle3(t-1),4(t-1)\rangle\) in meters
per second for \(0\le t\le3\) seconds. Find its displacement and total distance.
Identify the time when it reverses direction.

## Slopes of polar curves

For \(r=1+\sin\theta\), find the Cartesian point and tangent slope at \(\theta=0\).
Show both Cartesian rates.

## Area enclosed by a polar curve

Find the total area inside \(r=3+2\sin\theta\). State an interval that traces the
boundary once and explain your choice.

## Area between polar curves

Find the area inside \(r=2\sin\theta\) and outside \(r=1\). Use a single
tracing of the first circle. Give the intersection angles and justify the
order of the two radii on the interval you integrate.

**Calculator lab — Survey outside a planted bed**

A scanner at a survey stake reaches \(r_S=5+2\sin\theta\) meters in direction
\(\theta\). The edge of a planted bed is \(r_B=4+2\cos\theta\) meters from
the same stake. The bed fills the segment from the stake to its edge on each ray.
Find the area the scanner reaches outside the bed. Use one counterclockwise turn
from the positive horizontal axis, with angles in radians.

**1. Set up by hand.** Explain why each ray meets each boundary once and why equal
radii give the crossings. Rewrite the radial difference as a shifted sine plus
a constant. Use it to justify how many crossings to expect in one turn. Predict
which boundary is farther out on the positive horizontal axis and on the
positive vertical axis.

**2. Draw and trace.** In an app section that allows graphing, open **Calculator**.
If the section allows both calculators, select **Graphing** under **Mode**.
A graphing-only section opens directly in that mode.
For standalone practice, open `app/dist/gallery-calculator.html` from the local
development build and choose **Graphing** under **Module calculator policy**.
Use an empty workspace or choose **Clear all** in an attempt reserved for this lab.
Select **Radians** and press **Reset view**. Type one row at a time, pressing
**Enter** after each.

```text
r=5+2*sin(theta) : 0<=theta<=2*pi
r=4+2*cos(theta) : 0<=theta<=2*pi
```

Under **Trace a path or sequence**, choose each curve from **Path or sequence**.
Enter `0` and then `1` in **Value of theta**, pressing **Enter** each time.
Record both radii at each angle from the text readout and compare their order.

**3. Find the angles.** Choose **Clear all**, then enter the row below. This
Cartesian graph uses \(x\) for the angle and \(y\) for the radial difference.
The polar trace samples a chosen angle. Use the Cartesian graph to find roots.

```text
y={0<=x<=2*pi:5+2*sin(x)-(4+2*cos(x))}
```

Under **Points**, set **Show** to **Roots** and read the **Points found** list.
Call the smaller and larger root \(a\) and \(b\). Keep at least six decimal
places. Give their units and test the sign of the radial difference on each
side of the roots and between them. Try the positive horizontal and vertical
axes and the end of the turn. Explain which interval to use.

**4. Find the area.** Write the polar area integral by hand. In a new row, type
`a=` followed by the smaller root and press **Enter**. Repeat with `b=` and
the larger root. Enter the area row below. Report the area to three decimal
places with units and give an upper bound from a disk that contains the scanner's
entire reach.

```text
integral(((5+2*sin(x))^2-(4+2*cos(x))^2)/2,a,b)
```

**Paper route.** Use the four axis rays to sketch the two boundaries. Solve the
shifted-sine equation for the angles and evaluate the area integral exactly by
expanding its squares and using the double-angle identity.
