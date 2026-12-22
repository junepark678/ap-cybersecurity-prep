# Unit 10 · Infinite sequences and series

**Scope** BC-only. [Study checklist](../checklist.md) · [Unit 10 reference](../reference/unit-10.md)

## Prerequisites

- Simplify powers and factorial ratios, and evaluate limits of sequences.
- Integrate continuous functions and use improper integrals as limits.
- Differentiate and integrate polynomials and elementary functions.
- For each series test, verify its hypotheses before using its conclusion. A test that is inconclusive does not establish convergence.

## Sequences, partial sums and the divergence test

A sequence is an ordered list of terms written \(a_n\). Its series is studied through partial sums \(S_N=\sum_{n=1}^N a_n\). The series converges exactly when \(S_N\) has a finite limit. If \(a_n\) does not tend to zero, the series must diverge.

### Worked example

For \(a_n=2/n\), \(a_n\to0\), so the divergence test gives no conclusion. The partial sums through \(N=4\) are \(2+1+2/3+1/2=25/6\). They keep increasing, and a later test is needed to decide whether they have a finite limit.

### Why it works

If \(S_N\to S\), then \(a_N=S_N-S_{N-1}\to S-S=0\). This necessary condition is not sufficient.

### Error check

For \(a_n=3+1/n\), the terms approach \(3\), not zero. Thus its series diverges without summing any partial sums.

