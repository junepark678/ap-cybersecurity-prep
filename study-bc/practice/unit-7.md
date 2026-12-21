# Unit 7 practice worksheet

Write a setup, a reason for the method and a check for each result. Give exact values unless you choose a decimal to check your work. Use a separate sheet for your calculations.

[Unit 7 guide](../guides/unit-7.md) · [Open the separate answer key after attempting the worksheet](../answers/unit-7.md)

## Slope fields

For \(y'=2-x\), sketch or describe the slope marks at \(x=0,1,2\), and state the initial direction for \(y(0)=3\).

## Verifying a solution of a differential equation

Check whether \(y=4e^{-2x}\) solves \(y'=-2y\), \(y(0)=4\). Show both checks.

**Calculator lab — Check a proposed solution**

A proposed solution to \(y'=6x(x-1)\), \(y(0)=1\), is
\(y=2x^3-3x^2+1\). Before graphing, predict the slope at \(x=1\)
from the differential equation. Check that slope numerically, then verify the
initial condition and the equation for all real \(x\) by hand. Both variables
are dimensionless. Explain why a check at one point can miss an error.

In a section that allows graphing, open **Calculator** and choose **Graphing**
under **Mode** if needed. Start with an empty workspace, select **Radians**, and
press **Reset view**. Type each row and press **Enter** after each.

```text
derivative(2*x^3-3*x^2+1,1)
```

Read the displayed scalar value and its accessible text label. State what it
checks and what it cannot establish.

**Paper route.** Differentiate the polynomial term by term, then evaluate at
\(x=1\). Compare the derivative to the right side for arbitrary \(x\). Check the
initial value separately.

## Separable differential equations

Solve \(dy/dx=2xy\), \(y(0)=5\), and verify by differentiation.

## Exponential growth and decay models

A medicine amount is \(A(0)=80\) mg and decays with \(A'=-0.25A\) per hour. Find \(A(3)\) and state whether it is growth or decay.

## Euler's method

Use Euler's method with \(h=0.2\) for two steps on \(y'=y-x\), \(y(0)=2\).

## Logistic models

For \(P'=0.2P(1-P/60)\), identify the carrying capacity, equilibria, and whether a population of 15 is increasing.
