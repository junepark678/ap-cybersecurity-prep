# Response and scoring rules

## Verified facts

Status checked 2026-12-21. See [sources.md](sources.md) for source editions and
locators.

### Response formats

- Most items are four-option multiple choice. In Math, approximately 75% are
  multiple choice and the remainder use student-produced responses (SPR).
- An SPR answer is typed into a response field. More than one numeric response
  can be mathematically valid for an item, although a student enters one.
- The current public SPR overview establishes a typed response field and that
  multiple answers may be correct. It does not specify the complete current
  digital input grammar, character/precision limits, or equivalence algorithm.

Do not import historic paper answer-grid constraints as facts about the
current digital input. Until the current digital entry contract is verified,
the validation behavior below is explicitly a local practice assumption.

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

- Store a single canonical expected numeric value for each SPR item. Permit
  equivalent integer, reduced fraction, or finite decimal forms when their
  mathematical values are exactly equal; do not accept tolerance-based
  rounding unless the item explicitly gives a rounding instruction.
- If the prompt explicitly requests rounding, compare against the requested
  rounded result using the stated place/value. If none is stated, require an
  exact value. Use authored examples with invented numbers to test this rule.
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
- The current public web overview does not settle digital SPR treatment of
  negative values, notation syntax, leading/trailing zeros, rounding tolerance,
  fraction syntax, or entry length. Confirm these from a current first-party
  instruction source before claiming compatibility; otherwise retain the
  clearly labeled local acceptance policy.
