# Calculus wall certification · Astra X · round 1 · [#353](https://github.com/junepark678/ap-cybersecurity-prep/issues/353)

**2026-12-21 · ROOM-DIRTY-AUDIT · main `b7f16348bc0d43457b572f68f1919f34af2bfa71`**

| Key | Path | Git blob | Independent result |
|---|---|---|---|
| D | `specs/calculus/bc-draft.md` | `e120c2b5470675ebd4454f6cbedbb1e1ff866289` | RETURNED FOR SANITIZATION |
| T | `specs/calculus/bc-tech.md` | `d7976c7c298ce642587b221613d846a6dde0f329` | CERTIFIED |

D has one blocking finding about the evidence for shared free-response questions. Neither file failed the expression or asset check. T's result covers the assigned comparison sources, with the policy limitation below.

## Method and editions

I read both Git blobs in full at the stated commit, independently of the earlier PR review. D and T followed by line numbers refer to those blobs. The entire Calculus tree consists of two ordinary UTF-8 Markdown files, 10,258 and 4,872 bytes respectively. I inspected the contents and link destinations for extracted passages, prompts, worked examples, scoring samples, embedded media, hidden markup, code, CSS and prohibited files. None was present. I processed the references in memory and executed no reference code.

I used the following College Board sources on 2026-12-21. CED page numbers below are printed numbers unless marked PDF.

