"""Rule values for the SAT form blueprints. This is the only place they live.

The written source is docs/drafting/sat-blueprint-rules.md; this file mirrors it. A correction to a
rule value is a change to this file alone. Decisions: tracker #336, issue #367 and its
reconciliation comment (rulings R1 to R10).

Every top-level constant carries one marker comment directly above it, and the marker says where
the value comes from:

* ``FACT <file>:<lines>``: a certified file under specs/sat/ (or the wall log) states the value.
  The locator names the file and the line range; a test confirms both exist.
* ``PRACTICE``: a practice-design decision. The certified spec leaves the matter open, so the value
  is a local assumption. It must never be described as an official layout.
* ``DERIVED``: computed from the constants above it.

Nothing here claims an official score, conversion, routing threshold or calibration. The routing
threshold belongs to #371 and the answer grammar to #372.
"""

# -- batch, form and file identity --------------------------------------------------------------

# PRACTICE (#336, #367): the catalogue holds five SAT practice forms.
FORMS = 5
# PRACTICE (#367 R2): the program and edition identify the catalogue tuple (sat, "1", sat-N).
PROGRAM = "sat"
# PRACTICE (#367 R2): a local edition counter, not a year.
EDITION = "1"
# PRACTICE (#367 R2): form ids are sat-1 to sat-5 and equal the file stem.
FORM_ID_PATTERN = r"^sat-([1-5])$"
# PRACTICE (#367 R2): the manifests live in blueprints/sat/ and the review evidence in reviews/sat/.
BLUEPRINT_SUBDIR = "blueprints/sat"
# PRACTICE (#367 R6): freeze evidence, draft checks and the cross-form screen sit under this tree.
REVIEWS_SUBDIR = "reviews/sat"
# PRACTICE (#367 R2): the blueprint record's own schema_version; not the v2 package version.
RECORD_SCHEMA_VERSION = 1

# FACT docs/clean-room/wall-log.md:62-64: git object ids of the certified spec files at wall
# certification. A spec revision changes the id, and the check then fails until the blueprint is
# reviewed against the recertified file.
SPEC_PINS = (
    ("specs/sat/blueprint.md", "8bbf0180858a9112ac172eeababe0157325a6b39"),
    ("specs/sat/calculator.md", "ae48b8033529e726ac40fcf68cf86910a5f50346"),
    ("specs/sat/responses-and-scoring.md", "f54e18f244f3e90d8e71aab41740cc71630d77db"),
)

# -- modules, sections and the plan -------------------------------------------------------------

