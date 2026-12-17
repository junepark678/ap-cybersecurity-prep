"""Rule values for blueprints and drafted exams. This is the only place they live.

The written source is docs/drafting/blueprint-rules.md; this file mirrors it. A correction to a rule
value is a change to this file alone.

Decisions log: https://github.com/junepark678/ap-cybersecurity-prep/issues/1 (the tracker; rulings
R3 and R6). Every constant below carries one marker comment, and the marker says where the value
comes from:

* ``STATED``: the course description fixes the value (see specs/exam-format.md).
* ``ASSUMPTION (R6)``: the course description is silent; the value is a practice-design target
  accepted by ruling R6. This covers the unit targets, set sizes, stimulus mix and difficulty split,
  among others.
* ``RULING (R3)``: the Section II point splits, fixed by ruling R3.
* ``DERIVED``: computed from the constants above it.
"""

# -- batch and exam size ----------------------------------------------------------------------

# STATED: five exams in the batch, named by this pattern; the fixtures use the `fx-` namespace.
EXAMS = 5
EXAM_ID_PATTERN = r"^(?:fx-)?exam-([1-5])$"
FIXTURE_PREFIX = "fx-"
# STATED: Section I has 60 questions.
QUESTIONS = 60
# STATED: four options, one best answer.
OPTION_LETTERS = "ABCD"

# -- per exam, Section I ------------------------------------------------------------------------

# ASSUMPTION (R6): unit allocation target per unit (sums to QUESTIONS).
UNIT_TARGETS = {"1": 6, "2": 10, "3": 14, "4": 14, "5": 16}
# ASSUMPTION (R6): allowed question count per unit (inclusive).
UNIT_RANGES = {"1": (5, 8), "2": (9, 12), "3": (12, 15), "4": (12, 15), "5": (14, 17)}
# ASSUMPTION (R6): questions per topic (inclusive); every topic of the index needs the minimum.
TOPIC_QUESTIONS = (1, 5)
# ASSUMPTION (R6): no LO is used more often than this in one exam.
LO_MAX_PER_EXAM = 2

# STATED: skill categories 1 to 3 are assessed; category 4 has no Section I weight.
SKILL_CATEGORIES = (1, 2, 3)
# STATED: skill letters inside a category.
SKILL_LETTERS = "ABCD"
# ASSUMPTION (R6): nominal split, 20 per category.
SKILL_NOMINAL_SPLIT = (20, 20, 20)
# ASSUMPTION (R6): allowed questions per skill category (inclusive); an exam may depart from the
# nominal split inside this band, its blueprint records the split (`skill_split`), and the exams of
# a batch use pairwise different splits.
SKILL_CATEGORY_RANGE = (15, 24)
# ASSUMPTION (R6): each skill letter holds at least this share of its category, in percent.
SKILL_LETTER_FLOOR_PERCENT = 15
# ASSUMPTION (R6): letters that need only a minimum count instead of the share.
SKILL_LETTER_MINIMUMS = {"3.B": 1}

# ASSUMPTION (R6): questions per exam whose stimulus is an AI tool's output, alert or
# recommendation (inclusive). A slot counts when its `ai_support` is not `none` and it has a
# stimulus other than stem-only.
AI_SUPPORT_RANGE = (3, 6)

# ASSUMPTION (R6): exactly this many item sets per exam.
SET_COUNT = 5
# ASSUMPTION (R6): questions per set (inclusive).
SET_SIZE_RANGE = (3, 4)
# ASSUMPTION (R6): questions that sit in sets, over the whole exam (inclusive).
SET_QUESTION_RANGE = (15, 18)
# ASSUMPTION (R6): every set question number lies in this span (inclusive).
SET_POSITION_RANGE = (15, 55)

# ASSUMPTION (R6): the controlled stimulus types and the questions per exam for each.
STIMULUS_MIX = {
    "log": 13,
    "config-table": 10,
    "message-document": 8,
    "command-output": 5,
    "figure": 4,
    "stem-only": 20,
}
# ASSUMPTION (R6): a stimulus count may differ from its target by this much.
STIMULUS_MIX_TOLERANCE = 2
# DERIVED: the stimulus types, in vocabulary order.
STIMULUS_TYPES = tuple(STIMULUS_MIX)
# DERIVED: the type that has no exhibit; a set cannot use it.
STEM_ONLY = "stem-only"

# ASSUMPTION (R6): option orders a slot may plan. `natural-numeric` and `alpha` are natural orders
# the drafter reaches by choosing distractor values; `free` may be re-balanced.
OPTION_ORDERS = ("free", "natural-numeric", "alpha")
# DERIVED: the natural orders that `apcy keys check` verifies on the options.
NATURAL_ORDERS = ("natural-numeric", "alpha")
# DERIVED: what a drafted item's own `option_order` must say for each slot order.
ITEM_OPTION_ORDER = {
    "free": "free",
    "natural-numeric": "fixed",
    "alpha": "fixed",
}

