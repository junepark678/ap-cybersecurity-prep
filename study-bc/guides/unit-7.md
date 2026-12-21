# Unit 7 · Differential equations

**Scope** Shared AB/BC, with BC-only extensions marked below. [Study checklist](../checklist.md) · [Unit 7 reference](../reference/unit-7.md)

## Prerequisites

- Differentiate and integrate powers and exponentials, including \(e^{kx}\).
- Use an initial value to determine a constant of integration.
- Interpret a derivative as a signed rate with units.

## Slope fields

A slope field assigns the slope \(dy/dx\) at points \(x,y\). A solution curve follows the small segments and passes through its initial point.

### Worked example

For \(y'=x-y\), the slope at each point is its x-coordinate minus its y-coordinate. At \((-1,1)\) it is \(-2\), at \((0,0)\) it is \(0\), and at \((1,-1)\) it is \(2\). The field below shows slopes at x and y values −1, 0, and 1, using equal x and y scales.

![Slope field for y prime equals x minus y, with equal x and y scales. At (minus 1, 1), (0, 0), and (1, minus 1), the segments have slopes minus 2, 0, and 2; slope equals x minus y at every point.](../assets/unit-7-slope-field.svg)

At (−1,1) the segment falls two units for each unit right; at (0,0) it is horizontal; at (1,−1) it rises two units for each unit right. These values of x−y match the text and diagram.

### Why it works

Each short segment represents the derivative at its location. The initial condition selects one curve from the family of possible solutions.

### Error check

At the initial point \((0,1)\), the tangent should slope downward because \(y'=0-1=-1\). A curve rising there would contradict the differential equation.

[Practice slope fields](../practice/unit-7.md#slope-fields)

## Verifying a solution of a differential equation

To verify a proposed solution, differentiate it, substitute the function and derivative into the equation, then check the initial condition separately.

### Worked example

Verify \(y=2e^{3x}\) for \(y'=3y\), with \(y(0)=2\). Its derivative is \(6e^{3x}\), while \(3y=6e^{3x}\). Also \(y(0)=2\), so it satisfies both requirements.

### Why it works

The differential equation constrains the rate at every \(x\); the initial condition selects the required member of the solution family. Both checks are necessary.

### Error check

Substitution gives \(y'-3y=0\) identically. If the initial value were \(1\), the differential equation would still hold but the initial condition would fail.

[Practice verifying a solution of a differential equation](../practice/unit-7.md#verifying-a-solution-of-a-differential-equation)

## Separable differential equations

For an equation that can be written \(g(y)\,dy=f(x)\,dx\), integrate both sides and use the initial condition to determine the constant.

### Worked example

Solve \(dy/dx=xy\), with \(y(0)=3\). Separate to \(dy/y=x\,dx\). Then \(\ln|y|=x^2/2+C\), so \(y=Ae^{x^2/2}\). The initial value gives \(A=3\), hence \(y=3e^{x^2/2}\).

### Why it works

Separation gathers all dependence on \(y\) with \(dy\), and all dependence on \(x\) with \(dx\). Differentiating the resulting family recovers the original rate equation.

### Error check

The solution is positive, consistent with the initial value and exponential form. Differentiating gives \(y'=xy\). Dividing by \(y\) assumes \(y\ne0\), so check any constant solution \(y=0\) separately when relevant.

[Practice separable differential equations](../practice/unit-7.md#separable-differential-equations)

## Exponential growth and decay models

When a quantity changes at a rate proportional to its amount, use \(dP/dt=kP\). Positive \(k\) gives growth and negative \(k\) gives decay.

### Worked example

A culture starts at \(P(0)=120\) and grows at \(8\%\) per hour. The model is \(P'=0.08P\), so \(P(t)=120e^{0.08t}\). After 5 hours, \(P(5)=120e^{0.4}\approx179.0\).

### Why it works

The proportional rate means equal time intervals multiply the quantity by equal factors. The constant \(k=0.08\) has units of inverse hours, making \(kt\) dimensionless.

### Error check

The model predicts more than the initial 120 because \(k>0\). Its instantaneous rate at \(t=0\) is \(0.08\cdot120=9.6\) units per hour.

[Practice exponential growth and decay models](../practice/unit-7.md#exponential-growth-and-decay-models)

## Euler's method

Euler's method estimates a solution by repeatedly taking a tangent step: \(y_{n+1}=y_n+h f(x_n,y_n)\). The step size \(h\) is the change in \(x\). **BC-only extension.**

### Worked example

For \(y'=x+y\), with \(y(0)=1\), take two steps of size \(0.1\). First slope \(f(0,1)=1\), so \(y_1=1+0.1\,\cdot1=1.1\). Next slope \(f(0.1,1.1)=1.2\), giving \(y_2=1.1+0.1\,\cdot1.2=1.22\).

### Why it works

At each point Euler uses the derivative there as a constant slope over the next short interval. Smaller steps often improve the estimate, though the error depends on the solution's curvature.

### Error check

The increments \(0.10\) and \(0.12\) are positive because both evaluated slopes are positive. Using \(x_{n+1}\) inside the slope would change this to a different method.

[Practice euler's method](../practice/unit-7.md#eulers-method)

## Logistic models

A logistic model \(P'=kP(1-P/M)\) describes growth that slows as the population approaches carrying capacity \(M\). Its equilibrium populations are \(0\) and \(M\). **BC-only extension.**

### Worked example

Let \(P'=0.5P(1-P/100)\) and \(P(0)=20\). Here \(M=100\), and the initial rate is \(0.5(20)(0.8)=8\) population units per time. Since \(0<P<100\), the rate is positive; as P rises toward 100, the factor \(1-P/100\) shrinks.

### Why it works

The factor \(P\) makes growth small when the population is small, while the remaining-capacity factor makes growth small near \(M\). The model has zero rate at both equilibria.

### Error check

At \(P=50\), the rate is \(12.5\), while at \(P=90\), it is \(4.5\). A positive rate that slows near 100 matches the model's carrying-capacity interpretation.

[Practice logistic models](../practice/unit-7.md#logistic-models)
