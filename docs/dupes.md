# Near-duplicate, option-set and fingerprint gate

Owned by milestone A0.7. `apcy dupes` catches the same task reappearing with new numbers, names or option order, across all exams, stimuli, FRQs and drills. It is build-time repository tooling (`tools/apcy/dupes/`, Python with uv); nothing in it is imported by or bundled into the app.

```sh
uv run apcy dupes                 # exams/ (fixtures skipped) and study/drills/; registered in make check
uv run apcy dupes exams/exam-1 exams/exam-2 --drills study/drills
uv run apcy dupes --help
```

Exit status is 1 when a pair fails, a waiver is invalid or a record cannot be read; leak candidates never change it. Output goes to `build/dupes.md` and `build/leaks.md` (the `build/` directory is git-ignored). The `Dupes gate` workflow (`.github/workflows/dupes.yml`) runs the gate and the 400-item scale test and uploads both reports as the artifact `dupes-<commit SHA>`.

## What is compared

A *unit* is a Section I item, or one FRQ part (`<exam>-frq-<part>[-<sub>]`, for example `exam-1-frq-b-ii`). Records are found by shape (a mapping with `stem` and `options` is an item, one with `parts` and `sources` is an FRQ, one with `id`, `kind`, `title` and `blocks` is a stimulus), so exam packs and drill packs may be laid out differently. Without paths the tool reads `exams/`, skipping `exams/fixtures` (the fixtures are placeholder text that repeats on purpose), and `study/drills/`. Paths given on the command line replace `exams/`, are read in full (fixtures included) and drop the default drills directory; `--drills DIR` (repeatable) names drill banks. An item's own `bank` field overrides where it was found. Drill units are compared with exam units and with each other at the same thresholds.

The text of an item is its resolved stimulus (title and blocks), its stem and its four options; the text of an FRQ part is the sources its `evidence_rows` cite plus its verb and prompt. Block text is read for every block type: paragraphs, list entries, code, log rows, table cells, figure alt text, message headers and bodies, excerpts.

## Normalization

Lower-case, then replace, in this order, with typed placeholders: URLs `<url>`, mail addresses `<email>`, MAC addresses `<mac>`, timestamps and dates `<ts>`, IPv4 (with CIDR or port) `<ip>`, IPv6 `<ip6>`, paths and file names `<file>`, domains under common and reserved top-level domains `<domain>`, `@handles` and values of `user=`, `account:` and the like `<user>`, host names (`web-03`, `srv-db07`, `host-a`, "server web-03") `<host>`, given names and registered scenario names `<name>`, digests (32 or more hex characters) `<digest>`, other hex strings and `0x` values `<hex>`, ports (`443/tcp`, `port 22`, `host:8080`) `<port>`, remaining numbers `<n>`. Words that merely contain digits (`sha256`, `base64`) stay.

Names come from three places: a built-in list of common given names (case-insensitive; words that are also ordinary terms such as *will*, *mark*, *sam*, *max* are left out), a capitalised word after a role word or title (`employee Marcus`, `Dr. Okafor`) or before `'s laptop`, and the names listed in the scenario registry. The registry is `registry/scenarios.yaml` (owned by A0.8; absent today). Until A0.8 fixes its shape, every string found under a key named `names`, `people`, `cast`, `characters`, `persons`, `orgs`, `organizations`, `companies`, `vendors`, `personas` or `actors`, anywhere in the file, and every `name` entry inside such a list, is dropped. A0.8 should keep one of those keys or tell A0.1 to extend `NAME_KEYS` in `tools/apcy/dupes/__init__.py`.

What the masks miss is a lower score, never a false failure. Normalization hides file names, so two items about `/etc/passwd` and `/etc/shadow` with the same wording look alike; that is the intended trade (file names are volatile), and a waiver settles a real exception.

## Checks

1. **Similarity.** Word 5-gram shingles of the normalized text; score is the Jaccard index. A MinHash signature (126 permutations, 42 bands of 3 rows) finds candidate pairs in near-linear time (a pair at 0.5 is proposed with probability 0.996, a pair at 0.7 with probability above 0.99999). Every reported score is the exact Jaccard of the two shingle sets, not the MinHash estimate. Options are sorted before shingling, so reordering them changes nothing. Pairs scoring 0.5 or more are reported; 0.7 or more fail. Two items of one set, or two parts of one FRQ, are scored without the stimulus or sources they share by construction (the same stimulus under different stems in two exams is still reuse and is scored in full).
2. **Option sets.** Two items whose four normalized options are equal as sets (sorted) fail, whatever their stems say. If masking makes options indistinguishable (four options that all normalize to `<n>`), the lower-cased raw option texts are compared instead, so `22, 80, 443, 3389` and `21, 25, 110, 143` are different sets and the same ports in another order are the same set.
3. **Fingerprints.** Within one LO (FRQ parts count under each LO they list), two units equal in three or more of `task_shape`, `concept`, `evidence_kind` and `direction` fail.

## Waivers

`registry/dupe-waivers.yaml`:

```yaml
schema_version: 1
waivers:
  - pair: [exam-1-q07, exam-3-q22]
    reason: Same fixed option list on purpose; the stems test different skills.
```

An entry waives exactly that pair (either order), for every check, and needs two different unit ids and a reason that is not empty or blank. Anything else (a missing reason, an unknown field, a repeated pair) is an error that fails the gate and waives nothing. Waived pairs stay in the report with their reason. A waiver that matches no failing pair is only noted: ids change as exams are reassembled.

## Leak candidates (report only)

Within one exam, for each item: its key text (at least two content words after dropping stop words and placeholders) and every window of six words of its explanation that holds four content words and does not occur in the item's own text are searched, on normalized words, in the stems, options and stimuli of the other items and in the FRQ sources and prompts. A stimulus the two items share is not a leak. Matching windows are merged into one phrase per place. The result is `build/leaks.md`, for drafters, the A3.12 reviewers and the assemblers; it never fails the gate. Single-word keys are not searched.

## Reports

`build/dupes.md` has a summary table, the failing pairs, the waived pairs and the reported pairs. Each pair shows its score, the files, why it failed and a unified diff of the normalized lines (stimulus, stem or prompt, then the sorted options), cut after 40 lines.

## Scale

`tests/test_dupes.py::test_a_synthetic_bank_of_400_items_completes_in_under_60_seconds` builds 400 items (with sets and a planted twin), runs the whole command and asserts under 60 seconds; locally it takes about a second. The workflow prints the measured time (`pytest -s --durations`).
