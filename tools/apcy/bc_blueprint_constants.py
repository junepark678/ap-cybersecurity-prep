"""Rule values for the Calculus BC form blueprints. This is the only place they live.

The written source is docs/drafting/calculus-bc-blueprint-rules.md; this file mirrors it. A
correction to a rule value is a change to this file alone. Decisions: tracker #336, issue #354 and
its reconciliation comment (rulings R1 to R8).

Every top-level constant carries one marker comment directly above it, and the marker says where
the value comes from:

* ``FACT bc-draft.md:<lines>`` (or ``bc-tech.md``): the certified spec under specs/calculus/ states
  the value. A test confirms the locator names real lines.
* ``PRACTICE``: a practice-design decision. The certified spec leaves the matter open, so the value
  is a local assumption and is never described as an official layout. ``PRACTICE (BC-A<n>)``
  matches the assumption list in the rules document.
* ``DERIVED``: computed from the constants above it.

Nothing here claims an official score, scale, equivalence or predicted result.
"""

from __future__ import annotations

from apcy.review_policy import REVISING_OUTCOMES as REVISING_OUTCOMES

# -- identity ----------------------------------------------------------------------------------

# PRACTICE (#354 R1): the catalogue tuple is (calculus-bc, may-2027, bc-N).
PROGRAM = "calculus-bc"
# FACT bc-draft.md:9: the May 2027 format.
EDITION = "may-2027"
# PRACTICE (#354 R8): planning records carry this revision; an approved allocation change bumps it.
REVISION = "bc-2027-r1"
# PRACTICE (#354 R4): five forms, bc-1 to bc-5, equal to the file stem.
FORMS = 5
FORM_ID_PATTERN = r"^bc-([1-5])$"
# PRACTICE (#354 R5): the profile expectation names the target package version, not this record's.
PACKAGE_VERSION = 2
# PRACTICE (#354 R1): module ids in delivery order.
MODULE_IDS = ("mcq-a", "mcq-b", "frq-a", "frq-b")
# PRACTICE (#354 R1): the two Section I and the two Section II modules.
MCQ_MODULES = ("mcq-a", "mcq-b")
FRQ_MODULES = ("frq-a", "frq-b")

# -- modules (the profile expectation) --------------------------------------------------------

# FACT bc-draft.md:15-18: items, minutes, share in tenths of a percent and calculator status of
# each module. `kind` follows ADR 0003 (choice or paper).
MODULES = {
    "mcq-a": {
        "kind": "choice",
        "count": 29,
        "minutes": 62,
        "weight_tenths": 350,
        "calculator": "off",
    },
    "mcq-b": {
        "kind": "choice",
        "count": 13,
        "minutes": 38,
        "weight_tenths": 150,
        "calculator": "graphing",
    },
    "frq-a": {
        "kind": "paper",
        "count": 2,
        "minutes": 30,
        "weight_tenths": 167,
        "calculator": "graphing",
    },
    "frq-b": {
        "kind": "paper",
        "count": 4,
        "minutes": 60,
        "weight_tenths": 333,
        "calculator": "off",
    },
}
# FACT bc-draft.md:19: 42 multiple-choice questions and 6 free-response questions in 190 minutes.
MCQ_COUNT = 42
FRQ_COUNT = 6
EXAM_MINUTES = 190
# DERIVED: the module weights add up to the whole exam.
WEIGHT_TENTHS_TOTAL = 1000
# PRACTICE (#354 R5): the break follows the second multiple-choice part. Break length, skipping,
# review, includes and reset belong to #358; only the position is recorded here.
BREAK_AFTER = "mcq-b"
# PRACTICE (#336, #356): the break in a drafted plan lasts ten minutes and stays skippable.
BREAK_MINUTES = 10
BREAK_SKIPPABLE = True
# PRACTICE (#354 R5): scoring mode named by the profile expectation; the composite is #361's.
SCORING = "weighted-rubric"
# PRACTICE (BC-A1): four options A to D, one correct.
OPTION_LETTERS = "ABCD"
# DERIVED: first question number of each multiple-choice module, and its display range.
MODULE_FIRST_NUMBER = {"mcq-a": 1, "mcq-b": 30}
# PRACTICE (BC-A6): questions 1 and 2 are in frq-a; 3 to 6 are in frq-b.
FRQ_MODULE_OF = {1: "frq-a", 2: "frq-a", 3: "frq-b", 4: "frq-b", 5: "frq-b", 6: "frq-b"}
# PRACTICE (BC-A6): the three questions common to AB and BC (assessing AB scope) are 1, 3 and 4.
FRQ_AB_COMMON = (1, 3, 4)
FRQ_BC = (2, 5, 6)
FRQ_SCOPES = ("ab-common", "bc")

