# Issue #24 freeze gate: independent review (Fable)

**Verdict: CHANGES.** Four findings, all small, plus one unmet acceptance criterion outside the blueprint files. Everything else passes.

- **Commit reviewed:** `c027bc3f12cc1cde9113ffa25dc302f05477e6f8` (`origin/main` at review time), read from a temporary `git archive` extract. No checkout file was edited and nothing was written to GitHub.
- **Room:** ROOM-CLEAN. Inputs were `blueprints/`, `specs/framework/`, `specs/exam-format.md`, `specs/scope-boundaries.md`, `specs/calibration.yaml`, `registry/`, `docs/drafting/`, the blueprint section of `docs/contracts.md`, and `tools/apcy` with its blueprint tests. I did not open `audits/`, `reviews/`, `specs/ui/`, discovery files or any outside reference.
- **Coverage statement:** this report covers every LO row of the LO × exam table: 79 rows, 300 Section I slots and 70 Section II criteria, each with a disposition in section 8.

## 1. Findings that block the freeze

Each finding is a pair of planned decisions that a student could answer the same way and that the blueprint does not separate. F1–F3 are on one form, so the student meets both in one sitting.

| # | Pair | Evidence | Smallest fix |
|---|---|---|---|
| F1 | Exam 3 Q09 and Exam 3 B(i) | Q09 is keyed on EK `4.2.B.4` (one common password across many accounts) and reads log lines forward. `frq-matrix.yaml` gives exam 3 `password_ek: 4.2.B.4`, and B(i) infers password spraying from the login log S4. The EK has a single fact, so there is no second facet to split on. Exam 3 is the only form whose 4.2.B slot uses its own form's password EK (E1 `4.2.B.2` vs `1.2.B.2`, E2 `.3` vs `.5`, E4 `.5` vs `.6`, E5 `.1` vs `.7`). | Swap `ek` and `concept` between Exam 3 Q09 and Exam 4 Q37. Exam 3 then asks about default-account exposure and Exam 4 about spraying exposure. I tried this in a scratch copy: `apcy blueprint check` passes, the 102 blueprint tests pass after regenerating the tables, and no count changes. It also removes watch item W-form-3. |
| F2 | Exam 1 Q58 and Exam 1 E(iii) | Same LO (5.6.B), same skill (3.B), same shape (`prioritize`), same direction (`remedy`); only the evidence carrier differs (Δ=1). Q58 rests on EK `5.6.B.2`, a single fact (critical data warrants closer monitoring), and E(iii) prioritizes a monitor for the queue from the policy clause that marks it critical. This is the same signature as the recorded Exam 2 Q25 / C(ii) pair, but README records no separation. | Either re-key Q58 to `5.6.B.3` (regulatory monitoring requirement; `5.6.B.2` stays covered by E3 Q21 and E5 Q55), or add a README line that fixes Q58 on which data set to monitor and E(iii) on which technique fits the observed file changes. |
| F3 | Exam 5 Q50 and Exam 5 C(ii) | Same LO (4.3.D), same skill (2.D), same shape (`choose`), same direction (`remedy`), Δ=1. Q50 chooses a service-specific source filter (EK `4.3.D.4`) and C(ii) describes a source-limited exception for one service. Both answers are "allow only this source to this service". No recorded separation. | Add a README line that gives Q50 a different rule decision from C(ii), for example narrowing an existing over-broad entry by destination service or protocol while C(ii) adds the missing allow, or change Q50's shape or direction. |
| F4 | Exam 1 Q10 and Exam 5 B(iii) | README says "Exam 5 B(iii) reserves the effect of distinct salts on equal passwords." Q10 lists EK `4.2.A.6` (identical passwords yield different stored digests) as a key basis, with direction `consequence`, the same direction as B(iii). A drafter of Q10 has contradictory inputs, which is stop rule 1 in `drafter-brief.md`. This is the same class as recheck 4, one exam over. | Drop `4.2.A.6` from Q10 and key it on `4.2.A.5` alone (which supplied password the system accepts), or scope the README sentence and state Q10's decision. Dropping the EK leaves batch coverage at 297 of 335 (88.7%). |

**Unmet acceptance criterion (not a blueprint defect).**

- **G1. Slot-change procedure.** `docs/drafting/` does not state how a slot change is requested after the freeze. The only text is "Ask for a slot change" in `drafter-brief.md` (stop rule 3) and the conform message in `drafted.py`. Neither names the issue, the decision-log line or the hash update that the criterion lists.

## 2. The five rechecked decisions

I judged each pair from the slot fields, the matrix and the EK text, then read the README resolution.

| Pair | Result | Reasoning |
|---|---|---|
| E1 Q54 / E1 E(iv) | **Pass** | Both rest on EK `4.3.B.1`. Q54 asks what removal does to a confirmed file. E(iv) asks how quarantine contains a file that stays on the device. The correct answer to one is a wrong answer to the other. |
| E2 Q25 / E2 C(ii) | **Pass** | Both rest on EK `4.4.D.2` and both are `locate` / `inverse` (Δ=1). The EK names two cues. Q25 uses time with every origin routine, and C(ii) uses origin inside normal hours, so each exhibit neutralizes the other's cue. Q25 needs the stated sign-in window in the set exhibit. |
| E4 Q53 / E4 B(ii) | **Pass** | Q53 (EK `4.4.D.2`) needs two conclusions about an online sign-in: the origin suggests theft and the timing rules out this exposure. B(ii) (EK `4.4.D.5`) explains why offline trials leave no login attempts. Different EKs, evidence and conclusions. |
| E4 Q54 / E5 B(iii) | **Pass** | Q54 now rests on EK `4.2.A.4` (collisions in retired digests). B(iii) rests on `4.2.A.6` (salts). Q54 also clears Exam 4 B(iii) and B(iv), which concern salt with length and the purpose of a stored verifier. The same reservation is broken elsewhere: see F4. |
| E3 Q51 / E4 A(ii) | **Pass** | Both rest on EK `3.5.E.1`. Q51 uses a lookalike spelling in one table row. A(ii) uses the same name advertised at once by two radio identifiers across two scans, with one radio stated in the scenario. A(i) separately needs the approved list in S2. |

## 3. Tool checks at the commit

Run in the extract with the locked environment.

| Command | Result |
|---|---|
| `uv run apcy blueprint check` | `ok (5 blueprint(s))`, exit 0 |
| `uv run apcy blueprint check blueprints/fixtures --index blueprints/fixtures/index.yaml --exams 2` | `ok (2 blueprint(s))`, exit 0 |
| `uv run apcy registry check` | `content lint passed`, exit 0 |
| `uv run apcy framework check` | `ok`, exit 0 |
| `uv run apcy frq gate` | three fixture FRQs pass, exit 0 |
| `uv run apcy guard` | clean-room guard passed, exit 0 |
| `uv run pytest -q tests/test_exam_plans.py tests/test_blueprint.py` | 102 passed |
| `uv run python tests/blueprint_tables.py` | README unchanged after regeneration |

SHA-256 of the blueprint files at this commit, for the tracker once the findings are closed (they will change with the fixes):

```text
28a99c54cd499ca04cae62aafef0c2477830e7874420308bce861268eace76c4  blueprints/exam-1.yaml
deb50f87ade724d5a23db4c5f3b610c9d07d96514c9511fa54963b1040046a2c  blueprints/exam-2.yaml
d1262d12a1167060937bde524aaf6a2279b8ef05f528b92f871acd46e8a72a17  blueprints/exam-3.yaml
be883a32b727d437d6fc54601377db890ec5f31d11258a27e33fcb3743d1d50a  blueprints/exam-4.yaml
64e0736b4720a17c95831bb4fb142affd09106fbd47514a9528138f9123dbc92  blueprints/exam-5.yaml
2e63a5ffe983720b7223c0c36d8fc250e7ef20b5c5d3a2a4c83a9a07236f2f5d  blueprints/frq-matrix.yaml
63246d4fea6e1a88837a3826a8b6917e428e5660bf495146b820f85c0a713257  blueprints/vocab.yaml
3b118a4c6089d64c542e7984de643c7377832225a07b366ea4184089785003d6  blueprints/README.md
7f0f4eb3efcfee7530f7a0fafc443242e9982dd741b42965efec00dadf78b5f6  registry/scenarios.yaml
```

