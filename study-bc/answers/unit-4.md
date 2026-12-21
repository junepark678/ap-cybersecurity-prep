# Unit 4 practice answer key

[Return to the worksheet](../practice/unit-4.md) · [Unit 4 guide](../guides/unit-4.md)

## Indeterminate forms and L'Hospital's rule

Substitution gives \(0/0\). Differentiating numerator and denominator gives \(4/(1+4x)\) divided by \(2\cos(2x)\). The limit is \(4/2=2\). Both derivatives are defined near zero and the denominator derivative approaches \(2\ne0\).

## Related rates

Differentiate \(V=\tfrac43\pi r^3\) with respect to time to obtain \(dV/dt=4\pi r^2 dr/dt\). At \(r=5\) and \(dr/dt=0.2\), this is \(20\pi\) cubic centimeters per second. The positive rate agrees with an expanding balloon.

## Meaning of a derivative in context

\(d'(t)=2t+4\), so \(d'(3)=10\) meters per second. At 3 seconds the runner's distance from the marker is increasing at 10 meters per second. The positive sign indicates increasing distance.

## Local linearization and tangent-line estimates

For \(f(x)=\sqrt{x}\), \(f(9)=3\) and \(f'(9)=1/6\). Thus \(L(9.2)=3+(1/6)(0.2)=91/30\), about \(3.0333\). Since \(f''(x)<0\), the graph is concave down and the tangent estimate is high.

## Position, velocity and acceleration on a line

\(v(t)=2t-4\) meters per second and \(a(t)=2\) meters per second squared. Velocity is zero at \(t=2\), negative before and positive after, so direction changes at 2 seconds. The positive acceleration is consistent with velocity increasing through zero.

**Calculator lab — Velocity and speed on a track**

Differentiating \(s(t)=20+6t-2t^2\) gives \(v(t)=6-4t\). The calculator
displays a velocity of \(-2\) meters per second at \(t=2\). The cart
moves toward decreasing position. Its speed is the magnitude, \(2\) meters
per second. Copying the signed velocity as the speed would make it negative.

As a check, \(s(2+h)-s(2)=-2h-2h^2\), so the difference quotient tends
to \(-2\). A numerical estimate can lose precision when nearby positions
are rounded before subtraction.
