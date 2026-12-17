# Unit 4 and 5 drill review for issue #63

Both judges selected A. The integration starts at `bb46588` and keeps 39 items
from A (`f62c30b`). The remaining item comes from B (`b992706`).

| Judge | Verdict | Blind solutions | Original hash record |
|---|---|---|---|
| Astra | [A 86, B 67](astra/verdict.md) | [80 solutions](astra/blind-verdict.md) | [SHA-256](astra/blind.sha256) |
| Opus | [A 84.5, B 80.3](opus/verdict-63.md) | [80 solutions](opus/blind-answers-63.md) | [SHA-256](opus/blind-answers-63.sha256) |

Each judge solved both original sets before seeing their keys and matched 40
of 40 on each. These records predate integration. They do not represent a new
blind solve of the edited wording. The selected answers still agree after
the option swap below.

## Decisions

- **5.2 q04** replaces the access model selection that conflicted with Q03.
  B's 5.2 q03 asks why saving Restricted notes in a Public file was refused.
  Choices A and D traded places, including their evidence. The star property
  is now A. The read restriction is the closest distractor at D.
- **4.2 q01** specifies the saved salt and settings. **4.4 q02** uses observed
  device performance to apply the monitoring policy. **4.4 q03** tests both
  a detection goal and a checkout time limit. The counts cannot tell which
  threat the existing scanner missed. **4.4 q04** borrows B's contrast
  between repeated failures on one account and a burst across accounts.
- **5.2 q03** keeps permission strings beside their letters. **5.3 q01**
  supplies the file format assumption. **5.4 q02** explains the one
  private-key file and its public components. **5.4 q03** separates
  within-algorithm comparisons from cross-algorithm guesses and explains
  what averaging over distinct guesses means.
- **5.6** has five objectives and four items with one primary objective
  each. The framework lists 35 objectives across these units. The drills
  cover 34 as primary. Two questions also teach 5.6.A. In q01 students
  connect an unusual decoy opening to the alert and identify the blind
  spot. In q02 they check digests against an unchanged reference and learn
  why an unexpected mismatch warrants investigation. This preserves q03's
  budget decision for 5.6.B and q04's field-specific log interpretation.

## Checks

`make setup && make check` passed locally with 2,287 tests passed and 19
skipped. Registry, safety, style, plan exclusions, isolation and duplicate
checks passed. The three option-length warnings came from existing exam
fixtures. `uv run apcy study drills --check` matched all 20 generated files.

All ten topics have four questions and both generated sheets. The mix is
10 recognition, 16 application and 14 reasoning questions, with all three
in each topic. Each key occurs four times in Unit 4 and six times in Unit 5.

The verifier checks six keys from printed evidence. All 24 option orders
per computed item also passed, and all 432 wrong-key variants failed.
The other 34 questions receive conceptual review.

No avoid-list match remained. The five plans yielded 242 comparisons on
a shared objective, including free-response parts. Of those, 152 shared
no fingerprint fields and 88 shared one. The remaining two shared two
fields, below the threshold of three. Across the 780 pairs within these
drills the highest normalized
five-word similarity was 0.125 (5.3 q03 and 5.4 q01).

The base has no production exam records. Repeat the 0.50 cross-bank check
and package isolation with populated exams. A push to this integration
branch does not trigger the hosted content job.

## Evidence integrity

All six original files are preserved byte for byte. Some original links
and one manifest use the judges' temporary paths. From this directory,
run `sha256sum --check SHA256SUMS` to check the archived files locally.

Both original blind-solution hashes matched. Astra's two additional hashes
also matched regenerated question exports. To reproduce those exports,
read each candidate's Unit 4 and 5 item YAML in Git archive order. For each
item keep `id`, `stimulus`, `stem` and `options` in that order. Serialize the
list with Python's `json.dumps(records, ensure_ascii=False, indent=2)` and
hash its UTF-8 bytes without a trailing newline.