## 4. Count tables

I recounted every Section I table with my own script from the five YAML files. All match README.

| Check | exam-1 | exam-2 | exam-3 | exam-4 | exam-5 | Rule |
|---|---|---|---|---|---|---|
| Units 1–5 | 6/10/14/14/16 | 6/10/14/14/16 | 6/10/14/14/16 | 7/10/13/14/16 | 6/10/14/14/16 | within ranges |
| Topics covered, min–max | 24, 1–5 | 24, 1–5 | 24, 1–5 | 24, 1–5 | 24, 1–5 | 24, 1–5 |
| Skill categories | 18/24/18 | 20/23/17 | 18/23/19 | 19/23/18 | 20/22/18 | 15–24, five different |
| Letters under 15% | none | none | none | none | none | none (3.B ≥ 1) |
| Easy/medium/hard | 16/29/15 | 14/32/14 | 16/29/15 | 14/31/15 | 15/29/16 | 15/30/15 ±2 |
| Hard by quarter | 3/3/5/4 | 3/3/4/4 | 3/3/5/4 | 4/4/4/3 | 4/4/3/5 | 3–5 |
| Demand | 20/20/20 | 20/20/20 | 20/20/20 | 20/20/20 | 20/20/20 | 20 each |
| Keys A/B/C/D | 15 each | 15 each | 15 each | 15 each | 15 each | 15 each |
| Longest run, runs of 3 | 2, 0 | 3, 2 | 3, 1 | 3, 2 | 3, 1 | ≤3, ≤2 |
| Periodic key patterns | none | none | none | none | none | none |
| In sets | 16 | 16 | 16 | 16 | 16 | 15–18 |
| AI output reviews | 4 | 3 | 4 | 4 | 4 | 3–6 |
| Inverse decisions | 4 | 3 | 14 | 18 | 16 | ≥3 |
| Planned seconds | 4,255 | 4,270 | 4,255 | 4,295 | 4,300 | ≤4,400 |
| Mean difficulty | 1.983 | 2.000 | 1.983 | 2.017 | 2.017 | ±0.1 of 2.000 |

Batch: 79 of 79 LOs used at least twice (13 twice, 22 three times, 15 four, 26 five, 3 six). 298 of 335 EKs are a key basis (89.0%). Key grids differ in 44–50 positions. 300 distinct concept labels. Every slot's EK belongs to its LO and every topic to its unit.

## 5. Starvation of higher-order skills (S1)

No topic is starved to the point of blocking. I compared each row's demand with the verb of its objective.

- Every objective whose verb asks for a choice, rating, evaluation, configuration or use has at least one application or judgment slot. The rating objectives (2.2.C, 3.1.C, 4.1.D, 5.1.C) and the choice objectives (2.3.B, 3.5.C, 4.4.B, 5.6.B) are judgment on almost every form.
- Fourteen objectives are recognition only: 1.1.A, 1.1.B, 1.2.B, 1.3.A, 1.3.B, 1.4.A, 2.1.A, 2.1.B, 2.1.F, 2.3.A, 4.1.A, 4.3.B, 5.2.B, 5.4.A. Thirteen have the verbs Recognize, Identify, Classify, Name, Distinguish or Explain, so this fits. The exception is 5.4.A (determine which key is needed), whose three slots are all recognition; Exam 4 D(i) covers it in Section II.
- The four named-only EKs in use (3.3.A.3, 5.4.C.1, 1.3.A.2, 5.3.B.3) are all recognition and easy.

Thin spots to watch, none blocking:

| Topic | Slots | Recognition / application / judgment | Note |
|---|---|---|---|
| 1.1 | 6 | 5 / 1 / 0 | The only topic with no judgment slot. The calibration sample places its three social engineering questions at application or judgment. |
| 5.3 | 9 | 7 / 1 / 1 | 5.3.B says Use a cipher; four of its five slots are recognition. |
| 1.3 | 6 | 5 / 0 / 1 | One judgment slot (E4 Q45). |
| 5.2 | 14 | 5 / 7 / 2 | Both judgment slots are on exam 1. |

By unit, recognition takes 19 of 31 slots in Unit 1 and about a third elsewhere. That follows from the fixed 20 recognition slots per form and is an R6 allocation, not a defect.

## 6. Sets, AI support, difficulty, clusters and Section I timing

- **Sets.** Five per form, 3–4 consecutive members, all inside 15–55, and five different layouts. Each form anchors a set on a log, a table and a prose exhibit. Every set spans at least two skill categories and no set uses one key letter. I read each set's members against its reserved exhibit and each can be answered from one exhibit of that kind. Four sets need care so that one member does not reveal another (W-set items in section 9).
- **AI support.** 4/3/4/4/4, always on a displayed exhibit. Exam 2 has only three, two of them in one set, and exam 3 has three in one set. That is plausible. Nine of the 19 carry skills 3.A or 3.C, whose statements do not mention AI; the tag describes the exhibit, so I accept it.
- **Difficulty.** Quarters hold 3–5 hard items. No recognition slot is hard and no judgment slot is easy. Exam 1 has no easy item before Q13 and three hard items in Q9–Q12. That meets the rule (first eight easy or medium) but is the steepest opening of the five.
- **Clusters.** 16 / 12 / 21 / 24 / 31 / 29 / 27 / 29 / 31 / 39 / 41, total 300, with 220 standalone and 80 in sets, and none above 45. A3.11 is 3.4 times A3.2, and A3.7 ranges from 2 slots on exam 2 to 8 on exam 3. Both are workable.
- **Timing.** 4,255–4,300 planned seconds leave 8–9 minutes of the 80. The 6,000-word budget is an assumption that README says to check after drafting; I agree.

## 7. Section II

All five plans meet the rules: one device, six row-numbered sources, parts A–E, 14 binary criteria, all five verbs, a Write criterion that needs a `chmod` command, skills limited to 2.A–2.D, 3.B and 3.D, and distinct devices, password variants, second attacks, firewall failures and permission tasks. Exams 4 and 5 use different splits and source mappings. Each plan cites all six sources.

| Form | Split | Criteria needing two or more sources | Most-cited source |
|---|---|---|---|
| 1 | 2/2/3/3/4 | 9 (one needs three) | S2, 9 criteria |
| 2 | 2/2/3/3/4 | 8 | S1, 10 criteria |
| 3 | 2/2/3/3/4 | 9 (one needs three) | S1, 9 criteria |
| 4 | 3/4/2/2/3 | 4 | S3 and S4, 4 each |
| 5 | 4/3/2/3/2 | 8 | S1, 8 criteria |

**Fifty minutes is feasible on every form**, on the README budget of 8 minutes to read, 2½ minutes per criterion and 7 to review. Each criterion asks for one fact, one explanation or one command. The risk is on exams 1, 2, 3 and 5, where 8–9 criteria need two sources, against 2 of 14 in the calibration sample. One hub table carries most of those, which keeps the reading load down, but the hub must stay short. I would time-solve exam 1 or 3 first.

Scope checks: exam 5 B(iii) asks only what distinct salts do to equal passwords, which is the taught part of salting. Exams 4 and 5 supply confirmed findings for offline attacks, since logs cannot show them. No plan needs a `not_taught` term.

