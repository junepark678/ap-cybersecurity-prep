# Pre-council cross-exam review of the combined 300-question bank (issue #36)

| | |
|---|---|
| Reviewer | `claude-fable-5-2`, one agent, no subagents |
| Date | 2026-12-17 |
| Commit reviewed | `1697919564127594eba193c8dfe38118de6c23c8` |
| Room | ROOM-CLEAN. Repository files and general knowledge only |
| Access | Read-only, from a disposable `git archive` of the commit. The live checkout was never changed |
| Scope | Section I only: 300 multiple-choice items, 25 shared stimuli, 20 figures, in `exams/exam-1` to `exams/exam-5` |
| Not in scope | Correctness of any item, scoring out of 100, the 85 drill items, study guides |

## 1. Verdict

**The bank passes every local gate but is not yet clean for cross-exam diversity.**

- All gates are green at this commit, and the duplicate report is empty: no pair scores 0.50 or higher. The highest score in the whole bank is 0.178.
- Reading all 300 items in order found what the gates cannot see: 13 same-LO repeats, 14 converged mechanisms across LOs, 5 in-exam leaks and 4 cross-exam carries.
- Ten of these should be fixed before the councils: **R1, R2, R3, R4, R6, C1, C2, C3, L1, L2**. The rest need either a fix or a recorded disposition.
- Both `build/leaks.md` candidates are benign.
- The five key grids are balanced and unrelated to each other. Two LOs concentrate on key letter B across exams.
- There is no Section II at this commit, so nothing here covers free-response parts.

No finding in this report says an item is wrong. Every finding is about two or more items asking for the same decision, or one item giving away another.

## 2. Scope and method

**What exists at the commit.** Each `exams/exam-N` holds `items/q01.yaml` to `q60.yaml`, five stimulus files and four SVG figures. There is no `frq.yaml` and no manifest under any `exams/exam-*`. So the FRQ matrix asked for by review-brief P21 cannot be built, FRQ-to-MCQ leaks cannot be searched, and no `exam_hash` can be computed. Item hashes can, and are given in section 11.

**What I read.** All 300 items, exam by exam, in question order 1 to 60. For each item I read the resolved stimulus, every exhibit (log, table, terminal, policy, message), the figure alt text and SVG text, the stem, all four options, the key, the explanation, the Russian text line and the review note. I read the 25 shared stimuli in place with their first item.

Shared sets by slot:

| Exam | s01 | s02 | s03 | s04 | s05 | Items in sets |
|---|---|---|---|---|---|---|
| 1 | Q15 to Q17 | Q24 to Q26 | Q32 to Q34 | Q40 to Q43 | Q51 to Q53 | 16 |
| 2 | Q17 to Q19 | Q23 to Q26 | Q31 to Q33 | Q39 to Q41 | Q48 to Q50 | 16 |
| 3 | Q19 to Q21 | Q27 to Q29 | Q34 to Q36 | Q42 to Q45 | Q50 to Q52 | 16 |
| 4 | Q16 to Q18 | Q25 to Q27 | Q33 to Q36 | Q44 to Q46 | Q53 to Q55 | 16 |
| 5 | Q18 to Q20 | Q26 to Q28 | Q35 to Q38 | Q43 to Q45 | Q49 to Q51 | 16 |

**What I wrote down.** One decision phrase per item, in the form "evidence -> decision", written from the item itself and not from its fingerprint. The LO × exam table in section 10 is built from those 300 phrases. The phrases are my paraphrases, not authored text.

**Rules applied.** `docs/drafting/content-rules.md` 1.3 to 1.11, `docs/drafting/review-brief.md` P20 and P21, `docs/dupes.md`, and the acceptance list in issue #36.

**Kinds of finding.**

| Kind | Meaning |
|---|---|
| repeat | Two items on the same LO ask for the same decision once names and numbers are removed |
| converged mechanism | Items on different LOs turn on the same decision or the same trick |
| leak | One item in an exam gives away or narrows the answer to another item in the same exam |
| carry | The same, but across two exams. It matters for a student who sits more than one exam |
| adjacent | Related decisions that I judged different enough. Listed in the table only, for the councils to overrule if they disagree |

Item IDs name the slot: `exam-1-q04` is Exam 1, Question 4. "E1 q04" is the same item.

**What I did not open.** `audits/`, anything under `reviews/`, any other agent's output, any scratchpad discovery file, the course description or any text taken from it, any outside source. I made no GitHub writes.

## 3. Gates recomputed

All run inside the archive of the commit after `uv sync --locked`.

| Check | Result |
|---|---|
| `make check` | exit 0 |
| ruff | passed |
| pytest | 3770 passed, 23 skipped |
| `apcy validate` | ok for all five exams |
| `apcy verify` | ok: 68 script-verified, 232 conceptual (E1 19/41, E2 11/49, E3 10/50, E4 11/49, E5 17/43) |
| `apcy blueprint conform` and `--complete` on the five exam directories | ok |
| `apcy keys check` and `--complete` on the five exam directories | ok |
| `apcy registry check`, `lint safety`, `lint style`, `framework check`, `guard` | passed |
| `apcy council check` | ok, 0 ledgers |
| `apcy dupes` | 385 units (300 exam, 85 drill), 0 FRQ parts, 0 failing, 0 waived, 0 reported, 2 leak candidates |
| `apcy dupes --cross-bank` | 0 failing over 33,600 comparisons with 112 guide questions |

One warning, not a failure: `lint style` notes that in `exam-3-q48` the longest option (24 characters) is more than 1.8 times the shortest (10).

`registry/dupe-waivers.yaml` holds `waivers: []`.

Counts from my own script over the 300 items:

- 79 LOs, all used. No LO appears once. Uses per LO: 13 LOs twice, 22 three times, 15 four times, 26 five times, 3 six times. 29 LOs appear in all five exams.
- All 300 items are marked `original`. 19 items involve AI, all as output review.
- Judgment items per exam: 20, 20, 20, 21, 20.

## 4. Duplicate score band 0.50 to 0.70

**The band is empty.** `build/dupes.md` reports no pair at or above 0.50.

I lowered the report threshold to see how far below the band the bank sits:

| Threshold | Pairs | Highest |
|---|---|---|
| 0.50 (default) | 0 | |
| 0.15 | 1 | `exam-3-q15` / `exam-5-q30` at 0.178 |
| 0.05 | 27 | all at or below 0.178 |

The exam-to-exam pairs above 0.05 are almost all firewall rule tables: E3 q15 / E5 q30 (0.178), E2 q54 / E5 q30 (0.120), E1 q33 / E5 q30 (0.097). Three of those four items are in finding R8. The highest drill-to-exam pair is `drill-3-4-q02` / `exam-3-q15` at 0.136.

No option set equals another, and no fingerprint collision is reported. Section 8 explains why neither check could have fired on this bank.

## 5. `build/leaks.md` candidates

Both candidates are benign.

| ID | Candidate | Disposition |
|---|---|---|
| G1 | `exam-1-q16` key "Authority" appears in `exam-1-q56` option A | Benign. In q56 the word means purchasing authority and sits in a wrong option. It does not point to the persuasion principle q16 asks for |
| G2 | `exam-5-q60` explanation "between 08 00 and 18 00" matches text in `exam-5-q40` | Benign. Both items use a working-hours window. q60's own table prints the window, and knowing it gives no help with q40, which asks for the sign-in unusual in both time and origin |

## 6. Key grids

```
Exam 1  CDBCDDABDBDAADBADBBDBCADCDADCACABCCBCACCAADABABDABCDBBDCACBC
Exam 2  ACAACCBCDADABACBDDADCCBBCBBAADCADCBCABDCDABDBBDADDDCACCABBBD
Exam 3  DAACBDDCDADDABABCCCBCAADADCBACCBDCBBCADDBDCCACBCDBBDAABDBAAB
Exam 4  CABDCCCDCBBABBCABDCCBBADADBABDCBDAADBDBCBCAADDCACADDDBACDACA
Exam 5  DBCBBCDBBCADDACADBDCDDCBACDCAAACBDDCAADACBDABCDBCAABBAABCBCD
```

- **Balance.** Each exam has exactly 15 of each letter.
- **Runs.** Longest run of one letter: 2, 3, 3, 3, 3. No run of four.
- **Independence.** Any two grids differ in 44 to 50 of 60 positions (chance would give about 45). The longest stretch where two grids agree is 4 positions (Exams 2 and 3, Exams 3 and 4). Only position 31 has four exams on one letter (C).
- **Sets.** No shared set uses one letter throughout.
- **Length cue.** The key is the single longest option in 6, 2, 4, 4, 5 items per exam and the single shortest in 12, 13, 12, 14, 9. No pattern a student could use.

Two observations for the councils:

1. **Same LO, same letter.** LO 4.2.D is keyed B in four of its five items (`exam-1-q08`, `exam-2-q24`, `exam-3-q14`, `exam-4-q21`; `exam-5-q41` is C). LO 4.4.A is keyed B in four of six (`exam-1-q03`, `exam-2-q26`, `exam-3-q32`, `exam-4-q03`). This is only visible to a student who studies by topic across exams. Low weight, cheap to fix by reordering options.
2. **Middle option.** I checked, with a rough word-overlap measure, whether the key is the option that shares most wording with the other three. On the 120 items where options are long enough to compare, the key is the single most-overlapping option in 40 (33%, against 25% by chance) and ties for most-overlapping in 43 more. The ties are mostly two-by-two option sets, where every option overlaps two others equally. I do not treat this as a finding. It is a weak signal from a crude measure.

## 7. Findings

Confidence is my confidence that the councils would agree the items share a decision. Hashes are the first 12 characters of the item hash at this commit. Full hashes are in section 11.

### 7.1 Repeats (same LO, same decision)

**R1. LO 5.6.E, size against a limit with a decoy exactly at the limit. Confidence high.**
- `exam-1-q04` (`ce2843d74b65`) and `exam-5-q29` (`0f73cf32ac1b`). Both EK 5.6.E.3.
- E1 q04: URL limit "up to and including 512 bytes"; row R2 is exactly 512, row M4 at 528 is the key. E5 q29: cookie limit 1,024; row J7 is exactly 1,024, row Q8 at 1,030 is the key. Both ask which request to flag as a possible buffer overflow by length. E5 adds two more limits to check.
- Remedy: change one decision. For example, E5 q29 could ask what the alert does and does not establish, or E1 q04 could use evidence that is not a threshold comparison. At the least, drop the at-limit decoy from one of them.

**R2. LO 3.1.C, an untrained person can trigger a major loss, so the risk is high. Confidence high.**
- `exam-2-q10` (`38d57f2c41e3`) and `exam-4-q30` (`abb3f52d0376`). Both EK 3.1.C.4, both judgment items.
- Both stems contain the phrase "a major loss". E2: "A novice can change a message in transit". E4: "Untrained participant reproduced network overload on first try". Both option sets are the same grid: two "high" and two "low", with one wrong-asset reason and one "takes expert skill" reason. Both key "high, little skill, large harm".
- Remedy: make E4 q30 turn on one component. For example, the AI has the likelihood right and the impact wrong, giving a rating other than high.

