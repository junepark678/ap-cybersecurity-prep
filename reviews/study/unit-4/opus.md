# Unit 4 study guide bake-off — independent judge verdict (#57)

- Candidate A: `864752a` "Teach Unit 4 device security through a library editing desk"
- Candidate B: `4ac489d` "Write the Unit 4 study guide, candidate B"
- Gate base: `d85d58b` (current `main` tooling; both candidates branch from `d5387af`)
- Judge room: ROOM-CLEAN. Sources used: issue #57 body, `specs/framework/unit-4.yaml` (certified clean index, incl. `open_points`, `not_taught`), repo docs/tools, the two candidate commits, own general knowledge. Not opened: references, audits, `specs/ui`, other reviews, other agents' output.
- Method: questions extracted programmatically (`awk` between `**Check yourself**` and `**Answers and feedback**` of `git show <sha>:study/guides/unit-4.md`); guide bodies read with every answer block replaced by `[ANSWERS REDACTED]`. Part 1 below was written and saved before any answer key was opened.

**Contamination disclosure.** While locating section headings, a `grep -n answer` over B's file printed one truncated key line: B 4.1 Q1, "It is acting as a server, because it is providing a file-sharing service to other computers over the network. Its…". My B 4.1 Q1 answer is therefore not blind; it is marked (C). No other key text was seen before Part 1 was saved.

---

## Part 1 — Judge's own answers (written before viewing keys)

### Candidate A (18 questions)

