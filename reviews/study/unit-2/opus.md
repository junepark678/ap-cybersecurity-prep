# Unit 2 bake-off verdict (#55): A `2540989` vs B `11e689a`

Judge: independent review sub-agent (ROOM-CLEAN). Inputs used: `gh issue view 55`, `git show <sha>:study/guides/unit-2.md`, the certified framework `specs/framework/unit-2.yaml` at `d85d58b`, repo docs and `tools/apcy`. Not opened: references, audits, `specs/ui`, other reviews, other agents' output.

Both candidates branch from `930a134` (same merge base); gates are run against `d85d58b` (see §6).

## 1. Blind answers (written before either answer key was opened)

Questions were extracted programmatically (script: only lines between the `Check yourself` heading and the next `**Answers**` / `### Answers:` / heading). Framework ids in brackets are the basis I used.

### Candidate A (22 questions)

**2.1**
- A1. **Consensus** — the only lever is "every other branch did it" (peer behaviour / social pressure) [2.1.A.5].
- A2. **Insider** (recruited by an outside group, motive greed). Deciding fact: the clerk already holds approved access; outside payment does not make the clerk a transnational criminal organization [2.1.B.3].
- A3. **Persistence** — re-entry without repeating the first break-in [2.1.C.4].
- A4. Without seeing the table: likelihood falls while severity (rework) is unchanged, so the combined rating falls (e.g. one step down on the likelihood-by-impact pairing). Severity alone does not change [2.1.D.3, D.6].
- A5. **Transfer** — a third party carries the burden [2.1.E.3].
- A6. IPS: **technical, corrective** (framework filing, not preventative). Camera: **physical, detective** [2.1.F.2, F.3].
- A7. **Policy/governance** group of the five-group (figure) grouping — acceptable-use policies sit there [2.1.G.4].

**2.2**
- A8. **Piggybacking** — the employee knowingly admits the visitor, having been deceived [2.2.A.2].
- A9. The clone inherits exactly what the legitimate holder's card is authorized for — the original card's authorizations bound the clone [2.2.A.6].
- A10. **Confidentiality** (restricting access to the space/papers) — copying is theft even though nothing is missing [2.2.B.4, 2.1.F.1].
- A11. Threat: the **flood/water (natural disaster)**. Vulnerability: keeping the terminal on a basement floor known to collect water. (Asset: the terminal.) [2.1.D.1, 2.2.B.1]
- A12. The token is low-value on its own but is a **foothold toward other staff rooms** — moderate risk is about onward access, which price ignores [2.2.C.3].

**2.3**
- A13. **Refuse**; never let someone use/enter on your badge; direct them to get a temporary/replacement badge through the proper channel [2.3.A.1].
- A14. **Clean desk** rule of the workstation security policy [2.3.A.2].
- A15. **Access control vestibule** (or turnstile) at that entry [2.3.B.5].
- A16. **Disable the USB ports** [2.3.B.6].
- A17. Gap = 9 − 6 = **3 minutes** of no power; the desk goes down (availability). Quotes must be compared on whether they close the gap (longer UPS runtime or faster generator pickup), weighed against cost and severity [2.3.B.7, B.8].

**2.4**
- A18. **Recorded** footage (not only live monitoring) lets the reviewer retrace the path after the fact [2.4.A.1, 2.4.C.1].
- A19. A **stationary** guard at that crossing (choke point) [2.4.B.4].
- A20. High traffic → constant false alarms → real alerts ignored. Better: a low-traffic/sensitive space such as a server room or a storage room [2.4.B.2].
- A21. (Baseline not seen.) Flag the **11 s** opening (8 s possibly, depending on the stated normal). Duration alone shows only that the door stayed open unusually long — consistent with piggybacking/tailgating, but it cannot say who or how many entered; confirm with camera footage [2.4.C.3].
- A22. Look at the **camera** view of the space at the alert time and confirm the movement matches the scheduled delivery (right place, time, authorized people) before closing [2.4.C.2].

### Candidate B (25 questions)

