# Final bank recheck for issue #36 at `714e264`

| | |
|---|---|
| Reviewer | `claude-fable-5-2`, one agent, no delegates |
| Date | 2026-12-19 |
| Commit rechecked | `714e264c3344566535957cb4163ca9c9f48a1b5b` |
| Original review | `reviews/batch/pre-fable-1697919.md`, written against `1697919` |
| Room | ROOM-CLEAN. Repository files and general knowledge only |
| Access | Read-only. `git archive 714e264` into `~/.cache/recheck36-fable-714e264-46luly`. A second archive of `exams/` and `blueprints/` at `1697919` in `~/.cache/recheck36-fable-old1697919-ISQcpJ`, used only to compare hashes and see what each changed item looked like before |
| Scope | Section I of the five forms: 300 items, 25 shared stimuli, 20 figures |

## 1. Verdict

**APPROVE for council.** Nothing in the original review still blocks, and the revision introduced no rule breach.

- All ten findings the original review said to fix first are closed: R1, R2, R3, R4, R6, C2, C3, L1 and L2 are fixed. C1 is fixed as far as the frozen blueprint allows (section 4.2).
- Of the 42 original findings: 24 fixed, 2 withdrawn, 16 outstanding. All 16 are non-blocking. Eleven of them are held in place by the frozen blueprint and need a recorded disposition, not an edit (section 9). The other five (C4, D4, D5, X1, X3) are open to an edit if the council wants one.
- The revision changed 47 item hashes and no key letter, LO, EK, skill, fingerprint or set. `blueprints/` is byte-identical to `1697919`.
- `make check` exits 0. The duplicate report is empty and the highest pair in the bank fell from 0.178 to 0.137.
- One of the two earlier leak-scan matches is gone. The other remains and is still benign.

**Must be fixed before council: nothing.**

**Recommended, not blocking** (each is one line; section 6 has the detail):

1. `exam-5-q14` stem still gives `exam-1-q02`'s key almost word for word (X1). Delete the clause "dismissing alerts without checking them".
2. `exam-5-s05` lost the sentence "The host firewall applies the first matching rule" in the revision. `exam-5-q50` depends on it. Put it back.

If either edit is made, only the hashes named in section 6 change, and nothing else here needs rechecking.

No finding in this report says an item is wrong. I did not check correctness.

## 2. Method and limits

- **Read.** All 300 items at `714e264`, exam by exam in question order: resolved stimulus, every exhibit, figure alt text and caption, stem, options, key, explanation and review note. For the four changed figures I also read the SVG text. For the 47 changed items I read the `1697919` version beside the new one.
- **Reservations.** `blueprints/README.md`, sections "Distinct decisions across sections", "Separating related decisions within each form" and "Separating related decisions across forms". Every remedy below stays inside them.
- **Rules.** `docs/drafting/content-rules.md` 1.3 to 1.11 and `docs/dupes.md`.
- **Not opened.** `audits/`, `reviews/` other than the one original review, `reviews/batch/pre-astra-1697919.md`, `docs/drafting/review-inventory.md` (new since `1697919`; it may hold dispositions, so I left it closed to stay independent), every other file in `~/.cache/apcy-briefs-0603694/`, commit message bodies, any outside source. No GitHub reads or writes.
- **Not checked.** Correctness of keys, scoring, the 85 drill items, study guides. Issue #36's acceptance list is on GitHub and I did not read it.
- **Section II.** There is still no `frq.yaml` or manifest under any `exams/exam-*`. The FRQ matrix, FRQ-to-MCQ leak search and `exam_hash` cannot be checked. Section 7 lists what to look at when Section II lands.
- **Live checkout.** I made no changes to it. Its branch read `integrate/36-repairs` when I started, `verify/99-native` part-way through and `integrate/29-reviewed` when I finished, each time with a clean status. I did not switch it; something else is moving that checkout. My work used the commit by SHA, so it is unaffected.

Status words used below:

| Status | Meaning |
|---|---|
| Fixed | The two items no longer ask for the same decision, or the give-away is gone |
| Fixed within reservation | The repeated trick is gone. What remains is something the frozen blueprint assigns to both items. No further edit is possible without reopening the blueprint |
| Withdrawn | On rereading I no longer hold the finding. Reason given |
| Outstanding | Still present. All are non-blocking. Each has a remedy or a reason no remedy is available |

