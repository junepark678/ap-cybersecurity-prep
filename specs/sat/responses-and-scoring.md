# Response and scoring rules

## Verified facts

Status checked 2026-12-21. See [sources.md](sources.md) for source editions and
locators.

### Response formats

- Most items are four-option multiple choice. In Math, approximately 75% are
  multiple choice and the remainder use student-produced responses (SPR).
- An SPR answer is typed into a response field. More than one numeric response
  can be mathematically valid for an item, although a student enters one.
- The entry limit is five characters for a positive answer and six for a
  negative answer; the decimal point and minus sign each count as characters.
  Accepted forms include integers, decimals, and fractions using a slash. Do
  not enter mixed numbers, commas, spaces, or percent signs. A fraction must
  fit the character limit. Equivalent mathematical forms are accepted.
- If a decimal answer is longer than the available space, enter as many digits
  as fit, either truncated or rounded. The question need not specify which.

Invented examples (not source examples):

| Case | Mathematical answer | Entry | chars | Result |
|---|---:|---:|---:|---|
| Fraction | 3/8 | `3/8` | 3 | accepted |
| Truncated decimal | 3.1415926 | `3.141` | 5 | accepted |
| Rounded decimal | 2.71849 | `2.718` | 5 | accepted |
| Too-short decimal | 0.625 | `0.6` | 3 | rejected |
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

- Store each valid equivalent SPR response for an item. Apply the official
  entry grammar, length and rounding rules above.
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
  control should emulate the official visual grid. Numeric acceptance rules
  are specified here; copied visual details are out of scope.
- The exact public score conversion for any live form is unavailable. Official
  score equivalence, route thresholds, and score precision cannot be
  reproduced from this specification.
- The official directions do not specify a generalized floating-point
  tolerance. Compare using exact equivalence unless the item explicitly
  requires rounding or truncation; then apply the requested precision.
