# Near-duplicate, option-set and fingerprint gate

Owned by milestone A0.7. `apcy dupes` catches the same task reappearing with new numbers, names or option order, across all exams, stimuli, FRQs and drills. It is build-time repository tooling (`tools/apcy/dupes/`, Python with uv); nothing in it is imported by or bundled into the app.

```sh
uv run apcy dupes                 # exams/ (fixtures skipped) and study/drills/; registered in make check
uv run apcy dupes exams/exam-1 exams/exam-2 --drills study/drills
uv run apcy dupes --cross-bank    # drills and guide questions against exams
uv run apcy dupes --cross-bank --guides study/guides/unit-1.md exams/exam-1
uv run apcy dupes --help
```

Exit status is 1 when a pair fails, a waiver is invalid or a record cannot be read; leak candidates never change it. Output goes to `build/dupes.md` and `build/leaks.md` (the `build/` directory is git-ignored). The `Dupes gate` workflow (`.github/workflows/dupes.yml`) runs the gate and the 400-item scale test and uploads both reports as the artifact `dupes-<commit SHA>` (see `docs/ci.md`). The options are wired into `apcy` through `apcy.dupes.configure(subparser)`, and `apcy.cli` dispatches on the parsed command, so `apcy dupes` takes its options before or after its paths.

## What is compared

A *unit* is a Section I item, or one FRQ part, named `<exam>-frq-<label>` with the label the exam itself uses (`apcy.validate.part_label`): `exam-1-frq-A`, `exam-1-frq-B.ii`. Records are found by shape (a mapping with `stem` and `options` is an item, one with `parts` and `sources` is an FRQ, one with `id`, `kind`, `title` and `blocks` is a stimulus), so exam packs and drill packs may be laid out differently. Without paths the tool reads `exams/`, skipping `exams/fixtures` (the fixtures are placeholder text that repeats on purpose), and `study/drills/`. Paths given on the command line replace `exams/`, are read in full (fixtures included) and drop the default drills directory; `--drills DIR` (repeatable) names drill banks. An item's own `bank` field overrides where it was found. Topic source records are separate from the procedural sheets in `study/drills/generated/`, which the bank scan skips. Drill–exam pairs fail at **0.50** even when the command requests higher reporting or failure thresholds. With `--cross-bank`, each pair must have one exam unit and either a drill unit or a guide question.

The text of an item is its stimulus resolved the way the package compiler does (`apcy.package.resolve_stimulus`: title and blocks, whether inline or referenced), its stem and its four options; the text of an FRQ part is the sources its `evidence_rows` cite plus its verb and prompt. Block text is read for every block type: paragraphs, list entries, code, log rows, table cells, figure alt text, message headers and bodies, excerpts. For Calculus BC multiple-choice records marked `slot.figure: option-graphs`, the four `Graph A` through `Graph D` option labels are replaced with their matching lettered descriptions in `figure.long_description`. Those descriptions are compared as the option multiset, independent of letter order, and are omitted from shared context to avoid counting them twice. If the description is incomplete or malformed, the ordinary option text and full figure description remain in use.

## Guide questions

Run `uv run apcy dupes --cross-bank` for the guide check. This scans `study/guides/unit-*.md` even when you supply an exam path. To select guides, repeat `--guides PATH` for each file or directory. These paths replace the default. Each must exist and name a `unit-*.md` file or a directory with at least one such file directly inside it. Using `--guides` without `--cross-bank` exits 2. Plain `apcy dupes` and its existing `make check` invocation skip guides.

For each topic, put **Check yourself** on its own line, followed by a blank line and a numbered Markdown list. Give each question its own list item. Keep the answers in a separate block after the list.

```md
**Check yourself**

1. Which entries in the activity log show a failed attempt?
2. Can you tell who made the attempt
   from these entries alone?
3. What other evidence would help?

**Answers and feedback**

1. Look for the entries marked “denied.”
2. No. The log names the account.
3. Compare the times with the device records.
```

The marker can also be a top-level Markdown heading such as `### Check yourself [coverage: LO-1.2.A]`. Matching ignores emphasis, case and a final colon. Only the immediately following ordered list supplies questions. Wrapped lines and inline code count as question text. Examples inside fences, other lists and the answer section are excluded. A guide with no marker, a marker missing its list or an empty question fails the check. This check does not enforce the number of questions per topic or assess the answers.