# PRACTICE (#367 R1): the six authored modules of a form, in file order.
MODULE_IDS = ("r1", "r2-lower", "r2-upper", "m1", "m2-lower", "m2-upper")
# PRACTICE (#367 R1): section of each module.
MODULE_SECTION = {
    "r1": "rw",
    "r2-lower": "rw",
    "r2-upper": "rw",
    "m1": "math",
    "m2-lower": "math",
    "m2-upper": "math",
}
# PRACTICE (#367 R1): stage of each module; stage 1 routes into stage 2.
MODULE_STAGE = {"r1": 1, "r2-lower": 2, "r2-upper": 2, "m1": 1, "m2-lower": 2, "m2-upper": 2}
# PRACTICE (#367 R1): branch of each stage-2 module; stage-1 modules have none.
MODULE_BRANCH = {
    "r1": None,
    "r2-lower": "lower",
    "r2-upper": "upper",
    "m1": None,
    "m2-lower": "lower",
    "m2-upper": "upper",
}
# FACT specs/sat/blueprint.md:10: a Reading and Writing module has 27 questions.
RW_MODULE_SLOTS = 27
# FACT specs/sat/blueprint.md:11: a Math module has 22 questions.
MATH_MODULE_SLOTS = 22
# FACT specs/sat/blueprint.md:10: a Reading and Writing module runs 32 minutes.
RW_MODULE_MINUTES = 32
# FACT specs/sat/blueprint.md:11: a Math module runs 35 minutes.
MATH_MODULE_MINUTES = 35
# FACT specs/sat/blueprint.md:14: each module holds two unscored pretest items.
PRETEST_PER_MODULE = 2
# FACT specs/sat/blueprint.md:19: a 10-minute pause separates the sections.
BREAK_MINUTES = 10
# PRACTICE (#336): practice breaks stay skippable.
BREAK_SKIPPABLE = True
# PRACTICE (#367 R3): a route records min-correct v1 and the scorable count. The threshold is
# never in a blueprint; #371 supplies it through the profile when the package is compiled.
ROUTE_RULE = {"kind": "min-correct", "v": 1}
# PRACTICE (#367 R2): section of each plan entry type, in plan order.
PLAN_TYPES = ("module", "route", "break", "module", "route")
# PRACTICE (#367 R2): stage-1 source and the two stage-2 alternatives of each route, in plan order.
ROUTES = (("r1", "r2-lower", "r2-upper"), ("m1", "m2-lower", "m2-upper"))
# PRACTICE (#367 R2): the four paths, by the branch taken in Reading and Writing then Math.
PATH_IDS = ("ll", "lu", "ul", "uu")
# DERIVED: modules per path (a stage-1 and a stage-2 module in each section).
PATH_MODULES = 4
# PRACTICE (#367 R2): the four ordered module tuples, written out. The validator compares the
# plan's walk and the recorded paths to this table, not to the function that derives them.
PATH_TABLE = (
    ("ll", ("r1", "r2-lower", "m1", "m2-lower")),
    ("lu", ("r1", "r2-lower", "m1", "m2-upper")),
    ("ul", ("r1", "r2-upper", "m1", "m2-lower")),
    ("uu", ("r1", "r2-upper", "m1", "m2-upper")),
)
# PRACTICE (#367 R2): how many of the four paths visit each module: a stage-1 module is on every
# path, an alternative on two. Every item id is covered as often as its module.
MODULE_COVERAGE = {"r1": 4, "r2-lower": 2, "r2-upper": 2, "m1": 4, "m2-lower": 2, "m2-upper": 2}

# DERIVED: slots in a module, by section.
SECTION_SLOTS = {"rw": RW_MODULE_SLOTS, "math": MATH_MODULE_SLOTS}
# DERIVED: minutes of a module, by section.
SECTION_MINUTES = {"rw": RW_MODULE_MINUTES, "math": MATH_MODULE_MINUTES}
# DERIVED: scored slots of a module, by section; this is the route's `scorable` value.
SECTION_SCORABLE = {
    "rw": RW_MODULE_SLOTS - PRETEST_PER_MODULE,
    "math": MATH_MODULE_SLOTS - PRETEST_PER_MODULE,
}

# FACT specs/sat/calculator.md:8-10: Math allows a switchable calculator; Reading and Writing
# allows none (specs/sat/calculator.md:16). Tool state is scoped to the active Math module
# (specs/sat/calculator.md:44), so every Math module clears on entry; this value of `onEnter` for
# Math is a PRACTICE choice. Reading and Writing keeps the (off) calculator unchanged.
SECTION_TOOLS = {
    "rw": {"calculator": {"mode": "off", "onEnter": "keep"}, "reference": False},
    "math": {"calculator": {"mode": "switchable", "onEnter": "clear"}, "reference": True},
}
# FACT specs/sat/blueprint.md:63-70: Math has an on-test reference sheet; Reading and Writing
# has none (the latter is a PRACTICE choice).
SECTION_REFERENCE = {"rw": False, "math": True}
# PRACTICE (#367 R1): module review scope and included modules (none).
MODULE_REVIEW = "module"

# -- counts per form and per path ---------------------------------------------------------------

