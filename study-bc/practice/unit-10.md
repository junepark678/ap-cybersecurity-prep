# Unit 10 practice worksheet

Show the test conditions and explain what each conclusion means. Give exact values when possible. [Unit 10 guide](../guides/unit-10.md) · [Separate worked answer key](../answers/unit-10.md)

## Sequences, partial sums and the divergence test

For \(a_n=(2n+1)/(n+1)\), find \(\lim a_n\) and decide whether \(\sum_{n=1}^\infty a_n\) converges. State the test.

**Calculator lab — Trace geometric partial sums**

For \(a_n=(1/2)^n\), predict \(S_5=\sum_{n=1}^5a_n\) by hand and write its
finite geometric sum setup. Then graph and trace the sequence of partial sums.
Each term is dimensionless, so the partial sums are dimensionless too. Use the
text readout to report \(S_1\), \(S_3\), and \(S_5\), and explain how the trace
supports your hand calculation without proving the infinite-series result.

Open **Calculator** in a section that allows graphing, choose **Graphing** under
**Mode** if needed, start with an empty workspace, select **Radians**, and press
**Reset view**. Enter the whole sequence row and press **Enter**.

```text
seq(1-1/2^n,n,1,5)
```

Under **Trace a path or sequence**, choose the sequence and enter \(n=1\), then
\(n=3\), then \(n=5\), pressing **Enter** after each. Read the point and its
accessible text readout at every trace value.

**Paper route.** Compute the three requested finite sums directly and use
\(S_5=\frac{(1/2)(1-(1/2)^5)}{1-1/2}\) as an independent check.

## Geometric series

Evaluate \(\sum_{n=0}^\infty 4(-1/2)^n\). Give the common ratio and explain why the infinite sum exists.

## Integral test and p-series

Determine whether \(\sum_{n=1}^\infty 1/n^{5/4}\) converges. Verify the integral test conditions and evaluate the improper integral.

## Comparison tests

Determine whether \(\sum_{n=1}^\infty 1/(n^2+n)\) converges by comparison with a p-series.

## Alternating series test

Show that \(\sum_{n=1}^\infty (-1)^{n-1}/\sqrt n\) converges using the alternating series test.

## Absolute and conditional convergence

Classify \(\sum_{n=1}^\infty(-1)^{n-1}/n^{3/2}\) as absolutely convergent, conditionally convergent or divergent.

## Ratio test

Apply the ratio test to \(\sum_{n=1}^\infty 2^n/n!\).

## Radius and interval of convergence

Find the radius and interval of convergence of \(\sum_{n=1}^\infty (x+1)^n/(n2^n)\). Test both endpoints in the original series.

## Series by substitution, differentiation and integration

Starting with \(1/(1-x)=\sum_{n=0}^\infty x^n\), integrate term by term from zero to \(x\). Give the resulting series and its interior interval.

## Taylor and Maclaurin series

Find the Maclaurin series for \(\cos x\) from its derivatives at zero. Write the first four nonzero terms.

## Taylor polynomials and approximation

Find the degree-two Taylor polynomial for \(\ln x\) centered at \(x=1\), then use it to approximate \(\ln(1.2)\).

## Alternating series error bound

Use four terms of \(\sum_{n=1}^\infty(-1)^{n-1}/n^2\) to approximate its sum. State a bound for the error.

## Lagrange error bound

Use the degree-two Maclaurin polynomial for \(\sin(0.3)\). Bound the error using Taylor's theorem and a valid bound for the third derivative on \([0,0.3]\).
