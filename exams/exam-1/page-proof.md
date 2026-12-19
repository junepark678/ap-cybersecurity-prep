# Practice Exam 1 print proof

Pilot inspection at 150 dpi. The first layout proof used 90623d5. All seven A4
documents passed both render checks. The two later changes to the draft gate
and verification code leave the printed material unchanged. No item, option,
source, scoring rule or key was edited during layout. No manual break was needed.

| Document | Pages inspected | Checks |
| --- | --- | --- |
| Section I | 1–20 | All 60 stems and choice groups, 52 numbered log entries, four figures and five sets. Continuation headers match the preceding footers. |
| Section II | 1–19 | Six sources, 14 prompts, part labels, writing space and row references. |
| Answer sheet | 1 | Rows 1–60 and four choices in each row. |
| Answer key | 1–2 | All 60 answers, skill and objective fields compared with the records. |
| Explanations | 1–15 | Every answer and its explanation, including page boundaries and technical terms. |
| Scoring guidelines | 1–7 | All 14 criteria and 63 evidence references checked against the written question. |
| Score worksheet | 1 | Formula, worked examples and available writing space. |

## Layout changes

The first proof showed small figure labels and hard breaks within evidence.
The revised renderer preserves proportions with a 70 mm figure height limit.
It moves complete log fields to continuation lines and keeps long digests together.
Section I pages 1, 6–10, 16–18 and 20 and Section II pages 1, 4 and 5 were
inspected again. The other 52 page images were byte-identical.

A final adjustment to 88 monospaced characters changed Section I pages 1, 8
and 18 and Section II pages 1 and 5. Reinspection confirmed the eight failure
counts on I 8 each stay on their own record line. Row numbers, arrows, filenames
and addresses remain legible. Physical prints and student timing remain untested.

## Cross-exam revisions

The render at `e64431c` passed the render checks and checksum verification.
Q4 now contains eight entries, bringing the Section I log total to 56.
Of 65 images, 58 matched the previous proof byte for byte. A fresh inspection
of the following seven images against the records found no clipping, missing
text, row misalignment or misleading line breaks.

| Pages | Checks |
| --- | --- |
| Section I 2 | Eight numbered entries for Q4 and all four options fit. |
| Section I 8–9 | The controller log, score rows, Q24 and Q25 stay legible across the continuation. |
| Section I 18 | The file activity and revised monitoring decision remain readable. |
| Explanations 1, 6, 13 | The explanations for Q4, Q24–25 and Q53 agree with the new evidence and answer letters. |

The next render at `d3605e8` passed both render checks and checksum verification.
The record changes affected seven more images. The remaining 58 matched the
`e64431c` render byte for byte. A second independent inspection checked the
following pages at 150 dpi.

| Pages | Checks |
| --- | --- |
| Section I 12–13 | Q36 names and choices match. The four headers and three permission rows for Q39 align. |
| Section I 20 | All ten Q59 log rows keep the correct account, address and port together. |
| Explanations 9–10 | Q36 maps the participants correctly. Q39 tests both catalog entry and review timing. |
| Explanations 14–15 | The Q59 address pattern and Q60 terminal evidence match the printed questions. |

Section I page 13 and explanations page 15 have short final lines. The text
remains legible within its choice and no clipping was found.

## Answer cues

The duplicate report flagged the word “authority” in Q16 and Q56. The first
question concerns a caller's influence. The second uses purchasing authority
in an alternative. Neither supplies the other's decision. The written response
comparison found no direct answer in the 60 multiple-choice records.

The cross-exam review is still open. Repeat these checks on any revised pages
and refresh the record hashes before submitting the pilot to council.

## Later change (batch round 1)

On 2026-12-20, issue #53 revised Q24, Q34, Q59 and Section II S2 row 6
and D(ii) for the first batch review. The container render of the same
content as `4282517` passed all render checks. Page counts are unchanged:
Section I 20, Section II 19, explanations 15 and scoring guidelines 7.
Compared with the render at `9628c80`, the changed pages are Section I 8,
12 and 20, Section II 2, scoring guidelines 5 and explanations 6 and 8–15.
The explanation pages changed through reflow after the edits to Q24, Q34
and Q59. Section I 8 still opens the Q24–26 set with its log and table, and
page 12 continues the Q32–34 set under its header. Inspection at 60 dpi
found no overflow, clipping or stranded set member. The other pages match
the earlier render. Current page hashes are in `build/exam-1/pdf/pages.json`.

## Later change (batch round 2)

On 2026-12-20, issue #53 revised Q22, Q24 and source rows 4 and 6 of the
Q24–26 set for the second batch review. The container render of `2b8432f`
passed all render checks. Page counts are unchanged: Section I 20, Section
II 19, explanations 15 and scoring guidelines 7. Compared with the page
inventory of the last recorded review, the changed pages are Section I 7
and 8 and explanations 5 and 6. Q22 keeps its stem and four choices on
Section I 7. Section I 8 still opens the Q24–26 set with its log and table,
and Q25 and Q26 continue on page 9 under the set header. Inspection at
60 dpi found no overflow, clipping or stranded set member. Current page
hashes are in `build/exam-1/pdf/pages.json`.

## Later change (batch-opus-r1-05)

On 2026-12-20, issue #53 moved Q24 from the jamming indicator (3.5.E.2) to
locating a look-alike network by triangulation (3.5.E.1). The Q24–26 set
introduction and log rows 1–6 now give one broadcast's signal readings from
three access points in two scans, the test notice moved from row 9 to row 7
and Q25 names row 7. The container render of `c40273a` passed all render
checks. Page counts are unchanged: Section I 20, Section II 19, explanations
15 and scoring guidelines 7. Compared with the render of `c1f2d28`, the
changed pages are Section I 8 and 9 and explanations 6. Section I 8 still
opens the Q24–26 set with its log and table and holds Q24 whole, and Q25
and Q26 continue on page 9 under the set header. Inspection at 110 dpi found
no overflow, clipping or stranded set member. Current page hashes are in
`build/exam-1/pdf/pages.json`.

## Later change (Astra round 11 fix)

On 2026-12-20, issue #53 added one sentence to the source introduction for Questions 24–26: a closer access point gets a stronger reading. It also reworded Q24's evidence and explanation to rest on that assumption. The container render passed all render checks with unchanged page counts. The changed pages are Section I 8 and explanations 6. The set still opens on page 8 with Q24 complete, and inspection at 70 dpi found no overflow.
