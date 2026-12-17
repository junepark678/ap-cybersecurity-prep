# Independent review of Unit 2 for issue 55

A is `2540989` (22 questions), B is `11e689a` (25 questions). Gate base is `d85d58b`. This is a clean-room content and tooling review. No external answer sources were used.

## Sealed first pass — 47 answers before either answer key

I extracted each topic from `git show <sha>:study/guides/unit-2.md` using the question heading and stopping before the answer heading. B places key terms between its questions and answers. That first extraction also showed the intervening glossary, which I removed from the saved question sets. I saw no answer keys. I consulted the certified framework and scope rules, and pulled pre-question case details for A's local risk and timing rules. The following is my pre-key record, in source order.

### A · 2.1

1. Consensus. The only leverage is that the other branches complied.
2. A recruited insider. The clerk already has authorized access and now misuses it for the outsider.
3. Persistence. The intruder can regain access to the same host.
4. Moderate falls to low. Keeping half a day of rework fixes the impact at substantial, and the unlikely row gives low at that column.
5. Transfer of the covered cost. The possibility of a cancellation remains.
6. IPS is technical and corrective under the course convention. The camera is physical and detective.
7. Policy/governance in the five-group scheme.

### A · 2.2

1. Piggybacking. The employee intentionally lets the visitor through after being deceived.
2. The clone can exercise only the permissions granted to the original, including any limits on doors and times.
3. Confidentiality. Taking a copy exposed the information while leaving the papers in place.
4. Floodwater is the threat. Placing the terminal at floor level where water routinely collects is the vulnerability.
5. It is an exposed foothold toward other assets, a moderate risk on these facts. Replacement cost misses that consequence.

### A · 2.3

1. Decline to lend the badge or let the worker enter on hers. Direct the worker to obtain a verified replacement or authorized temporary credential.
2. Follow the clean desk policy by securing the form out of sight.
3. Install a one-person turnstile or an access control vestibule that enforces individual authorization.
4. Disable the terminal's unnecessary USB or removable-drive ports.
5. Three minutes without backup. The desk could still restart and interrupt service. Quotes should cover the full startup delay at the actual load.

### A · 2.4

1. Retained recordings of the relevant route and exit, covering the day in question.
2. A stationary post at the single crossing into the staff area.
3. Normal visitors would trigger repeated false alarms. Use a normally empty equipment room where motion is unusual.
4. Only 11 seconds exceeds the local eight-second limit. The duration establishes an anomaly, without identifying who passed or proving an intrusion.
5. Match the alert time and location to video, the scheduled delivery, and the people authorized to be there. Seek confirmation if the evidence is unclear.

### B · 2.1

1. Consensus. The pitch relies on peers already doing it. Urgency would need a time limit or a consequence for delay, absent here.
2. Recruited insider. The volunteer has legitimate access independent of being paid to abuse it.
3. (b) reconnaissance, then (c) lateral movement, then (a) evading detection if the attacker removed the tool to hide traces. Tool removal by itself does not identify the actor.
4. Spring flooding is the threat. Keeping the computer directly on a flood-prone basement floor is the vulnerability. The scanning computer is the asset.
5. The target's value to the adversary. A public calendar may offer attention or disruption even if the library earns no money from it.
6. Quantitative under this framework because the score is on a numeric scale.
7. Risk transference. It shifts covered losses and has no inherent effect on breach likelihood.
8. (a) Technical, corrective. (b) Physical, detective. (c) Managerial. A review looking for inappropriate rights is detective. Actual revocation is corrective. A requirement to schedule reviews can also have a preventative purpose. The stem specifies no purpose or action for the review.
9. Device in the five groups. The statement names six layers.

### B · 2.2

1. Piggybacking, assuming the donation story is a ruse for unauthorized entry. The clerk knowingly admits the visitor.
2. Tailgating, because the follower goes unnoticed.
3. Power disruption causing service disruption and loss of availability.
4. Moderate, assuming a low-value station with an exploitable path into the staff network. The exposed case makes access plausible and the network connection gives it value as a foothold.
5. Someone could physically destroy the machine or disconnect its power. Encryption does not preserve service in those cases.

### B · 2.3

1. A UPS bridges the interruption immediately for the computer. A surge protector limits voltage spikes. A generator can supply longer backup to critical loads or a building once online.
2. Badging. Each entrant must use their own authorized credential. Do not let someone else in on yours.
3. Disable unused USB ports on the kiosk.
4. The $300 cabinet lock first, assuming each proposal effectively addresses the stated risk. It tackles the more serious exposure at much lower cost.
5. Record the badge identifier, the entrance or reader and the time of use. Deny an unauthorized badge.