For every question, the gate computes exact normalized word 5-gram Jaccard similarity against every exam unit twice, once with its full text and once with just the stem or FRQ verb and prompt. The higher score counts, so options and sources cannot hide a copied prompt. **A score of 0.50 or higher fails**, regardless of drill threshold flags or waivers. The command and report show the question count, exam unit count and number of pairs. Failures identify the guide file and line, exam unit ID and score. The report includes the exam file and a normalized diff for the scoring mode.

A missing or empty default guide directory leaves drill checks unchanged. If questions exist and no exam items or FRQ parts load, the command exits 1. Supply a populated exam directory and check the comparison count. Explicit fixture runs can test the tooling but cannot establish coverage of the real exams.

## Normalization

Lower-case, then replace, in this order, with typed placeholders: Windows UNC paths (`\\fs01\finance`) `<file>`, URLs `<url>`, mail addresses `<email>`, MAC addresses `<mac>`, timestamps and dates `<ts>`, IPv4 (with CIDR or port) `<ip>`, IPv6 `<ip6>`, paths and file names `<file>`, domains under common and reserved top-level domains `<domain>`, `@handles` and values of `user=`, `account:` and the like `<user>`, account names after `as` and in syslog (`ssh as user jdoe` becomes `as user <user>`; `for jsmith from`, `for invalid user admin from` become `for <user> from`), host names (`web-03`, `srv-db07`, `host-a`, "server web-03") `<host>`, account and host names after a label (`user jdoe`, `account jdoe`, `login jdoe`, `hostname fs01`, `filename:report`) `<user>`, `<host>` and `<file>`, given names `<name>`, digests (32 or more hex characters) `<digest>`, other hex strings and `0x` values `<hex>`, ports (`443/tcp`, `port 22`, `host:8080`) `<port>`, remaining numbers `<n>`. Words that merely contain digits (`sha256`, `base64`) stay.

The label rules mask the word after the label unless it is a function word or a common prose word (`the user receives`, `file permissions`, `account lockout`, `for data from`, `host firewall` stay as written); the list is `_NON_NAMES` in `tools/apcy/dupes/normalize.py`. A value that is only digits is left to the number mask.

Names come from three places: a built-in list of common given names (case-insensitive; words that are also ordinary terms such as *will*, *mark*, *sam*, *max* are left out), a capitalised word after a role word or title (`employee Marcus`, `Dr. Okafor`) or before `'s laptop`, and the scenario registry.

The registry is `registry/scenarios.yaml`; its schema is `schemas/registry.schema.json` (`namespaces: {<namespace>: {<category>: [<value>, ...]}}`). The gate reads, across all namespaces, `organizations` and `people` (masked as `<name>`), `usernames` (`<user>`), `hostnames` (`<host>`), `domains` (`<domain>`) and `file_names` (`<file>`). Sectors, settings and address blocks are not masked. A registered value is masked **whole**: "Summit Network Services" becomes one `<name>`, and the words *network* and *services* are left alone everywhere else. A registered value is also masked only where it stands alone, not inside a longer host name, domain, mail address, URL or path, so `db-07.northwind.example` is one `<domain>` and never `<host> . <name> .example`. A missing file means no registry; a file without a `namespaces` mapping, or with a category that is not a list of text, is an error that fails the gate.

What the masks miss is a lower score, never a false failure. Normalization hides file names, so two items about `/etc/passwd` and `/etc/shadow` with the same wording look alike; that is the intended trade (file names are volatile), and a waiver settles a real exception.

## Checks

1. **Similarity.** Word 5-gram shingles of the normalized text; score is the Jaccard index. Candidate pairs come from two filters whose union is scored: a MinHash signature (126 permutations, 42 bands of 3 rows; near-linear, but a pair at 0.5 is proposed only with probability 0.996) and an exact prefix filter (each shingle set is indexed by its first half plus one shingles in a global rarest-first order, so no pair at Jaccard 0.5 or more can be missed). Every reported score is the exact Jaccard of the two shingle sets, not the MinHash estimate. Options are sorted before shingling, so reordering them changes nothing. Within a bank the default reporting threshold is 0.5 and the failure threshold is 0.7. A drill–exam pair fails at 0.5. Two items of one set, or two parts of one FRQ, are scored without the stimulus or sources they share by construction (the same stimulus under different stems in two exams is still reuse and is scored in full).
2. **Option sets.** Two items whose four normalized options are equal fail, whatever their stems say. The options are compared as the sorted tuple of all four, never as a set, so a repeated option counts (three addresses and a phrase is not one address and three phrases). A set with two addresses and two phrases is compared on its placeholders: re-addressed and reordered, it is the same set. Only when all four options reduce to the same placeholder text (four port numbers all become `<n>`) is the lower-cased raw text compared instead, so `22, 80, 443, 3389` and `21, 25, 110, 143` are different sets and the same ports in another order are the same set.
3. **Fingerprints.** Within one LO (FRQ parts count under each LO they list), two units equal in three or more of `task_shape`, `concept`, `evidence_kind` and `direction` fail.