# DERIVED: authored items per form, 3 modules per section.
RW_ITEMS = 3 * RW_MODULE_SLOTS
# DERIVED: authored Math items per form.
MATH_ITEMS = 3 * MATH_MODULE_SLOTS
# DERIVED: authored items per form (147).
FORM_ITEMS = RW_ITEMS + MATH_ITEMS
# DERIVED: pretest items per form (two in each of six modules).
FORM_PRETEST = 6 * PRETEST_PER_MODULE
# DERIVED: items presented on a path, Reading and Writing (54).
PATH_RW_PRESENTED = 2 * RW_MODULE_SLOTS
# DERIVED: items presented on a path, Math (44).
PATH_MATH_PRESENTED = 2 * MATH_MODULE_SLOTS
# FACT specs/sat/blueprint.md:12: 98 questions are presented on a path.
PATH_PRESENTED = PATH_RW_PRESENTED + PATH_MATH_PRESENTED
# DERIVED: scored items on a path, Reading and Writing (50).
PATH_RW_SCORED = PATH_RW_PRESENTED - 2 * PRETEST_PER_MODULE
# DERIVED: scored items on a path, Math (40).
PATH_MATH_SCORED = PATH_MATH_PRESENTED - 2 * PRETEST_PER_MODULE
# FACT specs/sat/blueprint.md:12: 90 questions are scored on a path.
PATH_SCORED = PATH_RW_SCORED + PATH_MATH_SCORED
# DERIVED: pretest items on a path (8).
PATH_PRETEST = PATH_PRESENTED - PATH_SCORED
# FACT specs/sat/blueprint.md:12: a path runs 134 timed minutes.
PATH_MINUTES = 2 * RW_MODULE_MINUTES + 2 * MATH_MODULE_MINUTES
# DERIVED: authored items across the five forms (735).
BATCH_ITEMS = FORMS * FORM_ITEMS
# DERIVED: authored Reading and Writing items across the batch (405).
BATCH_RW = FORMS * RW_ITEMS
# DERIVED: authored Math items across the batch (330).
BATCH_MATH = FORMS * MATH_ITEMS
# DERIVED: pretest items across the batch (60).
BATCH_PRETEST = FORMS * FORM_PRETEST
# DERIVED: path inventories across the batch (20).
BATCH_PATHS = FORMS * len(PATH_IDS)

# -- taxonomy -----------------------------------------------------------------------------------

# FACT specs/sat/blueprint.md:46-49: Reading and Writing domains, in the order I, C, E, S.
RW_DOMAINS = ("RW-I", "RW-C", "RW-E", "RW-S")
# FACT specs/sat/blueprint.md:50-53: Math domains, in the order A, AM, PDA, GT.
MATH_DOMAINS = ("M-A", "M-AM", "M-PDA", "M-GT")
# FACT specs/sat/blueprint.md:46-53: the 30 local skill ids of each domain.
DOMAIN_SKILLS = {
    "RW-I": ("RW-I-01", "RW-I-02", "RW-I-03"),
    "RW-C": ("RW-C-01", "RW-C-02", "RW-C-03"),
    "RW-E": ("RW-E-01", "RW-E-02"),
    "RW-S": ("RW-S-01", "RW-S-02"),
    "M-A": ("M-A-01", "M-A-02", "M-A-03", "M-A-04", "M-A-05"),
    "M-AM": ("M-AM-01", "M-AM-02", "M-AM-03", "M-AM-04"),
    "M-PDA": (
        "M-PDA-01",
        "M-PDA-02",
        "M-PDA-03",
        "M-PDA-04",
        "M-PDA-05",
        "M-PDA-06",
        "M-PDA-07",
    ),
    "M-GT": ("M-GT-01", "M-GT-02", "M-GT-03", "M-GT-04"),
}
# FACT specs/sat/blueprint.md:46-53: approximate domain shares, in percent (not form quotas,
# specs/sat/blueprint.md:55-56).
DOMAIN_SHARES = {
    "RW-I": 26,
    "RW-C": 28,
    "RW-E": 20,
    "RW-S": 26,
    "M-A": 35,
    "M-AM": 35,
    "M-PDA": 15,
    "M-GT": 15,
}
# DERIVED: every skill id.
SKILL_IDS = tuple(skill for skills in DOMAIN_SKILLS.values() for skill in skills)
# DERIVED: skills by section.
SECTION_DOMAINS = {"rw": RW_DOMAINS, "math": MATH_DOMAINS}