## 8. Every LO row

Cells give question, demand/difficulty, skill, EK numbers and concept. A Section II criterion appears under each LO it cites.

| LO | Section I cells | Section II criteria citing the LO | Disposition |
|---|---|---|---|
| 1.1.A | E2 Q14 (rec/E, 1.A, EK 1) information-elicitation<br>E3 Q11 (rec/E, 1.A, EK 2) deadline-versus-threat | — | **OK.** Different EKs: the elicitation act (E2) and the intimidation/urgency contrast (E3). Row has no judgment slot (see S1). |
| 1.1.B | E1 Q15 (rec/E, 1.B, EK 2) fear-driven-compliance<br>E4 Q56 (rec/E, 1.B, EK 3) compressed-deliberation | — | **OK.** Fear (EK2) and urgency (EK3). E1 Q15 shares a transcript with Q16 (see W-set-1). |
| 1.1.C | E3 Q27 (rec/M, 1.C, EK 2) exposed-login-code<br>E5 Q35 (app/M, 1.B, EK 3) counterfeit-sign-in-loss | — | **OK.** Login code (EK2) and counterfeit page (EK3); neither uses the sample shape `infer`. |
| 1.2.A | E1 Q30 (app/E, 1.A, EK 2) atypical-login-cluster<br>E2 Q23 (app/M, 1.A, EK 1,2) guessing-warning-pattern | — | **OK.** Both inverse on EK2, but one log vs a comparison of sequences inside a set (Δ=2). E2 Q23 must key on the failure burst, because Q25 in the same set owns the time cue. |
| 1.2.B | E2 Q3 (rec/M, 1.B, EK 1) predictable-date-substitution<br>E4 Q8 (rec/M, 1.B, EK 2) dictionary-guess-source | E1 A(i) tailored-dictionary-guessing<br>E1 A(ii) target-specific-list-corroboration | **OK.** Pattern recipe (EK1) and tailored list (EK2). Cross-exam recurrence with E1 A(ii) on the same cue (W-x-1). |
| 1.2.C | E1 Q5 (rec/M, 2.B, EK 1) unique-passphrase-storage<br>E3 Q28 (jud/H, 2.C, EK 3) code-sharing-residual-risk<br>E5 Q36 (jud/M, 2.B, EK 2,3) personal-hints-and-second-factor | — | **OK.** Three practices: unique passphrase or manager, MFA residual risk, personal hints plus second factor. E5 Q36 sits beside Q37 in one set (W-set-2). |
| 1.3.A | E3 Q60 (rec/E, 1.A, EK 1) novel-tool-capability<br>E5 Q34 (rec/E, 1.A, EK 2) adversary-motivation | — | **OK.** Skill level (EK1) and motive (EK2, named-only, held at recognition). E3 Q60 is the opposite pole of sample Q17 under a different LO and passes the avoid test. E5 Q34 should use a non-financial motive because E5 Q10 keys on profit. |
| 1.3.B | E1 Q25 (rec/M, 1.A, EK 2) jammed-wireless-availability<br>E4 Q44 (rec/E, 1.A, EK 3) beacon-survey-activity | — | **OK.** Jamming consequence and war driving. E1 Q25 shares a log with Q24 (W-set-3). |
| 1.3.C | E2 Q51 (rec/M, 2.C, EK 3) vpn-observer-shift<br>E4 Q45 (jud/M, 2.B, EK 1,2) trusted-name-and-data-sensitivity | — | **OK.** VPN observer shift and name check plus data sensitivity. E4 Q45 leans on the brief's policy clause, which the index open point for 1.3.C.2 requires. |
| 1.4.A | E2 Q5 (rec/M, 1.A, EK 2) fluent-message-trust<br>E3 Q8 (rec/E, 1.B, EK 1) synthetic-voice-trust<br>E4 Q26 (rec/M, 1.A, EK 4) polluted-training-sources | — | **OK.** Three EKs: fluent phishing, voice clone, planted falsehoods. |
| 1.4.B | E1 Q17 (app/M, 2.A, EK 1) shared-secret-check<br>E4 Q25 (jud/M, 2.B, EK 4) independent-checks<br>E5 Q53 (rec/E, 2.A, EK 3) chatbot-disclosure-restraint | — | **OK.** Three EKs: code word, independent confirmation, no disclosure to chatbots. |
| 1.5.A | E1 Q39 (jud/H, 2.C, EK 1) proposed-access-restriction<br>E2 Q31 (jud/M, 3.C, EK 3) unreviewed-detection-rule<br>E5 Q18 (jud/M, 2.C, EK 2) code-review-accountability | — | **OK.** Three reviewer roles, one per EK: technician, detection engineer, programmer. All three are AI output reviews at judgment. |
| 1.5.B | E3 Q42 (rec/E, 3.A, EK 2,4) rapid-event-labeling<br>E4 Q1 (jud/M, 3.C, EK 3) automatic-response-delay<br>E5 Q22 (rec/E, 3.A, EK 1) event-volume-bottleneck | — | **OK.** Labeling speed, automatic response, event volume. |
| 2.1.A | E1 Q16 (rec/E, 1.A, EK 3) authority-claim<br>E3 Q29 (rec/E, 1.A, EK 2) fabricated-support-role<br>E5 Q38 (rec/E, 1.A, EK 6,8) scarcity-versus-urgency-effects | — | **OK.** Three tactics: authority, pretexting, scarcity against urgency. Recognition throughout, which matches the verb Identify. |
| 2.1.B | E2 Q17 (rec/E, 1.A, EK 3) authorized-insider-status<br>E4 Q27 (rec/E, 1.A, EK 2) cause-driven-motive<br>E5 Q10 (rec/M, 1.A, EK 5) organized-financial-motive | — | **OK.** Insider, hacktivist, transnational criminal organization. |
| 2.1.C | E2 Q28 (app/M, 1.B, EK 2,3) initial-foothold-sequence<br>E3 Q46 (app/M, 1.B, EK 4,5) persistence-versus-movement<br>E5 Q56 (app/M, 1.B, EK 6,7) missing-activity-records | — | **OK.** Three phase pairs with no shared EK. |
| 2.1.D | E1 Q57 (app/M, 1.D, EK 3,7) risk-register-completeness<br>E2 Q7 (jud/M, 1.C, EK 4) adversary-capability-weight<br>E4 Q24 (rec/E, 1.A, EK 1,2) threatened-intangible-asset<br>E5 Q33 (app/M, 1.D, EK 5,6) annual-operational-loss-record | — | **OK.** Write-up completeness, likelihood factors, asset and risk elements, quantitative loss. |
| 2.1.E | E2 Q42 (jud/H, 2.C, EK 4,5) retained-exposure<br>E4 Q60 (jud/H, 2.C, EK 2,6) activity-retirement-cost | — | **OK.** Mitigation with residual risk, and avoidance with cost-effectiveness. |
| 2.1.F | E3 Q18 (rec/E, 3.A, EK 3) corrective-versus-detective<br>E4 Q35 (rec/M, 2.A, EK 2,3) control-type-and-function | — | **OK.** Both touch EK3: E3 explains detective against corrective, E4 classifies table rows by type and function (Δ=2). README records the 3.A tag on E3 Q18. |
| 2.1.G | E1 Q43 (app/H, 2.C, EK 1,3) surviving-access-barrier<br>E3 Q24 (jud/M, 2.B, EK 2) complementary-controls | — | **OK.** Resilience after a bypass, and matching controls to threats. EK4 is unused, which avoids the six-layer and five-group conflict. |
| 2.2.A | E1 Q18 (rec/E, 1.A, EK 5) discarded-record-recovery<br>E3 Q35 (rec/E, 1.A, EK 2,3) assisted-entry-awareness<br>E4 Q31 (app/E, 1.A, EK 4) visual-observation-route<br>E5 Q1 (app/E, 1.A, EK 6) duplicated-badge-activity | — | **OK.** Four attacks, one each. E3 Q35 needs an exhibit that shows whether the badge holder was aware, per the scope rule. |
| 2.2.B | E1 Q49 (app/M, 1.B, EK 3) single-power-dependency<br>E2 Q19 (app/M, 1.B, EK 4,5) physical-copy-exposure<br>E4 Q33 (jud/H, 1.C, EK 1,3) outage-severity | — | **OK.** E1 and E4 share EK3 but differ in all three fields: trace a figure against prioritize a table. |
| 2.2.C | E1 Q40 (jud/H, 1.D, EK 1,2) open-records-room-rating<br>E2 Q34 (app/M, 1.D, EK 4) unlikely-low-value-loss<br>E3 Q55 (jud/H, 1.C, EK 1,3) secondary-access-foothold<br>E4 Q51 (jud/M, 1.D, EK 2) uncontrolled-entry-rating<br>E5 Q47 (jud/H, 1.D, EK 3) indirect-physical-risk | — | **OK.** High twice (document forward, justify inverse), low once, moderate twice (figure evaluate, table compare). No slot uses the sample shape `choose`. |
| 2.3.A | E2 Q53 (rec/E, 2.A, EK 2) clean-desk-requirement<br>E3 Q30 (rec/E, 2.A, EK 1) badge-training-objective | — | **OK.** Clean desk rule and training objective. |
| 2.3.B | E1 Q41 (jud/M, 2.B, EK 3,4) badge-and-cabinet-layers<br>E2 Q15 (jud/H, 2.B, EK 2,5) perimeter-and-entry-barriers<br>E3 Q36 (rec/E, 2.A, EK 5) single-person-passage<br>E4 Q34 (jud/M, 2.B, EK 7,8) standby-power-coverage<br>E5 Q25 (jud/M, 2.B, EK 1,6) removable-device-controls | — | **OK.** Five control families, no EK pair repeated except EK5 (E2 prioritize, E3 explain). |
| 2.4.A | E1 Q42 (rec/E, 3.A, EK 2) guard-intervention-cue<br>E3 Q10 (rec/E, 3.A, EK 3) motion-sensor-purpose<br>E4 Q50 (app/E, 3.A, EK 1) recorded-camera-coverage<br>E5 Q2 (rec/E, 3.A, EK 4) personnel-reporting | — | **OK.** Guards, motion sensor, cameras, employees: the four named methods once each. |
| 2.4.B | E1 Q23 (jud/H, 3.B, EK 1) tamper-resistant-sightline<br>E2 Q37 (jud/M, 3.C, EK 2) hallway-nuisance-alarms<br>E4 Q36 (jud/H, 3.B, EK 4) guard-coverage-plan<br>E5 Q16 (app/E, 3.B, EK 3,4) stationary-guard-at-vestibule-chokepoint | — | **OK.** Camera site, sensor site, guard deployment twice (table plan in a set, figure locate; Δ=3). |
| 2.4.C | E1 Q35 (app/M, 3.D, EK 3) abnormal-door-dwell<br>E2 Q6 (app/M, 3.D, EK 2) motion-alert-corroboration<br>E3 Q34 (app/H, 3.D, EK 1) camera-route-reconstruction<br>E5 Q8 (app/M, 3.D, EK 2) confirmed-motion-event | — | **OK.** Door dwell, camera route, and motion plus camera twice in opposite directions (E2 forward, E5 inverse). |
| 3.1.A | E1 Q22 (rec/M, 1.A, EK 2) switch-table-saturation<br>E2 Q2 (app/E, 1.A, EK 3) misdirected-name-record<br>E3 Q26 (app/M, 1.A, EK 4) broadcast-denial-signal<br>E4 Q58 (rec/M, 1.A, EK 1) false-address-binding<br>E5 Q39 (rec/M, 1.C, EK 2) broadcast-exposure | — | **OK.** MAC flooding twice (infer the attack, predict the exposure under 1.C), DNS poisoning, smurf, ARP poisoning. No `classify` on ARP. |
| 3.1.B | E1 Q32 (app/M, 1.B, EK 1) unfiltered-disruption-route<br>E2 Q33 (jud/H, 1.C, EK 3) exposed-switch-risk<br>E3 Q31 (app/H, 1.B, EK 6) unauthorized-access-point-path<br>E4 Q46 (app/M, 1.B, EK 7) exposed-wireless-payload<br>E5 Q26 (app/M, 1.B, EK 2) peer-device-reach | — | **OK.** Five different EKs. |
| 3.1.C | E1 Q31 (jud/M, 1.D, EK 3,6) low-yield-network-exposure<br>E2 Q10 (jud/H, 1.D, EK 1,4) traffic-integrity-rating<br>E3 Q52 (app/H, 1.D, EK 2,5) scanner-disclosure-record<br>E4 Q30 (jud/H, 1.D, EK 4) service-interruption-risk<br>E5 Q9 (jud/H, 1.C, EK 1,3) critical-segment-spillover | — | **OK.** Low, high integrity, moderate scanner record, high interruption with AI, lateral spillover. No `choose`. |
| 3.2.A | E2 Q32 (app/M, 2.D, EK 2) port-security-record<br>E3 Q48 (rec/E, 2.A, EK 3) remote-tunnel-policy<br>E4 Q49 (rec/E, 2.A, EK 4) wireless-policy-scope<br>E5 Q24 (rec/E, 2.A, EK 1) router-account-policy | E2 D(i) wireless-policy-and-encryption | **OK.** Switch, VPN, wireless, router policy once each. Split tunneling and EAP stay at recognition. E2 D(i) is a different policy from E2 Q32. |
| 3.2.B | E1 Q38 (rec/E, 2.D, EK 3) wireless-encryption-upgrade<br>E2 Q27 (jud/M, 2.D, EK 2) signal-footprint-adjustment<br>E3 Q50 (jud/M, 2.D, EK 1,3) beacon-and-protection-settings | E2 D(i) wireless-policy-and-encryption | **OK.** Encryption upgrade, signal footprint, beacon and protection settings. E2 Q27 and E2 D(i) share shape and direction but not EK or skill (W-form-8). |
| 3.3.A | E1 Q19 (rec/E, 2.A, EK 1) screened-subnet-role<br>E2 Q8 (rec/E, 2.A, EK 3) virtual-lan-recognition<br>E3 Q13 (app/M, 2.A, EK 2) subnet-boundary<br>E4 Q4 (rec/E, 2.A, EK 1,2) public-zone-versus-internal-segment<br>E5 Q3 (rec/E, 2.A, EK 2) subnet-breach-containment | E2 D(iii) separated-control-segment | **OK.** Screened subnet role, VLAN (named-only at recognition), subnet boundary, zone comparison, containment. |
| 3.3.B | E1 Q47 (jud/H, 2.B, EK 2,3) isolation-and-zone-policy<br>E3 Q33 (rec/M, 2.C, EK 1,2) restricted-cross-zone-impact<br>E4 Q32 (app/M, 2.C, EK 4) switch-port-limit<br>E5 Q21 (jud/M, 2.B, EK 3) distinct-zone-safeguards | E2 D(ii) sensor-zone-isolation | **OK.** Isolation with zone policy, cross-zone impact, port limit (EK4), distinct safeguards. |
| 3.4.A | E1 Q13 (rec/E, 2.A, EK 3) connection-state-awareness<br>E4 Q19 (jud/H, 2.C, EK 2,3) return-traffic-treatment<br>E5 Q48 (rec/E, 2.A, EK 4) application-inspection-capability | — | **OK.** Stateful, stateless against stateful, next-generation. |
| 3.4.B | E1 Q33 (app/M, 2.C, EK 1,3) outbound-service-decision<br>E2 Q54 (app/H, 2.C, EK 2) shadowed-outbound-deny<br>E3 Q15 (app/H, 2.C, EK 3) direction-and-service-match<br>E5 Q30 (app/H, 2.C, EK 1,2) first-applicable-rule | — | **OK.** Four table readings. E2 Q54 and E5 Q30 both rest on first match (EK2): predict the effect of a shadowed deny against evaluate which rule applies (Δ=2). No slot uses the sample shape `trace`. |
| 3.4.C | E2 Q60 (jud/M, 2.B, EK 3) all-internet-boundaries<br>E3 Q58 (jud/H, 2.B, EK 1,2) independent-zone-filters<br>E5 Q12 (app/H, 2.D, EK 3) uncovered-egress-path | — | **OK.** Internet boundaries twice (choose, locate a gap; Δ=3) and per-segment filters. |
| 3.4.D | E1 Q34 (jud/H, 2.D, EK 1,2) scoped-inbound-exception<br>E2 Q1 (jud/M, 2.D, EK 3) explicit-final-denial<br>E4 Q38 (app/H, 2.D, EK 1,2) required-source-boundary | — | **OK.** Scoped exception, final denial order, required source boundary. E1 and E4 share EKs 1 and 2 (choose remedy against justify inverse). |
| 3.5.A | E1 Q11 (rec/M, 3.A, EK 4) multi-device-correlation<br>E2 Q11 (rec/E, 3.A, EK 3) inline-automatic-blocking<br>E3 Q40 (app/E, 3.A, EK 2) passive-sensor-alert<br>E4 Q15 (rec/E, 3.A, EK 1) network-record-origin<br>E5 Q46 (rec/M, 3.A, EK 2,3) sensor-and-blocker-events | — | **OK.** SIEM, NIPS, NIDS, log origin, NIDS against NIPS events. No `classify`. |
| 3.5.B | E1 Q26 (jud/H, 3.C, EK 3,4) model-cutoff-misses<br>E2 Q56 (rec/M, 3.A, EK 1,2) high-volume-event-sorting<br>E3 Q23 (app/M, 3.A, EK 2,3) maliciousness-probability<br>E4 Q52 (jud/M, 3.C, EK 4) lowered-alarm-threshold<br>E5 Q58 (rec/E, 3.A, EK 3) model-score-interpretation | — | **OK.** Threshold twice (what a high cutoff misses, what lowering it costs), volume, probability, score reading. All five are AI output reviews. |
| 3.5.C | E1 Q45 (jud/H, 3.B, EK 2) clean-traffic-baseline<br>E2 Q47 (rec/E, 3.B, EK 1) fast-known-pattern-monitor<br>E3 Q7 (jud/M, 3.B, EK 3) critical-traffic-hybrid<br>E4 Q10 (jud/H, 3.B, EK 4) novel-threat-resource-fit<br>E5 Q28 (jud/M, 3.B, EK 2) baseline-suitability | — | **OK.** Four selection criteria; EK2 twice (clean baseline, steady-traffic fit) in different shape, evidence and direction. |
| 3.5.D | E1 Q2 (rec/M, 3.C, EK 3) investigation-fatigue<br>E2 Q36 (jud/H, 3.C, EK 1) peak-load-detection-lag<br>E3 Q56 (jud/H, 3.C, EK 2) detector-budget-tradeoff<br>E4 Q6 (app/M, 3.C, EK 4) silent-detector-warning<br>E5 Q14 (jud/H, 3.C, EK 1,3) alert-workload-reduction | — | **OK.** Fatigue, speed, cost, evasion, workload. No `compare`. |
| 3.5.E | E1 Q24 (app/M, 3.D, EK 2) local-radio-interference<br>E2 Q16 (app/H, 3.D, EK 4) switch-address-surge<br>E3 Q51 (app/M, 3.D, EK 1) deceptive-network-name<br>E4 Q39 (app/H, 3.D, EK 5) redirection-record-check<br>E5 Q27 (app/M, 3.D, EK 7) unusual-internal-scan | E2 A(i) wireless-jamming<br>E2 A(ii) interference-confirmation<br>E4 A(i) evil-twin<br>E4 A(ii) persistent-impersonation-signal-across-scans<br>E4 A(iii) repeated-radio-surveys | **OK.** Five different attacks in Section I. Recheck 5 passes. E1 Q24 recurs as E2 A(i) (W-x-2). |
| 4.1.A | E1 Q44 (rec/E, 1.A, EK 4) embedded-controller-exposure<br>E2 Q55 (rec/E, 1.A, EK 1) shared-service-role<br>E4 Q48 (rec/E, 1.A, EK 3) handheld-computing-role<br>E5 Q49 (rec/E, 1.A, EK 5) connected-appliance-role | — | **OK.** Embedded, server, mobile, IoT. Recognition throughout, which matches the verb Classify. |
| 4.1.B | E1 Q1 (rec/M, 1.B, EK 2) self-propagating-malware<br>E2 Q57 (rec/M, 1.A, EK 3) memory-resident-threat<br>E3 Q53 (rec/M, 1.A, EK 2) conditional-trigger-versus-encryption<br>E5 Q5 (app/E, 1.A, EK 1,2) disguised-software-indicator | — | **OK.** Worm, fileless, logic bomb against ransomware, trojan. E5 Q05 recurs as E3 C(ii) (W-x-5). |
| 4.1.C | E2 Q39 (app/M, 1.B, EK 1) unpatched-system-route<br>E3 Q49 (app/M, 1.B, EK 4) removable-media-autorun<br>E4 Q42 (rec/M, 1.B, EK 3) firmware-configuration-risk<br>E5 Q11 (app/H, 1.B, EK 5,6) unfiltered-service-access | — | **OK.** Unpatched system, autorun, firmware settings, reachable service. |
| 4.1.D | E1 Q21 (jud/M, 1.D, EK 1,3) remote-device-risk<br>E2 Q40 (jud/H, 1.D, EK 2) essential-node-likelihood<br>E3 Q3 (jud/M, 1.D, EK 4) limited-device-damage<br>E4 Q9 (jud/H, 1.D, EK 1,2) storage-extortion-severity<br>E5 Q17 (jud/H, 1.D, EK 2,3) sensitive-endpoint-rating | — | **OK.** Moderate, high, low, severity from a log, high against moderate. E3 Q03 must not hinge on an exposed legacy port, per the index open point. |
| 4.2.A | E1 Q10 (app/H, 2.C, EK 5,6) salted-verification-outcomes<br>E2 Q21 (app/E, 2.D, EK 1,4) retired-hash-replacement<br>E3 Q54 (rec/M, 2.A, EK 3) repeatable-digest-length<br>E4 Q54 (rec/M, 2.A, EK 4) deprecated-digest-collision-weakness<br>E5 Q31 (rec/M, 1.A, EK 2,3) collision-risk-conditions | E4 B(iii) salt-and-length-controls<br>E4 B(iv) stored-verifier-purpose<br>E5 B(iii) distinct-salts-equal-passwords-different-digests | **CHANGES.** **F4.** E1 Q10 is keyed on EK 4.2.A.6 in the consequence direction, which is the decision README reserves for E5 B(iii). The other four cells are distinct. Recheck 4 passes for E4 Q54. |
| 4.2.B | E1 Q28 (jud/M, 1.C, EK 2) service-lockout-limits<br>E2 Q44 (jud/M, 1.C, EK 3) reuse-across-accounts<br>E3 Q9 (jud/H, 1.C, EK 4) broad-guess-exposure<br>E4 Q37 (jud/M, 1.C, EK 5) default-account-exposure<br>E5 Q37 (jud/H, 1.C, EK 1) password-only-rights | E2 C(i) credential-stuffing<br>E3 B(i) password-spraying<br>E4 B(i) offline-dictionary-attack<br>E5 B(i) rainbow-table-attack | **CHANGES.** **F1.** E3 Q09 rests on EK 4.2.B.4, which is also the Section II password EK of exam 3. The other four cells are distinct and avoid their own form's FRQ variant. |
| 4.2.C | E1 Q37 (jud/M, 2.B, EK 2,3,6) independent-factor-pair<br>E2 Q30 (jud/M, 2.B, EK 3,4,6) possession-and-biometric-pair<br>E5 Q15 (rec/M, 2.C, EK 1,5) changed-location-acceptance | E1 B(ii) second-factor-and-throttling<br>E2 C(iii) independent-proof-of-possession | **OK.** Knowledge plus possession, possession plus biometric, location. E1 and E2 share EKs 3 and 6 (Δ=2). No `choose` or `classify`. |
| 4.2.D | E1 Q8 (app/M, 2.D, EK 5) lockout-threshold<br>E2 Q24 (app/M, 2.D, EK 4) history-window-setting<br>E3 Q14 (jud/M, 2.D, EK 1,2) length-and-complexity-policy<br>E4 Q21 (jud/M, 2.C, EK 3) predictable-replacements-under-mandatory-expiry<br>E5 Q41 (rec/E, 2.D, EK 2) minimum-length-compliance | E1 B(i) temporary-lockout-purpose<br>E1 B(ii) second-factor-and-throttling<br>E4 B(iii) salt-and-length-controls<br>E5 B(ii) exposed-account-reset-policy | **OK.** Lockout, history, complexity with length, maximum age, minimum length. E1 Q08 sits with E1 B(i) and B(ii) (W-form-1). |
| 4.3.A | E2 Q18 (rec/E, 2.A, EK 1) peripheral-use-policy<br>E3 Q6 (app/M, 2.D, EK 3) managed-installation-request<br>E4 Q55 (jud/H, 2.D, EK 2) password-policy-revision | E3 A(i) installation-approval-boundary<br>E3 A(ii) unapproved-plugin-impact<br>E3 C(iii) approval-plus-scanning | **OK.** Acceptable use, installation, password policy. E3 Q06 and E3 A(i) share EK 4.3.A.3 with different responses (W-form-6). |
| 4.3.B | E1 Q54 (rec/E, 2.A, EK 1) removal-deletes-confirmed-malicious-file<br>E3 Q22 (rec/E, 2.B, EK 1,2) known-malware-containment<br>E4 Q29 (rec/E, 2.A, EK 2) matching-signature-evidence | E1 E(iv) containment-by-quarantine<br>E3 C(iii) approval-plus-scanning | **OK.** Recheck 1 passes. E3 Q22 overlaps half of E3 C(iii) (W-form-6). |
| 4.3.C | E2 Q41 (jud/M, 2.B, EK 2) os-and-application-updates<br>E4 Q40 (app/M, 2.D, EK 1,2) security-update-status<br>E5 Q13 (jud/M, 2.C, EK 1) update-coverage-gap | — | **OK.** Update choice, update status record, coverage gap. |
| 4.3.D | E1 Q50 (jud/H, 2.D, EK 3,4) unauthorized-transfer-filter<br>E3 Q39 (app/H, 2.D, EK 1,2) host-priority-outcome<br>E5 Q50 (jud/H, 2.D, EK 4) service-specific-source-filter | E1 D(i) shadowed-deny<br>E1 D(ii) bound-the-general-allow<br>E1 D(iii) retained-printer-access<br>E2 B(i) overbroad-source-range<br>E2 B(ii) restrict-to-maintenance-range<br>E3 E(i) reversed-filter-direction<br>E3 E(ii) export-limiting-effect<br>E3 E(iii) outbound-protocol-constraint<br>E3 E(iv) unaffected-render-traffic<br>E4 E(i) incorrect-service-port<br>E4 E(ii) approved-destination-service<br>E4 E(iii) unrelated-service-rejection<br>E5 C(i) missing-allow-before-default-deny<br>E5 C(ii) limited-stockroom-exception | **CHANGES.** **F3.** E5 Q50 and E5 C(ii) are the same source-and-service-limited rule decision on one form. The Section I row is otherwise distinct, and the five firewall failures differ. |
| 4.4.A | E1 Q3 (app/M, 3.A, EK 1) prior-process-events<br>E1 Q48 (app/E, 3.A, EK 4) unexpected-service-entry<br>E2 Q26 (app/H, 3.A, EK 3,6) elevated-access-trail<br>E3 Q32 (app/M, 3.A, EK 5) known-malware-digest<br>E4 Q3 (app/M, 3.A, EK 1,2) system-event-indicator<br>E5 Q40 (app/M, 3.A, EK 6) expected-behavior-indicator | E1 E(i) ransomware<br>E1 E(ii) mass-file-change-timeline<br>E3 B(ii) multi-account-activity-monitor<br>E3 C(i) trojan<br>E3 C(ii) unexpected-background-process | **OK.** Six slots with six emphases. E1 Q03 and E1 E(ii) both trace a timeline, on different logs and in opposite directions. |
| 4.4.B | E1 Q14 (jud/M, 3.B, EK 1) low-memory-monitor<br>E2 Q52 (jud/H, 3.B, EK 2) fleet-monitoring-cost<br>E3 Q47 (jud/M, 3.B, EK 3) sensitive-endpoint-pair<br>E4 Q11 (jud/H, 3.B, EK 2) central-alerting-budget<br>E5 Q51 (jud/M, 3.B, EK 1) limited-local-capacity | — | **OK.** EK1 twice mirrored (E1 choose, E5 justify inverse), EK2 twice (E2 stem, E4 table; Δ=2, W-row-2), EK3 once. |
| 4.4.C | E1 Q12 (app/H, 3.C, EK 1) scanning-delay<br>E2 Q12 (rec/M, 3.C, EK 2) late-interception-value<br>E3 Q1 (jud/M, 3.C, EK 1) resource-contention<br>E3 Q12 (jud/H, 3.C, EK 3) signature-evasion-gap<br>E4 Q22 (rec/M, 3.C, EK 3) low-false-alarm-profile<br>E5 Q54 (jud/H, 3.C, EK 1,3) low-overhead-scan-tradeoff | — | **OK.** Six slots. E1 Q12 sits two questions from E1 Q14 on the fact the index states twice (W-form-2). |
| 4.4.D | E1 Q59 (app/M, 3.D, EK 3) rapid-multi-account-attempts<br>E2 Q25 (app/E, 3.D, EK 2) successful-login-outside-stated-hours<br>E3 Q25 (jud/M, 3.D, EK 1) single-account-failure-burst<br>E4 Q14 (app/H, 3.D, EK 4) default-login-burst<br>E4 Q53 (app/H, 3.D, EK 2) suspicious-origin-predating-reported-exposure<br>E5 Q32 (app/H, 3.D, EK 1,5) offline-guessing-risk-after-confirmed-hash-exposure | E1 A(i) tailored-dictionary-guessing<br>E1 A(ii) target-specific-list-corroboration<br>E2 C(i) credential-stuffing<br>E2 C(ii) anomalous-session-origin<br>E3 B(i) password-spraying<br>E4 B(i) offline-dictionary-attack<br>E4 B(ii) absence-of-login-attempts<br>E5 B(i) rainbow-table-attack<br>E5 B(ii) exposed-account-reset-policy | **OK.** Rechecks 2 and 3 pass. E5 Q32 shares an EK sentence with E5 B(ii) (W-form-5). E1 Q59 recurs as E3 B(i) (W-x-3). |
| 5.1.A | E1 Q51 (jud/H, 1.C, EK 3) shared-edit-disruption<br>E2 Q22 (jud/M, 1.C, EK 1) unencrypted-media-theft<br>E3 Q20 (app/H, 1.B, EK 3) unauthorized-edit-path<br>E4 Q13 (rec/E, 1.B, EK 2) excessive-administrator-reach<br>E5 Q6 (jud/M, 1.C, EK 3) illicit-read-severity | — | **OK.** EK3 three times with different targets (edit disruption, edit path from mode bits, read severity), plus unencrypted media and administrator reach. |
| 5.1.B | E1 Q46 (rec/M, 1.B, EK 7,8) excess-input-damage<br>E2 Q9 (app/H, 1.B, EK 5,6) persistent-script-effect<br>E3 Q44 (app/M, 1.B, EK 2) unchecked-input-boundary<br>E4 Q17 (jud/H, 1.C, EK 6) repeated-viewer-exposure<br>E5 Q19 (app/M, 1.B, EK 1,2) input-trust-assumption | — | **OK.** Overflow, stored script twice (effect under 1.B, repeat-viewer exposure under 1.C), unvalidated field twice in opposite directions. No `explain`. |
| 5.1.C | E1 Q9 (jud/H, 1.C, EK 1,2) sensitive-record-loss<br>E2 Q49 (app/H, 1.D, EK 3) restricted-data-risk<br>E3 Q5 (jud/M, 1.D, EK 4) low-sensitivity-file-rating<br>E4 Q23 (app/M, 1.D, EK 1) data-integrity-risk-record<br>E5 Q52 (jud/H, 1.D, EK 2) regulated-file-loss | — | **OK.** High twice (evaluate, justify), moderate, low, and a C-I-A record. |
| 5.2.A | E1 Q20 (jud/M, 2.B, EK 2) lifecycle-protection-pair<br>E2 Q48 (rec/M, 2.A, EK 3,5) handling-label-purpose<br>E4 Q20 (rec/E, 2.A, EK 4) sensitive-record-class | — | **OK.** Data states, handling labels, regulated record class. |
| 5.2.B | E2 Q13 (rec/E, 2.A, EK 1) key-management-policy<br>E3 Q16 (rec/E, 2.A, EK 2) web-protection-scope | — | **OK.** Cryptography policy and web application policy. |
| 5.2.C | E1 Q29 (jud/H, 2.B, EK 2,7) restricted-role-bundle<br>E3 Q41 (app/H, 2.C, EK 5,6) confidentiality-level-decision<br>E4 Q43 (rec/M, 2.C, EK 4) discretionary-owner-authority<br>E5 Q60 (app/M, 2.D, EK 1,3) rule-based-operation-condition | E2 E(ii) least-privilege-bound<br>E4 D(ii) custody-review-record<br>E5 A(iv) input-check-and-restricted-role<br>E5 E(i) inventory-role-assignment<br>E5 E(ii) application-versus-file-authority | **OK.** Four models once each. E5 Q60 is rule-based with shape `document`, so it clears sample Q03. |
| 5.2.D | E1 Q7 (app/M, 2.C, EK 2,3) effective-group-access<br>E2 Q59 (app/M, 2.D, EK 5,7) symbolic-execute-removal<br>E3 Q19 (app/M, 2.D, EK 2,3,6) proposed-mode-outcome<br>E4 Q2 (app/E, 2.D, EK 4) extended-permission-indicator<br>E5 Q45 (app/M, 2.C, EK 1,3) authorized-writer-class | E1 C(i) public-edit-exposure<br>E1 C(ii) queue-integrity-after-restriction<br>E1 C(iii) remove-other-write<br>E2 E(i) technician-group-membership<br>E2 E(iii) numeric-calibration-mode<br>E2 E(iv) retained-owner-editing<br>E3 D(i) missing-script-right<br>E3 D(ii) grant-owner-execute<br>E3 D(iii) unchanged-group-rights<br>E4 C(i) excess-private-key-readers<br>E4 C(ii) owner-only-key-file<br>E5 D(i) stock-edit-access-gap<br>E5 D(ii) add-group-write<br>E5 D(iii) unchanged-outsider-access | **OK.** Five readings with no `translate`. The five Write tasks differ. E3 Q19 and E3 D(iii) both state the effect of a mode change, on different commands (W-form-7). |
| 5.3.A | E1 Q27 (rec/E, 2.A, EK 1) ciphertext-state<br>E2 Q20 (rec/M, 2.C, EK 3) shared-key-search-effort<br>E4 Q28 (jud/M, 2.B, EK 2,4) shared-secret-handling<br>E5 Q23 (rec/M, 2.A, EK 5) chunk-processing-characteristic | — | **OK.** Ciphertext state, keyspace, shared key handling, block against stream. |
| 5.3.B | E1 Q6 (rec/M, 2.D, EK 4) select-file-decryption-operation<br>E2 Q4 (rec/M, 2.A, EK 2) invariant-block-size<br>E3 Q59 (rec/E, 2.A, EK 1) stored-file-aes<br>E4 Q59 (app/M, 2.D, EK 4) password-consistency-across-file-operations<br>E5 Q42 (rec/E, 2.A, EK 3) symmetric-tool-recognition | — | **OK.** Five different EK emphases. Four of five cells are recognition for a Use objective (see S1). |
| 5.4.A | E1 Q36 (rec/E, 2.A, EK 2,4) public-encryption-role<br>E2 Q43 (rec/M, 2.D, EK 3) private-key-custody<br>E5 Q7 (rec/M, 2.C, EK 1,2) recipient-key-requirement | E4 D(i) protected-recipient-secret | **OK.** Public key role, private key custody, recipient key requirement. E4 D(i) is on another form. |
| 5.4.B | E1 Q55 (app/E, 2.C, EK 1) binary-keyspace<br>E3 Q57 (jud/M, 2.C, EK 3,5) same-algorithm-strength<br>E4 Q47 (app/M, 2.C, EK 2) key-length-from-average-guesses<br>E5 Q4 (jud/M, 2.C, EK 4) hardware-speed-and-key-choice | — | **OK.** 2^n, same-algorithm comparison, 2^(n−1), hardware speed. |
| 5.4.C | E2 Q35 (app/M, 2.D, EK 3) public-export-artifact<br>E3 Q2 (rec/E, 2.A, EK 1) asymmetric-family-recognition<br>E4 Q7 (app/M, 2.D, EK 3) decryption-key-selection | — | **OK.** Export artifact, family recognition (named-only at recognition), key selection. |
| 5.5.A | E2 Q38 (jud/M, 2.C, EK 1,2) vendor-accountability<br>E3 Q4 (jud/M, 2.B, EK 1,3) protective-initial-settings<br>E5 Q20 (jud/H, 2.B, EK 1) development-stage-safeguards | — | **OK.** All three use EK1 with a different second idea: vendor accountability, secure defaults, development stage. |
| 5.5.B | E1 Q56 (rec/E, 2.A, EK 2) data-entry-checks<br>E3 Q43 (jud/H, 2.C, EK 1,2) unsafe-character-filtering<br>E4 Q41 (rec/M, 2.C, EK 2) rejected-untrusted-data<br>E5 Q57 (app/H, 2.D, EK 2) boundary-validation-change | E5 A(iv) input-check-and-restricted-role | **OK.** Four slots on EK2, the only substantive EK: purpose, adequacy of an AI fix, effect of rejection, a configuration change. Pairwise Δ≥2. No `choose`. |
| 5.6.A | E1 Q52 (app/E, 3.A, EK 1) audit-attribution<br>E2 Q45 (rec/E, 3.A, EK 2) why-decoy-access-is-unusual<br>E3 Q37 (app/M, 3.A, EK 3) digest-inventory-signal<br>E4 Q18 (app/H, 3.A, EK 1) audit-sequence-for-submission<br>E5 Q59 (rec/M, 3.A, EK 2) which-file-event-triggers-decoy-alert | E5 A(iii) live-query-event-review | **OK.** Attribution, decoy twice (why access is unusual, which event fires), digest signal, audit sequence (W-row-1). |
| 5.6.B | E1 Q58 (jud/H, 3.B, EK 2) high-value-data-monitoring<br>E2 Q50 (jud/H, 3.B, EK 3) classification-led-monitoring<br>E3 Q21 (jud/M, 3.B, EK 2) critical-file-review<br>E4 Q12 (jud/M, 3.B, EK 1) organization-wide-transfer-monitor<br>E5 Q55 (jud/M, 3.B, EK 1,2) affordable-integrity-monitoring | E1 E(iii) queue-integrity-monitor | **CHANGES.** **F2.** E1 Q58 and E1 E(iii) share LO, skill 3.B, shape `prioritize` and direction `remedy`. The other four cells are distinct. |
| 5.6.C | E1 Q53 (jud/M, 3.C, EK 3) unchanged-copy-blind-spot<br>E2 Q58 (jud/M, 3.C, EK 1,2) live-and-late-alerts<br>E3 Q45 (jud/M, 3.C, EK 2) immediate-review-benefit<br>E4 Q5 (app/M, 3.C, EK 1) decoy-notification-timing<br>E5 Q44 (jud/M, 3.C, EK 2) retrospective-review-limit | E5 A(iii) live-query-event-review | **OK.** Blind spot, live against late, immediate review, decoy timing, retrospective limit. |
| 5.6.D | E1 Q60 (app/M, 3.D, EK 1,3) baseline-digest-mismatch<br>E2 Q46 (app/E, 3.D, EK 3) modified-release-file<br>E3 Q38 (rec/M, 3.D, EK 1) unchanged-file-expectation<br>E4 Q57 (app/M, 3.A, EK 2) matching-digest-utility<br>E5 Q43 (app/H, 3.D, EK 1,3) change-window-between-last-match-and-first-mismatch | — | **OK.** A narrow objective. E1 Q60 (what a mismatch establishes) and E2 Q46 (which file) are the closest pair (W-row-3). |
| 5.6.E | E1 Q4 (app/M, 3.D, EK 3) excessive-request-length<br>E2 Q29 (app/H, 3.D, EK 1) suspicious-query-field<br>E3 Q17 (app/H, 3.D, EK 4) abnormal-path-evidence<br>E4 Q16 (app/M, 3.D, EK 2) client-script-alert<br>E5 Q29 (app/H, 3.D, EK 3) request-size-outliers | E5 A(i) sql-injection<br>E5 A(ii) non-data-query-markers | **OK.** Request length twice (locate forward, evaluate inverse), SQL markers, traversal, script tags. No `classify`. E2 Q29 recurs as E5 A(ii) (W-x-4). |