## 3. Gates at `714e264`

Run inside the archive after `uv sync --locked`.

| Check | Result | At `1697919` |
|---|---|---|
| `make check` | exit 0 | exit 0 |
| pytest | 4049 passed, 23 skipped | 3770 passed, 23 skipped |
| `apcy verify` | ok: 84 script-verified, 216 conceptual (E1 22/38, E2 14/46, E3 15/45, E4 11/49, E5 22/38) | 68 / 232 |
| `apcy blueprint conform`, `apcy keys check` | ok, 5 exams | ok |
| `apcy blueprint check` | ok, 5 blueprints | ok |
| `apcy registry check`, `lint safety`, `lint style`, `framework check`, `guard` | passed | passed |
| `apcy council check` | ok, 0 ledgers | ok, 0 ledgers |
| `apcy dupes` | 385 units, 0 failing, 0 waived, 0 reported, **1** leak candidate | 2 leak candidates |
| `apcy dupes --cross-bank` | 0 failing over 33,600 comparisons | same |
| `apcy dupes --report-at 0.05` | 25 pairs, highest `exam-3-q15` / `exam-5-q30` at 0.137 | 27 pairs, highest 0.178 |

`lint style` still gives its one warning on `exam-3-q48` (longest option 24 characters, shortest 10). `registry/dupe-waivers.yaml` still holds `waivers: []`.

## 4. The 42 original findings

### 4.1 Repeats

| ID | Status | Evidence |
|---|---|---|
| R1 | Fixed within reservation | `exam-1-q04` now logs each URL in two parts and the student adds them by request ID. Totals are 480, 490, 530 and 500 against 512, so the at-limit decoy is gone from E1. `exam-5-q29` keeps three limits and its at-limit row. Both still compare a size with a limit, which the 5.6.E reservation gives to both ("E1 Q04 locates a single outlier against the stated limit"; "E5 Q29 ... exceeding that component's own limit") |
| R2 | Fixed | `exam-2-q10` now starts from a register entry of "high" and keys "Challenge it": the message that sets the temperature is easy to read but hard to alter. `exam-4-q30` still corrects an AI "low" to "high". Opposite directions, and the shared two-by-two option grid is gone. Both stems still say "a major loss", which is harmless |
| R3 | Fixed within reservation | `exam-5-q07` no longer says the list was encrypted "with Eva's public key". It says "using asymmetric encryption", adds that the sender replaced his own pair mid-week, and asks which key works for both lists. `exam-1-q36` now offers four people's public keys. The pair is still one fact from two ends, but the 5.4.A reservation assigns exactly that ("E1 Q36 explains whose public key the sender uses"; "E5 Q07 ... infer which matching key the recipient needed"), and it bars my original remedy ("omit key custody decisions") |
| R4 | Fixed | `exam-2-q13` asks which risk is reduced by a rule to store keys in a separate vault off the server; all four options are cryptography-policy matters. `exam-3-q16` asks which provision shows whether a ten-day repair was on time; all four options are deadlines in the web policy. Neither key is the other's distractor any more |
| R5 | Fixed | `exam-4-q51` is now about a new lock that fails when a cart props the door, and asks which finding keeps likelihood high. `exam-1-q40` still rates open paper deeds. Matches the 2.2.C reservation |
| R6 | Fixed within reservation | `exam-5-q46` is now a five-row log. The student counts back three seconds from the block, separates source P from Q, and only then attributes the block to the NIPS. The NIDS-reports, NIPS-blocks fact still decides between options C and D, but the 3.5.A reservation assigns that to E5 Q46 ("Attribute the notification and the recorded intervention to their respective sources") |
| R7 | Fixed | `exam-3-q50` now chooses between two WPA3 profiles and keys "equal protection": beacons do not change encryption strength. "WPA3 is the strongest" is left to `exam-1-q38` alone |
| R8 | Outstanding | `exam-5-q30` was edited but the hinge is the same: rule 4 (allow) decides and the later rule 6 (deny) also matches. `exam-2-q54` still turns on an earlier allow in front of a later deny. The blueprint assigns both ("E2 Q54 predicts the effect of adding a deny. E5 Q30 chooses between two existing matches"), and my original remedy, the default action, belongs to Exam 5 C(i). **Disposition to record.** One option the council could weigh: make rule 4 the deny and rule 6 the allow, which keeps key A. I do not recommend it without Section II in hand, because Exam 5's free response is about allowed traffic being wrongly denied |
| R9 | Fixed | In `exam-5-q12` both internet links now have a firewall. The gap is a failover route that joins the fiber route after F1. `exam-2-q60` still turns on a backup link with no firewall. Different missed boundary, as asked |
| R10 | Fixed | `exam-3-q13` now gives a yes/no table of who may start connections in each direction and the student matches it to the stated behaviour. `exam-1-q19` reads public services off a diagram. Three uses of 3.3.A.1 remain, as the 3.3.A reservation sets out |
| R11 | Fixed | `exam-5-q41` now has a 15-character rule, one machine accepting 16 and one accepting 14, and keys "undetermined, noncompliant". "Minimum 12" appears only in `exam-3-q14` |
| R12 | Fixed | `exam-1-q39`: the AI's recommended plan is now sound, and the key deploys it after a technician tests it in a copy. `exam-2-q31` and `exam-5-q18` still hold or test a flawed AI proposal, and both still use an unqualified reviewer as a distractor. Note for council: the 1.5.A reservation says "a specific defect in each AI proposal". In E1 the defect now sits in the plan the AI proposed but did not recommend (plan H). I read that as conforming |
| R13 | Withdrawn | The 3.5.C reservation makes the two items test separate criteria and each holds the other's constant. `exam-1-q45`'s captures are "equally steady" and differ in cleanliness and work mix. `exam-5-q28`'s samples are all "while the network was clean" and differ in steadiness and service type. I under-weighted that the first time |

