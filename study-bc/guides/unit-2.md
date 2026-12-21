# Unit 2 · Derivatives and foundational rules

[Unit 2 reference](../reference/unit-2.md) · [Study checklist](../checklist.md)

## Prerequisites

- Evaluate limits using factoring and continuity.
- Simplify powers and combine like terms.
- Find a line through a point with a known slope.

## Derivative as a limit of difference quotients

The derivative at (a) is the limit of average change over a shrinking interval, when that limit exists.

### Worked example

For (f(x)=x^2), use \(f'(a)=\lim_{h\to0}((a+h)^2-a^2)/h\). Expanding gives \(\lim_{h\to0}(2a+h)=2a\), so (f'(a)=2a).

### Why it works

The quotient compares the change in output with the change (h) in input. Taking the limit makes the secant slope approach the tangent slope.

### Error check

At \(a=3\), the difference quotient is (6+h), which approaches (6). This matches (f'(3)=6).

[Practice the derivative definition](../practice/unit-2.md#derivative-as-a-limit-of-difference-quotients)

## Average and instantaneous rate of change

Average rate on ([a,b]) is \((f(b)-f(a))/(b-a)\). Instantaneous rate at (a) is (f'(a)), a limit of average rates over shrinking intervals.

### Worked example

For distance (s(t)=t^2) meters, the average velocity from (t=2) to (t=3) seconds is \((9-4)/(3-2)=5\) meters per second. The instantaneous velocity at (t=2) is \(s'(2)=4\) meters per second.

### Why it works

Average velocity measures total displacement per elapsed time on an interval. The derivative measures the limiting rate at one instant.

### Error check

For \(t^2\), secant slopes from (2) to (2+h) equal (4+h). They approach (4), while the full one-second average is (5).

[Practice average and instantaneous rates](../practice/unit-2.md#average-and-instantaneous-rate-of-change)

## Power, sum and exponential rules

Differentiate each term of a sum. For a power \(x^n\), use \(nx^{n-1}\). For the natural exponential, \(d(e^x)/dx=e^x\).

### Worked example

Let \(q(x)=4x^3-2x+5e^x\). Applying the rules term by term gives \(q'(x)=12x^2-2+5e^x\).

### Why it works

Differentiation is linear, so constants and sums can be handled term by term. The power rule gives the polynomial derivatives, and (e^x) is its own derivative.

### Error check

At \(x=0\), the derivative is (3). The linear term contributes (-2), the cubic contributes zero, and the exponential contributes (5), totaling (3).

[Practice power, sum and exponential rules](../practice/unit-2.md#power-sum-and-exponential-rules)

## Product and quotient rules

For differentiable \(u,v\), \((uv)'=u'v+uv'\). For \(v\ne0\), \((u/v)'=(u'v-uv')/v^2\). Keep the denominator squared in the quotient rule.

### Worked example

Differentiate \(p(x)=(x^2+1)e^x\). The product rule gives \(p'(x)=2xe^x+(x^2+1)e^x=e^x(x+1)^2\).

### Why it works

Both factors change as (x) changes, so the product's rate includes the change in each factor while the other is held at its current value.

### Error check

At \(x=0\), the original product is (1). Its derivative from the formula is (1), matching the first-order increase of the product near zero.

[Practice product and quotient rules](../practice/unit-2.md#product-and-quotient-rules)

## Differentiability and continuity

Differentiability at a point means the derivative limit exists as a finite number. Differentiability implies continuity, but continuity alone does not guarantee differentiability.

### Worked example

For (f(x)=|x|), the left difference quotient at zero is (-1), while the right difference quotient is (1). The derivative does not exist at zero, although (f) is continuous there because its values approach (0=f(0)).

### Why it works

The two one-sided slopes disagree, so there is no single limiting tangent slope. The function values still approach the assigned value, satisfying continuity.

### Error check

At (x=-0.01) and \(x=0.01\), the outputs are both (0.01) and approach zero. Yet the slopes on the two sides remain (-1) and (1).

[Practice differentiability and continuity](../practice/unit-2.md#differentiability-and-continuity)

## Tangent line equations

At \(x=a\), the tangent line passes through ((a,f(a))) and has slope (f'(a)). Use point-slope form to keep the point and slope visible.

### Worked example

For (f(x)=x^2+1), at (x=2) the point is ((2,5)) and slope is (f'(2)=4). The tangent line is \(y-5=4(x-2)\), or \(y=4x-3\).

### Why it works

The derivative supplies the limiting secant slope at the point. A point and slope determine a unique line.

### Error check

The line gives (y=5) at \(x=2\). At \(x=2.1\), it gives (5.4), close to the curve value (5.41).

[Practice tangent line equations](../practice/unit-2.md#tangent-line-equations)