## 9. Watch items for drafting (not blocking)

These are close but separable. A README line for the same-form ones would cost little while the file is open for F1–F4.

**Same form.**

- **W-form-1.** Exam 1 tests lockout at Q08 (threshold), Q28 (online against offline), B(i) (purpose) and B(ii) (throttling), and second factors at Q37 and B(ii). The facets differ, but neither MCQ stem should state the purpose that B(i) asks for.
- **W-form-2.** Exam 1 Q12 (EK `4.4.C.1`) and Q14 (EK `4.4.B.1`), two questions apart, both resolve to "signature matching is lighter on weak hardware". The index notes this fact is stated twice. Q14 could key on the device that cannot run a local detector at all.
- **W-form-3.** Exam 4 Q14 (EK `4.4.D.4`) and Q37 (EK `4.2.B.5`) both show default-credential attempts in an event sequence. The F1 swap removes this.
- **W-form-4.** Exam 4 Q11 (EDR, table) and Q12 (DLP, stem), adjacent, both weigh a dearer organization-wide service against cheap local options. Give them different outcomes.
- **W-form-5.** Exam 5 Q32 lists EK `4.4.D.1`, whose second sentence (reset every affected account) is the answer to Exam 5 B(ii). Key Q32 on the silent log (`4.4.D.5`) and leave the remedy to B(ii).
- **W-form-6.** Exam 3 Q06 and A(i) share EK `4.3.A.3`; Q22 covers the scanning half of C(iii).
- **W-form-7.** Exam 3 Q19 and D(iii) both state the effect of a mode change. Exam 5 Q45 and D(i) both read write bits by class. The calibration sample has the same adjacency.
- **W-form-8.** Exam 2 Q27 and D(i) share shape and direction on 3.2.B; D(i) should not credit "reduce signal strength". Exam 2 Q44 (reuse) sits near C(i) (stuffing). Exam 5 Q57 gives half of A(iv).

