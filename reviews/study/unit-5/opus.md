# Unit 5 study guide bake-off — independent judge verdict (#58)

- Candidate A: `a8e707f` "Teach Unit 5 with worked data protection and detection examples"
- Candidate B: `8017e50` "Write the Unit 5 study guide, candidate B"
- Both based on `d5387af`. Gates run against `d85d58b` tooling in temporary archives.
- Room: ROOM-CLEAN. Sources used: `gh issue view 58` body, `specs/framework/unit-5.yaml`
  (certified clean index), `specs/scope-boundaries.md`, repo docs/tools (`study/guides/README.md`,
  `docs/`, `tools/apcy`). Not opened: references, audits, `specs/ui`, `reviews/`, other agents' output.
- Method: questions extracted programmatically (`extract_q.py`: text between `**Check yourself**` and
  `**Answers and feedback**`). Answer sections were stripped (`strip.py`) before reading the body of
  each guide. Every answer below was recorded in this file before any key was viewed.

## Part 1 — Own answers, written before viewing any key

### Candidate B (8017e50) — answered from the question text and the framework index only

Recorded before reading B's body or keys (B's questions are self-contained).

**5.1**
1. Code launched from an administrator account inherits administrator authority: it can change system
   settings and reach essentially any file or application (install persistence, alter or delete other
   users' and system files, disable protections). Under a standard user the same code is confined to
   what that one user may touch. (EK 5.1.A.2)
2. Input validation (type check: require a number, reject anything else). It invites injection attacks
   (e.g. SQL injection). (EK 5.1.B.2)
3. `/srv/docs/public/../../secret.txt` → `/srv/docs` → `/srv` → **`/srv/secret.txt`**.
4. Stored XSS, Type II.
5. Confidentiality harmed; integrity not harmed (nor availability).
6. (a) Crash of the program → availability; (b) unauthorized code execution → can expose files
   (confidentiality) or modify/delete them (integrity, availability). (EK 5.1.B.8)

**5.2**
1. PHI (health information) → HIPAA (1996). Judge note: in real US practice most K-12 student health
   records are education records under FERPA, not HIPAA; the framework only ties PHI to HIPAA, so
   "HIPAA" is the framework answer, but a guide should not assert HIPAA governs school nurse records
   without a hedge.
2. Not allowed. The star (*) property: no write below one's own level.
3. Nurses → role-based access control. Researcher sharing her own file → discretionary access control.
4. `chmod 754` → `rwxr-xr--`; `rw-------` → `600`.
5. `chmod g+w filename`.
6. `+` = extra ACL entries beyond the nine mode bits; inspect with `getfacl filename`.
7. Rule-based access control. It is a layer that refuses access on conditions (location/time); it
   does not say which subjects get which access to which objects — the role table still grants;
   the rule only narrows.

**5.3**
1. 128 bits (16 bytes) — always, regardless of key size.
2. Ciphertext input: `draft-locked`; plaintext output: `draft`; `-d` = decrypt.
3. Symmetric.
4. 2^10 = 1,024.
5. The algorithm is public; secrecy rests on the key. Without the key (or password) the attacker must
   search a huge keyspace, which takes impractically long.

**5.4**
1. Encrypt with the counselor's public key; only the counselor's private key decrypts.
2. Discard (stop using/revoke) the pair and generate a new pair; publish the new public key.
3. 2^(12−1) = 2,048.
4. RSA-4096 is stronger than RSA-2048. No — bit counts cannot compare different algorithms (AES vs RSA).
5. `partner.pem` holds a public key (the input key is read as a public key), i.e. the partner's.

**5.5**
1. Secure by default.
2. Secure by design — radical transparency and accountability (sharing security news promptly).
3. Reject: the field expects a whole number, the value contains a semicolon control character and
   letters; sanitizing would guess at intent (e.g. turning it into `16 DROP` or `16`). Rejecting forces
   a clean resubmission. (Either is framework-legal; rejection is the better fit for a typed field.)
4. Single quote, double quote, semicolon.
5. Encryption at rest protects a stolen disk; injection arrives through the application, which reads
   and writes the data in decrypted form with its own rights, so injected statements still expose or
   alter/delete records. Encryption is not input checking.

**5.6**
1. No — copying without editing leaves the digest unchanged. A false negative (blind spot of digest
   checks: disclosure without change).
2. `shasum -a 256 plan.txt`
3. Decoy-file alert: near-immediate, during the attack; the monthly review is retrospective.
4. Directory traversal; indicator: literal `../` segments in the GET path/parameter.
5. No. Capitalization is only a review heuristic; SQL keywords are valid in any case. `select … from
   … where 1=1` in a data field is an injection indicator regardless.
6. The donor database. Reasons: sensitivity/criticality (PII and payment card data attract attacks and
   harm is larger) and legal/regulatory requirements (PCI DSS, privacy law) that can mandate monitoring.
   The public photo page holds public data.

### Candidate A (a8e707f) — answered after reading A's answer-stripped body, before any key

A's questions depend on its own scenarios (cuecard, sealedclip, deskpair, overnight log rows 1–4,
application rows A–E, release-slip trial rules), so A's body (with every "Answers and feedback" block
removed) was read first.