# PRACTICE (#367 R1): domain counts per module, in domain order (I, C, E, S) and (A, AM, PDA, GT).
# The lower and upper alternatives of a route share their vector. The stage-1 vector differs from
# the stage-2 vector (r1 against r2, m1 against m2), but the two sum to the same path counts, so
# every path has the same domain counts.
MODULE_DOMAINS = {
    "r1": (7, 8, 5, 7),
    "r2-lower": (7, 7, 6, 7),
    "r2-upper": (7, 7, 6, 7),
    "m1": (8, 7, 4, 3),
    "m2-lower": (7, 8, 3, 4),
    "m2-upper": (7, 8, 3, 4),
}
# PRACTICE (#367 R1): presented domain counts per path: the sum of one stage-1 and one stage-2
# module vector of each section (54 Reading and Writing, 44 Math items).
PATH_DOMAINS_PRESENTED = {
    "RW-I": 14,
    "RW-C": 15,
    "RW-E": 11,
    "RW-S": 14,
    "M-A": 15,
    "M-AM": 15,
    "M-PDA": 7,
    "M-GT": 7,
}
# PRACTICE (#367 R4): scored domain counts per path: the presented counts less the one pretest in
# each domain on every path. They equal the approximate published shares of 50 and 40 scored items
# (DOMAIN_SHARES), which are not quotas.
PATH_DOMAINS_SCORED = {domain: count - 1 for domain, count in PATH_DOMAINS_PRESENTED.items()}
# PRACTICE (#367 R1): a skill appears on a path at least once and at most this often.
PATH_SKILL_MAX = 10

# -- difficulty ---------------------------------------------------------------------------------

# PRACTICE (#367 R1): three editorial difficulty bands with no calibration behind them.
BANDS = ("easy", "medium", "hard")
# PRACTICE (#367 R1): index weights 1, 2, 3 for mean difficulty.
BAND_INDEX = {"easy": 1, "medium": 2, "hard": 3}
# PRACTICE (#367 R1): easy / medium / hard counts of each module.
MODULE_MIX = {
    "r1": (9, 10, 8),
    "r2-lower": (14, 10, 3),
    "r2-upper": (3, 10, 14),
    "m1": (7, 8, 7),
    "m2-lower": (10, 9, 3),
    "m2-upper": (3, 9, 10),
}
# PRACTICE (#367 R1): in a stage-1 module every band holds at least this share, in percent.
FIRST_BAND_MIN_PERCENT = 25
# PRACTICE (#367 R1): mean index of a stage-1 module, as hundredths (1.90 to 2.10).
FIRST_MEAN_HUNDREDTHS = (190, 210)
# PRACTICE (#367 R1): every band holds at least this many scored slots of a stage-1 module.
FIRST_SCORED_BAND_MIN = 5
# PRACTICE (#367 R1): in the lower module easy holds at least this share (percent) and hard at
# most the cap; the upper module mirrors it. Each cap also leaves one slot of the other band.
BRANCH_MAJOR_MIN_PERCENT = 45
# PRACTICE (#367 R1): the minority band of a stage-2 module holds at most this share, in percent.
BRANCH_MINOR_MAX_PERCENT = 15
# PRACTICE (#367 R1): the upper band is never below the lower band at a position, and is strictly
# above it at this share of positions or more, in percent.
TWIN_STRICT_MIN_PERCENT = 50
# PRACTICE (#367 R1): upper mean index minus lower mean index is at least this (a fraction as
# numerator/denominator = 1/2), on presented and scored items alike.
BRANCH_GAP_MIN = (1, 2)

# -- order, format and stimulus -----------------------------------------------------------------

# PRACTICE (#367 R1): Reading and Writing skills run in contiguous groups in this order.
RW_ORDER = (
    "RW-C-01",
    "RW-C-02",
    "RW-C-03",
    "RW-I-01",
    "RW-I-03",
    "RW-I-02",
    "RW-S-01",
    "RW-S-02",
    "RW-E-02",
    "RW-E-01",
)
# PRACTICE (#367 R1): no more than this many consecutive Math slots share a domain.
MATH_MAX_DOMAIN_RUN = 2
# FACT specs/sat/blueprint.md:31-33: four-option choice, and student-produced response (SPR).
FORMATS = ("choice-4", "spr")
# FACT specs/sat/blueprint.md:31: Reading and Writing uses four-option choice only.
RW_FORMATS = ("choice-4",)
# PRACTICE (#367 R1): SPR slots per module (Math only), by domain in m1; m2 takes A 2, AM 2 and one
# more in PDA (odd forms) or GT (even forms).
M1_SPR_BY_DOMAIN = {"M-A": 2, "M-AM": 2, "M-PDA": 1, "M-GT": 1}
# PRACTICE (#367 R1): SPR slots in m1 and in each m2 module.
SPR_PER_MODULE = {"m1": 6, "m2-lower": 5, "m2-upper": 5}
# FACT specs/sat/responses-and-scoring.md:10-12: about 75% of Math items are multiple choice, the
# rest student-produced responses.
MATH_CHOICE_SHARE_PERCENT = 75
# PRACTICE (#367 R1): the local allocation behind that approximation: 11 of the 44 presented Math
# slots (25%) and 10 of the 40 scored are SPR on every path. The spec fixes no exact count.
PATH_SPR_PRESENTED = 11
# PRACTICE (#367 R4): scored SPR slots per path.
PATH_SPR_SCORED = 10
# PRACTICE (#367 R4): SPR pretest slots per module: exactly one, in m1, and none in either m2. A
# path therefore has one SPR pretest, and the scored SPR count of m2 is its full SPR count.
SPR_PRETEST_PER_MODULE = {"m1": 1, "m2-lower": 0, "m2-upper": 0}
# PRACTICE (#367 R1): these skills never take the SPR format.
SPR_INELIGIBLE = ("M-A-05", "M-PDA-04", "M-PDA-06", "M-PDA-07")

