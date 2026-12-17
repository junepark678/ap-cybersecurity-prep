# Bake-off verdict: #54 Unit 1 study guide (A `7fc2b4f` vs B `cce04c0`)

Judge: independent review sub-agent (ROOM-CLEAN). Read-only checkout; no agents spawned; no GitHub writes.

Sources used: issue #54 body; `specs/framework/unit-1.yaml` (blob `45b2d07`, identical at A, B, `d5387af`);
`specs/scope-boundaries.md` (blob `554a978`); `specs/framework/README.md`; repo tools/docs; both guides.
Not opened: audits/, references, outside material, specs/ui, other reviews, any dirty-room material.

## Part 1. Blind answers (written before reading either guide's answer key)

Method: questions were extracted programmatically (`git show <sha>:study/guides/unit-1.md`, A: text between
`**Check yourself**` and `**Answers and feedback**`; B: between `### Check yourself` and `#### Answers`).
I then read each guide with every answer section removed by script (A: `**Answers and feedback**` up to
`**Key terms**`; B: `#### Answers` up to `### Key terms`), so questions that point at guide tables
("rows 3–6", "the draft rule", "the diagram") could be answered. Count: A 4+4+4+5+5 = 22, B 5+5+5+6+5 = 26,
total 48. The SHA-256 of this Part 1 is logged in `blind-hash.txt` beside this file before any key was read.

### Guide A (22)

**A-1.1-Q1** (pet name at the door, no threat/deadline). Elicitation is still present: drawing out a private
detail is one of the three acts social engineering aims for, and pressure is optional. The pet name is a
challenge-question answer for account recovery, so it could let someone pass a recovery check and
impersonate Mira / take over the account.

**A-1.1-Q2** ("You'll lose your place if you leave this line"). Intimidation: it threatens a consequence for
not complying; there is no time limit. To add urgency, add a short deadline, e.g. "Confirm within the next
two minutes or your place is released."

**A-1.1-Q3** (password typed on lookalike page, no new software). Credential capture: the counterfeit page
collected her username and password; no malware install is needed. She should report that the password was
exposed (and change it / have activity checked).

**A-1.1-Q4** ("only use that code once"). The one use is exactly what the adversary needs: a person who
already started a sign-in (e.g., has the password) can spend that single use to complete the sign-in and
access the service in the friend's name before the friend does.

**A-1.2-Q1** (tablet clock wrong, website used its own correct clock). Remove none. The times in the
history come from the website's correct clock, so "unusual time" still stands, as do the burst of failures
and the unknown device. The tablet's own clock is irrelevant.

**A-1.2-Q2** (new 02:14:32 tablet "Success"). Established: the service accepted (granted) a sign-in to
`mvale` from the unrecognized tablet just after the failures. Still ask Mira: did she make that sign-in /
does she know the tablet? Only confirmation that it was not authorised establishes compromise.

**A-1.2-Q3** (two accounts share one long random password). Uniqueness is tested; a leak at one service gives
a stolen password that works at the other. Fix: a separate, independently generated password per account
(password manager), change the reused one, and enable MFA.

**A-1.2-Q4** (password + childhood nickname called MFA). Check whether the second item is a different kind of
evidence. Both are things the user knows (and the nickname is guessable personal information), so it is two
knowledge checks, not MFA. MFA needs something beyond the password, e.g. a one-time code from a registered
device.

**A-1.3-Q1** (rewrote a tool after defense changed; payback for cancelled event). "Rewrote a tool after a
defense changed" → high-skilled (writes/reworks tools as defenses change). "Wanted payback" → revenge.

**A-1.3-Q2** (beacons while walking; later deliberate interference). War driving (on foot counts); jamming,
which the framework files under denial of service (DoS).

**A-1.3-Q3** (exact SSID, confirmed unauthorized copy). Evil twin. With a properly encrypted HTTPS exchange
the operator can capture/record the encrypted traffic (and see that it happened) but cannot read its
contents without the key.

**A-1.3-Q4** ("page is encrypted so nobody nearby can tell which site"). The assumption that HTTPS covers the
name lookup: an ordinary DNS query can travel unencrypted on unencrypted Wi-Fi and reveal the site name.
With the diagram's VPN carrying all traffic including lookups, nearby observers / local network / ISP see
only encrypted traffic to the VPN; the VPN provider can now see the lookup as it leaves the tunnel.

