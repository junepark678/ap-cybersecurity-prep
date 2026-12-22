# Unit 9 · Parametric curves, vectors and polar coordinates

**Scope** BC-only. [Study checklist](../checklist.md) · [Unit 9 reference](../reference/unit-9.md)

## Prerequisites

- Differentiate \(t^3\), \(\sin t\) and \(\cos t\) with respect to \(t\). Check for \(3t^2\), \(\cos t\) and \(-\sin t\).
- Integrate \(2t\) from \(1\) to \(3\). Check for \(8\) using the Fundamental Theorem of Calculus.
- Place \((2,\pi/2)\) in polar coordinates. The angle is in radians, so the point is two units above the origin.
- For a moving point, keep position, velocity and speed in separate lines of your work. Review the [notation](../reference/unit-9.md#notation) before using the formulas.

## Derivatives of parametric curves

Read \(x(t)\) and \(y(t)\) at the same parameter value. An arrow on the curve shows the
direction in which the point moves as \(t\) increases.

### Worked example

Let \(x=2t-1\) and \(y=t^2+1\) for \(0\le t\le2\). Find the tangent at \(t=1\).
The point is \((1,2)\). Since \(x'(1)=2\) and \(y'(1)=2\), the slope is \(1\), and the
tangent is \(y-2=x-1\).

![The point travels from left to right along a rising curve, with a dashed tangent at t = 1.](../assets/parametric-tangent.svg)

Read the axes first. The horizontal axis is \(x\) and the vertical axis is \(y\).
The solid curve runs from \((-1,1)\) through \((1,2)\) to \((3,5)\), in that order.
The arrow follows increasing \(t\). The dashed line through the middle point rises
one unit per unit to the right.

### Why it works

At \(t=1\), \(x'(1)\ne0\), so \(y\) is locally a function of \(x\). The chain rule
gives \(dy/dx=y'(t)/x'(t)\).

### Error check

The secant from \(t=1\) to \(t=1.1\) rises \(0.21\) while moving \(0.2\) to the right.
Its slope \(1.05\) is close to the tangent slope.

[Practice the parametric tangent](../practice/unit-9.md#derivatives-of-parametric-curves)

## Second derivatives of parametric curves

Differentiate the slope as a function of \(t\), then convert that rate to change per
unit of \(x\).

### Worked example

For \(x=t^2\) and \(y=t^3\) on \(1\le t\le3\), find \(d^2y/dx^2\) at \(t=2\).
The first derivative is \(3t^2/(2t)=3t/2\). Its \(t\)-derivative is \(3/2\).
Dividing by \(x'(t)=2t\) gives \(3/(4t)\), so the answer is \(3/8\).

### Why it works

Here \(x'(t)>0\) on the interval, so \(x\) is a local coordinate. Applying the chain
rule to \(dy/dx\) gives
\[\frac{d^2y}{dx^2}=\frac{1}{x'(t)}\frac{d}{dt}\left(\frac{dy}{dx}\right).\]

### Error check

From \(t=1.9\) to \(t=2.1\), the slope rises from \(2.85\) to \(3.15\) while \(x\)
increases from \(3.61\) to \(4.41\). The slope change per unit of \(x\) is \(0.375\),
which agrees with \(3/8\). The positive second derivative agrees with the graph bending upward.

[Practice the parametric second derivative](../practice/unit-9.md#second-derivatives-of-parametric-curves)

## Arc length of a parametric curve

Arc length adds the magnitudes of small movements along a curve. Identify the bounds
in the parameter before integrating.

### Worked example

Find the length of \(x=t-\sin t,\ y=1-\cos t\) for \(0\le t\le\pi\).
The derivative components are \(1-\cos t\) and \(\sin t\). Therefore
\[v=\sqrt{(1-\cos t)^2+\sin^2t}=\sqrt{2-2\cos t}.\]
Using \(1-\cos t=2\sin^2(t/2)\), this becomes
\(v=2|\sin(t/2)|=2\sin(t/2)\), since \(0\le t/2\le\pi/2\).
Thus
\[L=\int_0^\pi 2\sin(t/2)\,dt=4.\]

### Why it works

The curve is smooth with continuous derivatives, and increasing \(x(t)\) means it is
traced once on the given interval. A short parameter step changes both coordinates,
so the Pythagorean theorem gives the length integrand \(\sqrt{(x')^2+(y')^2}\).

### Error check

The endpoints are \((0,0)\) and \((\pi,2)\), so their straight-line distance is
\(\sqrt{\pi^2+4}\), about \(3.72\). This chord is shorter than the arc length, 4,
as expected.

[Practice parametric arc length](../practice/unit-9.md#arc-length-of-a-parametric-curve)

## Vector-valued functions

A position vector \(\vec{p}(t)\) holds both coordinates. A derivative or integral
acts on each component.

### Worked example

A rover has velocity \(\vec{v}(t)=\langle 2t,3t^2-1\rangle\) in meters per second and
position \(\vec{p}(1)=\langle4,2\rangle\) in meters. Find the acceleration and the
position at \(t=2\).

The acceleration is \(\vec{a}(t)=\langle2,6t\rangle\) in meters per second squared.
Integrating the components from \(1\) to \(2\) gives changes of \(3\) and \(6\) meters.
Adding the initial position gives \(\vec{p}(2)=\langle7,8\rangle\).

### Why it works

The velocity components are rates of change of the position components. The
Fundamental Theorem of Calculus recovers each change from its continuous rate.
In general the position here is \(\vec{p}(t)=\langle3+t^2,2+t^3-t\rangle\).

### Error check

Substitute \(t=1\) in the position formula to recover \(\langle4,2\rangle\),
then differentiate both components to recover the given velocity.

[Practice vector differentiation and integration](../practice/unit-9.md#vector-valued-functions)

## Planar motion (velocity, speed and distance)

Displacement is a vector. Speed is the magnitude of velocity. Distance traveled
is the integral of speed.

### Worked example

A skater has velocity \(\vec{v}(t)=\langle3\cos t,3\sin t\rangle\) in meters per second
for \(0\le t\le\pi\) seconds. Find the displacement, speed and distance traveled.

Integrating the velocity components gives \(3\sin\pi-3\sin0=0\) and
\(-3\cos\pi+3\cos0=6\), so the displacement is \(\langle0,6\rangle\) meters.
The speed is \(\sqrt{9\cos^2 t+9\sin^2 t}=3\) meters per second. Integrating this
constant speed over \(\pi\) seconds gives a distance of \(3\pi\) meters.

### Why it works

Integrating signed components accumulates net change on each axis. Integrating the
continuous norm adds all short distances, regardless of direction.

### Error check

The horizontal velocity changes sign at \(t=\pi/2\), which explains the cancellation.
The distance \(3\pi\) exceeds the magnitude of the displacement, \(6\).

[Practice displacement, speed and distance](../practice/unit-9.md#planar-motion-velocity-speed-and-distance)

## Slopes of polar curves

Use \(x=r\cos\theta\), \(y=r\sin\theta\) and treat \(\theta\) as the parameter.
If \(r<0\), locate the point on the ray opposite the angle.

### Worked example

Find the tangent slope of \(r=3+2\sin\theta\) at \(\theta=0\). Here \(r=3\)
and \(r'=2\), so the point is \((3,0)\). The Cartesian rates are
\(dx/d\theta=r'\cos\theta-r\sin\theta=2\) and
\(dy/d\theta=r'\sin\theta+r\cos\theta=3\).
Their ratio gives slope \(3/2\).

### Why it works

The product rule gives the Cartesian rates. Since \(dx/d\theta\ne0\) at the given
angle, the chain rule gives their ratio as the tangent slope.

### Error check

As \(\theta\) increases slightly past zero, both \(x\) and \(y\) increase.
The positive slope agrees with those signs.

[Practice a polar tangent](../practice/unit-9.md#slopes-of-polar-curves)

## Area enclosed by a polar curve

A ray sweeps a small sector of area about \(\tfrac12r^2\,\Delta\theta\).
Use radians and an interval that sweeps the region once.

### Worked example

Find the area enclosed by \(r=4\cos\theta\) for
\(-\pi/2\le\theta\le\pi/2\). The radius stays nonnegative and the rays cover
the enclosed region once. With \(\cos^2\theta=(1+\cos(2\theta))/2\),
\[A=\frac12\int_{-\pi/2}^{\pi/2}16\cos^2\theta\,d\theta=4\pi.\]

### Why it works

The polar area formula sums sectors on the given rays. These rays point into the
right half-plane and each runs from the origin to one boundary point.

### Error check

Multiplying the original equation by \(r\) gives \(x^2+y^2=4x\). Completing the
square gives a circle of radius \(2\), so the area is \(4\pi\) square units.

[Practice area enclosed by a polar curve](../practice/unit-9.md#area-enclosed-by-a-polar-curve)

## Area between polar curves

On each ray, identify the larger and smaller nonnegative radius. Split the integral
when the order changes within the target region.

### Worked example

Find the area inside \(r=4\cos\theta\) and outside \(r=2\sqrt2\). Along the
right-facing rays, equality requires \(\cos\theta=\sqrt2/2\), so the boundaries
meet at \(\theta=-\pi/4\) and \(\theta=\pi/4\). At zero the two radii are
\(4\) and \(2\sqrt2\). The region outside the origin-centered circle exists only
between those angles.

\[A=\frac12\int_{-\pi/4}^{\pi/4}(16\cos^2\theta-8)\,d\theta
=4.\]

### Why it works

Each contributing ray spans radii from \(2\sqrt2\) to \(4\cos\theta\). Subtract the inner
sector's area from the outer sector's area before summing. The square applies to
each radius separately.

### Error check

The integrand is nonnegative and zero at both intersection angles. The result is
\(4\) square units, which is less than the whole off-center circle's area \(4\pi\).

[Practice area between two polar curves](../practice/unit-9.md#area-between-polar-curves)
