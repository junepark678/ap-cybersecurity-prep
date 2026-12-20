# Response and scoring rules

## Verified facts

Status checked 2026-12-21. See [sources.md](sources.md) for source editions and
locators.

### Response formats

- Most items are four-option multiple choice. In Math, approximately 75% are
  multiple choice and the remainder use student-produced responses (SPR).
- An SPR answer is typed into a response field. More than one numeric response
  can be mathematically valid for an item, although a student enters one.
- The official entry has a maximum of five characters for positive values and
  six for negative values, with the minus sign using one character. Accepted
  forms include integers, decimals, and fractions using a slash. Do not enter
  mixed numbers, commas, spaces, or percent signs. A fraction must be reduced
  enough to fit the entry limit. Equivalent mathematical forms are accepted.
- If an exact value cannot fit, a decimal may be rounded or truncated to four
  decimal places, provided the entered value rounds to the required answer at
  the precision requested by the item.

Invented examples (not source examples): with answer 3/8, `0.375` and `3/8`
are accepted; `0.37` is rejected when exact equality is required. With answer
`-2.5`, `-5/2` is accepted; `-02.5` is rejected for exceeding the negative
character limit. With an instruction to round to the nearest hundredth and
answer 4.27, `4.2667` is accepted and `4.2649` is rejected. Truncating the
invented value 7/6 to four decimal places gives `1.1666`, equivalent at the
requested hundredth place to `1.17`.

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