**A-1.4-Q1** (caller knows public event title, sounds like organizer). The title is public, so knowing it
proves nothing (reconnaissance can collect it); the voice can be an AI clone / digital avatar built from
recordings. Before sharing the guest list: end the call and contact the organizer through a number already
held, and/or ask for a prearranged shared secret word; share nothing until confirmed.

**A-1.4-Q2** (two voice checks). Both checks are the same factor. Add MFA: a second authentication factor of
a different kind (e.g. one-time code or approval on a registered device).

**A-1.4-Q3** (accurate private quote vs planted made-up rule). First: disclosure of confidential data held by
the model (training data or user input coaxed out) — this is the true statement. Second: false
information repeated after planted pages entered the training set (misinformation).

**A-1.4-Q4** (pasting private contact details to build sign-up sheet). Safer: "Make a blank sign-up sheet
template with columns for name, phone and email" and fill in details offline. Hiding/deleting the chat from
view is weak because the tool may already have retained the input for continuous training; it could later
be coaxed out, and hiding it locally does not undo that.

**A-1.4-Q5** (AI examined a large application for weaknesses; called "writing malware"). That is
vulnerability hunting in a large code base, a separate use from drafting malware. Missing: evidence that
the tool produced new harmful code (malware) — and nothing shows malicious intent; defenders use the same
capability.

**A-1.5-Q1** (connections reaching archive; flag frequent refusals). Network-connection change = firewall
rule / security configuration → knowledgeable security technician. Flagging refusals = detection rule →
experienced detection engineer. Both before the change is put into use.

**A-1.5-Q2** (player skips permission check; AI change to program instructions). A knowledgeable programmer,
before applying. Confirm (1) an authorized listener can still play the recording and (2) someone without
permission is refused (the check can no longer be skipped).

**A-1.5-Q3** (failures 09:00:01, :12, :23, :34; "fourth failure within any 30 seconds"). No. At 09:00:34
the window reaches back to 09:00:04, so it holds :12, :23, :34 = 3 failures; :01 is 33 s earlier and outside.

**A-1.5-Q4** ("likely harmful" + message to staff; manager assumes download blocked). Sending a message is an
alert; it changes nothing by itself. Settle it with evidence of a corrective action: the tool's
configured response / action record and the recording's current access setting (or a controlled download
test) showing whether access was actually paused.

**A-1.5-Q5** (why keep original login table). Summaries can tell the wrong story: the draft AI summary said
four tablet failures were followed by a successful tablet sign-in ("likely account takeover"), but the
original device column shows the success came from `desk-01`. The original records let a reviewer verify.

### Guide B (26)

**B-1.1-Q1.** (a) urgency (time limit; losing an offer is not a threatened punishment). (b) intimidation
(threatened consequence, no deadline). (c) neither.

**B-1.1-Q2.** People reflexively hurry when something seems time-sensitive; a 10-minute deadline removes the
pause in which they would ask whether the request makes sense and is safe, and leaves no time to verify
through a trusted channel.

**B-1.1-Q3.** Elicitation (giving away private details). The answers are common challenge-question answers,
so they could let an adversary pass account recovery / reset and impersonate the person; they can also seed
password guesses.

**B-1.1-Q4.** An unrequested code means someone started a sign-in (probably already has the password). Reading
the code aloud supplies the missing piece: the caller can complete the sign-in and use the service as Mira.

**B-1.1-Q5.** Malware installed on the device; data stored in the browser pulled out (saved passwords,
session tokens); landing on a counterfeit page that captures typed credentials.

**B-1.2-Q1.** Burst of failures (45 in ~3 minutes), unusual time (03:02–03:05, if outside the owner's
pattern), unknown device (tablet never used). It does not prove compromise: every attempt failed. It is
evidence of attempted guessing.

**B-1.2-Q2.** `Tigers` = capitalised word, `25` = two-digit number (likely a year), `#` = symbol at the end.
It follows the recipe, so pattern-built guess lists (words × 100 two-digit numbers × a few symbols) contain
it; it meets complexity rules but is predictable.

**B-1.2-Q3.** Build a tailored password dictionary from the facts (Pepper, 2019, 19 → `Pepper2019!`,
`Pepper19#` …) and have an automated tool submit the guesses to the live login (online password attack).
"Pet's name" may also answer a challenge question.

**B-1.2-Q4.** Unique is missing. A leak at any one site yields a stolen password that unlocks every other
account.

