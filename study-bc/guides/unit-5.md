# Unit 5 · Derivative-based function analysis

**Scope** shared AB and BC content. [Study checklist](../checklist.md) · [Unit 5 reference](../reference/unit-5.md)

## Prerequisites

- Differentiate polynomial and composite functions, and interpret the sign of a derivative.
- Evaluate antiderivatives with the Fundamental Theorem and keep signed accumulation distinct from geometric area.
- Use interval notation and check whether endpoints are included.

## Connecting the graphs of f, f prime and f double prime

The sign of f′ gives the direction of f, while the sign of f″ gives the direction of f′. Thus f′ positive means f rises and f″ positive means the slopes of f rise.

### Worked example

For f(x)=x³−3x, f′=3x²−3 and f″=6x. At x=−1, f′=0 and f″=−6, so f has a horizontal tangent and is locally concave down. At x=1, f′=0 and f″=6, so it is locally concave up.

### Why it works

The derivative graph records slopes of f. A positive f′ puts f on an increasing interval. a positive f″ makes those slopes increase.

### Error check

At x=−1, f′ changes from positive to negative, so f has a local maximum. At x=1, it changes negative to positive, so f has a local minimum. The derivative values at the endpoints of a small interval agree with this pattern.

[Practice connecting the graphs of f, f prime and f double prime](../practice/unit-5.md#connecting-the-graphs-of-f-f-prime-and-f-double-prime)

## Concavity and inflection points

A function is concave up where f′ increases, usually where f″>0, and concave down where f′ decreases. An inflection point requires a change in concavity.

### Worked example

For f(x)=x³−3x, f″=6x. It is negative on x<0 and positive on x>0. Concavity changes at zero, so (0,0) is an inflection point.

### Why it works

The second derivative measures how the slope changes. A change in its sign across a point records a change from decreasing slopes to increasing slopes, or the reverse.

### Error check

f″(0)=0 alone is not enough. For f(x)=x⁴, f″=12x² has no sign change at zero, and the graph stays concave up.

[Practice concavity and inflection points](../practice/unit-5.md#concavity-and-inflection-points)

## Mean Value Theorem

If f is continuous on [a,b] and differentiable on (a,b), some interior c has instantaneous slope equal to the secant slope.

### Worked example

For f(x)=x² on [1,3], the secant slope is (9−1)/(3−1)=4. Solve f′(c)=2c=4 to get c=2, which lies in (1,3).

### Why it works

The theorem guarantees a tangent parallel to the endpoint secant when both regularity conditions hold.

### Error check

The value c=2 is strictly between 1 and 3. The polynomial is continuous and differentiable everywhere, so both conditions hold.

[Practice mean value theorem](../practice/unit-5.md#mean-value-theorem)

## First derivative test and monotonicity

Use the sign of f′ on intervals separated by critical numbers. Positive means increasing and negative means decreasing. A + to − change gives a local maximum. − to + gives a local minimum.

### Worked example

For f(x)=x³−3x, f′=3(x−1)(x+1). The sign chart reads + on (−∞,−1), − on (−1,1), + on (1,∞). Thus f increases, decreases, then increases, with a local maximum at x=−1 and minimum at x=1.

### Why it works

On any interval where f′ keeps one strict sign, the Mean Value Theorem compares any two function values and establishes the corresponding monotonicity.

### Error check

The derivative is zero at both −1 and 1, but the signs differ. The point −1 is not a minimum because the sign changes + to −.

[Practice first derivative test and monotonicity](../practice/unit-5.md#first-derivative-test-and-monotonicity)

## Extreme Value Theorem and critical points

A continuous function on a closed bounded interval attains an absolute maximum and minimum. Interior candidates occur where f′=0 or f′ does not exist. also test both endpoints.

### Worked example

For f(x)=x²−2x on [−1,3], f′=2x−2 vanishes at x=1. Values are f(−1)=3, f(1)=−1 and f(3)=3. The absolute minimum is −1 at 1 and the maximum is 3 at both endpoints.

### Why it works

Continuity on a compact interval supplies attainment. Fermat’s theorem makes every interior extremum a critical point, leaving endpoints as additional candidates.

### Error check

Do not stop after finding the critical point. Since the endpoint values exceed f(1), the minimum is not the maximum.

[Practice extreme value theorem and critical points](../practice/unit-5.md#extreme-value-theorem-and-critical-points)

## Optimization

Translate the quantity to optimize into one variable, identify its feasible closed interval, then check critical points and endpoints.

### Worked example

A rectangle has perimeter 20, so if one side is x, the other is 10−x with 0≤x≤10. Area A=x(10−x), A′=10−2x. The only interior critical point is x=5. endpoints give area 0 and x=5 gives 25 square units.

### Why it works

Every feasible rectangle is represented by x in [0,10]. The continuous area function attains an extreme there. checking its derivative and boundaries finds the largest area.

### Error check

A′ changes from positive to negative at 5, confirming a maximum. The square’s area 25 is greater than the degenerate endpoint areas.

[Practice optimization](../practice/unit-5.md#optimization)

## Behavior of implicitly defined curves

For F(x,y)=0, implicit differentiation gives y′=−F_x/F_y when F_y≠0. The denominator condition permits solving locally for y as a function of x.

### Worked example

For x²+y²=25 at (3,4), differentiate to get 2x+2yy′=0, hence y′=−x/y=−3/4. The tangent line is y−4=−(3/4)(x−3).

### Why it works

Differentiating both sides treats y as a function of x, so d(y²)/dx=2y y′ by the chain rule. The nonzero y-coordinate allows division.

### Error check

Substitute (3,4) into the circle and tangent equation. The point satisfies both, and the tangent slope is negative as the upper circle branch falls to the right.

[Practice behavior of implicitly defined curves](../practice/unit-5.md#behavior-of-implicitly-defined-curves)
