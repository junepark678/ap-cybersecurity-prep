# Worked key: graphing and interpretation

[Return to the worksheet.](../sets/graphing.md)

The workshop compares monthly charging costs for (x) electric cargo bikes.
Plan Cedar costs (C_C(x)=18+4x) dollars and Plan Harbor costs
(C_H(x)=6+6x) dollars, for (x\ge0). The fixed monthly fees are $18 and
$6; the per-bike charges are $4 and $6. The tasks ask for graph features,
the plans' intersection and choice comparisons, and a domain-aware reading
of the cost difference (D(x)=C_C(x)-C_H(x)=12-2x).

## G1. Plot and interpret the lines

For Cedar, substitute the requested (x)-values into (C_C(x)=18+4x):

| Bikes (x) | 0 | 3 | 6 | 9 | 12 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cedar cost (C_C) ($) | 18 | 30 | 42 | 54 | 66 |
| Harbor cost (C_H) ($) | 6 | 24 | 42 | 60 | 78 |

For example, Cedar at 9 bikes costs (18+4(9)=54) dollars; Harbor at 9
costs (6+6(9)=60) dollars. Plot each row as ((x,C)) points and connect
the points for each plan with a straight line, since each rule is linear.
The horizontal axis measures bikes; the vertical axis measures dollars per
month. Cedar's y-intercept is ((0,18)), meaning an $18 monthly fee before
per-bike charges. Harbor's is ((0,6)), a $6 fee. Their slopes are 4 and 6
dollars per bike, respectively. Harbor's line is steeper because each added
bike adds $6 to its monthly cost, compared with $4 for Cedar.

Skill: **M-A-02 Linear functions**.

## G2. Find the intersection and choose a plan

At the intersection costs are equal, so solve
\[
18+4x=6+6x.
\]
Subtract 6 and (4x) from the respective sides: (12=2x), hence (x=6).
Substitution gives (C=18+4(6)=42), also (6+6(6)=42). The lines meet at
((6,42)): for 6 bikes, both plans cost $42 per month.

At 4 bikes, Cedar costs (18+16=34) dollars and Harbor costs (6+24=30),
so Harbor is cheaper by $4. At 9 bikes, Cedar costs (18+36=54) and Harbor
costs (6+54=60), so Cedar is cheaper by $6. The graph shows Harbor below
Cedar left of the intersection and Cedar below Harbor to its right. Equality
at 6 is the switch point, not a reason to choose one plan there.

Skill: **M-A-04 Systems of two linear equations in two variables**.

## G3. Check a zero before making a claim

Set the difference to zero:
\[
12-2x=0\quad\Longrightarrow\quad x=6.
\]
This root is in the relevant domain (x\ge0), and it is the same break-even
point as the intersection. For (0\le x<6), (12-2x>0), so
(C_C>C_H): Harbor costs less. At (x=6), the difference is zero and the
costs are equal. For (x>6), (12-2x<0), so Cedar costs less. The decision
rule is therefore Harbor below 6 bikes, either plan at 6, and Cedar above 6.

A root indicates where the difference is zero; its sign on either side
determines which cost is lower. The statement “Cedar is less expensive at
every fleet size” is false: Cedar costs more for any allowed fleet size below
6, and ties at 6. Checking the domain matters because only nonnegative fleet
sizes are meaningful; an algebraic root outside a model's domain would not
be an attainable break-even point.

Skill: **M-A-04 Systems of two linear equations in two variables** (finding
the common output) and **M-A-02 Linear functions** (interpreting the rules
and their difference).