**R3. LO 5.4.A, which key of the pair. Confidence high.**
- `exam-1-q36` (`8c852f18eab8`) and `exam-5-q07` (`27cf91f55c18`).
- E1 q36 asks which key encrypts a confidential note (recipient's public key). E5 q07's stem says "Ravi encrypts a price list with Eva's public key" and asks which key decrypts (Eva's private key). It is one fact asked from both ends, and E5's stem states E1's answer.
- `exam-4-q07` (`4a9265583e56`, LO 5.4.C) lands on the same "matching private key decrypts" step inside an OpenSSL file-name task.
- Remedy: move E5 q07 to another part of the LO, such as why no secret has to be shared first, or what a leaked private key exposes.

**R4. LO 5.2.B, which requirement belongs to which policy. Confidence medium-high.**
- `exam-2-q13` (`45b686b60413`) and `exam-3-q16` (`edd630aa4ff5`).
- They are complements. E2 q13 keys "how keys are generated and stored" for the cryptography policy, with "how soon flaws found in the web portal are fixed at each risk level" as option A. E3 q16 keys "set deadlines for repairing site flaws by risk level" for the web application policy, with key storage and key length as distractors. Each item's key is the other's distractor. The LO has only these two items.
- Remedy: give one of them a decision beyond sorting clauses, such as which policy has a gap given an incident.

**R5. LO 2.2.C, exposed confidential paper reached by visitors, so high. Confidence medium.**
- `exam-1-q40` (`2e1d3f404aec`, set s04) and `exam-4-q51` (`017857505e6e`).
- Same scenario skeleton. E1 goes from findings to a likelihood, impact and overall entry. E4 gives the entry "high: frequent exposure and serious harm" and asks which finding supports both parts.
- Remedy: change the physical exposure in one, or make one hinge on a control that lowers only one component.

**R6. LO 3.5.A, a NIDS reports and a NIPS blocks, tested three times. Confidence medium-high.**
- `exam-2-q11` (`90286dee3018`), `exam-3-q40` (`2f41380596d9`), `exam-5-q46` (`227e56569bd6`).
- E2 asks what an inline NIPS can do. E3 asks for the log row with a detect-only alert and no countermeasure. E5 shows a two-row log already labelled NIDS and NIPS and asks which did what.
- Remedy: change E5 q46, the third use. Ask about the consequence of detect-only placement, or about another part of the LO such as log sources or correlation.

**R7. LO 3.2.B, WPA3 is the strongest choice. Confidence low to medium.**
- `exam-1-q38` (`fc283b353f12`) and `exam-3-q50` (`e5be419a5f41`, set s05). Both EK 3.2.B.3.
- E3 q50 adds a second axis (beacons), so only half its decision repeats.
- Remedy: optional. E1 q38 could test a different hardening step.

**R8. LO 3.4.B, first match wins, with an earlier allow in front of a later deny. Confidence medium.**
- `exam-2-q54` (`42e721980451`) and `exam-5-q30` (`1a2b1798acc0`). `exam-3-q15` (`2b3dceb7017a`) shares the range-endpoint trick.
- Four of the LO's items are top-down rule tables. E1 q33 and E3 q15 ask different questions of the table. E2 q54 and E5 q30 both hinge on an earlier allow shadowing a later broad deny.
- Remedy: give E5 q30 a different hinge, such as the default action when no rule matches.

**R9. LO 3.4.C, the backup internet link is the unprotected boundary. Confidence medium.**
- `exam-2-q60` (`a9a7cd34ebe8`) and `exam-5-q12` (`a948fb685757`).
- E2 chooses firewall locations and the trap is forgetting the backup radio link. E5 finds the route with no firewall, and it runs through the backup link.
- Remedy: in one of them, make the missed boundary something other than a backup link.

**R10. LO 3.3.A, the screened subnet, three times. Confidence low to medium.**
- `exam-1-q19` (`bd48a34c04fb`), `exam-3-q13` (`2e95fe26480b`), `exam-4-q04` (`722a820b21a0`).
- E1 names the zone from a diagram, E3 finds it in a diagram, E4 picks the comparison that supports the label. E1 and E3 are a mirror pair.
- Remedy: optional. Move E3 q13 to another segmentation idea in the LO.

**R11. LO 4.2.D, the setting is "minimum 12". Confidence low.**
- `exam-3-q14` (`20f075dbad45`) and `exam-5-q41` (`d9465700027e`).
- Different evidence and different tasks. Only the number coincides. Changing the number in one removes it. See also the key-letter note in section 6.

**R12. LO 1.5.A, a qualified person reviews a partly wrong AI output. Confidence medium.**
- `exam-1-q39` (`e41428808394`), `exam-2-q31` (`8126704e0f38`, set s03), `exam-5-q18` (`baac57b6c883`, set s01).
- All three cells of the row follow one template: the AI output is mostly right with one gap, and the key is that a qualified human reviews and holds or tests it. E2 q31 and E5 q18 both use an unqualified reviewer as a distractor.
- Remedy: in one exam, make the AI output correct and key acceptance after review, or ask what the reviewer must check.

**R13. LO 3.5.C, choose the traffic sample fit to be the anomaly baseline. Confidence low to medium.**
- `exam-1-q45` (`2ce8a3c4b882`) and `exam-5-q28` (`ce49e8c5c743`, set s02). Both EK 3.5.C.2.
- E1's test is clean and representative. E5's test is steady and single-service. Same choice, different criterion.
- Remedy: optional. E5 q28 could ask what goes wrong if the wrong sample is used.

### 7.2 Converged mechanisms (different LOs, same decision or trick)

**C1. `ls -l` line plus a group roster: which account, through which class, can write. Confidence high.**
- `exam-3-q20` (`71b1702114bd`, LO 5.1.A, set s01) and `exam-5-q45` (`90e8231c0aa8`, LO 5.2.D, set s04).
- E3: "which account and access class could explain the unauthorized edit". E5: "which approval cites the permissions that actually authorize the write". Both resolve by reading the group write bit and checking group membership. Both sit in mixed stimuli built the same way. `exam-1-q07` and `exam-3-q19` (both LO 5.2.D) also read the group triad, and E3 q19's options print the triad that q20 needs.
- The review note on `exam-5-q06` shows the author knew of E3 q20.
- Remedy: move E3 q20 to the consequence of the over-broad bit (LO 5.1.A is about harm), leaving the permission reading to 5.2.D.

**C2. A subnet confines the trouble, but peers in the same subnet are still exposed. Confidence high.**
- `exam-3-q33` (`5e13567521ba`, LO 3.3.B) and `exam-5-q03` (`1e33da8e0135`, LO 3.3.A).
- Both are about a compromised tablet and local traffic. Both key "other subnets protected, same-subnet devices still affected".
- Remedy: change one to a different limit of segmentation, such as a permitted path between subnets.

**C3. Find the sign-in outside normal hours or normal origin. Confidence medium-high.**
- `exam-2-q25` (`c36d8315044d`, LO 4.4.D, set s02), `exam-5-q40` (`218e0fc419bf`, LO 4.4.A), `exam-1-q30` (`8563512026df`, LO 1.2.A).
- E2: stated hours 07 to 18, pick the success at 23:09. E5: four accepted sign-ins, pick the one unusual in time and origin. E1: pick the attempts from the unrecognised device.
- Remedy: move E5 q40 to another indicator in its LO, such as unapproved access to sensitive data.

**C4. Services table where two services share a port number on different transport protocols. Confidence medium.**
- `exam-1-q34` (`a035f1f57e48`, LO 3.4.D, set s03) and `exam-5-q50` (`d03b2c72b0c7`, LO 4.3.D, set s05).
- In both, the runner-up option is the right port on the wrong protocol.
- Remedy: remove the same-port twin from one table.

**C5. Trace the routes to find the one that passes no firewall. Confidence medium.**
- `exam-1-q32` (`2c95c8a0809d`, LO 3.1.B, set s03) and `exam-5-q12` (`a948fb685757`, LO 3.4.C).

**C6. The AI's judgement is always wrong. Confidence high as a pattern.**
- Where an item shows an AI or tool giving a judgement, the keyed answer rejects or corrects it in 12 of 13 cases: `exam-1-q21`, `exam-1-q39`, `exam-1-q59`, `exam-2-q31`, `exam-2-q33`, `exam-3-q43`, `exam-3-q45`, `exam-4-q01`, `exam-4-q30`, `exam-5-q18`, `exam-5-q27`, `exam-5-q32`. The one exception is `exam-4-q16`.
- A narrower trick repeats inside this: "the AI or scanner says low risk, and it is not". `exam-1-q21` (`36c8fe3452f8`, LO 4.1.D), `exam-2-q33` (`68f9c10e65f3`, LO 3.1.B), `exam-4-q30` (`abb3f52d0376`, LO 3.1.C), and `exam-3-q52` (`a9b9bd1653a0`, LO 3.1.C, scanner).
- A student learns to pick whichever option disagrees with the AI.
- Remedy: in two or three of these items, make the AI output right and key "accept" or "confirm, then act".

**C7. Rate the risk. Confidence medium as a pattern.**
- Six LOs ask for a risk rating: 2.1.D, 2.2.C, 3.1.C, 4.1.D, 4.2.B, 5.1.C. They hold 29 items, and LOs 3.1.C and 5.1.C are rate-the-risk in all five exams.
- Rating-plus-reason option sets recur. I confirmed the shared grid word for word in R2. My reading notes record the same shape in `exam-1-q31`, `exam-1-q21`, `exam-2-q40`, `exam-4-q09`, `exam-1-q40` and `exam-2-q49`.
- "Apply the stated threshold rule" recurs in `exam-1-q57`, `exam-2-q34`, `exam-2-q49`, `exam-3-q05`, `exam-4-q23`.
- The framework asks for this in six places, so some likeness is forced. The remedy is variety in what is asked: which component changes, what evidence is missing, which control moves which component.

**C8. Two messages, name the pressure tactic of each. Confidence medium-high.**
- `exam-3-q11` (`750c7fa34306`, LO 1.1.A) and `exam-5-q38` (`e45b66fc0cf2`, LO 2.1.A, set s03).
- Both use a two-by-two option set and both include urgency.
- Uncertainty for the councils, outside my scope: E3 q11 keys a threatened complaint as intimidation, while E5 q38 keys "lose permit after Friday" as urgency. The two items should be checked against each other for a consistent line between the two terms.

**C9. A burst of failures on one account means online guessing.** `exam-2-q23` (`e55c033e6c45`, LO 1.2.A, set s02) and `exam-3-q25` (`bac680dbdc04`, LO 4.4.D). Confidence medium.

**C10. Find the detail that shows the motive.** `exam-4-q27` (`20a0f0397221`, LO 2.1.B, set s02) and `exam-5-q34` (`425cc244eeba`, LO 1.3.A). Both give the conclusion and ask for the supporting detail among other motive cues. Confidence medium.

**C11. False alarms dull the response to a real one.** `exam-1-q02` (`bf2e93e75866`, LO 3.5.D) and `exam-2-q37` (`6032a1997018`, LO 2.4.B). Confidence medium. See also carry X1.

**C12. The AI sorts events so analysts see the likely threats.** `exam-2-q56` (`59e8be6e7686`, LO 3.5.B) and `exam-3-q42` (`42871cbb0a03`, LO 1.5.B, set s04). Confidence medium.

**C13. Smaller overlaps.** Confidence low.
- Two different kinds of proof: `exam-5-q36` (LO 1.2.C) with `exam-2-q30` and `exam-1-q37` (LO 4.2.C).
- Offline guessing is neither limited by lockout nor seen in the sign-in log: `exam-1-q28` (LO 4.2.B) and `exam-5-q32` (LO 4.4.D).

**C14. MAC flooding, four times across three LOs.** Confidence medium.
- `exam-1-q22` (`6bca9e045134`, LO 3.1.A) and `exam-2-q16` (`a0304ff1ff9a`, LO 3.5.E) both resolve on "one port, very many source addresses". `exam-4-q32` (LO 3.3.B) and `exam-5-q39` (LO 3.1.A) use the same attack for a control and a consequence.
- Remedy: change the attack in E2 q16 or E1 q22.

**Recurring devices.** Each is small alone. Together they make the exams feel alike.

| ID | Device | Items |
|---|---|---|
| D1 | Options are unlabelled and the student must apply "the usual ranking" | `exam-1-q12` (speed), `exam-3-q56` (cost) |
| D2 | Signature-based detection is the faster one | `exam-1-q12`, `exam-3-q07`, `exam-4-q06` |
| D3 | The most critical asset gets the most monitoring | `exam-2-q47`, `exam-3-q47`, `exam-4-q12` |
| D4 | Add up prices against a budget | `exam-1-q14`, `exam-3-q21`, `exam-3-q56`, `exam-4-q10`, `exam-4-q11`, `exam-4-q34`, `exam-4-q60` |
| D5 | Compare two digest columns character by character | `exam-1-q60`, `exam-2-q46`, `exam-3-q32`, `exam-3-q37` |
| D6 | A decoy file that nobody should open | `exam-2-q45`, `exam-4-q05`, `exam-5-q59` |

Exam 4 carries four of the seven budget items.

### 7.3 Leaks inside one exam

**L1. Exam 1, set s02: Q24 helps Q25. Confidence medium.**
- `exam-1-q24` (`ba8653148f60`) and `exam-1-q25` (`e07425e298a5`). Content rule 1.9.
- Q24's stem and every option tie "jammed" to a zone where devices failed, and two options add "a frequency scan for noise". Q25 then asks what happens while "a test emitter will flood the zone's wireless frequencies". A student who has just done Q24 is handed the link from flooding the frequencies to devices failing to connect.
- Uncertainty: Q25 never uses the word jamming, and its wrong options are other wireless attacks, so a student still has to make the link. I rate this a real but partial give-away.
- Remedy: reword Q24's options so they do not state the failure pattern as the sign of jamming, or make Q25's wrong options other kinds of availability loss.

**L2. Exam 3: Q2 can be solved by elimination from other items. Confidence medium.**
- `exam-3-q02` (`5a9bce93f99a`) from `exam-3-q59` (`fc32af18d5fe`), `exam-3-q32`, `exam-3-q37`, `exam-3-q38`.
- Q2 asks for the pair of asymmetric families, with options RSA + ECC, AES + ECC, RSA + SHA-256, AES + SHA-256. Q59's key says AES "encrypts the file with a symmetric key", which removes two options. Q32, Q37 and Q38 call SHA-256 a digest, which removes the third.
- Remedy: change Q2's distractors so that no other item in Exam 3 classifies them, or move the AES item to another exam.

**L3. Exam 2: Q46 points at Q21's key. Confidence low to medium.**
- `exam-2-q46` (`a063f0330b1d`) and `exam-2-q21` (`2020f24bb24a`).
- Q21 asks which hash should replace MD5 for "release records" (key: SHA-256). Q46's table is titled "SHA-256 comparison for a release package".
- Remedy: drop the algorithm name or the word "release" from Q46's caption.

**L4. Exam 4, set s01: Q17's stem confirms Q16. Confidence low.**
- `exam-4-q17` (`4840e61d3922`) and `exam-4-q16` (`4d3014bafc6c`).
- Q16 asks what the AI flag of script tags supports (possible cross-site scripting). Q17 opens "Investigators found harmful code stored in notice 8, revision 2".
- Remedy: none needed if the councils accept it. Otherwise soften Q17's opening to "a stored submission".

**L5. Minor.** Confidence low.
- `exam-2-q35`'s stem treats the public key as the file to hand over, which is weak help for `exam-2-q43` (new pair, distribute the new public key).
- `exam-3-q19`'s options print the group triad that `exam-3-q20` needs. This is set interdependence, not a naming leak.

### 7.4 Carries across exams

These break no in-exam rule. They matter because the product is a set of five exams a student sits in turn.

| ID | From | To | What carries |
|---|---|---|---|
| X1 | `exam-5-q14` stem: "showing alert fatigue, dismissing alerts without checking them" | `exam-1-q02` key: "may dismiss the real warning without checking it" | The key, nearly word for word |
| X2 | Exam 1 set s01 (callback memo about a copied voice) | `exam-3-q08` (AI voice imitation) | The idea |
| X3 | `exam-2-q15` stem, which says what a turnstile does | `exam-3-q36` key (turnstile) | The definition |
| X4 | `exam-5-q07` stem | `exam-1-q36` key | See R3 |

X1 is worth fixing in the E5 stem. It costs one clause.

### 7.5 Stimulus tricks reused across exams (review-brief P21)

- Exam 3 set s01 and Exam 5 set s04: a file listing with a group roster (finding C1).
- Exam 1 set s03 and Exam 5 set s05: a rule table beside a services table, with a same-port twin (finding C4).
- Exam 2 set s02 and the stand-alone `exam-5-q40`: sign-ins against stated working hours (finding C3).

I found no other set whose trick repeats.

## 8. Systematic causes

These explain why green gates and repeated decisions coexist. Each could become a follow-up issue. I have filed nothing.

1. **The similarity gate measures wording, not decisions.** `apcy dupes` uses word 5-gram overlap. Each exam has its own names and settings, so a repeated decision is always a paraphrase. The bank's highest score is 0.178, far below the 0.50 report line. The 0.50 to 0.70 band will stay empty however many decisions repeat.
2. **The fingerprint check cannot fire.** It needs three of four fingerprint fields equal within one LO. All 300 `concept` strings are distinct, and the blueprint already limits same-LO items to one shared field among the other three. Of 474 same-LO pairs, 199 share no field and 275 share one. Nothing compares fingerprints across LOs.
3. **Rule 1.4 is met by reversing direction.** Changing forward to inverse satisfies "differ in two of three fields" and yields mirror pairs on one fact: R3, R4, R5, R10, and the adjacent pairs in LOs 1.2.B, 3.2.A, 5.4.B and 5.4.C.
4. **The framework has parallel and narrow knowledge points.** Parallel: 3.3.A.2 and 3.3.B.2; 1.2.A.2, 4.4.A.6 and 4.4.D.2; 2.4.B.2 and 3.5.D.3; six rate-the-risk LOs. Narrow, single-fact points used in several exams: 5.6.E.3, 3.2.B.3, 5.4.A.4, 3.5.A.2 and 3.5.A.3. Drafting was organised by topic cluster, so nobody compared across clusters.
5. **The leak search looks only for key text.** It matches key and explanation wording against other items. It cannot see a leak by elimination (L2) or a set neighbour that teaches the concept (L1).
6. **Nothing checks which way AI outputs resolve.** C6 would be caught by a count of accept versus reject keys over AI-review items.
7. **No Section II yet.** When `frq.yaml` and manifests land, the FRQ matrix, FRQ-to-MCQ leak search and `exam_hash` checks must be run then.

## 9. Uncertainty

- **Repeat versus mirror.** Content rule 1.3 says two items on one LO must ask different decisions. I counted forward and inverse forms of one fact as a repeat. If the councils read the rule more loosely, R3, R4, R5 and R10 become adjacent.
- **Decision phrases are mine.** A different reader might phrase a decision so that two items look further apart or closer.
- **I did not check correctness.** Where a finding depends on a key, I took the key as given.
- **"Adjacent" calls are judgement.** About 30 pairs in section 10 are marked adjacent. I looked at each and judged the decisions different. They are listed so the councils can disagree.
- **Confidence labels are not measurements.** High means I expect agreement from any careful reader; low means reasonable readers could differ.
- **Drill items.** The 85 drill items were inside the `apcy dupes` run but I did not read them. Repeats between drills and exams are not covered.
- **C8.** The line between urgency and intimidation in E3 q11 and E5 q38 may be a correctness matter. I flag it and leave it.

## 10. LO × exam decision table

One row per LO, 79 rows. Each cell lists the item, then in brackets the EK suffixes, skill, fingerprint (task shape / evidence kind / direction) and set, then my decision phrase. "absent" means the LO is not tested in that exam. The last column is the row verdict and points to section 7.

| LO | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 | Verdict |
|---|---|---|---|---|---|---|
| `1.1.A` | absent | **q14** [1; 1.A; infer/message-body/forward] impostor message asking for home number and address -> what action is sought (elicitation of private information) | **q11** [2; 1.A; compare/scenario-fact/forward] two callers: one-minute deadline vs threatened complaint -> compare tactics (urgency vs intimidation) | absent | absent | ok in row. **converged C8**: E3 q11 ↔ E5 q38 (LO 2.1.A) |
| `1.1.B` | **q15** [2; 1.B; explain/message-body/forward; set s01] set s01 callback memo, threat about pay -> explain fear as the driver of compliance | absent | absent | **q56** [3; 1.B; predict/scenario-fact/consequence] caller says link expires in seconds -> how the countdown raises compliance (no time to evaluate) | absent | adjacent: both explain why a pressure cue raises compliance (fear vs countdown); different cue, same template |
| `1.1.C` | absent | absent | **q27** [2; 1.C; predict/message-body/consequence; set s02] set s02 teacher shared current sign-in code with outsider who knew the password -> risk added (outsider completes pending login) | absent | **q35** [3; 1.B; trace/message-body/forward; set s03] set s03 driver typed credentials into a look-alike page -> direct loss (submitted sign-in details) | ok |
| `1.2.A` | **q30** [2; 1.A; locate/log-line/inverse] four failed sign-ins, typical times, two recognised devices -> locate the two attempts from the unrecognised device | **q23** [1,2; 1.A; compare/event-sequence/inverse; set s02] set s02 per-interval failure counts vs normal max 3 -> account showing rapid online guessing (17 failures) | absent | absent | absent | ok in row. **converged C3**: E1 q30 ↔ E2 q25 / E5 q40. **converged C9**: E2 q23 ↔ E3 q25 |
| `1.2.B` | absent | **q03** [1; 1.B; explain/scenario-fact/forward] random digits replaced by graduation year -> explain why predictable (personally significant number tried first) | absent | **q08** [2; 1.B; infer/scenario-fact/inverse] first guesses contain a user's pet nicknames -> research source of the guess list (social-media personal details) | absent | adjacent (mirror): personal detail makes a guess likely (E2 forward, E4 inverse) |
| `1.2.C` | **q05** [1; 2.B; choose/scenario-fact/remedy] reused short password -> choose password-manager setup (new long random phrase per service) | absent | **q28** [3; 2.C; evaluate/policy-clause/consequence; set s02] set s02 policy trial: MFA added for new logins, existing sessions stay open -> what changes for the outsider (new login blocked, old session remains) | absent | **q36** [2,3; 2.B; compare/policy-clause/remedy; set s03] set s03 enrollment policy (resist profile guesses; two different kinds of proof) -> enrollment choice | ok in row. converged C13 (low): E5 q36 ↔ E2 q30 / E1 q37 (two different kinds of proof) |
| `1.3.A` | absent | absent | **q60** [1; 1.A; classify/scenario-fact/forward] adversary writes new tool for a known weakness -> skill category (high-skilled: develops own tools) | absent | **q34** [2; 1.A; locate/scenario-fact/inverse] conclusion 'revenge' given -> detail that supports it (dismissed worker's threat) vs belief/recognition/politics cues | ok in row. **converged C10**: E5 q34 ↔ E4 q27 (LO 2.1.B) |
| `1.3.B` | **q25** [2; 1.A; predict/log-line/consequence; set s02] set s02 row 9 test emitter floods frequencies -> predict effect (devices cannot reach AP; availability loss) | absent | absent | **q44** [3; 1.A; classify/message-body/forward; set s04] set s04 person mapping where beacons are heard -> classify (war driving) | absent | ok in row. **leak L1** target: E1 q25 |
| `1.3.C` | absent | **q51** [3; 2.C; trace/diagram-element/consequence] two-route figure (direct vs VPN), site has no encryption -> who can read the request on the VPN route (VPN operator only) | absent | **q45** [1,2; 2.B; choose/policy-clause/remedy; set s04] set s04 travel policy: posted open network name, stronger different signal; public timetable now, confidential list later -> plan | absent | ok |
| `1.4.A` | absent | **q05** [2; 1.A; predict/scenario-fact/consequence] staff rely on awkward translation to spot phishing; adversary uses generative AI -> effect on that check (fluent text harder to recognise) | **q08** [1; 1.B; explain/scenario-fact/forward] receptionist trusts director's voice; adversary has recordings -> how AI is used (voice imitation) | **q26** [4; 1.A; infer/message-body/forward; set s02] set s02 planted pages captured in training snapshot; offline model repeats falsehood -> weakness (false claims learned from training data) | absent | ok in row. carry X2: E1 set s01 text gives E3 q08's idea |
| `1.4.B` | **q17** [1; 2.A; apply-rule/policy-clause/remedy; set s01] set s01, callback rule with pre-arranged phrase -> choose the check that meets the rule (speaker supplies phrase unprompted) | absent | absent | **q25** [4; 2.B; choose/message-body/remedy; set s02] set s02 AI summary disputed; signed schedule, observer record, chat copies, news feed -> pair of independent checks | **q53** [3; 2.A; explain/scenario-fact/remedy] instructor uses fictional details in a chatbot prompt -> how that protects privacy (keeps real data out of training data) | ok |
| `1.5.A` | **q39** [1; 2.C; evaluate/config-setting/remedy] AI permission proposal table vs role needs -> response: keep prerequisite permission for both roles, approve the rest (human reviews AI least-privilege change) | **q31** [3; 3.C; predict/message-body/consequence; set s03] set s03 AI-proposed single alert rule (fault AND class) -> review plan (qualified engineer tests the two missed cases) | absent | absent | **q18** [2; 2.C; compare/message-body/forward; set s01] set s01 AI code change hides street but leaves phone -> review outcome (qualified programmer holds change for the remaining exposure) | **repeat R12**: all three cells = qualified human reviews a partly wrong AI output |
| `1.5.B` | absent | absent | **q42** [2,4; 3.A; explain/message-body/forward; set s04] set s04 AI marks events likely hostile/harmless in seconds -> how that helps analysts (fast sorting by likely threat) | **q01** [3; 3.C; evaluate/alert-detail/consequence] export log: AI flags at +1 min, analyst pauses at +5; AI proposes auto-pause with no alert -> effect (post-detection wait ends, staff lose alert) | **q22** [1; 3.A; infer/scenario-fact/inverse] suspected overload of analysts -> observation supporting it (most records unread despite full shifts) | ok in row. **converged C12**: E3 q42 ↔ E2 q56 (LO 3.5.B). E4 q01 in C6 |
| `2.1.A` | **q16** [3; 1.A; classify/message-body/forward; set s01] set s01, supervisor claim -> classify persuasion principle (authority) | absent | **q29** [2; 1.A; infer/message-body/inverse; set s02] set s02 call review -> observation that shows pretexting (invented ticket) | absent | **q38** [6,8; 1.A; compare/message-body/consequence; set s03] set s03 two notices (three places left; lose permit after Friday) -> compare pressures (scarcity vs urgency) | ok in row. **converged C8**: E5 q38 ↔ E3 q11. Gate leak candidate G1 (E1 q16): benign |
| `2.1.B` | absent | **q17** [3; 1.A; infer/message-body/forward; set s01] set s01 bulletin: editor sold recording -> why an insider threat (misuse of granted access) | absent | **q27** [2; 1.A; locate/message-body/inverse; set s02] set s02 incident findings -> which finding supports 'hacktivist' by motive (stated cause) | **q10** [5; 1.A; compare/scenario-fact/forward] two crews in different countries steal and resell designs -> threat actor type (transnational criminal organisation) | ok in row. **converged C10**: E4 q27 ↔ E5 q34 (LO 1.3.A) |
| `2.1.C` | absent | **q28** [2,3; 1.B; trace/log-line/forward] portal log for one outsider -> sequence showing reconnaissance then initial access (directory view, then session opened) | **q46** [4,5; 1.B; compare/event-sequence/forward] intruder log: remote control resumes after restart; session to another host gains write -> name phases (persistence, lateral movement) | absent | **q56** [6,7; 1.B; infer/log-line/consequence] recorder log: file sent and received, then local history edited -> what the sequence indicates (objective achieved, then tracks covered) | ok: same task (name phases from a log) but disjoint phase pairs in each exam |
| `2.1.D` | **q57** [3,7; 1.D; document/table-row/forward] risk register with findings and overall rating, thresholds given -> supply missing likelihood and severity (low/high) | **q07** [4; 1.C; compare/scenario-fact/forward] two equally motivated groups, differing experience -> who is likelier to succeed (skill fit, not headcount) | absent | **q24** [1,2; 1.A; classify/scenario-fact/inverse] false departures posted under ferry's name; analyst says reputation harmed -> observation that shows that harm (passenger trust lost) | **q33** [5,6; 1.D; translate/table-row/consequence] outage estimate table -> entry with frequency and total annual loss (3 x $800; replacement value is a decoy) | ok in row. family C7 (E1 q57 threshold rule) |
| `2.1.E` | absent | **q42** [4,5; 2.C; evaluate/scenario-fact/consequence] risk record moderate->low after lockout+MFA, same files exposed, owners tolerate low -> describe (likelihood fell, impact same, residual risk accepted) | absent | **q60** [2,6; 2.C; compare/scenario-fact/remedy] optional upload feature expected to lose $6,000; four costed plans; must keep online reservations -> cost-effective avoidance | absent | ok |
| `2.1.F` | absent | absent | **q18** [3; 3.A; explain/scenario-fact/forward] alert on score edit, then restore -> classify control functions (detective vs corrective) | **q35** [2,3; 2.A; classify/config-setting/forward; set s03] set s03 row 9 given as detective -> its type and how it works (technical: software compares sign-in time with schedule) | absent | ok |
| `2.1.G` | **q43** [1,3; 2.C; predict/policy-clause/consequence; set s04] set s04 digital-copy policy, intruder using a live session -> what the intruder can still do (search + one approved scan; per-deed/per-session approval layer survives) | absent | **q24** [2; 2.B; choose/scenario-fact/remedy] two exposures (idle screens during tours; mis-sent attachments) -> control pair that covers both without blocking required work | absent | absent | ok |
| `2.2.A` | **q18** [5; 1.A; classify/scenario-fact/forward] stranger copies numbers from discarded sheet -> classify physical attack (dumpster diving) | absent | **q35** [2,3; 1.A; compare/log-line/forward; set s03] set s03 interviews: one holder held the door after a false claim, other unaware -> classify (piggybacking vs tailgating) | **q31** [4; 1.A; locate/diagram-element/inverse] overhead plan with screen viewing angle and opaque divider -> position from which shoulder surfing was possible | **q01** [6; 1.A; infer/event-sequence/forward] badge log: same card number granted at two sites 3 s apart, 20 min travel -> attack (cloned card) | ok |
| `2.2.B` | **q49** [3; 1.B; trace/diagram-element/consequence] power-feed diagram, outlet strip unplugged -> which two services go down (trace the branch) | **q19** [4,5; 1.B; explain/message-body/consequence; set s01] set s01 unsupervised guests, sheets left, keylogger found -> what could be exposed (copied contacts + typing after attachment) | absent | **q33** [1,3; 1.C; prioritize/table-row/forward; set s03] set s03 overnight review rows 1-7 -> threat with greatest risk to sessions (frequent, long ice-storm outage vs rare breaker/transformer) | absent | ok |
| `2.2.C` | **q40** [1,2; 1.D; document/message-body/forward; set s04] set s04 inspection excerpt -> likelihood/impact/overall entry for disclosure (high/severe/high; paper bypasses login) | **q34** [4; 1.D; apply-rule/scenario-fact/forward] rule: likelihood from unsupervised access, impact from cost/sensitivity; cards in escorted area -> entry (unlikely, little harm) | **q55** [1,3; 1.C; evaluate/diagram-element/consequence] access-path figure from a public display with two remaining checks -> how far damage from local edits spreads (to public schedule via practice board) | **q51** [2; 1.D; justify/scenario-fact/inverse] register entry 'high: frequent exposure and serious harm' -> finding that supports both components | **q47** [3; 1.D; compare/table-row/forward] two cheap devices, one can change routing in another system -> pair of ratings (moderate vs low; indirect reach) | **repeat R5**: E1 q40 ↔ E4 q51. adjacent: E3 q55 / E5 q47 (indirect reach). family C7 (E2 q34) |
| `2.3.A` | absent | **q53** [2; 2.A; classify/scenario-fact/forward] printed estimates locked away when leaving desk -> classify (clean desk policy) | **q30** [1; 2.A; locate/scenario-fact/inverse] training lesson on not badging others in -> which past finding it addresses (worker swiped a parent in) | absent | absent | ok |
| `2.3.B` | **q41** [3,4; 2.B; choose/policy-clause/remedy; set s04] set s04 equipment proposal -> control combination (logging/denying badge reader + locked cabinet vs alarm, permissive reader, shared code) | **q15** [2,5; 2.B; prioritize/diagram-element/remedy] site figure with one fence gap, two routes, one door; gate vs turnstile -> placement plan (gate at boundary gap, turnstile at the door) | **q36** [5; 2.A; explain/log-line/remedy; set s03] set s03 two people per scan at both doors -> safeguard that prevents it (turnstile re-locking per person) | **q34** [7,8; 2.B; compare/table-row/remedy; set s03] set s03 loads, tolerances, backup quotes, budget -> standby power plan (UPS for computer + dome generator) | **q25** [1,6; 2.B; evaluate/scenario-fact/remedy] visitors plug in USB drives and carry laptops off -> safeguard pair (disable USB ports + cable locks) | ok in row. carry X3: E2 q15 stem defines the turnstile that E3 q36 keys |
| `2.4.A` | **q42** [2; 3.A; explain/message-body/inverse; set s04] set s04 delivery report -> explain detection (guard saw and intervened in real time vs sensor/recording/entry log) | absent | **q10** [3; 3.A; infer/scenario-fact/inverse] motion sensor for closed wing -> what it alone can report (movement only, not identity or objects) | **q50** [1; 3.A; locate/diagram-element/forward] camera feed diagram (live monitor vs recorder) -> area where an incident was both seen live and replayable | **q02** [4; 3.A; classify/scenario-fact/forward] baker sees stranger without pass and phones security -> detection method (employee observation) | ok |
| `2.4.B` | **q23** [1; 3.B; choose/diagram-element/remedy] four camera panels (door dots, mount height, platform) + 2.3 m reach -> pick placement covering both doors and out of reach | **q37** [2; 3.C; evaluate/diagram-element/consequence] detector field widened over a busy hallway (80 crossings/h) -> effect (routine alerts dull the guard's response) | absent | **q36** [4; 3.B; apply-rule/table-row/remedy; set s03] set s03 row 10 guard requirements -> assignment (one stationed in lobby, one in-person patrol on private random schedule) | **q16** [3,4; 3.B; locate/diagram-element/forward] site figure with two approaches meeting at a vestibule -> post for one stationary guard (inner vestibule door) | adjacent: E4 q36 / E5 q16 (where to station a guard). **converged C11**: E2 q37 ↔ E1 q02 |
| `2.4.C` | **q35** [3; 3.D; compare/log-line/forward] badge/door log with open= seconds, per-door normal ranges -> row whose dwell exceeds its door's range (tailgating indicator) | **q06** [2; 3.D; infer/alert-detail/forward] badge/camera/motion log, escort rule -> what footage establishes (visitor entered alone after staff left; camera corroborates motion alert) | **q34** [1; 3.D; trace/event-sequence/forward; set s03] set s03 door + camera log with two coat descriptions -> reconstruct one visitor's route entry to exit | absent | **q08** [2; 3.D; apply-rule/log-line/inverse] camera log rows (zone, enter/leave, time) and a motion alert time -> clip that is an east-zone entry within +/-5 s | adjacent: E2 q06 / E5 q08 (camera record corroborates a motion alert) |
| `3.1.A` | **q22** [2; 1.A; infer/scenario-fact/forward] switch out of address space, one port many source MACs -> classify MAC flooding | **q02** [3; 1.A; classify/log-line/forward] audit/browser log with unauthorised name record -> classify DNS poisoning | **q26** [4; 1.A; infer/log-line/inverse] netwatch log: broadcast ICMP naming victim as sender, replies flood victim -> traffic pattern supporting smurf conclusion | **q58** [1; 1.A; explain/diagram-element/forward] gateway ARP entry maps tablet IP to another device's MAC -> why the untrusted device receives the frame | **q39** [2; 1.C; predict/scenario-fact/consequence] MAC flooding puts switch in broadcast mode; unencrypted exchange -> what a capturing third host sees (addresses + data in transit, not data at rest) | **converged C14**: MAC flooding in E1 q22 and E5 q39 here, plus E2 q16 (3.5.E) and E4 q32 (3.3.B) |
| `3.1.B` | **q32** [1; 1.B; trace/table-row/consequence; set s03] set s03 route table (firewall at entrance/catalog link) -> route with no firewall at either end explains unfiltered flood | **q33** [3; 1.C; evaluate/message-body/consequence; set s03] set s03 AI says low risk since switch is locked; live jack in visitor area -> assess likelihood and impact (plausible access; outage could halt checkouts) | **q31** [6; 1.B; explain/diagram-element/forward] network figure with unapproved access point on staff LAN and inner firewall -> explain why office files were read but student files were not (rogue AP bypasses perimeter only) | **q46** [7; 1.B; trace/message-body/forward; set s04] set s04 wireless encryption failed; one message had own encryption -> what a listener could read (the one relying on link encryption) | **q26** [2; 1.B; predict/event-sequence/consequence; set s02] set s02 link-change log -> device reachable from the compromised tablet just before isolation (same LAN at that time) | ok in row. **converged C5**: E1 q32 ↔ E5 q12 (LO 3.4.C). E2 q33 in C6 |
| `3.1.C` | **q31** [3,6; 1.D; document/scenario-fact/forward] flaw: one-second delay, rare expertise, no data -> risk-register entry (low: unlikely and minor) | **q10** [1,4; 1.D; evaluate/table-row/forward] network review table (in use vs proposed), novice can alter, kiln acts -> integrity risk entry (high; use current row only) | **q52** [2,5; 1.D; justify/table-row/inverse; set s05] set s05 scanner finding rated low; analyst records high likelihood, moderate risk -> note justifying both (easy to see model numbers; aids research; no control) | **q30** [4; 1.D; document/log-line/consequence] drill log: untrained user reproduced overload, clearance deadline missed; AI says low risk -> corrected entry (high: easy to trigger, cancels a sailing) | **q09** [1,3; 1.C; compare/diagram-element/consequence] two layouts (blocked vs open path to tool control), entry equally hard -> how proposal changes likelihood and harm (likelihood same, harm grows) | **repeat R2**: E2 q10 ↔ E4 q30. family C7 (all five cells are rate-the-risk). E4 q30, E3 q52 in C6 |
| `3.2.A` | absent | **q32** [2; 2.D; apply-rule/policy-clause/remedy; set s03] set s03 replacement-switch instruction, east active/west spare -> installation record (port security on active, spare disabled) | **q48** [3; 2.A; classify/scenario-fact/forward] document listing remote-connect roles, MFA, no split tunnelling -> which policy (VPN policy) | **q49** [4; 2.A; locate/scenario-fact/inverse] four requirements across router/switch/wireless/VPN policies -> which belongs in the wireless policy (AES key length at access points) | **q24** [1; 2.A; explain/policy-clause/forward] router standard excerpt -> why local accounts are prohibited (no bypass of central authentication) | adjacent (mirror): E3 q48 (requirements -> policy) / E4 q49 (policy -> requirement) |
| `3.2.B` | **q38** [3; 2.D; apply-rule/scenario-fact/remedy] AP on WEP, supports WEP/WPA/WPS/WPA3, procedure says strongest -> change to WPA3 | **q27** [2; 2.D; choose/diagram-element/remedy] coverage figure: east/west x reduced/full power, positions P and Q -> AP adjustment (east, reduced) | **q50** [1,3; 2.D; compare/config-setting/forward; set s05] set s05 replacement profile table (beacons x protection) -> profile hardest to discover with strongest protection (no beacons + WPA3) | absent | absent | **repeat R7** (low): E1 q38 ↔ E3 q50 (WPA3 is the strongest) |
| `3.3.A` | **q19** [1; 2.A; classify/diagram-element/forward] two-zone diagram with public services in X -> identify X as screened subnet/DMZ | **q08** [3; 2.A; choose/scenario-fact/forward] two networks on the same physical switches -> name it (VLAN) | **q13** [1; 2.A; locate/diagram-element/inverse] segment diagram with hidden roles and path notes -> locate the screened subnet (between firewalls, internet-reachable) | **q04** [1,2; 2.A; compare/scenario-fact/inverse] public site subnet labelled screened subnet -> comparison supporting the label (less protected than internal; separation limits spread) | **q03** [2; 2.A; explain/diagram-element/consequence] before/after subnetting figure, tablet compromised -> how the design limits scope (breach confined to the tablet subnet; peers in it still exposed) | **repeat R10** (low): screened subnet in E1 q19, E3 q13, E4 q04. **converged C2**: E5 q03 ↔ E3 q33 |
| `3.3.B` | **q47** [2,3; 2.B; choose/diagram-element/remedy] requirements figure for four groups, three subnets, one login rule each -> grouping plus which subnets need login | absent | **q33** [1,2; 2.C; predict/scenario-fact/consequence] tablets and displays in separate isolated subnets; one tablet floods -> effect (displays protected; same-subnet tablets still slowed) | **q32** [4; 2.C; explain/config-setting/consequence] switch port-security table (max MACs per port) and burst on one port -> how the configuration limits MAC flooding (per-port cap) | **q21** [3; 2.B; compare/scenario-fact/forward] two zones, both sign in, only designers need company devices -> plan assigning checks to groups | **converged C2**: E3 q33 ↔ E5 q03 (LO 3.3.A). adjacent: E1 q47 / E5 q21 (which groups get which sign-in check). E4 q32 in C14 |
| `3.4.A` | **q13** [3; 2.A; explain/message-body/forward] firewall note about session list -> explain stateful tracking (packets matched to open connections) | absent | absent | **q19** [2,3; 2.C; compare/table-row/consequence] stateful vs stateless inbound policy; genuine reply then identical packet after close -> which plan accepts reply and rejects unsolicited packet | **q48** [4; 2.A; locate/scenario-fact/inverse] two programs share server, port and protocol -> NGFW feature that distinguishes them (application identification) | adjacent: E1 q13 (explain stateful tracking) / E4 q19 (apply it) |
| `3.4.B` | **q33** [1,3; 2.C; apply-rule/table-row/forward; set s03] set s03 four-rule table, default deny -> which listed packet is allowed (outbound TCP 443 from the stated host) | **q54** [2; 2.C; predict/config-setting/consequence] outbound rule table with late broad deny (ranges) -> which transfer still passes (earlier allow shadows the deny) | **q15** [3; 2.C; infer/table-row/inverse] five alternating allow/deny source ranges; allowed packet with lost source -> which source address could have produced Allow (boundary values) | absent | **q30** [1,2; 2.C; evaluate/config-setting/forward] seven-rule ACL with overlapping ranges -> which rule decides a given packet (first match; earlier allow before later deny) | **repeat R8**: E2 q54 ↔ E5 q30; E3 q15 shares the range-endpoint trick |
| `3.4.C` | absent | **q60** [3; 2.B; choose/scenario-fact/remedy] two internet links (office line, backup radio), private cable, switch -> firewall locations (both internet boundaries) | **q58** [1,2; 2.B; prioritize/diagram-element/remedy] link diagram P,Q,R,S,T; each segment needs independent control -> three firewall locations and where the tightest policy goes | absent | **q12** [3; 2.D; locate/diagram-element/forward] route figure with firewalls F1-F3 and two internet links -> route that reaches the internet through no firewall (via backup link) | **repeat R9**: E2 q60 ↔ E5 q12. **converged C5**: E5 q12 ↔ E1 q32 |
| `3.4.D` | **q34** [1,2; 2.D; choose/config-setting/remedy; set s03] set s03 rule table + service port table -> rule to add for new inbound service (server port, TCP, inbound) | **q01** [3; 2.D; apply-rule/table-row/remedy] two inbound allow rules, top-down -> where and how to add the explicit final deny (after both permits, any port any source) | absent | **q38** [1,2; 2.D; justify/config-setting/inverse] group/address table; rule must now admit two adjacent groups only -> source range and justification | absent | ok in row. **converged C4**: E1 q34 ↔ E5 q50 (LO 4.3.D) |
| `3.5.A` | **q11** [4; 3.A; explain/log-line/forward] three SIEM rows joined by session id -> explain how correlation across devices produced the alert | **q11** [3; 3.A; explain/scenario-fact/consequence] NIPS inline detects attack -> what the NIPS itself can do (drop packets from the source) | **q40** [2; 3.A; locate/log-line/inverse] sensor log with inline-prevent and detect-only sensors -> row showing a NIDS alert with no countermeasure | **q15** [1; 3.A; infer/scenario-fact/forward] tool reconstructs refused inbound connections -> which source holds the original decisions (firewall log) | **q46** [2,3; 3.A; compare/log-line/consequence] two-row log: NIDS notice, NIPS block -> account of which system did what | **repeat R6**: NIDS reports / NIPS blocks in E2 q11, E3 q40, E5 q46 |
| `3.5.B` | **q26** [3,4; 3.C; evaluate/alert-detail/consequence; set s02] set s02 triage scores vs staff review, 90% cutoff -> count confirmed attacks below cutoff (two misses) | **q56** [1,2; 3.A; explain/alert-detail/forward] AI monitor log: millions of records, patterns labelled, 18 referred -> how the tool chose what to send (classified patterns, referred likely threats) | **q23** [2,3; 3.A; infer/alert-detail/inverse] AI model + sensor log with several 91% values -> row that supports 'event 7 malicious at 91% probability' (model probability vs utilisation/CPU) | **q52** [4; 3.C; choose/alert-detail/remedy] replay table of cutoffs with true/false alert counts -> cutoff meeting >=45 detections and <=6 false alarms | **q58** [3; 3.A; apply-rule/log-line/forward] AI detector log: alert rule at >=80%, event at 84% -> what the alert tells the analyst (probability estimate; needs checking) | adjacent: E1 q26 / E4 q52 (count against a cutoff); E3 q23 / E5 q58 (the score is a probability). **converged C12**: E2 q56 ↔ E3 q42 |
| `3.5.C` | **q45** [2; 3.B; evaluate/table-row/remedy] four capture windows vs compromise/clean times and work mix -> choose baseline capture (clean throughout and representative) | **q47** [3; 3.B; choose/scenario-fact/forward] most critical small network -> detection approach (hybrid) | **q07** [1; 3.B; prioritize/scenario-fact/remedy] finals traffic surge, need the faster method and this morning's patterns -> plan (signature checks with morning updates) | **q10** [4; 3.B; justify/scenario-fact/inverse] novel attacks expected, steady traffic, clean baseline, three bids, $7,000 cap -> argument justifying anomaly detection | **q28** [2; 3.B; apply-rule/log-line/inverse; set s02] set s02 four traffic samples, 30/min +/-2, single service -> sample suitable as anomaly baseline (steady and single-type) | **repeat R13** (low): E1 q45 ↔ E5 q28 (pick the sample fit to be the baseline). device D2: E3 q07 |
| `3.5.D` | **q02** [3; 3.C; predict/scenario-fact/consequence] scenario of weeks of false alarms -> consequence of alert fatigue (real warning dismissed) | **q36** [4; 3.C; evaluate/log-line/consequence] incident timeline with independent faults -> service loss attributable to the detector false negative (4 min stream loss; start at disconnect not at classification) | **q56** [2; 3.C; evaluate/scenario-fact/forward] three unlabelled bids (setup + annual), two-year budget, need anomaly -> recommendation by usual cost ranking (anomaly at full budget) | **q06** [1; 3.C; infer/scenario-fact/inverse] anomaly alert trails signature alert by more on second run, all else fixed -> load change that explains it (more traffic) | **q14** [1,3; 3.C; prioritize/table-row/remedy] segment table (method, volume, false alerts, threats) + alert fatigue -> which single method change to make first (busiest anomaly segment to signature) | ok in row. carry X1: E5 q14 stem states E1 q02's key. **converged C11**: E1 q02 ↔ E2 q37. device D1: E3 q56 |
| `3.5.E` | **q24** [2; 3.D; infer/log-line/forward; set s02] set s02 zone counts, no frequency scan -> zone where every device failed is the jamming indicator; a frequency scan is needed to confirm | **q16** [4; 3.D; trace/event-sequence/forward] per-port frame counts/distinct sources/table learning -> which sequence supports MAC flooding (port with thousands of new sources and table entries) | **q51** [1; 3.D; locate/table-row/forward; set s05] set s05 broadcast survey of network names -> possible evil twin (transposed-digit lookalike name) | **q39** [5; 3.D; justify/log-line/inverse] visit counts for two sites over time, one dip explained by repairs -> finding that justifies a DNS-poisoning check (unexplained drop while available) | **q27** [7; 3.D; evaluate/alert-detail/forward; set s02] set s02 AI says routine printing; switch shows 38 internal addresses in 6 s -> assess (reject: unapproved scan) | ok in row. **leak L1** source: E1 q24. E2 q16 in C14. E5 q27 in C6 |
| `4.1.A` | **q44** [4; 1.A; classify/scenario-fact/forward] controller built into a barrier, little storage -> classify device (embedded computer) | **q55** [1; 1.A; infer/scenario-fact/inverse] outage stops everyone retrieving jobs -> finding that shows a desktop acted as server (supplied list to others on request) | absent | **q48** [3; 1.A; compare/diagram-element/forward] four-device figure -> which is the handheld computer | **q49** [5; 1.A; locate/table-row/forward; set s05] set s05 equipment table -> which entry is an IoT appliance | ok: four device classes, one per exam |
| `4.1.B` | **q01** [2; 1.B; trace/log-line/forward] device log, unattended hops -> name malware behaviour (worm self-copy vs virus/trojan/spyware) | **q57** [3; 1.A; classify/command-output/forward] diagnostic report: instructions in RAM, built-in utility, no file -> classify (fileless malware) | **q53** [2; 1.A; compare/scenario-fact/forward] two programs: date-triggered deletion vs encrypt-for-payment -> classify pair (logic bomb, ransomware) | absent | **q05** [1,2; 1.A; locate/log-line/inverse] system log of installed viewer; conclusion 'trojan' given -> row that establishes it (hidden remote-control service created by the installer) vs row that only raises suspicion | ok: different malware behaviour in each exam |
| `4.1.C` | absent | **q39** [1; 1.B; infer/table-row/consequence; set s04] set s04 version table + flaw thresholds + reachability -> route by which outsider can crash a station (old app at Records via opened report) | **q49** [4; 1.B; trace/log-line/consequence] media log: drive connected, auto-launch PID, file erased, folder opened later -> sequence explaining the loss (autorun on connection) | **q42** [3; 1.B; infer/scenario-fact/forward] UEFI settings changeable at keyboard -> risk to stored data (privileged recovery option undermines account check) | **q11** [5,6; 1.B; compare/command-output/forward] listening-services listing + firewall table with default allow -> service reachable from elsewhere though no rule covers its port | ok |
| `4.1.D` | **q21** [1,3; 1.D; document/table-row/forward] AI says low risk for remotely editable sign; settings table -> corrected register entry (moderate: unlikely but disruptive) | **q40** [2; 1.D; evaluate/config-setting/forward; set s04] set s04 nursery: vulnerable public service under hostile traffic, sole alarm -> risk entry (high: likely and severe) | **q03** [4; 1.D; apply-rule/scenario-fact/forward] unlocked light controller, no records, instant reset -> impact note that supports a low rating (brief disruption; impact field vs likelihood field) | **q09** [1,2; 1.D; infer/log-line/consequence] ransomware log spreading from old timetables to current manifests -> likelihood/impact entry for boarding delay (high) | **q17** [2,3; 1.D; compare/scenario-fact/consequence] two tablets with different likelihood/impact facts -> pair of ratings (moderate and high) | adjacent: E2 q40 / E4 q09 (both 'high: likely and severe', both keyed C). family C7. E1 q21 in C6 |
| `4.2.A` | **q10** [5,6; 2.C; compare/crypto-parameter/consequence] toy salted-digest table -> use stored salt column, find sign-in whose digest equals verifier | **q21** [1,4; 2.D; choose/crypto-parameter/remedy] hash config report MD5/SHA-1/SHA-256, hex/binary -> record replacement (SHA-256, keep hex) | **q54** [3; 2.A; explain/scenario-fact/forward] fixed-width digest field, passwords of varying length -> hash properties that make it work (fixed length, deterministic) | **q54** [4; 2.A; explain/policy-clause/consequence; set s05] set s05 policy retires MD5/SHA-1 -> why collisions make them unsuitable | **q31** [2,3; 1.A; compare/scenario-fact/inverse] claim: collision guaranteed in a collection -> condition supporting it (more distinct inputs than digest values) | ok in row. **leak L3** target: E2 q21. adjacent: E4 q54 / E5 q31 (collisions) |
| `4.2.B` | **q28** [2; 1.C; compare/scenario-fact/consequence] hashes of two services copied, lockout counts and impacts -> rank residual risk (lockout does not cap offline guessing; impact decides) | **q44** [3; 1.C; predict/log-line/consequence] audit of one user's passwords across four services, one disclosed -> predict additional harm (the two services sharing the password) | **q09** [5; 1.C; compare/log-line/forward] audit log: reachability, factory login, privilege, later password change -> device with greatest remaining default-credential risk at 08:15 | **q37** [4; 1.C; evaluate/event-sequence/forward] sshd log of confirmed spray (4 of 8 accounts tried, one opened and reset) -> accounts most exposed to another round (untried four) | **q37** [1; 1.C; evaluate/message-body/consequence; set s03] set s03 password-only dispatch account known to outsider; rights listed -> likelihood and extent (likely; reroute and read, no refunds) | ok in row. converged C13 (low): E1 q28 ↔ E5 q32 (offline guessing is not limited or seen) |
| `4.2.C` | **q37** [1,2,3; 2.B; evaluate/scenario-fact/remedy] trial facts on PIN/passphrase/badge/token -> choose MFA pair and timing (passphrase + token, before access) | **q30** [3,4,6; 2.B; compare/scenario-fact/forward] system reads issued objects and physical traits -> pair that is true MFA (possession + biometric; same-category pairs fail) | absent | absent | **q15** [1,5; 2.C; predict/scenario-fact/consequence] access requires identity and GPS location; second request from outside area -> outcome of each request | adjacent: E1 q37 / E2 q30 (pair from two factor categories; E1 adds usability and timing) |
| `4.2.D` | **q08** [5; 2.D; apply-rule/table-row/remedy] lockout profile table (class x duration) -> look up threshold value for operator/20 min | **q24** [4; 2.D; choose/log-line/remedy; set s02] set s02 policy log 'reject 8 most recent including current, permit older' -> history setting value (7) | **q14** [1,2; 2.D; evaluate/config-setting/remedy] current password settings + new policy text -> configuration implementing it exactly (12, both cases, digit; no compulsory symbol) | **q21** [3; 2.C; predict/config-setting/consequence] max password age 120->30 days; trial shows predictable small edits -> forecast effect on risk from a disclosed password | **q41** [2; 2.D; document/scenario-fact/forward] length check rejects 11, accepts 12 and 13 -> record the setting (minimum 12) | repeat R11 (low): E3 q14 / E5 q41 both land on 'minimum 12'. Key letter B in four of five cells |
| `4.3.A` | absent | **q18** [1; 2.A; classify/policy-clause/forward; set s01] set s01 booth rule on peripherals -> classify the measure (acceptable use policy on device connection) | **q06** [3; 2.D; apply-rule/message-body/remedy] support message: portal for unlisted programs with three required fields -> request that follows the installation policy | **q55** [2; 2.D; document/policy-clause/remedy; set s05] set s05 second policy change (encrypted storage, four users, retrieval log) -> password-policy revision that meets it | absent | ok |
| `4.3.B` | **q54** [1; 2.A; explain/scenario-fact/forward] antivirus reports removal -> what removal does (deletes the stored malicious file) | absent | **q22** [1,2; 2.B; choose/scenario-fact/remedy] scan finds confirmed signature -> antivirus action pair in order (quarantine, then remove) | **q29** [2; 2.A; infer/scenario-fact/inverse] scheduled scan flags unopened file -> finding explaining a signature-based alert (pattern in malware database) | absent | adjacent (low): E1 q54 / E3 q22 (what removal does; quarantine then remove) |
| `4.3.C` | absent | **q41** [2; 2.B; choose/config-setting/remedy; set s04] set s04 Archive OS4/App3 to be reactivated -> rollout plan (minimum fixed versions of both, before reactivation) | absent | **q40** [1,2; 2.D; document/command-output/remedy] update status table (running vs fixed-in, downloaded vs installed) -> maintenance entry still needed (install and confirm running) | **q13** [1; 2.C; evaluate/log-line/consequence] update-server log: installed / failed / not-needed -> which clients are protected vs still exposed | adjacent: E4 q40 / E5 q13 (downloaded or failed is not installed) |
| `4.3.D` | **q50** [3,4; 2.D; apply-rule/config-setting/remedy] host firewall allow table, revoke FTP to the server that also has web -> which single deny (port 21 to .9 only) | absent | **q39** [1,2; 2.D; document/table-row/forward] segment table + host ACL (default allow) -> change record: which device's ACL and which deny rule blocks one compromised host on the same switch | absent | **q50** [4; 2.D; choose/table-row/remedy; set s05] set s05 services table (same port on TCP and UDP, another TCP port) + allow-all rule -> edit limiting access to one service (port and protocol) | adjacent: E1 q50 / E5 q50 (one narrow port rule). **converged C4**: E5 q50 ↔ E1 q34 |
| `4.4.A` | **q03** [1; 3.A; trace/event-sequence/inverse] process log with PIDs -> trace back which parent start event led to the helper (two-hop PID chain)<br>**q48** [4; 3.A; locate/command-output/inverse] service status listing vs expected services -> locate the unexpected running service | **q26** [3,6; 3.A; infer/event-sequence/forward; set s02] set s02 session numbers linking sign-in/admin grant/action -> trail showing privilege obtained and used (session 46) | **q32** [5; 3.A; compare/crypto-parameter/forward] SHA-256 of known malware vs four recovered files -> which file matches in full (prefix/suffix lookalikes) | **q03** [1,2; 3.A; apply-rule/log-line/forward] system log with maintenance window -> event that is a successful protection-weakening change outside the window (indicator of compromise rule) | **q40** [6; 3.A; infer/log-line/inverse] four accepted sign-ins vs normal hours and two normal addresses -> the one unusual in both time and origin | ok in row. **converged C3**: E5 q40 ↔ E2 q25. Key letter B in four of six cells |
| `4.4.B` | **q14** [2; 3.B; choose/scenario-fact/remedy] device/user counts and two prices -> cheapest per-device licence purchase covering 10 devices | **q52** [1; 3.B; evaluate/scenario-fact/forward] free CPU/memory, audio reserves, two detectors' peaks -> which detector fits both reserves (signature: 14% and 220 MB left) | **q47** [3; 3.B; prioritize/table-row/remedy] endpoint table (workload, outage effect), two hybrid upgrades -> prioritise pair (live scoring + private reports) | **q11** [2; 3.B; compare/table-row/forward] four monitoring quotes (per device + fixed fee, alert location), 20 devices, $300 -> offer meeting central-console need with most money left | **q51** [1; 3.B; justify/table-row/inverse; set s05] set s05 detector needs 12 MB and 5%; device table -> finding that explains a ruled-out installation (memory short, CPU fine; exact-minimum decoy) | adjacent: four of five cells are number-fit tasks (E1 q14 / E4 q11 cost; E2 q52 / E5 q51 CPU and memory, forward vs inverse) |
| `4.4.C` | **q12** [1; 3.C; apply-rule/table-row/consequence] scan/delivery time table, heavy load, 11 s deadline -> identify signature trial as the faster one, add scan+delivery, report lateness | **q12** [2; 3.C; explain/scenario-fact/consequence] intruder past network defences, host detector stops program before records open -> why still useful (prevents disclosure; layered) | **q01** [1; 3.C; evaluate/scenario-fact/forward] offline computer stutters only while detector analyses, CPU 55%->100% -> explain (detector competes for processor time)<br>**q12** [3; 3.C; predict/log-line/consequence] signature library timeline (pattern R added later) and four samples -> sample most likely missed at its scan time | **q22** [3; 3.C; infer/scenario-fact/inverse] signature detector run on legitimate files -> expected false-alarm profile (small share flagged) | **q54** [2; 3.C; prioritize/scenario-fact/remedy] four leaking hosts with sent/total counts; one transfer can be stopped -> which to stop (most unsent orders) | ok: six distinct decisions. device D2: E1 q12 |
| `4.4.D` | **q59** [3; 3.D; infer/log-line/forward] AI alert naming six accounts as spraying + sshd log -> narrow alert (five accounts once each from one address fit; repeated single account does not) | **q25** [2; 3.D; locate/log-line/inverse; set s02] set s02 stated hours 07-18, successes listed -> sign-in suggesting stolen password (success at 23:09; failed 23:10 is decoy) | **q25** [1; 3.D; evaluate/event-sequence/forward] sshd-style log: four rapid failures for one account, one success for another -> best-supported assessment (online guessing against that account) | **q14** [4; 3.D; compare/event-sequence/inverse] auth audit: factory vs personal pairs, sources, timing; one burst explained -> three rows supporting credential stuffing from one address<br>**q53** [2; 3.D; explain/message-body/consequence; set s05] set s05 notice: verifier file taken 14 May; unfamiliar-address sign-in 11 May -> conclusion (possible theft by another route) | **q32** [5; 3.D; justify/alert-detail/forward] hashes copied at 09:10; auth log to 09:30; AI all-clear -> finding that justifies revising (log cannot show offline guessing) | ok in row. **converged C3**: E2 q25. **converged C9**: E3 q25. adjacent: E1 q59 / E4 q14 (pattern across accounts). E5 q32 in C6 |
| `5.1.A` | **q51** [3; 1.C; evaluate/log-line/consequence; set s05] set s05 file audit + batch log -> operational harm of loose folder permission (worker edit delayed two batches until restore) | **q22** [1; 1.C; predict/scenario-fact/consequence] stolen laptop, drive unencrypted, sign-in password, backup exists -> most likely consequence (direct read of drive; confidentiality) | **q20** [3; 1.B; trace/permission-bits/consequence; set s01] set s01 same listing + group membership + who was signed in -> account and class that explains the unauthorised edit (group write, signed-in member) | **q13** [2; 1.B; explain/scenario-fact/forward] clerk account also has administrator rights -> additional harm on takeover (settings affecting others) | **q06** [3; 1.C; infer/log-line/forward] file audit log with class= labels; maintenance account reads customer file -> assess (serious confidentiality loss from over-broad read) | **converged C1**: E3 q20 ↔ E5 q45 (LO 5.2.D). adjacent: E1 q51 / E5 q06 (audit log shows harm of a loose permission) |
| `5.1.B` | **q46** [7,8; 1.B; trace/scenario-fact/consequence] unchecked copy into fixed buffer -> sequence of harm (excess overwrites adjacent memory, crash) | **q09** [5,6; 1.B; infer/log-line/forward] bulletin log: saved comment vs private preview vs menu -> explain stored XSS path (saved comment runs in reader's browser) | **q44** [2; 1.B; trace/policy-clause/forward; set s04] set s04 order policy: new vs imported references -> path by which unchecked input reaches the builder | **q17** [6; 1.C; evaluate/event-sequence/consequence; set s01] set s01 stored harmful code in one notice revision; view log with roles -> count accounts at risk and how many privileged | **q19** [1,2; 1.B; infer/message-body/inverse; set s01] set s01 booking flow (browser check, server uses value directly) -> detail showing reliance on client-side checking | adjacent: E2 q09 / E4 q17 (stored script runs for later viewers); E3 q44 / E5 q19 (unchecked input path). **leak L4** source: E4 q17 |
| `5.1.C` | **q09** [1,2; 1.C; evaluate/scenario-fact/forward] two linkable reports, stated impacts and likelihood -> rate combined risk and name the CIA property (high confidentiality by linkage) | **q49** [3; 1.D; document/message-body/forward; set s05] set s05 access review with rating rules -> likelihood/impact/overall entry (moderate/moderate/moderate) | **q05** [4; 1.D; apply-rule/scenario-fact/inverse] rule: low when reading unlikely and harmless; main page vs archive -> which file entry supports a low rating (archived copy of public info) | **q23** [1; 1.D; translate/table-row/forward] risk worksheet (8 of 10 trials, one shift rework, records readable) + thresholds -> entry (likely, moderate integrity loss) | **q52** [2; 1.D; justify/scenario-fact/consequence] two regulated files: 120 denied requests vs 15 of 16 displayed -> note justifying high risk (likelihood separates them; impact equal) | family C7 (all five cells are rate-the-risk). adjacent: E2 q49 / E4 q23 (apply stated thresholds) |
| `5.2.A` | **q20** [2; 2.B; choose/scenario-fact/remedy] data sent over interceptable link and shared dashboard -> choose pair (encrypt in transit + view limits by assignment) | **q48** [3,5; 2.A; explain/policy-clause/forward; set s05] set s05 filing standard -> purpose of classification marks (link collection to handling rules by sensitivity) | absent | **q20** [4; 2.A; classify/scenario-fact/forward] register of names, birth dates, addresses -> data category (PII) | absent | ok |
| `5.2.B` | absent | **q13** [1; 2.A; explain/scenario-fact/forward] quoted clause on key creation/storage -> what the cryptography-policy clause sets out (key generation and storage) | **q16** [2; 2.A; classify/scenario-fact/inverse] label 'web application security policy' -> which requirement belongs to it (repair deadlines by risk level vs crypto/key items) | absent | absent | **repeat R4**: E2 q13 ↔ E3 q16 (each key is the other's distractor) |
| `5.2.C` | **q29** [2,7; 2.B; evaluate/scenario-fact/remedy] two jobs, RBAC with common role, edit includes read, add gives no history -> least-privilege allocation of three grants | absent | **q41** [5,6; 2.C; apply-rule/table-row/forward] four requests with user/read/write levels -> which satisfies Bell-LaPadula (read down, write up) | **q43** [4; 2.C; infer/scenario-fact/forward] owner grants read under DAC -> outcome the model supports (owner decides; admin can override; vs MAC/RBAC/rule-based) | **q60** [1,3; 2.D; document/config-setting/forward] rule-based access table with time condition; instructor refused at 19:30 -> accurate decision record (subject/object/operation/failed condition) | ok. Gate leak candidate G2 (E5 q60): benign |
| `5.2.D` | **q07** [2,3; 2.C; infer/permission-bits/forward] two ls -l lines, group member non-owner -> read group triad on each file (read both, write one) | **q59** [5,7; 2.D; apply-rule/permission-bits/remedy] ls -l rwxr-xr-x, owner alone keeps execute -> symbolic chmod (go-x) | **q19** [2,3,6; 2.D; predict/permission-bits/consequence; set s01] set s01 ls -l line rwxrw-r-- and proposed chmod 754 -> group triad before and after | **q02** [4; 2.D; locate/permission-bits/inverse] four ls -l mode strings, one with trailing + -> which file needs an ACL check | **q45** [1,3; 2.C; compare/command-output/inverse; set s04] set s04 ls -l line rw-rw-r-- with owner and group roster; four applicants -> who is authorised to write and under which class | **converged C1**: E5 q45 ↔ E3 q20; group triad also read in E1 q07 and E3 q19 |
| `5.3.A` | **q27** [1; 2.A; classify/scenario-fact/forward] encrypt-then-store sentence -> name stored result (ciphertext) | **q20** [3; 2.C; compare/scenario-fact/consequence] same cipher, two key lengths, fixed rate -> effect on average guessing time (rises with keyspace) | absent | **q28** [2,4; 2.B; choose/scenario-fact/remedy] symmetric key typed in same email as ciphertext -> change (send same key by separate channel) | **q23** [5; 2.A; explain/scenario-fact/inverse] cipher described as block cipher -> observation supporting that (fixed-size groups in, groups out) | ok |
| `5.3.B` | **q06** [4; 2.D; apply-rule/command-output/remedy] openssl worksheet with blank flag -> pick the decrypt flag (-d vs -e/-in/-out) | **q04** [2; 2.A; compare/crypto-parameter/forward] AES table with 128/192/256 keys, claim that blocks differ -> block size is 128 on all | **q59** [1; 2.A; explain/scenario-fact/forward] saved design must stay unreadable if disk copied -> how AES protects (symmetric encryption) | **q59** [4; 2.D; trace/command-output/forward] openssl audit with password labels on seal and two tests -> which test meets the same-password requirement for decryption | **q42** [3; 2.A; locate/command-output/inverse] inventory of utilities (chmod, openssl, ls, getfacl) -> which supports symmetric file encryption | ok in row. **leak L2** source: E3 q59 |
| `5.4.A` | **q36** [2,4; 2.A; explain/scenario-fact/forward] A sends confidential note to B -> which key encrypts (recipient's public key) | **q43** [3; 2.D; choose/scenario-fact/remedy] private key copy downloaded by outsiders -> change to record (new pair, distribute new public key) | absent | absent | **q07** [1,2; 2.C; infer/scenario-fact/inverse] A encrypted with B's public key, no prior secret -> which key B used to decrypt (B's private key) | **repeat R3**: E1 q36 ↔ E5 q07 (mirror; E5 stem states E1's key) |
| `5.4.B` | **q55** [1; 2.C; calculate/scenario-fact/forward] 8-bit key, all strings allowed -> count key values (256) | absent | **q57** [3,5; 2.C; evaluate/crypto-parameter/consequence] AES/RSA profile table with times, 20 ms budget -> defensible strength upgrade (longer key within AES; cross-algorithm bit counts not comparable) | **q47** [2; 2.C; infer/scenario-fact/inverse] average 512 guesses for a uniformly chosen binary key -> key length (10 bits) | **q04** [4; 2.C; predict/scenario-fact/consequence] faster key testing on new hardware, want to preserve guessing time -> prediction for recommended key sizes (both symmetric and asymmetric move longer) | adjacent (mirror): E1 q55 (bits -> key count) / E4 q47 (guess count -> bits) |
| `5.4.C` | absent | **q35** [3; 2.D; locate/command-output/forward] RSA job report with -pubout export -> which file is the public key to hand off | **q02** [1; 2.A; classify/scenario-fact/forward] four pairings of RSA/ECC/AES/SHA-256 -> which pair lists two asymmetric families | **q07** [3; 2.D; apply-rule/command-output/remedy] two folders with -pubout exports using swapped file names; ciphertext made with one public key -> which file is the matching private (decryption) key | absent | adjacent (mirror): E2 q35 / E4 q07 (-pubout export). **leak L2** target: E3 q02. E4 q07 touches R3 |
| `5.5.A` | absent | **q38** [1,2; 2.C; evaluate/scenario-fact/consequence] vendor found defect, appointed leader, plans notice in six months -> assess secure-by-design responsibility (earlier customer notice needed; ownership not shifted) | **q04** [1,3; 2.B; choose/config-setting/remedy] four default profiles (sign-in x public link) with a class recording before admin changes -> installation defaults secure from the start | absent | **q20** [1; 2.B; evaluate/policy-clause/remedy; set s01] set s01 release policy (design, build, test; screen and print) -> development plan that meets it | ok |
| `5.5.B` | **q56** [2; 2.A; explain/scenario-fact/forward] order form checks quantity field -> purpose of input validation (unexpected input cannot change processing) | absent | **q43** [1,2; 2.C; evaluate/message-body/remedy; set s04] set s04 AI suggests 'delete punctuation' for bylines that need hyphens -> assess sanitisation rule (strip only quotes and semicolons) | **q41** [2; 2.C; predict/scenario-fact/consequence] form configured to reject invalid required code -> what happens (waits for valid replacement; reject vs sanitise) | **q57** [2; 2.D; apply-rule/config-setting/remedy] three-stage processing table; label rule (six chars, uppercase or digit) -> where and what to validate (before first use, every position) | ok |
| `5.6.A` | **q52** [1; 3.A; locate/log-line/forward; set s05] set s05 audit log -> which account did the move (attribution lookup) | **q45** [2; 3.A; explain/scenario-fact/forward] decoy file beside real invoices -> why an open is worth investigating (outside normal process; proves nothing more) | **q37** [3; 3.A; infer/log-line/inverse] digest comparison log (own-baseline vs other files) -> check that evidences change to a named file since approval | **q18** [1; 3.A; trace/event-sequence/inverse; set s01] set s01 publish event (notice, revision) -> earlier save that supplied it (match notice+revision, not nearest time) | **q59** [2; 3.A; predict/scenario-fact/consequence] folder with real files and one decoy; alert on decoy open -> which event triggers it (opening, not listing) | adjacent: E2 q45 / E5 q59 (decoy file); E1 q52 / E4 q18 (match the log row) |
| `5.6.B` | **q58** [3; 3.B; apply-rule/scenario-fact/remedy] two regulated classes: required vs current monitored actions -> which two monitors to add (gap analysis) | **q50** [3; 3.B; choose/policy-clause/remedy; set s05] set s05 monitoring clause -> plan (log reads per person, immediate alert on every external transfer incl. approved, no alerts on routine reads) | **q21** [1; 3.B; evaluate/command-output/remedy; set s01] set s01 owners of three files, $40 per-owner DLP, $90 budget -> plan covering most files (two subscriptions; digests/decoys do not detect copies) | **q12** [2; 3.B; compare/scenario-fact/forward] four equally accessible files, one whose error halts service -> which gets continuous monitoring (criticality, not size/churn/age) | **q55** [1,2; 3.B; justify/scenario-fact/inverse] bakery chose local digest comparison for one critical file over costly transfer tracking -> reason that justifies it | ok. device D3: E4 q12 |
| `5.6.C` | **q53** [3; 3.C; predict/alert-detail/consequence; set s05] set s05 digest monitor, file copied not changed -> predict no alert (integrity monitor blind to copying) | **q58** [1,2; 3.C; compare/log-line/forward] transfer log with alert at +4 s and scheduled report 2 h later -> which notice allowed interruption (real-time alert vs periodic report) | **q45** [2; 3.C; explain/message-body/consequence; set s04] set s04 AI claims review can protect all three drafts; one already sent -> evaluate (two queued can be cancelled, first is lost) | **q05** [1; 3.C; infer/log-line/inverse] decoy open/alert log, 3-second standard -> rows showing one near-immediate notification (pair alert to the right file) | **q44** [2; 3.C; evaluate/command-output/forward; set s04] set s04 scheduled digest reports hourly, edit at 09:05, deadline 09:20 -> earliest report that reveals it and by how much it is late | adjacent: E2 q58 / E5 q44 (alert now vs scheduled report) |
| `5.6.D` | **q60** [1,3; 3.D; compare/command-output/forward] baseline vs current SHA-256 listing, one file renamed -> renamed file matches, other file changed | **q46** [3; 3.D; locate/table-row/forward] approved vs current digest prefixes for four files -> which file changed (one-character difference) | **q38** [2; 3.A; locate/command-output/inverse] zsh session with shasum, shasum -a 256, md5sum outputs -> which digest is the SHA-256 of the named file | **q57** [2; 3.A; choose/command-output/remedy] PowerShell-only workstation, baseline for one file -> utility and file for the pending SHA-256 comparison (Get-FileHash on the baseline's file) | **q43** [1,3; 3.D; trace/crypto-parameter/forward; set s04] set s04 timed digest checks for two files -> narrowest interval for the first change to one file | adjacent: E1 q60 / E2 q46 (compare two digest columns; E1 adds a rename); E3 q38 / E4 q57 (which tool gives SHA-256). **leak L3** source: E2 q46 |
| `5.6.E` | **q04** [3; 3.D; locate/log-line/forward] web log url=/reply= lengths vs 512-byte limit -> pick the over-length request (boundary row equal to limit; reply-size decoy) | **q29** [1; 3.D; trace/event-sequence/forward] three-service log with swapped field order per request -> entry that is an SQL-injection indicator (SQL keyword in user field; template words are not user data) | **q17** [4; 3.D; compare/log-line/inverse] web log with dot patterns in path/name/query -> session that repeatedly requested a parent directory in the path (directory traversal indicator) | **q16** [2; 3.D; infer/alert-detail/forward; set s01] set s01 AI flag: script tags in plain-text field -> what the indicator supports reporting (possible XSS) | **q29** [3; 3.D; evaluate/alert-detail/inverse] alert log with query/cookie/total sizes vs three limits -> alert where only the cookie exceeds its limit (boundary row at exactly the limit) | **repeat R1**: E1 q04 ↔ E5 q29 (size vs limit with an at-limit decoy) |

## 11. Item hashes of items named in findings

Computed with `apcy.package.item_hash` at the commit. A changed hash after a fix shows the item was edited.

| Item | Item hash |
|---|---|
| `exam-1-q02` | `bf2e93e75866c212a3533ec42cf2d513e2f89796300b00917c81051b54084c07` |
| `exam-1-q04` | `ce2843d74b65de31440f122d6913de4fb2d79eb25e223c84f3f3ab879dfdf864` |
| `exam-1-q07` | `afdd209e1a71e9c2d5e547f9139461faeaa86601e4b4081547fb3737ea99fd3c` |
| `exam-1-q12` | `af8b2a995727149dced49f66c5e81bc325119abd0469c924215837db72d294e8` |
| `exam-1-q14` | `5d0e7d2856f7d8d5f70462129e197df8c95bdb904724cb820beb293368f701be` |
| `exam-1-q19` | `bd48a34c04fb0f6dbc3d4647ff6dd4dfe87306f50e1d4dc89e1f8616372ac56e` |
| `exam-1-q21` | `36c8fe3452f881cda0490d69bb0ae2640c3c013e172c25aab9b5e50e5d228d59` |
| `exam-1-q22` | `6bca9e0451342957d93ffbb775e32b694e161f9f0f8f9876c0461b1d6455b2f5` |
| `exam-1-q24` | `ba8653148f60bf864db1448e907e2e0283fb0df41ff110e61b1fa1f0dea0be14` |
| `exam-1-q25` | `e07425e298a53899e1b7f775976cba40d7e01e95bd31dbb33c7aec58929ac9a1` |
| `exam-1-q28` | `de9c74b6902127d3dc2a2e1900fb8bc034c02845c1c0ac513f77c2a0e3ecdf74` |
| `exam-1-q30` | `8563512026dfaf9279cda88bc001657fce6a5676a4318cf73ca2f2c769382c56` |
| `exam-1-q31` | `f984d470e77e0a320667c9e2b7965a27402ac90993959d9e1ac25745b493238a` |
| `exam-1-q32` | `2c95c8a0809d619884cb2d011b041d13c9e1afba18f299d7b271dd13b4bb0d1d` |
| `exam-1-q34` | `a035f1f57e48499a729a8222ea577a63490e39ced338909071ae5869b72da6e3` |
| `exam-1-q36` | `8c852f18eab8df0c132c5fbeff8580157d7e2e0c72611123a083d3ebb191ee50` |
| `exam-1-q37` | `e95011a966d018f1a23a8a1d88ed7da03c701b1adf248ea6ff7ed3dc2786e180` |
| `exam-1-q38` | `fc283b353f1211013a96df9724af8ebbd34a7bbe5840452d82fc91bf30b844ee` |
| `exam-1-q39` | `e4142880839407b30d48e127e5da7307b214571b8fff2bd810f355ccbc2cd49a` |
| `exam-1-q40` | `2e1d3f404aecbab22eb50bac39780968d0a2a9cd169e2ada66191e05580f8e6a` |
| `exam-1-q45` | `2ce8a3c4b88210a07affe57c53c75b840a28851000cf1ec9402b9c6fc9672db2` |
| `exam-1-q57` | `6993874730a02b4df88281d894ec96d13f5721f54e1f53b1ccb500b47323778f` |
| `exam-1-q59` | `aaf071a05ca6fe526e3ab3a86e0b1d335e681a574f3faf9dc34e39e5fae44699` |
| `exam-1-q60` | `45f6e7ac15ba235ffeb84aeb59d7c29632d6e344c720e47891995fb1a35e142b` |
| `exam-2-q10` | `38d57f2c41e3efe099cd88d845e0c708ec4bd57890f689f538ea51dd65f88ab6` |
| `exam-2-q11` | `90286dee3018fa8437dea736be845a08028f08ad450ddab5750d95adb4125245` |
| `exam-2-q13` | `45b686b60413f535c44c0e8e3cd235393393317730d02b842199581ee8dac538` |
| `exam-2-q15` | `856c1b5080013a379b4c31521d6e127499612da22388a72497417de8fc81e9a9` |
| `exam-2-q16` | `a0304ff1ff9a1b74a87f576bf104ed7f7fc506673f1a928997477eccb27c6cec` |
| `exam-2-q21` | `2020f24bb24a2e9e7d55be6aeb51ad021ac3267683731912b9e2faabae0e967d` |
| `exam-2-q23` | `e55c033e6c454848b9fe8f5b09dbaf518739f14b701dfb9911e345f3868bd1a8` |
| `exam-2-q25` | `c36d8315044ded991e810301ccc179231c5d30bf8b945b30a24a7dcb4fd0e9ce` |
| `exam-2-q30` | `60e799474b530aa9e6621b0ad9d0606dae4a23f2193e2fbbd73062c6b6a64037` |
| `exam-2-q31` | `8126704e0f38572708ce576e94a3e6e6f3860e9c3cf54ff8c294e67175d514b9` |
| `exam-2-q33` | `68f9c10e65f38f93f3a209aadd7741be9eec1fd44357ba83da681d535eeb27f2` |
| `exam-2-q34` | `c80a2adb00123ac472b2dd6fc213ff2c12a2f18178daa455662ee973a01801c4` |
| `exam-2-q35` | `2418ee2439115d4c5ed087c8f687fb32a57c792c24fccc35d8f0ba919e87e0b5` |
| `exam-2-q37` | `6032a19970184eeb7778ecfc549116dbd798dd186690d51e50998d3329f225f3` |
| `exam-2-q40` | `223da0a118ea5500bfc8626571691ef7a7a5456beb50549a57f7e7093a483a68` |
| `exam-2-q43` | `8fa2bc9688afe30b3551e8b1fd3ce18bfc5e194729e2c21dfb1025669b125f27` |
| `exam-2-q45` | `05b7644414e99c968b1c7c99e24291df8cb02112ed429e849b3ba62f80df55fb` |
| `exam-2-q46` | `a063f0330b1d550392a08dac49cc42b937aadf70267806f9d1272d9689ee2389` |
| `exam-2-q47` | `e30ba81cbd9e03574f6a5daa956589482ba8e823cbf8dd79e3953082dbbc1185` |
| `exam-2-q49` | `0934ab3441ba4892eb617abb3e99dad44b1ce69b7638beebf60fdd8c8b16b2ec` |
| `exam-2-q54` | `42e7219804513cf4857deafa1503d4fbe6a60190406720abc475316c9442400d` |
| `exam-2-q56` | `59e8be6e76860b98ccb6a859a22371c75c9b3f0dfd3c0f526124858fe8d6bff2` |
| `exam-2-q60` | `a9a7cd34ebe846b2563a60c535c65ed198a627ebe48cfd04838556ec3f737db7` |
| `exam-3-q02` | `5a9bce93f99aee7980643915dedd351e9b5ae05dacd59931614b5afd3010ccab` |
| `exam-3-q05` | `b5247edcc811e99bb2079781f0669967b8d35b9e77376dd9dc9ad2ce6a44f226` |
| `exam-3-q07` | `28447847c221c9ee6315a4afccaddbed22642033547452d3526a707bc29d99b5` |
| `exam-3-q08` | `906e7838ab6590fe89a9743cb2d507a7c5eed3d20f65a072e800da406c55e24f` |
| `exam-3-q11` | `750c7fa34306e12ee18690f4526905cf67fceb0bad161b6bc0c9f3ae70adbc17` |
| `exam-3-q13` | `2e95fe26480bfbae5d2975a321352fdb4d34774cd2de53ed3c0f5f20e295a5a7` |
| `exam-3-q14` | `20f075dbad4521e78d9d67389e9ee01d3e18415cc7d547f1aad8ea376599e6d7` |
| `exam-3-q15` | `2b3dceb7017a4d14456a29e600b9428c72614c64669c4bdeb71cd537c1dc577d` |
| `exam-3-q16` | `edd630aa4ff5f075fd4151b76ac4af54f25e5a220bd20dfc6377494de5a746fc` |
| `exam-3-q19` | `3efbf1717c897df01928e499186ddfd7eb6c4b6aeb4a0941de864b02b8b4c41d` |
| `exam-3-q20` | `71b1702114bd179d110d1f667097ebbc9047609ebe83fc80faf171c21139f453` |
| `exam-3-q21` | `2cc8d320388ee50cab06eace1b51c7499147fb8c9dbbc9d8bcf904e05b11b813` |
| `exam-3-q25` | `bac680dbdc04efd3bee6f6a60775f96cd712ade39c94185f1b6f1e803ec952e6` |
| `exam-3-q32` | `a47a293ef326565f01e3afb9391f913497ab7aacc446598944e678ccc976594a` |
| `exam-3-q33` | `5e13567521ba1a1d20e077ea1b8503fea7f2eb1efa63b1c2532ea93166696b58` |
| `exam-3-q36` | `685c0933eec9b8fdabd8022f6cf80d21b7f92ec1b3ffc91e1cbda5ce09374fce` |
| `exam-3-q37` | `dff876701cbf695d66c4bde37f60634e26ea09d98a6cda037288021fbe13fc8a` |
| `exam-3-q38` | `2ced21eb2cc8495ac1f7e2cbd962ce45fb1c621acf11850b5dfc2c5590dfcf5f` |
| `exam-3-q40` | `2f41380596d9a581ca6fa8246cee25e9810e05d17b4ebd810afc95b4802c0684` |
| `exam-3-q42` | `42871cbb0a03cf3b30f635ab9a1fcfe7500f333f0ff395f4949dae28b2e96413` |
| `exam-3-q43` | `04e0b714525b23b9ff06216ed329d40831362fcfed7711c98435ccbdd94c6afd` |
| `exam-3-q45` | `0be6ce5a4bb4341d0367250448f849904fa7471c9073c20d9c141b0d229d2071` |
| `exam-3-q47` | `da0a9780834b4bcf3f8b7581fa2d515a861505bad060b811dbe793d0354a0632` |
| `exam-3-q50` | `e5be419a5f41a576ec624e0059131eb6996f1d50ff4873376b1e34a91f103f4d` |
| `exam-3-q52` | `a9b9bd1653a0e2fd8a8418ba6987aafa0de9eef05b77874890fe8a5a4e4519d1` |
| `exam-3-q56` | `e88996aa99a6f0d62f4dcd878884118751457c05af5a88a2a97866d599b4d4dc` |
| `exam-3-q59` | `fc32af18d5fece8ac7cc2bf9e3a694dd09b007c58adde2efc17176bbb29e4677` |
| `exam-4-q01` | `b3d9eb8fcc53ca55f383e662a37826636b1de0a882e05420b9a2f3a19c0088f6` |
| `exam-4-q04` | `722a820b21a0505da0d06a5eeb37378fdc87099a6395141f5b810a11d302fb98` |
| `exam-4-q05` | `34351a84f5ba5bc9e9781c428c348aaca3f51553a67578b3be54607c2862efbf` |
| `exam-4-q06` | `5874b7c8306f0954d5876727934a1766d5b994fcee937b922ddad41e8feb150b` |
| `exam-4-q07` | `4a9265583e56aafc71207c895948ced35e0d22ea542321e368f875314310ac23` |
| `exam-4-q09` | `0e41650f57e0fe792ca8b0b8a5ed5c46a204a8de6e6603ddb6152478dd160157` |
| `exam-4-q10` | `1cc374e4ab9320fe2c2f779e681afa804ca8355a4442fb7e5358ac42c14bee75` |
| `exam-4-q11` | `13bd24536c16a68b973561bc98cf93f1b9f60f87e541947fc10d9a94e0b54392` |
| `exam-4-q12` | `c95a30d30089496cfa23e9c5d91a2bf3b57d4a604f990440bca330298f743181` |
| `exam-4-q16` | `4d3014bafc6c2e3417373f5e0d54ac4393b1a98e3b6d0e67838b3574da341c67` |
| `exam-4-q17` | `4840e61d3922cb5a440f9125ea5cf740368ce0129154014fafb82d1fffe43ca2` |
| `exam-4-q23` | `6a4b2d26dff559040bf6b6752d86d6abf898a5a4bfd64d65abb79927d2a6dc52` |
| `exam-4-q27` | `20a0f039722143c0b1e1ef7c832de3d911d737807ffa02f845fc2bdd6cfa8aaa` |
| `exam-4-q30` | `abb3f52d03762d3361415c66efd07929c55770b08361f30a277a585255ae0451` |
| `exam-4-q32` | `0d580789f2dcc557450a89a7a918bb3c196ed9402d39cb81b7a6b8dbab817c6c` |
| `exam-4-q34` | `cdc89bb7270ca12056081e5ea690462496f1ca7d9555b2dc7a36e712a2e177a6` |
| `exam-4-q51` | `017857505e6eb10f5e4e4c51f0dcda656845ca9efcbda4fbde3b1eaeb894e95b` |
| `exam-4-q60` | `53e13e1fc1be943c687fa33657439f1d9eb4650997260108a660d356b543b3d0` |
| `exam-5-q03` | `1e33da8e01359026ad77c97c55f416f3c96e33c60b434da50635932653bed015` |
| `exam-5-q06` | `4392f465fd983236215109246b265539b35203f790e728422e5d56d8a448a255` |
| `exam-5-q07` | `27cf91f55c18fe7797a9409f04af2ee1be0e61a1cc1f415d3451199e8a75d273` |
| `exam-5-q12` | `a948fb685757b33ec071d22430c6faddff595d787b57d1d1a177fbbdf8436abb` |
| `exam-5-q14` | `bb418bcbee8658fd9b53b44c0b2f138f92cf906f0bbba2bec57be21a9a971a8d` |
| `exam-5-q18` | `baac57b6c8831f1db8646353285521ac6df6dd24bdeb97a81fd500da10dc1450` |
| `exam-5-q27` | `15ea0b813f80cc703f75764ac80b47d1b06a6ea96cc1a25a3ca001ee74fd2804` |
| `exam-5-q28` | `ce49e8c5c74366a30226cb61eeafa1f8594b1d663a16165469310f76973a48fe` |
| `exam-5-q29` | `0f73cf32ac1bf8983e452e34ce06999b4eb46da8ad4f7739eca34233ca85ef33` |
| `exam-5-q30` | `1a2b1798acc0428d791a92c441e51ad180a40aa5bfbc906cdc2103143b556739` |
| `exam-5-q32` | `7b3486468ff3f1222769dde37abb8222cab40c6ce87c616978bf327ad9a17c1a` |
| `exam-5-q34` | `425cc244eeba46c8eb534e2bd1b994eea293f77610a205af4669ed0cf3a62a50` |
| `exam-5-q36` | `6a7929b8f24ab86009f7646496c2eeddded77c33e824669781e1f2d530a1ff39` |
| `exam-5-q38` | `e45b66fc0cf2b1c2af6381b2a251f8704d856a1c9a3cfbd397ca28912f7eb5be` |
| `exam-5-q39` | `61060f056c3d084557aec53b19dff135a80e0cc0d540bdfa8248c227edb8a70e` |
| `exam-5-q40` | `218e0fc419bf0b168c363b9587c065e9f1ed6c89f699df17f8f95d32194da498` |
| `exam-5-q41` | `d9465700027e01be043b0325f99474f2e77acc790854496e4f0f591241a85d76` |
| `exam-5-q45` | `90e8231c0aa82e90a8a464f501542ea37bdb79db9ac2ec03b2fcfba28c956fe7` |
| `exam-5-q46` | `227e56569bd69ef4852f8e9e66d287452f29189f7bd5f0b0f6f5cf87417bb69f` |
| `exam-5-q50` | `d03b2c72b0c73fe6dcc3e62d22341e94f103c77f6a651090642c026c15eb56bf` |
| `exam-5-q59` | `fb93e9b183316f1c8dc6f24dc476f130aaaaf8925dc5d5408b5a42cf401aad7c` |
