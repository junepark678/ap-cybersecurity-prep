# App expression re-audit · #101 · rc-2

**Astra · ROOM-DIRTY-AUDIT · independent post-build comparison**

Base `7d99232099c106c4e770f6740fe7d392dbb2a47d` → integration `d598909801a5a26adf756d07d6b09a9ea52c7618`. Audit HEAD before inspection and after comparison, before the report commit, was the integration commit in both checks. Only the three reports are committed.

`S` means `/tmp/claude-1000/-home-june-ap-cy/d4bdb68c-0949-4167-9f7b-754db5d2e322/scratchpad`. Line numbers refer to the integration commit unless marked base. R1–R5 and Constraint 7 apply. I classify similarity and leave legal decisions to the owner.

**0 blocking, 0 should-review, 0 notes.** #316 F-01 resolved. All five changed catalogue entries pass the expression check.

## Sources and method

I inspected the full `app/src` delta and checked all changed app files for other user-visible additions. References are the 20 screen PNGs in `S/bluebook-refs/` and `S/discovery-bluebook-ui.md` (U) and `S/discovery-bluebook-flow.md` (F). The other 11 PNGs are isolated clone icons, outside sentence comparison. I used the rc-1 Tesseract English passes at native size, segmentation 6 and 11, piping results to memory without copying images. I split lowercase text on all non-ASCII-alphanumeric separators and measured the longest contiguous word run within a single pass or note. No stemming or cross-file joining. I separately checked communicative function, sentence structure and ordered content words. OCR can miss small text. F:61 provides the direct caption evidence.

## Expression decisions

Locations in `app/src/text/catalogue.ts`. Screen names omit `.png`. Witnesses show where a maximum occurs, which can differ from the closest functional comparison.

| Line and key | Words | OCR max and witness | Note max and witness | Class | Assessment |
|---|---:|---|---|---|---|
| 26 `saveCaption` | 7 | 1 · `official-quickstart-choose-practice` | 2 · U:28, F:8 | original | “We keep your work as you type.” The only common word with the actual toolbar caption at F:61 is a possessive. The new sentence names the agent and ties retention to typing. |
| 173 `completionSaved` | 6 | 1 · `official-quickstart-all-finished` | 2 · U:260, F:52 | generic | A terse local-storage result. The two-word overlap names what was saved. |
| 238 `attemptClockRunning` | 9 | 1 · `official-quickstart-all-finished` | 2 · U:195, F:44 | original | Describes a countdown tied to one attempt. Only a short connective overlaps. |
| 494 `helpToolsBody` | 40 whole / 12 changed | 3 whole · `ap-csp-question-view`, 2 changed · `ap-csp-directions-open` | 4 whole · U:194, 2 changed · U:126 | original | The two outer sentences are unchanged. The longer hits belong to the review label and page reference. The middle sentence describes the visible action in its own words. Compare F:83 and U:128–137. |
| 584 `exitClock` | 16 | 2 · `ap-csp-unscheduled-break-modal` | 2 · F:34, U:61 | original | The shared conditional opening is generic. The rest explains how elapsed time affects a section limit. |

The rc-1 Astra inventory recorded line 26 as generic with maxima 1 and 2. The filed F-01 concern was the correspondence of content words in the same position. Against F:61 specifically, the base caption had a two-word opening and three corresponding content stems in order. The new one has a one-word maximum and **0/3** of those stems. The broader maxima stayed unchanged because of incidental hits elsewhere. No change to the failure message. The new caption is present in `specs/ui/decisions.md:191` and `specs/ui/flow-tools-section-2.md:291`. A repository search outside audits and reviews found no old caption. `app/e2e/flow-coverage.spec.ts:374` now references the catalogue instead of duplicating a sentence. The new PNG test description is developer-only.

## Mark search and boundary

Case-insensitive search for College Board (including joined and hyphenated forms), standalone AP and Bluebook across the complete contents of all nine changed app files returned **0 hits**. No new screen assets or layouts in scope. This is a source and reference comparison. I did not run the app or test suites.

## Findings

| ID | Severity | Class | Our location | Reference location | Measurement | Sanitized description |
|---|---|---|---|---|---|---|

No open findings. Resolved items are recorded above.
