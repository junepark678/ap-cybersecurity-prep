# Gate #65 — independent final review of the study collection (Fable report)

| | |
|---|---|
| Gate | Issue #65, "A6.12: Gate: accept the study collection for accuracy, coverage and consistency" |
| Reviewer | Claude Fable 5.2, acting as an independent clean-room review agent (one of the two reports the gate asks for) |
| Commit reviewed | `6c353d403c98f8375ba8ba01e853d89cb01d2e6c` ("Build the eight-week study plan, linked glossary and progress checklist (#64) (#171)", committed 2026-12-17T15:43:47+09:00) |
| Review date | 2026-12-17 |
| Verdict | **APPROVE** — no accuracy error, no unresolved discrepancy, every key reproduced, all gates green. Five low-severity findings (F1–F5) are recorded for the tracker; none makes a study statement or an answer key wrong. |
| Blind-answer seal | SHA-256 `8c87639dbe0e07b1f0a783470ce2077b37cbf79c656b1db2a59857b4a5dd8585`, sealed 2026-12-17T06:48:16Z, before any answer page or item record was opened |

## 1. Clean-room statement

**No reference material was read.** This review used only files inside the repository at the commit above and my own general knowledge. I did not open, search for or fetch the course and exam description or any text extracted from it, any scratchpad discovery file, any folder of reference screenshots, any third-party exam-app clone or its code, or the real exam app, its screenshots, help pages or published guides. I did not ask another agent to summarize any of those, and I started no sub-agents.

Inside the repository I also stayed away from material the brief excluded: `reviews/` (previous reviews and reports), `audits/`, `exams/` (mock exam items), `docs/clean-room/`, `docs/decisions/`, `blueprints/` and the application source under `app/`. None of them was opened. The repository's clean specs were enough to do the work; no gap had to be filled from outside.

Where this report says "the index" it means the repository's own framework index (`specs/framework/unit-*.yaml`) and `specs/scope-boundaries.md`. Comparison with the course description is out of scope for this gate and was not attempted.

## 2. Method

1. The commit was exported with a read-only archive of the exact SHA into an isolated temporary directory. The working checkout was not edited, no branch was changed, and nothing was written to GitHub. The only GitHub call was reading issue #65.
2. **Blind solve first.** I read the 24 topic student sheets (`worksheet.md`) and ten generated student sheets, solved every item, wrote my answers to one file, made it read-only and recorded its SHA-256. Only then did I open any `answers.md`, any `*-answers.md` or any item record (`items/qNN.yaml`), all of which carry keys.
3. The brief asked for generated "set 08" of each kind. Six kinds have a Set 08 (chmod, keyspace, login-window, packet-trace, request-class, rule-swap). Four kinds have no Set 08, because set numbers are generator seeds. For those I took the eighth set in the study index's listing order: file-access Set 14, key-exchange Set 32, numeric-to-string Set 18, string-to-numeric Set 55. This choice was fixed and written into the sealed file before any key was opened.
4. After sealing, keys were compared by script (answers page and item record for each topic item; answers page for each generated problem), and I read every topic answer page in full to check the explanations.
5. I read all five guides, the four reference sheets, the checklist, the glossary, the plan and the study index, re-derived worked examples by hand, re-ran every runnable command block I re-derived on a local Linux shell (GNU coreutils, OpenSSL 4.1.1), and ran the repository's gates in the project's locked environment (Python 3.12, offline).
6. Anchors, coverage tags, links and glossary quotations were re-checked with small scripts of my own, independent of the repository's tools.

## 3. Gate criteria at a glance

| Criterion from issue #65 | Result |
|---|---|
| Report names the commit reviewed and lists every file read | Met — header above, Appendix A |
| Worked examples re-derived: every one in the four reference files, at least five per guide, no unresolved discrepancy | Met — sections 6 and 7; 0 discrepancies |
| Solve table for every conceptual drill item and one generated worksheet per kind, key reproduced or finding raised | Met — section 8; 85/85 and 120/120 reproduced |
| `apcy study lint`, `apcy study coverage --require-full`, `apcy study run-examples` green; 79 checklist rows resolve | Met — sections 5 and 9 |
| Term-consistency table, each differing term resolved or filed | Met with one item to file (F1) — section 10 |
| One walked route per unit with the links used | Met — section 11 (see F5 for the last hop) |
| Every finding closed or deferred on the tracker with a reason; no reference material read | Findings F1–F5 handed to the gate owner for filing or deferral — section 13; statement in section 1 |

## 4. What was reviewed

- 5 unit guides (3,775 lines), 4 reference sheets (1,109 lines), plan, checklist (79 rows), glossary (832 entries), study index.
- 24 topic worksheets with 85 multiple-choice items, their 24 answer pages and 85 item records.
- 10 of the 100 generated procedural worksheets (one per kind, 12 problems each) and their answer pages.
- The framework index: 5 units, 24 topics, 79 learning objectives, 335 essential-knowledge statements, plus `specs/scope-boundaries.md`.

Appendix A lists every file and how deeply it was read.

## 5. Required gates at the reviewed commit

All commands were run from the exported tree in the locked environment. Every one exited 0.

| Command | Output | Exit |
|---|---|---|
| `apcy study lint` | `study lint passed` | 0 |
| `apcy study coverage --require-full` | `Wrote build/coverage.md` · `study coverage passed` | 0 |
| `apcy study run-examples` | `study run-examples passed` | 0 |
| `apcy study index --check` | `study index passed` | 0 |
| `apcy study drills --check` | `checked 48 sheets for 24 topics (85 items)` | 0 |
| `apcy drills generate --check` | `Verified 100 worksheet and answer pairs in study/drills/generated` | 0 |
| `apcy validate study/drills` | `ok (85 target(s))` · `content lint passed` | 0 |
| `apcy verify study/drills` | `apcy verify: ok (11 script-verified, 74 conceptual)` · `content lint passed` | 0 |

The first three are the gates the issue names. The other five are supporting checks. `build/coverage.md` was written only inside the temporary export.

## 6. Reference sheets — every worked example re-derived

Result: **every worked example in the four reference files reproduced. No discrepancy.**

### 6.1 `study/reference/permissions.md`

| # | Example | Stated result | My derivation | Re-run with real `chmod`/`stat` | Result |
|---|---|---|---|---|---|
| — | Read a long listing: `-rw-r-----` | owner rw-, group r--, others ---; 640 | 4+2 / 4 / 0 = 640 | — | OK |
| — | Convert one triplet at a time (r=4, w=2, x=1 table) | digits 0–7 per triplet | sums checked for all eight triplets | — | OK |
| 1 | `chmod 640` then `chmod 600` | `-rw-r-----` → `-rw-------`, 600 | same | identical | OK |
| 2 | `chmod 640` then `chmod 543` | `-rw-r-----` → `-r-xr---wx`, 543 | 5 = r-x, 4 = r--, 3 = -wx | identical | OK |
| 3 | `chmod 660` then `chmod 440` | `-rw-rw----` → `-r--r-----`, 440 | same | identical | OK |
| 4 | `chmod 755` then `chmod 750` | `-rwxr-xr-x` → `-rwxr-x---`, 750 | same | identical | OK |
| 5 | `chmod 440` then `chmod u+w` | `-r--r-----` → `-rw-r-----`, 640 | owner 4+2 = 6 | identical | OK |
| 6 | `chmod 640` then `chmod g+w` | `-rw-r-----` → `-rw-rw----`, 660 | group 4+2 = 6 | identical | OK |
| 7 | `chmod 644` then `chmod o-r` | `-rw-r--r--` → `-rw-r-----`, 640 | others 4−4 = 0 | identical | OK |
| 8 | `chmod 664` then `chmod go-rw` | `-rw-rw-r--` → `-rw-------`, 600 | group 6→0, others 4→0 | identical | OK |
| 9 | `chmod 600` then `chmod ug+rx` | `-rw-------` → `-rwxr-x---`, 750 | owner 6→7, group 0→5 | identical | OK |
| 10 | `chmod 754` then `chmod a-x` | `-rwxr-xr--` → `-rw-r--r--`, 644 | 7→6, 5→4, 4→4 | identical | OK |

### 6.2 `study/reference/firewall-tables.md`

| # | Example | Stated result | My trace | Result |
|---|---|---|---|---|
| — | Range `10.42.8.40 - 10.42.8.49` | ten addresses, both ends included | 49 − 40 + 1 = 10 | OK |
| — | Port range `8000-8002` | 8000, 8001, 8002 | three ports | OK |
| — | Prefix `10.42.9.0/24` | `.0` through `.255`; `10.42.90.7` fails | first three numbers fixed; third number 90 ≠ 9 | OK |
| — | Row written as a line (rule 3) | `Allow inbound TCP port 22 from 10.42.9.0/24;` | matches the table row | OK |
| 1 | Before swap · inbound TCP 443 from 10.42.8.49 | Rule 1 · Allow | last address of the range; all fields match | OK |
| 2 | Before swap · inbound TCP 443 from 10.42.8.50 | Rule 5 · Deny | misses 1 (source), 2–3 (port), 4 (direction); 5 matches | OK |
| 3 | Before swap · inbound TCP 22 from 10.42.9.7 | Rule 2 · Deny (rule 3 shadowed) | 1 fails on port; 2 matches any source | OK |
| 4 | Before swap · outbound UDP 123 from 10.42.6.12 | Rule 4 · Allow; other outbound traffic gets the implicit deny | 1–3 inbound only; 4 matches; rule 5 is inbound only | OK |
| 5 | After swap · inbound TCP 22 from 10.42.9.7 | Rule 2 · Allow | source inside /24; exception now first | OK |
| 6 | After swap · inbound TCP 22 from 10.42.8.7 | Rule 3 · Deny | third number 8 fails rule 2; rule 3 covers all sources | OK |

### 6.3 `study/reference/crypto-and-hashing.md`

| Example | Stated result | My derivation or re-run | Result |
|---|---|---|---|
| Keyspace table, n = 1, 4, 8, 16, 20 | 2, 16, 256, 65,536, 1,048,576; half-space 1, 8, 128, 32,768, 524,288 | 2^n and 2^(n−1) recomputed for all five rows | OK |
| Exact mean position of a search without repeats | (2^n + 1) / 2 | mean of 1..N is (N + 1)/2 with N = 2^n | OK |
| 128-bit key | 2^128 choices, about 2^127 tries | half of 2^128 | OK |
| Cross-algorithm comparison table (AES-256/128, RSA-4096/2048, RSA vs AES) | ranking only within one algorithm; AES block stays 128 bits | agrees with general knowledge and index 5.4.B | OK |
| AES file encryption and decryption (runnable block) | fixed-key, zero-IV, unsalted AES-128-CBC of an empty file prints `lU9k8uTobp7ugtICFmhImQ==`; a password-based encrypt and decrypt of that file returns the same line; both files hash to `f4ae84cd…d867` | one padding block of 16 bytes gives 24 Base64 characters; re-run on OpenSSL 4.1.1: all four output lines identical | OK |
| Exam-syntax pair `openssl enc -aes-128-cbc -e … -k password` / `-d … -k password` and its argument table | same password on both lines recovers the file | round trip re-run: plaintext restored; each argument meaning checked | OK |
| RSA key generation, public export, file encryption (runnable block and argument table) | 2048-bit pair; ciphertext 256 bytes (2048 ÷ 8); decrypts to the original; digests of input and output equal | 2048 ÷ 8 = 256; re-run: `256`, the same Base64 line and two equal `f4ae84cd…d867` digests | OK |
| Hash a file on each of three shells | Bash block prints `f4ae84cd…d867`; the Zsh and PowerShell rows show the same digits (PowerShell in capitals) | Bash block re-run with `sha256sum`, and `shasum -a 256` run as well: identical digest | OK |
| What a matching digest shows (runnable block) | unchanged file keeps `f4ae84cd…d867`; changed file gives `924066d6…b1c6` | re-run: both digests identical | OK |
| Hash properties, salting, password-attack family, file access commands | conceptual tables | checked statement by statement against index 4.2.A, 4.2.B, 4.4.D, 5.6.D and general knowledge | OK |