**5.1**
1. Confidentiality. A second property (integrity) would be shown by evidence the content changed:
   a digest mismatch against a trusted baseline or edit records; (availability would be shown by the
   original being deleted or locked).
2. The reader's (visitor's) browser runs it; stored XSS, Type II.
3. Zero — it was rejected before copying, so nothing went past the buffer.
4. Evidence that raises all three columns: the records are highly sensitive / regulated (classification),
   access logs show the shift opening the share daily (likelihood now high), and the scale (thousands of
   records) makes the consequence severe → supports High.

**5.2**
1. Interception → encrypting the data in transit (plus protecting the channel). On-screen viewing → data
   in use: permissions limiting who may display the record (and physical screen discipline).
2. Role-based access control (losing the role removes role-derived access) and discretionary access
   control (the owner's individual grant persists).
3. Read Restricted: no — simple security property (no read up). Write a Public summary: no — star property
   (no write down).
4. `750` = `rwxr-x---`; `chmod g-x cuecard` → `rwxr-----` = **740**.
5. The ACL: `getfacl cuecard`, looking for extra user/group entries with write.

**5.3**
1. 64 ÷ 16 = 4 complete blocks; key 256 bits.
2. `openssl enc -aes-128-cbc -d -pbkdf2 -pass pass:PracticeOnly5 -in sealedclip -out checkclip`
   (framework notation would be `-k <password>`; settings must match the encryption step).
3. The recovered plaintext `checkclip` travelled with the ciphertext, so the finder can simply play it;
   only the encrypted copy should have been on the drive.
4. Compare SHA-256 digests of `soundclip` and `checkclip` (`sha256sum soundclip checkclip`); equal digests.

**5.4**
1. The visitor gives Mira the visitor's public key; the visitor's private key stays with the visitor.
2. 2^12 / 2^9 = 2^3 = ×8.
3. `openssl rsa -pubout -in deskpair -out deskshare` — send `deskshare` (public part only).
4. Yesterday's unread ciphertext (made with the old public key) is unrecoverable; a new pair restores
   tomorrow's exchange once senders switch to the new public key.

**5.5**
1. "Every new recording starts private" → the default (secure). "Old preview link plays it" → the design
   (the preview path does not enforce the release check).
2. Reject. Only end spaces may be trimmed; any other internal character violates the rule, and silently
   stripping letters guesses at a different identifier (`042`, which also fails the four-digit check).
3. Titles with apostrophes (e.g. `A Sailor's Map` → `A Sailors Map`). Database: fixed (parameterized)
   query with the title passed as a separate value. Display: render as text / encode special characters
   for the page context.
4. Leadership (appointing a release lead / structures) has evidence; radical transparency and
   accountability (prompt notice) needs attention.

**5.6**
1. Audit-log rows 2 and 4 (off-site 02:13 copy of old release forms; move to export queue) remain as
   evidence; hashes measure contents and a copy changes no bytes → false negative.
2. At 02:14 defenders can intervene during the activity (e.g. hold the 02:16 export); at 08:30 the review
   is retrospective — reconstruction only, the chance to stop the move is gone.
3. "Malicious" (the cause/intent is unknown; an authorized correction fits) and "someone moved a
   collection" (the digest shows only that the label file's bytes changed — not who, why, or that
   anything physical moved).
4. Row A: quote + query keyword inside a digits-only field. Row E is a normal title in a free-text field;
   capitalization alone proves nothing.
5. A possible buffer overflow attempt: an oversized request (9,200 bytes, 8,700 in cookies) over the
   4,096-byte limit, blocked at the gateway — no evidence of an overwrite. Stronger concern: oversized
   requests that reached the application plus a crash/restart, error, unexpected execution or file change
   at that time.

---
_Everything above was written before either key was extracted. Everything below was written after._

## Part 2 — Key comparison (keys extracted with `keys.py` after Part 1 was saved)

