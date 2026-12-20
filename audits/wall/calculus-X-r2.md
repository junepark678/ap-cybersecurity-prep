# Calculus wall certification · Astra X · round 2 · [#353](https://github.com/junepark678/ap-cybersecurity-prep/issues/353)

**2026-12-21 · ROOM-DIRTY-AUDIT · [PR #421](https://github.com/junepark678/ap-cybersecurity-prep/pull/421) · commit `a498913799170a697b969444befeb76971f1bc90`**

| Key | Path | Git blob | Independent result |
|---|---|---|---|
| D | `specs/calculus/bc-draft.md` | `54380310be1122e945a44ec26451636cd002910e` | RETURNED FOR SANITIZATION |

**PR review verdict · CHANGES · X3.** The eight round-one concerns are resolved. A new citation attributes a revision notice to the wrong document page in two places. The expression and asset checks pass.

## Method and editions

I read all 154 lines of D at the pinned commit (10,709 bytes of UTF-8 Markdown) and compared it with `b7f16348`. D numbers below refer to the pinned lines. The PR head matched the pinned commit. The three-dot diff from `417c6c23` changes only D, with 22 insertions and 16 deletions. I checked the links, markup and surrounding prose as well as the changed passages. I found no imported prompts, examples, scoring material, code, styles, media or hidden content. The angle-bracket fields at D 64–66 are identifier placeholders.

I checked the [AB exam page](https://apcentral.collegeboard.org/courses/ap-calculus-ab/exam), [BC exam page](https://apcentral.collegeboard.org/courses/ap-calculus-bc/exam) and [course and exam description](https://apcentral.collegeboard.org/media/pdf/ap-calculus-ab-and-bc-course-and-exam-description.pdf) (CED) on 2026-12-21. Both pages link the same 230-page CED, SHA-256 `fd571cdc252c24d33a75ed556ee20d9261ef1ad3dbb718d0caf78acecc8253ca`, identical to the [round-one copy](calculus-X-r1.md). Page numbers are printed unless marked PDF. I inspected PDF pp. 2 and 7 visually for X3. I processed reference content in memory without executing reference code.

The two exam pages distinguish their update link from the CED link. For the separate clarification document I rely on the edition record in round one. This round's overlap measurements cover only the CED and the two exam pages. D 151–152 and 154 are citation records for course pages and calculator policy outside that comparison set.

## Round-one ledger

| ID | Status | Lines | Evidence and disposition |
|---|---|---|---|
| X1 | Resolved | D 27–29, 141–145 | CED p. 201 gives three shared questions out of six within AB scope. Both exam pages link this edition for the May 2027 format. D now uses that count. |
| X2 | Resolved | D 21–23, 90–92, 141–143, 153 | The provenance now includes pp. 198 and 200 for part shares and MCQ practice weights, alongside p. 201 for FRQ practice weights and the shared count. |
| F1 | Resolved | D 15–23, 141–143 | The revised p. 198 table supports 35%, 15%, 16.7% and 33.3% of the total score. Each section sums to 50%. |
| F2 | Resolved | D 27–29, 141–145 | The qualification that kept the shared count open is gone. CED p. 201 supports the published structure without identifying individual questions. |
| F3 | Resolved | D 126 | D attributes the accessibility provision to the 2026 revision. CED p. 198 (PDF p. 203) confirms the technology and request requirement. Round one traces the change to the separate clarification document, p. 2. |
| F4 | Resolved | D 134–143, 153 | The effective date on the cover and copyright year on p. ii now distinguish the 2026 build from its original effective date. The PDF keywords give 07/2026. X3 concerns the additional claim about the contents of p. 2. |
| F8 | Resolved | D 33–48, 54–61 | D identifies the official titles it uses as identifiers. All four practice names and the unit labels for 1, 7, 8 and 10 match CED pp. 12 and 199 after normalization. Other unit rows summarize content. The practice interpretations are separate. |
| F9 | Resolved | D 98–100 | CED pp. 164, 168 and 170 confirm both additions. Topic 9.3 covers parametric arc length (CHA-6.B) and 9.5 covers vector integration (FUN-8.A). |

## Expression measurements

I used NFKC, case folding and runs of ASCII letters or digits. I measured the longest contiguous matches across line wraps within each CED page in Poppler layout, raw and default orders, and within each exam page's HTML text excluding scripts, styles, SVG, templates and noscript. Six-token counts deduplicate sequences across sources and extraction orders. Added lines are the seven separate runs D 21–23, 27–29, 34–35, 98–100, 126, 138–146 and 153. I did not join disjoint runs.

| Extent | Tokens | CED maximum | AB maximum | BC maximum | Distinct matching six-token sequences |
|---|---:|---:|---:|---:|---:|
| D full, including URLs | 1,620 | 9 | 10 | 10 | 15 |
| D body, 1–131 | 1,275 | 8 | 4 | 4 | 8 |
| All added lines | 339 | 9 | 10 | 10 | 5 |
| Added body lines | 172 | 4 | 3 | 3 | 0 |

- D 139 and 153 account for every added match of six or more tokens. The CED title supplies nine tokens and the exam-page link includes the file type. The unchanged announcement title at D 135–136 also matches both exam pages.
- The eight body matches of six or more tokens all come from unchanged unit numbers, titles and weight ranges at D 39, 45 and 46 (CED pp. 15, 199). D 39 and 46 tie at eight.
- The added body maximum is conventional accessibility terminology at D 126 (CED p. 198). D 27–29 peaks at three tokens and D 98–100 at two against the CED. I compared the passage structure around the shares, FRQ mix and common count, unit scope, accessibility and edition record. I found no copied sentence or sentence-by-sentence paraphrase.

## Fact sample and numerical provenance

| Lines | Evidence | Result |
|---|---|---|
| D 9–23, 112–116 | Both exam pages and CED p. 198 | Pass. May 10, 2027, hybrid delivery and handwritten FRQs. The 29 and 13 MCQs take 62 and 38 minutes. The 2 and 4 FRQs take 30 and 60. Total working time is 190 minutes. Calculator rules agree in all four parts. |
| D 23–29, 90–94 | Both exam formats and CED pp. 200–201 | Pass. Function and representation classes, task balance and minimum of two contextual FRQs agree. MCQ ranges are 50–70%, 15–30%, 10–20% with practice 4 excluded. FRQ ranges are 35–60%, 10–20%, 35–60%, 10–25%. |
| D 33–51, 53–79 | CED pp. 2, 12–15, 26, 199 | Pass. Optional sequence, eight AB and ten BC units, all 18 applicable MCQ ranges, identifier levels and exclusions 1.A, 1.B and 3.A agree. |
| D 81–88, 98–108 | CED pp. 59, 82, 123–125, 136, 140, 150, 159, 164, 166, 168, 170, 172–173, 178–179 | Pass. Shared families have distinct BC-only objectives or knowledge. Topics 6.11–6.13, 7.5, 7.9 and 8.13 and the Unit 9 and 10 summaries agree at the stated level. |
| D 118–130 | Both exam pages and CED p. 198 | Pass. The exam pages leave the specified navigation, break and calculator restoration details open. Local choices remain separate from the accommodation requirement. |
| D 134–146, 153 | Both announcements, CED cover, pp. i, ii, 2, 198, 200–201 | The cycle, revision year and exam evidence agree. The additional page attribution fails X3. |

## New findings

**X3 · blocking · D 139–141 and 153 · CED printed p. 2 (PDF p. 7), pp. i–ii (PDF pp. 2–3), both exam-page announcements.** D twice locates a Fall 2026 clarification notice on printed p. 2 of the linked CED. That page covers course approval and program development. PDF p. 2 is a title page with a general update reminder. Neither contains the claimed notice. The exam pages link a separate clarification document, identified in round one as N, whose p. 2 addresses the changes. The error sends a reviewer checking the edition to an unrelated page and conflates two publications. Both occurrences need accurate source attribution before certification. The revised score shares, accessibility provision and common count themselves stand.

This independent result covers the PR blob only. The clean-room protocol requires certification at the applicable main commit before release through the wall.