### 6.4 `study/reference/log-indicators.md`

| Example | Stated figure or reading | My derivation | Result |
|---|---|---|---|
| SQL injection excerpt | rows 3–6 span 39 seconds from one address; row 3 pairs an encoded quote with `WHERE`; its response is "about 24 times" row 1's (98,211 ÷ 4,120) | timestamps subtracted; 98,211 ÷ 4,120 = 23.8 | OK |
| Cross-site scripting excerpt | the same empty script tags, literal then encoded; Type I reflected, Type II stored | read from the rows; matches index 5.1.B.5–6 | OK |
| Buffer overflow attempt | 240 copies of `A` in the title against 11 characters in "river atlas"; worker crash in the same second, restart one second later | counted "river atlas" = 11 characters; timestamps compared across the two logs | OK |
| Directory traversal | parent-directory steps in the requested path | read from the rows | OK |
| Unusual access to stored data | rows 1–2 fit the duties; rows 3–5 are an overnight open, a copy to removable storage and a deletion | read from the rows (02:14:20, 02:14:58, 02:15:30) | OK |
| Decoy file opened | one alert row ties the open to an account; silence proves nothing | consistent with index 5.6.A.2 and 5.6.C | OK |
| Changed file digest | SHA-256 values, including the empty-file digest `e3b0c442…b855` and `924066d6…b1c6` | recomputed with `sha256sum` | OK |
| Repeated guessing at one account | five failures for one account from one address over 5 seconds; acceptance one second later | timestamps subtracted | OK |
| Sign-in with a stolen password | two morning successes from one address, then a 03:12 success from a different address | read from the rows | OK |
| Password spraying | rows 1–6 span 2 seconds; six cards, one attempt each, one source; row 6 succeeds | timestamps subtracted, accounts counted | OK |
| Credential stuffing | rows 1–4 span 1 second; factory default credentials; fourth attempt accepted | timestamps subtracted; default credentials filed as stuffing per index 4.2.B | OK |
| Piggybacking or tailgating | doors open 4–5 seconds in rows 1, 2 and 4; 37 seconds after one grant in row 3; a denial with zero seconds in row 5 | read and compared | OK |
| ARP poisoning | gateway address 10.42.0.1 first at the MAC ending `00:01`, later claimed twice at `c8:11`, the MAC of 10.42.200.17 | pairings traced row by row | OK |
| Network indicators of compromise | six blocked destination ports from one source in 1 second; 7,200 requests against a baseline of 180 is 40 times | timestamps subtracted; 7,200 ÷ 180 = 40 | OK |
| Other network evidence table | MAC flooding, smurf, DNS poisoning, evil twin, jamming evidence | matches index 3.5.E and Unit 3 | OK |
| AI detector threshold | an 82% score alerts above an 80% threshold and stays quiet at 90% | 82 > 80, 82 < 90 | OK |
| Signature / anomaly / hybrid table, detection-tools table | rankings, costs and roles | matches index 3.5.A–D | OK |

## 7. Guides — worked examples re-derived

Each guide was read in full. The table lists what I re-derived (more than five per guide). **No discrepancy in any guide.**

### Unit 1 · `study/guides/unit-1.md`

| Example (section) | Re-derivation | Result |
|---|---|---|
| Worked example · Read the message twice (1.1) | Tactics located in the message: threat of suspension = intimidation, two-minute limit = urgency, the request = reveal a code | OK |
| Worked example · Which rows belong together? (1.2) | Gaps of 16 s and 21 s; four failures in the burst; the late row is more than 6.5 h after (6 h 36 min 44 s) | OK |
| Check-yourself questions in 1.2, questions 1–4 | answered from the section before reading the answers | OK |
| Worked example · Inspect a network name (1.3) | `printf` output predicted character by character | OK |
| Worked example · Check the speaker and the claim separately (1.4) | each row of the speaker/claim table reasoned independently | OK |
| Worked example · Test the warning before trusting it (1.5) | 8 × 60 × 60 = 28,800 events read; 1,000,000 − 28,800 = 971,200 unread ("more than 970,000"); sliding-window counts 1, 1, 1, 2, 3, 4 (alert), 0 | OK |
| Check-yourself question 3 in 1.5 | failures at 09:00:01, :12, :23, :34 → three in the window, no alert | OK |

### Unit 2 · `study/guides/unit-2.md`

| Example (section) | Re-derivation | Result |
|---|---|---|
| Read an incident by phase (2.1) | the night at the library mapped to six phases in order | OK |
| Build a risk record (2.1) | likely × severe = High; possible × substantial = Moderate; the "wrong row" reading unlikely × severe = Moderate; check item unlikely × substantial = Low | OK |
| Build a risk record, annual figures (2.1) | 40 × $400 = $16,000; 6 × ($400 + $50) = $2,700 | OK |
| Decide what to do about the risk (2.1) | expected loss ¼ × 800 = 200 → 1/20 × 800 = 40; saving 160; cost 60 + 50 = 110; net gain 50 | OK |
| Classify a protection three ways (2.1) | lock = physical preventative; SIEM = technical detective; reader repair = physical corrective; IPS = technical corrective; camera = physical detective (index 2.1.F) | OK |
| Follow the people at the door (2.2) | three doorway accounts sorted into piggybacking, tailgating, needs investigation | OK |
| Write a physical risk finding (2.2) | walk-through ratings High / Moderate / Low against index 2.2.C | OK |
| Keep a critical desk running, power timeline (2.3) | UPS 8 min, generator start 3 min → 5 min reserve; a 10-min start leaves a 2-min gap; check item 9 − 6 = 3 min | OK |
| Keep a critical desk running, $350 budget (2.3) | 120 + 210 = 330 of 350 leaves 20, below the 30 needed | OK |
| Read the door records and test an explanation (2.4) | rows 2 (18 s) and 4 (13 s) exceed 8 s; row 3 is exactly 8 s and is not flagged; 09:46:20 + 18 s = 09:46:38; 14:07:30 + 13 s = 14:07:43; denial at 14:07:25 is 5 s earlier | OK |

### Unit 3 · `study/guides/unit-3.md`

| Example (section) | Re-derivation | Result |
|---|---|---|
| Worked example · Write a risk finding (3.1) | wall jack High, device directory Moderate, lobby display Low under index 3.1.C | OK |
| Worked example · Review a staff wireless installation (3.2) | six rows: keep WPA3, turn WPS off, beacons, MAC filter limits, individual logins, aim and power | OK |
| Worked example · Can a tablet reach the loans? and its check item (3.3) | allow / deny / allow with login / deny; 10.42.40.25 → deny | OK |
| Prefix size in the preview rules (3.4) | /24 covers 255 − 0 + 1 = 256 addresses | OK |
| Worked example · Write and trace the preview rules (3.4) | desk address .14 stops at row 3, allow; order table: 1-2-3-4 deny/allow, 3-2-1-4 allow/allow, 4-2-3-1 deny/deny; three printer rules | OK |
| Check yourself 3.4, questions 1–3 | row 4; rows 1 and 3; third answered by trace | OK |
| Worked example · How many alerts will Mira see? (3.5) | at 80%: 1 alert, event B missed; at 60%: 4 alerts, 2 of them false; check item at 70%: 2 alerts, 0 false positives, 0 misses | OK |
| Worked example · Choose a detector for each network (3.5) | signature / anomaly / hybrid chosen from the stated needs and budgets | OK |
| Worked example · Find the change in the logs (3.5) | ARP history; MAC flood counts 31 − 1 = 2,440 − 2,410 = 8,010 − 7,980 = 30; DNS 420 → 84 is an 80% drop; 900 ÷ 50 = 18 times | OK |

### Unit 4 · `study/guides/unit-4.md`

| Example (section) | Re-derivation | Result |
|---|---|---|
| Worked example · Record a defensible risk rating (4.1) | High / Moderate / Low rows against index 4.1.D | OK |
| How can a short result describe a long recording? (4.2) | SHA-256 and SHA-512 of an empty file are 64 and 128 hex characters; the three "Take 7" digest prefixes `71c66a10b084`, `931614cdc651`, `63bf3556f503` recomputed; 3-bit digest has 8 values so 9 inputs force a repeat; check item 4 bits → 17 inputs | OK |
| Count kinds of evidence (4.2) | five-row factor table: each pair classified by knowledge, possession, biometric | OK |
| Worked example · Configure the editing desk (4.2) | 13 characters rejected; fifth most recent password rejected; fourth failure locks; failures at 09:00, 09:01, 09:02, 09:04 → locked 09:04–09:14; a 09:12 attempt is still locked | OK |
| Read a scan report (4.3) | timeline 12:00, 12:03, 12:04, 12:30 and its check item | OK |
| Worked example · Which transfers can leave the desk? (4.3) | five packets traced to their first match; repair changes rule 3's destination to .72; check item stops at rule 4, deny | OK |
| Worked example · Compare the desk with policy (4.3); "Does a new name hide a file?" (4.4) | four policy rows compared with the desk settings; two files with identical contents and different names give the same digest | OK |
| Choose monitoring the device can sustain (4.4) | 6 × 8 = 48, 10 × 8 = 80, +20 budget arithmetic | OK |
| Worked example · Reconstruct the evening session (4.4) | rows 3–5 span 7 s; 3 failures is below the threshold of 4; session 64; check item 38 and 37 | OK |

### Unit 5 · `study/guides/unit-5.md`