**B-1.2-Q5.** The second factor (e.g. one-time code on the user's phone). Social engineering: elicit the
code — call or text with urgency/intimidation asking the user to read or forward it, or send a counterfeit
sign-in page that captures it.

**B-1.3-Q1.** Low-skilled: downloaded ready-made toolkit against known, unpatched weaknesses. Greed: sells
access for money.

**B-1.3-Q2.** Jamming; classified as a denial of service (DoS) attack.

**B-1.3-Q3.** War driving (on foot counts). Learns what wireless networks / kind of network are deployed and
where their signal can be picked up outside the building.

**B-1.3-Q4.** DNS queries (which site names are looked up).

**B-1.3-Q5.** The airport Wi-Fi operator, nearby eavesdroppers and the internet service provider can no
longer see the contents (only encrypted traffic to the VPN). The VPN provider now can see the traffic as it
leaves the tunnel (still unable to read HTTPS contents).

**B-1.4-Q1.** AI voice impersonation (cloned voice / digital avatar) defeating voice-based authentication.
Habit: enable MFA — a second authentication factor still blocks the reset.

**B-1.4-Q2.** Generative AI / LLMs write fluent, native-sounding phishing in any language, so the
unnatural-language clue is gone; judge the request, pressure and link instead.

**B-1.4-Q3.** Some chatbots reuse user input for continuous training; the classmate's medical details could be
retained and later coaxed out by someone else's prompts. It is someone else's sensitive information and
should never go into the prompt.

**B-1.4-Q4.** Verify before acting with a reputable, durable, non-AI source: the school's official site typed
yourself, a printed notice, or the office/teacher via a known number. Another chatbot does not count.

**B-1.4-Q5.** Any two of: drafting new malware; repurposing existing legitimate code for malicious ends;
hunting for vulnerabilities in very large code bases.

**B-1.4-Q6.** Publish the false claim on new or modified web pages so they end up in a model's training set;
the model then repeats it.

**B-1.5-Q1.** A knowledgeable security technician (access-control / firewall configuration change).

**B-1.5-Q2.** No. AI-suggested code fixes must be reviewed by a knowledgeable programmer before being applied;
a user's impression is not code review.

**B-1.5-Q3.** Networks produce millions of digital events a day; analysts cannot examine them all closely,
yet a few are probably malicious, so a trained model must sort them.

**B-1.5-Q4.** Corrective action (the tool acted itself). Instead it could have been configured to alert
cybersecurity personnel (or do both).

**B-1.5-Q5.** AI sorts events in near real time and can alert or act at once, so threats are detected and
answered earlier — e.g. blocking a guessing source or an exfiltration before it succeeds — before
infrastructure or data is lost, damaged or destroyed, whereas manual review might find it days later.

---

## Part 2. Comparison with the guides' keys (read after Part 1 was hashed)

Provenance: Part 1 = first 12,534 bytes of this file, SHA-256
`cf30d5eaabac1aafbecbf3a013ee8aa9f898390a41a5712281e159fea686f606`, hashed 2026-12-17T13:09:04+09:00, before
either answer section was opened.

Result: **48/48 agree in substance with the guide's key. No key is wrong.**

| Q | Agree | Delta (judge vs key) |
|---|---|---|
| A-1.1-Q1..Q4 | 4/4 | Q4: key adds "ask who started the sign-in before using any code" — good habit I did not state. |
| A-1.2-Q1..Q4 | 4/4 | Q1 (clock trap): both "keep all three". Q3: key adds "adding length to one shared replacement would leave the same problem" — good. |
| A-1.3-Q1..Q4 | 4/4 | none |
| A-1.4-Q1..Q5 | 5/5 | Q1: key adds "even a genuine organizer needs permission to receive it" (entitlement check) — I missed it; key is better. |
| A-1.5-Q1..Q5 | 5/5 | Q3: identical count (window 09:00:04, three failures). |
| B-1.1-Q1..Q5 | 5/5 | none |
| B-1.2-Q1..Q5 | 5/5 | Q1: key correctly conditions "unusual time" on the owner's baseline. |
| B-1.3-Q1..Q5 | 5/5 | Q5: I added "VPN provider still cannot read HTTPS contents"; key omits this (not wrong under the index, but less precise than B's own evil-twin teaching). |
| B-1.4-Q1..Q6 | 6/6 | none |
| B-1.5-Q1..Q5 | 5/5 | none |

Character: A's questions are transfer/trap items (wrong-clock record, 30-second window edge, a reviewer
for "reach" vs "flag", an AI summary that misattributes a row) and its keys give misconception feedback
("If you picked urgency, try finding a time limit…"). B's questions are broader (26 vs 22, touching more EKs)
but mostly direct recall/application; keys are terse and correct.

## Part 3. Gates (d5387af guide gates, temp archives)

Method: for each candidate, a temp tree = `git archive d5387af` with the candidate's `study/` overlaid
(each candidate changes only `study/guides/unit-1.md` and its SVGs relative to d5387af). Run with the repo's
ENV-PY interpreter (Python 3.12.13) importing the archive's own `tools/apcy` (import path verified per run).
For reference, the same gates were also run at each candidate's own commit (base 5488f37 tooling).

| Gate (d5387af) | A `7fc2b4f` | B `cce04c0` |
|---|---|---|
| `apcy study lint` | **pass** | **FAIL** — every coverage tag uses bare ids (`1.1.A`, `1.5.B.3` …); the tooling from 27f2243 (#141) requires `LO-`/`EK-` ids → "unknown coverage id" on every tag |
| `apcy study coverage` (Unit 1 ids) | **all 13 LO + 40 EK mapped** (`--require-full` lists only Units 2–5 as uncovered, expected for a one-unit guide) | **0 of 53 mapped** (same tag-format cause) |
| `apcy study run-examples` | pass (1 `runnable` block: SSID bracket print) | pass (vacuous: no `runnable` blocks) |
| `apcy registry check` (namespace `study`) | **pass** | **FAIL** — `pinecross-card.test` not registered (lines 159, 181, 210, 886); `203.0.113.77` (lines 326, 1104) and `203.0.113.91` (line 326) not registered |
| `apcy lint safety` | pass | pass |
| `apcy framework check` / `apcy guard` | pass / pass | pass / pass |
| pytest `test_study`, `test_guide_scenarios`, `test_framework` | 196 passed | 196 passed |
| `apcy dupes --cross-bank` | 0 exam items exist (exams/exam-1..5 hold only READMEs); the gate does not read guide questions | same |
| Supplementary: 5-word-shingle Jaccard (dupes tool's own normalize/shingles/jaccard) of every check-yourself question vs all 96 fixture units | max 0.000 | max 0.000 |
| At own commit (base tooling) | lint fails (`LO-` ids unknown to base tooling); registry/safety did not yet read guides | lint fails (bare ids unknown); same |

Note: at the shared base neither format passed lint; A's `LO-`/`EK-` format is the one the certified
mapping (#141) adopted, so A is correct under the gates the issue names and B is not.

## Part 4. Technical-accuracy read, per topic

Reference: `specs/framework/unit-1.yaml` (incl. `classification` fields and `open_points`) and
`specs/scope-boundaries.md`.

### 1.1 Understanding Social Engineering
- **A** — Accurate. Three acts, channels incl. face to face, intimidation vs urgency, fear/time pressure as
  psychological principles, three harms. Worked example splits the two tactics line by line and isolates
  the request ("why would a booking need her sign-in code?"). Issues: (a) the file/link harm merges two of
  the index's three outcomes ("install software that copies data saved in the browser"); malware install
  and browser-data theft should be separate outcomes (EK 1.1.C.3). (b) "It still has value during those two
  minutes" conflates the message's deadline with the code's lifetime (nit). (c) Unit 1-only tactic rule is
  stated ("Unit 1 uses two names") but not contrasted with Unit 2 / common usage.
- **B** — Accurate and fuller. Explicit framework note (only two Unit 1 tactics; Unit 2 adds more; "scare
  tactic" in common speech) matches the classification field and open point. Worked example ties the
  unrequested code to an in-progress sign-in, a strong forward link to 1.2. Six contrasts in Common
  confusions. Issue: the lookalike domain `pinecross-card.test` is unregistered (gate failure).

### 1.2 Suspicious Website Logins
- **A** — Accurate. Hands-on login table with grouped rows, an innocent alternative (device retrying an old
  password), and "Row 7 needs its own explanation"; the "attempted access vs compromise" contrast meets the
  evidence-vs-proof criterion. Safeguard table maps each weakness to a fix. Issues: 1.2.B.2 (tailored
  dictionary + automated tool) is stated in one paragraph with no worked list; MFA taught as knows/has
  factor categories — correct general knowledge, slightly beyond the index's "something beyond the
  password" (Q4 depends on it; acceptable).
- **B** — Accurate and strongest topic in either guide. Baseline-first login trace with a
  burst/time/device grid, a new-laptop success that is explained by asking the owner, and row 10 ("password
  accepted; code never entered" from the attacker's source) teaching "password compromised, account not".
  Framework note on "online" matches scope-boundaries 4.2.A–B. Concrete tailored-dictionary arithmetic and a
  candidate-password table. Issue: `203.0.113.x` sources unregistered (gate failure).

### 1.3 Best Practices for Public Networks
- **A** — Accurate. Skill by tool-making, six unranked motives, evil twin / jamming (DoS) / war driving
  (walking counts), capture-vs-read contrast, `runnable` SSID comparison, DNS exposure, data-sensitivity
  judgment without prescribing a choice (respects open point 1.3.C.2), VPN moves visibility and HTTPS still
  protects contents. Issues: does not flag open point 1.3/1.3.A (adversary classification is a separate
  sub-theme from the title) nor the Unit 2 "script kiddie" vocabulary link (open point 1.1.A.2/1.3.A.1).
- **B** — Accurate. Framework notes cover the title mismatch, script kiddie/hacktivist vs two-axis
  classification, jamming as DoS, the non-prescriptive Wi-Fi decision and the VPN "moves the observer". Four-
  profile sorting table, attack comparison table, SSID look-alike table and sensitivity table. Two original
  figures are correct. Nit: answer key B-1.3-Q5 omits that HTTPS contents stay protected from the VPN provider.

### 1.4 AI-Based Cybersecurity Attacks
- **A** — Mostly accurate; all six uses and four habits present; disclosure-vs-misinformation contrast is
  good; the speaker-and-claim worked example (shared secret via a saved number, fee checked against the
  staff-written schedule, MFA for the voice-checked account) is well built and robust to "theory of the
  technology". **Issue (accuracy):** "Awkward phrasing has always been a weak clue" sits against EK 1.4.A.2,
  whose point is that awkward wording *used to help* expose phishing and generative AI removes that clue; A
  never states the removal plainly. Needs rewording.
- **B** — Accurate. One subsection per EK; "for years unnatural language gave phishing away … generative AI
  removes that clue" is faithful. Three worked examples (reconnaissance → avatar → shared secret → MFA on a
  voice reset line; planted false information + polished phishing checked against printed non-AI sources;
  prompt triage table). Good contrast list incl. "check with a second AI". Issue: reuses unregistered
  `pinecross-card.test`.

### 1.5 Leveraging AI in Cyber Defense
- **A** — Accurate. Reviewer-by-proposal table with *before use*; the "two kinds of rules" contrast (firewall
  rule → technician, detection rule → engineer) is the best single classification teaching in either
  guide. Capacity arithmetic (28,800 events per 8-hour day). Rule-trace table checked by hand: all window
  counts correct (08:46:28 → 1; 02:14:25 → 4 → alert; 08:51:09 → 0). False positive and false negative
  discussed; AI summary misattributing the success to the tablet corrected against the source table. Alert
  vs corrective action and speed payoff correct.
- **B** — Accurate. Reviewer table + framework note naming each reviewer; three reviewed AI suggestions;
  alert vs corrective action table; night-of-events worked example linking to 1.2 with a human check per
  row. Issue: the "code fix" example's flaw (a file every staff account can read) is an access-control
  problem, and the suggested fix (encrypt stored numbers) does not obviously remove it; this muddies the
  very reviewer-by-kind distinction the topic teaches. Nit: the intro says AI alerts go to people, while the
  topic later (correctly) adds corrective action.

## Part 5. Acceptance criteria (#54)

| Criterion | A | B |
|---|---|---|
| `study lint` passes; `study coverage` maps every Unit 1 LO/EK | **Met** (13/13 LO, 40/40 EK) | **Not met** (lint fails; 0/53 mapped — tag format) |
| `study run-examples` passes for every `runnable` block | Met (1 block) | Met (vacuous, none) |
| Safety lint and registry check (`study`) pass | **Met** | **Not met** (registry: 1 domain, 2 addresses unregistered) |
| Every topic: ≥1 worked example, ≥3 check-yourself with answers | Met (5 worked; 4/4/4/5/5 Q) | Met (9 worked; 5/5/5/6/5 Q) |
| Every `terms[]` term in a key-terms list with own definition | Met (129/129 bolded in the topic's list) | Met (129/129) |
| No contradiction of index/classification; PR lists common-usage differences | Partly met: 1.4.A.2 wording conflicts; callouts implicit (L50, L332–333, L362–363, L416, L470, L679) — PR not in scope of this review | Met in text (9 explicit Framework notes: L101, L296, L506, L544, L593, L613, L626, L914, L1042) — PR not reviewed |
| Cross-bank dupes: no check-yourself ≥0.5 vs any exam item | Met vacuously (no exam items; supplementary max Jaccard 0.000 vs fixtures) | Same |
| Every topic: a common confusion stated as a contrast and corrected | Met (one per topic) | Met (list per topic) |
| A worked example separates suspicious behaviour from proof of compromise | Met (1.2 rows 3–7 + contrast; 1.5 summary fix) | Met, stronger (1.2 row 10; 1.5 human-check column) |
| Judge verdict: technical read per topic + blind answers to every question | This file (Parts 1, 4) | This file |
| Scope: 1,200–1,800 words/topic | Met (1,331 / 1,490 / 1,593 / 1,716 / 1,634) | Over (2,319 / 2,422 / 2,580 / 2,554 / 2,028) |
| Scope: own SVG figures under `study/assets/` | Met (1 figure) | Met (4 figures, original, no marks) |

## Part 6. Scores (100)

| Dimension | Weight | A | B |
|---|---|---|---|
| Gates and mechanical acceptance under d5387af | 20 | 20 | 8 |
| Framework fidelity and technical accuracy | 30 | 26 | 28 |
| Teaching quality (explanations, worked examples, confusions, hands-on) | 25 | 20 | 24 |
| Check-yourself questions and keys | 15 | 14 | 13 |
| Scope conformance (length, figures, callouts, registry discipline) | 10 | 8 | 6 |
| **Total** | 100 | **88** | **79** |

## Part 7. Winner

**A (`7fc2b4f`).** It is the only candidate that passes every gate the issue names under the d5387af
gates, maps all 53 Unit 1 ids, stays in the length band, and its one accuracy defect is a single sentence.
B is the richer teaching text (more explicit framework notes, the best login-history trace, more
figures), but it fails three acceptance criteria as committed (lint, coverage, registry) and runs 30–45%
over the length target; it would need a retag of every heading, registry additions and a trim before it
could merge. Recommend merging A with the fixes below and porting the listed B strengths.

## Part 8. Fixes

### A (winner; required before merge)
1. 1.4 (line 523): replace "Awkward phrasing has always been a weak clue" with the index's point: awkward
   wording used to help expose phishing, and generative AI (LLMs) removes that clue.
2. 1.1 harm list: split the file/link harms into the index's three outcomes (install malware; pull data the
   browser stored; counterfeit page that captures typed credentials).
3. 1.3: add a short note for open point 1.3/1.3.A (adversary classification is a separate sub-theme from the
   public-networks title) and the Unit 2 vocabulary link for low-skilled adversaries.
4. Make each common-usage difference explicit at lines 50, 332–333, 362–363, 416, 470, 679 (and the VPN
   "moves the observer" paragraph) so the PR can list them; the PR must list them.
5. PR evidence: coverage table, the gate summary above, and a statement that the cross-bank dupes gate had
   no exam items to compare and does not read guide questions.

### A (recommended)
6. Port from B: the "correct password from the attacker's source, second factor never completed" row
   (password known ≠ account entered) and a concrete tailored-dictionary example for 1.2.B.2.
7. Drop `[coverage: LO-1.1.A]` from the H1 (the intro does not teach 1.1.A).

### B (only if it is carried forward)
1. Retag every heading with `LO-`/`EK-` ids.
2. Register `pinecross-card.test` and the `203.0.113.x` addresses in the `study` namespace, or replace them with
   registered artifacts.
3. Trim each topic toward 1,200–1,800 words.
4. 1.5 code-fix example: use a code flaw (e.g., a missing permission check) instead of an over-broad file
   read permission.
5. B-1.3-Q5 key: add that HTTPS contents remain unreadable to the VPN provider.

## Room statement
Clean-room only: issue #54 body, certified framework/scope specs, repo tools and `docs/contracts.md`, the two
candidate commits and d5387af. No audits, references, outside material, `specs/ui`, PRs or other reviews were
opened; no agents were started; nothing was written to the repository or GitHub.