### 4.2 Converged mechanisms

| ID | Status | Evidence |
|---|---|---|
| C1 | Outstanding | `exam-5-q45` and `exam-5-s04` changed: the file is now `-rw-r-----`, the owner is listed in the group, and the key is "ejin under the owner permissions". The shared resolution (group write bit plus membership) is gone. What remains: both `exam-3-q20` and `exam-5-q45` show an `ls -l` line with a group roster and ask which account, under which class, can write, with an account-by-class option grid. Both are frozen: "E3 Q20 identifies the class whose permissions made an edit possible" and "Q45 identifies an authorized writer with group write held constant". My original remedy (move E3 q20 to harm) is barred. **Disposition to record; no edit available** |
| C2 | Fixed | `exam-3-q33` now has two subnets with one permitted path (label requests). The flood stays in checkout, yet the wardrobe desk loses the service that lives there. `exam-5-q03` keeps "confined to the subnet". This is the remedy I suggested |
| C3 | Fixed | `exam-5-q40` is now about one account requesting confidential bids it has no approval for, and how many were sent. No hours or origins. `exam-2-q25` (outside hours) and `exam-1-q30` (unrecognised device) remain and differ from each other |
| C4 | Outstanding | The decisions now differ: `exam-1-q34` adds one exception; `exam-5-q50` sets port and protocol on two existing rules, and its key needs both protocols on the shared port. But both exhibits still have two services on one port number over TCP and UDP (8444 in E1, 8121 in E5), and both runners-up turn on it. Remedy if wanted: give E1's "Delivery status" its own port; E1's reservation asks only for "the required service and destination port". Low weight |
| C5 | Fixed | `exam-5-q12` now needs a conditional trace through one outage at a time, with internal firewalls as a decoy. `exam-1-q32` is a two-column lookup. Both still ask for the unfiltered route; I now rate them adjacent |
| C6 | Fixed | Of the 13 items where an AI gives a judgement, the key now accepts it in three (`exam-1-q39`, `exam-1-q59`, `exam-4-q16`) and half-accepts it in one (`exam-3-q45`, "the claim held when issued"). It was one of 13. Two residues for the council: (a) the four "AI or scanner says low and it is not" items are unchanged (`exam-1-q21`, `exam-2-q33`, `exam-4-q30`, `exam-3-q52`), and nowhere is a "low" right; (b) Exam 5's three (`q18`, `q27`, `q32`) and Exam 2's two (`q31`, `q33`) all still reject |
| C7 | Outstanding | Six LOs still ask for a risk rating, by blueprint. Variety improved: `exam-2-q10` challenges a rating, `exam-4-q51` asks what keeps one component high. Disposition to record |
| C8 | Fixed | `exam-3-q11` is now one caller who drops the deadline and threatens a complaint ("switches from urgency to intimidation"). `exam-5-q38` asks which pressure survives once supply is known to be ample. The line between the two terms is now consistent: a time limit is urgency, a threat for refusing is intimidation, and E5's explanation says so |
| C9 | Outstanding | `exam-2-q23` and `exam-3-q25` are unchanged. E2 compares counts with a stated normal; E3 weighs four explanations of one burst. Parallel statements 1.2.A.2 and 4.4.D.1 force the likeness. Disposition to record |
| C10 | Outstanding | `exam-4-q27` and `exam-5-q34` are unchanged. Both come from the blueprint's direction rule ("Give the conclusion and ask which observation supports it") and E5 Q34 has its own reservation. Disposition to record |
| C11 | Fixed | `exam-2-q37` now moves the detector: fewer routine alerts, but the west door loses coverage. Alert fatigue is left to `exam-1-q02`. See N3 for a small new likeness |
| C12 | Fixed | `exam-2-q56` now counts flagged patterns and case updates to find how many new cases the team received. `exam-3-q42` keeps "sorts events by likely threat" |
| C13 | Outstanding | Unchanged, low. "Two different kinds of proof" in `exam-5-q36`, `exam-2-q30`, `exam-1-q37`; offline guessing in `exam-1-q28` and `exam-5-q32`. Reservations cover E2 Q30, E1 Q37, E1 Q28 and E5 Q32. Disposition to record |
| C14 | Fixed | `exam-2-q16` no longer resolves on "one port, very many sources": both ports show thousands, and the student subtracts approved test addresses and computes the net gain. MAC flooding is still the attack in four items across three LOs, which the EK plan fixes |