### B · 2.4

1. Routine movement would trigger too many false alarms. Use a seldom-entered server room.
2. Stationary in the lobby if it is the chokepoint that needs constant observation. Patrol the parking lot to cover a wider area.
3. A door held open for 38 seconds may indicate piggybacking or tailgating, or an ordinary delay. Check synchronized footage and badge or authorization records before concluding.
4. Review camera footage from the closet at the time of the alert, and confirm who was authorized.
5. Cameras, security guards, motion sensors and watchful employees.
6. Weigh coverage, angle, vulnerability to tampering and whether the view will capture useful evidence of the activity. A common site is an entrance or exit.

## Verdict after opening the keys

**Choose A, 95/100. B scores 75/100.** Use A's teaching text, decision tables and checks as the base. B has useful diagrams and contrasts, but several of its conclusions exceed what the evidence supports. Both books cover the required IDs. Neither has been tested against a populated production bank.

I used the criteria in issue 55 to choose these weights. The issue gives no numerical scoring rubric. Content accuracy and practice quality carry the most weight. A through B line numbers below refer to the original guide blobs in the corresponding snapshots.

| Criterion | Available | A | B | Basis for difference |
|---|---:|---:|---:|---|
| Technical accuracy and classification | 35 | 34 | 25 | A handles uncertainty consistently. B mislabels a breach, a persistence example and the evidence needed for piggybacking. |
| Coverage, definitions and subsection tags | 15 | 15 | 12 | Both cover every ID and term. B omits EK tags in multiple subsections. |
| Worked examples, risk reasoning and application | 20 | 20 | 17 | A gives reproducible decisions with thresholds and costs. B has useful variety but several unstated assumptions. |
| Questions, answerability and feedback | 15 | 14 | 12 | A has two local lookups. B asks for an unspecified function and sometimes omits the deciding fact. |
| Teaching, independent wording and fit to length | 15 | 12 | 9 | A is concise but would benefit from a visual memory aid. B has excellent visuals alongside major repetition and one near-verbatim EK. |
| **Total** | **100** | **95** | **75** | **A wins.** |

### Answer comparison

I compared each numbered response above with its corresponding numbered key. A match means the substantive answer agrees. A qualified match means the intended result agrees with a stated assumption or caveat. It does not certify that a stem is unambiguous.

| Candidate and topic | Key lines | Matches | Qualified or partial |
|---|---|---|---|
| A 2.1 | 202–208 | 1–7 | None. Q4 moves from moderate to low under the local matrix. |
| A 2.2 | 297–301 | 1–5 | None. Q5 explains the onward route. |
| A 2.3 | 403–407 | 1–5 | None. Q5 gives a three-minute gap. |
| A 2.4 | 495–499 | 1–5 | None. Q4 flags 11 alone and reserves judgment about people. |
| B 2.1 | 572–580 | 1, 2, 4, 5, 6, 9 | Q3 and Q7 qualified. Q8 partly agrees. |
| B 2.2 | 784–788 | 2, 3, 5 | Q1 and Q4 qualified. |
| B 2.3 | 927–931 | 2–5 | Q1 qualified. |
| B 2.4 | 1095–1100 | 1–6 | Q4 assumes a view of the space, as in my answer. Check placement below. |

**A has 22 direct matches. B has 19 direct matches, five qualified matches and one partial match.** No intended answer requires reversing the framework classification.

- B 2.1 Q3 (404, 574) gives the intended b–c–a order. Specify that the attacker deletes their own tool to conceal entry. Routine defensive removal would look the same from the wording.
- B 2.1 Q7 (408, 578) correctly identifies transfer and unchanged likelihood. The key adds that impact is unchanged. Distinguish the underlying incident's harm from the library's net financial loss, which covered payments can reduce.
- B 2.1 Q8 (409, 579) agrees on both pairs for IPS and camera and on the managerial type of a scheduled review. I inferred a detective purpose for the review if it seeks excessive rights. The key correctly says the framework assigns no specific function here. Ask for the review's type only, or request the function only where the framework assigns one. Lines 280 and 312 make the current prompt especially confusing.
- B 2.2 Q1 (727, 784) needs an unauthorized visitor using the donations as a ruse. An actual invited donor could also be ushered in. Q4 (730, 787) needs a low-value, noncritical station with a credible onward path. Storing nothing locally does not establish the service's value.
- B 2.3 Q1 (884, 927) should specify immediate stored power while the generator starts. A running generator can also supply a single computer.