# ASSUMPTION (R6): answer keys.
KEYS_PER_LETTER = QUESTIONS // len(OPTION_LETTERS)
# ASSUMPTION (R6): the longest run of one letter.
KEY_MAX_RUN = 3
# ASSUMPTION (R6): at most this many runs of exactly KEY_MAX_RUN.
KEY_MAX_LONG_RUNS = 2
# ASSUMPTION (R6): no repeating pattern of period p, for p in this range (inclusive), spans at
# least max(KEY_PERIOD_MIN_SPAN, 2p) consecutive questions (the Keys row of the rules doc).
KEY_PERIOD_RANGE = (2, 6)
# ASSUMPTION (R6): the span in that rule when 2p is smaller (periods 2 to 4).
KEY_PERIOD_MIN_SPAN = 8
# ASSUMPTION (R6): any two key grids differ in at least this many positions.
KEY_GRID_MIN_DISTANCE = 40

# ASSUMPTION (R6): difficulty split (easy, medium, hard).
DIFFICULTY_SPLIT = {"easy": 15, "medium": 30, "hard": 15}
# ASSUMPTION (R6): "about 15/30/15" means each count lies within this many of its target.
DIFFICULTY_TOLERANCE = 2
# ASSUMPTION (R6): the first questions may not be hard.
DIFFICULTY_EARLY = 8
# ASSUMPTION (R6): quarters of this many questions hold this many hard questions (inclusive).
DIFFICULTY_QUARTER = 15
DIFFICULTY_QUARTER_HARD = (3, 5)
# ASSUMPTION (R6): difficulty index weights.
DIFFICULTY_INDEX = {"easy": 1, "medium": 2, "hard": 3}
# ASSUMPTION (R6): each exam's mean difficulty index lies this close to the batch mean.
DIFFICULTY_MEAN_TOLERANCE = 0.1

# ASSUMPTION (R6): sum of the items' estimated seconds, at most.
TIMING_BUDGET_SECONDS = 4400
# ASSUMPTION (R6): words a student reads in Section I (inclusive), a shared stimulus counted once.
READING_WORDS_RANGE = (5500, 7000)
# ASSUMPTION (R6): each exam's reading load lies within this percent of the batch mean.
READING_MEAN_TOLERANCE_PERCENT = 8

# -- across the batch -----------------------------------------------------------------------------

# ASSUMPTION (R6): each LO of the index appears in at least this many slots of the batch.
LO_BATCH_MINIMUM = 2
# ASSUMPTION (R6): at least this share of the index's EK ids is the planned basis of some slot, in
# percent.
EK_COVERAGE_PERCENT = 60
# ASSUMPTION (R6): two questions on the same LO differ in at least this many of these fingerprint
# fields.
FINGERPRINT_DISTANCE_FIELDS = ("task_shape", "evidence_kind", "direction")
FINGERPRINT_MIN_DIFFERENCES = 2

# ASSUMPTION (R6): the drafting clusters of A3. Standalone questions sit in the first nine, set
# questions in the last two.
CLUSTERS_STANDALONE = tuple(f"A3.{n}" for n in range(1, 10))
CLUSTERS_IN_SETS = ("A3.10", "A3.11")
# ASSUMPTION (R6): no cluster owns more than this many slots (A2.2, #23).
CLUSTER_SLOT_CAP = 45
# ASSUMPTION (R6): a full batch holds this many standalone slots and this many set slots.
BATCH_STANDALONE_SLOTS = 220
BATCH_SET_SLOTS = 80

# -- Section II ---------------------------------------------------------------------------------

# STATED: sources per FRQ (inclusive), parts A to E, 14 one-point criteria.
FRQ_SOURCE_RANGE = (5, 6)
FRQ_PARTS = "ABCDE"
FRQ_POINTS_TOTAL = 14
# STATED: task verbs and the skill categories Section II assesses.
FRQ_VERBS = ("Identify", "Explain", "Describe", "Determine", "Write")
FRQ_WRITE_VERB = "Write"
FRQ_SKILL_CATEGORIES = (2, 3)
# RULING (R3): exams are `exam-1` to `exam-5` (the fixture namespace is `fx-exam-1` to
# `fx-exam-5`); the FRQ rules below apply by exam number. Points per lettered part (inclusive)
# and the split used by the standard exams.
FRQ_PART_POINTS = (2, 4)
FRQ_STANDARD_SPLIT = (2, 2, 3, 3, 4)
FRQ_STANDARD_EXAMS = (1, 2, 3)
FRQ_VARIED_EXAMS = (4, 5)
