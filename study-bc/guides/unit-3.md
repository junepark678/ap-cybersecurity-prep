# Unit 3 · Composite, implicit and inverse differentiation

**Scope** AB. [Study checklist](../checklist.md) · [Unit 3 reference](../reference/unit-3.md)

## Prerequisites

- Differentiate \(x^3+2x\) and \(\sin x\). Check for \(3x^2+2\) and \(\cos x\).
- Use the product and quotient rules and write a tangent line from a point and slope.
- Know that inverse functions swap inputs and outputs, and that derivatives are local rates.
- Keep each inner derivative visible until the chain rule is complete.

## Chain rule

For a function composed with another function, differentiate the outside function while keeping the inside expression, then multiply by the inside derivative.

### Worked example

Differentiate \(f(x)=(3x^2-1)^4\). The outside fourth power gives \(4(3x^2-1)^3\). The inside derivative is \(6x\), so \(f'(x)=24x(3x^2-1)^3\).

### Why it works

A small change in \(x\) first changes the inner quantity at rate \(6x\), then changes its fourth power at rate \(4(3x^2-1)^3\) per unit of inner quantity. Multiplying these rates gives change per unit of \(x\).

### Error check

At \(x=0\), the inside is stationary, so the composite derivative must be zero. The formula gives zero. Omitting \(6x\) would incorrectly give \(-4\).

[Practice the chain rule](../practice/unit-3.md#chain-rule)

## Implicit differentiation

When \(x\) and \(y\) are linked by an equation, differentiate both sides with respect to \(x\), treating \(y\) as a function of \(x\). Every derivative of a \(y\)-term includes \(dy/dx\).

### Worked example

Find the tangent slope to \(x^2+xy+y^2=7\) at \((1,2)\). Differentiation gives \(2x+y+x y'+2y y'=0\). Thus \(y'=-(2x+y)/(x+2y)\), and at \((1,2)\), \(y'=-4/5\). The tangent is \(y-2=-\tfrac45(x-1)\).

### Why it works

The equation defines a curve rather than an explicit formula for \(y\). The product rule differentiates (xy), and the chain rule differentiates \(y^2\). Since \(x+2y=5\) at the point, the local slope is defined.

### Error check

Substitution verifies \(1+2+4=7\). Also, the numerator and denominator are positive there, so the computed slope is negative as the formula indicates.

[Practice implicit differentiation](../practice/unit-3.md#implicit-differentiation)

## Derivatives of inverse functions

If \(g=f^{-1}\), then \(f(g(x))=x\). Differentiate this identity to find the inverse rate: \(g'(x)=1/f'(g(x))\), provided the denominator is nonzero.

### Worked example

Let \(f(t)=t^3+2t\), and find \((f^{-1})'(3)\). Since \(f(1)=3\), the corresponding input is \(1\). Then \(f'(1)=3+2=5\), so \((f^{-1})'(3)=1/5\).

### Why it works

Differentiating \(f(g(x))=x\) gives \(f'(g(x))g'(x)=1\). Here \(f'(t)=3t^2+2\) is always positive, so \(f\) has a local and global inverse and its derivative never vanishes.

### Error check

Near \(t=1\), an increase of about \(0.1\) in \(t\) increases (f(t)) by about \(0.5\). Reversing the input-output change gives about \(0.1/0.5=0.2\), matching \(1/5\).

[Practice inverse function derivatives](../practice/unit-3.md#derivatives-of-inverse-functions)

## Derivatives of inverse trigonometric functions

Inverse trigonometric derivatives combine the inverse-function rule with a right-triangle identity. For \(-1<x<1\), \((\arcsin x)'=1/\sqrt{1-x^2}\).

### Worked example

Differentiate \(h(x)=\arcsin(2x)\) at \(x=1/4\). The chain rule gives \(h'(x)=2/\sqrt{1-4x^2}\), so \(h'(1/4)=2/\sqrt{3/4}=4/\sqrt3\).

### Why it works

If \(y=\arcsin u\), then \(\sin y=u\) and \(\cos y=\sqrt{1-u^2}\) on the principal range. Implicit differentiation gives \(\cos y\,dy/du=1\), and then \(du/dx=2\).

### Error check

At \(u=1/2\), the arcsine slope is \(1/\sqrt{3/4}=2/\sqrt3\). The inner rate doubles this to \(4/\sqrt3\); a missing chain factor would halve the result.

[Practice inverse trigonometric derivatives](../practice/unit-3.md#derivatives-of-inverse-trigonometric-functions)

## Higher-order derivatives

A second derivative is the derivative of the first derivative. Continue differentiating as needed, keeping track of which variable each derivative uses.

### Worked example

For \(p(x)=x^2e^x\), the product rule gives \(p'(x)=e^x(x^2+2x)\). Differentiating again gives \(p''(x)=e^x(x^2+4x+2)\), so \(p''(0)=2\).

### Why it works

The first derivative is the instantaneous rate of change. Its derivative measures how that rate changes. Both product-rule applications account for the changing exponential and polynomial factors.

### Error check

Check the second derivative from the limit definition. Since \(p'(0)=0\), the difference quotient \((p'(h)-p'(0))/h\) simplifies to \(e^h(h+2)\) for \(h\ne0\). Its limit is \(2\).

[Practice higher-order derivatives](../practice/unit-3.md#higher-order-derivatives)

## Choosing among differentiation rules

Read the expression structure before differentiating. Products call for the product rule, quotients for the quotient rule, and nested functions for the chain rule. Several rules can apply in sequence.

### Worked example

Differentiate \(q(x)=x^2\sin(3x)\). The product rule gives \(2x\sin(3x)+x^2\cdot3\cos(3x)\). Thus \(q'(x)=2x\sin(3x)+3x^2\cos(3x)\).

### Why it works

The first factor changes while the second is held in the product-rule term, then the second factor changes at rate \(3\cos(3x)\). The inner factor \(3x\) requires the chain rule.

### Error check

At \(x=0\), both terms vanish, consistent with (q(x)) having a factor \(x^2\). If the chain factor \(3\) were absent, the second term would have the wrong rate.

[Practice choosing differentiation rules](../practice/unit-3.md#choosing-among-differentiation-rules)