| Example (section) | Re-derivation | Result |
|---|---|---|
| What can go wrong with a recording?; Worked example · Write the risk entry (5.1) | three incidents sorted into confidentiality, integrity, availability; risk entry High / Moderate / Low | OK |
| Trace size and location limits (5.1) | 55 bytes into a 40-byte buffer spills 15; check item: 70 bytes rejected at the limit writes 0 and is 30 over; three parent steps from `/var/www/images` reach `/` | OK |
| Worked example · Why can Mira edit?; Read a confidentiality policy from the middle level (5.2) | access-model table and the job-change case; Bell-LaPadula for an Internal subject: read Public and Internal, write Internal and Restricted | OK |
| Decode a file listing and change its permissions (5.2) | `-rw-r-----` = 640; 750, 543, 777 as strings; 640 `g+w` = 660 and `g-w` back to `-rw-r-----`; 640 `ug+rx` = `-rwxr-x---`; `a+r` = 754; `a-x` = 644; check item 750 → 740 → 640. Symbolic chains re-run with real `chmod` | OK |
| Count blocks and key bits separately; Worked example · Recover a disposable file (5.3) | 48 bytes = 3 blocks of 16; check item 64 ÷ 16 = 4; `openssl enc` round trip re-run (48 bytes in, 48 out) | OK |
| Reason about the cost of guessing (5.4) | 8-, 9- and 12-bit rows (256, 512, 4,096); 4 more bits = 16 times; check item 10 → 13 bits = 8 times | OK |
| Worked example · Follow a small file through RSA (5.4) | 12-byte file, 256-byte ciphertext, 12 bytes recovered; re-run on OpenSSL 4.1.1 | OK |
| Worked example · Review a batch of release slips (5.5) | sanitize / reject decisions row by row | OK |
| Reconstruct a night at the library (5.6) | audit rows matched to access log, decoy and digest evidence | OK |
| Worked example · Compare a trusted digest with a fresh reading (5.6) | SHA-256 of `Aisle 7` and `Aisle 8` (each with a trailing newline): `53593e04…29bd` and `dee22250…9ff9` recomputed; a mode change leaves the digest unchanged | OK |
| Read an application alert without overstating it (5.6) | request rows A–E classified; 8,700-byte cookie exceeds the 4,096 limit | OK |

### Discrepancy table

| # | File | Example | Stated | Derived | Status |
|---|---|---|---|---|---|
| — | — | — | — | — | No discrepancy found in any reference sheet, guide, answer key or key annotation |

## 8. Solve tables

### 8.1 Topic drills — 85 items, solved from the student sheets before any key was opened

"Sealed answer" is the letter in the sealed file. "Key (answers page)" is the letter in the topic's `answers.md` heading. "Key (item record)" is the `key` field of `items/qNN.yaml`. "Kind" is the first word of the item's review note. "Verify hook" is the registered checker, where the question is computable.

**Result: 85 of 85 keys reproduced.** Key distribution A 21, B 21, C 22, D 21. After comparison I read all 24 answer pages in full: every explanation and every per-option note is accurate, and none contradicts a guide, a reference sheet or the index.

| Item | LO | EK | Kind | Verify hook | Sealed answer | Key (answers page) | Key (item record) | Result |
|---|---|---|---|---|---|---|---|---|
| 1.1 Q1 | 1.1.A | 1.1.A.1 | recognition | none | B | B | B | match |
| 1.1 Q2 | 1.1.B | 1.1.B.2, 1.1.B.3 | application | none | A | A | A | match |
| 1.1 Q3 | 1.1.C | 1.1.C.1, 1.1.C.2 | reasoning | none | D | D | D | match |
| 1.2 Q1 | 1.2.B | 1.2.B.1 | recognition | none | C | C | C | match |
| 1.2 Q2 | 1.2.A | 1.2.A.2 | application | logs.count-matching | B | B | B | match |
| 1.2 Q3 | 1.2.C | 1.2.C.1, 1.2.C.3 | reasoning | none | D | D | D | match |
| 1.3 Q1 | 1.3.A | 1.3.A.2 | recognition | none | A | A | A | match |
| 1.3 Q2 | 1.3.C | 1.3.C.1, 1.3.C.2, 1.3.C.3 | application | none | C | C | C | match |
| 1.3 Q3 | 1.3.B | 1.3.B.1 | reasoning | none | B | B | B | match |
| 1.4 Q1 | 1.4.A | 1.4.A.5 | recognition | none | C | C | C | match |
| 1.4 Q2 | 1.4.B | 1.4.B.2 | application | none | A | A | A | match |
| 1.4 Q3 | 1.4.A | 1.4.A.3, 1.4.A.4 | reasoning | none | D | D | D | match |
| 1.5 Q1 | 1.5.B | 1.5.B.3 | recognition | none | B | B | B | match |
| 1.5 Q2 | 1.5.A | 1.5.A.1, 1.5.A.2, 1.5.A.3 | application | none | A | A | A | match |
| 1.5 Q3 | 1.5.B | 1.5.B.1, 1.5.B.2, 1.5.B.4 | reasoning | none | C | C | C | match |
| 2.1 Q1 | 2.1.E | 2.1.E.1, 2.1.E.3 | recognition | none | D | D | D | match |
| 2.1 Q2 | 2.1.A | 2.1.A.7 | application | none | A | A | A | match |
| 2.1 Q3 | 2.1.D | 2.1.D.1, 2.1.D.2 | application | none | B | B | B | match |
| 2.1 Q4 | 2.1.G | 2.1.G.1, 2.1.G.3 | reasoning | none | C | C | C | match |
| 2.2 Q1 | 2.2.A | 2.2.A.2, 2.2.A.3 | recognition | none | D | D | D | match |
| 2.2 Q2 | 2.2.B | 2.2.B.2, 2.2.B.3 | application | none | B | B | B | match |
| 2.2 Q3 | 2.2.C | 2.2.C.2, 2.2.C.3, 2.2.C.4 | reasoning | none | C | C | C | match |
| 2.3 Q1 | 2.3.A | 2.3.A.2 | recognition | none | B | B | B | match |
| 2.3 Q2 | 2.3.B | 2.3.B.4, 2.3.B.6 | application | none | A | A | A | match |
| 2.3 Q3 | 2.3.B | 2.3.B.1, 2.3.B.3, 2.3.B.8 | reasoning | none | D | D | D | match |
| 2.4 Q1 | 2.4.A | 2.4.A.1 | recognition | none | A | A | A | match |
| 2.4 Q2 | 2.4.B | 2.4.B.2 | application | none | D | D | D | match |
| 2.4 Q3 | 2.4.C | 2.4.C.1, 2.4.C.3 | reasoning | none | C | C | C | match |
| 3.1 Q1 | 3.1.A | 3.1.A.1 | recognition | none | C | C | C | match |
| 3.1 Q2 | 3.1.B | 3.1.B.4 | application | none | B | B | B | match |
| 3.1 Q3 | 3.1.C | 3.1.C.6, 3.1.C.4, 3.1.C.5 | reasoning | none | D | D | D | match |
| 3.2 Q1 | 3.2.A | 3.2.A.2 | recognition | none | C | C | C | match |
| 3.2 Q2 | 3.2.B | 3.2.B.4 | application | none | A | A | A | match |
| 3.2 Q3 | 3.2.B | 3.2.B.1, 3.2.B.3 | reasoning | none | B | B | B | match |
| 3.3 Q1 | 3.3.A | 3.3.A.1 | recognition | none | D | D | D | match |
| 3.3 Q2 | 3.3.B | 3.3.B.1, 3.3.B.2 | application | addresses.in-network | C | C | C | match |
| 3.3 Q3 | 3.3.B | 3.3.B.2, 3.3.B.4 | reasoning | none | A | A | A | match |
| 3.4 Q1 | 3.4.A | 3.4.A.2 | recognition | none | B | B | B | match |
| 3.4 Q2 | 3.4.B | 3.4.B.3 | application | firewall.packet-denied | C | C | C | match |
| 3.4 Q3 | 3.4.D | 3.4.D.1, 3.4.D.2 | application | addresses.outside-network | A | A | A | match |
| 3.4 Q4 | 3.4.C | 3.4.C.1, 3.4.C.2 | reasoning | none | D | D | D | match |
| 3.5 Q1 | 3.5.A | 3.5.A.2, 3.5.A.3, 3.5.A.4 | recognition | none | A | A | A | match |
| 3.5 Q2 | 3.5.E | 3.5.E.7 | application | logs.top-source | B | B | B | match |
| 3.5 Q3 | 3.5.B | 3.5.B.3, 3.5.B.4 | reasoning | none | D | D | D | match |
| 3.5 Q4 | 3.5.C | 3.5.C.1, 3.5.C.2, 3.5.C.3, 3.5.C.4 | reasoning | none | C | C | C | match |
| 4.1 Q1 | 4.1.B | 4.1.B.2 | recognition | none | B | B | B | match |
| 4.1 Q2 | 4.1.A | 4.1.A.1, 4.1.A.2, 4.1.A.3, 4.1.A.4 | application | none | D | D | D | match |
| 4.1 Q3 | 4.1.C | 4.1.C.4, 4.1.C.5, 4.1.C.6, 4.1.C.7 | application | none | B | B | B | match |
| 4.1 Q4 | 4.1.D | 4.1.D.1, 4.1.D.2, 4.1.D.4 | reasoning | none | A | A | A | match |
| 4.2 Q1 | 4.2.A | 4.2.A.3, 4.2.A.5, 4.2.A.6 | recognition | none | C | C | C | match |
| 4.2 Q2 | 4.2.C | 4.2.C.2, 4.2.C.3, 4.2.C.4, 4.2.C.6 | application | none | B | B | B | match |
| 4.2 Q3 | 4.2.D | 4.2.D.1, 4.2.D.2, 4.2.D.4, 4.2.D.5 | application | none | D | D | D | match |
| 4.2 Q4 | 4.2.B | 4.2.B.1, 4.2.B.3 | reasoning | none | C | C | C | match |
| 4.3 Q1 | 4.3.A | 4.3.A.1, 4.3.A.2, 4.3.A.3 | recognition | none | A | A | A | match |
| 4.3 Q2 | 4.3.B | 4.3.B.1, 4.3.B.2 | application | none | C | C | C | match |
| 4.3 Q3 | 4.3.C | 4.3.C.1, 4.3.C.2 | reasoning | none | A | A | A | match |
| 4.3 Q4 | 4.3.D | 4.3.D.2, 4.3.D.4 | reasoning | firewall.packet-allowed | D | D | D | match |
| 4.4 Q1 | 4.4.A | 4.4.A.4, 4.4.A.5 | recognition | none | D | D | D | match |
| 4.4 Q2 | 4.4.B | 4.4.B.1, 4.4.B.3 | application | none | B | B | B | match |
| 4.4 Q3 | 4.4.C | 4.4.C.1, 4.4.C.3 | reasoning | none | C | C | C | match |
| 4.4 Q4 | 4.4.D | 4.4.D.1, 4.4.D.3 | application | logs.top-account | A | A | A | match |
| 5.1 Q1 | 5.1.B | 5.1.B.7, 5.1.B.8 | recognition | none | C | C | C | match |
| 5.1 Q2 | 5.1.A | 5.1.A.2, 5.1.A.3 | application | none | A | A | A | match |
| 5.1 Q3 | 5.1.C | 5.1.C.1, 5.1.C.2 | reasoning | none | D | D | D | match |
| 5.1 Q4 | 5.1.B | 5.1.B.5, 5.1.B.6 | reasoning | none | B | B | B | match |
| 5.2 Q1 | 5.2.B | 5.2.B.1, 5.2.B.2 | recognition | none | B | B | B | match |
| 5.2 Q2 | 5.2.A | 5.2.A.2 | application | none | D | D | D | match |
| 5.2 Q3 | 5.2.D | 5.2.D.2, 5.2.D.3, 5.2.D.5, 5.2.D.7 | application | permissions.chmod-result | A | A | A | match |
| 5.2 Q4 | 5.2.C | 5.2.C.5, 5.2.C.6 | reasoning | none | A | A | A | match |
| 5.3 Q1 | 5.3.A | 5.3.A.1, 5.3.A.2 | recognition | none | D | D | D | match |
| 5.3 Q2 | 5.3.B | 5.3.B.1, 5.3.B.4 | application | none | C | C | C | match |
| 5.3 Q3 | 5.3.A | 5.3.A.4 | application | keys.which-key | B | B | B | match |
| 5.3 Q4 | 5.3.B | 5.3.B.1, 5.3.B.2 | reasoning | none | C | C | C | match |
| 5.4 Q1 | 5.4.A | 5.4.A.3, 5.4.A.4 | application | keys.which-key | A | A | A | match |
| 5.4 Q2 | 5.4.C | 5.4.C.3 | recognition | none | B | B | B | match |
| 5.4 Q3 | 5.4.B | 5.4.B.1, 5.4.B.2, 5.4.B.3, 5.4.B.5 | reasoning | none | C | C | C | match |
| 5.4 Q4 | 5.4.A | 5.4.A.3, 5.4.A.4 | reasoning | none | D | D | D | match |
| 5.5 Q1 | 5.5.A | 5.5.A.1, 5.5.A.2, 5.5.A.3 | recognition | none | B | B | B | match |
| 5.5 Q2 | 5.5.B | 5.5.B.2 | application | none | A | A | A | match |
| 5.5 Q3 | 5.5.A | 5.5.A.2 | reasoning | none | D | D | D | match |
| 5.5 Q4 | 5.5.B | 5.5.B.1, 5.5.B.2 | reasoning | none | B | B | B | match |
| 5.6 Q1 | 5.6.C | 5.6.C.1, 5.6.C.3 | recognition | none | C | C | C | match |
| 5.6 Q2 | 5.6.D | 5.6.D.1, 5.6.D.3 | application | hashes.displayed-equal | D | D | D | match |
| 5.6 Q3 | 5.6.B | 5.6.B.1, 5.6.B.2 | reasoning | none | C | C | C | match |
| 5.6 Q4 | 5.6.E | 5.6.E.2 | application | none | A | A | A | match |

