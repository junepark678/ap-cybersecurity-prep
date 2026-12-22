# Unit 10 practice answer key

[Return to the worksheet](../practice/unit-10.md) · [Unit 10 guide](../guides/unit-10.md)

## Sequences, partial sums and the divergence test

Divide numerator and denominator by \(n\) to get \(a_n\to2\). Since the terms do not approach zero, the series diverges by the divergence test.

**Calculator lab — Trace geometric partial sums**

The sequence row gives \(S_n=\sum_{k=1}^n(1/2)^k\). Its traced values are
\(S_1=0.5\), \(S_3=0.875\), and \(S_5=0.96875\). By the finite geometric
formula, \(S_5=\frac{(1/2)(1-1/32)}{1-1/2}=31/32=0.96875\), independently
matching the trace. The trace displays only five finite sums; it is evidence
for these entries and does not by itself prove the infinite series converges.

## Geometric series

Here \(a=4\) and \(r=-1/2\). Since \(|r|<1\), the sum is \(a/(1-r)=4/(3/2)=8/3\).

## Integral test and p-series

For \(f(x)=x^{-5/4}\), the function is positive, continuous and decreasing on \([1,\infty)\). The improper integral is \([ -4x^{-1/4}]_1^\infty=4\), so the series converges.

## Comparison tests

For every \(n\ge1\), \(0<1/(n^2+n)\le1/n^2\). The comparison p-series converges because \(p=2>1\), hence the given series converges.

## Alternating series test

The magnitudes \(1/\sqrt n\) decrease and approach zero. Therefore the alternating series converges by the alternating series test.

## Absolute and conditional convergence

The absolute series is \(\sum1/n^{3/2}\), which converges by the p-series rule. Thus the original series is absolutely convergent and therefore convergent.

## Ratio test

With \(a_n=2^n/n!\), \(|a_{n+1}/a_n|=2/(n+1)\to0<1\). The series converges absolutely.

## Radius and interval of convergence

The ratio of consecutive absolute terms tends to \(|x-3|/4\) for \(x\ne3\), so \(R=4\) around center \(3\), giving candidate endpoints \(-1\) and \(7\). At the center \(x=3\), every term is zero, so the series converges there. At \(x=-1\), the terms are \((-1)^n/n^2\), so the series converges absolutely by comparison with \(\sum1/n^2\). At \(x=7\), the series is \(\sum1/n^2\), which converges by the p-series test. The interval is \([-1,7]\).

## Series by substitution, differentiation and integration

Termwise integration gives \(\sum_{n=0}^\infty x^{n+1}/(n+1)=\sum_{n=1}^\infty x^n/n\), which equals \(-\ln(1-x)\) for \(|x|<1\). The termwise operation is justified in the interior of the geometric series radius.

## Taylor and Maclaurin series

The derivatives cycle through cosine, negative sine, negative cosine and sine. At zero, odd derivatives vanish and even derivatives alternate between \(1\) and \(-1\). Therefore \(\cos x=1-x^2/2!+x^4/4!-x^6/6!+\cdots\), with infinite radius by the ratio test.

## Taylor polynomials and approximation

At \(x=1\), \(f(1)=0\), \(f'(1)=1\), and \(f''(1)=-1\). So \(P_2(x)=(x-1)-(x-1)^2/2\). At \(1.2\), this is \(0.2-0.02=0.18\). Since \(\ln(1.2)\approx0.1823\), the estimate is close and low.

## Alternating series error bound

The four-term sum is \(1-1/4+1/9-1/16=115/144\). The alternating magnitudes decrease to zero, so the absolute error is at most the first omitted term \(1/25\). The omitted term is positive, so the exact sum is above \(115/144\).

## Lagrange error bound

The degree-two Maclaurin polynomial is \(P_2(x)=x\), since the quadratic coefficient for sine is zero. On \([0,0.3]\), the third derivative is \(-\cos t\), whose magnitude is at most \(1\). Therefore \(|R_2(0.3)|\le(0.3)^3/3!=0.0045\). The next nonzero term has magnitude \(0.3^3/3!\), consistent with the bound.
