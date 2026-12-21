# Calculus BC calculator paths

Use both checks for BC-2 and BC-3. They load the active steps from the authored multiple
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
point coordinates up to 1e-8.

The second check enters the same steps through the public controls of the
standalone calculator. It types the authored search bounds, verifies the
visible viewport and checks the selected point type and coordinate at six
significant digits. Scalar readings allow for rounding to twelve significant
digits. B10 specifies no interval, so both checks use the window from −1 to 2
and test that the value is negative before the zero and positive after it.
The Playwright report identifies each step by question, part and operation. BC-3 adds
an authored table estimate, a bounded revenue maximum, two vector-motion integrals,
an improper-looking but continuous logarithmic integral, Euler updates, and an
implicit slope whose second step uses the root from its first step. The BC-3 reference
values are independently derived from closed forms, Simpson quadrature, or numerical
root solving; authored `reads` text is not used as the expected value.

Two negative controls exercise the distinctions. In a scratch copy, changing
B03's search interval to [0, 0.5] must fail because the root is outside the
window. Negating the whole B10 expression must fail even though its zero
is unchanged. Both changes must fail in each suite.
