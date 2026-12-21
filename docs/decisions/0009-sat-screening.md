# Independent SAT screening

Accepted 2026-12-21 for [#370](https://github.com/junepark678/ap-cybersecurity-prep/issues/370#issuecomment-7915186735). The project owner approved
using a separate non-author model editor for the review previously reserved for a human
reader below the similarity threshold in #367. The first application is SAT-1.

## Decision

Screen every authored item, including pretests and both alternatives of each route.
Keep the [screening contract](../drafting/sat-blueprint-rules.md#evidence-and-screening-reviewssat)
for the detector, individual dispositions and rechecks. A score below the reporting
threshold still requires a reader. A human or a separate model editor may perform that work.

1. Give the editor the student version, including accessible descriptions and figures.
   Record the first-pass observations before revealing the key. Check for internal clues,
   missing information, ambiguity and barriers to reading the task.
2. Read the key, rationale and each distractor. Check the skill and permitted tools against
   the frozen slot. Compare same-skill tasks across modules for reused reasoning, misleading
   clues and paraphrases, including alternatives that cannot occur in the same sitting.
3. Record the editor, date, covered IDs, item hashes and findings. Identify model work by
   actual model, provider and line. Credit human review only for work a person performed.
   A revision requires fresh evidence at the new hash. Preserve earlier findings and link
   their dispositions.

## Independence and limits

The editor cannot be an author or a blind solver of the items reviewed. An editorial pass
does not contribute a solve, an adjudication of the editor's own dissent, or a timing
observation. The two independent SAT-1 solves, pilot provider rules, future
[model-line policy](../drafting/review-model-lines.md), blueprint pins and thresholds
remain unchanged. Screen results do not establish human pacing or calibrated difficulty.

For SAT-1, the original author line is Claude Sonnet. The planned model editor is GPT-6.2
Sol and the blind solver lines are GPT-6.3 Astra and GPT-6.1 Terra. All three reviewers
share a provider, so the reviews can miss the same defect. Retain the student and keyed
observations and the per-pair evidence for independent inspection. Actual assignments and
verdicts belong in the dated review records.
