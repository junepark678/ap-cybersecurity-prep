# Bakeoff verdict: #60 (A6.7) cryptography, hashing and log-indicator reference

**Winner: B (7f96057)**, provided the one-line registry port below goes in with it.

| | A (3982140) | B (7f96057) |
| --- | --- | --- |
| **Score (out of 100)** | **64** | **86** (91 once the registry line is added) |
| Gates (registered, on base 169bc6e) | 14/14 + ruff pass | 12/14 + ruff pass. `registry check` and `lint safety` fail on `test.enc` |
| Full pytest on overlay | 1888 passed, 1 skipped | 1896 passed, 2 failed (the same two gates, through `test_checked_in_fixtures_pass_each_gate`), 1 skipped |
| Candidate tests | 5, all pass | 15, all pass |
| Mutation probes caught (of 5) | 1 | 5 |
| Distinct coverage ids tagged | 104 (85 EK) | 126 (106 EK) |
| Taught Unit 5 commands printed exactly as the index gives them | 11/15. The four `test.enc` lines are changed to `cipher` | 9/9 crypto and hash commands. Permission commands are left to A6.6 |

## Method and room

- Room: ROOM-CLEAN. I used only repository files: `specs/framework/*.yaml`, `specs/calibration.yaml`, `registry/`, `docs/contracts.md`, the tools and the tests. I did not open audits, reviews, `specs/ui`, external sources or other agents' reviews.
- Trees: for each candidate, `git archive` of base 169bc6e, overlaid with that candidate's `study/reference/` and `tests/test_study_reference.py` only. (Both candidate commits branch from an older base, and their direct diffs against 169bc6e show unrelated app and tooling deletions. I ignored those.)
- I ran every command in `registry/gates.txt`, then `ruff check .`, the candidate test file and the full pytest suite in each tree.
- Mutation probes on a throwaway copy, run against the candidate's own test file:
  1. Break one log row's grammar.
  2. Retitle the SQL-injection entry so it has no EK-5.6.E.1 tag.
  3. Put an address from outside the study block into an excerpt.
  4. Delete the "exam syntax" label.
  5. Swap the encrypting key in the asymmetric direction table.
- I ran a separate scan of both sheets against `registry/scenarios.yaml` for addresses, usernames, hosts and exam-namespace words.

## Gate detail

**B fails two registered gates on the current base.** `apcy registry check` and `apcy lint safety` both read `test.enc` (crypto sheet lines 96, 145 and 168) as a domain, because `enc` is missing from `registry/file-extensions.txt`. Base commit 5a15315 made the default checks cover `study/reference/`, so this failure is new to B's branch.

**Verified fix:** add the single line `enc` to `registry/file-extensions.txt`. `.enc` is not a real top-level domain, so it does not belong in `tld-extensions.txt`. With that line, both gates pass, and `test_content_lint.py`, `test_study.py` and `test_guide_scenarios.py` pass (871 tests).

**A passes every gate.** It does so by changing the taught commands: it prints `-out cipher` / `-in cipher` where the index has `test.enc`. Its own test codifies the change (`command.replace("test.enc", "cipher")`). The sheet still labels these lines "exam syntax", so they misquote the index. That breaks the criterion "every taught command in the Unit 5 index appears".

## Acceptance criteria

| Criterion | A | B |
| --- | --- | --- |
| Lint, coverage tags, safety and registry gates pass | Yes | No (two gates) until the `enc` line is added |
| Every `runnable` round trip executes and the decrypted output equals the input | Yes, but only through the pytest byte comparison. The printed expected output is just two file sizes (`16` / `16`), so the gate checks sizes, not contents | Yes, in the gate itself. The expected output shows the recovered text and identical SHA-256 digests for `test` and `text` |
| Every taught Unit 5 command appears with all arguments explained | Arguments explained. Four commands misquoted (`cipher`). Also includes `ls -l`, `getfacl` and `chmod`, which is outside this issue's scope (A6.6) but literally in the Unit 5 index | All 9 crypto and hash commands verbatim, with an argument-by-argument table. Permission commands are deferred to A6.6, as the issue says |
| Every log excerpt parses with its family's calibration grammar (test) | Yes. ARP rows are pulled out of a Markdown table cell by string splitting, which is brittle | Yes, and rows also go through `apcy.verify.helpers.logs.parse_rows` and `hashes.parse_digest_rows` |
| Every log-detectable attack has an entry, listed against EK ids | Entries exist, but no test or list ties them to EK ids | `LOG_DETECTABLE` maps 16 EKs to entries. The test requires an excerpt plus "Often confused with" and "What the log cannot show" for each |
| No excerpt reuses an exam-namespace address, name or host | Clean by my scan. Not tested | Clean by my scan, and tested (address block, host, user, word-level disjointness) |
| Hashing: what a match shows and doesn't; "exam syntax, not deployment advice"; no real secret | Yes (concise table; label present) | Yes (three-row table plus a runnable demo showing that a metadata-only change keeps the digest; label and secret checks are tested) |

