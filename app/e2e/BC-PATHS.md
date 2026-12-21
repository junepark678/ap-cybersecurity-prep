# Calculus BC calculator paths

Use both checks for BC-2 through BC-5. They load the active steps from the authored multiple
choice and written questions. Each compares the complete list of step IDs with
the [reference values](../src/testing/bc-paths.ts). No reference is read from
the displayed answer key.

From a built development checkout in `app/`, run the following offline.

```sh
node_modules/.bin/vitest run src/testing/bc2-precision.test.ts
APCY_BC_PATHS=1 node_modules/.bin/playwright test e2e/bc-paths.spec.ts --project chromium-file
```

The first check evaluates each expression in radians using the calculator
engine. It applies the [blueprint limits](../../docs/drafting/calculus-bc-blueprint-rules.md)
to unrounded values. Evaluation and derivative errors are relative, at most
1e-12 and 1e-8 respectively. Integrals allow absolute error up to 1e-9 and
root and intersection coordinates up to 1e-8. The extremum coordinate
limit is 1e-6. No uncertainty band is added to those tolerances.

The second check enters the same steps through the public controls of the
standalone calculator. It types the authored search bounds, verifies the
visible viewport and checks the selected point type and coordinate at six
significant digits. Scalar readings allow for rounding to twelve significant
digits. BC-2 B10 specifies no interval, so both checks use the window from −1 to 2
and test that the value is negative before the zero and positive after it.
The Playwright report identifies each step by question, part and operation.
BC-3 B01 sets the table start to −0.003 and the step to 0.002. Both checks
inspect the rows at −0.001 and 0.001. The numerical reference for these rows
is `sin(0.005)/0.007`, so the test distinguishes the finite samples from the
limiting value. BC-3 B09 must locate a maximum within the revenue search
interval. Both suites read the vertical bounds from the instructions for BC-3
B09 (0 to 12,000) and B10 (−8 to 65). The inventory covers 78 steps across four forms.
Form 2 has 17, Form 3 has 19, Form 4 has 23 and Form 5 has 19.

For BC-5 B03, the table starts at 1 and advances by 1. It gives the
absolute vertical distances to the positive-end horizontal asymptote for
the first five positive integers. The engine checks those samples against
a second expression obtained by dividing through by the positive input.
The browser reads the five displayed cells and checks that their mean
rounds to 0.061. B08 checks the first speed root and distance integral
using the authored bounds. B13 evaluates both one-sided error bounds.
The written paths cover the kiln's two rate zeros, signed changes in
temperature and rate values, and the polar position and motion.

On BC-4 B02 the plot must show both local minima. The subsequent searches
check both locations and heights, including the deeper minimum to the right
of zero. On written A01 the crossing check compares both coordinates. The
area, rotation and triangular cross section use the numerical crossing
without first rounding it to three decimals.

Two negative controls exercise the distinctions. In a scratch copy, changing
BC-2 B03's search interval to [0, 0.5] must fail because the root is outside the
window. Negating the whole BC-2 B10 expression must fail even though its zero
is unchanged. Both changes must fail in each suite.