### 8.2 Generated worksheets — one set per kind, 12 problems each

"Sealed answer" is copied from the sealed file. "Key" and "Key note" are copied from the set's answer page. Comparison ignores punctuation and connecting words only.

**Result: 120 of 120 keys reproduced.** I also re-derived every key note (the before → after octal modes, the "later matching rules skipped" lists, the "gives way to" rule pairs and the evidence counts): all are correct. The chmod set was additionally re-run with real `chmod`.

#### chmod · Set 08 ("Track a mode change") — `study/drills/generated/chmod/seed-08-12.md`

| # | Sealed answer | Key | Key note | Result |
|---|---|---|---|---|
| 1 | `-r-xr--r-- ; owner, group, other` | `-r-xr--r-- — owner, group, other` | 400 → 544 | match |
| 2 | `-rw------x ; owner, group, other` | `-rw------x — owner, group, other` | 445 → 601 | match |
| 3 | `-r-x-wxr-x ; owner, group, other` | `-r-x-wxr-x — owner, group, other` | 414 → 535 | match |
| 4 | `-r-x---r-- ; group, other` | `-r-x---r-- — group, other` | 540 → 504 | match |
| 5 | `-rw------- ; group` | `-rw------- — group` | 640 → 600 | match |
| 6 | `-rwxrwxrw- ; owner, group` | `-rwxrwxrw- — owner, group` | 436 → 776 | match |
| 7 | `-rw--wxrw- ; group, other` | `-rw--wxrw- — group, other` | 622 → 636 | match |
| 8 | `--wx--x--- ; owner, group` | `--wx--x--- — owner, group` | 700 → 310 | match |
| 9 | `-r-x------ ; owner, group, other` | `-r-x------ — owner, group, other` | 755 → 500 | match |
| 10 | `-rw-rw---- ; group, other` | `-rw-rw---- — group, other` | 622 → 660 | match |
| 11 | `--w------- ; owner, group, other` | `--w------- — owner, group, other` | 644 → 200 | match |
| 12 | `--w-r-xr-x ; owner, group` | `--w-r-xr-x — owner, group` | 005 → 255 | match |

12/12 reproduced.

#### keyspace · Set 08 ("Compare keyspaces") — `study/drills/generated/keyspace/seed-08-12.md`

| # | Sealed answer | Key | Key note | Result |
|---|---|---|---|---|
| 1 | `add 3 bits ; new length 57` | `+3 → 57 bits` | 2^3 = 8. | match |
| 2 | `2^179` | `2^179` | Two choices at each of 179 positions. | match |
| 3 | `B larger ; factor 32` | `B, factor 32` | 2^(63 − 58) = 32 | match |
| 4 | `2^219` | `2^219` | Half of 2^220. | match |
| 5 | `add 1 bit ; new length 114` | `+1 → 114 bits` | 2^1 = 2. | match |
| 6 | `add 11 bits ; new length 161` | `+11 → 161 bits` | 2^11 = 2048. | match |
| 7 | `2^38` | `2^38` | Half of 2^39. | match |
| 8 | `2^157` | `2^157` | Two choices at each of 157 positions. | match |
| 9 | `2^207` | `2^207` | Two choices at each of 207 positions. | match |
| 10 | `add 15 bits ; new length 198` | `+15 → 198 bits` | 2^15 = 32768. | match |
| 11 | `2^221` | `2^221` | Two choices at each of 221 positions. | match |
| 12 | `A larger ; factor 1024` | `A, factor 1024` | 2^(39 − 29) = 1024 | match |

12/12 reproduced.

#### numeric-to-string · Set 18 ("From octal to letters") — `study/drills/generated/numeric-to-string/seed-18-12.md`

| # | Sealed answer | Key | Key note | Result |
|---|---|---|---|---|
| 1 | `-wxrw--wx` | `-wxrw--wx` | 2+1 / 4+2 / 2+1 | match |
| 2 | `-wxr-xr-x` | `-wxr-xr-x` | 2+1 / 4+1 / 4+1 | match |
| 3 | `rw--w-r-x` | `rw--w-r-x` | 4+2 / 2 / 4+1 | match |
| 4 | `-w---xr-x` | `-w---xr-x` | 2 / 1 / 4+1 | match |
| 5 | `---rwx-w-` | `---rwx-w-` | 0 / 4+2+1 / 2 | match |
| 6 | `r-----rw-` | `r-----rw-` | 4 / 0 / 4+2 | match |
| 7 | `rw-r-xr-x` | `rw-r-xr-x` | 4+2 / 4+1 / 4+1 | match |
| 8 | `r-x-wxrw-` | `r-x-wxrw-` | 4+1 / 2+1 / 4+2 | match |
| 9 | `-w----r--` | `-w----r--` | 2 / 0 / 4 | match |
| 10 | `--x---rw-` | `--x---rw-` | 1 / 0 / 4+2 | match |
| 11 | `rw-r-----` | `rw-r-----` | 4+2 / 4 / 0 | match |
| 12 | `-wx---rwx` | `-wx---rwx` | 2+1 / 0 / 4+2+1 | match |

12/12 reproduced.

#### string-to-numeric · Set 55 ("From letters to octal") — `study/drills/generated/string-to-numeric/seed-55-12.md`

| # | Sealed answer | Key | Key note | Result |
|---|---|---|---|---|
| 1 | `351` | `351` | 2+1 / 4+1 / 1 | match |
| 2 | `551` | `551` | 4+1 / 4+1 / 1 | match |
| 3 | `302` | `302` | 2+1 / 0 / 2 | match |
| 4 | `030` | `030` | 0 / 2+1 / 0 | match |
| 5 | `252` | `252` | 2 / 4+1 / 2 | match |
| 6 | `320` | `320` | 2+1 / 2 / 0 | match |
| 7 | `522` | `522` | 4+1 / 2 / 2 | match |
| 8 | `513` | `513` | 4+1 / 1 / 2+1 | match |
| 9 | `345` | `345` | 2+1 / 4 / 4+1 | match |
| 10 | `175` | `175` | 1 / 4+2+1 / 4+1 | match |
| 11 | `207` | `207` | 2 / 0 / 4+2+1 | match |
| 12 | `050` | `050` | 0 / 4+1 / 0 | match |

12/12 reproduced.

#### file-access · Set 14 ("Which rights apply?") — `study/drills/generated/file-access/seed-14-12.md`

| # | Sealed answer | Key | Key note | Result |
|---|---|---|---|---|
| 1 | `group ; read` | `group — read` | r-- | match |
| 2 | `group ; write` | `group — write` | -w- | match |
| 3 | `owner, other` | `owner, other` | rwx / --- / r-x | match |
| 4 | `owner, group` | `owner, group` | rwx / r-x / --- | match |
| 5 | `owner ; read, write` | `owner — read, write` | rw- | match |
| 6 | `owner ; write` | `owner — write` | -w- | match |
| 7 | `owner ; read, write` | `owner — read, write` | rw- (owner takes precedence over group) | match |
| 8 | `group, other` | `group, other` | --x / rw- / rwx | match |
| 9 | `group ; write, execute` | `group — write, execute` | -wx | match |
| 10 | `other` | `other` | --- / --x / -w- | match |
| 11 | `owner ; read` | `owner — read` | r-- | match |
| 12 | `other ; read, write` | `other — read, write` | rw- | match |

12/12 reproduced.

#### key-exchange · Set 32 ("Follow the keys") — `study/drills/generated/key-exchange/seed-32-12.md`

| # | Sealed answer | Key | Key note | Result |
|---|---|---|---|---|
| 1 | `shared / shared ; F public / F private` | `shared → shared / F public → F private` | Recipients in order are A and F. | match |
| 2 | `shared / shared ; E public / E private` | `shared → shared / E public → E private` | Recipients in order are F and E. | match |
| 3 | `K public / K private ; shared / shared` | `K public → K private / shared → shared` | Recipients in order are K and F. | match |
| 4 | `shared / shared ; D public / D private` | `shared → shared / D public → D private` | Recipients in order are B and D. | match |
| 5 | `H public / H private ; A public / A private` | `H public → H private / A public → A private` | Recipients in order are H and A. | match |
| 6 | `H public / H private ; shared / shared` | `H public → H private / shared → shared` | Recipients in order are H and J. | match |
| 7 | `D public / D private ; shared / shared` | `D public → D private / shared → shared` | Recipients in order are D and A. | match |
| 8 | `shared / shared ; G public / G private` | `shared → shared / G public → G private` | Recipients in order are C and G. | match |
| 9 | `shared / shared ; L public / L private` | `shared → shared / L public → L private` | Recipients in order are K and L. | match |
| 10 | `shared / shared ; C public / C private` | `shared → shared / C public → C private` | Recipients in order are B and C. | match |
| 11 | `D public / D private ; I public / I private` | `D public → D private / I public → I private` | Recipients in order are D and I. | match |
| 12 | `H public / H private ; shared / shared` | `H public → H private / shared → shared` | Recipients in order are H and I. | match |