## Per-example verification

✔ = verified by execution or by arithmetic against the printed rows; ⚠ = correct but weak or confusing; ✘ = wrong.

### A: crypto-and-hashing.md

| Example | Check | Result |
| --- | --- | --- |
| Symmetric/RSA direction table | Desk→vault uses vault's keys; vault→desk uses desk's keys | ✔ (but mutating it is not caught by any test) |
| Keyspace: 8-bit → 256 choices, ~128 tries; one extra bit doubles the space | Arithmetic | ✔ |
| AES printed form | Against index 5.3.B.4 | ✘ `test.enc` → `cipher` |
| AES runnable (`rand 16` → enc → dec → `stat`) | Runner ran it: `16`/`16`. The pytest compared bytes | ✔ ⚠ printed output proves size only |
| RSA printed form | Against index 5.4.C.3 | ✘ two lines `test.enc` → `cipher` |
| RSA runnable (genrsa → rsa -pubout → pkeyutl enc/dec) | Runner ran it: `16`/`16`. The pytest compared bytes | ✔ ⚠ same as AES |
| Bash `sha256sum` on an empty `testfile` | `e3b0c442…b855`, the known SHA-256 of empty input | ✔ ⚠ an empty file is a degenerate teaching input |
| Zsh / PowerShell expected output only | Same digest; PowerShell in upper case | ✔ |
| Digest match/differ table | Consistent with 5.6.A.3, 5.6.C.3 and 5.6.D.x | ✔ |
| Password-attack table | Six families; stuffing includes factory defaults (4.2.B.5) | ✔ |
| `chmod 750` / `543` / `777`, `ug+rx`, `ls -l` `+`, `getfacl` | Octal decoding is correct | ✔ (but out of scope here) |

### A: log-indicators.md

| Example | Check | Result |
| --- | --- | --- |
| Online guessing: 3 failures, 14:10:01–03, "two seconds" | Times | ✔ |
| Stolen password: day address → 02:11 from a new address | | ✔ |
| Spraying: summary rows, failures = distinct_accounts | 24/24, 31/31 | ✔ ⚠ aggregate rows, not sign-in records to read |
| Stuffing: `factory_pair=yes` across three devices | | ✔ |
| Evil twin, jamming, MAC flooding, Smurf: invented sensor rows | Index 3.5.E.1/2/4/6 locate this evidence in surveys, noise scans, switch tables and traffic. The framework note says the objective is "broader than log reading" | ⚠ plausible, but adds log evidence the index does not give. Smurf `10.42.6.255` assumes an unstated /24 |
| DNS poisoning: `resolver: answer=… approved=…` row | Index 3.5.E.5: traffic drop, then examine DNS records; "otherwise difficult to detect" | ✘ the invented resolver row teaches an easy detection the index explicitly denies |
| ARP poisoning: rows in a table with an "Inventory check" column | Reply 3 maps .31 to .48's MAC | ✔ ⚠ the column gives the answer away, and the index's hands-on task is reading ARP log lines |
| Port scan: three ports in one second | | ✔ |
| Other suspicious traffic: 7200 / 180 = "fortyfold" | Arithmetic | ✔ |
| Host: install, malware digest match, setting change | Covers 4.4.A.4 and 4.4.A.5 | ✔ |
| Privilege escalation and decoy copy | | ✔ |
| SQL injection: `count=WHERE` → 400 | Index 5.6.E.1: keywords, operators or delimiters | ⚠ one keyword only; no quote, operator or comment marker shown |
| XSS: `observed=script-tag body=omitted` | Index 5.6.E.2: a script tag in logged input | ⚠ no literal tag appears, so students never see what to look for |
| Buffer overflow: 40 digits in a 2-digit id | Length 40 | ✔ ⚠ "even though row 1 has the larger response" reads as a non sequitur |
| Directory traversal: `/covers/../omitted` → 403 | Literal `../` | ✔ ⚠ minimal |
| Piggybacking / tailgating: 19 s open; 15 s open plus counter = 2 | | ✔ |
| Detection-method table; FP/FN threshold paragraph | 3.5.C/D, 4.4.B/C | ✔ |
| Tool table | 3.5.A, 5.6.B/C | ⚠ no AI threat-detection row: LO-3.5.B and EK-3.5.B.1–3 are untagged |

