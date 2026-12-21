# Unit 1 · Limits and continuity

[Unit 1 reference](../reference/unit-1.md) · [Study checklist](../checklist.md)

## Prerequisites

- Factor polynomial expressions and simplify fractions when the denominator is nonzero.
- Read function values from a formula and distinguish the input from the output.
- Use radians when evaluating trigonometric limits.

## Limits of algebraic expressions

When direct substitution gives a defined expression, continuity of the algebraic operations lets you substitute. If it gives (0/0), simplify first while keeping the original input restriction in mind.

### Worked example

Find \(\lim_{x\to 3}(x^2-9)/(x-3)\). For \(x\ne3\), factor and cancel to get \(x+3\). The limit is therefore \(6\).

### Why it works

A limit describes nearby inputs, not necessarily the value at the target. The simplified expression equals the original at every nearby input except (3), so both have the same limit.

### Error check

At \(x=2.9\), the quotient is (5.9), near (6). Substituting (3) before simplifying would produce (0/0), which is not a value.

[Practice limits of algebraic expressions](../practice/unit-1.md#limits-of-algebraic-expressions)

## Continuity at a point and on an interval

A function is continuous at \(a\) when \(f(a)\) exists, the limit as \(x\to a\) exists, and that limit equals \(f(a)\). Check all three conditions.

### Worked example

Let \(f(x)=(x^2-1)/(x-1)\) for \(x\ne1\), and let \(f(1)=2\). For nearby \(x\ne1\), \(f(x)=x+1\), so \(\lim_{x\to1}f(x)=2=f(1)\). Thus \(f\) is continuous at \(1\).

### Why it works

The factorization establishes the two-sided limit, and the separately assigned value supplies the required function value. Their equality completes the definition.

### Error check

Changing only (f(1)) to (4) leaves the limit at (2), so the function would then fail continuity at (1).

[Practice continuity at a point and on an interval](../practice/unit-1.md#continuity-at-a-point-and-on-an-interval)

## Intermediate Value Theorem

If (f) is continuous on a closed interval ([a,b]), it takes every value between (f(a)) and (f(b)) somewhere in that interval.

### Worked example

Show that (x^3+x-1=0) has a solution in ([0,1]). Set (f(x)=x^3+x-1), a polynomial and therefore continuous. Since (f(0)=-1) and (f(1)=1), the theorem guarantees an input with (f(x)=0).

### Why it works

Zero lies between the endpoint outputs, and continuity on the entire closed interval is the theorem's condition. This proves existence but does not locate the solution exactly.

### Error check

The values (f(0.6)=-0.184) and (f(0.7)=0.043) bracket zero, consistent with a root between them. This numerical check supports the conclusion but does not replace the theorem's justification.

[Practice the Intermediate Value Theorem](../practice/unit-1.md#intermediate-value-theorem)

## Limits read from a graph or a table

Read the approach from both sides. A function's value at the target can differ from the value approached. A table can show the same distinction numerically.

### Worked example

Suppose a graph has a curve approaching the open point ((2,3)) from left and right, while a filled point is at ((2,5)). Then \(\lim_{x\to2}f(x)=3\), although (f(2)=5). A text equivalent is: as (x) moves toward (2) from either side, the curve's height moves toward (3). The plotted value at exactly (2) is (5).

### Why it works

The two-sided limit exists because both one-sided approaches have the same height. The filled point records the function value and does not change the nearby trend.

### Error check

In the table \(x=1.9,1.99,2.01,2.1\), with outputs (2.9,2.99,3.01,3.1), nearby values approach (3) from both sides. The pattern agrees with the described graph.

[Practice reading a graph and table](../practice/unit-1.md#limits-read-from-a-graph-or-a-table)

## Limits at infinity and asymptotes

For a rational function, compare leading powers to understand end behavior. A finite limit \(L\) as \(x\to\pm\infty\) gives horizontal asymptote \(y=L\). A vertical asymptote requires unbounded behavior near a finite input.

### Worked example

Find the horizontal asymptote of \(f(x)=(3x^2-1)/(x^2+4)\). Dividing numerator and denominator by \(x^2\) gives \((3-1/x^2)/(1+4/x^2)\) approaches \(3\) at either end. The horizontal asymptote is \(y=3\).

### Why it works

As \(x\to\pm\infty\), each \(1/x^2\) term approaches zero, leaving the ratio of leading coefficients.

### Error check

At \(x=10\), the function is \(299/104\approx2.88\), and at \(x=100\) it is close to \(3\). This trend checks the calculation.

[Practice limits at infinity and asymptotes](../practice/unit-1.md#limits-at-infinity-and-asymptotes)

## Squeeze theorem and standard trigonometric limits

If \(g(x)\le f(x)\le h(x)\) nearby and both bounding functions approach the same value, then \(f\) approaches it too. Use radians for the standard trigonometric limit \(\lim_{u\to0}\sin u/u=1\).

### Worked example

Evaluate \(\lim_{x\to0}x^2\cos(1/x)\). Since \(-1\le\cos(1/x)\le1\), multiplication by \(x^2\ge0\) gives \(-x^2\le x^2\cos(1/x)\le x^2\). Both bounds approach zero, so the limit is zero.

### Why it works

The squeeze theorem applies because the middle expression is trapped between two functions with the same limit.

### Error check

The absolute value is at most \(x^2\). For \(|x|<0.01\), the expression's magnitude is below (0.0001), consistent with limit zero.

[Practice the squeeze theorem and trigonometric limits](../practice/unit-1.md#squeeze-theorem-and-standard-trigonometric-limits)
