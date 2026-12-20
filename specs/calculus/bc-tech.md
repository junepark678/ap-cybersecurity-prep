# Calculus exam technology requirements (May 2027)

Status: sanitized functional requirements for an original offline practice
tool. This file is not independently certified. It records functional
capabilities and boundaries, not a visual replica, vendor implementation, or
approved exam calculator.

## Exam-facing calculator facts

For AB and BC, graphing calculation is required in Section I Part B (13 items,
38 minutes) and Section II Part A (2 questions, 30 minutes). It is unavailable
in Section I Part A (29 items, 62 minutes) and Section II Part B (4 questions,
60 minutes). The built-in digital calculator is available only during the
calculator-required parts. An approved handheld graphing calculator is also
permitted; up to two permitted handheld calculators may be brought. Calculator
sharing is prohibited. A student may choose to complete the exam without a
calculator.

For a required-capability graphing calculator, support these mathematical
operations:

- Plot functions over a user-selected viewing window.
- Estimate zeros / numerical equation solutions.
- Estimate a derivative at a specified input.
- Numerically evaluate a definite integral.
- Display a table of function values for numerical investigation.

The first four functions are the minimum explicit capability set in the
course description. Table inspection is included as a practice-design
capability because numerical representation is within the assessed course
framework; it is not asserted as a distinct official minimum calculator
feature.

When a written response relies on a calculator-produced result, the student
must provide the mathematical setup that generated it and the resulting value.
Other calculator features or programs do not replace the mathematical work
needed to justify a result.

## Offline practice implementation boundary

The project constraint is to provide an offline, original, good-enough
graphing calculator without embedding or calling the commercial calculator
product named in the official policy. This is a practice-tool design
assumption, not an official equivalence or approval claim. It must be available
only in the two calculator-required parts above and must be unavailable in the
other two parts. It must not transmit work or depend on a network connection.

Minimum tool interactions to support the listed capabilities:

1. Enter or edit a mathematical expression.
2. Render a plot and adjust horizontal and vertical bounds.
3. Request an approximate zero and see its numerical result.
4. Request an approximate derivative at an input and see the result.
5. Request an approximate definite integral between bounds and see the result.
6. Inspect sampled input/output pairs in a table.

No exact command names, visual layout, colors, iconography, or commercial
calculator screen behavior are specified. The interface and implementation
must be designed independently. Numerical precision, supported expression
grammar, complex-number support, inverse-trig handling, discontinuity
behavior, endpoint conventions, keyboard accessibility, and error messaging
remain engineering decisions. Keep those decisions explicit; do not imply
symbolic algebra or exact answers unless implemented and separately specified.

## Accommodation boundary

The official course description notes accessible calculator technology for
students who are blind or visually impaired and states that its exam use
requires an accommodation request. This establishes neither the detailed
features nor the approval process for this practice application. Accessibility
requirements for the local calculator and any accommodation workflow need a
product decision.

## Source provenance (outside the clean room)

Consulted 2026-12-21. Format facts are from the live 2026-27 AP Central AB and
BC exam pages, which state the May 2027 section counts, timing, and calculator
parts. Policy facts are from the live AP Exams Calculator Policy. Numerical
calculator capabilities and response expectations are from *AP Calculus AB and
BC Course and Exam Description*, effective Fall 2020; the live 2026-27 course
notice states course content is unchanged. All descriptions here are original
functional summaries.

- [AP Calculus AB exam overview](https://apcentral.collegeboard.org/courses/ap-calculus-ab/exam) — live 2026-27 format page.
- [AP Calculus BC exam overview](https://apcentral.collegeboard.org/courses/ap-calculus-bc/exam) — live 2026-27 format page.
- [AP Exams Calculator Policy](https://apcentral.collegeboard.org/exam-administration-ordering-scores/administering-exams/exam-policies/calculator-policy) — live policy consulted 2026-12-21.
- [AP Calculus AB and BC Course and Exam Description](https://apcentral.collegeboard.org/media/pdf/ap-calculus-ab-and-bc-course-and-exam-description.pdf) — effective Fall 2020, technology needs and exam overview sections.