| Candidate | Questions | My answer matches key | Key wrong | Key incomplete / judge note |
|---|---|---|---|---|
| A a8e707f | 26 (5.1:4, 5.2:5, 5.3:4, 5.4:4, 5.5:4, 5.6:5) | 26/26 | 0 | 5.4 Q4 key says yesterday's message "still requires the lost private key" — correct but could say "unrecoverable" outright. |
| B 8017e50 | 34 (5.1:6, 5.2:7, 5.3:5, 5.4:5, 5.5:5, 5.6:6) | 34/34 | 0 | 5.2 Q1 (school allergy/immunization notes → PHI/HIPAA): framework-consistent, but in US practice K-12 school health records are generally FERPA education records, not HIPAA PHI. Scenario should be a clinic/provider. |

Per-question detail:
- **A** — all 26 agree in substance. Keys are concise and evidence-scoped (e.g. 5.1 Q3 "zero, the check stopped the write"; 5.6 Q3 "neither intent nor physical movement"; 5.6 Q5 "a correlated application error showing a write beyond a buffer"). Several keys add a useful extra (5.2 Q4 `chmod a-x` → 640; 5.3 Q4 why comparing to the ciphertext tests the wrong pair).
- **B** — all 34 agree. Keys include misconception remediation ("If you said yes because reading down is fine…", "a common slip is to climb one level too many"), which is good feedback design. Questions are self-contained and closer to recall/application; A's are scenario-bound and lean more on evidence reasoning.

## Part 3 — Gates (d85d58b tooling, temporary archives, candidate files overlaid)

Archives: `git archive d85d58b` → `gate-<sha>/`, then each candidate's changed files (relative to their common base d5387af)
copied in; `uv sync --locked --offline`; apcy imported from the archive (verified path).

| Gate | A a8e707f | B 8017e50 |
|---|---|---|
| `apcy study lint` | pass | pass |
| `apcy study coverage` (Unit 5: 19 LO / 80 EK) | pass — 0 missing | pass — 0 missing |
| `apcy study run-examples` | pass (4 runnable blocks) | pass (6 runnable blocks) |
| `apcy registry check` (namespace `study`) | pass | pass |
| `apcy lint safety` | pass | pass |
| `apcy lint style` | pass (fixture warnings only) | pass (fixture warnings only) |
| `apcy framework check` / `apcy guard` | pass / pass | pass / pass |
| Cross-bank dupes (check-yourself as drill units, `--cross-bank`) | 26 units, 0 reported ≥0.5, 0 failing | 34 units, 0 reported ≥0.5, 0 failing |
| Framework `terms[]` all in key-terms lists (own script) | yes, 0 missing | yes, 0 missing |
| ≥1 worked example and ≥3 check-yourself per topic | yes | yes |
| ≥1 common confusion as contrast per topic | yes (1 per topic, inline) | yes (5–7 per topic, own section) |
| C-vs-I worked example / RBAC-vs-owner-grant worked example | yes (5.1 recording incidents) / yes (5.2 "Why can Mira edit?") | yes (5.1 two SQLi incidents) / yes (5.2 Situations A/B/C + contrast table) |
| Words per topic (target ~1,200–1,800) | 1596 / 2089 / 1390 / 1485 / 1451 / 1891 | 3151 / 3638 / 1705 / 2046 / 1389 / 2631 |