# FACT specs/sat/blueprint.md:26-27: Reading and Writing uses one short text, or a pair of related
# short texts, for each question.
RW_CERTIFIED_STIMULI = ("text", "paired-text")
# PRACTICE (#367 R1): the stimulus kinds a slot record may name: the two certified kinds and
# `notes`, a local kind for RW-E-01 (Rhetorical Synthesis).
RW_STIMULUS_KINDS = ("text", "paired-text", "notes")
# FACT specs/sat/blueprint.md:30: Reading and Writing graphics are tables, bar graphs, line graphs.
RW_GRAPHICS = ("table", "bar-graph", "line-graph")
# PRACTICE (#367 R1): paired-text exactly on RW-C-03 and notes exactly on RW-E-01.
RW_PAIRED_SKILL = "RW-C-03"
# PRACTICE (#367 R1): the notes skill.
RW_NOTES_SKILL = "RW-E-01"
# PRACTICE (#367 R1): a graphic accompanies only this skill, 1 to 2 slots per module.
RW_GRAPHIC_SKILL = "RW-I-03"
# PRACTICE (#367 R1): graphic slots per Reading and Writing module (inclusive range).
RW_GRAPHIC_RANGE = (1, 2)
# PRACTICE (#367 R1): Math stimulus kinds: none or a short context.
MATH_STIMULUS_KINDS = ("none", "context")
# FACT specs/sat/blueprint.md:34-35: Math contexts may use data displays, figures and
# coordinate graphs.
MATH_GRAPHICS = ("data-display", "figure", "coordinate-graph")
# PRACTICE (#367 R1): context slots per Math module (7 of 22; 14 of 44 on every path).
MATH_CONTEXT_PER_MODULE = 7
# PRACTICE (#367 R1): Math graphic placement is by skill: data-display on these PDA skills.
DATA_DISPLAY_SKILLS = ("M-PDA-03", "M-PDA-04", "M-PDA-05")

# PRACTICE (#367 R1): four Reading and Writing subject areas; literature is on certain skills only.
SUBJECT_AREAS = ("literature", "history-social-studies", "humanities", "science")
# PRACTICE (#367 R1): the rotating areas of non-literature slots.
ROTATING_AREAS = ("science", "history-social-studies", "humanities")
# PRACTICE (#367 R1): literature appears only on these skills.
LITERATURE_SKILLS = ("RW-C-01", "RW-C-02", "RW-I-01", "RW-I-02")
# PRACTICE (#367 R1): literature slots per Reading and Writing module (inclusive range).
LITERATURE_RANGE = (3, 5)
# PRACTICE (#367 R1): every subject area holds at least this many slots in an RW module.
AREA_MIN = 3
# PRACTICE (#367 R1): a graphic slot takes one of these areas.
GRAPHIC_AREAS = ("science", "history-social-studies")

# PRACTICE (#367 R1): calculator-use annotation of a Math slot.
CALCULATOR_USES = ("none", "arithmetic", "graph", "fit")
# PRACTICE (#367 R1): `fit` is allowed only on this skill, and only for a choice-4 slot.
FIT_SKILL = "M-PDA-04"
# PRACTICE (#367 R1): `arithmetic` skills.
ARITHMETIC_SKILLS = ("M-PDA-01", "M-PDA-02", "M-PDA-03", "M-PDA-06", "M-GT-01")
# PRACTICE (#367 R1): `graph` on every M-AM-03 slot and the last M-AM-02 slot of a module.
GRAPH_SKILLS = ("M-AM-03", "M-AM-02")

