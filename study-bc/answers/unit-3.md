# Unit 3 practice answer key

[Return to the worksheet](../practice/unit-3.md) · [Unit 3 guide](../guides/unit-3.md)

## Chain rule

\(a'(x)=5(2x^3+1)^4(6x^2)=30x^2(2x^3+1)^4\). Hence \(a'(1)=30(3^4)=2430\). The inner rate is \(6x^2\), which is positive at \(1\).

## Implicit differentiation

The point check gives \(4+6+1=11\), so the point is on the curve. Differentiating gives \(2x+3y+3xy'+2yy'=0\). At \((2,1)\), this is \(7+8y'=0\), so the slope is \(-7/8\). The negative slope matches the positive terms that must be offset by the \(y'\)-terms.

## Derivatives of inverse functions

The inverse derivative is \(1/f'(2)=-1/4\). The condition is \(f'(2)\ne0\), along with the local inverse relationship. A negative slope is sensible because locally \(f\) reverses the direction of change.

## Derivatives of inverse trigonometric functions

\(r'(x)=3/(1+9x^2)\). At \(x=1/3\), \(r'=3/2\). The denominator \(1+9x^2\) is positive, so the inverse tangent is differentiable there.

## Higher-order derivatives

\(m'(x)=e^{2x}(1+2x)\), so \(m''(x)=e^{2x}(4+4x)\). Thus \(m''(0)=4\). The value is positive, consistent with the initial rate increasing.

## Choosing among differentiation rules

Use quotient and chain rules. The numerator derivative is \(-2x\sin(x^2)\), so
\[s'(x)=\frac{-2x(x+1)\sin(x^2)-\cos(x^2)}{(x+1)^2}.\]
At \(x=1\), this is \((-4\sin1-\cos1)/4\). The denominator remains positive near \(1\), and the negative value agrees with both numerator and denominator contributions decreasing the quotient there.

**Calculator lab — Check a nested rate**

Let \(u=2x^2+1\). Then \(q'(x)=3u^2(4x)\), so at \(x=1\), the outer
derivative factor is \(3(3)^2=27\), the inner derivative factor is \(4\), and
the product is \(108\). The app row `derivative((2*x^2+1)^3,1)` returns
approximately \(108\); its absolute error from the exact hand value is
approximately zero. The positive value means \(q\) is increasing at this input.