12/12 reproduced.

#### request-class · Set 08 ("Read a redacted request") — `study/drills/generated/request-class/seed-08-12.md`

| # | Sealed answer | Key | Key note | Result |
|---|---|---|---|---|
| 1 | `SQL injection` | `SQL injection` | A quote accompanies a database keyword. | match |
| 2 | `buffer overflow` | `buffer overflow` | The request reached 8548 bytes. | match |
| 3 | `directory traversal` | `directory traversal` | The GET path steps up a directory. | match |
| 4 | `SQL injection (blind note: keyword IN plus a double-quote token; answered on the reading that any quote token beside a keyword counts)` | `SQL injection` | A quote accompanies a database keyword. | match |
| 5 | `buffer overflow` | `buffer overflow` | The request reached 20081 bytes. | match |
| 6 | `SQL injection` | `SQL injection` | A quote accompanies a database keyword. | match |
| 7 | `buffer overflow` | `buffer overflow` | The request reached 19956 bytes. | match |
| 8 | `SQL injection` | `SQL injection` | A quote accompanies a database keyword. | match |
| 9 | `no indicator` | `no indicator` | Ordinary words, a plain path and a normal request size. | match |
| 10 | `buffer overflow` | `buffer overflow` | The request reached 17511 bytes. | match |
| 11 | `directory traversal` | `directory traversal` | The GET path steps up a directory. | match |
| 12 | `SQL injection` | `SQL injection` | A quote accompanies a database keyword. | match |

12/12 reproduced.

#### packet-trace · Set 08 ("Trace a packet") — `study/drills/generated/packet-trace/seed-08-12.md`

| # | Sealed answer | Key | Key note | Result |
|---|---|---|---|---|
| 1 | `rule 3 ; Deny` | `rule 3 — Deny` | Later matching rules skipped — 4, 5. | match |
| 2 | `rule 3 ; Allow` | `rule 3 — Allow` | Later matching rules skipped — 4, 5. | match |
| 3 | `rule 3 ; Deny` | `rule 3 — Deny` | Later matching rules skipped — 4, 5. | match |
| 4 | `rule 30 ; Allow` | `rule 30 — Allow` | Later matching rules skipped — 40, 50. | match |
| 5 | `rule 20 ; Allow` | `rule 20 — Allow` | Later matching rules skipped — 30, 50. | match |
| 6 | `rule 20 ; Allow` | `rule 20 — Allow` | Later matching rules skipped — 40, 60. | match |
| 7 | `rule 4 ; Allow` | `rule 4 — Allow` | Later matching rules skipped — 5, 6. | match |
| 8 | `rule 30 ; Deny` | `rule 30 — Deny` | Later matching rules skipped — 40. | match |
| 9 | `rule 3 ; Allow` | `rule 3 — Allow` | Later matching rules skipped — 5. | match |
| 10 | `rule 3 ; Allow` | `rule 3 — Allow` | Later matching rules skipped — 5, 6. | match |
| 11 | `rule 20 ; Allow` | `rule 20 — Allow` | Later matching rules skipped — 30, 40. | match |
| 12 | `rule 40 ; Deny` | `rule 40 — Deny` | Later matching rules skipped — 50, 60. | match |

12/12 reproduced.

#### rule-swap · Set 08 ("When does rule order matter?") — `study/drills/generated/rule-swap/seed-08-12.md`

| # | Sealed answer | Key | Key note | Result |
|---|---|---|---|---|
| 1 | `20 <-> 50 ; Deny` | `rules 20 and 50 — Deny` | Rule 20 (Allow) gives way to rule 50 (Deny). | match |
| 2 | `10 <-> 50 ; Allow` | `rules 10 and 50 — Allow` | Rule 20 (Deny) gives way to rule 50 (Allow). | match |
| 3 | `20 <-> 40 ; Deny` | `rules 20 and 40 — Deny` | Rule 30 (Allow) gives way to rule 40 (Deny). | match |
| 4 | `1 <-> 5 ; Allow` | `rules 1 and 5 — Allow` | Rule 2 (Deny) gives way to rule 5 (Allow). | match |
| 5 | `1 <-> 4 ; Allow` | `rules 1 and 4 — Allow` | Rule 3 (Deny) gives way to rule 4 (Allow). | match |
| 6 | `3 <-> 5 ; Allow` | `rules 3 and 5 — Allow` | Rule 4 (Deny) gives way to rule 5 (Allow). | match |
| 7 | `1 <-> 4 ; Deny` | `rules 1 and 4 — Deny` | Rule 2 (Allow) gives way to rule 4 (Deny). | match |
| 8 | `1 <-> 3 ; Deny` | `rules 1 and 3 — Deny` | Rule 2 (Allow) gives way to rule 3 (Deny). | match |
| 9 | `1 <-> 4 ; Deny` | `rules 1 and 4 — Deny` | Rule 3 (Allow) gives way to rule 4 (Deny). | match |
| 10 | `10 <-> 30 ; Allow` | `rules 10 and 30 — Allow` | Rule 20 (Deny) gives way to rule 30 (Allow). | match |
| 11 | `2 <-> 4 ; Deny` | `rules 2 and 4 — Deny` | Rule 2 (Allow) gives way to rule 4 (Deny). | match |
| 12 | `10 <-> 50 ; Allow` | `rules 10 and 50 — Allow` | Rule 20 (Deny) gives way to rule 50 (Allow). | match |

12/12 reproduced.

#### login-window · Set 08 ("Count failures and interpret a burst") — `study/drills/generated/login-window/seed-08-12.md`

| # | Sealed answer | Key | Key note | Result |
|---|---|---|---|---|
| 1 | `172.25.8.177=6, 172.25.8.111=7 ; busiest 172.25.8.111 ; password spraying` | `172.25.8.177 = 6, 172.25.8.111 = 7 — 172.25.8.111 — password spraying` | One common password across 7 accounts. | match |
| 2 | `10.42.6.83=7, 10.42.6.11=6 ; busiest 10.42.6.83 ; online guessing` | `10.42.6.83 = 7, 10.42.6.11 = 6 — 10.42.6.83 — online guessing` | 7 failures for one account. | match |
| 3 | `172.25.231.27=6, 172.25.231.30=4 ; busiest 172.25.231.27 ; online guessing` | `172.25.231.27 = 6, 172.25.231.30 = 4 — 172.25.231.27 — online guessing` | 6 failures for one account. | match |
| 4 | `172.25.135.151=6, 172.25.135.73=5 ; busiest 172.25.135.151 ; online guessing` | `172.25.135.151 = 6, 172.25.135.73 = 5 — 172.25.135.151 — online guessing` | 6 failures for one account. | match |
| 5 | `10.42.204.213=6, 10.42.204.158=4 ; busiest 10.42.204.213 ; credential stuffing` | `10.42.204.213 = 6, 10.42.204.158 = 4 — 10.42.204.213 — credential stuffing` | 6 accounts with distinct stolen pairs. | match |
| 6 | `10.42.94.131=6, 10.42.94.7=4 ; busiest 10.42.94.131 ; online guessing` | `10.42.94.131 = 6, 10.42.94.7 = 4 — 10.42.94.131 — online guessing` | 6 failures for one account. | match |
| 7 | `10.42.141.113=7, 10.42.141.36=5 ; busiest 10.42.141.113 ; online guessing` | `10.42.141.113 = 7, 10.42.141.36 = 5 — 10.42.141.113 — online guessing` | 7 failures for one account. | match |
| 8 | `10.42.72.10=6, 10.42.72.85=4 ; busiest 10.42.72.10 ; password spraying` | `10.42.72.10 = 6, 10.42.72.85 = 4 — 10.42.72.10 — password spraying` | One common password across 6 accounts. | match |
| 9 | `172.25.170.147=7, 172.25.170.13=6 ; busiest 172.25.170.147 ; password spraying` | `172.25.170.147 = 7, 172.25.170.13 = 6 — 172.25.170.147 — password spraying` | One common password across 7 accounts. | match |
| 10 | `172.25.193.86=5, 172.25.193.113=4 ; busiest 172.25.193.86 ; insufficient evidence` | `172.25.193.86 = 5, 172.25.193.113 = 4 — 172.25.193.86 — insufficient evidence` | 5 accounts, but password use is unknown. | match |
| 11 | `172.25.168.170=5, 172.25.168.109=6 ; busiest 172.25.168.109 ; password spraying` | `172.25.168.170 = 5, 172.25.168.109 = 6 — 172.25.168.109 — password spraying` | One common password across 6 accounts. | match |
| 12 | `10.42.19.92=6, 10.42.19.231=5 ; busiest 10.42.19.92 ; insufficient evidence` | `10.42.19.92 = 6, 10.42.19.231 = 5 — 10.42.19.92 — insufficient evidence` | 6 accounts, but password use is unknown. | match |

12/12 reproduced.

Note on request-class problem 4: the sheet shows a database keyword beside a double-quote token. I answered "SQL injection" on the reading that either quote character counts, and noted that reading in the sealed file. The key agrees, and guide 5.6 states the rule. See observation O2.

## 9. Coverage

Checked with my own script, independent of `apcy study coverage`.

| Check | Result |
|---|---|
| Checklist rows | 79 rows; 79 distinct LOs; none missing from and none extra to the index |
| Guide link of each row | 79/79: file exists, anchor resolves to a heading, and that heading's coverage tag names the row's LO |
| Row paraphrase | 79/79 identical to the index paraphrase |
| Drill link of each row | 79/79: points at the worksheet of the LO's own topic, and the file exists |
| LO tags in guides | all 79 LOs tagged in a heading of their own unit's guide |
| EK tags in guides | all 335 EK ids tagged in a heading of their own unit's guide; no unknown tag |
| Topics with drills | 24/24, three or four items each (15, 13, 17, 16, 24 by unit) |
| Drill items' framework ids | every item's EK ids sit under the item's LO; 162 of 335 EKs are touched directly by a drill item |
| LOs with a directly keyed drill item | 74/79; the other five are covered indirectly — finding F3 |
| Links in `study/**/*.md` | 1,818 relative links checked, 0 broken, 0 external |

## 10. Consistency

### 10.1 Against the index's classification rules

Spot-checked every rule in `specs/scope-boundaries.md` and the per-EK classification notes that the guides have to honor. All consistent:

