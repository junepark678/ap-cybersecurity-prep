# Response and scoring rules

## Verified facts

Status checked 2026-12-21. See [sources.md](sources.md) for source editions and
locators.

### Response formats

- Reading and Writing items and Math multiple-choice items each have four
  options. About 75% of Math items are multiple choice; the rest use
  student-produced responses (SPR).
- An SPR answer is typed into a response field. More than one numeric response
  can be mathematically valid for an item, although a student enters one.
- Entry rules:
  - Limit: five characters, or six when the entry begins with a minus sign.
  - Count the decimal point, minus sign, and fraction slash as characters.
  - Use an integer, decimal, or fraction; mixed numbers, commas, and percent
    signs are disallowed.
  - Fractions must fit the limit; equivalent values are accepted.
  - The official directions say nothing about spaces; rejecting them is a
    local assumption.
- If a decimal answer is longer than the available space, enter as many digits
  as fit, either truncated or rounded. No item instruction is needed to allow
  either form.

Invented examples (not source examples):

| Case | Mathematical answer | Entry | chars | Result |
|---|---:|---:|---:|---|
| Fraction | 3/8 | `3/8` | 3 | accepted |
| Truncated decimal | 4.37682 | `4.376` | 5 | accepted |
| Rounded decimal | 4.37682 | `4.377` | 5 | accepted |
| Too-short decimal | 4.37682 | `4.37` | 4 | rejected |
| Mixed number | 1.5 | `1 1/2` | 5 | rejected |
| Negative answer | -12.34 | `-12.34` | 6 | accepted |

### Official score reporting

- SAT total score range: 400–1600.
- Reading and Writing section range: 200–800.
- Math section range: 200–800.
- The total is the sum of the two section scores.
- Official section scores are not simple raw-correct counts. College Board
  accounts for item difficulty and the adaptive design when producing scores.
- Score reports show approximate domain-level performance information, not a
  separate official score for each of the eight domains.

## Local practice assumptions

- Authors store the exact value and any fraction form for each SPR item. The
  local grader derives the valid truncated and rounded decimal entries from
  that value; authors do not enumerate those forms. Apply the entry grammar
  and character limits above.
- Score each local item as 1 for a correct response and 0 otherwise. Do not
  claim that summing these points reproduces the official scaled score.
- Report local raw results by section and optionally by domain, clearly
  labeled as practice diagnostics. Do not derive an official 400–1600 score
  absent a validated, licensed conversion table and calibration process.
- Save and restore a student’s response when moving among questions inside
  the active module. Once the student submits or the local timer expires,
  freeze that module and preserve its answers.

## Unresolved implementation questions

- Decide through the SAT tech issue how closely the local SPR text-entry
  control should emulate the official entry field and its answer preview.
- The exact public score conversion for any live form is unavailable. Official
  score equivalence, route thresholds, and score precision cannot be
  reproduced from this specification.
- The local grader compares exact values and accepts any fitting truncated or
  rounded decimal representation of a long answer, whether or not the item
  requests rounding.
