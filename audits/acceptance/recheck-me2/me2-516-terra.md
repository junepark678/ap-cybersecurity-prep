# #516 targeted content recheck

**Verdict: prior task-pattern hold resolved for this item; no new blocking finding in this limited comparison.** Reviewer: gpt-6.1-terra (Codex), ROOM-DIRTY-AUDIT. Candidate: supplied frozen source identified as `50fbcf29906129523fd683cd0163d19df9ada656`. The supplied directory has no Git metadata, so that commit identity was not independently verified. Scope is only `bc-1-frq-b-q04`, its blueprint, the named official reference and clarifications, prior acceptance/initial-me2 reports and the prior supplement, plus available standalone print output. This is not a fresh integrated audit, a score judgment, or a review of prior solves.

## Comparison and disposition

The published slot remains `blueprints/calculus-bc/bc-1.yaml:1075`: analytic series, the same three broad ordered strands and nine point IDs. That slot alone did not settle the previous hold, which concerned three distinct one-to-one operational correspondences with [CED Q4, printed p. 215 / PDF p. 220 and scoring PDF pp. 228–229](https://apcentral.collegeboard.org/media/pdf/ap-calculus-ab-and-bc-course-and-exam-description.pdf). The prior supplement at `final-G/src/audits/acceptance/me2-414-terra-supplement.md` held the earlier integration/convergence/error combination.

- `items/calculus-bc/bc-1/bc-1-frq-b-q04.yaml:18` and `:43`: the first operation now forms the even part of a supplied series, differentiates it and multiplies by the variable. The CED's series-formation part constructs an antiderivative series. These share termwise power-series manipulation and a general term, but the construction and calculus operation differ.
- `:141`, solution `:154`, rubric `:176`: the second requires simultaneous convergence at two shifted inputs and excludes boundaries by harmonic divergence. CED Q4 A studies the interval and endpoints of one supplied series. Both use convergence and endpoints; intersection of two evaluation domains is an additional, different decision.
- `:249`, solution `:268`, rubric `:290`: the third uses a signed remainder enclosure to place a value between consecutive hundredths. CED Q4 B assesses whether a specified approximation meets a stated tolerance. Both involve two terms and alternating-series error; the requested output and two-sided directional comparison differ.

The remaining convergence and error parallels are meaningful, but the former three-way correspondence has been broken by the replacement of integration with parity filtering and differentiation, alongside the changed decisions in the other parts. The common subject and standard tests do not by themselves restore the earlier task-pattern blocker. This disposition is limited to the identified sample and does not establish independent creation or clear other potential references. The [Fall 2026 clarifications](https://apcentral.collegeboard.org/media/pdf/ap-calculus-ab-bc-course-and-exam-description-clarifications.pdf), pp. 1–2, contain no change directing this particular combination.

The solution and rubric reflect the new operations: parity and differentiation, simultaneous convergence, and a signed enclosure, with a 3/3/3 rubric structure. CED Q4 scoring covers convergence, approximation error and an integrated series in its own order and allocation. This is a comparison of content and rubric structure, not an evaluation of candidate answers or scores.

## Wording measurements

Measured each part's stem, solution paragraphs, and concatenated rubric `earns` fields separately against the web-extracted text of CED PDF pages 220, 228, and 229. NFKC normalization, lowercase, and maximal Unicode letter/digit tokens; longest consecutive run reported in page order. Lengths include mathematical and LaTeX control tokens, not just prose. Page extraction may scramble mathematical notation; repeated material and page headers are included. These are longest-run measurements, not overlap coverage or an authorship test.

| Part | Prompt tokens; longest runs | Solution tokens; longest runs | Rubric tokens; longest runs |
|---|---|---|---|
| a | 23; 4 / 4 / 4 | 70; 2 / 2 / 2 | 41; 2 / 2 / 2 |
| b | 38; 4 / 4 / 4 | 121; 2 / 2 / 3 | 59; 2 / 2 / 2 |
| c | 42; 3 / 3 / 3 | 106; 3 / 3 / 3 | 44; 2 / 2 / 2 |

The four-token maxima are short generic mathematical wording. No renewed wording blocker was identified within this screen. These numbers are newly measured and are not comparable as if they were the earlier candidate's counts.

## Staged prints and limits

Text extraction of `out/bc-1/pdf-a4/booklet-frq-b.pdf` finds the three replacement prompts, and `out/bc-1/pdf-a4/review-frq-b.pdf` finds the signed enclosure and rubric criteria a1–c3. This is a targeted text/marker check, not a visual, complete field-by-field, or accessibility reconciliation. Only A4 standalone files were present in the checked output; Letter output was not checked. PDF math extraction can reorder fractions.

**Blockers:** none identified for this item in this scoped content comparison. **New sanitized issues:** none. A fresh integrated audit and any full output reconciliation remain outside this recheck. Public references were accessed using web.run after direct in-memory fetching returned HTTP 403; no reference file was written and no product content was uploaded. No builds, installations, product edits, reference code execution, or GitHub operations were performed. This report is the only file written.