| Rule (index location) | Guides, references and drills | Result |
|---|---|---|
| Six adversary motives (1.3.A.2) | six motives, same names | consistent |
| Jamming is denial of service (1.3.B) | Unit 1, Unit 3, drill 3.1 Q1 | consistent |
| Reviewers of AI proposals (1.5.A) | technician / detection engineer / programmer; drill 1.5 Q2 | consistent |
| IPS is corrective; IDS, SIEM and cameras are detective (2.1.F) | Unit 2 table; drill 2.1 Q4, 3.5 Q1 | consistent |
| Six layers versus five groups of controls (2.1.G.4) | Unit 2 | consistent |
| Piggybacking (admitted knowingly) versus tailgating (unnoticed) (2.2.A) | Unit 2, log-indicators, drill 2.2 Q1, 2.4 Q3 | consistent |
| MAC flooding grouped under eavesdropping; DNS poisoning under credential harvesting; smurf under DoS/DDoS (3.1.A) | Unit 3 | consistent |
| Risk tiers (2.2.C, 3.1.C, 4.1.D, 5.1.C) | all worked risk findings and drill items | consistent |
| WEP, WPA and WPS weak; WPA3 current (3.2.B) | Unit 3; drill 3.2 Q3 | consistent |
| Detection method rankings and costs (3.5.C–D, 4.4.B–C) | Unit 3, Unit 4, log-indicators; drills 3.5 Q4, 4.4 Q2–Q3 | consistent |
| Dictionary and brute force treated as offline; credential stuffing includes default credentials (4.2.B) | Unit 4, crypto reference, generated login-window sets | consistent |
| Password policy numbers (4.2.D) | Unit 4 editing-desk example; drill 4.2 Q3 | consistent |
| XSS Type I reflected, Type II stored (5.1.B.6) | Unit 5, log-indicators; drill 5.1 Q4 | consistent |
| DAC with administrator override; MAC naming rule; "write up, read down" (5.2.C) | Unit 5; drill 5.2 Q4; see F1 for the glossary | consistent in guides |
| Honeypot as a Unit 5 term (5.6.A) | Unit 5, log-indicators; drill 5.6 Q1 | consistent |

### 10.2 Glossary mechanics

- 832 entries: 737 plain definitions, 93 "see" redirects, and 2 definitions that also carry a "See also" cross-reference (MAC address and media access control (MAC) address).
- Every definition is a sentence quoted from each guide section it cites (my script found two entries, AES and asymmetric encryption, that differ from the guide only in inner bold markup).
- 70 terms are defined in more than one unit. In each case the guides use the identical sentence, so the glossary holds one definition per term.

### 10.3 Term-consistency table

Every term I found whose wording or meaning differs between files (guides, glossary, reference sheets, drills, index). "Resolved" means the difference is compatible and needs no change.

| Term | Where it differs | Assessment | Status |
|---|---|---|---|
| **MAC** | Glossary: "MAC: see Mandatory access control (MAC)". Unit 3 uses MAC for media access control throughout (MAC address, MAC spoofing, MAC flooding) and says so in its text; Unit 5 says MAC is mandatory access control there | Both guides disambiguate correctly. The glossary's bare-abbreviation entry gives only one of the two meanings | **To file — F1** |
| **IP** | Glossary: "IP: see intellectual property (IP)". Units 3 and 4 use IP for Internet Protocol (IP address, IP addressing) | Same pattern as MAC | **To file — F1** |
| PCI | "payment card information (PCI)" and "Payment Card Industry Data Security Standard (PCI DSS)" | Both headwords are present and correct; the bare "PCI" redirect goes to payment card information, the index's own term | Resolved |
| port | physical connector versus numbered logical endpoint | One glossary sentence covers both senses | Resolved |
| access control / access controls | "determines which actions a requester may perform" versus "who may use a resource and what they may do with it" | Singular concept and plural mechanisms; compatible | Resolved |
| ACL | network rule list (Units 3, 4, firewall reference) versus file access list (Unit 5 `getfacl`) | One definition, "for a resource or network connection", covers both | Resolved |
| anomaly detection / anomaly-based detection | two headwords, two sentences | Same meaning (departures from a baseline) | Resolved |
| access point (AP) / wireless access point (WAP) | "connects" versus "links wireless devices to a network" | Synonyms, both index terms | Resolved |
| motion detector / motion sensor | "reports movement" versus "signals movement in its detection area" | Synonyms | Resolved |
| false alarm / false alert / false positive | three headwords | Same meaning; false positive is the formal term | Resolved |
| credential capture / credential harvesting | collection "by an unauthorized party" versus "by deception" | Harvesting is the narrower, index-defined attack class | Resolved |
| one-time code / one-time password (OTP) / authentication login code | three headwords | Compatible descriptions of a single-use sign-in value | Resolved |
| checksum | Unit guide: value for detecting changes, sometimes noncryptographic. Crypto reference uses it beside "digest" | Reference keeps the same distinction | Resolved |
| hash / digest / message digest | "A hash is a content digest"; "message digest function computes a hash output" | Synonym chain, used the same way everywhere | Resolved |
| baseline | normal activity pattern (Units 3–4) versus trusted "baseline digest" (Unit 5, crypto reference) | Different objects, same idea of a trusted earlier state; never confused in context | Resolved |
| response | "what people or systems do about them" (threat response) versus HTTP response in Unit 5 logs | Glossary sentence has a dangling "them" (F2); the HTTP sense is ordinary usage | Resolved, wording under F2 |
| honeypot / decoy / decoy file | "A honeypot is a monitored decoy"; log-indicators says "decoy file (honeypot)" | Same thing | Resolved |
| brute force / dictionary attack | glossary sentences are generic; guides and crypto reference apply the index's offline convention | No conflict | Resolved |
| credential stuffing | "stolen or preset credentials" (glossary) versus "stolen pairs" in generated key notes | Preset means default credentials, as the index includes | Resolved |
| burst | used for the local counting rule in generated login-window sets and Unit 1 | Defined where used | Resolved |
| salt | "chosen separately for each stored password" (guide) versus per-account wording in the crypto reference | Equivalent | Resolved |
| keyspace | "possible keys at the chosen size" versus "counts possible keys" | Equivalent | Resolved |
| screened subnet / demilitarized zone (DMZ) | two headwords, one shared sentence | Synonyms by definition | Resolved |
| segment / subnet / VLAN | "one part of the network" / "shared IP address prefix" / "logical local network on switching equipment" | Three distinct, correct definitions | Resolved |
| piggybacking / tailgating | all files | Same distinction everywhere and in the index | Resolved |
| log / log file / system log / audit log | four headwords | Nested, compatible senses | Resolved |
| other / others | "others" in guides and permissions reference; "other" on generated sheets and in the index | Same permission class | Resolved, noted in O5 |
| alert threshold | Unit 3 worked example: "alert at or above the threshold", stated as that exercise's rule. log-indicators and drill 3.5 Q3: "above" | The index does not settle equality, and no example in the collection turns on a score equal to the threshold | **Low finding — F4** |

## 11. Walked study routes — one per unit

Each route starts at a checklist row in `study/checklist.md` and uses only links a student has. The last hop, worksheet to answers, has no direct link on topic worksheets; I used the adjacent "Answers" entry in the study index (`study/README.md`). See F5.

| Unit | Checklist row | Guide link in the row → section reached | Drill link in the row → question | How the section answers it | Answer link used → key |
|---|---|---|---|---|---|
| 1 | LO-1.2.A "Recognize the evidence that a login is being attacked by password guessing." | `guides/unit-1.md#worked-example--which-rows-belong-together-coverage-lo-12a-ek-12a1-ek-12a2` → "Worked example · Which rows belong together?" | `drills/unit-1/topic-1.2/worksheet.md` → Question 2 (count `Failed password` rows from 02:14:00 to 02:14:20 inclusive) | The section teaches counting failures inside a window with both ends included and skipping successes. Rows at 02:14:00, 02:14:08 and 02:14:20 fail; 02:14:10 is a success → 3 | `drills/unit-1/topic-1.2/answers.md` → "Question 2 • B" (3). Matches |
| 2 | LO-2.2.A "Recognize the physical attacks that occur most often." | `guides/unit-2.md#follow-the-people-at-the-door-coverage-lo-22a-ek-22a1-ek-22a2-ek-22a3-ek-22a4-ek-22a5-ek-22a6` → "Follow the people at the door" | `drills/unit-2/topic-2.2/worksheet.md` → Question 1 (which report describes tailgating) | The section separates tailgating (following unnoticed) from piggybacking (admitted knowingly), shoulder surfing and card cloning → the visitor who slipped in behind an unaware employee | `drills/unit-2/topic-2.2/answers.md` → "Question 1 • D". Matches |
| 3 | LO-3.4.B "Explain how a firewall's rule list governs which traffic may cross the network boundary in either direction." | `guides/unit-3.md#read-a-rule-from-one-side-of-the-boundary-coverage-lo-34b-ek-34b1-ek-34b2-ek-34b3` → "Read a rule from one side of the boundary" | `drills/unit-3/topic-3.4/worksheet.md` → Question 2 (which test packet the four-rule table denied) | The section teaches reading a row across, all conditions must fit, first complete match decides. Only rule 2 denies: TCP, port 443, source 10.42.7.0–10.42.7.255 → the TCP 443 packet from 10.42.7.18 | `drills/unit-3/topic-3.4/answers.md` → "Question 2 • C". Matches |
| 4 | LO-4.2.C "Classify ways to verify a user's identity and recognize multifactor combinations." | `guides/unit-4.md#count-kinds-of-evidence-coverage-lo-42c-ek-42c1-ek-42c2-ek-42c3-ek-42c4-ek-42c5-ek-42c6` → "Count kinds of evidence" | `drills/unit-4/topic-4.2/worksheet.md` → Question 2 (which two-check plan is not two factor types) | The section counts factor types, not checks. Password plus security answer are both knowledge → Plan 2 | `drills/unit-4/topic-4.2/answers.md` → "Question 2 • B". Matches |
| 5 | LO-5.2.D "Read Linux file permissions and write changes in numeric or symbolic form." | `guides/unit-5.md#decode-a-file-listing-and-change-its-permissions-coverage-lo-52d-ek-52d1-ek-52d2-ek-52d3-ek-52d4-ek-52d5-ek-52d6-ek-52d7` → "Decode a file listing and change its permissions" | `drills/unit-5/topic-5.2/worksheet.md` → Question 3 (`-rw-rw----` then `chmod ug-w`) | The section teaches skipping the type character, reading triplets and applying a symbolic change to the named classes: owner and group lose `w` → `r--r-----` | `drills/unit-5/topic-5.2/answers.md` → "Question 3 • A". Matches |

All five anchors resolved, each section's coverage tag names the row's LO, each topic worksheet holds an item keyed to that LO, and each key matched my sealed answer. The LO-5.2.D route also continues naturally to the reference sheet `study/reference/permissions.md` and the four permission kinds of generated worksheets, which the study index and plan link.

## 12. Safety and fiction

Scanned every file under `study/` by pattern, and read the guides, references and sampled sheets by eye.