# -- seconds and timing -------------------------------------------------------------------------

# PRACTICE (#367 R5): base seconds by Reading and Writing skill.
RW_SECONDS = {
    "RW-S-01": 45,
    "RW-S-02": 45,
    "RW-E-02": 50,
    "RW-C-01": 55,
    "RW-E-01": 75,
    "RW-C-02": 70,
    "RW-I-01": 70,
    "RW-I-02": 80,
    "RW-I-03": 80,
    "RW-C-03": 95,
}
# PRACTICE (#367 R5): added to a Reading and Writing slot that carries a graphic.
RW_GRAPHIC_SECONDS = 10
# PRACTICE (#367 R5): added to (or subtracted from) a Reading and Writing slot by band.
RW_BAND_SECONDS = {"easy": -10, "medium": 0, "hard": 10}
# PRACTICE (#367 R5): Math seconds by band.
MATH_SECONDS = {"easy": 55, "medium": 90, "hard": 105}
# PRACTICE (#367 R5): added to a Math slot in SPR format.
MATH_SPR_SECONDS = 5
# PRACTICE (#367 R5): planned seconds of one slot (inclusive range).
SLOT_SECONDS_RANGE = (30, 150)
# PRACTICE (#367 R5): planned seconds of a module total this share of its minutes, in percent.
MODULE_SECONDS_PERCENT = (75, 100)

# -- batch rules --------------------------------------------------------------------------------

# PRACTICE (#367 R1): every skill sits in a stage-1 module on at least this many forms.
ROUTING_COVERAGE_FORMS = 2

# -- draft-stage and evidence values (consumed by #368 to #370) ----------------------------------

# PRACTICE (#367 R8): stimulus length in NFC code points after trimming and collapsing whitespace.
# Draft-stage check; the blueprint carries no prose.
STIMULUS_CODE_POINTS = (150, 900)
# PRACTICE (#367 R8): paired modules stay within this share of the smaller total, in percent.
STIMULUS_PAIR_TOLERANCE_PERCENT = 10
# PRACTICE (#367 R6): screening shingle size in tokens.
SCREEN_SHINGLE = 5
# PRACTICE (#367 R6): a pair at or above this Jaccard score is reported (parts per million).
SCREEN_REPORT_PPM = 500_000
# PRACTICE (#367 R6): a pair at or above this Jaccard score blocks (parts per million).
SCREEN_BLOCK_PPM = 700_000
# PRACTICE (#367 R6): detector streams, compared separately.
SCREEN_STREAMS = ("literal", "masked")
# PRACTICE (#367 R6): rules a screen row can name.
SCREEN_RULES = (
    "prompt-similarity",
    "stimulus-similarity",
    "option-multiset",
    "math-template",
    "fingerprint-match",
    "stem-identical",
    "key-leak",
    "answer-phrase",
    "internal-clue",
    "manual",
)
# PRACTICE (#367 R6): rules that compare two items symmetrically: exactly two distinct ids, sorted.
SCREEN_PAIR_RULES = (
    "prompt-similarity",
    "stimulus-similarity",
    "option-multiset",
    "math-template",
    "fingerprint-match",
    "stem-identical",
)
# PRACTICE (#367 R6): rules that read one item against another: exactly two distinct ids, the
# source of the clue first, so the order is meaningful and is not sorted.
SCREEN_DIRECTIONAL_RULES = ("key-leak", "answer-phrase")
# PRACTICE (#367 R6): rules about one item alone: exactly one id.
SCREEN_SINGLE_RULES = ("internal-clue",)
# PRACTICE (#367 R6): a manual concern names one item, or two distinct items in sorted order (the
# validator rejects a descending pair, as for the symmetric rules).
SCREEN_MANUAL_RULES = ("manual",)
# PRACTICE (#367 R6): the review stages of a form record.
EVIDENCE_SCREEN_STATUS = ("no-content", "clear", "open")

# -- allocation tables of the generator (base allocation and per-form deltas) --------------------