**2.1**
- B1. **Consensus** ("everyone else already moved"). Tempting wrong: **pretexting** (there is a cover story) or **authority** (caller implies IT role) — but the lever is peer behaviour; no deadline (not urgency), no shortage (not scarcity) [2.1.A.5].
- B2. **Insider**; deciding fact: the valid staff account (authorized access), recruited by outsiders, motive greed [2.1.B.3].
- B3. (b) **reconnaissance** → (c) **lateral movement** → (a) **evading detection** [2.1.C.1, C.2, C.5, C.7].
- B4. Threat: spring floods (natural disaster). Vulnerability: the computer sitting directly on a flood-reachable basement floor. Asset: the book-scanning computer (and its data/service) [2.1.D.1].
- B5. **Value of the target**, judged from the adversary's view and motive, which need not be money (e.g. visibility for a hacktivist or recognition for a script kiddie) [2.1.D.4].
- B6. **Quantitative** — a score on a fixed numeric scale [2.1.D.6].
- B7. **Transfer**; it does **not** lower likelihood — it moves the financial burden of impact [2.1.E.3, E.4].
- B8. (a) technical, **corrective**; (b) physical, detective; (c) **managerial**, function detective (it finds excess/stale access; corrective if it also removes it — the framework gives type only) [2.1.F.2, F.3].
- B9. **Device** group; the statement grouping lists **six** layers [2.1.G.4].

**2.2**
- B10. **Piggybacking**; deciding fact: the clerk knowingly lets them in (aware, deceived) [2.2.A.2].
- B11. **Tailgating** [2.2.A.3].
- B12. **Disruption of services** (service knocked out) → breaks **availability** [2.2.B.2, B.3, 2.1.F.1].
- B13. **Moderate** — little value itself (no data) but the unlocked case and staff-network connection make it a foothold toward other resources; not low because exploitation is easy and onward reach exists [2.2.C.3, C.4].
- B14. A **keylogger** on a port captures the unlock passphrase/user data (or malware drive; or theft/destruction removes the device and its service) — encryption does not cover these [2.2.B.5, C.1].

**2.3**
- B15. **UPS** keeps one computer running. Surge protector: guards against voltage spikes but supplies no power. Generator: feeds a whole building or set of critical devices [2.3.B.7, 2.3.A.2].
- B16. **Not letting anyone into a restricted area on your badge** [2.3.A.1].
- B17. **Disable USB ports** on the kiosk [2.3.B.6].
- B18. The **$300 cabinet lock first** — higher severity at far lower cost; rank by severity vs cost [2.3.B.8].
- B19. Records **which badge, which entrance, what time**; **turns away** an unauthorized badge [2.3.B.4].

**2.4**
- B20. Busy room → frequent false alarms → real alerts ignored. Better: server room / low-traffic sensitive storage [2.4.B.2].
- B21. Lobby: **stationary** (choke point). Parking lot: **patrolling** (exterior/perimeter, unpredictable, time pressure) [2.4.B.4].
- B22. Possible **piggybacking/tailgating** (or a propped door). Check camera footage at that time and who badged [2.4.C.3, C.1].
- B23. **Camera** on the closet to verify [2.4.C.2].
- B24. **Cameras, guards, motion sensors, employees** [2.4.A.4].
- B25. Coverage (how much it sees), angle, tampering risk, usefulness of footage there; common site: **entry/exit points** [2.4.B.1].

---

*Everything below was written after §1 was saved and both answer keys were read.*

## 2. Comparison with each answer key