| Check | Result |
|---|---|
| Real organizations, products as marks, exam-owner marks | No "College Board" or "Bluebook" anywhere under `study/`. "AP" appears only as "access point (AP)" |
| URLs | Only `https://pinecross.test/...` (reserved test domain) and the W3C SVG namespace |
| Domains | Only `pinecross.test` |
| IPv4 addresses | All inside 10.42.0.0/16 or 172.25.0.0/16 (private ranges) |
| MAC addresses | All begin `02:5a:10:` (locally administered) |
| People and organizations | Fictional: Mira Vale, Asha Flint, Leah Neri, Ren Mori, Kim Soto, Nicolette Grey; Pinecross Library, Kitewater College, Opalstream Club, Thimblerock Press, Alderplait Gardens, Crocusmere Theater. Usernames and hostnames match the `study` pool in `registry/scenarios.yaml` |
| Runnable blocks | Only `touch`, `chmod`, `stat`, `openssl`, `sha256sum`, `shasum`, `printf`, `cat`, on throwaway files in a practice directory. Nothing is executed as a program, nothing touches the network |
| Attack examples | Defensive and redacted: injection payloads shown as `[omitted]`, script tags shown empty, the overflow shown as a run of 240 "A" characters. No working exploit, payload or target |
| Passwords and keys | Disposable placeholders used only inside the examples; RSA keys are generated fresh by the reader |
| Figures | 14 original SVGs under `study/assets/`: no scripts, no external references, no embedded raster images |

Nothing unsafe and nothing real was found.

## 13. Findings

None of these is an accuracy error. All are low severity. The gate asks that each be closed or deferred on the tracker with a reason; the gate owner does that filing.

| ID | Severity | Area | Finding | Evidence | Suggested resolution |
|---|---|---|---|---|---|
| F1 | Low | Term consistency (glossary) | Bare-abbreviation entries give one meaning where the collection uses two. `MAC` redirects only to mandatory access control, though Unit 3 uses MAC for media access control on 17 lines. `IP` redirects only to intellectual property, though Units 3 and 4 use IP for Internet Protocol | `study/glossary.md`: "**MAC**: see **Mandatory access control (MAC)**" and "**IP**: see **intellectual property (IP)**". Index note for 5.2.C: "Always write out the full name of whichever meaning is intended." The guides themselves do this correctly | File. Give each bare abbreviation both meanings, for example "MAC: see mandatory access control (MAC); for the hardware address see media access control (MAC) address", and the same for IP. The glossary is generated, so the fix belongs in the generator or in the guides' key-term lists, followed by regeneration |
| F2 | Low | Usability (glossary) | About 40 definitions are single sentences lifted from running text and keep a pronoun or "such" whose antecedent stayed behind in the guide | Examples: response — "what people or systems do about them"; access log — "Its…"; card cloning — "that credential"; zero day — "such a newly discovered flaw"; compromised device — "It spreads…"; simple security property and star property — "Its…"; low value, noncritical, minimal impact — "Here it…" | File with F1 or defer. Each sentence is true in its guide and the entry links back to the section, so no student is misled, but the entries do not stand alone. Fix by rewording the key-term sentences in the guides so each is self-contained |
| F3 | Low (advisory) | Coverage (drills) | Five learning objectives have no topic drill item keyed to them: 2.1.B, 2.1.C, 2.1.F, 3.5.D, 5.6.A | Item records' `lo` fields. Each is exercised indirectly: 2.1 Q3 (adversary type), 2.1 Q2 (attack phase), 2.1 Q4 (control type), 3.5 Q4 (cost of a method), 5.6 Q1 and Q3 (decoys, records, integrity checks) | Defer. The gate's coverage rule, "every topic has drills", is met, and the checklist rows for these LOs still lead to a worksheet that tests them. Re-key or add items when the drill bank is next extended |
| F4 | Low | Wording (threshold boundary) | Unit 3's worked example applies "alert at or above the threshold", while `study/reference/log-indicators.md` and drill 3.5 Q3 say an alert fires "above" the threshold | `study/guides/unit-3.md`, "Worked example · How many alerts will Mira see?"; log-indicators "would alert above an 80% threshold" | Defer or fix in one line. The guide states its rule explicitly as the exercise rule, the index is silent on equality, and no example or drill has a score equal to the threshold, so no answer changes. One sentence in the reference ("use the stated rule when a score equals the threshold") would close it |
| F5 | Low | Usability (navigation) | Topic worksheets carry no link to their answer page, and the checklist links only to the worksheet. Guides carry no links to drills or reference sheets. The last hop of every checklist route therefore goes back through the study index | 0 links in the 24 `worksheet.md` and 24 `answers.md` files; 0 links from guides to `drills/` or `reference/`. Generated worksheets do end with "Check your answers" | File or defer. The route works, because the index lists each topic's worksheet and answers on adjacent lines. A "Check your answers" link at the foot of each topic worksheet, as the generated sheets have, would complete it |

### Observations (no action required)

| ID | Observation |
|---|---|
| O1 | The study index lists generated sets in text order, so Set 158 comes before Set 18 and Set 109 before Set 27. Set numbers are seeds, and four kinds have no Set 08 |
| O2 | The request-class sheets do not state the indicator rule on the page (a quote token beside a database keyword, either quote character). Guide 5.6 and `docs/study/drills.md` explain it |
| O3 | Glossary links lead to the section that holds a topic's key-terms list, usually the topic's last subsection, so a term such as "star property" links to "Decode a file listing and change its permissions". The glossary header says this is by design |
| O4 | The plan's first pass is uneven: week 1 has 31 class periods, week 2 has 49, week 3 has 30. The order by increasing periods (10, 21, 23, 26, 30) matches the index's `suggested_periods` |
| O5 | Terms defined only in reference sheets (shadowing, implicit and explicit deny, wildcard, prefix, baseline digest) are not in the glossary, which by its header covers the guides' key-term lists only. The permission class is "others" in the guides and permissions reference and "other" on generated sheets and in the index |
| O6 | `study/guides/README.md` is a one-line milestone note, and `study/drills/README.md` opens with authoring rules before the student-facing table of procedural worksheets. The checklist and plan list five mock exams as "not yet released", which is expected and out of scope here |

## 14. Verdict

**APPROVE.**

- Accuracy: every reference worked example and 46 guide examples or example groups re-derived with no discrepancy; all 85 topic keys and 120 generated keys reproduced blind; every answer explanation read and found correct.
- Consistency: no contradiction between a guide and a reference sheet, another guide or the index's classification rules. One glossary term-consistency item to file (F1).
- Coverage: 79 of 79 checklist anchors resolve to sections tagged with their LO; all 335 EK ids mapped; all 24 topics have drills.
- Drills: solved from the student sheets and sealed before any key was read.
- Usability: one route per unit walked end to end.
- Safety: every artifact fictional and safe.
- Gates: `apcy study lint`, `apcy study coverage --require-full` and `apcy study run-examples` green at the reviewed commit, with five supporting checks also green.

Condition for closing the gate, which belongs to the gate owner and not to this review: F1 to F5 are each filed or deferred on the tracker with a reason, as the issue requires. None of them blocks acceptance of the collection's content.

### Limits of this review

- I did not compare anything with the course description; the gate excludes that.
- I solved 10 of the 100 generated sets. The other 90 pairs were verified only by `apcy drills generate --check` and by the safety pattern scan.
- The 14 SVG figures were scanned for unsafe content and their text alternatives were read in the guides; I did not render them.
- Item records were compared by script (key, LO, EK ids, review note, verify hook); I read a handful in full. The student-facing content of all 85 items was read on the worksheets and answer pages.

## Appendix A. Every file read

Paths are relative to the repository root at the reviewed commit. Nothing outside this list was opened, apart from tool source loaded by the `apcy` commands when they ran.

### A.1 Tracker

- Issue #65 (read with `gh issue view 65`; no write)

### A.2 Study materials read in full

- `study/README.md (study index: all four sections read; every link also resolved by script)`
- `study/plan.md`
- `study/checklist.md`
- `study/glossary.md (all 832 entries, read with link targets stripped)`
- `study/guides/README.md`
- `study/guides/unit-1.md`
- `study/guides/unit-2.md`
- `study/guides/unit-3.md`
- `study/guides/unit-4.md`
- `study/guides/unit-5.md`
- `study/reference/README.md`
- `study/reference/crypto-and-hashing.md`
- `study/reference/firewall-tables.md`
- `study/reference/log-indicators.md`
- `study/reference/permissions.md`
- `study/drills/README.md`

### A.3 Topic student sheets — read in full and solved before sealing (24)

- `study/drills/unit-1/topic-1.1/worksheet.md`
- `study/drills/unit-1/topic-1.2/worksheet.md`
- `study/drills/unit-1/topic-1.3/worksheet.md`
- `study/drills/unit-1/topic-1.4/worksheet.md`
- `study/drills/unit-1/topic-1.5/worksheet.md`
- `study/drills/unit-2/topic-2.1/worksheet.md`
- `study/drills/unit-2/topic-2.2/worksheet.md`
- `study/drills/unit-2/topic-2.3/worksheet.md`
- `study/drills/unit-2/topic-2.4/worksheet.md`
- `study/drills/unit-3/topic-3.1/worksheet.md`
- `study/drills/unit-3/topic-3.2/worksheet.md`
- `study/drills/unit-3/topic-3.3/worksheet.md`
- `study/drills/unit-3/topic-3.4/worksheet.md`
- `study/drills/unit-3/topic-3.5/worksheet.md`
- `study/drills/unit-4/topic-4.1/worksheet.md`
- `study/drills/unit-4/topic-4.2/worksheet.md`
- `study/drills/unit-4/topic-4.3/worksheet.md`
- `study/drills/unit-4/topic-4.4/worksheet.md`
- `study/drills/unit-5/topic-5.1/worksheet.md`
- `study/drills/unit-5/topic-5.2/worksheet.md`
- `study/drills/unit-5/topic-5.3/worksheet.md`
- `study/drills/unit-5/topic-5.4/worksheet.md`
- `study/drills/unit-5/topic-5.5/worksheet.md`
- `study/drills/unit-5/topic-5.6/worksheet.md`

### A.4 Generated student sheets — read in full and solved before sealing (10)

- `study/drills/generated/chmod/seed-08-12.md`
- `study/drills/generated/file-access/seed-14-12.md`
- `study/drills/generated/key-exchange/seed-32-12.md`
- `study/drills/generated/keyspace/seed-08-12.md`
- `study/drills/generated/login-window/seed-08-12.md`
- `study/drills/generated/numeric-to-string/seed-18-12.md`
- `study/drills/generated/packet-trace/seed-08-12.md`
- `study/drills/generated/request-class/seed-08-12.md`
- `study/drills/generated/rule-swap/seed-08-12.md`
- `study/drills/generated/string-to-numeric/seed-55-12.md`

### A.5 Opened only after sealing — topic answer pages, read in full (24)