# -- calculator (ADR 0004; bc-tech.md) ---------------------------------------------------------

# FACT bc-tech.md:10-14: a calculator is available only in mcq-b and frq-a. A part where it is not
# permitted carries class `none`; the others carry `neutral` or `active`.
CALCULATOR_CLASSES_BY_MODULE = {
    "mcq-a": ("none",),
    "mcq-b": ("neutral", "active"),
    "frq-a": ("neutral", "active"),
    "frq-b": ("none",),
}
# FACT bc-tech.md:22-25, 28-29: the explicit minimum capability set of a graphing calculator. The
# spec lists these four; every other operation below is a practice choice.
CALCULATOR_SPEC_MINIMUM = ("plot", "root", "derivative", "integral")
# FACT bc-tech.md:26, 28-32: the table of function values is a practice-design capability, not an
# official minimum calculator feature.
CALCULATOR_SPEC_PRACTICE_DESIGN = ("table",)
# PRACTICE (#354 R3): the operations a slot or part may list beyond the spec's list. `evaluate` is
# ADR 0004 section 2; `intersect` and `extremum` are ADR 0004 section 3 (#349). Each works on one
# expression in x in radians.
CALCULATOR_PRACTICE_OPS = ("evaluate", "intersect", "extremum")
# PRACTICE (#354 R3): the eight-operation vocabulary the blueprint accepts: the spec's four, the
# practice-design table and the three practice operations above. A test proves it is their union.
CALCULATOR_OPS = (
    "evaluate",
    "plot",
    "table",
    "root",
    "intersect",
    "extremum",
    "derivative",
    "integral",
)
# FACT docs/decisions/0004-offline-calculator.md:30: one calculator job is bounded to 100,000
# evaluation steps; a limit failure is `limitExceeded` or `budgetExceeded`. An active item whose
# intended path would hit either is rejected, as for the other failure codes below.
ADR_STEP_BUDGET = 100_000
# FACT docs/decisions/0004-offline-calculator.md:34: failure codes an active item must never
# produce on its intended path.
ADR_REJECTED_CODES = (
    "budgetExceeded",
    "limitExceeded",
    "noRoot",
    "notConverged",
    "undefinedInInterval",
)
# FACT docs/decisions/0004-offline-calculator.md:40: the corpus tolerances of the operations a
# blueprint may list: simple root coordinate 1e-8, extremum coordinate 1e-6, derivative 1e-8
# relative, integral 1e-9. They are comparison targets for selected regular cases, not promises
# about every input.
ADR_TOLERANCES = {
    "root": "1e-8",
    "extremum": "1e-6",
    "derivative": "1e-8",
    "integral": "1e-9",
}
# PRACTICE (#354 R3, BC-A17): the one feature a slot may name.
CALCULATOR_FEATURES = ("user-function",)
# PRACTICE (#354 R3): values that always fail, with the reason printed. The tool limits come from
# ADR 0004 sections 2, 3 and 6 and from tracker #336 (no symbolic algebra).
UNSUPPORTED_CALCULATOR = {
    "symbolic": "no symbolic algebra (tracker #336; ADR 0004 section 6)",
    "cas-derivative": "no symbolic algebra (tracker #336; ADR 0004 section 6)",
    "cas-solve": "no symbolic algebra (tracker #336; ADR 0004 section 6)",
    "symbolic-antiderivative": "no symbolic algebra (tracker #336; ADR 0004 section 6)",
    "nested-operator": "an operation cannot take another operation's result (ADR 0004 section 2)",
    "improper-integral": "rejected by the integrator (ADR 0004 section 3)",
    "singular-integrand": "rejected by the integrator (ADR 0004 section 3)",
    "discontinuous-integrand": "integrands must be bounded and continuous (ADR 0004 section 3)",
    "cusp-derivative": "rejected by the differentiator (ADR 0004 section 3)",
    "tangent-root": "a root needs a sign change; tangent roots are not eligible (R3)",
    "parametric-plot": "no native parametric plotting (R3; owned by #363)",
    "polar-plot": "no native polar plotting (R3; owned by #363)",
    "piecewise-definition": "no piecewise input (R3; owned by #363)",
    "finite-sum": "no sum facility (R3; owned by #363)",
    "sequence": "no sequence facility (R3; owned by #363)",
    "slope-field": "not in ADR 0004",
    "implicit-plot": "not in ADR 0004",
    "ode-solver": "not in ADR 0004",
    "matrix": "not in ADR 0004",
    "complex": "not in ADR 0004",
    "multi-variable": "not in ADR 0004",
    "regression": "regression exists for SAT (#375) and is outside the BC course",
    "degree-mode-required": "radians throughout (R3)",
}
# PRACTICE (BC-A13): calculator-active and neutral slots among the 13 in mcq-b (inclusive).
MCQ_B_ACTIVE_RANGE = (8, 10)
MCQ_B_NEUTRAL_RANGE = (3, 5)
# PRACTICE (BC-A13): among the active mcq-b slots, at least this many use each operation group.
MCQ_B_OP_MINIMUMS = (("integral",), 3), (("derivative",), 1), (("root", "intersect"), 2)
# PRACTICE (BC-A13): each frq-a question has at least this many active parts, worth at least this
# many points in all; the two questions together use `integral` and at least two of the groups.
FRQ_A_ACTIVE_PARTS = 2
FRQ_A_ACTIVE_POINTS = 4
FRQ_A_OP_GROUPS = (("derivative",), ("root", "intersect"), ("extremum",))
FRQ_A_OP_GROUPS_MIN = 2
# PRACTICE (#354 R3, local choice): a part using one of these three operations has a `setup` rubric
# point. The spec only says a response that relies on a calculator result shows the setup and the
# value (FACT bc-tech.md:34-37); it names no operation, and which operations carry a setup point is
# this blueprint's decision. `evaluate`, `derivative`, `extremum`, `plot` and `table` carry none.
FRQ_SETUP_OPS = ("integral", "root", "intersect")
# PRACTICE (#354 R3): an improper integral is never calculator work, so its strand is class none.
IMPROPER_STRAND = "u6-improper"
# PRACTICE (#354 R3, Fable 2.4): an active use of the accumulation-function strand reduces to a
# root of the integrand and one integral, because no operation may take another operation's result
# (ADR 0004 section 2). Exactly these two operations, nothing else.
ACCUMULATION_STRAND = "u6-accumulation-function"
ACCUMULATION_OPS = ("integral", "root")