| # | Q (short) | My blind answer | Guide key | Match |
|---|---|---|---|---|
| A1 | every other branch | Consensus | Consensus | ✓ |
| A2 | paid clerk | Insider | Insider | ✓ |
| A3 | way back in | Persistence | Persistence | ✓ |
| A4 | table, opportunity → unlikely | rating drops one step | Low (possible→unlikely, substantial column) | ✓ |
| A5 | third party pays | Transfer | Transfer | ✓ |
| A6 | IPS + camera | tech/corrective; phys/detective | same | ✓ |
| A7 | acceptable use | Policy/governance | same | ✓ |
| A8 | invented repair visit | Piggybacking | Piggybacking | ✓ |
| A9 | copied card | same reach as original | same, no extra rights | ✓ |
| A10 | photographed slips | Confidentiality | Confidentiality | ✓ |
| A11 | basement flood | flood = threat; placement = vuln | same | ✓ |
| A12 | cheap token | foothold → moderate | same | ✓ |
| A13 | lend badge | refuse; proper replacement route | same | ✓ |
| A14 | form face-up | Clean desk | Clean desk | ✓ |
| A15 | two per badge | Vestibule/turnstile | same | ✓ |
| A16 | kiosk drive | Disable USB | same | ✓ |
| A17 | 6 min UPS / 9 min gen | 3 min; compare on coverage | 3 min; price alone misleads | ✓ |
| A18 | retrace exit | Recording | Recording | ✓ |
| A19 | single guard, one crossing | Stationary at chokepoint | same | ✓ |
| A20 | reading-room alarm | false alarms; server room | same | ✓ |
| A21 | 7, 8, 11 s | 11 s (8 at cutoff, unseen rule); time alone ≠ who/how many | Only 11 (>8 rule); count/permission/awareness need other evidence | ✓ |
| A22 | alert during delivery | check camera vs authorized delivery | same | ✓ |
| B1 | "weekend crew all moved" | Consensus; wrong: pretexting/authority | Consensus; wrong: urgency/familiarity | ✓ (different, equally valid distractor) |
| B2 | paid volunteer | Insider; starts with access | same | ✓ |
| B3 | phase order | b recon, c lateral, a evading | same | ✓ |
| B4 | spring floods | flood / on-floor placement / computer | same (+data and service) | ✓ |
| B5 | worthless calendar | Value of target, adversary's view | same | ✓ |
| B6 | 7 on 1–10 | Quantitative | Quantitative | ✓ |
| B7 | notification insurance | Transfer; no | same | ✓ |
| B8 | IPS / camera / access review | (c) managerial, *detective* (hedged) | (c) managerial, **no function filed** | ✗ partial — key is the framework-faithful one; the stem invites a function the index never assigns |
| B9 | EDR | Device; six | same | ✓ |
| B10 | armful of donations | Piggybacking; knowingly | same | ✓ |
| B11 | never turns around | Tailgating | same | ✓ |
| B12 | pulled switch cable | Disruption of services; availability | same | ✓ |
| B13 | self-checkout | Moderate; foothold | same | ✓ |
| B14 | FDE desk-01 | keylogger / malware / theft | same | ✓ |
| B15 | UPS/surge/generator | UPS; others as stated | same | ✓ |
| B16 | answers piggybacking | Badging rule | same | ✓ |
| B17 | kiosk drive | Disable USB | same (+lock case) | ✓ |
| B18 | $300 lock vs $8,000 vestibule | lock first; severity vs cost | same | ✓ |
| B19 | card reader records | badge/entrance/time; refuses | same | ✓ |
| B20 | reading-room sensor | false alarms; server room | same | ✓ |
| B21 | lobby / parking lot | stationary / patrolling | same | ✓ |
| B22 | 38 s opening | piggyback/tailgate or innocent; camera | same (+nearby rejected badge) | ✓ |
| B23 | 02:10 alert | camera | camera | ✓ |
| B24 | four methods | cameras, guards, motion sensors, employees | same | ✓ |
| B25 | camera siting | coverage, angle, tampering, usefulness; ingress/egress | same | ✓ |

**Agreement:** A 22/22; B 24/25. Every key is correct against `specs/framework/unit-2.yaml`. My one miss (B8c) shows a stem problem, not a key error.

## 3. Gates (temporary archives of `d85d58b` with each candidate's files overlaid)

Archives: `git archive d85d58b`, then the candidate's `study/guides/unit-2.md` (plus B's `study/assets/*.svg`) laid over it. Those are the only files either candidate commit adds (`git show --stat`). Run with `uv sync --locked`, then `uv run python -m apcy.gates` (every line of `registry/gates.txt`), `ruff check .` and `pytest`.

| Gate | base | A | B |
|---|---|---|---|
| `apcy study lint` | pass | pass | pass |
| `apcy study coverage`, Unit 2 ids mapped | — | LO 15/15, EK 76/76 | LO 15/15, EK 76/76 |
| `apcy study run-examples` | pass | pass (no runnable blocks) | pass (2 `printf` blocks) |
| `apcy registry check` (namespace `study`: Pinecross Library, Mira Vale, mvale, desk-01, pinecross.test, 10.42.0.0/16) | pass | pass | pass |
| `apcy lint safety` / `lint style` | pass | pass | pass |
| `apcy dupes` | 0 items | 0 items | 0 items |
| all other gates.txt lines | pass | pass | pass |
| `ruff check .` | — | pass | pass |
| `pytest` | — | 1853 passed, 1 skipped | 1853 passed, 1 skipped |
| terms[] (232 terms) bold inside a key-terms block (own script) | — | 232/232 | 232/232 |
| words per topic (2.1 / 2.2 / 2.3 / 2.4) | — | 3,323 / 1,510 / 1,692 / 1,614 (≈8.5k) | 8,870 / 3,111 / 2,190 / 2,526 (≈18.7k) |
| SVG figures | — | none | 3 original SVGs (no marks, scripts, images or external hrefs) |

