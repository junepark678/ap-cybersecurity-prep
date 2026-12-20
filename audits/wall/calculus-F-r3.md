# Wall gate BCD0.2 (#353): Calculus draft spec, certifier F, round 3

- **Commit reviewed:** `e56634acaa7930ec1d40f1d09b8cc7edaaedfdd2`, the head of branch `bcd0-2-calculus-draft-fix`.
- **Path:** `specs/calculus/bc-draft.md`. The commit changes this file only (10 insertions, 6 deletions against `a4989137`).
- **Blob:** `1f8926927e63abef64bd7af8423ac8d3936de1b5` (158 lines). The round-2 blob was `54380310be1122e945a44ec26451636cd002910e`.
- **Scope:** the text changed since `a4989137`, which is lines 34–36, 127, 141–144, 156 and 157 of the new blob. Unchanged text was not re-examined.
- **Room:** ROOM-DIRTY-AUDIT, read-only. No product file was changed. This report is the only file written.
- **Independence:** I read no other certifier's branch or report.
- **Verdict:** **CERTIFIED** at this blob. F10 and F11 are resolved. No new finding.

## References read

Both PDFs were fetched again on 2026-12-21 into a scratch folder outside the repository. Nothing from them is stored in the repository.

| Key | Reference | Identity on the day |
|---|---|---|
| CLAR | The PDF at the new URL the spec cites (line 157) | 2 pages. HTTP 200. SHA-256 begins `915d8bdfd3234810`, the same file round 2 called NOTICE. PDF created 2026-05-22. |
| CED | AP Calculus AB and BC Course and Exam Description, at the URL on line 156 | 230 pages. SHA-256 begins `fd571cdc252c24d3`, the same file as in rounds 1 and 2. |

## Ledger

| Id | Round-2 finding | Status | Evidence at `e56634ac` |
|---|---|---|---|
| F10 | A notice about the Fall 2026 clarifications was placed on CED printed p. 2, where there is none | **Resolved** | The p. 2 attribution to the CED is gone from the prose record and from the CED link line (156). Lines 141–144 and 157 now name the separate clarifications document and give its URL. The only "p. 2" left in the file (lines 127 and 157) is a page of that document. |
| F11 | The sentence said official unit titles are used; six of ten names are not official | **Resolved** | Lines 34–36 limit the claim to Units 1, 7, 8 and 10 and describe the other six as spec-created or shortened/reordered. Checked against the ten titles on CED p. 199: those four match word for word; none of the other six does. |

Round-1 ids stay as recorded in round 2. F4 (revision of the CED identified) still holds: the cover label and the 2026 copyright year remain on lines 141 and 156, and the clarifications document is now cited beside them. F8 stays closed: the changed sentence no longer mentions the practice names, and line 55 (unchanged) calls them identifiers, which is accurate.

## Fact check of the changed text

| # | Statement in the changed text | Our location | Reference location | Result |
|---:|---|---|---|---|
| 1 | Official titles are used for Units 1, 7, 8 and 10; the rest are spec-created or shortened/reordered | 34–36 | CED p. 199 | PASS |
| 2 | The cited document is titled "AP Calculus AB and BC Course and Exam Description Clarifications and Corrections" | 142–143, 157 | CLAR p. 1 heading; PDF title field | PASS |
| 3 | It is a Fall 2026 document, "effective Fall 2026" | 127, 141–142, 157 | CLAR PDF title field carries those words; p. 1 says the changes are for Fall 2026 | PASS |
| 4 | It records an added exam-overview paragraph about accessible technology for blind or visually impaired students, on p. 2 | 127 | CLAR p. 2, exam overview, first item | PASS |
| 5 | Its p. 2 records exam-information clarifications, including that paragraph | 157 | CLAR p. 2 (that section and its three items) | PASS |
| 6 | It records the clarification updates, including the added paragraph | 143–144 | CLAR pp. 1–2 | PASS |
| 7 | The CED says exam use of that technology requires an accommodation request; printed p. 198, PDF p. 203 | 127 | CED printed p. 198 (PDF p. 203), paragraph under the format table | PASS |
| 8 | CED cover says effective Fall 2020; © 2026; listed pages consulted | 141, 156 | Unchanged claims with the p. 2 clause removed; verified in round 2 | PASS |
| 9 | The CED supports the part weights, practice ranges and common-FRQ count | 144–146 | Only the word "revised" was dropped; pages verified in round 2 | PASS |