### B: crypto-and-hashing.md

| Example | Check | Result |
| --- | --- | --- |
| Setup line: AES-128-CBC, fixed key and IV, `-nosalt -a` on an empty file | Runner output `lU9k8uTobp7ugtICFmhImQ==`; 24 Base64 characters + newline = 25 bytes as stated | ✔ |
| Symmetric vs asymmetric table; uses (Wi-Fi, browser sessions, disk, processors) | 5.3.A, 5.3.B.1 | ✔ |
| Direction table | Tested via `keys.asymmetric_key` / `parse_key_ref` | ✔ |
| "Equal-length, mathematical inverses … stay with public-encrypt" | 5.4.A.2 and the Unit 5 note | ✔ |
| Keyspace table (1, 4, 8, 16, 20 bits); 2^128 / 2^127 | Tested via `keys.keyspace` | ✔ |
| Cross-algorithm comparison table | 5.4.B | ✔ |
| AES printed form | Verbatim from 5.3.B.4 | ✔ |
| AES runnable round trip | Runner: plaintext echoed twice; `f4ae84cd…d867` for both `test` and `text` | ✔ |
| RSA printed form | Verbatim from 5.4.C.3 | ✔ |
| RSA runnable round trip | Runner: 256-byte ciphertext (= 2048 bits), recovered text, matching digests | ✔ |
| Three-shell hash table | Arguments for each shell | ✔ |
| Bash runnable `sha256sum testfile` | `f4ae84cd…d867` | ✔ |
| Zsh / PowerShell expected output only | Same digest; PowerShell table in upper case, path flagged as illustrative | ✔ |
| Hash-property table; MD5/SHA-1 deprecated; named examples incl. NTHash, RIPEMD-160 | 4.2.A | ✔ |
| Match/differ/different-algorithm table | 5.6.A.3, 5.6.C.3, 5.6.D | ✔ |
| Runnable: `touch` + `chmod 600` keep the digest; IV …01 changes it | Runner: `f4ae…` twice, then `924066d6…1c6` | ✔ strong teaching demo |
| Salt table; "salt does not stop online guessing" | 4.2.A.5–6, 4.2.B.7 | ✔ |
| Password-attack table with online/offline column | 4.2.B, 4.4.D | ✔ ⚠ "(implied by the course)" asides are honest but clutter a student sheet |

### B: log-indicators.md

| Example | Check | Result |
| --- | --- | --- |
| Layout table and percent-decoding hints (`%27`, `%2f`, `+`) | | ✔ |
| SQLi rows 1–6: apostrophe in a title is benign; `' OR 1=1 --`; numeric `OR 1=1`; encoded form; keyword run | 98211 / 4120 = 23.8 → "about 24 times" | ✔ |
| SQLi "All attack rows come from one client within half a minute" | Rows 3–6 run from 10:02:40 to 10:03:19 = 39 s | ✘ should be "within forty seconds" |
| Reflected XSS (literal and encoded tag) plus a benign `.js` request; stored XSS in a guestbook | 5.1.B.6, 5.6.E.2 | ✔ ⚠ the referrer is the library's own `/news` page, described as "a link on another page" |
| Buffer overflow: 240 × `A` vs 11 characters; 500 with 0 bytes; segfault and restart in the same second | Tested lengths | ✔ |
| Traversal: `/images/../../../etc/passwd` from `/var/www/images/` → `/etc/passwd`; encoded `..%2f` → 403 | Path resolution matches 5.1.B.10 | ✔ |
| Unusual file access: 02:14 open, copy to removable drive, delete | 5.6.A.1 | ✔ |
| Decoy alert | 5.6.A.2, 5.6.C.1 | ✔ |
| Digest baseline vs current | Values reproduce the crypto-sheet runs; tested | ✔ |
| Repeated guessing: five failures, then success at :07 | "in six seconds" counts seconds :01–:06 inclusively (5 s elapsed) | ✔ ⚠ nit |
| Stolen password: 09:05, 09:11, then 03:12 from a new address | | ✔ |
| Spraying: six cards, one attempt each, :01–:03 | | ✔ |
| Stuffing: four factory-default attempts, the fourth succeeds; console warning | 4.4.D.4 | ✔ |
| Host and behavior rows (elevation denied ×2, install, service start, firewall disabled) | 4.4.A.4, 4.4.A.6, 4.4.C.2 | ✔ ⚠ file-based indicators (4.4.A.5) appear in prose only, with no row and no tag |
| Door log: 37 s vs 4–5 s; denied badge | 2.4.C.3, 2.3.B.4 | ✔ |
| ARP: gateway `10.42.0.1` claimed by `…c8:11`, already held by `.200.17` | 3.5.E.3 hands-on | ✔ |
| Firewall: six ports in two seconds; outbound to a known-bad address | 3.5.E.7 | ✔ ⚠ the "known-bad" address sits inside the library's own `10.42.0.0/16` (A has the same issue) |
| Non-log attacks table (MAC flooding, Smurf, DNS poisoning, evil twin, jamming) | Matches 3.5.E.1/2/4/5/6 and the unit-3 note | ✔ |
| "What logs cannot show" table | 2.1.C.7, 4.4.D.5, 5.6.C.3 | ✔ |
| Detection-method table | 3.5.C/D, 4.4.B.1, 4.4.B.3, 4.4.C.1, 4.4.C.3 | ✔ |
| Tool table incl. AI threat detection and NIPS filed as corrective | 3.5.A/B, 2.1.F.3 | ✔ |