**Caveat:** the cross-bank duplicate criterion is passed only vacuously. The bank has 0 exam items at `d85d58b`, so no check-yourself question has been compared with an exam item. Re-run `apcy dupes` once exam items land.

## 4. Technical verdict per topic

### 2.1 Cyber Foundations
- **A, accurate.** The tactic table, five adversaries, six phases, the risk record, the four responses (its cost-effectiveness arithmetic checks out: $200 → $40, so $160 saved against $110 spent), type × function with IPS filed as corrective, and both layer groupings all match the index. The misclassification walk (unlikely → moderate where the answer should be likely → high) meets the acceptance criterion. Weak points:
  - (a) The six layers get one-line glosses ("network layer concerns connections…"). The index says only the names are given, and A never says so.
  - (b) A does not state the rule against converting between the two groupings. It only says to read the grouping the problem names.
  - (c) The phase worked example labels only 2 of the 6 phases. It is thin.
  - (d) A does not say that the framework supplies no likelihood × severity grid. It does label the grid as the library's own ("Other organizations can set different cutoffs"), so nothing is misattributed.
- **B, accurate and more explicit.** Its "Course rule" markers cover single-cue tactics, pretexting as one of the seven tactics, the fixed phase labels, lateral movement = privilege escalation, numeric-scale scores as quantitative, acceptance's two meanings, IPS as corrective, cameras as detective (no deterrent function), and the two groupings. It states outright that the course gives no grid for combining likelihood and severity. It has a full six-phase timeline, three risk examples (qualitative, quantitative at 6 × $450 = $2,700, misclassification ×4) and 15 contrasts. Issues:
  - (a) Line 280 and the 2.1 confusions say "every control has one of each" (a type and a function), but the grid and answer 8(c) give managerial controls no function. The guide contradicts itself.
  - (b) The avoid example ("a sign-up system that shows only first names") reads like mitigation unless phone numbers stop being collected.
  - (c) The scale words *rare*, *possible*, *unlikely*, *serious* and *minor* are used without being defined. A defines its scale fully.
  - (d) The 2.2 table maps the four compromise outcomes to CIA principles without labelling that mapping as an inference.

### 2.2 Physical Vulnerabilities and Attacks
- **A, accurate.** The awareness test for piggybacking vs tailgating is good, and the "counter shows two people → investigate further" row is excellent. Cloning's reach, the power forms, copying as a loss of confidentiality, and the high/moderate/low walk with the replacement-cost misclassification are all correct. Weak points: A presents "power disruption", "unlikely exploitation" and "control selection" as bold vocabulary, but the index's id-2 note says these are working labels, not framework terms. The four compromise outcomes are covered but never listed together as four.
- **B, accurate.** It has an explicit four-outcome table, flags the working labels as "our descriptive label", rates four situations (likelihood → impact → level) with three misclassification consequences, and adds the card-cloning "owner at home" clue. No errors found.

### 2.3 Protecting Physical Spaces
- **A, accurate.** A two-tier desk policy, a reader grant/deny trace, a power timeline (8-minute UPS against a 3-minute generator pickup, plus the 10-minute counter-case) and a $350 prioritisation budget. The privacy-filter caveat is correct. A never says that "deter" is not a fourth control function.
- **B, accurate.** A three-tier policy, rule → attack mapping, a mitigation plan with severity-vs-cost ranking, the UPS-vs-generator cost-effectiveness argument, and explicit "deter is not a function" and "card reader ≠ vestibule" contrasts. No errors found.

### 2.4 Detecting Physical Attacks
- **A, accurate.** The two uses of one camera, a placement table with the failure of each alternative, the locks/vestibules-not-detective caution, and a three-pass door-log reading. That reading uses a local > 8 s rule with an at-cutoff row and keeps tailgating and piggybacking apart. This is the strongest hands-on example in either guide.
- **B, accurate.** "Who noticed what", a floor-plan placement with an SVG, and a D3 log read via `printf` (the 38 s opening right after a denied badge, verified by footage). No errors found. Its check-yourself set is recall-heavy (Q5 and Q6).

**Cross-cutting.** Neither guide contradicts the framework index or its classification rules. A's layer glosses and its unflagged working labels sit closest to the line. B's "every control has one of each" is an internal inconsistency, not a framework contradiction, because 2.1.F.3 does say every control falls into a function.

