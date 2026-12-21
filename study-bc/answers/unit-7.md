# Unit 7 practice answer key

[Return to the worksheet](../practice/unit-7.md) · [Unit 7 guide](../guides/unit-7.md)

## Slope fields

The slope is independent of \(y\): it is \(2\) in every column \(x=0\), \(1\) at \(x=1\), and \(0\) at \(x=2\). The solution through \(0,3\) initially rises with slope \(2\).

## Verifying a solution of a differential equation

The derivative is \(-8e^{-2x}\), equal to \(-2y\). At \(x=0\), \(y=4\). Both the equation and initial condition hold.

**Calculator lab — Check a proposed solution**

Substitution gives \(y(0)=1\). The power rule gives
\(y'=6x^2-6x=6x(x-1)\), as required for every real input. At \(x=1\)
the equation predicts zero slope. The app row
`derivative(2*x^3-3*x^2+1,1)` gives a value near zero and
the hand derivative independently confirms it. This checks the proposed
derivative value at one input only: the incorrect constant proposal \(y'=0\)
also matches at \(x=1\), but fails at \(x=2\), where the actual derivative is
\(12\). More generally, a single matching sample cannot prove equality on an
interval; symbolic differentiation gives the identity \(6x^2-6x\).

## Separable differential equations

Separation gives \(dy/y=2x\,dx\), hence \(\ln|y|=x^2+C\) and \(y=Ae^{x^2}\). The initial value yields \(y=5e^{x^2}\). Its derivative \(10xe^{x^2}\) equals \(2xy\).

## Exponential growth and decay models

The solution is \(A(t)=80e^{-0.25t}\) mg. Thus \(A(3)=80e^{-0.75}\approx37.8\) mg. The negative coefficient means decay.

## Euler's method

At \(0,2\), the slope is \(2\), so \(y_1=2+0.2\cdot2=2.4\) at \(x_1=0.2\). The next slope is \(2.4-0.2=2.2\), so \(y_2=2.4+0.2\cdot2.2=2.84\) at \(x_2=0.4\).

## Logistic models

The carrying capacity is \(60\), and equilibria are \(P=0\) and \(P=60\). At \(P=15\), the rate is \(0.2\cdot15\cdot(1-15/60)=2.25>0\), so the population increases.