## Waivers

`registry/dupe-waivers.yaml`:

```yaml
schema_version: 1
waivers:
  - pair: [exam-1-q07, exam-3-q22]   # an FRQ part is named like exam-1-frq-B.ii
    reason: Same fixed option list on purpose; the stems test different skills.
```

Waivers apply only within a bank. An entry waives exactly that pair (either order), for every check, and needs two different unit ids and a reason with at least one letter or digit (blank text and invisible characters such as U+200B do not count). Anything else (a missing reason, an unknown field, a repeated pair) is an error that fails the gate and waives nothing. Waived pairs stay in the report with their reason. A waiver that matches no failing pair is only noted: ids change as exams are reassembled.

## Leak candidates (report only)

Within one exam, for each item: its key text (at least two content words after dropping stop words and placeholders, or a single alphabetic word of five or more letters that is not a stop word, such as `Phishing`) and every window of six words of its explanation that holds four content words and does not occur in the item's own text are searched, on normalized words, in the stems, options and stimuli of the other items and in the FRQ sources and prompts. A stimulus the two items share is not a leak. Matching windows are merged into one phrase per place. The result is `build/leaks.md`, for drafters, the A3.12 reviewers and the assemblers; it never fails the gate. The leak search reads text with numbers, addresses, timestamps and ports as written, never as placeholders: a key `tcp port 443` matches `tcp port 443` and not every other port, and an address key matches that address only. Numeric single-word keys (`443`) are not searched.

## Reports

`build/dupes.md` has a summary table, the failing pairs, the waived pairs and the reported pairs. Each pair shows its score, the files, why it failed and a unified diff of the normalized lines (stimulus, stem or prompt, then the sorted options), cut after 40 lines. The detailed sections are capped: the first 200 pairs of each of the failing, waived and reported sections are written out in full, and the rest are counted with the span of their scores (the reported-pairs table lists the first 1000; the command prints the first 200 failing pairs). The exit status always reflects every failing pair.

## Scale

`tests/test_dupes.py::test_a_synthetic_bank_of_400_items_completes_in_under_60_seconds` builds 400 items (with sets and a planted twin), runs the whole command and asserts under 60 seconds; locally it takes about a second. The workflow prints the measured time (`pytest -s --durations`).

Explicit drill paths must exist. Thresholds must satisfy `0 <= --report-at <= --fail-at <= 1`. Below 0.5 the detector compares every pair to preserve recall.

## SAT draft pair evidence

Call `apcy.dupes.sat_screen.screen` with the SAT item directory and scenario registry. The helper
reads every authored item, including pretests and both route alternatives, and checks every
unordered pair across the supplied forms and subjects.

```python
from pathlib import Path

from apcy.dupes.sat_screen import screen

report = screen(Path("items/sat"), Path("registry/scenarios.yaml"))
```

The result has a sorted `inventory` of ids and SAT evidence digests, its `inventory_hash`, the
`pair_count`, and `rows` sorted by rule and ids. The digests use the SAT item content hash, which
includes figure SVG bytes and excludes slot and fingerprint annotations. The registry and those
annotations affect the scan and are inputs alongside the inventory. Directional rows name the
clue source first, with hashes in the same order. The helper emits candidates for editorial review.

- The comparison uses literal and masked streams of the stimulus, prompt, and prompt plus sorted
  options. The streams read paired-text labels, notes, table cells, SVG text labels, and authored
  alt text and descriptions. Punctuation, decimal points, operators, and exponents stay significant.
  Masking replaces registered names, numeric literals, and variables in delimited math. If masking
  collapses the four options to one normalized value, the full comparison and the option
  multiset comparison use the literal stream for the pair.