Gate validity probes (in separate `probe-<sha>` copies): an injected expected-output line made run-examples fail on both
(so B's bare ```` ```runnable ```` fences are executed); an injected `8.8.8.8` made `lint safety` fail on both; an injected
`example.com` made `registry check` fail on both. So the passes are real, not vacuous.

**Caveat — cross-bank gate is vacuous.** `exams/exam-1..5` hold only READMEs at d85d58b (and on main); there are no exam
items to compare with, so "0 pairs ≥ 0.5" is trivially true. It must be rerun once exam items land.

Static claims checked by hand: A's shelf digests (`Aisle 7\n` → 53593e04…, `Aisle 8\n` → dee22250…) are correct;
SVG text in all five figures is accurate (Bell-LaPadula at Internal, traversal climb, permission decode 750, key flow).

## Part 4 — Technical-accuracy verdict per topic

| Topic | A a8e707f | B 8017e50 |
|---|---|---|
| 5.1 | **Accurate.** C/I/A incident split, admin vs standard user, 40-byte buffer trace, traversal table, three-column risk table. Good real-world limits: `/etc/passwd` lists account names, not necessarily passwords; long input alone ≠ overwrite. Gap: does not call out the framework's counter-intuitive **low-risk example** (private memos on an open, unencrypted share), a 5.1.C classification rule. Nit: the H1 unit title carries `[coverage: LO-5.1.A, EK-5.1.A.3]`. Risk key terms ("urgent attention…") drift from the framework's criteria. | **Accurate.** Clear SQLi walk-through (`x' OR 1=1 --`), XSS types, 12-cell buffer diagram, traversal table (extra `..` stays at `/` — correct), confidentiality-vs-integrity worked example with a "seen?/changed?" test. **Calls out** the framework's low-risk example against instinct. Over length (3,151 words). |
| 5.2 | **Accurate and nuanced.** Three-state table, PHI hedged to a health provider, Privacy Act hedged to federal records, COPPA scoped to online services. Four-model table on one request. Correct Linux class selection (one triplet applies, not additive). Bell-LaPadula with "same level passes both; can write up and not read back". Thin hands-on: one chmod runnable (640/g+w/g-w); `getfacl` only named, no listing. | **Accurate, richer hands-on.** Numeric table (750/543/640/777), two runnables covering numeric and symbolic (`ug+rx`, `a+r`, `g-x`), `ls -l` with `+`, and a realistic `getfacl` listing. RBAC/DAC/RuBAC situations plus a contrast table. Directory semantics excluded, as the open point asks. **Issue:** PHI/HIPAA stated with no covered-setting hedge, and Check-yourself Q1 ties school nurse records to HIPAA (in US practice that is FERPA). Over length (3,638). |
| 5.3 | **Accurate.** Lost-drive framing, symmetric/asymmetric table, a block-count worked table (48 bytes → 3 blocks for both key sizes), "128 in AES-128 is the key" confusion, `-pbkdf2` round trip with an honest size-only claim and a pointer to the digest check. Gap: the framework's `-k password` command is only described, never shown in full. | **Accurate.** Keyspace table, fixed-block runnable (16→32 for both key sizes, explained padding), framework `-k` commands shown verbatim and parsed in a table, `-pbkdf2` runnable with a SHA-256 match, 48-byte salt header explained correctly. Password-vs-key and encryption-vs-encoding confusions are good. The `-K/-iv` seed trick is a little opaque for beginners. |
| 5.4 | **Accurate.** Works backward from the recipient. Two-direction key table. Stolen vs destroyed private key (old ciphertext lost). 2^(n-1) table. Cross-algorithm comparison warned. Caveat that real key files differ in size, against the framework's equal-length model. RSA runnable (256-byte ciphertext explained). | **Accurate.** Clear "who is receiving?" rule, five-step table, both tempting mistakes, guessing-time table (arithmetic verified: 40-bit ≈ 6.4 d, 41-bit ≈ 12.7 d), framework command form verbatim plus runnable with digest match. Does not cover a destroyed (vs leaked) private key. |
| 5.5 | **Accurate, strongest topic.** Lifecycle of secure by design, with default-vs-design evidence (old preview link). Vendor responsibilities with evidence types. **Calls out** that the course's "control characters" differ from the usual meaning (non-printing characters). Trial-rules table: sanitize then validate, reject, authorization separate from validation. Destination table (fixed query / encode output / map identifiers). | **Accurate.** Design vs default with a self-checkout example. Field-planning table (reject card number, sanitize review, reject `..`, care with O'Neil). Validation-vs-encryption confusion. Misses the control-character terminology call-out. |
| 5.6 | **Accurate, careful about evidence.** Overnight audit timeline with decoy timing (02:14 vs breakfast). Monitoring table with blind spots. Digest worked example (verified). Mismatch ≠ cause. Uppercase heuristic with a false-positive row. Gap: the application log is paraphrased "observations", not log entries. Students never see `' OR 1=1 --`, `<script>…`, `../` or lengths in a real log line, though the framework's 5.6.E hands-on is "review log entries". | **Accurate, with two fixes needed.** Real 8-line request log with a verdict table (indicators, a false-positive line 4, a source-address summary). Hash runnable shows permissions ≠ contents and size ≠ integrity. Honeypot terminology called out. **Issues:** the blind-spot table says manual log review "misses nothing in principle", which is wrong (it misses whatever was not logged or was overlooked). The log shows unencoded spaces and quotes in URLs, so it needs a "decoded for readability" note. Over length (2,631). |

No statement in either guide contradicts the framework index or `specs/scope-boundaries.md`. Both use the full model names,
disambiguate MAC, read Bell-LaPadula as WURD, use 128-bit AES blocks, compare key lengths only within one algorithm,
encrypt with the recipient's public key, treat MD5/SHA-1 as deprecated and treat capitals as a heuristic.

Common-usage call-outs present: **A**: control characters; `/etc/passwd` contents; Zsh/shasum pairing is conventional;
key files are not equal-length; PHI and Privacy Act scope; COPPA scope; "Type I/II are routes, not severity". **B**: framework
low-risk example vs instinct; honeypot = decoy file here vs a whole system elsewhere; capitals heuristic; Type I/II not a
ranking; directory permissions excluded; `-k` legacy key derivation.