### 4.3 Recurring devices

All six are outstanding and non-blocking. None was changed on purpose.

| ID | Now | Note |
|---|---|---|
| D1 | `exam-1-q12`, `exam-3-q56` unchanged | E1 Q12's reservation requires the "relative speed" step |
| D2 | `exam-1-q12`, `exam-3-q07`, `exam-4-q06` unchanged | Each has its own reservation |
| D3 | `exam-2-q47`, `exam-3-q47`, `exam-4-q12` unchanged | Each has its own reservation |
| D4 | **Eight items, was seven.** `exam-4-q11` was rewritten and is still a budget sum. `exam-5-q55` was rewritten from a reason into a cost comparison | See N1 |
| D5 | `exam-1-q60`, `exam-2-q46`, `exam-3-q32`, `exam-3-q37` | `exam-2-q46` now picks the approved digest by required revision first, which helps a little |
| D6 | `exam-2-q45`, `exam-4-q05`, `exam-5-q59` | `exam-5-q59` rewritten, still a decoy by reservation |

### 4.4 Leaks inside one exam

| ID | Status | Evidence |
|---|---|---|
| L1 | Fixed | `exam-1-q24` no longer uses "jammed" or states the failure pattern as the sign; its stem says "deliberate radio interference" and the options name only a zone and how conclusive the evidence is. `exam-1-q25` now asks which transfers a test interrupts (two wireless directions against a cabled print job), which Q24 does not help with. No option or stem in Exam 1 contains "jam" |
| L2 | Fixed | `exam-3-q02` now classifies RSA and ECC only (both asymmetric, mixed, both symmetric). No other Exam 3 stem, option or exhibit classifies either family. `exam-3-q59` still calls AES symmetric, which no longer removes any option |
| L3 | Fixed | `exam-2-q46`'s caption is now "Digest prefixes by file revision". No algorithm is named anywhere in the item |
| L4 | Fixed | `exam-4-q17` now opens "Suppose viewing notice 8, revision 2, lets an attacker act with the viewer's permissions" |
| L5 | Part fixed, part outstanding | (a) Fixed: `exam-2-q35` now asks for "the exported public key used in the last step" and no longer treats it as the file to hand over. (b) Outstanding, minor: `exam-3-q19`'s options still print the group triad `exam-3-q20` reads. Both items are frozen by reservation, and each is still answerable with the other covered |

### 4.5 Carries across exams