**Same set.**

- **W-set-1.** Exam 1 Q15 (fear) and Q16 (authority) read one transcript. Pin each to a quoted line so the tactic has one answer.
- **W-set-2.** Exam 5 Q36 (add a second factor) and Q37 (what a password alone gives away) should not state each other's key.
- **W-set-3.** Exam 1 Q25 must be answerable without naming jamming, which is Q24's key. Exam 4 Q17 must not name the attack that Q16 infers.

**Same row or across exams.**

- **W-row-1.** 5.6.A: Exam 2 Q45 and Exam 5 Q59 query one decoy fact from two ends.
- **W-row-2.** 4.4.B: Exam 2 Q52 and Exam 4 Q11 both weigh per-device licences against an EDR service.
- **W-row-3.** 5.6.D: Exam 1 Q60 should key on what a mismatch establishes, since Exam 2 Q46 asks which file.
- **W-x-1 to W-x-6.** An attack that is one exam's Section II subject is a Section I slot on another exam: tailored list evidence (E4 Q08, E1 A(ii)), jamming (E1 Q24, E2 A(i)), spraying (E1 Q59, E3 B(i)), SQL markers (E2 Q29, E5 A(ii)), trojan process (E5 Q05, E3 C(ii)) and silent logs (E5 Q32, E4 B(ii)). I treat recurrence on a different form with a different exhibit as practice, not duplication. Vary the cue as README already does for the evil twin pair.