## Part 5 — Scoring

| Dimension (weight) | A | B | Basis |
|---|---|---|---|
| Technical accuracy (30) | 28 | 25 | B: school→HIPAA, "manual review misses nothing", unencoded log URLs. A: nits only. |
| Framework fidelity and classification call-outs (15) | 13 | 14 | B shows framework command forms verbatim and the 5.1.C low-risk call-out. A has the control-character call-out but omits the 5.1.C one. |
| Hands-on: runnables and worked tables (20) | 14 | 19 | A has 4 runnables, no raw log lines and no getfacl listing. B has 6 runnables, a real log with a verdict table, a getfacl listing and both chmod notations traced. |
| Teaching: worked examples, confusions, check-yourself quality (20) | 17 | 17 | A: higher-order, evidence-scoped questions; one confusion per topic. B: 5–7 contrasts per topic and misconception-aware feedback, but more recall-level questions. |
| Acceptance gates and form, incl. length (15) | 15 | 13 | Both pass every gate. B runs 1.5–2× over the target in 5.1, 5.2 and 5.6. |
| **Total (100)** | **87** | **88** | |

## Part 6 — Winner

**B (8017e50), by a narrow margin, as long as the required corrections below are made.** B is the more complete,
self-contained base for a student preparing for log-reading, permission and command items. It shows real log entries,
the framework's command forms verbatim, both chmod notations traced, and a getfacl listing. A is tighter and slightly more
precise, and several of its passages should be ported into B. If B's corrections are not made, the result is a
technical tie, and A would be the safer merge for accuracy.

### Required corrections to B before merge
1. **5.2 Check yourself Q1 and its key.** Change the setting from a school to a clinic or health provider. Alternatively,
   say this is the course's model: in US practice most K-12 school health records are FERPA education records, not HIPAA
   PHI. Also add a "held by a health provider/plan" qualifier to the PHI row of the law table.
2. **5.6 blind-spot table, "Manual log review" row.** Replace "Nothing in principle" with: it misses anything that was not
   logged or that the reviewer overlooks, and its main weakness is timing.
3. **5.6 request log.** Add a line saying the paths are shown URL-decoded for readability (raw logs would show `%20`,
   `%27` and so on).
4. **5.5.** Add the common-usage note: in this course "control characters" means quotes and semicolons that bound or
   separate input, while elsewhere the term means non-printing characters such as tab or newline.
5. **Length (advisory).** Trim 5.1 and 5.2 toward the target, for example by removing duplicate key-term definitions
   (`administrator` is defined in both 5.1 and 5.2) and shortening the 5.2 law-table prose.

### Corrections A would need if it were chosen instead
1. Add real log lines for 5.6.E: a quote with `OR 1=1 --`, `<script>`, `../` and an oversized length, with a verdict table.
2. Show the framework's `openssl enc … -k password` and `rsa -pubout … -outform PEM` forms verbatim.
3. Call out the framework's 5.1.C low-risk example (private memos on an open, unencrypted share rated low).
4. Remove the coverage tag from the H1 unit title, and align the risk key-term definitions with the framework's criteria.
5. Add a `getfacl` listing and a numeric-method table (750 / 543 / 777).

### Useful ports from A into B
1. **5.2.** A's rule that Linux checks one class only (owner, else group, else others; rights are not added), and A's
   Bell-LaPadula note that a subject can write up and then not read it back.
2. **5.3.** A's block-count worked table (48 or 64 bytes → blocks, key length separate) and its confusion "the 128 in
   AES-128 is the key".
3. **5.4.** A's case of a *destroyed* private key (old ciphertext is unrecoverable; a new pair serves only future
   messages) and its caveat that real key files differ from the equal-length model.
4. **5.1 / 5.6.** A's limits on what evidence shows: `/etc/passwd` lists account names, not necessarily passwords; a
   rejected oversized request is no evidence of an overwrite; an account name does not prove who held the device.
5. **5.6.** A's overnight audit timeline (rows 1–4, decoy alert at 02:14 vs reading at breakfast), as a second worked
   example for 5.6.A and 5.6.C.
6. **5.5.** A's secure-by-design lifecycle (plan, implement, test, retest after change) and the evidence contrast
   between design and default (a default-private recording played through an old preview link).
7. **5.6.** A's Zsh hedge: shell-to-command pairings are conventional, and the installed utilities decide.
8. **5.5.** A's "authorization is separate from validation" row (a well-formed `0042` that belongs to another speaker).
