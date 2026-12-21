# Unit 4 · Derivatives in contextual rate problems

**Scope** AB. [Study checklist](../checklist.md) · [Unit 4 reference](../reference/unit-4.md)

## Prerequisites

- Differentiate polynomial and radical expressions, including with the chain rule.
- Interpret a derivative as a signed rate with units per unit of input.
- Use a right triangle and distinguish a quantity from its rate of change.
- For related rates, write the relationship first, differentiate in time, then substitute the instant's values.

## Indeterminate forms and L'Hospital's rule

When a limit gives \(0/0\) or \(\infty/\infty\), L'Hospital's rule may replace the quotient by the quotient of derivatives, if the differentiability and limit conditions hold. Check the form before using the rule.

### Worked example

Evaluate \(\lim_{x\to0}(e^{2x}-1)/\sin(3x)\). Direct substitution gives \(0/0\). Differentiating top and bottom gives \(2e^{2x}/(3\cos(3x))\), whose limit is \(2/3\).

### Why it works

Near zero, numerator and denominator both vanish, and their local rates determine the ratio of their small changes. Both functions are differentiable near zero, and the denominator derivative is nonzero there.

### Error check

The local approximations are \(e^{2x}-1\approx2x\) and \(\sin(3x)\approx3x\), giving ratio \(2/3\). This independent first-order check agrees.

[Practice L'Hospital's rule](../practice/unit-4.md#indeterminate-forms-and-lhospitals-rule)

## Related rates

If quantities vary with time and satisfy a geometric or physical relationship, differentiate that relationship with respect to time. Treat each changing quantity as a function of time and include its rate by the chain rule.

### Worked example

A circular puddle has radius \(r\) meters growing at \(0.4\) meters per minute. Find the area growth rate when \(r=3\) meters. Since \(A=\pi r^2\), differentiation gives \(dA/dt=2\pi r\,dr/dt\). Thus \(dA/dt=2\pi(3)(0.4)=2.4\pi\) square meters per minute.

![A circle with radius r extending from its center to its boundary.](../assets/u4-related-rates.svg)

The diagram represents the circular puddle from above. The center-to-edge segment is \(r\) meters, while \(A\) measures the whole filled region. Its text equivalent is the equation \(A=\pi r^2\), with \(r\) increasing at \(0.4\) meters per minute.

### Why it works

The area depends on the changing radius. The chain rule converts area change per meter of radius into area change per minute. The units are meters times meters per minute, giving square meters per minute.

### Error check

For a radius increase of \(0.001\) meter, the area change is about \(\pi(3.001^2-3^2)\approx0.01885\) square meters. That increase takes \(0.001/0.4=0.0025\) minute, giving about \(7.54\) square meters per minute. This agrees with \(2.4\pi\approx7.54\).

[Practice related rates](../practice/unit-4.md#related-rates)

## Meaning of a derivative in context

A derivative gives the instantaneous rate of change of an output with respect to an input. State what changes, the direction, the input instant and the units.

### Worked example

A tank volume is modeled by \(V(t)=120-5t^2\) liters for \(0\le t\le4\) minutes. At \(t=2\), \(V'(2)=-10(2)=-20\) liters per minute. The negative sign means the volume is decreasing at that instant.

### Why it works

The derivative is the limit of volume change divided by elapsed time. Its units are liters per minute, and the model's negative slope indicates outflow exceeds inflow.

### Error check

From \(t=2\) to \(t=2.1\), the average rate is \((V(2.1)-V(2))/0.1=-20.5\) liters per minute, close to the instantaneous rate \(-20\).

[Practice interpreting a derivative](../practice/unit-4.md#meaning-of-a-derivative-in-context)

## Local linearization and tangent-line estimates

Near \(x=a\), a differentiable function is approximated by its tangent line \(L(x)=f(a)+f'(a)(x-a)\). This is most useful for inputs close to \(a\).

### Worked example

Estimate \(\sqrt{4.1}\) using \(f(x)=\sqrt{x}\) at \(a=4\). Here \(f(4)=2\) and \(f'(4)=1/4\). Therefore \(L(4.1)=2+(1/4)(0.1)=2.025\).

### Why it works

Differentiability means the graph's change near \(4\) is well approximated by the tangent slope \(1/4\). Since \(4.1\) is close to \(4\), the linear estimate is useful.

### Error check

Because \(f''(x)=-1/(4x^{3/2})<0\), the graph is concave down, so its tangent line lies above it nearby. The estimate should be slightly high; squaring \(2.025\) gives \(4.100625>4.1\).

[Practice linearization](../practice/unit-4.md#local-linearization-and-tangent-line-estimates)

## Position, velocity and acceleration on a line

For position (s(t)), velocity is \(v=s'\) and acceleration is \(a=v'=s''\). Velocity is signed; speed is \,\(|v|\). A sign change in velocity marks a reversal of direction.

### Worked example

A cart's position is \(s(t)=t^3-6t^2+9t\) meters. Then \(v(t)=3t^2-12t+9\) meters per second and \(a(t)=6t-12\) meters per second squared. Since \(v(t)=3(t-1)(t-3)\), the cart reverses direction at \(t=1\) and \(t=3\) seconds.

### Why it works

Velocity measures position change per time and acceleration measures velocity change per time. The factored velocity changes sign at both simple zeros, so direction changes at each.

### Error check

At \(t=0.5\), velocity is positive; at \(t=2\), it is negative; at \(t=4\), it is positive. This confirms both reversals. Units also step down from meters to meters per second to meters per second squared.

[Practice rectilinear motion](../practice/unit-4.md#position-velocity-and-acceleration-on-a-line)