## Overlap measurements

Same definitions as round 2: both sides lower-cased and split into word and number tokens. The scripts were written again, so counts compare with the baseline given here, not with round 2's figures.

### Longest shared token runs

| Reference | Runs of 4+ tokens, whole file, old blob | Same, new blob | Longest, new blob |
|---|---:|---:|---:|
| CLAR | 5 | 8 | 12 |
| CED | 43 | 46 | 9 |

All runs of 4 or more tokens on changed lines:

| Tokens | Reference | Our location | Our text | Class |
|---:|---|---|---|---|
| 12 | CLAR | 142–143, 157 | the clarifications document's title | Citation of a document by its title |
| 9 | CLAR, CED | 142, 156, 157 | the CED's title, inside either title or the URL | Citation of a document by its title |
| 4 | CLAR, CED | 127 | "blind or visually impaired" | Conventional phrase; unchanged from rounds 1 and 2 |

The three added runs per reference are the new title citations. **Longest run in running prose in the changed text, outside titles: 4 tokens** (line 127). The next longest are 3 tokens ("about accessible technology", "an accommodation request", "exam information clarifications").

### Sentence tracking

Share of our content words that appear in the same order in the closest reference sentence ("two" is against two consecutive reference sentences).

| Our sentence | Location | CLAR one / two | CED one / two |
|---|---|---:|---:|
| Unit-title sentence | 34–35 | 0.19 / 0.19 | 0.38 / 0.44 (a contents listing; shared words are "unit" and numbers) |
| Accommodations cell, first sentence | 127 | 0.26 / 0.29 | 0.19 / 0.26 |
| Clarifications-document sentence | 141–144 | 0.43 / 0.43 (the document's own title) | 0.38 / 0.38 (the CED's title) |
| Link description | 157 | 0.24 / 0.24 | 0.24 / 0.24 |

Reading:

- **Accommodations cell (127).** The whole sentence scores below round 2's wording against the CED (0.23 / 0.32 then). Taken alone, its first clause scores 0.44 / 0.50 against the one CLAR item it reports. That clause states one fact (a paragraph on a named subject was added) in a different construction, and shares no run longer than 4 tokens. It is a citation of what the document records, not a tracking paraphrase.
- **Clarifications-document sentence (141–144).** 9 of its 21 content words are the cited title. Outside the title it shares no run of 3 or more tokens with either reference.

No changed sentence is a copy of a reference sentence, and no changed passage follows a source passage sentence by sentence. The change adds one link and no image, HTML, code block, question or example.

## New findings

None. No F12.

Observation, no id: lines 3–4 still say the file is not independently certified. That text is part of the certified blob. Editing it changes the blob and reopens the gate.

## Limits

- CED and CLAR text came from `pdftotext -layout`. Runs inside multi-column tables may be under-counted.
- Only the two PDFs were re-read this round. The live exam, course and policy pages were not fetched again, because no changed line cites them.
- I ran no test suite.

## Result

| File | Blob | Result | Blocking | Non-blocking |
|---|---|---|---|---|
| `specs/calculus/bc-draft.md` | `1f8926927e63abef64bd7af8423ac8d3936de1b5` | **CERTIFIED** | none | none new; F7 carried from round 1 |

Any change to the file reopens the gate for it.

## Checks run

- `git diff --check`: clean.
- `uv run apcy guard`: "Clean-room guard passed".
