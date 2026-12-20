# Math calculator policy and practice tool

## Verified facts

Status checked 2026-12-21. The calculator policy and its effective date are
recorded in [sources.md](sources.md).

- Calculators are permitted throughout both Math modules. The embedded
  calculator provides scientific and graphing modes; the mode can be changed
  during Math.
- An approved handheld calculator may also be used. Calculators are not
  required.
- Computer algebra system (CAS) functionality is prohibited. Symbolic
  manipulation, symbolic equation solving, and exact symbolic algebra are
  examples of disallowed capabilities.
- Reading and Writing does not permit calculator use.
- The calculator tool is available to all students in the digital test.

## Local tool target: independent basic equivalent

The project prefers an original implementation and does not embed, load, or
brand a third-party graphing calculator. This is a practice-tool capability
target, not an official College Board specification.

### Scientific mode

Provide an editable expression line, numeric result, parentheses, decimal
input, and the standard arithmetic operators. Include square root, powers,
absolute value, reciprocal, percent, pi, and common trigonometric functions
with a visible degree/radian setting. Include basic memory clear/recall/store
only if the host app can implement it accessibly and predictably.

### Graphing mode

Allow entry and plotting of one or more explicit functions in `y = f(x)` form.
Provide a Cartesian grid, pan/zoom, reset view, and a small set of fixed
window presets. Provide a coordinate readout for a point under the pointer or
keyboard focus. A graph is an aid for visual exploration; it must not claim
symbolic roots, exact intersections, or algebraic transformations.

### Shared behavior and restrictions

- Open and close the tool without losing the active answer or remaining time.
- Tool state is scoped to the active Math module and is discarded when the
  session ends.
- No network requests, accounts, cloud synchronization, scripts, programmable
  expressions, CAS, or access to answer keys.
- Use ordinary numerical evaluation with documented domain and precision
  behavior. Never silently present approximate results as exact.
- The tool is unavailable in Reading and Writing and during the inter-section
  break.
- Build original interface wording, visuals, and interaction details. Do not
  reproduce third-party branded calculator styling or assets.

### Deliberate limitation

This local tool is a modest scientific calculator and function plotter. It is
not a feature-complete clone of the embedded calculator. The issue does not
settle graph analysis features such as tables, regression, inequality shading,
or intersection/root commands. Treat those as future product decisions, not
required facts.