| ID | Status | Evidence |
|---|---|---|
| X1 | Outstanding | Neither item changed. `exam-5-q14` stem: "showing alert fatigue, dismissing alerts without checking them". `exam-1-q02` key: "may dismiss the real warning without checking it". Remedy in section 6 |
| X2 | Withdrawn | `exam-1-s01` says a copied voice can sound like a colleague and never mentions AI. All four options of `exam-3-q08` begin "Use AI to", and its own stem ("upon recognizing the director's voice", "recordings") points to the key. The carry adds nothing the item does not already give |
| X3 | Outstanding | Neither item changed. `exam-2-q15` stem defines a turnstile ("admits one person per badge scan"); `exam-3-q36` keys the turnstile. Both sit on 2.3.B.5. Remedy if wanted: drop the defining clause from E2 and leave the goal ("prevents extra people from entering ... on one scan"). Low weight |
| X4 | Fixed | See R3. `exam-5-q07`'s stem no longer states `exam-1-q36`'s key |

### 4.6 Stimulus tricks reused across exams

- Exam 3 s01 and Exam 5 s04 (listing with roster): still built alike. See C1.
- Exam 1 s03 and Exam 5 s05 (rules beside services with a same-port twin): still built alike. See C4.
- Exam 2 s02 and `exam-5-q40` (sign-ins against hours): gone. See C3.

## 5. Leak scan and key grids

**Leak scan.** `build/leaks.md` now lists one candidate.

| ID | At `1697919` | At `714e264` |
|---|---|---|
| G1 | `exam-1-q16` key "Authority" in `exam-1-q56` option A. Benign | Still listed. Neither item changed (both hashes equal). Still benign: in Q56 the word means purchasing authority and sits in a wrong option |
| G2 | `exam-5-q60` explanation "between 08 00 and 18 00" matched `exam-5-q40` | Gone. `exam-5-q40` was rewritten and no longer has hours. `exam-5-q60` is unchanged |

No new candidate appeared.

**Key grids.** All five are letter-for-letter the same as at `1697919`, so balance (15 of each letter), runs and independence are as reported before. Key single longest option: 7, 2, 4, 4, 5 per exam. Single shortest: 11, 12, 12, 14, 7.

The two same-letter observations stand: LO 4.2.D is keyed B in four of five items and LO 4.4.A in four of six. Key letters are `planned_key` in the frozen blueprint, so reordering options is not available. Disposition to record.

## 6. New issues from the revision

None breaks a rule. All are for the council's record.