### Technical read by topic

**2.1 · Cyber Foundations**

- **A passes.** Lines 24–63 distinguish the seven pressures, insider access, motive and the six phases while leaving unsupported phases unknown. The two records at 86–108 justify likelihood and severity separately. Likely × severe is high. Possible × substantial is moderate. Wrongly treating a public event as unattractive to the adversary moves the first risk to moderate, hides the priority difference and can cost the event. The separate cost check at 126 correctly compares $200 and $40 in expected annual loss with $110 in first-year cost, leaving a $50 benefit. The control grid and separate groupings at 128–188 are sound. At 174, describe the glosses as memory aids for a name-only list and explicitly call it the six-layer statement grouping (EK 2.1.G.4).
- **B needs correction.** The phase timeline, high-risk record and $2,700 annual loss calculation (126–138, 194–205, 222–235) are helpful. Line 207 equates a large visitor count with many motivated adversaries. Line 270 turns conditional severity into expected loss without a frequency or time horizon. Give an explicit local estimate or keep the judgment qualitative. At 362–368, unauthorized entry already constitutes a physical breach. Encryption can still protect confidentiality even if equipment disappears. At 388, installing a backdoor to return to a second machine can establish persistence. Moving to that machine with greater rights is the separate lateral movement. At 105 add evidence the group operates across borders. At 382 give an explicit deadline and adverse outcome. See also Q8.

**2.2 · Physical Vulnerabilities and Attacks**

- **A passes.** The third doorway account at 228–230 is especially useful because it shows when the evidence cannot distinguish entry types. The credential limits, natural and human threats, power failures, copying, ports, physical loss and three risk ratings at 238–285 are sound. The separate lock beyond the corridor explains why the key is a foothold. The rarely used locked closet provides actual evidence of low likelihood.
- **B needs qualification.** The awareness rule, physical compromise examples and onward-risk cases are useful. Remove the blanket assumption about digital defenses at 584 and the unsupported exam-frequency claim at 618. At 628–631 explain that entering a room need not reveal data and destroying a machine can interrupt service without disclosing anything. At 695–699, make the low likelihood credible with inexpensive stock, restricted access or a history of rare loss. Exposure in a public lobby makes the inference weak. Add evidence of deception to 612 and 718 as well as Q1.

**2.3 · Protecting Physical Spaces**

- **A passes.** The policy tiers include an observable check (325–334), the reader decisions separate badge permission from actual passage (353–362), and the UPS table states the load and generator circuit assumptions (371–381). The $350 budget leaves $20 after $120 and $210, so adding the $30 lock would displace a higher priority. The checks test transfer to new facts.
- **B largely passes.** The tiered policy and costed plan (811–829, 850–871) connect to the prior topic. Change the absolute visibility guarantee at 806 and in the glossary to limited off-axis visibility. At 846 and 863–866 distinguish an overall risk rating from severity alone. At 870 the quotes and one prior incident support a preference, but do not quantify avoided loss over the same time period as costs. Add an estimate or describe this as an operational choice. Make the UPS question precise.

**2.4 · Detecting Physical Attacks**

- **A passes.** Placement, four methods, prevention versus detection, and corroboration are well taught. Lines 467–483 distinguish a normal range from a local alert threshold, handle equality, calculate both playback windows correctly and follow the shorter suspicious opening through a permission check and an awareness report. The loaded cart explains the longer one. At 426 explicitly say the guard is watching the live feed.
- **B needs correction.** The four methods, siting factors, and denial followed by a long opening are useful (939–989, 1018–1035). At 1036 holding the door for a uniformed person establishes deliberate assistance. It leaves authorization and deception unresolved. Add a security check and a statement from the badge holder before concluding piggybacking. The exterior D3 camera at 985 and 1038 cannot be assumed to see the closed closet's interior. Specify an interior view, another camera within the budget, or a guard check. The SVG depicts D3 opening directly into the public room while 685 places it on a staff corridor. The loading area lacks a drawn internal passage. Reconcile both before reusing that plan.

### Gate and coverage evidence

I used separate temporary `git archive` trees of `d85d58b` for the clean framework, scope, locked Python tooling, schemas, registry, guide/drill directories and the five production exam directories. I overlaid only each submitted guide and B's three SVG files. The base provides the Pinecross study registry. The candidate commits themselves add only the guide and, in B, figures. All verification used locked CPython 3.12.13 with uv offline. These are the issue's content checks, without unrelated repository checks. No checkout or GitHub writes.

