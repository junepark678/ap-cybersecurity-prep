# Unit 10 reference sheet

[Unit 10 guide](../guides/unit-10.md) · [Study checklist](../checklist.md)

## Sequences and series

A series \(\sum_{n=1}^\infty a_n\) converges when its partial sums \(S_N=\sum_{n=1}^N a_n\) approach a finite limit. A necessary condition is \(a_n\to0\). If not, the series diverges. If yes, use another test.

A geometric series \(\sum_{n=0}^\infty ar^n\) with \(a\ne0\) converges for \(|r|<1\) to \(a/(1-r)\), and diverges otherwise. The p-series \(\sum1/n^p\) converges exactly for \(p>1\).

## Convergence tests

| Test | Conditions and conclusion |
| --- | --- |
| Integral | Positive, continuous, decreasing \(f\) with \(a_n=f(n)\). The series and improper integral converge or diverge together. |
| Direct comparison | For nonnegative terms, \(a_n\le b_n\) and convergent \(\sum b_n\) imply convergence of \(\sum a_n\). If \(a_n\ge b_n\) and \(\sum b_n\) diverges, then \(\sum a_n\) diverges. |
| Limit comparison | Positive terms and \(\lim a_n/b_n=c\) with \(0<c<\infty\) give the same behavior. |
| Alternating | Terms \((-1)^{n-1}b_n\), \(b_n\ge0\), nonincreasing to zero imply convergence. Error after \(N\) terms is at most \(b_{N+1}\). |

**Ratio test.** For eventually nonzero terms, let \(L=\lim|a_{n+1}/a_n|\) when the limit exists. If \(L<1\), the series converges absolutely. If \(L>1\) or the ratio tends to infinity, it diverges. The test is inconclusive when \(L=1\).

Absolute convergence means \(\sum|a_n|\) converges and implies convergence. Conditional convergence means \(\sum a_n\) converges while \(\sum|a_n|\) diverges.

## Power series

For \(\sum c_n(x-a)^n\), the radius \(R\) describes the interior \(|x-a|<R\). The series diverges outside \(|x-a|>R\). For finite positive \(R\), test \(a-R\) and \(a+R\) separately in the original series. Endpoints can have different outcomes.

Within the radius, power series may be differentiated or integrated term by term. Substitution must keep the new input inside the known radius. Recheck endpoints after transformations.

## Taylor series and error

The Taylor series centered at \(a\) is \(\sum_{n=0}^\infty f^{(n)}(a)(x-a)^n/n!\). The Maclaurin series uses \(a=0\). The degree-\(n\) Taylor polynomial stops after term \(n\).

If \(|f^{(n+1)}(t)|\le M\) on the interval between \(a\) and \(x\), then
\[|R_n(x)|\le \frac{M|x-a|^{n+1}}{(n+1)!}.\]
For an alternating series with nonincreasing magnitudes tending to zero, the truncation error is at most the first omitted term and has that term's sign. Use this bound only when its hypotheses hold.
