# Drafting

Owned by milestone A2 (exam drafting system). Store question drafting guidance and records here.

- [`blueprint-rules.md`](blueprint-rules.md): the rule values every blueprint and drafted exam must meet (enforced by `apcy blueprint`/`apcy keys`).
- [`verify-hooks.md`](verify-hooks.md): how to prove a computable answer key with `apcy verify` (A0.5).
- [`content-rules.md`](content-rules.md): the numbered rules every drafted question, stimulus and FRQ follows, each naming the gate command and the rubric criterion that check it.
- [`drafter-brief.md`](drafter-brief.md): the brief template handed to each drafting cluster, with its placeholders and the check commands.
- [`review-brief.md`](review-brief.md): the council rubric (nine criteria, Overall, batch diversity), gate semantics, changed-item re-review and the report format.

## Batch checks for the five forms

Use the [reservations](../../blueprints/README.md) with the
[written response matrix](../../blueprints/frq-matrix.yaml) when drafting
and reviewing. The checks below identify places where wording can change
the intended decision even if the structured fields match.

- **Rule tables.** Use one notation throughout each exhibit. Make the
  decisive rule explicit for Exam 1 Q34, Exam 2 Q01, Exam 4 Q38 and the
  written responses. Include the final deny as a numbered rule in Exam 5
  source S5. A reader must be able to determine the outcome from the table.
- **Commands.** For Exam 1 Q06 and Exam 4 Q59, supply any needed file names
  and cipher parameters. For Exam 2 Q59 and permission repairs, accept
  equivalent numeric and symbolic modes unless the prompt specifies a form.
  For Exam 3, state what kind of executable the owner needs to run and
  provide the initial mode. Check each key against content rule 2.10.
- **Shared evidence.** Solve each member with its neighbors covered, then
  uncover them and check for clues under rules 1.9 and 1.10. Pay particular
  attention to Exam 1 Q41 and Q43, Exam 2 Q32–33 and Q39–41, Exam 3 Q27–28,
  Q35–36 and Q50–51, Exam 4 Q33–34, and Exam 5 Q36–37, Q49 and Q51.
- **Timing.** Keep repeated references short and number the rows students
  need to find again, especially Exam 1 S2 and Exams 2, 3 and 5 S1. On Exam 4,
  check that each criterion using S3 or S4 can earn credit independently.
  Time a fresh solve of each form's written response against 50 minutes.
  Include reading and locating evidence in the measured time.

## Request a slot change after the blueprint freeze

1. Stop drafting the affected slot. Open an issue linked to #24 and the drafting issue. Name the exam, slot or FRQ part, current fingerprint and proposed field changes. Give the evidence that the current assignment cannot work and identify any shared stimulus, key grid, other form or study drill affected.
2. Record the decision and its rationale in the [tracker decisions log](https://github.com/junepark678/ap-cybersecurity-prep/issues/1). Link the decision from the issue. If the request is declined, keep the existing plan and hashes.
3. For an approved change, update the blueprint and any affected FRQ matrix or vocabulary entries together. Regenerate the count tables with `uv run python tests/blueprint_tables.py`. Run `uv run apcy blueprint check` and the batch tests. Recheck affected LO rows, timing, key patterns and duplicate comparisons. Include the review evidence in the change PR.
4. Compute SHA-256 over each changed file's exact bytes using `sha256sum blueprints/*.yaml blueprints/README.md`. The README carries cross-section decision requirements alongside the generated tables. Review the diff before replacing only the approved entries in [the hash test](../../tests/test_blueprint_freeze.py). Include the old and new hashes and the decision link in the PR. Run `make setup && make check`.
5. After merge, append the new commit and hashes to the tracker with the issue link. Resume drafting from that revision. Revalidate any affected drafts and apply the [changed-item review rules](review-brief.md) to items already reviewed.