**Machine gate limit.** `test_planned_fingerprints_clear_the_duplicate_gate_across_both_sections` rejects only identical fingerprints. F2 and F3 differ in one field and pass it. A check for same-form pairs that share LO, skill, shape and direction would have caught both, and the recorded Exam 2 pair.

## 10. Acceptance criteria of #24

| Criterion | Status |
|---|---|
| Two independent reports name the commit reviewed | This report names it. The second report is outside my inputs. |
| Each report covers every LO row and says so | Met here: 79 rows, section 8. |
| No open finding remains | **Not met:** F1–F4. |
| `apcy blueprint check` passes at the frozen commit | Passes at `c027bc3f`. It must be rerun after the fixes. |
| Frozen hashes on the tracker and pinned by a test | Not present at this commit, as expected before a pass. No test pins blueprint hashes yet. Current values are in section 3. |
| `docs/drafting/` states how a slot change is requested after the freeze | **Not met:** G1. |
| No drafting issue has `status:in-progress` | Met. Read-only check of #25–#35 and #37–#41: all open, none carries the label. |
| Every self-gate merged and green on `main` | `validate`, `verify`, `blueprint conform`, `keys check`, `dupes`, `registry check`, `lint safety`, `lint style` and `frq check` all exist in the CLI at this commit. Core CI, Dupes gate, App CI and App browser tests completed with success on `c027bc3f`. |

## 11. What I did not check

- The second reviewer's report, any audit and any prior review, by instruction.
- Wording, independent solvability and real reading time, which need drafted items.
- Whether #36 belongs to the drafting set; it is not in the blocking list of #24.
