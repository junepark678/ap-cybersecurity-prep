# Unit 9 reference sheet

[Unit 9 guide](../guides/unit-9.md) · [Study checklist](../checklist.md)

## Notation

- \(t\) is a parameter and may represent time. Primes on \(x(t)\) and \(y(t)\) mean derivatives with respect to \(t\).
- \(\vec{p}(t)=\langle x(t),y(t)\rangle\) is a position vector. Angle brackets hold vector components.
- In polar coordinates, \(r\) is signed radius and \(\theta\) is measured counterclockwise from the positive \(x\)-axis in radians. A negative \(r\) places the point on the opposite ray. For example \((-2,\pi/2)\) in polar coordinates gives \((0,-2)\) in Cartesian coordinates.
- \(\|\vec{v}(t)\|\) is the nonnegative magnitude of the velocity vector. Use units of length per time for speed and square units for area.

## Parametric curves

| Find | Use | Check |
| --- | --- | --- |
| Tangent slope | \(y'/x'\) | Use this ratio where \(x'\ne0\). With \(x'=0\) and \(y'\ne0\), the tangent is vertical. If both vanish, examine the local curve. |
| Second derivative | \(\dfrac{1}{x'}\dfrac{d}{dt}(y'/x')\) | Differentiate the whole slope with respect to \(t\), then divide by \(x'\). |
| Arc length | \(\int_a^b\sqrt{(x')^2+(y')^2}\,dt\) | Use parameter bounds. Check for retracing and compare with the endpoint chord. |

When reading a curve, check the axis labels, plotted interval and direction arrows.
For two points with the same \(x\), use their parameter values to identify their order.

## Vectors and motion

Differentiate components for \(\vec{v}=\vec{p}'\) and \(\vec{a}=\vec{v}'\).
For continuous velocity, recover position with the initial value:
\[\vec{p}(b)=\vec{p}(a)+\int_a^b\vec{v}(t)\,dt.\]
The integral alone gives displacement. Integrate \(\|\vec{v}(t)\|\) over the same
interval for distance traveled. Check that distance is at least the displacement
magnitude.

## Polar curves

For slope, convert with \(x=r\cos\theta\) and \(y=r\sin\theta\). Differentiate both
products with respect to \(\theta\), then divide \(dy/d\theta\) by \(dx/d\theta\)
where \(dx/d\theta\ne0\).

For a single region swept once by nonnegative radii, use
\(\tfrac12\int_a^b r^2\,d\theta\). For a region between curves, use
\[\frac12\int_a^b\left(r_{\mathrm{outer}}^2-r_{\mathrm{inner}}^2\right)\,d\theta.\]
Solve for intersections, choose a test angle between boundaries and split where
radial order changes. If radii are negative or a trace repeats, sketch the actual
rays and choose bounds that count each part of the target region once.
