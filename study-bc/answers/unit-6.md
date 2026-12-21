# Unit 6 practice answer key

[Return to the worksheet](../practice/unit-6.md) · [Unit 6 guide](../guides/unit-6.md)

## Fundamental Theorem and definite integral evaluation

**Scope** Shared AB and BC.

An antiderivative is x²+x. Evaluating at 3 and 1 gives 12−2=10.

## Algebraic preparation before integrating

**Scope** Shared AB and BC.

Expand to x²+x−6. An antiderivative is x³/3+x²/2−6x+C. Differentiation recovers the expansion.

## Substitution

**Scope** Shared AB and BC.

Let u=1+x³, du=3x²dx, bounds 1 to 2. Integral =∫_1^2u²du=(8−1)/3=7/3.

## Properties of definite integrals

**Scope** Shared AB and BC.

By additivity, 5=−4+∫_1^3g, so the answer is 9.

## Riemann and trapezoidal sums

**Scope** Shared AB and BC.

Widths are 2. Estimate = (2/2)(2+4)+(2/2)(4+1)=11.

## Accumulation functions

**Scope** Shared AB and BC.

FTC gives H′(x)=2x+1, hence H′(3)=7. H(3)=∫_0^3(2t+1)dt=9+3=12.

**Calculator lab — Net fluid accumulation**

The displayed input is `integral(x-1,0,3)` and its numerical result is
\(3/2=1.5\) liters. By hand,
\[\int_0^3(t-1)\,dt=[t^2/2-t]_0^3=3/2.\]
The rate is negative on \(0\le t<1\), so the tank loses
\(\int_0^1(1-t)\,dt=1/2\) liter there. It is positive on \(1<t\le3\),
adding \(\int_1^3(t-1)\,dt=2\) liters. The signed net is \(2-1/2=1.5\)
liters; total fluid moved is \(2+1/2=2.5\) liters. The input rate is in
liters per minute and the integration variable is in minutes, giving liters.

## Definite integral as a limit of sums

**Scope** Shared AB and BC.

Right sum is Σ(k=1 to n)2(k/n)(1/n)=(n+1)/n. Its limit is 1, agreeing with ∫_0^1 2x dx=1.

## Integration by parts

**Scope** BC-only extension.

Set u=x, dv=cos x dx. Then v=sin x and integral =x sin x−∫sin x dx=x sin x+cos x+C.

## Partial fractions

**Scope** BC-only extension.

1/(x(x+3))=(1/3)(1/x−1/(x+3)). Integral =(1/3)ln|x|−(1/3)ln|x+3|+C.

## Improper integrals

**Scope** BC-only extension.

lim b→∞∫_2^b \(x^{-3}\)dx=lim(1/8−1/(2b²))=1/8. The finite limit establishes convergence.
