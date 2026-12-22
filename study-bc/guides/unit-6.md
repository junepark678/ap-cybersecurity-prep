# Unit 6 · Integration and accumulated change

**Scope** shared AB and BC content, with BC-only extensions identified below. [Study checklist](../checklist.md) · [Unit 6 reference](../reference/unit-6.md)

## Prerequisites

- Differentiate polynomial and composite functions, and interpret the sign of a derivative.
- Evaluate antiderivatives with the Fundamental Theorem and keep signed accumulation distinct from geometric area.
- Use interval notation and check whether endpoints are included.

## Fundamental Theorem and definite integral evaluation

If F′=f, then ∫_a^b f(x)dx=F(b)−F(a). The definite integral is signed net accumulation.

### Worked example

Evaluate \(\int_1^3(2x^2+2x)\,dx\). An antiderivative is \(F(x)=\frac23x^3+x^2\), so the value is \((18+9)-(\frac23+1)=\frac{76}{3}\).

### Why it works

The Fundamental Theorem connects accumulated rate to endpoint change in an antiderivative.

### Error check

Differentiating gives \(F'(x)=2x^2+2x\). The endpoint values are \(F(3)=27\) and \(F(1)=5/3\). Subtracting in this order gives a positive result, as expected because the integrand is positive throughout the interval.

[Practice fundamental theorem and definite integral evaluation](../practice/unit-6.md#fundamental-theorem-and-definite-integral-evaluation)

## Algebraic preparation before integrating

Simplify or rewrite an expression into powers before choosing antiderivatives. Expand products or split sums when that makes the power rule available.

### Worked example

Evaluate ∫(x+1)(x−2)dx. Expand to x²−x−2, then integrate to x³/3−x²/2−2x+C.

### Why it works

Linearity lets us integrate each term, and the power rule applies to each power separately.

### Error check

Differentiate the result to recover x²−x−2, which expands back to the original product.

[Practice algebraic preparation before integrating](../practice/unit-6.md#algebraic-preparation-before-integrating)

## Substitution

When an integrand contains a composite function and its inner derivative, set u to the inner expression and replace du consistently. For definite integrals, change the bounds.

### Worked example

Evaluate ∫_0^1 2x(x²+1)³ dx. Let u=x²+1, du=2x dx, with bounds 1 and 2. The integral is ∫_1^2u³du=(16−1)/4=15/4.

### Why it works

The substitution is a change of variable in the accumulation, including its differential and endpoints.

### Error check

At x=0 and 1, u is 1 and 2 respectively. Differentiating the antiderivative (x²+1)⁴/4 gives the original integrand.

[Practice substitution](../practice/unit-6.md#substitution)

## Properties of definite integrals

Reversing bounds changes the sign, adjacent intervals add, and a constant factor can be taken outside. Signed area below the axis contributes negatively.

### Worked example

Given ∫_1^4 f=7 and ∫_1^2 f=−2, find ∫_2^4 f. Additivity gives 7=(−2)+∫_2^4 f, so the answer is 9.

### Why it works

The intervals [1,2] and [2,4] partition [1,4], and their net changes add.

### Error check

Check  −2+9=7. The answer is positive even though the first subinterval contributes negatively.

[Practice properties of definite integrals](../practice/unit-6.md#properties-of-definite-integrals)

## Riemann and trapezoidal sums

A left or right Riemann sum uses rectangle heights at partition endpoints. The trapezoidal rule averages adjacent endpoint heights and multiplies by the width.

### Worked example

For x=0,1,2 with f-values 1,3,2, the trapezoidal estimate over [0,2] is (1/2)(1+3)+(1/2)(3+2)=2+5/2=9/2.

### Why it works

Each subinterval trapezoid has area width times the average of its two heights. Adding the pieces gives the total estimate.

### Error check

The left sum is 1+3=4 and right sum is 3+2=5. The trapezoidal estimate 4.5 lies between them for these positive heights.

[Practice riemann and trapezoidal sums](../practice/unit-6.md#riemann-and-trapezoidal-sums)

## Accumulation functions

For G(x)=∫_a^x f(t)dt with continuous f, G′(x)=f(x). The accumulated amount changes at the rate given by the integrand.

### Worked example

Let G(x)=∫_1^x(t²−1)dt. Then G′(x)=x²−1 and G′(2)=3. Also G(x)=x³/3−x−(1/3−1)=x³/3−x+2/3.

### Why it works

The variable upper limit makes the Fundamental Theorem return the integrand evaluated at x.

### Error check

G(1)=0, as an integral with equal bounds must be. The derivative of the explicit expression is x²−1.

[Practice accumulation functions](../practice/unit-6.md#accumulation-functions)

## Definite integral as a limit of sums

A definite integral is the limit of signed rectangle sums as the largest subinterval width approaches zero.

### Worked example

For f(x)=x on [0,1], the sum from n equal right rectangles is \(\sum_{k=1}^{n}(k/n)(1/n)=\frac{n(n+1)}{2n^2}=\frac{n+1}{2n}\). Its limit is 1/2, so ∫_0^1x dx=1/2.

### Why it works

As n grows, the right endpoint rectangles approximate the area and their widths shrink to zero. continuity ensures convergence to the integral.

### Error check

The limit is 1/2, matching the triangle area with base 1 and height 1. The finite right sums exceed it.

[Practice definite integral as a limit of sums](../practice/unit-6.md#definite-integral-as-a-limit-of-sums)

## Integration by parts

For differentiable u and v, ∫u dv=uv−∫v du. Choose u so its derivative simplifies and dv so it is easy to integrate. BC extension.

### Worked example

Evaluate ∫x eˣdx. Set u=x, dv=eˣdx, so du=dx and v=eˣ. The result is xeˣ−∫eˣdx=eˣ(x−1)+C.

### Why it works

The product rule says (uv)′=u′v+uv′. Rearranging and integrating yields the formula.

### Error check

Differentiating eˣ(x−1) gives eˣ(x−1)+eˣ=xeˣ. This confirms the antiderivative.

[Practice integration by parts](../practice/unit-6.md#integration-by-parts)

## Partial fractions

Factor a rational denominator and decompose the fraction into simpler terms before integrating. BC extension.

### Worked example

Evaluate ∫1/((x+1)(x+2))dx. Write 1/((x+1)(x+2))=1/(x+1)−1/(x+2), giving ln|x+1|−ln|x+2|+C.

### Why it works

Combining the proposed fractions gives ((x+2)−(x+1))/((x+1)(x+2)), the original integrand.

### Error check

Differentiate the logarithms to obtain 1/(x+1)−1/(x+2), which recombines to the original fraction.

[Practice partial fractions](../practice/unit-6.md#partial-fractions)

## Improper integrals

An infinite endpoint or an unbounded integrand requires a limit. The integral converges only if the corresponding limit is finite. BC extension.

### Worked example

Evaluate \(\int_0^\infty 2/(4+x^2)\,dx\). First stop at a finite
upper bound \(b>0\). With \(u=x/2\), the integral becomes
\[
\int_0^{b/2}\frac{1}{1+u^2}\,du=\arctan(b/2).
\]
As \(b\to\infty\), the angle approaches \(\pi/2\). The improper integral
therefore converges to \(\pi/2\).

### Why it works

The infinite upper bound asks for the limit of the accumulated area.
Each finite area is smaller than \(\pi/2\), the horizontal asymptote of
the arctangent as its input grows.

### Error check

At \(b=2\), the accumulated area is \(\arctan(1)=\pi/4\), exactly half
the total. Differentiating \(\arctan(b/2)\) gives \(2/(4+b^2)\), which
also checks the scale factor in the substitution.

[Practice improper integrals](../practice/unit-6.md#improper-integrals)