| Topic | LO mapped, both | EK mapped, both | Terms defined, both | Questions A / B | Approx. words A / B |
|---|---:|---:|---:|---:|---:|
| 2.1 | 7/7 | 40/40 | 135/135 | 7 / 9 | 3,025 / 8,217 |
| 2.2 | 3/3 | 15/15 | 46/46 | 5 / 5 | 1,405 / 2,891 |
| 2.3 | 2/2 | 10/10 | 32/32 | 5 / 5 | 1,548 / 2,037 |
| 2.4 | 3/3 | 11/11 | 32/32 | 5 / 6 | 1,515 / 2,392 |
| **Unit** | **15/15** | **76/76** | **232 unique** | **22 / 25** | **7,493 / 15,537** |

Topic counts include repeated terms across topics. Words include headings, tables, questions, glossary, answers and code, with coverage annotations removed. The target permits extra length for 2.1. A's other three topics fit. Each topic in both guides includes worked cases and explicit corrected confusions. I checked the teaching-section tags independently from the coverage command and checked every required term as a bold entry, then read the definitions in context. A embeds definitions in short lists and tables. B groups them after the questions. All 20 A subheadings have both tags. In B, 23 of 56 headings at levels 3–4 have no EK tag, including common confusions, questions, glossary and answer sections. This is a subsection traceability issue despite full aggregate coverage.

| Command after `uv run apcy` | A | B |
|---|---|---|
| `study lint` | Pass | Pass |
| `study coverage` | Pass, verified Unit 2 | Pass, verified Unit 2 |
| `study run-examples` | Pass, 0 blocks | Pass, 2 output pairs |
| `registry check` | Pass | Pass |
| `lint safety` | Pass | Pass |
| `dupes --cross-bank --report-at 0.5 --fail-at 0.5` | Exit 0, no pairs | Exit 0, no pairs |
| Same with `--drills build/prompts` | 22 prompts loaded, 0 exam units | 25 prompts loaded, 0 exam units |

The framework specifies zero commands. The three hands-on entries (2.1.D.7, 2.2.C.2, 2.4.C.3) are satisfied by both guides' tables and worked cases. B's two commands print predetermined text. A has no figures, and the issue sets no figure minimum. B's three local SVG files parse and render legibly.

**Cross-bank acceptance remains untested against actual items.** The default tool reads YAML banks and skips guide Markdown. I exported each exact numbered question body as an option-free drill FRQ prompt, verified the nonempty bodies and counts, and reran at the issue's 0.5 cutoff. Every production exam directory on this base contains only a README. Zero possible comparisons means there is no measured maximum similarity or scenario-reuse evidence. Repeat with populated banks. Fixtures would be the wrong comparator.

**Original wording.** As a local editorial diagnostic, I compared individual guide lines with the certified Unit 2 EK paraphrases, lowercased and split into alphanumeric tokens. A has zero continuous matches of 10 or more tokens. B has 14, many involving standard terms. The 29-token run at B 972 tracks both sentences of EK 2.4.B.3 almost word for word. Rewrite that passage around the library's specific door choices. This check concerns the clean index only. It makes no inference about any external source.

### Corrections and useful ports for the winner

1. Keep A's risk matrix, physical-risk counterexample, power timeline, budget and corroborated door log. In A 195 replace “label risk” with “risk to the draft shelf labels” and name the row/column exercise. In A 490 restate the local rule if the question will be used apart from the guide.
2. Add the explicit name-only caveat at A 174 and live-feed detail at 426. A's description of the four compromise outcomes at 246–248 would be easier to recall as four numbered lines grouping theft and destruction together.
3. Port B's attack-phase diagram (113) with its skip arrow and, if space permits, its six-layer figure (329). Retain A's separate five-group table. Borrow the idea of a wrong-answer explanation from B 402 and the stolen-login distinction at 107. A brief local annual-frequency example like B 228–233 would complement A's matrix. Leave out the print-only commands and the current floor plan.
4. For the eventual PR, flag A's course conventions at 34 (main cue and urgency), 59 (lateral movement and privilege), 82 (numeric scales), 116–124 (four responses and residual risk), 148–153 (IPS corrective, IDS/SIEM and cameras detective), 174–188 (six names and five groups), 220–222 (awareness), 271–285 (physical risk levels), and 452–455 (locks and vestibules remain preventative). The library's risk matrix and timing threshold are illustrative local rules. No PR was inspected or edited.

### Evidence files

The first-pass record was saved before opening either key. Its SHA-256 is `728c3cf63609d7884c55517101440cfdf33794f0a4837b7ef2ca652546b0a337`.