[Practice sequences and the divergence test](../practice/unit-10.md#sequences-partial-sums-and-the-divergence-test)

## Geometric series

A geometric series has terms \(ar^n\) (or \(ar^{n-1}\)). Its finite sums have a closed form. When \(a\ne0\), the infinite series converges exactly for \(|r|<1\), when the tail vanishes. If \(a=0\), every term is zero.

### Worked example

Evaluate \(\sum_{n=0}^{\infty} 5(1/3)^n\). Here \(a=5\) and \(r=1/3\), so the sum is \(a/(1-r)=5/(2/3)=15/2\).

### Why it works

The first \(N+1\) terms sum to \(5(1-(1/3)^{N+1})/(1-1/3)\). Since \((1/3)^{N+1}\to0\), these partial sums approach \(15/2\).

### Error check

The first two terms total \(5+5/3=20/3\), which is below \(15/2\). The omitted tail is positive and equals \(5/6\).

[Practice geometric series](../practice/unit-10.md#geometric-series)

## Integral test and p-series

For positive, continuous, decreasing \(f\) with \(f(n)=a_n\), the integral test says \(\sum_{n=1}^{\infty} a_n\) and \(\int_1^\infty f(x)\,dx\) converge or diverge together. In particular, \(\sum 1/n^p\) converges exactly when \(p>1\).

### Worked example

Determine whether \(\sum_{n=1}^\infty 1/n^{3/2}\) converges. The function \(x^{-3/2}\) is positive, continuous and decreasing for \(x\ge1\), and its improper integral equals \([ -2x^{-1/2}]_1^\infty=2\). The series converges.

### Why it works

The rectangles of heights \(f(n)\) bound the area under a decreasing positive curve. Finite initial terms do not affect convergence.

### Error check

The terms are positive and decrease to zero, as required. The integral tail from \(1\) to infinity is finite, so the comparison of areas supports convergence.

[Practice the integral test and p-series](../practice/unit-10.md#integral-test-and-p-series)

## Comparison tests

For nonnegative terms, compare with a known positive series. If \(0\le a_n\le b_n\) and \(\sum b_n\) converges, then \(\sum a_n\) converges. If \(a_n\ge b_n\ge0\) and \(\sum b_n\) diverges, then \(\sum a_n\) diverges. Limit comparison applies when \(a_n/b_n\to c\) for \(0<c<\infty\).

### Worked example

Test \(\sum_{n=1}^\infty 1/(n^2+4)\). Since \(0<1/(n^2+4)\le1/n^2\) and the \(p\)-series with \(p=2\) converges, the given series converges.

### Why it works

Every partial sum of the smaller positive terms is bounded by the corresponding partial sum of the convergent comparison series.

### Error check

The first term is \(1/5<1\), and the bound \(1/n^2\) is valid for every positive integer. No inequality reversal is used.

[Practice comparison tests](../practice/unit-10.md#comparison-tests)

## Alternating series test

For \(\sum (-1)^{n-1}b_n\), the alternating series test proves convergence when \(b_n\ge0\), \(b_n\) decreases, and \(b_n\to0\). The conclusion is convergence, not necessarily absolute convergence.

### Worked example

The series \(\sum_{n=1}^\infty(-1)^{n-1}/n\) converges because \(1/n\) decreases to zero. Its fourth partial sum is \(1-1/2+1/3-1/4=7/12\).

### Why it works

Pairing consecutive terms gives positive partial-sum increments, while the odd and even partial sums approach one another because the remaining term tends to zero.

### Error check

The terms themselves approach zero and their magnitudes decrease. If magnitudes instead increased, this test would not apply.

[Practice the alternating series test](../practice/unit-10.md#alternating-series-test)

## Absolute and conditional convergence

A series is absolutely convergent if \(\sum|a_n|\) converges. It is conditionally convergent if \(\sum a_n\) converges but \(\sum|a_n|\) diverges. Absolute convergence implies convergence.

### Worked example

The alternating harmonic series converges by the alternating series test. Its absolute-value series is the harmonic series, which diverges by the \(p\)-series rule with \(p=1\). Thus it converges conditionally.

### Why it works

The alternating signs create cancellation in the original series. Taking absolute values removes that cancellation, so the two convergence questions must be checked separately.

### Error check

The absolute-value terms are exactly \(1/n\), not \(1/n^2\). The harmonic comparison confirms that the absolute series diverges.

[Practice absolute and conditional convergence](../practice/unit-10.md#absolute-and-conditional-convergence)

## Ratio test

For nonzero terms, compute \(L=\lim |a_{n+1}/a_n|\). If \(L<1\), the series converges absolutely. If \(L>1\) or is infinite, it diverges. If \(L=1\), the test is inconclusive.

### Worked example

Test \(\sum_{n=1}^\infty n/3^n\). The ratio is \(\frac{(n+1)/3^{n+1}}{n/3^n}=\frac{n+1}{3n}\), which tends to \(1/3<1\). The series converges absolutely.

### Why it works

Eventually, each absolute term is at most a fixed factor less than one times its predecessor, so the tail is bounded by a convergent geometric series.

### Error check

For large \(n\), the ratio is near \(1/3\), consistent with terms shrinking geometrically. A ratio limit of one would not establish convergence.

[Practice the ratio test](../practice/unit-10.md#ratio-test)

## Radius and interval of convergence

For a power series centered at \(c\), find the radius \(R\) using a ratio or root test. It converges for \(|x-c|<R\), diverges for \(|x-c|>R\), and each finite endpoint must be tested in the original series.

### Worked example

Find the radius of convergence of \(\sum_{n=1}^\infty n!(x-6)^n\).
At the center \(x=6\), every term is zero, so the series converges there. For
any fixed \(x\ne6\), its terms have magnitude \(n!|x-6|^n\), and the ratio
of consecutive magnitudes is \((n+1)|x-6|\to\infty\). In particular, the
terms do not tend to zero, so the series diverges by the term test. It
converges only at its center and has radius of convergence \(R=0\).

### Why it works

The divergence term test applies at every noncenter input because the term
magnitudes grow without bound. A power series always converges at its center,
where all positive-degree terms vanish; here that is its only convergence
point, so no positive-radius interval or finite endpoint tests arise.

### Error check

At \(x=6\), check the terms directly: every \(n!(6-6)^n=0\). For every
other \(x\), the terms fail the necessary condition that they tend to zero.

[Practice radius and interval of convergence](../practice/unit-10.md#radius-and-interval-of-convergence)

## Series by substitution, differentiation and integration

A known power series can be transformed within its interval of convergence. Substitute an expression for the variable, or differentiate or integrate term by term inside the radius. Endpoint behavior must be checked again after the transformation.

### Worked example

From \(1/(1-x)=\sum_{n=0}^\infty x^n\) for \(|x|<1\), substitute \(-x^2\) to get \(1/(1+x^2)=\sum_{n=0}^\infty(-1)^n x^{2n}\), valid for \(|x|<1\). Integrating from \(0\) to \(x\) gives \(\arctan x=\sum_{n=0}^\infty(-1)^n x^{2n+1}/(2n+1)\) in the interior.

### Why it works

Power series converge uniformly on every closed interval strictly inside their radius, permitting term-by-term integration there. The identity follows from the geometric series and the antiderivative that vanishes at zero.

### Error check

At \(x=1/2\), the first two terms give \(1/2-1/24=11/24\), close to \(\arctan(1/2)\approx0.464\). The next term is positive, so the partial sum is an underestimate.

[Practice series transformations](../practice/unit-10.md#series-by-substitution-differentiation-and-integration)

## Taylor and Maclaurin series

A Taylor series centered at \(a\) uses derivatives at \(a\), with formula \(\sum_{n=0}^\infty f^{(n)}(a)(x-a)^n/n!\). A Maclaurin series is the case \(a=0\). A function equals its Taylor series only where the series converges to that function.

### Worked example

For \(f(x)=1/(5+2x)\), the first derivatives are \(-2/(5+2x)^2\), \(2!2^2/(5+2x)^3\), and \(-3!2^3/(5+2x)^4\). This pattern gives \(f^{(n)}(0)=(-1)^n n!2^n/5^{n+1}\), so the Maclaurin series is \(\sum_{n=0}^\infty (-1)^n2^n x^n/5^{n+1}\).

### Why it works

Each differentiation adds a factor \(-(n+1)2\) and increases the denominator's power by one, which yields the stated derivative pattern. Also, \(1/(5+2x)=(1/5)/(1+2x/5)\), so the geometric series gives the same coefficients when \(|2x/5|<1\).

### Error check

The geometric-series condition gives the interval \(-5/2<x<5/2\). At \(x=0\), the series gives \(1/5=f(0)\); its first two terms \(1/5-2x/25\) also agree with the value and slope at zero.

[Practice Taylor and Maclaurin series](../practice/unit-10.md#taylor-and-maclaurin-series)

## Taylor polynomials and approximation

The degree-\(n\) Taylor polynomial keeps terms through power \(n\). It matches the function and its first \(n\) derivatives at the center and can approximate nearby values. State the center, degree and error evidence.

### Worked example

Approximate \(\sqrt{1.1}\) with the degree-two Taylor polynomial for \(f(x)=\sqrt{1+x}\) at zero. Since \(f(0)=1\), \(f'(0)=1/2\), and \(f''(0)=-1/4\), the polynomial is \(1+x/2-x^2/8\). At \(x=0.1\), it gives \(1.04875\).

### Why it works

The coefficients are the derivatives at the center divided by factorials. Taylor's theorem controls the difference when a higher derivative is bounded between center and target.

### Error check

Squaring \(1.04875\) gives about \(1.09988\), close to \(1.1\). The estimate is slightly low because the third derivative is positive between zero and \(0.1\), making the Taylor remainder positive.

[Practice Taylor polynomials](../practice/unit-10.md#taylor-polynomials-and-approximation)

## Alternating series error bound

For a convergent alternating series with decreasing magnitudes tending to zero, the error after \(N\) terms is at most the magnitude of the first omitted term. The error has the sign of that omitted term.

### Worked example

Approximate \(\ln 2=1-1/2+1/3-1/4+\cdots\) with four terms. The sum is \(7/12\). The first omitted term is \(1/5\), so \(|\ln2-7/12|\le1/5\), and the error is positive.

### Why it works

The omitted tail alternates with decreasing magnitudes. Pairing terms after the first omitted one shows the tail cannot exceed that first term in magnitude.

### Error check

The next partial sum is \(7/12+1/5=47/60\). The exact value is between these consecutive partial sums, as the bound and sign predict.

[Practice the alternating series error bound](../practice/unit-10.md#alternating-series-error-bound)

## Lagrange error bound

If \(|f^{(n+1)}(t)|\le M\) between the center \(a\) and \(x\), the degree-\(n\) Taylor remainder satisfies \(|R_n(x)|\le M|x-a|^{n+1}/(n+1)!\). Bound the derivative on the whole interval before applying the formula.

### Worked example

For the degree-two Maclaurin approximation of \(e^{0.2}\), the third derivative is \(e^t\le e^{0.2}<1.23\) on \([0,0.2]\). Thus \(|R_2(0.2)|\le1.23(0.2)^3/6=0.00164\).

### Why it works

Taylor's theorem expresses the remainder using the \((n+1)\)st derivative at an intermediate point. A bound valid throughout the interval therefore bounds the unknown remainder.

### Error check

The actual next series term is \(0.2^3/3!\approx0.00133\), below \(0.00164\). A bound on only the endpoint derivative would need justification before use.

[Practice the Lagrange error bound](../practice/unit-10.md#lagrange-error-bound)