- Only corresponding, nonempty views are compared. A short view contributes one whole-text
  shingle. Each similarity row carries the winning stream and view, exact 5-token shingle counts,
  and Jaccard floored to `score_ppm`. Stimulus scores are reported separately from the best prompt
  or full score. The report threshold is 0.50 and `blocking_threshold_met` marks scores of at least
  0.70 for review. Structural rows cover equal option multisets, identical literal stems, identical
  masked sequences of delimited formulas in the prompt, and three or four shared fingerprint
  fields on the same slot skill. Generic templates remain in the report.
- Indexed clue matches use literal key and rationale text. Six-word windows require at least four
  content words. Shorter exact matches require two content words at the ends of a two- to
  five-token span. Six-word rationale matches also cover other rationales.
  Worked equations and values with recognized units are searched as literal clues, including
  adjacent equations in a TeX equality chain. A row retains the longest example per match type
  and pair of source and target fields. A bare shared value is insufficient evidence.

The screen checks text and explicit figure labels. Visual relationships encoded only in paths or
shapes require review. The short-phrase test is lexical and broad, and the equation and unit
patterns cover delimited TeX, simple unmarked equalities and a fixed unit vocabulary. Paraphrase,
algebraic equivalence, unit conversions, semantic clue assessment, internal clues and item
independence remain editorial work under the SAT screening contract.
[SAT blueprint rules](drafting/sat-blueprint-rules.md#evidence-and-screening-reviewssat)

## Trainer items

`uv run apcy trainer check` (and so `apcy trainer compile`) runs its own comparison, `tools/apcy/dupes/trainer.py`. No Trainer item may be a mock question, a re-numbered or re-worded-in-places copy of one, or a near copy of another Trainer item.

Every item being checked is scored against the three mock sources (`exams/`, `items/calculus-bc/`, `items/sat/`) and against every other hand-written item and drill. Drills are not compared with each other, which `apcy dupes` already does. A template is compared through the first variant of each level, and with the mocks only, because its variants are copies of one another by design. A failure names the Trainer file and item, the mock or item id and the score. It never prints mock text. Each run also lists the highest-scoring pair for each mock source, failing or not.

Normalization, masking and 5-token shingles are those of `apcy dupes`, with the same Jaccard score. Three views are scored: the passage, the prompt (passage and stem) and the full text (passage, stem and sorted options). A view is **long** when both sides have at least 20 normalized tokens.

| View | When | Numbers and names | Fails at |
|---|---|---|---|
| Full text | long | masked | 0.50 |
| Prompt | long | masked | 0.70 |
| Passage | long | as written | 0.50 |
| Full text | either side short | as written | 0.70 |

Short text is treated differently because a short question is mostly its own generic form. Masking turns `What is <n>x + <n> = <n>?` into the same words as every question of that shape, so only a copy that keeps its numbers counts. Passages keep their numbers because two data tables of one shape mask alike.

### Measured scores

Measured on 2026-12-25 over the mock sources. "Different questions" leaves out pairs that share a stimulus. Highest masked score:

| Source | Items | Re-numbered copy fails | Full, long | Prompt, long | Full, short | Prompt, short |
|---|---|---|---|---|---|---|
| `exams/` | 370 | 370 | 0.140 | 0.176 | none | none |
| `items/calculus-bc/` | 322 | 321 | 0.492 | 0.517 | 0.188 | 0.304 |
| `items/sat/` | 735 | 724 | 0.486 | 0.541 | 0.391 | 1.000 (10 tokens) |

Ten made-up, generic calculus stems ("Evaluate this integral", "Find dy/dx") were also scored against all three sources. The highest full-text score was 0.438 (19 tokens against 16, so the short rule applies) and the highest prompt score 0.231. None fails.

Limits of the rule:

- One calculus and 11 SAT mock items are under 20 tokens in every view. A copy of one is caught only if it keeps the numbers.
- Two different calculus mock questions already reach 0.492 on full text, so the margin under 0.50 is small. A new item of the same stock form can fail; re-word its stem.
- The measure is lexical. A thorough paraphrase of a mock question passes. Writers do not read the mocks while writing, and review is the other guard.

The mock shingle hashes (no text) are cached in `build/trainer-mocks.json` and rebuilt when a mock file, the registry or the comparison code changes.