## Tests and helpers

- **A (5 tests):**
  - Exercises the round trips directly and compares bytes, which is good.
  - Imports the private `_parse_block`.
  - Checks no namespaces, no log-detectable coverage and no labels.
  - Requires every `_log` format to be used, which forces artificial uses such as `web_log_compact`.
  - The ARP check depends on a Markdown table layout.
  - Caught 1 of 5 mutations.
- **B (15 tests):**
  - Reuses repository helpers (`verify.helpers.hashes`, `keys`, `logs`) rather than re-deriving facts.
  - Checks the registry namespace, the detectable-attack map, the annotated numbers, the labels and the secrets.
  - Caught 5 of 5 mutations.
  - Weak spots:
    - The "each argument explained" check only tests whether each word appears in some backtick span anywhere in the file.
    - `test_every_round_trip_restores_its_input` is tied to the literal `-out test.enc` and `sha256sum test text`.
    - `test_reference_examples_run_and_match` repeats the `run-examples` gate.

## Teaching quality

B is the better student reference:
- Every entry uses the same four labelled parts (evidence pattern, excerpt, often confused with, what the log cannot show).
- Its excerpts look like real records with benign control rows next to attack rows.
- Its runnable examples prove what they claim in the printed output.
- It is faithful to the index, including leaving out attacks whose evidence is not in logs.

A is tighter and has good analyst framing, but has four weaknesses:
- The sanitized web excerpts hide the very strings students must recognize.
- An invented DNS-resolver row contradicts the index.
- The ARP table gives the answer away.
- The printed exam syntax misquotes the taught commands.

## Corrections required in B before merge

1. Add `enc` to `registry/file-extensions.txt`. I checked that this clears both failing gates and the two failing pytest cases.
2. `log-indicators.md`, SQL injection: change "within half a minute" to "within forty seconds" (or "within a minute").
3. `log-indicators.md`, host-based section: add `EK-4.4.A.5` to the heading tag and one file-based row. For example, port A's idea of a service executable whose digest matches a known-malware digest. Keep `desk-01` and `mvale`.
4. Optional:
   - "five failures … in six seconds" → "within six seconds".
   - Describe the XSS referrer as a link the patron followed, rather than "another page".
   - Mark `10.42.250.66` as an address outside the library's assigned range, or reword the scenario note so that an in-block address can be "known-bad".
5. Optional test tightening: for each taught command, require an explanation row or bullet that names the argument, not a bare word match.

## Ports from A worth taking into B

- A's opening "how to answer" model: cite rows, say what changed, name the suspected attack, say what would confirm it. Add it near the top of `log-indicators.md`.
- A's "compare counts over equal intervals" advice.
- A's Smurf follow-up ("check for a corresponding flood of replies toward one victim") as an extra cell in B's non-log table.
- A's line "A quiet log cannot clear the accounts" for offline attacks.
- A's threshold sentence (raising it reduces false alarms and increases misses) under B's detection-method table, next to the AI row.
- A's file-based-indicator row (see correction 3).

Do not port A's `cipher` renaming, its `chmod` / `ls -l` / `getfacl` section (A6.6), or its sensor-log excerpts for the non-log attacks.
