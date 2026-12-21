# Worked key: graphing and interpretation

[Return to the worksheet.](../sets/graphing.md)

The monthly cost rules are \(C_C(x)=18+4x\) for Cedar and
\(C_H(x)=6+6x\) for Harbor. The meaningful fleet-size domain is
\(x\ge 0\), and fleet sizes are whole numbers.

## G1. Enter and graph both plans

The two expression rows contain `y=18+4*x` and `y=6+6*x`. Applying **Bounds** with
**x min** 0, **x max** 12, **y min** 0, and **y max** 100 puts the relevant
graph in view. Cedar's line has y-intercept \((0,18)\): the monthly cost is
18 dollars with no bikes. Its slope is 4 dollars per bike. Harbor's line
has y-intercept \((0,6)\), a 6-dollar monthly cost with no bikes, and slope
6 dollars per bike. Harbor's line is steeper because each additional bike
adds 6 dollars per month, compared with 4 dollars for Cedar.

If a row is typed incorrectly or is not visible, check the text in
the expression rows and the four values in **Bounds**. A view that omits the
meeting point cannot support the intersection reading in G2.

Skill: **M-A-02 Linear functions**.

## G2. Read the intersection and make a plan choice

With **Points** set to **Intersections** in the specified view, the two
lines meet at \((6,42)\). The x-coordinate means 6 bikes; the y-coordinate
means a monthly cost of 42 dollars. Algebra confirms the graph reading:
\(18+4x=6+6x\), so \(12=2x\), \(x=6\), and either plan then costs
\(42\) dollars.

For a whole-number fleet size below 6, Harbor is cheaper. For example, at
4 bikes Cedar costs \(18+4(4)=34\) dollars and Harbor costs
\(6+6(4)=30\) dollars. Above 6, Cedar is cheaper. At 9 bikes Cedar costs
\(18+4(9)=54\) dollars and Harbor costs \(6+6(9)=60\) dollars. At 6
bikes, either plan costs 42 dollars, so they tie. Thus the integer choices
are Harbor for 0 through 5 bikes, either plan for 6 bikes, and Cedar for
7 or more bikes in the modeled range.

The intersection filter reports points it finds in the current view. It is
the graph's numerical readout; setting the intended bounds keeps the
relevant meeting point visible. Substitution into both rules checks the
coordinates and the plan decision.

Skill: **M-A-04 Systems of two linear equations in two variables**.

## G3. Check a claim across the domain

The claim is false. Cedar's cost minus Harbor's cost is
\(C_C(x)-C_H(x)=12-2x\). For \(0\le x<6\), this difference is positive,
so Harbor costs less. At \(x=6\), the difference is zero and the plans
cost the same. For \(x>6\), it is negative, so Cedar costs less. The
whole-number decision is Harbor for 0 through 5 bikes, a tie at 6, and
Cedar above 6 within the modeled range.

The equal-cost point marks the switch between which plan is cheaper. It
does not show that Cedar is cheaper for every fleet size: the graph is
above Harbor's line to the left of the crossing and below it to the right.
The nonnegative domain excludes negative bike counts; checking both sides
within that domain establishes the comparison.

Skills: **M-A-04 Systems of two linear equations in two variables** (the
common output and switch point) and **M-A-02 Linear functions** (interpreting
the rules, slopes, and cost difference).
