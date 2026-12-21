# Unit 2 practice answer key

[Return to the worksheet](../practice/unit-2.md) · [Unit 2 guide](../guides/unit-2.md)

## Derivative as a limit of difference quotients

\(f'(a)=\lim_{h\to0}((a+h)^2+3(a+h)-a^2-3a)/h\). Expanding and canceling gives \(\lim_{h\to0}(2a+h+3)=2a+3\).

## Average and instantaneous rate of change

The average rate is \((10-2)/(3-1)=4\) meters per second. Since (r'(t)=2t), the instantaneous rate at (1) is (2) meters per second. The nearby secant from (1) to (1+h) has slope (2+h), tending to (2).

## Power, sum and exponential rules

\(g'(x)=12x^3-10x+2e^x\), so (g'(0)=2). At zero the polynomial derivative terms vanish, leaving the exponential contribution.

## Product and quotient rules

With numerator \(u=x+2\) and denominator \(v=x^2+1\), \(h'=(v-2x(x+2))/v^2=(-x^2-4x+1)/(x^2+1)^2\). The denominator is positive for every real \(x\), so the rule applies everywhere.

## Differentiability and continuity

The outputs \(|x-2|\) approach zero from both sides and (k(2)=0), so the function is continuous. The left slope is (-1) and right slope is (1), so it is not differentiable at (2).

## Tangent line equations

Here (m(1)=0) and \(m'(x)=3x^2-1\), so the slope is (2). The line is (y=2(x-1)), which gives (y=0=m(1)) at \(x=1\).

**Calculator lab — Read an instantaneous rate**

By the power rule, \(s'(t)=2t\), so the instantaneous velocity at \(t=2\) s
is \(4\) m/s, positive in the direction of increasing position. The app row
`derivative(t^2+1,2)` returns \(4\). The secant slope from \(2\) to \(2+h\)
is \(((2+h)^2+1-5)/h=4+h\), which tends to \(4\); this supports both the
size and sign of the result. The calculator error against the exact hand result
is \(|4-4|=0\) m/s.
