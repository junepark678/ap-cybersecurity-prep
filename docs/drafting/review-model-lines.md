# Review protocols for BC and SAT forms 2–5

Assign implementation and routine verification to Luna whenever possible.
Keep the original model and version on every historical review.
Use Claude Opus 5.6 (`claude-opus-5-6`) for selected judgments and independent
final reviews. Keep Sonnet and Haiku out of new assignments. Each Claude
model shares a review line with its 5.5 predecessor. Record
Claude’s `family` as `claude`. New GPT
assignments use GPT-6 Luna (`gpt-6-luna`), GPT-6.1 Terra (`gpt-6.1-terra`),
GPT-6.2 Sol (`gpt-6.2-sol`) and GPT-6.3 Astra (`gpt-6.3-astra`), with `family`
`openai`. Dotted and dashed versions such as `gpt-6.1-terra` and `gpt-6-1-terra`
identify the same line, `gpt-terra`. Use independent review sessions and give
each blind solver only the student view. Model lines from one provider can have
correlated errors and training overlap. See the [allocation in #336](https://github.com/junepark678/ap-cybersecurity-prep/issues/336#work-allocation) and [protocol decision in #490](https://github.com/junepark678/ap-cybersecurity-prep/issues/490).

Both protocols require at least two distinct current-hash blind solver lines
other than the author's if the author and all eligible solves share a provider.
When an eligible solve comes from another provider, apply the original count for
the item. BC hard slots, editorial checks, free-response parts, disputes and
revisions still require at least two lines. SAT hard, disputed and revised items
also require two. Every editorial reviewer must come from a different line than
each author covered by that event.

To record `solver-error`, retain the single dissenting line's evidence, a passing
machine check and two agreeing lines independent of both the author and the
dissenting line. If the row includes eligible cross-provider evidence, at least
one agreeing line must also be from a provider different from the author's. A
line that submitted any dissent counts only as dissenting. Other key disputes
require a correction or replacement with a new hash and fresh blind solves. In
a revising outcome, record the previous item hash in `supersedes_hash` and its
original dissenting lines in `superseded_dissenting_lines`, using an empty list
when there was no dissent. Keep the replaced evidence in Git history. The
adjudicator must be independent of the author's line and all current and recorded
original dissenting lines.

## Calculus BC

For an already frozen form in `bc-2` through `bc-5`, change only the value of
`protocol` in its existing plan-phase `reviews/calculus-bc/FORM/checks.yaml` to
`bc-checks/3` before drafting. Carry forward the frozen inventory, revision,
blueprint digest and plan events. This change itself supplies no item evidence.
`apcy blueprint bc ledger FILE` verifies the plan-side ledger after the change.
`apcy blueprint bc ledger-init FORM --protocol bc-checks/3` prints a skeleton
when you need to regenerate the inventory from the frozen blueprint.

Use the [sealed-solve workflow](calculus-bc-blueprint-rules.md#running-a-sealed-solve)
with the actual solver lines and model IDs. For a form written by Luna, for
example, Terra and Sol can receive individual packets using `--solver gpt-terra`
and `--solver gpt-sol`. Seal each completed table with the matching versioned
`--model` and commit the tables and seals before scoring. Ask a fresh scorer to
apply the rubric. The scorer line must differ from the author and the solver
being scored. `score-init` for each scorer returns their eligible rows. Record
each solve-part pair in exactly one scorer file. If scorers can grade overlapping
sets, agree which scorer takes each pair before filling the templates.

Import with `apcy blueprint bc import-solves FORM`. Run
`apcy blueprint bc items hashes FORM` to get the current hashes for
`apcy blueprint bc ledger FILE --hashes HASHES --complete` once all slots are
ready for completion.

### BC-1 series replacement

The historical BC-1 pilot at `81f5369f` retains its original `bc-checks/2`
cross-provider requirement. The decision on [#336](https://github.com/junepark678/ap-cybersecurity-prep/issues/336)
allows `bc-checks/4` only for the [#516](https://github.com/junepark678/ap-cybersecurity-prep/issues/516)
replacement of all three parts of `bc-1-frq-b-q04` and its mandatory
Euler retest. The first attempt preserved the other 62 response identities
but failed on parts (a) and (b) of `bc-1-frq-b-q03`. Part (b) is editorial.
An agreeing third answer cannot resolve the disagreement on that slot.
The #336 follow-up requires both linked prompts to be revised. The rejected
ledger, scores and returns remain in Git at `1ea62031`.

The current ledger preserves the frozen slots, all 60 other responses,
historical decisions and both prior Euler hashes. Both new decisions must
list Terra as the original dissenter. The older A008 decision remains
intact under `prior_adjudication`. The original pilot seals, ledger and
scores are preserved at `81f5369f`. Both drafts start with no solves.

The predecessor ledger digest, retained history and the five old and new
hash pairs are pinned in `tools/apcy/bc_recheck.py`. Use the version 3
independence, count and dissent rules, plus separate fresh student-only
packets for Astra and Terra covering every response. Neither line authored or
edited the items. Commit both complete tables and their seals before Luna
scores the written work independently. The rejected sitting also included a
supplemental Luna return scored by a separate Astra session. That return
remains in the rejected history. Completion checks accept only the new
pair at their recorded seals. No line scores its own work. The solver,
scorer and adjudicator for any dissent must be distinct.
Retain the original decision for each newly
revised Euler response in `prior_adjudication`, including a null value
where no earlier decision existed. All solvers must agree on all
revised parts. Retain any dissent elsewhere and require two eligible
agreeing lines before attributing a solver error. Run completion with the
current hashes. This review uses a single provider and carries the associated
risk of correlated errors. Cross-provider capacity was unavailable for
this second replacement. No other form, skeleton or grandfathered record
can opt into this protocol.

## SAT

Before drafting, initialize the ledger from the frozen blueprint. Select the
form number for this batch and save the output to a new
`reviews/sat/FORM/drafts.yaml`.

```sh
uv run apcy blueprint sat items ledger-init sat-2 --protocol sat-review-drafts/2
```

In the form's draft ledger builder, pass `author=None` to
`sat_drafts.ledger_rows` to derive each row's author from its item provenance.
Supply the form's machine check results and derived screens through the normal
row builder. Pass the prior ledger to `sat_drafts.refresh_ledger` so it carries
the explicit protocol, editorial events, findings and exact-match solve and
adjudication evidence forward. The alternative for a first build is
`sat_drafts.new_ledger(record, rows, protocol="sat-review-drafts/2")`.

After sealing blind answers, record the actual solver model, family and line,
current `item_hash`, `sealed_sha256`, answer, seconds and agreement. The draft
validator checks the declared evidence against the current item. Keep the sealed
tables with the review evidence so readers can verify their digests. SAT uses
the choice key or numeric answer evidence to check agreement. Drafted rows
start with an empty solve list and `adjudication: null`. Set a solved row to
`checked` once any required adjudication is recorded. A refresh resets review
fields for a changed item or slot hash and retains editorial history. Record a
later independent passing editorial event for any stale coverage and include
the real author lines of every item in the batch. Run
`apcy blueprint sat items ledger FORM` against the resulting record.

The unversioned `sat-1` draft ledger uses its original cross-provider rules.
The scope of this policy is the author-side draft ledger. Blueprint freeze
evidence and the SAT draft-stage `checks.yaml` report use their existing formats.
