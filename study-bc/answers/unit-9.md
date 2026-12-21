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
\[\frac12\int_0^{2\pi}(4+4\cos\theta+\cos^2\theta)\,d\theta=\frac{9\pi}{2}.\]
The integral before halving is \(8\pi+0+\pi\). The result lies between the
areas of circles with radii \(1\) and \(3\).

## Area between polar curves

The radii agree when \(\cos\theta=0\), at \(\theta=\pm\pi/2\). The cardioid
is farther out between those angles. The area is
\[\frac12\int_{-\pi/2}^{\pi/2}(2\cos\theta+\cos^2\theta)\,d\theta=2+\frac{\pi}{4}.\]
The integral before halving is \(4+\pi/2\). The result is positive and less than
the area of the right half of the radius-\(2\) disk.

**Offline calculator lab: a garden border.** The radius \(2+\cos\theta\)
remains between 1 and 3 meters, so it is positive; one turn gives exactly one
boundary point on each ray. Equal radii give \(\cos\theta=0\), hence
\(\theta=\pm\pi/2\) on \([-\pi,\pi]\). Since cosine is positive between
these angles, the garden is farther out there. The desired region is the
right-hand crescent between the two boundaries.

At \(\theta=\pi/2\), the polar trace gives \(r=2\) meters and
\((x,y)=(0,2)\) meters, a common boundary point. The other is \((0,-2)\).
The Cartesian graph of `cos(x)` has roots near \(-1.571\) and \(1.571\) in
the stated view. These are angles, since \((2+\cos\theta)-2=\cos\theta\).
The algebra, positivity of both radii and the full-turn interval justify the
intersection count; sampling a graph cannot establish completeness on its own.

Using outer radius squared minus inner radius squared,
\[A=\frac12\int_{-\pi/2}^{\pi/2}((2+\cos\theta)^2-4)\,d\theta
=4+\frac{\pi}{4}\approx4.785\text{ square meters}.\]
Indeed \(\int_{-\pi/2}^{\pi/2}\cos\theta\,d\theta=2\) and
\(\int_{-\pi/2}^{\pi/2}\cos^2\theta\,d\theta=\pi/2\). The calculator's
numerical integral checks the result; it is not a symbolic proof. The result
is positive and less than the right half of the radius-3 disk, \(9\pi/2\)
square meters. Common errors include subtracting radii instead of their
squares, forgetting the factor \(1/2\), using degrees, and integrating the
signed difference over a full turn rather than the specified region.
