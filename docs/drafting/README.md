# Drafting

Owned by milestone A2 (exam drafting system). Store question drafting guidance and records here.

- [`blueprint-rules.md`](blueprint-rules.md): the rule values every blueprint and drafted exam must meet (enforced by `apcy blueprint`/`apcy keys`).
- [`verify-hooks.md`](verify-hooks.md): how to prove a computable answer key with `apcy verify` (A0.5).
- [`content-rules.md`](content-rules.md): the numbered rules every drafted question, stimulus and FRQ follows, each naming the gate command and the rubric criterion that check it.
- [`drafter-brief.md`](drafter-brief.md): the brief template handed to each drafting cluster, with its placeholders and the check commands.
- [`review-brief.md`](review-brief.md): the council rubric (nine criteria, Overall, batch diversity), gate semantics, changed-item re-review and the report format.

## Request a slot change after the blueprint freeze

1. Stop drafting the affected slot. Open an issue linked to #24 and the drafting issue. Name the exam, slot or FRQ part, current fingerprint and proposed field changes. Give the evidence that the current assignment cannot work and identify any shared stimulus, key grid, other form or study drill affected.
2. Record the decision and its rationale in the [tracker decisions log](https://github.com/junepark678/ap-cybersecurity-prep/issues/1). Link the decision from the issue. If the request is declined, keep the existing plan and hashes.
3. For an approved change, update the blueprint and any affected FRQ matrix or vocabulary entries together. Regenerate the count tables with `uv run python tests/blueprint_tables.py`. Run `uv run apcy blueprint check` and the batch tests. Recheck affected LO rows, timing, key patterns and duplicate comparisons. Include the review evidence in the change PR.
4. Compute SHA-256 over each changed file's exact bytes using `sha256sum blueprints/*.yaml blueprints/README.md`. The README carries cross-section decision requirements alongside the generated tables. Review the diff before replacing only the approved entries in [the hash test](../../tests/test_blueprint_freeze.py). Include the old and new hashes and the decision link in the PR. Run `make setup && make check`.
5. After merge, append the new commit and hashes to the tracker with the issue link. Resume drafting from that revision. Revalidate any affected drafts and apply the [changed-item review rules](review-brief.md) to items already reviewed.