**Unsupported claims (B only):** "the pair the exam most likes to test", "exam questions often hinge on…". A clean-room guide has no basis for statements about how often the exam tests something.

## 5. Scoring

| Criterion (weight) | A | B | Basis |
|---|---|---|---|
| Technical accuracy vs index (30) | 27 | 26 | A: layer glosses, unflagged labels. B: type/function self-contradiction, avoid example, undefined scale words, unlabelled CIA mapping |
| Acceptance criteria and classification call-outs (25) | 20 | 24 | B marks every common-usage difference and states the missing grid. A misses pretexting, deter, the camera's deterrent use and the no-conversion rule |
| Teaching: explanations, worked examples, confusions (20) | 16 | 18 | B has the full phase timeline and more contrasts. A has the stronger door-log and power examples but a thin phase example |
| Check-yourself and keys (15) | 14 | 12 | A: applied and scenario-based, 22/22. B: 24/25 with the trap stem 8(c) and more recall questions; its "tempting wrong answer" design is good |
| Scope, length, form (10) | 9 | 4 | A is on target (~1.5–1.7k words per topic, 2.1 larger) but has no figures and odd heading tags. B is 2–5× the target (2.1 ≈ 8.9k) and repeats key terms inline and in lists; its figures are a plus |
| **Total (100)** | **86** | **84** | |

## 6. Winner

**A (`2540989`), narrowly.** The two are almost level on content, and the decision comes from what each would cost to fix:
- A meets the length target and every gate, and its questions are the more exam-like.
- What B does better is mostly short call-outs, a table and figures. All of that ports into A cheaply.
- Bringing B down to the target length would mean cutting more than half of it, which is riskier than adding a few sentences to A.

If the orchestrator weights the call-out criterion above length, B is a defensible choice, provided it gets the B corrections below and is cut to about 9k words.

## 7. Corrections required on A before merge
1. **Six layers:** add "the framework names these six layers but does not describe what each contains". Mark the glosses as memory aids, or drop them.
2. **Groupings:** add "a question names its grouping; never convert one grouping into the other".
3. **Working labels:** mark power disruption, unlikely exploitation and control selection as our descriptive labels, not framework vocabulary (index note on id `2`).
4. **Risk grid:** add one sentence saying that the framework pairs likelihood with severity but supplies no grid, so the table is Pinecross policy.
5. **Missing call-outs:** pretexting is one of the seven tactics, not a separate attack type; cameras are detective, and the scheme has no "deterrent" function; perimeter barriers "deter", but deter is not a fourth function; phase names are fixed labels.
6. **Phase worked example:** extend it to all six phases, or add a second timeline. B's six-row table is the model.
7. **Unit heading tag:** retag `[coverage: LO-2.1.D, EK-2.1.D.1]` on the unit heading, or remove it. Also review the single-EK tags on the topic headings.
8. **Stems:** reword 2.2 Q2 ("Which rooms can the copy open?") and 2.2 Q3 ("Which of confidentiality, integrity or availability was lost?").

## 8. Useful ports from B into A
- The four-outcome compromise table (2.2.B.2), with its CIA column labelled as our mapping.
- The "Course rule" marker convention, which also gives the PR its list of common-usage differences.
- The six-phase incident timeline (2.1.C), and the B3 question format (order the steps and name each phase).
- The "name one tempting wrong answer and say why" question style (B1).
- The denied-badge-then-long-opening context clue (2.4.C.3), as a fourth pass in A's door-log example.
- The SVG floor plan of detective-control placement, and optionally the attack-phases figure. Both are original and free of marks.
- The quantitative risk record (6 × $450 = $2,700/yr) next to A's qualitative records, so that both result styles have a worked record.
- The "type and function are independent" and "card reader ≠ vestibule" contrasts.

## 9. Corrections for B (if B is chosen instead)
1. Change "every control has one of each" to "every control has a type; the framework gives function examples only for physical and technical controls". Reword stem 2.1 Q8(c) to add "or say if the course assigns none".
2. Avoid example: say the phone numbers are no longer collected at all.
3. Define the scale words the Pinecross examples use (rare, unlikely, possible, likely; minor, serious).
4. Remove the claims about exam frequency.
5. Cut to about 9k words. Merge each topic's "Key terms" list with the inline bold definitions, and trim the duplicated per-topic term lists (terms repeat across 2.2, 2.3 and 2.4).
6. Optional: replace the decorative `printf` blocks or drop them. The tables already meet the hands-on requirement.