# PRACTICE (#367 R1): Reading and Writing skill counts per module, before the form deltas. `r2`
# serves both alternatives.
RW_BASE = {
    "r1": {
        "RW-C-01": 5,
        "RW-C-02": 2,
        "RW-C-03": 1,
        "RW-I-01": 2,
        "RW-I-03": 3,
        "RW-I-02": 2,
        "RW-S-01": 3,
        "RW-S-02": 4,
        "RW-E-02": 2,
        "RW-E-01": 3,
    },
    "r2": {
        "RW-C-01": 4,
        "RW-C-02": 2,
        "RW-C-03": 1,
        "RW-I-01": 2,
        "RW-I-03": 3,
        "RW-I-02": 2,
        "RW-S-01": 4,
        "RW-S-02": 3,
        "RW-E-02": 3,
        "RW-E-01": 3,
    },
}
# PRACTICE (#367 R1): per form and module, the change to a skill count. Each form moves one item
# between two skills of a domain, in two domains.
RW_DELTA = {
    1: {},
    2: {"r1": {"RW-I-01": -1, "RW-I-02": +1}, "r2": {"RW-E-01": -1, "RW-E-02": +1}},
    3: {"r1": {"RW-C-01": -1, "RW-C-02": +1, "RW-S-01": +1, "RW-S-02": -1}},
    4: {"r2": {"RW-I-02": -1, "RW-I-03": +1, "RW-S-01": -1, "RW-S-02": +1}},
    5: {"r1": {"RW-I-01": +1, "RW-I-03": -1}, "r2": {"RW-C-01": -1, "RW-C-03": +1}},
}
# PRACTICE (#367 R4): the domain pair of r1's pretest slots, per form; r2 takes the other two, so a
# path has one pretest in each Reading and Writing domain.
RW_PRETEST_DOMAINS = {
    1: ("RW-C", "RW-S"),
    2: ("RW-I", "RW-E"),
    3: ("RW-C", "RW-E"),
    4: ("RW-I", "RW-S"),
    5: ("RW-C", "RW-I"),
}

# PRACTICE (#367 R1): Math skill counts per module. A and AM list the count of each skill 01..;
# PDA and GT list the skill numbers present, once each.
M_BASE = {
    "m1": {
        "M-A": [1, 2, 2, 2, 1],
        "M-AM": [2, 2, 1, 2],
        "M-PDA": [1, 2, 3, 4],
        "M-GT": [1, 2, 3],
    },
    "m2": {
        "M-A": [2, 1, 1, 1, 2],
        "M-AM": [3, 2, 1, 2],
        "M-PDA": [5, 6, 7],
        "M-GT": [1, 2, 3, 4],
    },
}
# PRACTICE (#367 R1): per form and module, domain entries that replace the base.
M_FORM = {
    1: {},
    2: {
        "m1": {"M-PDA": [2, 3, 5, 6], "M-GT": [2, 3, 4]},
        "m2": {"M-A": [1, 2, 1, 1, 2], "M-PDA": [1, 4, 7]},
    },
    3: {
        "m1": {"M-PDA": [1, 4, 5, 7], "M-GT": [1, 3, 4]},
        "m2": {"M-A": [2, 1, 1, 2, 1], "M-AM": [2, 3, 1, 2], "M-PDA": [2, 3, 6]},
    },
    4: {
        "m1": {"M-A": [1, 2, 1, 2, 2], "M-PDA": [3, 4, 6, 7], "M-GT": [1, 2, 4]},
        "m2": {"M-AM": [2, 2, 1, 3], "M-PDA": [1, 2, 5]},
    },
    5: {
        "m1": {"M-AM": [2, 1, 2, 2], "M-PDA": [1, 2, 5, 7]},
        "m2": {"M-PDA": [3, 4, 6]},
    },
}
# PRACTICE (#367 R4): the domain pair of m1's pretest slots, per form (the first is the SPR one);
# m2 takes the other two. Math has exactly one SPR pretest, in m1.
M_PRETEST_DOMAINS = {
    1: ("M-A", "M-PDA"),
    2: ("M-AM", "M-GT"),
    3: ("M-A", "M-GT"),
    4: ("M-AM", "M-PDA"),
    5: ("M-A", "M-AM"),
}