- [AB exam](https://apcentral.collegeboard.org/courses/ap-calculus-ab/exam) and [BC exam](https://apcentral.collegeboard.org/courses/ap-calculus-bc/exam), including the 2026–27 announcement on each page. Both point to the same two PDFs below.
- [Fall 2026 clarifications](https://apcentral.collegeboard.org/media/pdf/ap-calculus-ab-bc-course-and-exam-description-clarifications.pdf) (N), pp. 1–2. N p. 2 supersedes the earlier I-A 30 items in 60 minutes and I-B 15 in 45. The announcement dates the change to May 2027. D 9–19, 132–135 and T 10–13, 76–81 consistently use the revised values.
- [Course and exam description](https://apcentral.collegeboard.org/media/pdf/ap-calculus-ab-and-bc-course-and-exam-description.pdf) (CED), 230 PDF pages, SHA-256 `fd571cdc252c24d33a75ed556ee20d9261ef1ad3dbb718d0caf78acecc8253ca`. The cover gives Fall 2020 as the effective date. The PDF keywords identify 07/2026. The revised technology section on p. 8, accommodation paragraph and new counts on p. 198 match N pp. 1–2. I visually checked the exam table and FRQ description on PDF pp. 203 and 206.

**Scope limit.** T 13–17, 76–78, 86 trace the two-handheld limit and related exam-day rules to the live calculator policy, dated by access on 2026-12-21. The separate policy and course landing pages were outside the assigned comparison set. I checked their citation records only. The part restrictions can be checked directly on both exam pages. I make no independent source-text or accuracy claim for the policy-only details, including built-in availability, handheld allowance, sharing and opting out.

## Expression measurements

I compared the complete Markdown, including URLs, and separately the bodies before source provenance (D 1–129, T 1–73). I used Unicode NFKC, case folding and consecutive ASCII letter/digit runs as tokens. I compared contiguous tokens across line wraps, within each PDF page in Poppler layout, raw and default reading orders, and against each exam page's HTML text excluding scripts, styles, SVG, templates and noscript elements. The maximum is over all matches. Six-token counts deduplicate identical sequences across all sources and extraction orders.

| File and extent | Tokens | CED maximum | N maximum | AB maximum | BC maximum | Distinct matching six-token sequences |
|---|---:|---:|---:|---:|---:|---:|
| D full | 1,551 | 12 | 9 | 10 | 10 | 18 |
| D body | 1,275 | 8 | 4 | 4 | 4 | 8 |
| T full | 704 | 12 | 9 | 10 | 10 | 13 |
| T body | 524 | 8 | 8 | 6 | 6 | 5 |

- D 137–138 and T 79–80 match the CED title and effective date on PDF pp. 1–2. D 147 and T 87 also contain the document title in a URL. Its file extension supplies the tenth token against the exam links. D 133–134 identifies the announcement by name.
- All eight D body six-token matches come from D 38, 44 and 45, corresponding to unit numbers, standard topic names and numerical ranges on CED pp. 15 and 199. D 38 and 45 tie at eight. At D 22–26 the four-token exam-page match is a list of function types. The two classification lists, FRQ task balance and minimum context count are compressed facts. D 57–78 groups skills by code. D 60 shares a four-word mathematical communication instruction with skill 4.A on p. 12 within a combined summary of five skills.
- T 67–68 shares eight tokens with CED p. 198 and N p. 2 identifying the student population in conventional accessibility language. The remaining two six-token matches are FRQ part names, counts and minutes at T 11–13 against the exam pages. T 22–37 reduces the operations and written-work rules on CED p. 8 to functional requirements and omits the examples.
- I checked the surrounding passages for sentence-by-sentence tracking, including the hybrid workflow (D 9–11), FRQ coverage, skill summaries, calculator functions and accommodations (D 124, T 67–72). I found no imported expressive sentence, sustained close paraphrase or copied instructional sequence.

## Fact sample and numerical provenance

D 130–148 and T 74–87 record the consultation date, exam cycle and effective CED date. The table maps numerical claims to their evidence. Counts in project interaction lists are local design choices. The two sums for score shares use the published rounded percentages.

| # | Lines | Evidence | Result |
|---|---|---|---|
| 1 | D 9–11, 112–114 | AB and BC overviews and dates | Pass. May 10, 2027 for both. Digital MCQ and FRQ display, handwritten FRQ responses. |
| 2 | D 15, T 12 | AB, BC, N p. 2, CED p. 198 | Pass. I-A 29 in 62 minutes, 35%, calculator barred. |
| 3 | D 16, T 10–11 | AB, BC, N p. 2, CED p. 198 | Pass. I-B 13 in 38 minutes, 15%, graphing required. |
| 4 | D 17, 21–22, T 11 | AB, BC, CED p. 198 | Pass. II-A 2 in 30 minutes, 16.7%, graphing required. |
| 5 | D 18, 21–22, T 12–13 | AB, BC, CED p. 198 | Pass. II-B 4 in 60 minutes, 33.3%, calculator barred. |
| 6 | D 15–21 | AB, BC, CED p. 198 | Pass. 42 MCQ in 100 minutes and 6 FRQ in 90 give 190 working minutes. Each section contributes 50%, totaling 100%. |
| 7 | D 22–26 | AB and BC format, CED pp. 200–201 | Pass. Function and representation categories, rough task balance and at least two contextual FRQs. |
| 8 | D 26–29, 139–140 | CED pp. 198–201, N p. 2, AB and BC announcements | Count and AB domain pass. Current-edition status fails X1. |
| 9 | D 33–41 | CED pp. 15, 199 | Pass. Units 1–4 have AB ranges 10–15, 10–15, 5–10, 10–15 percent. BC has 5–10 percent each. |
| 10 | D 42–45 | CED pp. 15, 199 | Pass. Units 5–8 have AB ranges 15–20, 15–20, 5–10, 10–15 percent and BC ranges 10–15, 15–20, 5–10, 5–10 percent. |
| 11 | D 46–50, 85–86 | CED pp. 15, 26, 199 | Pass. AB has eight units. BC adds 9 and 10 at 10–15% and 15–20% of MCQ. |
| 12 | D 52–66 | CED pp. 12–13, 26 | Pass. Three families CHA, LIM, FUN, four practices and distinct topic, understanding, objective and knowledge codes. |
| 13 | D 68–78 | CED p. 12 | Pass. Skill groups span 1.A–F, 2.A–E, 3.A–G and 4.A–E. Excluded skills are 1.A, 1.B, 3.A. |
| 14 | D 80–87 | CED pp. 59, 82, 150, 166, 172–173 | Pass. FUN-3, CHA-3 and CHA-5 each have shared and BC-specific applications. |
| 15 | D 89–90 | CED p. 200 | Pass. MCQ practices 1–3 have 50–70%, 15–30%, 10–20%. Practice 4 is excluded. |
| 16 | D 90–93 | CED p. 201 | Pass. FRQ practices 1–4 have 35–60%, 10–20%, 35–60%, 10–25%. |
| 17 | D 97–101 | CED pp. 164, 166–174, 178–179 | Pass. Unit 9 covers parametric, vector and polar work. Unit 10 covers series, tests, approximation and convergence ranges. |
| 18 | D 101–105 | CED pp. 123–125 | Pass. BC-only 6.11–6.13 map to FUN-6.E, FUN-6.F and LIM-6.A. The 6.12 check concerned linear nonrepeating factors. |
| 19 | D 82–87, 103 | CED pp. 134–136, 140 | Pass. BC-only 7.5 and 7.9 cover Euler and logistic work. FUN-7.C.4 illustrates the narrower boundary within a shared objective. |
| 20 | D 103–106 | CED p. 159 | Pass. 8.13 maps to BC-only CHA-6.A for planar length. |
| 21 | T 19–32, 48–55 | CED p. 8 | Pass. Four required operations cover windowed plotting, numerical roots, derivatives and definite integrals. Tables are a local addition. |
| 22 | T 34–37 | CED p. 8 | Pass. Setup and result for required operations, mathematical work for other features. |
| 23 | D 124, T 67–72 | CED p. 198, N p. 2 | Pass. Accessible technology and the request requirement are distinct from local workflow. |
| 24 | D 116–128, T 39–63 | AB and BC format, N pp. 1–2, CED p. 198 | Pass. The pages leave break, navigation and restore details unspecified. Practice skip, offline operation and implementation choices are identified separately. |

## Findings

**X1 · blocking · D 26–29, 132–140 · CED pp. 198–201, N p. 2, AB and BC announcements.** D directs drafters to treat the three shared AB-scope FRQs as unverified for 2027 because the short exam pages omit the split. Both pages link the updated CED. Its p. 198 already incorporates both May 2027 changes and its p. 201 explicitly gives the shared count alongside the FRQ practice ranges D accepts. The cover date does not identify a superseded format. No contrary edition or exception appears in the assigned sources. Treating this as an open count could produce incompatible AB and BC blueprints. This finding concerns the published structure, without assuming which individual questions will appear.

**X2 · non-blocking · D 15–18, 21–22, 89–91, 124, 132–139 · CED pp. 198–201, AB and BC format.** The part percentages and practice ranges are accurate and traceable to the dated CED. The exam pages give section totals only. The provenance page list omits pp. 198 and 200, which supply the individual part weights and MCQ practice ranges respectively. D 124 points to p. 198 for accommodations. This makes the numerical evidence harder to locate but leaves no competing numerical values.

This is one independent review. Any changed file requires fresh certification at its new main revision. The gate owner reconciles both reports and records the main blobs and decisions in the wall log.