- `study/drills/unit-1/topic-1.1/answers.md`
- `study/drills/unit-1/topic-1.2/answers.md`
- `study/drills/unit-1/topic-1.3/answers.md`
- `study/drills/unit-1/topic-1.4/answers.md`
- `study/drills/unit-1/topic-1.5/answers.md`
- `study/drills/unit-2/topic-2.1/answers.md`
- `study/drills/unit-2/topic-2.2/answers.md`
- `study/drills/unit-2/topic-2.3/answers.md`
- `study/drills/unit-2/topic-2.4/answers.md`
- `study/drills/unit-3/topic-3.1/answers.md`
- `study/drills/unit-3/topic-3.2/answers.md`
- `study/drills/unit-3/topic-3.3/answers.md`
- `study/drills/unit-3/topic-3.4/answers.md`
- `study/drills/unit-3/topic-3.5/answers.md`
- `study/drills/unit-4/topic-4.1/answers.md`
- `study/drills/unit-4/topic-4.2/answers.md`
- `study/drills/unit-4/topic-4.3/answers.md`
- `study/drills/unit-4/topic-4.4/answers.md`
- `study/drills/unit-5/topic-5.1/answers.md`
- `study/drills/unit-5/topic-5.2/answers.md`
- `study/drills/unit-5/topic-5.3/answers.md`
- `study/drills/unit-5/topic-5.4/answers.md`
- `study/drills/unit-5/topic-5.5/answers.md`
- `study/drills/unit-5/topic-5.6/answers.md`

### A.6 Opened only after sealing — generated answer pages, read in full (10)

- `study/drills/generated/chmod/seed-08-12-answers.md`
- `study/drills/generated/file-access/seed-14-12-answers.md`
- `study/drills/generated/key-exchange/seed-32-12-answers.md`
- `study/drills/generated/keyspace/seed-08-12-answers.md`
- `study/drills/generated/login-window/seed-08-12-answers.md`
- `study/drills/generated/numeric-to-string/seed-18-12-answers.md`
- `study/drills/generated/packet-trace/seed-08-12-answers.md`
- `study/drills/generated/request-class/seed-08-12-answers.md`
- `study/drills/generated/rule-swap/seed-08-12-answers.md`
- `study/drills/generated/string-to-numeric/seed-55-12-answers.md`

### A.7 Opened only after sealing — item records (85)

Every record was loaded by script and its `key`, `lo`, `ek`, `review_note` and `verification` fields compared. Records for 1.1 Q1, 1.2 Q2, 2.2 Q1, 3.4 Q2, 4.2 Q2 and 5.2 Q3 were also read by eye, in full or in large part.

- `study/drills/unit-1/topic-1.1/items/q01.yaml`
- `study/drills/unit-1/topic-1.1/items/q02.yaml`
- `study/drills/unit-1/topic-1.1/items/q03.yaml`
- `study/drills/unit-1/topic-1.2/items/q01.yaml`
- `study/drills/unit-1/topic-1.2/items/q02.yaml`
- `study/drills/unit-1/topic-1.2/items/q03.yaml`
- `study/drills/unit-1/topic-1.3/items/q01.yaml`
- `study/drills/unit-1/topic-1.3/items/q02.yaml`
- `study/drills/unit-1/topic-1.3/items/q03.yaml`
- `study/drills/unit-1/topic-1.4/items/q01.yaml`
- `study/drills/unit-1/topic-1.4/items/q02.yaml`
- `study/drills/unit-1/topic-1.4/items/q03.yaml`
- `study/drills/unit-1/topic-1.5/items/q01.yaml`
- `study/drills/unit-1/topic-1.5/items/q02.yaml`
- `study/drills/unit-1/topic-1.5/items/q03.yaml`
- `study/drills/unit-2/topic-2.1/items/q01.yaml`
- `study/drills/unit-2/topic-2.1/items/q02.yaml`
- `study/drills/unit-2/topic-2.1/items/q03.yaml`
- `study/drills/unit-2/topic-2.1/items/q04.yaml`
- `study/drills/unit-2/topic-2.2/items/q01.yaml`
- `study/drills/unit-2/topic-2.2/items/q02.yaml`
- `study/drills/unit-2/topic-2.2/items/q03.yaml`
- `study/drills/unit-2/topic-2.3/items/q01.yaml`
- `study/drills/unit-2/topic-2.3/items/q02.yaml`
- `study/drills/unit-2/topic-2.3/items/q03.yaml`
- `study/drills/unit-2/topic-2.4/items/q01.yaml`
- `study/drills/unit-2/topic-2.4/items/q02.yaml`
- `study/drills/unit-2/topic-2.4/items/q03.yaml`
- `study/drills/unit-3/topic-3.1/items/q01.yaml`
- `study/drills/unit-3/topic-3.1/items/q02.yaml`
- `study/drills/unit-3/topic-3.1/items/q03.yaml`
- `study/drills/unit-3/topic-3.2/items/q01.yaml`
- `study/drills/unit-3/topic-3.2/items/q02.yaml`
- `study/drills/unit-3/topic-3.2/items/q03.yaml`
- `study/drills/unit-3/topic-3.3/items/q01.yaml`
- `study/drills/unit-3/topic-3.3/items/q02.yaml`
- `study/drills/unit-3/topic-3.3/items/q03.yaml`
- `study/drills/unit-3/topic-3.4/items/q01.yaml`
- `study/drills/unit-3/topic-3.4/items/q02.yaml`
- `study/drills/unit-3/topic-3.4/items/q03.yaml`
- `study/drills/unit-3/topic-3.4/items/q04.yaml`
- `study/drills/unit-3/topic-3.5/items/q01.yaml`
- `study/drills/unit-3/topic-3.5/items/q02.yaml`
- `study/drills/unit-3/topic-3.5/items/q03.yaml`
- `study/drills/unit-3/topic-3.5/items/q04.yaml`
- `study/drills/unit-4/topic-4.1/items/q01.yaml`
- `study/drills/unit-4/topic-4.1/items/q02.yaml`
- `study/drills/unit-4/topic-4.1/items/q03.yaml`
- `study/drills/unit-4/topic-4.1/items/q04.yaml`
- `study/drills/unit-4/topic-4.2/items/q01.yaml`
- `study/drills/unit-4/topic-4.2/items/q02.yaml`
- `study/drills/unit-4/topic-4.2/items/q03.yaml`
- `study/drills/unit-4/topic-4.2/items/q04.yaml`
- `study/drills/unit-4/topic-4.3/items/q01.yaml`
- `study/drills/unit-4/topic-4.3/items/q02.yaml`
- `study/drills/unit-4/topic-4.3/items/q03.yaml`
- `study/drills/unit-4/topic-4.3/items/q04.yaml`
- `study/drills/unit-4/topic-4.4/items/q01.yaml`
- `study/drills/unit-4/topic-4.4/items/q02.yaml`
- `study/drills/unit-4/topic-4.4/items/q03.yaml`
- `study/drills/unit-4/topic-4.4/items/q04.yaml`
- `study/drills/unit-5/topic-5.1/items/q01.yaml`
- `study/drills/unit-5/topic-5.1/items/q02.yaml`
- `study/drills/unit-5/topic-5.1/items/q03.yaml`
- `study/drills/unit-5/topic-5.1/items/q04.yaml`
- `study/drills/unit-5/topic-5.2/items/q01.yaml`
- `study/drills/unit-5/topic-5.2/items/q02.yaml`
- `study/drills/unit-5/topic-5.2/items/q03.yaml`
- `study/drills/unit-5/topic-5.2/items/q04.yaml`
- `study/drills/unit-5/topic-5.3/items/q01.yaml`
- `study/drills/unit-5/topic-5.3/items/q02.yaml`
- `study/drills/unit-5/topic-5.3/items/q03.yaml`
- `study/drills/unit-5/topic-5.3/items/q04.yaml`
- `study/drills/unit-5/topic-5.4/items/q01.yaml`
- `study/drills/unit-5/topic-5.4/items/q02.yaml`
- `study/drills/unit-5/topic-5.4/items/q03.yaml`
- `study/drills/unit-5/topic-5.4/items/q04.yaml`
- `study/drills/unit-5/topic-5.5/items/q01.yaml`
- `study/drills/unit-5/topic-5.5/items/q02.yaml`
- `study/drills/unit-5/topic-5.5/items/q03.yaml`
- `study/drills/unit-5/topic-5.5/items/q04.yaml`
- `study/drills/unit-5/topic-5.6/items/q01.yaml`
- `study/drills/unit-5/topic-5.6/items/q02.yaml`
- `study/drills/unit-5/topic-5.6/items/q03.yaml`
- `study/drills/unit-5/topic-5.6/items/q04.yaml`

### A.8 Clean specs and documentation

- `specs/framework/README.md`
- `specs/framework/unit-1.yaml (every topic, LO and EK loaded by script; ids, paraphrases, term lists and classification notes extracted and consulted)`
- `specs/framework/unit-2.yaml (every topic, LO and EK loaded by script; ids, paraphrases, term lists and classification notes extracted and consulted)`
- `specs/framework/unit-3.yaml (every topic, LO and EK loaded by script; ids, paraphrases, term lists and classification notes extracted and consulted)`
- `specs/framework/unit-4.yaml (every topic, LO and EK loaded by script; ids, paraphrases, term lists and classification notes extracted and consulted)`
- `specs/framework/unit-5.yaml (every topic, LO and EK loaded by script; ids, paraphrases, term lists and classification notes extracted and consulted)`
- `specs/scope-boundaries.md`
- `docs/study/index.md`
- `docs/study/drills.md`

### A.9 Consulted in part

- `pyproject.toml (tool entry points and Python version)`
- `Makefile (setup and check targets)`
- `registry/scenarios.yaml (the `study` pool only, by search)`
- `build/coverage.md (generated by the coverage gate inside the temporary export; head read)`

### A.10 Scanned by script, not read

- The 14 SVG figures under `study/assets/` (checked for scripts, external references and embedded images):
- `study/assets/unit-1-privacy.svg`
- `study/assets/unit-2-attack-phases.svg`
- `study/assets/unit-2-defense-layers.svg`
- `study/assets/unit-2-library-floorplan.svg`
- `study/assets/unit-3-alert-threshold.svg`
- `study/assets/unit-3-arp-poisoning.svg`
- `study/assets/unit-3-segments.svg`
- `study/assets/unit-4-first-match.svg`
- `study/assets/unit-4-password-checks.svg`
- `study/assets/unit-4-salted-hashing.svg`
- `study/assets/unit-5/levels.svg`
- `study/assets/unit-5/permission-string.svg`
- `study/assets/unit-5/public-key-flow.svg`
- `study/assets/unit-5/traversal-climb.svg`
- The other 90 generated worksheet pairs under `study/drills/generated/` (180 files): covered by the safety pattern scan, the link check and `apcy drills generate --check` only.

### A.11 Not opened

Excluded by the brief or kept closed as a precaution (previous reviews and reports, audits, mock exam items and their plans, clean-room process records):

- `reviews/`
- `audits/`
- `exams/`
- `blueprints/`
- `docs/clean-room/`
- `docs/decisions/`

Not needed for this gate:

- `app/`
- `schemas/`
- `tests/`
- `tools/`
- `docs/drafting/`
- `docs/app/`
- `.github/`

The `apcy` gates load code from `tools/` and may read schemas and registry files when they run; I did not read those files myself.