# -- units and strands --------------------------------------------------------------------------

# FACT bc-draft.md:40-49: BC multiple-choice weight range of each unit, in percent (low, high).
UNIT_WEIGHT_PERCENT = {
    1: (5, 10),
    2: (5, 10),
    3: (5, 10),
    4: (5, 10),
    5: (10, 15),
    6: (15, 20),
    7: (5, 10),
    8: (5, 10),
    9: (10, 15),
    10: (15, 20),
}
# DERIVED: allowed question count per unit on 42 questions (smallest and largest whole number in
# the band). The bands are planning constraints, not a quota (bc-draft.md:51-52).
UNIT_BANDS = {
    unit: (-(-MCQ_COUNT * low // 100), MCQ_COUNT * high // 100)
    for unit, (low, high) in UNIT_WEIGHT_PERCENT.items()
}
# DERIVED: the only whole-number allocation inside every band; a test proves it by enumeration.
UNIT_VECTOR = (3, 3, 3, 3, 5, 7, 3, 3, 5, 7)
# PRACTICE (BC-A9): allowed Part B (mcq-b) slots per unit (inclusive).
MCQ_B_UNIT_RANGES = {
    1: (0, 1),
    2: (0, 1),
    3: (0, 1),
    4: (1, 2),
    5: (1, 2),
    6: (2, 3),
    7: (0, 1),
    8: (1, 2),
    9: (1, 3),
    10: (1, 2),
}
# PRACTICE (BC-A8): at most one Section I slot per strand on a form.
STRAND_CAP = 1
# PRACTICE (BC-A8): the scope labels of a strand.
STRAND_SCOPES = ("ab", "bc-only")
# FACT bc-draft.md:105-107: the BC-only topics inside shared units are 6.11 to 6.13, 7.5, 7.9 and
# 8.13. The strand index carries each as one strand, `topic_ids` names the topic, the scope is
# `bc-only`, and every other strand of units 1 to 8 is `ab` with no topic id. Units 9 and 10 are
# BC-only throughout (bc-draft.md:87-88).
BC_ONLY_SHARED_TOPICS = {
    "u6-parts": "6.11",
    "u6-partial-fractions": "6.12",
    "u6-improper": "6.13",
    "u7-euler": "7.5",
    "u7-logistic": "7.9",
    "u8-arc-length": "8.13",
}
# FACT bc-draft.md:87-88: units 9 and 10 hold BC-only topics only.
BC_ONLY_UNITS = (9, 10)
# PRACTICE (BC-A8): the basis of a strand's unit placement, other than a spec line.
STRAND_BASES = ("unit-label", "general-knowledge")
# PRACTICE (BC-A8): Section I coverage groups of one form (strand ids, minimum).
SECTION_I_GROUPS = (
    (
        "parametric",
        ("u9-parametric-derivative", "u9-parametric-second", "u9-parametric-arc-length"),
        1,
        "slots",
    ),
    ("vector", ("u9-vector-calculus", "u9-planar-motion"), 1, "slots"),
    (
        "polar",
        ("u9-polar-derivative", "u9-polar-area", "u9-polar-area-between"),
        1,
        "slots",
    ),
    (
        "series convergence",
        (
            "u10-series-basics",
            "u10-geometric",
            "u10-integral-p",
            "u10-comparison",
            "u10-alternating",
            "u10-ratio",
            "u10-absolute-conditional",
        ),
        3,
        "strands",
    ),
    (
        "power and Taylor series",
        ("u10-taylor-polynomial", "u10-taylor-series", "u10-series-operations", "u10-interval"),
        2,
        "strands",
    ),
)
# PRACTICE (BC-A8): coverage groups across Section I and Section II of one form (strand ids,
# minimum number of those strands present).
FORM_GROUPS = (
    ("integration by parts", ("u6-parts",), 1),
    ("partial fractions", ("u6-partial-fractions",), 1),
    ("improper integrals", ("u6-improper",), 1),
    ("Euler or logistic", ("u7-euler", "u7-logistic"), 1),
    ("alternating or Lagrange error", ("u10-alt-error", "u10-lagrange"), 1),
)
# PRACTICE (BC-A8): strands whose uses, Section II parts included, number at least this many in
# the batch.
BATCH_BC_ONLY_STRANDS = ("u7-euler", "u7-logistic", "u8-arc-length")
BATCH_BC_ONLY_MINIMUM = 3
# PRACTICE (BC-A8): Section I slots per strand across the batch (inclusive).
BATCH_STRAND_USES = (2, 5)

# -- skills -------------------------------------------------------------------------------------

# FACT bc-draft.md:72-80: assessed skill groups. 1.A-1.B and 3.A are not assessed.
SKILL_GROUPS = (
    "1.C-1.D",
    "1.E-1.F",
    "2.A-2.B",
    "2.C-2.E",
    "3.B-3.D",
    "3.E-3.G",
    "4.A-4.E",
)
# FACT bc-draft.md:91-92: Practice 4 is not assessed in multiple choice.
MCQ_SKILL_GROUPS = SKILL_GROUPS[:6]
# FACT bc-draft.md:91-93: practice ranges in percent. Multiple choice (Practices 1 to 3), then
# free response (Practices 1 to 4).
MCQ_PRACTICE_PERCENT = ((50, 70), (15, 30), (10, 20))
FRQ_PRACTICE_PERCENT = ((35, 60), (10, 20), (35, 60), (10, 25))
# DERIVED: allowed slots per practice on 42 questions.
MCQ_PRACTICE_RANGES = tuple(
    (-(-MCQ_COUNT * low // 100), MCQ_COUNT * high // 100) for low, high in MCQ_PRACTICE_PERCENT
)
# PRACTICE (BC-A2): nine points per free-response question, three or four parts, one to four points
# each, every point worth one.
FRQ_QUESTION_POINTS = 9
FRQ_PARTS_RANGE = (3, 4)
FRQ_PART_POINTS = (1, 4)
FRQ_POINTS_TOTAL = FRQ_COUNT * FRQ_QUESTION_POINTS
# DERIVED: allowed rubric points per practice on 54 points.
FRQ_PRACTICE_RANGES_DERIVED = tuple(
    (-(-FRQ_POINTS_TOTAL * low // 100), FRQ_POINTS_TOTAL * high // 100)
    for low, high in FRQ_PRACTICE_PERCENT
)
# PRACTICE (BC-A11): Practice 1 is held to 19-29 points so the section stays balanced between
# procedural and conceptual work (bc-draft.md:25-26).
FRQ_PRACTICE_RANGES = (
    (19, 29),
    FRQ_PRACTICE_RANGES_DERIVED[1],
    FRQ_PRACTICE_RANGES_DERIVED[2],
    FRQ_PRACTICE_RANGES_DERIVED[3],
)
# PRACTICE (BC-A12): rubric point kinds.
POINT_KINDS = (
    "setup",
    "procedure",
    "answer",
    "justification",
    "interpretation",
    "units",
    "notation",
)
# PRACTICE (BC-A10): the practice split of the five forms are pairwise different.
# PRACTICE (#354 R2, revision bc-2027-r1): the adopted Section I practice split (slots in
# Practices 1, 2 and 3) of each form. Every split lies inside MCQ_PRACTICE_RANGES and the five
# differ; a change is an allocation change and bumps REVISION.
ADOPTED_PRACTICE_SPLIT = {
    "bc-1": (27, 8, 7),
    "bc-2": (27, 7, 8),
    "bc-3": (25, 9, 8),
    "bc-4": (23, 11, 8),
    "bc-5": (26, 8, 8),
}
# PRACTICE (#354 R2, revision bc-2027-r1): the adopted Section II plan of each form, one entry per
# question: the points of parts a, b, c, d (three or four parts) and the rubric points in
# Practices 1, 2, 3 and 4. Each question holds nine points; a form adds up to 21-22 / 6-7 / 19-20
# / 6-7. Exchanging a point's skill group between questions changes a quota and fails.
ADOPTED_FRQ_PLAN = {
    "bc-1": (
        ((2, 2, 3, 2), (3, 1, 3, 2)),
        ((2, 2, 2, 3), (5, 0, 3, 1)),
        ((2, 2, 2, 3), (1, 4, 4, 0)),
        ((2, 2, 3, 2), (5, 1, 2, 1)),
        ((2, 2, 4, 1), (6, 0, 2, 1)),
        ((3, 3, 3), (2, 1, 5, 1)),
    ),
    "bc-2": (
        ((2, 3, 2, 2), (3, 2, 2, 2)),
        ((3, 2, 2, 2), (5, 1, 2, 1)),
        ((3, 3, 3), (5, 1, 3, 0)),
        ((2, 2, 4, 1), (4, 2, 2, 1)),
        ((3, 3, 3), (4, 0, 4, 1)),
        ((3, 2, 2, 2), (1, 1, 6, 1)),
    ),
    "bc-3": (
        ((2, 2, 3, 2), (4, 1, 2, 2)),
        ((2, 3, 2, 2), (5, 0, 3, 1)),
        ((2, 2, 3, 2), (1, 2, 5, 1)),
        ((3, 2, 2, 2), (4, 1, 2, 2)),
        ((3, 3, 3), (4, 1, 4, 0)),
        ((3, 3, 3), (3, 1, 4, 1)),
    ),
    "bc-4": (
        ((3, 3, 3), (5, 1, 1, 2)),
        ((2, 2, 3, 2), (5, 1, 2, 1)),
        ((2, 2, 2, 3), (1, 3, 3, 2)),
        ((2, 3, 2, 2), (4, 0, 5, 0)),
        ((2, 4, 2, 1), (5, 0, 3, 1)),
        ((4, 2, 3), (2, 1, 5, 1)),
    ),
    "bc-5": (
        ((2, 2, 3, 2), (3, 2, 2, 2)),
        ((3, 2, 2, 2), (5, 1, 2, 1)),
        ((2, 3, 2, 2), (3, 1, 5, 0)),
        ((3, 2, 3, 1), (4, 1, 3, 1)),
        ((2, 2, 3, 2), (5, 1, 2, 1)),
        ((3, 3, 3), (1, 1, 6, 1)),
    ),
}
# PRACTICE (#354 R2, revision bc-2027-r1): the adopted Question 2 theme of each form; Question 2
# rotates through parametric, polar and vector motion.
ADOPTED_Q2_THEME = {
    "bc-1": "parametric",
    "bc-2": "polar",
    "bc-3": "vector",
    "bc-4": "parametric",
    "bc-5": "polar",
}
# PRACTICE (#354 R2): the strand evidence of a Question 2 theme. At least one part is on a
# `required` strand and every part is on an `allowed` strand, so a polar or vector label over
# parametric strands (or the reverse) is a label only. The planar-motion strand serves parametric,
# polar and vector motion.
Q2_THEME_STRANDS = {
    "parametric": {
        "required": (
            "u9-parametric-derivative",
            "u9-parametric-second",
            "u9-parametric-arc-length",
        ),
        "allowed": (
            "u9-parametric-derivative",
            "u9-parametric-second",
            "u9-parametric-arc-length",
            "u9-planar-motion",
        ),
    },
    "polar": {
        "required": ("u9-polar-derivative", "u9-polar-area", "u9-polar-area-between"),
        "allowed": (
            "u9-polar-derivative",
            "u9-polar-area",
            "u9-polar-area-between",
            "u9-planar-motion",
        ),
    },
    "vector": {
        "required": ("u9-vector-calculus", "u9-planar-motion"),
        "allowed": ("u9-vector-calculus", "u9-planar-motion"),
    },
}

# -- representations, families, figures ---------------------------------------------------------

# FACT bc-draft.md:24-25: analytical, graphical, tabular and verbal representations.
REPRESENTATIONS = ("analytic", "graphical", "tabular", "verbal")
# FACT bc-draft.md:23-24: algebraic, exponential, logarithmic, trigonometric and general functions.
FAMILIES = ("algebraic", "exponential", "logarithmic", "trigonometric", "general")
# PRACTICE (BC-A14): representation counts in Section I of one form (inclusive).
REPRESENTATION_RANGES = {
    "analytic": (22, 28),
    "graphical": (6, 10),
    "tabular": (4, 6),
    "verbal": (4, 8),
}
# PRACTICE (BC-A14): each family holds at least this many Section I slots; applied contexts 4-10.
FAMILY_MINIMUM = 3
APPLIED_RANGE = (4, 10)
# PRACTICE (BC-A14): the first of these serves each module as a floor for every representation.
PART_REPRESENTATION_MINIMUM = 1
# FACT bc-draft.md:26-27: at least two free-response questions have a real-world setting.
FRQ_APPLIED_MINIMUM = 2
# PRACTICE (BC-A14): the free-response questions of one form use these representations together.
FRQ_REQUIRED_REPRESENTATIONS = ("analytic", "graphical", "verbal")
# PRACTICE (BC-A14): tabular free-response material appears on at least this many forms.
FRQ_TABULAR_FORMS = 3
CONTEXTS = ("none", "applied")
SETTINGS = ("none", "applied")
# PRACTICE (BC-A14): figures, and how `given` and the representation determine one.
FIGURES = (
    "none",
    "function-graph",
    "derivative-graph",
    "slope-field",
    "region",
    "polar-curve",
    "parametric-path",
    "diagram",
    "option-graphs",
)
FIGURE_BY_GIVEN = {
    "graph-f": "function-graph",
    "graph-bounds": "function-graph",
    "graph-fprime": "derivative-graph",
    "slope-field": "slope-field",
    "region": "region",
    "diagram": "diagram",
    "polar": "polar-curve",
    "parametric": "parametric-path",
}
FIGURE_FALLBACK = "option-graphs"
# PRACTICE (BC-A14): answer forms and the check each one gets.
ANSWER_FORMS = (
    "exact-number",
    "decimal-3",
    "expression",
    "equation",
    "interval",
    "statement",
    "graph-choice",
    "setup",
)
CHECKS = ("exact", "numeric", "structural", "editorial")
CHECK_BY_ANSWER_FORM = {
    "decimal-3": "numeric",
    "exact-number": "exact",
    "interval": "exact",
    "expression": "structural",
    "equation": "structural",
    "setup": "structural",
    "statement": "editorial",
    "graph-choice": "editorial",
}
# PRACTICE (BC-A14): an active slot whose answer is a number or a statement about a computed
# value is checked numerically.
NUMERIC_WHEN_ACTIVE = ("exact-number", "statement")
# PRACTICE (BC-A4): numeric answers are given to three decimal places.
DECIMAL_FORM = "decimal-3"
# PRACTICE (BC-A14): answer forms whose options are ordered numbers.
NUMERIC_ORDER_FORMS = ("exact-number", "decimal-3")
OPTION_ORDERS = ("free", "natural-numeric")
RESPONSE_FORMATS = {"mcq": "choice-4", "frq": "paper"}
# PRACTICE (BC-A14): vocabulary of the fingerprint and the free-response record.
TASK_SHAPES = (
    "analyze",
    "bound-error",
    "classify",
    "compute",
    "construct",
    "count",
    "determine-convergence",
    "estimate",
    "interpret",
    "justify",
    "match",
    "recognize",
    "set-up",
    "solve-parameter",
    "translate",
)
GIVENS = (
    "de",
    "derivative-formula",
    "diagram",
    "formula",
    "graph-bounds",
    "graph-f",
    "graph-fprime",
    "implicit",
    "inequality",
    "integral-expression",
    "integral-fn",
    "limit-expression",
    "parametric",
    "piecewise-formula",
    "polar",
    "region",
    "series-term",
    "sign-table",
    "slope-field",
    "table",
    "vector",
    "words",
)
FRQ_THEMES = (
    "accumulation",
    "motion",
    "graph-analysis",
    "table-analysis",
    "implicit",
    "differential-equation",
    "area-volume",
    "function-analysis",
    "related-rates",
    "parametric",
    "polar",
    "vector",
    "techniques",
    "series",
)
DIFFICULTIES = ("easy", "medium", "hard")

# -- difficulty and time ------------------------------------------------------------------------

# PRACTICE (BC-A15): difficulty index used for means.
DIFFICULTY_INDEX = {"easy": 1, "medium": 2, "hard": 3}
# PRACTICE (BC-A15): difficulty split of one form (easy, medium, hard) and the tolerance of each.
DIFFICULTY_TARGET = {"easy": 12, "medium": 20, "hard": 10}
DIFFICULTY_TOLERANCE = {"easy": 2, "medium": 4, "hard": 2}
# PRACTICE (BC-A15): the first slots of each part are not hard; hard slots never run this long.
EARLY_NOT_HARD = 4
HARD_RUN_MAX = 2
# PRACTICE (BC-A15): the mean difficulty of a form is within this of the five-form mean.
DIFFICULTY_MEAN_TOLERANCE = 0.1
# PRACTICE (BC-A15): seconds per slot by module and difficulty (inclusive).
SECONDS_RANGES = {
    "mcq-a": {"easy": (60, 90), "medium": (100, 140), "hard": (150, 200)},
    "mcq-b": {"easy": (90, 130), "medium": (140, 180), "hard": (190, 240)},
}
# PRACTICE (BC-A15): the planned seconds of a part add up to 85% to 95% of its minutes, which
# reserves at least 5% for review.
TIMING_PERCENT = (85, 95)
# PRACTICE (BC-A15): free response, seconds per point and per question (inclusive). That is 1.0 to
# 2.0 minutes per point and 12 to 14 minutes in all; the question allowance is 15 minutes.
FRQ_SECONDS_PER_POINT = (60, 120)
FRQ_QUESTION_SECONDS = (720, 840)

# -- keys ---------------------------------------------------------------------------------------

# PRACTICE (BC-A16): each letter is the key this many times over the form (inclusive) and in each
# multiple-choice module.
KEY_TOTAL_RANGE = (10, 11)
KEY_MODULE_RANGE = {"mcq-a": (7, 8), "mcq-b": (3, 4)}
# PRACTICE (BC-A16): any two key grids differ in at least this many of the 42 positions.
KEY_GRID_MIN_DISTANCE = 28
# PRACTICE (BC-A10): the practice splits (slots in Practices 1, 2, 3) of two forms differ.
# PRACTICE (BC-A18): any two Section I slots on the same strand, in the batch, have fingerprints
# that differ in at least this many of the listed fields.
FINGERPRINT_FIELDS = ("task_shape", "given", "family", "representation", "answer_form")
FINGERPRINT_MIN_DIFFERENCES = 2

# -- protocol and ledger ------------------------------------------------------------------------

# PRACTICE (#354 R8): the solution-check protocol id. A change needs a tracker decision and a new
# id.
PROTOCOL = "bc-checks/2"
# PRACTICE (#490): the explicitly selected model-line review protocol.
MODEL_LINE_PROTOCOL = "bc-checks/3"
# DERIVED: the recognized check ledgers.
PROTOCOLS = (PROTOCOL, MODEL_LINE_PROTOCOL)
# PRACTICE (#490): the pilot retains its original protocol.
FUTURE_FORMS = ("bc-2", "bc-3", "bc-4", "bc-5")
# PRACTICE (#354 R8): where a form's ledger lives, two levels below reviews/ so that the legacy
# reviews/*/ledger.yaml scan does not see it.
LEDGER_PATH = "reviews/calculus-bc/{form}/checks.yaml"
# PRACTICE (#354 R8): item states in a ledger inventory, in order.
ITEM_STATES = ("planned", "drafted", "checked", "accepted")
# PRACTICE (#354 R8): event phases and verdicts.
EVENT_PHASES = ("plan", "draft", "gate", "recheck")
VERDICTS = ("pass", "revise", "blocked")
# PRACTICE (#354 R8): a hard slot, an editorial check and every free-response part need this many
# blind solves from two families other than the author's.
SOLVES_STRICT = 2
# PRACTICE (#354 R8): a solve longer than this multiple of the slot's seconds is a `time` finding.
SOLVE_TIME_FACTOR = 1.5
# PRACTICE (#354 R8): precision rules of the protocol.
REFERENCE_DIGITS = 10
STABILITY_MARGIN = 0.05
OPTION_SPACING_ABSOLUTE = 0.01
OPTION_SPACING_RELATIVE = 0.005
# PRACTICE (#354 R8): the two reference methods agree to this much, relative to the value and
# absolute below one (a decimal string, so the check is exact).
REFERENCE_AGREEMENT = "1e-9"
# PRACTICE (BC-A4): a three-decimal answer is the reference rounded to this step, ties away from
# zero; the truncated value is the same reference cut toward zero.
ROUNDING_STEP = "0.001"
# PRACTICE (#354 R8): screens a row can never mark `n/a`. The `figure` screen is mandatory when the
# plan has a figure, the `scope` screen when the free-response question is `ab-common`, and the
# `time` screen when a solve ran long.
MANDATORY_SCREENS = ("duplicate", "clues")
# PRACTICE (#354 R8): outcomes of an adjudication.
OUTCOMES = (
    "agree",
    "key-corrected",
    "item-revised",
    "solver-error",
    "slot-change",
    "withdrawn-replaced",
)
FINDING_KINDS = (
    "key",
    "ambiguity",
    "duplicate",
    "clue",
    "figure",
    "scope",
    "time",
    "rubric",
    "blueprint",
)
FINDING_STATUSES = ("open", "fixed", "disputed", "withdrawn")
SCREENS = ("duplicate", "clues", "figure", "scope", "time")