**4.1**
1. Two descriptions: **personal computer** (a notebook used by one person for her own work: writing a transcript, EK 4.1.A.2) and **server** in role (it answers other computers' requests for audio over the network, EK 4.1.A.1). Form/purpose gives PC; the request-answering role gives server.
2. Disguise: **trojan** (harmful function hidden in seemingly useful software). Collection method: **keylogger** (captures keystrokes). Reporting to a third party also fits spyware, but the specific method is keylogging.
3. **Impact/consequence** changes (the data is now confidential and the only copy: disclosure or a wipe now does real harm). Likelihood is unchanged; the low tier no longer holds because "little harm even if exploited" is false.
4. Unprotected **BIOS/UEFI**: a person at the machine can choose external boot media or privileged recovery mode and get around OS sign-in / local-account and password protections. Disabling autorun only stops automatic execution on insertion.

**4.2**
1. Verification must reuse the **salt saved at enrollment**. A fresh salt changes the hash input, so the digest differs from the stored one even with the right password (a match would need the same salt by chance).
2. **Credential stuffing** (framework counts default/factory credentials as stuffing). Distinguishing detail: device-specific **factory pairs** (known credentials) rather than one common password sprayed across many accounts.
3. **Two** factor types: knowledge (password + security answer) and biometric (fingerprint). Remove the fingerprint → **one** type (knowledge twice), so no longer MFA despite two prompts.
4. **No.** Fourth consecutive failure at 09:04 starts a 10-minute lock until 09:14; 09:12 is inside it. **No** — lockout limits attempts at the live service; offline comparisons against a stolen database never reach the service.
5. **17** (2^4 = 16 possible digests; pigeonhole, 16 + 1). For SHA-256 the guarantee needs 2^256 + 1 inputs — existence is certain but says nothing about *finding* a pair; collision resistance means finding one is impractical.

**4.3**
1. **No.** Only support staff may install programs, even approved ones; approval to use ≠ permission to install. She requests installation through support.
2. Confirmable at 12:15: the installer matched a known signature (12:03) and was **quarantined** (12:04). Premature: claiming it was **removed/deleted** (not reported until 12:30); also claiming it never ran.
3. **No.** The notice requires OS revision 42 *and* sharing revision 8 running; OS revision 41 fails. Keep it out of service until the OS update is applied and the running revision is verified.
4. **Rule 4** (deny desk outbound ALL) decides → denied. Rule 1 is inbound with the terminal as *source*; this is an outbound connection initiated by the desk. Repaired rule 3 allows only destination 10.42.4.72. Rules match direction/source/destination, not "trusted pairs".

**4.4**
1. **Session 64**: row 6 (sign-in, both checks passed, session=64) and row 8 (session=64 requested publishing rights, denied). "Denied" rules out that the rights were granted by that request.
2. Row 6 says **both checks passed** — the token (possession) check also succeeded, so a leaked password alone cannot explain the session; also rows 3–5 show failures, odd for someone holding the right password.
3. Suspect **password spraying** (many identities, seconds, one source). Uncertain: whether a single common password was tried (vs stuffing with leaked/default pairs or unrelated typos) — the values tried and so the specific attack type.
4. **False positive.**
5. **All 38.** A breach of the hash database makes every password in it untrustworthy; offline cracking leaves no sign-in trace, so quiet accounts are not evidence of safety.

### Candidate B (24 questions)

**4.1**
1. (C) **Server** (role): it provides a file-sharing service to other computers over the network; its form remains a personal computer (laptop).
2. **Worm.** Deciding fact: it spread with no one opening a file / no human action.
3. **Embedded computer** that is networked → **IoT**. Little storage and processing, specialized instructions → no room/power for a local anti-malware agent.
4. Unprotected **BIOS/UEFI** firmware settings (external boot allowed). They can get around OS sign-in protections for local accounts and passwords (boot their own OS, reach the disk).
5. Risk = likelihood × impact. The server holds sensitive patron data and critical operations (high impact); the lobby laptop holds nothing and is rebuilt weekly (little harm → low). Same weakness, different consequences.
6. **Logic bomb** (date trigger).

**4.2**
1. **Identical length** — 256 bits (64 hex chars) each. Property: **fixed length**.
2. (a) **Which accounts share a password** (identical digests); (b) **common passwords immediately via precomputed/rainbow-table lookup** (or one candidate hash tests every account at once).
3. **Offline attack**: the hashes were stolen and cracked away from the service, so no guesses ever reached it and nothing was logged.
4. (a) knowledge + possession → **MFA**; (b) knowledge + knowledge → **not MFA**; (c) possession + biometric → **MFA**.
5. Limits **online guessing** against one account at the live service. Does **not** limit the **offline** cracking in Q3.
6. 26^14 ≈ 6.5 × 10^19 vs 94^8 ≈ 6.1 × 10^15 — the 14-char lowercase space is ~10,000× larger; length grows the space exponentially. (Holds only for brute force; a dictionary word would still fall fast.)

**4.3**
1. **Acceptable use policy.** Not a technical control — it is a written (administrative) rule; a web filter would enforce it.
2. **Allowed** — rule 1 (any source, inbound 22) matches first; rule 2 never read. Fix: **move rule 2 above rule 1**.
3. Quarantine is **reversible**: the file can't run but can be restored after it is confirmed legitimate (false positive); deletion would destroy the staff member's work.
4. **Software updates/patching** — the vendor fix removes the flaw the worm exploits, so updated devices are not vulnerable.
5. An **outbound deny** rule (outbound filtering); match on **destination port 21** and **protocol/service FTP** (direction outbound, source = the desktop).
6. Signatures only cover **known** malware: new or modified (evasive) samples, or fileless activity with nothing on disk, have no matching signature.

**4.4**
1. **Host-based IoC** (unexpected service / unauthorized configuration change).
2. A hash depends on **content**, not name; identical content under 40 names gives one digest, while a name list matches only names it knows.
3. **Password spraying**: (1) many different accounts, one failure each (stays under lockout); (2) within seconds from one shared source address.
4. Embedded controllers have little storage/processing and specialized firmware; many **cannot run a local detector**, so monitoring comes from outside (traffic, sign-in records).
5. **False positives** (anomaly detection flags legitimate but unusual activity against its baseline). Signature detection fires only on known malicious patterns; a Monday check-in burst matches none, so it rarely false-alarms.
6. **Attack phase**: device evidence often appears only after physical/network controls are bypassed; stopping it at the device can still protect sensitive data and keep critical services running.

---

## Part 2 — Key comparison (keys opened only after Part 1 was saved)

Legend: ✔ judge and key agree · ◐ both defensible, differ in emphasis · ✘ disagree · (C) contaminated (not blind).

### A — 18/18 agree

| Q | Judge | Key | Result | Note |
|---|---|---|---|---|
| 4.1-1 | PC + server role | same | ✔ | |
| 4.1-2 | trojan + keylogger | same (keylogger more specific than spyware) | ✔ | |
| 4.1-3 | impact changes | impact rises; reassess | ✔ | |
| 4.1-4 | BIOS/UEFI external/recovery boot | same | ✔ | |
| 4.2-1 | must reuse enrollment salt | same | ✔ | |
| 4.2-2 | credential stuffing; factory pairs | same | ✔ | |
| 4.2-3 | two; one after removal, not MFA | same | ✔ | |
| 4.2-4 | no (lock to 09:14); no (offline) | "No to both" | ✔ | |
| 4.2-5 | 17; existence ≠ finding | same | ✔ | |
| 4.3-1 | no; only support staff install | same | ✔ | |
| 4.3-2 | quarantine confirmed; deletion premature | same | ✔ | |
| 4.3-3 | no; OS 41 < 42 | same | ✔ | |
| 4.3-4 | rule 4 denies; direction/role mismatch | same | ✔ | |
| 4.4-1 | session 64, rows 6 & 8; rights not granted | same | ✔ | |
| 4.4-2 | token check also passed | same | ✔ | |
| 4.4-3 | spraying suspected; can't tell from stuffing | same | ✔ | |
| 4.4-4 | false positive | same | ✔ | |
| 4.4-5 | all 38 | same | ✔ | |

### B — 23 agree, 1 defensible variant (1 contaminated)

| Q | Judge | Key | Result | Note |
|---|---|---|---|---|
| 4.1-1 | server role; form PC | same | ✔ (C) | first key sentence seen early (see disclosure) |
| 4.1-2 | worm; no human action | same | ✔ | |
| 4.1-3 | embedded/IoT; too little resource | same | ✔ | |
| 4.1-4 | unprotected BIOS/UEFI; OS account protection | same | ✔ | |
| 4.1-5 | likelihood × impact; different consequences | same | ✔ | |
| 4.1-6 | logic bomb | same | ✔ | |
| 4.2-1 | equal 256-bit; fixed length | same | ✔ | |
| 4.2-2 | shared passwords; rainbow/precomputed lookup | same | ✔ | |
| 4.2-3 | offline cracking, not logged | same | ✔ | |
| 4.2-4 | MFA / not / MFA with kinds | same | ✔ | |
| 4.2-5 | limits online guessing; not offline | same (+ little vs spraying) | ✔ | |
| 4.2-6 | 26^14 ≫ 94^8 (~10⁴×) | same, same caveat | ✔ | |
| 4.3-1 | AUP; not technical | same | ✔ | |
| 4.3-2 | allowed via rule 1; move rule 2 up | same | ✔ | |
| 4.3-3 | reversible, restorable | same | ✔ | |
| 4.3-4 | updates/patch | same | ✔ | |
| 4.3-5 | outbound deny; port 21 + protocol/service | outbound deny; **direction** + port 21/FTP service | ◐ | "which two fields" has no unique answer; the key should accept any two of direction/port/service-protocol |
| 4.3-6 | only known signatures; new/changed/fileless | same | ✔ | |
| 4.4-1 | host-based IoC | same | ✔ | |
| 4.4-2 | hash follows content | same | ✔ | |
| 4.4-3 | spraying; many accounts one each; seconds, one source | same | ✔ | |
| 4.4-4 | can't run local detector | same | ✔ | |
| 4.4-5 | false positives; signature fires only on known patterns | same | ✔ | |
| 4.4-6 | attack phase; still protects data/services | same | ✔ | |

No key is wrong in either candidate.

---

## Part 3 — Independent fact checks

- A's SHA-256 prefixes: `Take 7` → `71c66a10b084…`, `take 7` → `931614cdc651…`, `Take 7\n` → `63bf3556f503…` — all correct (`printf | sha256sum`).
- B's salted digests: `9f3a1ctulip2026` → `4cd15f6b9e873a48…`, `b72e05tulip2026` → `f3c7649d46fb02a1…`, `tulip2026` → `c3c80c62b2ff7d71…` — all correct. Empty-input SHA-256/SHA-512 expected outputs correct.
- B's brute-force table at 10¹⁰/s: 20.9 s, 6.07 h, 7.06 d, 110 d, 1.51 M yr — all correct. 26^14/94^8 ≈ 10,583.
- Budget arithmetic: A 8×6=48, 8×10=80, gap 20 ✔; B 22×2=44, 22×7=154, gap 110 ✔.
- Log arithmetic: A rows 3–5 = 7 s, lock threshold 4 not reached ✔; A lockout 09:04→09:14 ✔. B set A failures 10 s, lock 02:41:13+15 min = 02:56:13 < 02:57:30 success ✔; set B "within four seconds" ✔; set C "within two seconds" ✔.
- Firewall traces: A (4 rules + repair) ✔; B (6 rules, shadowed FTP deny, reorder fix) ✔; B's SVG uses a separate 4-rule list that is self-consistent.
- Policy dates (B): update released Feb 20, evidence Mar 5 = 13 days vs 7-day rule ✔; signatures Feb 28 → 5 days ✔.
- Framework coverage (own count from `specs/framework/unit-4.yaml`): 16 LO / 71 EK / all unit `terms[]` — both candidates map every id and bold every term inside a key-terms list. No unknown ids.
- Words per topic (coverage tags stripped): A 1632 / 2103 / 1527 / 1735; B 2927 / 3769 / 2197 / 2889 (target ≈1,200–1,800, more for largest).
- `not_taught` list: neither candidate teaches any listed item (no bcrypt/Argon2/TOTP/FIDO/etc.).

---

## Part 4 — Gate (d85d58b tooling, temporary archives)

`git archive d85d58b` extracted three times; candidate `study/guides/unit-4.md` and its `study/assets/unit-4-*.svg` overlaid (these are the only files either commit changes relative to its parent `d5387af`). Each tree: `uv sync --locked`, every line of `registry/gates.txt`, `ruff check .`, `pytest`.

| Check | base | A | B |
|---|---|---|---|
| apcy guard | 0 | 0 | 0 |
| study lint | 0 | 0 | 0 |
| study coverage (unit 4: all 16 LO / 71 EK mapped) | 0 | 0 | 0 |
| study run-examples | 0 (none) | 0 (no runnable blocks) | 0 (2 runnable blocks pass) |
| validate / framework check / compile | 0 | 0 | 0 |
| registry check (namespace `study`) | 0 | 0 | 0 |
| lint safety / lint style | 0 | 0 | 0 |
| dupes | 0 | 0 | 0 |
| verify / blueprint check ×2 | 0 | 0 | 0 |
| ruff | 0 | 0 | 0 |
| pytest | 1853 passed, 1 skipped | 1853 passed, 1 skipped | 1853 passed, 1 skipped |

**Gate caveat (cross-bank duplicate criterion).** On d85d58b, `exams/exam-1…5` contain only READMEs, so `apcy dupes` reports "0 items, 0 FRQ parts", and the tool reads only `exams/` and `study/drills/`, never guides. The "no check-yourself question ≥ 0.5 against any exam item" criterion is therefore vacuously satisfied and not machine-checked; it must be rerun once exam items exist and a guide-question extractor is wired in.

---

## Part 5 — Technical verdict per topic

| Topic | A | B |
|---|---|---|
| **4.1** | **Sound.** Server-as-role vs PC-as-purpose contrast is clean; malware table by observation is accurate; weakness→consequence list complete (C.1–C.7). Risk table has likelihood and impact columns; Telnet low-tier labelled as a course convention and the open point (don't let the port decide) honoured. | **Sound, one internal contradiction.** Device kinds, malware table, weakness list and the F1–F3 risk record are accurate and honour the Telnet open point. **Error:** l.38 says `desk-01` "is not providing services to the network", but 4.3/4.4 have it accepting inbound remote login from IT — by the guide's own definition it acts as a server for that service. |
| **4.2** | **Sound.** Hash properties, pigeonhole (3-bit/9 inputs), deprecation, salt reuse at verification, online/offline routing, attack classification table and factor table all accurate. Location and default-credential stuffing called out as course conventions. Lockout timeline is a good worked prediction. Brute force placed offline but not flagged as differing from everyday usage. | **Sound, two small inaccuracies.** Output-size table, runnable digests, salt table, brute-force table, MFA table, rotation both views — accurate and well flagged (location, stuffing, brute force offline, rotation, salt vs rainbow open point). **Fix:** Step 4 "Strong length and salting are what slow down that attacker" — salt defeats precomputation and cross-account reuse, it does not slow guessing against one hash. **Nit:** "at least three of the four classes" models complexity differently from the index ("one from each selected class"). Over length (3,769 words). |
| **4.3** | **Sound, thin on one criterion.** Policy table (incl. min vs max age; use vs install), scan-record reading (what each row supports), patch vs signature update contrast, ACL trace + repair + "a trailing deny would fail" — all accurate. The host-evidence-vs-policy example is only a two-row revision check under a bold (not heading) label. | **Strongest section of either guide.** Full host-evidence-vs-policy worked example (E1–E7 vs P1–P4, incl. "not a violation as written" cases), shadowed-rule first-match trace with fix and re-trace, default-action open point stated, antivirus = anti-malware and patch vs update called out. No errors found. |
| **4.4** | **Sound.** System vs auth vs access log, IoC categories with overlap per open point, monitoring choice incl. embedded gap, EDR budget, both detection trade-offs, attack-phase timing, session-number log trace (privilege request denied), spraying vs stuffing vs offline summaries with "no numeric cutoff" per open point. **Gap:** EK 4.4.C.3's comparative "signature detection is easier to evade" is only implied ("can miss activity that lacks that pattern"). | **Sound, one over-inference.** IoC table, runnable hash-vs-name demo (with honest empty-digest caveat), detection choice table, budget, three record sets with correct arithmetic and the offline-breach-resets-all close. **Fix:** record set C infers default *credentials* from account names alone (passwords aren't logged); say the management system flags the pairs as factory defaults, or hedge. **Nit:** 4.2's worked example moves `desk-01` to password + access card, yet set A shows a password-only SSH success on Mar 4 — state the policy change came after the incident. |

Acceptance criteria (#57) at a glance:

| Criterion | A | B |
|---|---|---|
| lint + coverage (all 16 LO / 71 EK) | ✔ | ✔ |
| run-examples | ✔ (vacuous: 0 runnable; worked tables instead) | ✔ (2 runnable) |
| safety lint + registry (`study`) | ✔ | ✔ |
| ≥1 worked example and ≥3 check-yourself per topic | ✔ (4/5/4/5) | ✔ (6/6/6/6) |
| every `terms[]` entry in a key-terms list | ✔ | ✔ |
| no contradiction of index; differences from common usage noted | ✔ (2 "Course convention" call-outs + stuffing note; brute-force/antivirus/patch not called out) | ✔ (location, stuffing, brute force, Telnet tier, rotation, antivirus, patch, salt/rainbow, default action) — but see the l.38 internal contradiction |
| cross-bank dupes < 0.5 | vacuous (0 exam items) | vacuous (0 exam items) |
| ≥1 common confusion per topic as contrast | ✔ | ✔ (dedicated section each topic) |
| host evidence vs stated policy; factors vs repeated checks | ◐ thin host/policy example; factors ✔ | ✔ / ✔ |
| judge verdict with per-topic read + blind answers | this file | this file |

---

## Part 6 — Scoring

| Dimension (weight) | A | B |
|---|---|---|
| Technical accuracy (30) | 28 | 26 |
| Framework fidelity & classification call-outs (20) | 16 | 20 |
| Teaching quality: worked examples, confusions, check-yourself + feedback (25) | 20 | 24 |
| Scope & acceptance criteria (hands-on, host-vs-policy, runnable) (15) | 12 | 15 |
| Length target & readability (10) | 10 | 5 |
| **Total (100)** | **86** | **90** |

Blind-answer agreement: A 18/18; B 23/24 + 1 defensible variant (4.3-5), 1 non-blind (4.1-1).

## Winner: **B (`4ac489d`)**, conditional on the corrections below

B satisfies every acceptance criterion outright, including the one A only meets thinly (host evidence vs stated policy), carries the only runnable examples, flags every framework/common-usage difference the index's `open_points` raise, and gives misconception-targeted feedback on all 24 questions. A is tighter, within the length target and has fewer errors, but it is the weaker teaching document for a student with no other text. B's defects are local and cheap to fix.

### Required corrections to B before merge

1. **l.38** — drop "and is not providing services to the network"; say `desk-01` is a personal computer by form and purpose, and acts as a server for the remote-login service IT uses.
2. **4.2 worked example, Step 4** — replace "Strong length and salting are what slow down that attacker" with: length (a larger candidate space) slows brute force; a unique salt stops precomputed tables and stops one guess from testing every account at once.
3. **4.4 record set C** — the log shows account names only; state that the management system flags the attempted pairs as factory defaults (or hedge "likely default credentials") before classifying as credential stuffing.
4. **4.3 Q5 key** — accept any two of direction (outbound), destination port 21, service/protocol FTP.

Should-fix:

5. Trim toward the ≈1,200–1,800-word target (4.2 is 3,769). Candidates to cut: the duplicated MFA prose around the factor table, some key-term restatements already defined in the body.
6. Align the complexity setting with the index wording ("require one from each selected class: upper, lower, digit").
7. Say the card + password policy on `desk-01` was applied after the Mar 4 incident (or note that remote login is exempt and why).

### Useful ports from A into B

1. **Avalanche table** (A 4.2): `Take 7` / `take 7` / `Take 7⏎` SHA-256 prefixes (verified correct) — shows case and invisible-newline sensitivity, which B's empty-file demo cannot.
2. **Lockout timing exercise** (A 4.2): failures at 09:00/01/02/04 → locked until 09:14 → Q "can a correct password sign in at 09:12?" Concrete policy prediction for LO 4.2.D.
3. **Scan-record reading** (A 4.3): 12:00/12:03/12:04/12:30 table of what each event *supports*; directly exercises "quarantine ≠ removal" with evidence.
4. **Use vs install** and **minimum vs maximum age** contrasts (A 4.3).
5. **Session-number trace** (A 4.4): following `session=64` to a denied privilege request and stating what the denial rules out — B has no worked privilege-escalation evidence for EK 4.4.A.6.
6. **"Recording an address without testing it adds no factor"** (A 4.2) — sharp clarifier for the location-factor convention.
7. **"An alert alone does not establish that anyone intervened"** and **auth log vs access log** distinction (A 4.4).
8. A's explicit **"Course convention"** label — a consistent marker that makes the classification call-outs easy for the PR to list.

### Corrections to A (for the record, if A were chosen instead)

1. State EK 4.4.C.3 directly: signature detection is easier for attackers to evade (not just "can miss").
2. Flag brute force as offline in this framework vs everyday usage; note antivirus = anti-malware and patch ⊂ update.
3. Promote "Compare a host with policy" to a real worked example with several policy clauses and mixed verdicts.
4. Add at least one `runnable` example for hashing (the avalanche table is a natural candidate if the runner allows `printf`).