| ID | Weight | What | Remedy |
|---|---|---|---|
| N1 | Medium-low | `exam-5-q55` (LO 5.6.B) is now a budget sum: three production files at $8 each ($24), against a $20 plan that covers only one of them ($36 in all), with a $30 limit. `exam-3-q21`, same LO, also prices coverage of three files against a budget ($40 per owner, $90 limit) where the cheaper tools do not cover what is needed. The knowledge differs (E3: only DLP sees transfers; E5: which files are critical), and the blueprint's concept for the E5 slot is `affordable-integrity-monitoring`, so cost belongs there. I rate them adjacent, not a repeat. It also raises D4 to eight items | None needed. If the council wants one, give E5 the two totals and ask which fact about the plan justifies the choice |
| N2 | Low | LO 5.6.C now has four items that compare a notice time with a deadline: `exam-2-q58`, `exam-3-q45`, `exam-4-q05`, `exam-5-q44`. `exam-3-q45` joined the group when it gained "two minutes to respond, three before, four away". The reservations name time for the other three | None needed |
| N3 | Low | `exam-2-q37` and `exam-1-q23`, both LO 2.4.B, now share a figure convention ("Dots mark doorways", shading is the sensor's field) and one step: is each doorway inside the shading. Each has a second, different hinge (alert rate in E2, reach height in E1) | None needed |
| N4 | Low, but a regression | `exam-5-s05` used to say "The host firewall applies the first matching rule". The revision dropped it and added a deny-all as rule 3. `exam-5-q50`'s key and explanation ("Rule 3 denies the remaining traffic") rely on top-down order, which the exhibit no longer states | Restore the sentence. Changes the hashes of `exam-5-q49`, `q50`, `q51` |
| N5 | Low | Reservation drift in `exam-5-q50`. The reservation says the source "must keep access to one service". The item now narrows two rules, and one source keeps two services | Council to confirm the reading. No edit proposed |
| N6 | Low | `exam-5-q46` has the NIPS block because of a NIDS alert while the NIPS's own alerts on the same source come two and five seconds before the block. The stem's "exactly 3 seconds" makes the key unique, so this is realism only | For the correctness reviewers |
| X1 | Carried over | See 4.5 | In `exam-5-q14`, change "are showing alert fatigue, dismissing alerts without checking them" to "are showing alert fatigue". Changes that one hash |

Checks that found nothing: no changed item's key text or explanation phrase appears in another item of its exam (leak scan plus my reading); no two option sets are equal; no changed item duplicates the decision of a same-LO item beyond N1 to N3; every changed item still fits its row in the across-forms reservation table, with the two notes at R12 and N5.

Reservation conformance of the changed items I looked at closely: `exam-1-q04` (single outlier, one field), `exam-1-q24`/`q25` (zone plus limit of inference; separate controlled event), `exam-1-q59` (narrow to the supported group), `exam-3-q13`, `exam-3-q33`, `exam-3-q43`/`q44` (neither names the other's field), `exam-3-q45`, `exam-4-q11` (cost of central alerting), `exam-4-q51`, `exam-5-q07`, `exam-5-q12`, `exam-5-q16` (vestibule post), `exam-5-q30` (first of two matches), `exam-5-q45`, `exam-5-q46`, `exam-5-q59`. All conform.

## 7. Watch list for when Section II lands

1. `exam-5-q45` now shows a group that lacks write and a member asking for it. Exam 5 D(ii) is "Add group write while preserving other rights". Check that Q45 does not hand D(ii) its repair.
2. `exam-5-q30` (allow decides, later deny also matches) against Exam 1's free-response firewall failure, "Earlier allow shadows deny", for a student who sits both.
3. `exam-5-s05` and `exam-5-q50` against Exam 5 C(i) and C(ii), which use a numbered final deny. The exhibit now has one too.
4. `exam-1-q24`/`q25` against Exam 2 A(i) and A(ii) on jamming.
5. The FRQ matrix, FRQ-to-MCQ leak search and `exam_hash`, none of which can run yet.

## 8. Item hashes

Computed with `apcy.package.item_hash` over all 300 items at both commits.

- Of the 113 items named in the original review, **78 have the same hash** and **35 changed**.
- **47 items changed in all.** The other 12 were not named in the original review: `exam-1-q53`, `exam-3-q27`, `q28`, `q29`, `q44`, `exam-5-q16`, `q17`, `q43`, `q44`, `q49`, `q51`, `q55`.
- Seven of the 47 changed only through their shared stimulus: `exam-3-q29`, `q42`, `q43` and `exam-5-q43`, `q44`, `q49`, `q51`.
- `exam-1-q33` and `exam-1-q52` changed on disk (verification hook only) and keep their hashes.
- Every finding I mark fixed has a changed hash on at least one side. Every pair I describe as unchanged has both hashes equal. Three outstanding findings sit on items whose hash did change without removing the likeness: R8 (`exam-5-q30`), C1 (`exam-5-q45`) and D4 (`exam-4-q11`, `exam-5-q55`).

| Item | Was (first 12) | Now |
|---|---|---|
| `exam-1-q04` | `ce2843d74b65` | `6b843568b3023146e3e3c0af6a72e7a8581ee3a8266e0dca4dbfcd4aa61ad774` |
| `exam-1-q24` | `ba8653148f60` | `aaaf8a2da2d8a5eb767150fb5418380a3150b1c0259f0e356413d06a034474d7` |
| `exam-1-q25` | `e07425e298a5` | `66f52e15f1dd6e2494b4d1f7b88030718e06d4f55f91edc1b6a4ccd5a3ae7cfa` |
| `exam-1-q36` | `8c852f18eab8` | `0786ecf706de85090ac35da63b48067813c5e0ca28056ec37f0e276470aeadb0` |
| `exam-1-q39` | `e41428808394` | `0ed6a1060da1c1fd8a1ad3629d6f6de9a1856c696600c52304da0028a4ac37a1` |
| `exam-1-q53` | `1e4e06941b3c` | `e5a29b148eca7c415c84d9f2ef34bbd9b17245d75b7d0ad65263172f2a1a15f5` |
| `exam-1-q59` | `aaf071a05ca6` | `d58d4acbcebdc6c78d7bbdd2fc2f1a090ba8c8440ae9e403492deeca71d026ff` |
| `exam-2-q10` | `38d57f2c41e3` | `596e69d51cdd6cd3e60cb5e7d350659cdedef59f24cfb17ce668e865e9e0cdc6` |
| `exam-2-q13` | `45b686b60413` | `f19a880f3f09169325ff59265a5a003ac3ba891d8b40ca46e2418cf917aa6240` |
| `exam-2-q16` | `a0304ff1ff9a` | `359f36ad8a6a41fc4b861017a31817a43ed741ab2d0964e67a952e5ebeae5a8e` |
| `exam-2-q35` | `2418ee243911` | `1fa8b957df021cd28b7a8fb61c473e78bcaeae2a592585437fb600c48ba0fdfb` |
| `exam-2-q37` | `6032a1997018` | `9881afc0680009c325c2d55627d43d31b44ac92f9109510895647ddcf4db08de` |
| `exam-2-q46` | `a063f0330b1d` | `91286bd4ff2398845941937b1505163df46efa645c9cd4f6ad6646362f6f0b95` |
| `exam-2-q56` | `59e8be6e7686` | `81a83a6feca47f1526c648f16a895c52b9db7c41a06bea9c9153a8b6122fede8` |
| `exam-3-q02` | `5a9bce93f99a` | `6ba809604dfe922a514554a7d718e9e2a14b4e49887ee76cb6cf275be14fedc9` |
| `exam-3-q11` | `750c7fa34306` | `9640f0d2c3980ef492756dde960e35b1ad4b42e6a9339e834a08bbcd4cf23c8f` |
| `exam-3-q13` | `2e95fe26480b` | `55c2f06bf04645905b060686e0d898c85e8eff5a9902e17e6cec83461828723b` |
| `exam-3-q16` | `edd630aa4ff5` | `988bf6d4ed59ea34cc74e70897a07eb1184bc76557f1e0e3daf1a9ca00fcc5cd` |
| `exam-3-q27` | `d0c443cd23fe` | `4ddebf55008fd08dc11a84c77b0acb11c0a87d07c5734e9842a9c90b70970c11` |
| `exam-3-q28` | `226d94832ac1` | `0d756d8f5909bf9d47c766be5baf0e54a1fc3e2ec46c76348fd23762fa0cd3b6` |
| `exam-3-q29` | `011a8d9981eb` | `c3047a3bda672bfe5a18a64f2db55e8982e0c367b3bd84d258ed966c3412b803` |
| `exam-3-q33` | `5e13567521ba` | `1445b9e443940802c1b0e648b7979a485277e737c1db43e5cc1a21a6bf8d627a` |
| `exam-3-q42` | `42871cbb0a03` | `e7353de4293e2323026791a63005f2e3ed30b2e8479e71e19ffeb49991551656` |
| `exam-3-q43` | `04e0b714525b` | `c21a18da54483a34e0522c45102f23935e754c54f44cda5564fc974e5ab089c7` |
| `exam-3-q44` | `611a3d87b43d` | `5b2e0d3fea2e7ce8dd13273818db7323bfd2896adab0cf40bb2409270992970a` |
| `exam-3-q45` | `0be6ce5a4bb4` | `6d7e34fbf24b6950384c6022ecc67b66140bfbf3e0e8b70fcf1656da33def856` |
| `exam-3-q50` | `e5be419a5f41` | `bb0680805be680e9f33507090972fd1bb566d878c93b41f6fa7ae1cd975cfffa` |
| `exam-4-q11` | `13bd24536c16` | `51576a9470c4f60ad1658443259ce7b031283ad3848a6b51ae39e26682d5084b` |
| `exam-4-q17` | `4840e61d3922` | `f395e00e691af4e4f9fb49f3e2bc3bc939ec29c8249ca4fbe2b803a79e9a7246` |
| `exam-4-q51` | `017857505e6e` | `63485f2cb59aa80e0d7ce42c537719a437ff2a3c8168c4ad862ffb36689bf913` |
| `exam-5-q07` | `27cf91f55c18` | `8636a042e22da5016b1cef04c9fa13846f4752cb57cfbff9e9cc9e851f2c7fad` |
| `exam-5-q12` | `a948fb685757` | `0380d0186a4b72a0ded1e617ed3a6cf67568bfa409ed624d8e9e8e6723f111ed` |
| `exam-5-q16` | `2a1ec5322a74` | `8c84f4fedaa287177cb445566b3a76558e6fb07e27f2b13305431686ddb93311` |
| `exam-5-q17` | `da7977fbb659` | `de781faa9a151783109fb8a56519f5e261ed51051393657cb05f6d93d4c3b888` |
| `exam-5-q30` | `1a2b1798acc0` | `a0a8982f3913b44dd930814b4b70a7fa315f2c22e05bb2669d081916eaca6150` |
| `exam-5-q38` | `e45b66fc0cf2` | `3f9daead671547d874986ca1c71656e3637215c302b1c0de4be2e5c51d647dcd` |
| `exam-5-q40` | `218e0fc419bf` | `a7592d4b3e94f11a82208ffe26ac57f7168bade3caec863bd88d6383f474a4a7` |
| `exam-5-q41` | `d9465700027e` | `98e52ffd881220377a312ce5be6b2bfd592b964e1649847991a8e292e5815295` |
| `exam-5-q43` | `ae2750d2d4a5` | `b9a4de489934629fdad4489758c7f2a9357ff7fea564c55d04d1376541e134c7` |
| `exam-5-q44` | `5af96b321ee7` | `791f1ae266ef40dc192bb666e51e5209559cef11695b775a95c44e364f89be15` |
| `exam-5-q45` | `90e8231c0aa8` | `c7581b9474c0bf68208041ecd84518082dba469a982f71807f4d1717530d8f21` |
| `exam-5-q46` | `227e56569bd6` | `3616bad0b53a989d4caea2a40eb07049507e89b05daf96fdd45cf2bc978fa541` |
| `exam-5-q49` | `879e8a4b4142` | `57113fc5bdcb17417707e8b04424337c7ae417af5ac77cf02d4dd0b1db768686` |
| `exam-5-q50` | `d03b2c72b0c7` | `0dcc452fa012b6f89f17b022d473dc1aa3151aae0e4a578a02a2d0ff82713ec0` |
| `exam-5-q51` | `b2df77268786` | `d716abafdb38bee7e277dacafd42026a91625619355aa98ad15a47b95a5cf819` |
| `exam-5-q55` | `542cc0cb1a17` | `a02811efc355ae0d342ccca4179938468f9c4809fe34e51ae5539f6f46dcb111` |
| `exam-5-q59` | `fb93e9b18331` | `98c50757c0f4c98518a603c75bfd0cc0b27e0471970fc8c715bbbfa9f002e054` |

The 253 items not in this table have the hash they had at `1697919`. For the 78 named ones, that is the value printed in section 11 of the original review.

## 9. Dispositions for the council to record

These are the outstanding findings where no edit is proposed because the frozen blueprint assigns the likeness. Each needs a line in the council ledger, not a change.

| Finding | What stays alike | Frozen by |
|---|---|---|
| R1 residue | Size against a limit in `exam-1-q04` and `exam-5-q29` | 5.6.E row, across forms |
| R3 residue | Public key to encrypt, private key to decrypt, from each end | 5.4.A row, across forms |
| R6 residue | NIDS reports, NIPS blocks, three times | 3.5.A row, across forms |
| R8 | First match wins with an allow before a deny | 3.4.B row; form 5 Q30 |
| R10 residue | Screened subnet three times | 3.3.A row |
| C1, L5(b) | Listing plus roster, account and class | 5.1.A row; form 3 Q19; form 5 Q45 |
| C7 | Six rate-the-risk LOs | Framework and slot plan |
| C9, C10, C13 | Parallel statements; inverse "find the supporting detail" | Direction rule; form 5 Q34; E2 Q30 and E5 Q32 reservations |
| C14 residue | MAC flooding in four items | 3.1.A row and EK plan |
| D1, D2, D3, D6 | Recurring devices | Per-item reservations |
| Key letters | 4.2.D and 4.4.A mostly B | `planned_key` |

Not frozen, and left to the council's taste: C4 (same-port twin), X3 (turnstile definition), D4 and N1 (budget sums), D5 (digest columns), C6's two residues.

## 10. Uncertainty

- **"Fixed within reservation" is a judgement.** A reader who holds rule 1.3 strictly, against the blueprint, would call R3 and R6 still repeated. I count the blueprint's across-forms table as the batch's stated meaning of "different decision", since it is frozen and the gates pass against it.
- **Decision phrases are mine**, as in the original review.
- **I did not check correctness.** N4 and N6 are the only places I touch it, and only because the revision created them.
- **I did not read `docs/drafting/review-inventory.md`.** If it already records dispositions for the items in section 9, that work is done.
- **Drill items** were inside the `apcy dupes` runs and I did not read them.
