# Five-form blueprint freeze review for issue #24

**APPROVE** · Astra · Independent ROOM-CLEAN review  
**Reviewed commit** `30eaa04521eaa517f6514a2085b636a8e4dd12f4`  
**Open blueprint findings** 0 · **Disputed findings in this review** 0

I reviewed **every one of the 79 LO × exam rows individually**, including each absence, all 300 Section I slots, all 25 sets and all 70 Section II criteria. The plans at this SHA can serve as the drafting contract. The reservations in `blueprints/README.md` are material to this decision. In particular they specify which evidence determines several otherwise similar decisions. Preserve them alongside the YAML.

This verdict covers the design at the stated SHA. Actual answer uniqueness, reading times, leakage, display, scoring independence and adherence to the planned skills will need drafted material. The tracker record, second independent verdict, test pins, change procedure, drafting-issue status and production CI coverage belong to the orchestrator's gate. This report makes no claim to have closed #24 or authorized drafting.

## Evidence and method

I read the body of [issue #24](https://github.com/junepark678/ap-cybersecurity-prep/issues/24) and used a disposable `git archive` of the exact commit. I used the clean exam format, framework and skills, scope boundaries, calibration, drafting rules and contracts, the five plans, controlled vocabulary, FRQ matrix, plan notes and scenario pools. I consulted the repository's checks for how they enforce those rules. I used no outside material, originals, discovery material, audits or other review reports. I made no changes to the checkout or GitHub and drafted no exam content.

| Check in the archive | Result |
|---|---|
| `uv run --offline --frozen apcy blueprint check` | Passed, five plans using `specs/framework` |
| `uv run --offline --frozen pytest -q tests/test_exam_plans.py tests/test_blueprint.py` | 203 passed, including table regeneration equivalence, matrix projection, calibration exclusions, ownership, distinct decisions reserved by tests and the 370-record fingerprint check |
| `apcy blueprint check blueprints/fixtures --index blueprints/fixtures/index.yaml --exams 2` | Passed separately for the miniature batch |
| `apcy framework check` and `apcy registry check` | Both passed against the archived index and pools |

I independently regrouped the YAML by LO and topic, included the demand comments, compared the recorded skills, key patterns, EK bases, quarter loads and source usage, and checked the decisions against the actual LO and EK descriptions. I stripped away setting, names, addresses, numerical substitutions and option placement as reasons to call two decisions different. I looked for changes in what must be concluded, which evidence separates the possibilities and what would make the conclusion fail. A change of verb, exhibit format or direction alone earns no credit for novelty.

## Section I counts and feasibility

Every form has 60 slots in 80 minutes for 70% of the score. The single 50-minute device task carries the other 30%. The narrower allocations below are practice design choices under R6 and R3.

| Exam | Units 1–5 | Skills 1–3 | Unique LO / EK | Easy / medium / hard | Hard per quarter | Mean difficulty | Inverse | Planned seconds | Margin to 4,400 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 6/10/14/14/16 | 18/24/18 | 59/80 | 16/29/15 | 3/3/5/4 | 1.983 | 4 | 4,255 | 145 |
| 2 | 6/10/14/14/16 | 20/23/17 | 60/76 | 14/32/14 | 3/3/4/4 | 2.000 | 3 | 4,270 | 130 |
| 3 | 6/10/14/14/16 | 18/23/19 | 59/78 | 16/29/15 | 3/3/5/4 | 1.983 | 14 | 4,255 | 145 |
| 4 | 7/10/13/14/16 | 19/23/18 | 59/73 | 14/31/15 | 4/4/4/3 | 2.017 | 18 | 4,295 | 105 |
| 5 | 6/10/14/14/16 | 20/22/18 | 60/81 | 15/29/16 | 4/4/3/5 | 2.017 | 16 | 4,300 | 100 |

- **Coverage.** Every topic occurs 1–5 times per form. Exactly 13/22/15/26/3 LOs occur 2/3/4/5/6 times in the batch. The only within-form repeats are E1 4.4.A, E3 4.4.C and E4 4.4.D. Each pair uses different EKs. No EK is used twice in one form's MCQs. The union is 298/335 (89.0%), above 201 required. Of 474 same-LO MCQ pairs, 275 differ on two and 199 on three structural fields. Of these 474, 99 share at least one EK. Each still has a distinct decision as detailed below.
- **Skills.** Five distinct splits stay in 15–24. The smallest non-exempt letter share is E4 1.C at 3/19 (15.8%). The 3.B counts are 4/3/3/4/4. No category 4 appears. E3 Q18 assesses how a detective control reveals activity, a defensible 3.A. The 1.A and 1.C assignments in 4.2 assess collision risk and exposure. Both departures from suggested topic categories have a clear rationale. The four named-only uses are E2 Q08, E3 Q02 and E5 Q34/Q42. They stay at recognition.
- **Keys.** Every grid contains 15 each of A–D. The counts of three-letter runs are 0/2/1/2/1, with none longer, no forbidden repeating window for periods 2–6 and no uniform set. Distances for 12, 13, 14, 15, 23, 24, 25, 34, 35, 45 are 46, 44, 45, 49, 44, 46, 47, 47, 50, 50. The 284 free, 10 alphabetical and 6 numeric positions are plausible. E1 Q08/Q55, E2 Q24 and E4 Q47 can use ordered magnitudes, E3 Q40 and E5 Q05 numbered records. Keep numerical work manageable without a calculator. Never break natural order to preserve a key.
- **Pacing.** Every first eight is accessible or moderate. The batch mean is 2.000. The largest projected quarter is E2 Q31–45 at 1,130 seconds, under 20 minutes. E4 Q09–11 and Q17–19 each group three hard items, with relief between and after them. E5's final quarter has five hard items but the final three are lighter. These are credible distributions. The 50/70/95-second estimates leave 500–545 seconds in the actual section, but only 100–145 seconds below the internal cap. Check E4 and E5 early in timed review.
- **Reading.** Each form has 20 stem-only slots, 24 standalone exhibits and five shared exhibits for 16 slots. The budget is 60 × 68 + 24 × 55 + 5 × 120 = 6,000 words. This fits 5,500–7,000 and the 8% parity target, with 68 within the 45–75 prompt-and-choice average. This is an estimate. Count each shared exhibit once, keep shared prose within 150 words and check actual times and per-form totals after drafting.

## Topic demand

Each form has 20 recognition, 20 application and 20 judgment slots. The table gives batch counts in that order for all 24 topics.

| Topic | R/A/J | Topic | R/A/J | Topic | R/A/J | Topic | R/A/J |
|---|---|---|---|---|---|---|---|
| 1.1 | 5/1/0 | 2.2 | 2/5/5 | 3.4 | 2/6/5 | 5.1 | 2/6/7 |
| 1.2 | 3/2/2 | 2.3 | 3/0/4 | 3.5 | 8/8/9 | 5.2 | 5/7/2 |
| 1.3 | 5/0/1 | 2.4 | 3/6/3 | 4.1 | 8/4/5 | 5.3 | 7/1/1 |
| 1.4 | 4/1/1 | 3.1 | 3/7/5 | 4.2 | 5/4/9 | 5.4 | 4/4/2 |
| 1.5 | 2/0/4 | 3.2 | 4/1/2 | 4.3 | 4/3/5 | 5.5 | 2/1/4 |
| 2.1 | 9/6/4 | 3.3 | 5/2/2 | 4.4 | 2/12/9 | 5.6 | 3/13/9 |

No topic is limited to recall. **1.1 is the thinnest** with one application and no judgment. E5 Q35 needs a trace from message to loss, and E3 Q27 asks for direct recognition of a consequence under skill 1.C. Keep the consequence specific and avoid reducing Q35 to naming a tactic. The narrow introductory scope supports this mix. Topic 1.3 has one real tradeoff at E4 Q45. Topic 5.3 has the handling choice at E4 Q28 and the operation trace at Q59. Preserve both. Topics 1.5 and 2.3 have no application labels but four judgments apiece. No per-topic minimum for each demand is specified. Skill category and difficulty are independent of demand.

## Exhibits, AI reviews and ownership

| Exam | Log / configuration / document / command / figure | Sets in order | AI output review positions |
|---|---|---|---|
| 1 | 13/10/8/5/4 | 15–17, 24–26, 32–34, 40–43, 51–53 | 21, 26, 39, 59 |
| 2 | 14/8/10/4/4 | 17–19, 23–26, 31–33, 39–41, 48–50 | 31, 33, 56 |
| 3 | 13/10/8/5/4 | 19–21, 27–29, 34–36, 42–45, 50–52 | 23, 42, 43, 45 |
| 4 | 12/10/9/5/4 | 16–18, 25–27, 33–36, 44–46, 53–55 | 1, 16, 30, 52 |
| 5 | 14/9/8/5/4 | 18–20, 26–28, 35–38, 43–45, 49–51 | 18, 27, 32, 58 |

All five layouts differ. Each has one four-member and four three-member sets, all consecutive within 15–55. Each set has at least two skill categories and one owner. Every form uses a log, a configuration or table and a document among its sets. The exhibit counts are within two of target. All 19 AI slots require displayed output. The concentration in E2 and E3 is acceptable because the unit of counting is a decision. The following distinctions make the shared stimuli feasible.

- **E1.** The callback memo can separate pressure, asserted authority and verification. The radio log needs distinct observed, controlled and independently verified events for Q24–26. The boundary table needs separate exposure, outbound verdict and inbound exception evidence. The facilities brief can separate entry risk, layered controls, observation and surviving protection. The file audit can separate editing impact, attribution and an unchanged copy. The other AI decisions examine a risk row, a lost access requirement and the scope of an alert.
- **E2.** Separate an insider's status, permitted media and actual reach. In the sign-in set isolate failure timing, policy history, out-of-hours success and privilege escalation. In the AI switch review keep detection omissions separate from the risk of physical port access and the policy record. The rollout has distinct exploitability, criticality and update-coverage decisions. The storage terms distinguish the purpose of labels, the risk record and the applicable monitoring clause. Q56 must display the model's actual event sorting.
- **E3.** The listing permits independent mode, edit-path and transfer-coverage checks. Keep immediate code exposure distinct from residual policy risk and the invented pretext. Separate physical route, awareness of entry and passage control. The AI triage memo is the densest shared prose. Q42 deals with labeling, Q43 with cleaning while retaining valid data, Q44 with an independent unchecked path and Q45 with avoidable loss. Q23 separately matches probability to event. The inventory can separate wireless settings, suspicious spelling and scanner disclosure.
- **E4.** Keep the model's script alert, repeated viewer impact and submission history distinct. Verification, source pollution and motive are separate decisions in the advisory. The overnight table can serve outage, backup coverage, implementation type and patrol allocation. Travel evidence can separate scouting, selection and data exposure. The incident notice divides chronology, digest retirement and password custody. Q01, Q30 and Q52 separately evaluate automated response, risk documentation and threshold tradeoffs.
- **E5.** The application review needs separate requirements for AI-proposed code, trust assumptions and development safeguards. Keep the switch's peer path, scan alert and stable baseline independent. The sign-in report supports capture path, protective choices, account reach and persuasive cues. Use separate file evidence for the change interval, reporting deadline and writer class. Distinguish appliance role, allowed service and local resources. Q32 tests an unsupported all-clear and Q58 interprets the model's score.

The sets most in need of leakage checks are E1 Q24–26, E2 Q31–33, E3 Q27–29 and Q42–45, E4 Q16–18 and E5 Q35–38. Solve each with neighbors hidden, then check that no neighboring option gives away a conclusion.

**Cluster sizes in A3.1–A3.11 order** are 16, 12, 21, 24, 31, 29, 27, 29, 31, 39, 41. The first nine own 220 standalones by topic. A3.10 owns 12 documents and 39 questions, A3.11 owns 13 technical exhibits and 41 questions. All are below 45. A3.5 and A3.11 each carry 14 hard slots. Give their technical evidence and independent solves particular attention. A shared exhibit remains with one owner, so the largest two assignments are workable. All five pools are populated and distinct from study and fixtures. I checked case-insensitive names across fields and actual address-block intersection. All five matrix hosts are registered.

## LO-by-exam disposition

Each row below is an individual decision about fit and distinctness. Q numbers identify Section I slots. A(i) through E(iv) identify the Section II criteria in the indicated exam. A criterion using two LOs appears in both rows, for 83 LO assignments covering 70 unique criteria. A dash means no assignment in either section. The cells describe the evidence or decision that separates the assignments. The following sections address the closest pairs in more detail.

| LO | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 | Disposition |
|---|---|---|---|---|---|---|
| 1.1.A | — | Q14 requested disclosure | Q11 deadline or threat | — | — | Pass |
| 1.1.B | Q15 fear driving compliance | — | — | Q56 lost deliberation time | — | Pass |
| 1.1.C | — | — | Q27 exposed approval code | — | Q35 counterfeit sign-in path | Pass |
| 1.2.A | Q30 unfamiliar device at normal volume | Q23 short-interval failure comparison | — | — | — | Pass |
| 1.2.B | A(i) targeted guessing, A(ii) evidence of personalization | Q03 predictable date pattern | — | Q08 source of targeted guesses | — | Pass |
| 1.2.C | Q05 unique secrets and storage | — | Q28 residual exposure after code sharing | — | Q36 personal hints and second factor | Pass |
| 1.3.A | — | — | Q60 skill from tool creation | — | Q34 evidence of vengeance | Pass |
| 1.3.B | Q25 availability during controlled interference | — | — | Q44 beacon survey | — | Pass |
| 1.3.C | — | Q51 observer changes with VPN | — | Q45 name and sensitivity tradeoff | — | Pass |
| 1.4.A | — | Q05 misleading fluency | Q08 voice impersonation | Q26 polluted training material | — | Pass |
| 1.4.B | Q17 agreed verification phrase | — | — | Q25 independent corroboration | Q53 sensitive prompt disclosure | Pass |
| 1.5.A | Q39 required access lost | Q31 missed detections under proposal | — | — | Q18 unmet code requirement | Pass |
| 1.5.B | — | — | Q42 speed of event labeling | Q01 response delay | Q22 human volume bottleneck | Pass |
| 2.1.A | Q16 claimed authority | — | Q29 fabricated reason for contact | — | Q38 scarcity and urgency effects | Pass |
| 2.1.B | — | Q17 existing authorized access | — | Q27 cause-driven action | Q10 organized cross-border profit | Pass |
| 2.1.C | — | Q28 reconnaissance to foothold | Q46 persistence or movement | — | Q56 missing records after action | Pass |
| 2.1.D | Q57 register completeness | Q07 capability and likelihood | — | Q24 intangible asset | Q33 annual loss entry | Pass |
| 2.1.E | — | Q42 retained exposure | — | Q60 cost of retiring activity | — | Pass |
| 2.1.F | — | — | Q18 detection mechanism and corrective role | Q35 implementation type at fixed function | — | Pass |
| 2.1.G | Q43 barrier remaining after bypass | — | Q24 complementary controls by threat | — | — | Pass |
| 2.2.A | Q18 discarded material | — | Q35 awareness of entrant | Q31 observation path | Q01 duplicate badge activity | Pass |
| 2.2.B | Q49 shared power dependency | Q19 physical copying opportunity | — | Q33 compare outage severity | — | Pass |
| 2.2.C | Q40 severity of direct access | Q34 low value and low likelihood | Q55 reachable assets past a barrier | Q51 evidence supporting high rating | Q47 incremental harm of onward reach | Pass |
| 2.3.A | — | Q53 desk policy | Q30 badge training | — | — | Pass |
| 2.3.B | Q41 cabinet and badge layers | Q15 perimeter and entrance | Q36 single-person passage | Q34 standby coverage and cost | Q25 removable device safeguards | Pass |
| 2.4.A | Q42 guard intervention cue | — | Q10 motion detection function | Q50 camera coverage | Q02 staff reporting | Pass |
| 2.4.B | Q23 sightline and tampering | Q37 nuisance alerts | — | Q36 patrol staffing and exterior coverage | Q16 continuous guard at convergence | Pass |
| 2.4.C | Q35 unusual door dwell | Q06 judge entry from motion and video | Q34 reconstruct route | — | Q08 match confirmed event by time and zone | Pass |
| 3.1.A | Q22 switch table saturation | Q02 false name record | Q26 broadcast denial signal | Q58 false address binding | Q39 disclosure from broadcasting | Pass |
| 3.1.B | Q32 disruption through missing filter | Q33 exposed switch risk | Q31 unauthorized access point path | Q46 wireless payload exposure | Q26 peer access from compromised device | Pass |
| 3.1.C | Q31 difficult low-yield exposure | Q10 integrity loss rating | Q52 scanner disclosure evidence | Q30 service interruption entry | Q09 spillover into critical segment | Pass |
| 3.2.A | — | Q32 switch policy record, D(i) wireless rule | Q48 remote tunnel policy | Q49 scope of wireless policy | Q24 router login policy | Pass |
| 3.2.B | Q38 encryption upgrade | Q27 signal footprint, D(i) encryption under site policy | Q50 beacon and protection combination | — | — | Pass |
| 3.3.A | Q19 public resource role | Q08 VLAN recognition, D(iii) locate mapped control segment | Q13 public–private paths with roles hidden | Q04 relative protection of public zone | Q03 extent of subnet protection | Pass |
| 3.3.B | Q47 isolation plus zone policy | D(ii) impact on mapped sensor zone | Q33 general cross-zone impact | Q32 port address limit | Q21 safeguards for differing zone needs | Pass |
| 3.4.A | Q13 state awareness | — | — | Q19 return traffic comparison | Q48 application inspection | Pass |
| 3.4.B | Q33 outbound service verdict | Q54 ineffective later outbound denial | Q15 infer traffic from direction and service | — | Q30 controlling first match | Pass |
| 3.4.C | — | Q60 full perimeter coverage | Q58 independent filters by zone | — | Q12 uncovered outbound path | Pass |
| 3.4.D | Q34 inbound service and destination port | Q01 final denial after exceptions | — | Q38 justify source limit at fixed service | — | Pass |
| 3.5.A | Q11 correlate multiple devices | Q11 inline intervention | Q40 reporting-only event | Q15 record origin | Q46 attribute paired alert and block | Pass |
| 3.5.B | Q26 confirmed misses at cutoff | Q56 high-volume sorting | Q23 match label and probability | Q52 lower cutoff under alarm budget | Q58 meaning of a score under given rule | Pass |
| 3.5.C | Q45 verified clean interval | Q47 hybrid coverage for critical service | Q07 peak speed and current signatures | Q10 novel threat with cost cap | Q28 stability within tolerance | Pass |
| 3.5.D | Q02 investigator fatigue | Q36 loss attributable to missed attack | Q56 deployment cost tradeoff | Q06 traffic behind timing gap | Q14 workload reduction | Pass |
| 3.5.E | Q24 affected zone and inference limit | Q16 address surge, A(i) radio diagnosis, A(ii) confirmation method and site | Q51 deceptive spelling | Q39 redirection evidence, A(i) unauthorized radio, A(ii) recurrent concurrence, A(iii) survey plan | Q27 unapproved scan alert | Pass |
| 4.1.A | Q44 embedded controller | Q55 shared service role | — | Q48 handheld role | Q49 connected appliance | Pass |
| 4.1.B | Q01 self-propagation | Q57 memory residence | Q53 trigger versus encryption | — | Q05 disguised software evidence | Pass |
| 4.1.C | — | Q39 unpatched route | Q49 removable media autorun | Q42 firmware access risk | Q11 reachable unfiltered service | Pass |
| 4.1.D | Q21 remote authentication exposure | Q40 likelihood at essential node | Q03 low impact device | Q09 severity from extortion log | Q17 sensitive endpoint comparison | Pass |
| 4.2.A | Q10 saved salt and verifier for one account | Q21 replacement algorithm | Q54 fixed digest length | Q54 reason for retirement, B(iii) salt selection, B(iv) storage rationale | Q31 collision conditions, B(iii) equal passwords under different salts | Pass |
| 4.2.B | Q28 residual loss with exposed hashes | Q44 spread of harm from reuse, C(i) exposure-to-login match | Q09 risk after factory credential change, B(i) confirmed common guess across accounts | Q37 remaining risk after spray, B(i) offline list | Q37 rights exposed by password alone, B(i) precomputed match | Pass |
| 4.2.C | Q37 pre-access order and factor quality, B(ii) additional factor with throttling | Q30 distinct factor kinds, C(iii) remaining possession requirement | — | — | Q15 effect of location change | Pass |
| 4.2.D | Q08 threshold by policy, B(i) lockout purpose, B(ii) combined response | Q24 history window | Q14 length and complexity | Q21 predictable replacement under expiry, B(iii) length control | Q41 record minimum length, B(ii) reset duty | Pass |
| 4.3.A | — | Q18 peripheral policy | Q06 request route, A(i) approval boundary, A(ii) install impact, C(iii) approval and scanning | Q55 manager custody revision | — | Pass |
| 4.3.B | Q54 removal effect, E(iv) quarantine effect | — | Q22 action after confirmed match, C(iii) separate gaps covered by two controls | Q29 evidence of signature match | — | Pass |
| 4.3.C | — | Q41 OS and application coverage | — | Q40 update status record | Q13 exposure after incomplete deployment | Pass |
| 4.3.D | Q50 unauthorized transfer control, D(i) shadowing, D(ii) narrow broad allow, D(iii) retained printer use | B(i) excessive range, B(ii) restrict maintenance origin | Q39 host placement, E(i) reversed direction, E(ii) export impact, E(iii) protocol constraint, E(iv) unaffected traffic | E(i) service port defect, E(ii) approved destination, E(iii) unrelated rejection | Q50 narrow service for correct source, C(i) missing exception, C(ii) authorized source allowance | Pass |
| 4.4.A | Q03 prior processes, Q48 unexpected service, E(i) ransomware, E(ii) file change timeline | Q26 elevation trail | Q32 known malware digest, B(ii) account monitor, C(i) disguised installation, C(ii) anomalous process | Q03 system event indicator | Q40 expected behavioral evidence | Pass |
| 4.4.B | Q14 license coverage | Q52 feasible local resource use | Q47 critical endpoint priority | Q11 central alerting cost | Q51 no viable local detector | Pass |
| 4.4.C | Q12 scan latency by deadline | Q12 value of late intervention | Q01 host contention, Q12 evasion gap | Q22 false alarm profile | Q54 remaining preventable harm | Pass |
| 4.4.D | Q59 narrow alert scope, A(i) targeted pattern, A(ii) personalization evidence | Q25 time anomaly, C(i) stolen pair reuse, C(ii) origin anomaly | Q25 one-account burst, B(i) multi-account pattern and audit finding | Q14 default credential burst, Q53 anomalous origin before exposure, B(i) offline list evidence, B(ii) visibility limit | Q32 limits of AI all-clear, B(i) precomputation evidence, B(ii) exposed account set | Pass |
| 5.1.A | Q51 disruption from shared editing | Q22 unencrypted media loss | Q20 edit path through rights | Q13 admin reach | Q06 severity of illicit reading | Pass |
| 5.1.B | Q46 excess input and damage | Q09 persistence to later browser | Q44 missing type check | Q17 repeat viewer impact | Q19 evidence of client trust | Pass |
| 5.1.C | Q09 property and severity at fixed likelihood | Q49 restricted record risk | Q05 support for low rating | Q23 integrity risk entry | Q52 likelihood at fixed high impact | Pass |
| 5.2.A | Q20 data state and safeguard pair | Q48 handling label purpose | — | Q20 sensitive data class | — | Pass |
| 5.2.B | — | Q13 key management policy | Q16 web security policy scope | — | — | Pass |
| 5.2.C | Q29 least privilege role bundle | E(ii) limiting policy clause | Q41 mandatory level decision | Q43 discretionary authority, D(ii) custody record | Q60 rule-based condition, A(iv) restricted role after failed check, E(i) inventory role, E(ii) application and file authority | Pass |
| 5.2.D | Q07 group access, C(i) public edit, C(ii) queue integrity, C(iii) remove other write | Q59 symbolic execute removal, E(i) technician membership, E(iii) numeric rights, E(iv) retained owner edits | Q19 proposed mode outcome, D(i) missing right, D(ii) owner execute, D(iii) unchanged group | Q02 ACL marker, C(i) excess readers, C(ii) owner-only file | Q45 infer writer class, D(i) edit gap, D(ii) group write, D(iii) unaffected outsiders | Pass |
| 5.3.A | Q27 ciphertext state | Q20 search effort | — | Q28 shared secret handling | Q23 fixed chunks | Pass |
| 5.3.B | Q06 select decryption operation | Q04 block size invariant | Q59 stored-file protection | Q59 password continuity | Q42 recognize tool | Pass |
| 5.4.A | Q36 sender's encryption key | Q43 private key custody action | — | D(i) consequence of disclosing recipient secret | Q07 paired key for recovery | Pass |
| 5.4.B | Q55 count possible keys | — | Q57 strength within algorithm | Q47 length from average guesses | Q04 hardware speed and choice | Pass |
| 5.4.C | — | Q35 identify public export | Q02 family recognition | Q07 select private artifact from operations | — | Pass |
| 5.5.A | — | Q38 vendor accountability | Q04 initial protective settings | — | Q20 safeguards during development | Pass |
| 5.5.B | Q56 purpose of checks | — | Q43 preserve valid data during cleaning | Q41 consequence of rejection | Q57 processing boundary, A(iv) validation plus role limits | Pass |
| 5.6.A | Q52 access attribution | Q45 why decoy access is suspicious | Q37 log support against trusted baseline | Q18 reconstruct submission | Q59 event that trips decoy, A(iii) query-event monitoring | Pass |
| 5.6.B | Q58 gaps across regulatory classes, E(iii) queue integrity after alert | Q50 apply classification clause | Q21 transfer reach across owners | Q12 criticality at equal cost | Q55 affordable integrity check | Pass |
| 5.6.C | Q53 unchanged copy blind spot | Q58 alert versus later report | Q45 harm still avoidable | Q05 match prompt decoy notice | Q44 scheduled check deadline, A(iii) live review opportunity | Pass |
| 5.6.D | Q60 rename invariant plus separate mismatch | Q46 identify changed release file | Q38 Zsh option | Q57 utility for different shell | Q43 bound change time by digest sequence | Pass |
| 5.6.E | Q04 single request field limit | Q29 suspicious query chronology | Q17 path evidence | Q16 script alert | Q29 component-specific size evidence, A(i) database attack, A(ii) markers against permitted data | Pass |

## Closest decisions and why they clear

I counted 43 MCQs sharing an LO with at least one FRQ criterion on their own form, or 77 same-form MCQ–criterion pairs. There are 369 such pairs across all forms and 263 pairs of criteria sharing at least one LO, counting each pair once. The overlap is intentional curriculum coverage. No row requires five versions of the same decision. I used the reservations in `blueprints/README.md` under “Distinct decisions across sections” and “Separating related decisions” as well as the slot fields.

### Mirrored knowledge and within-form separation

The eleven mirrored EK groups checked by `tests/test_exam_plans.py` occupy at most one MCQ per form each. They cover endpoint resource cost, network detection speed, critical assets, digest baselines, subnet isolation, novel-attack misses, central service cost, default logins, credential reuse, offline attempts and false alarms. I also checked the facets used by the broader EKs and the six pairs allowed in five other groups.

- **E1 Q08/Q28** distinguish implementation by duration and class from relative loss when offline trials bypass both policies. B(i) owns the online lockout mechanism. B(ii) combines the pattern and policy with an independent factor. Q37 already supplies the two kinds in every proposal, so it hinges on timing, recall, guessability and copying. Q12 needs relative scan speed against a deadline, Q14 license coverage.
- **E2 Q01/Q54** distinguish placing an explicit fallback below required exceptions from assessing traffic that a fixed earlier permit leaves unaffected by a later denial. Neither requires an access-restoring swap. E5 Q30 identifies the controlling match. E1 D(i) requires a recorded connection and rule precedence, followed by a bounded repair and a continuity check. E2 Q36 concerns loss from a confirmed miss, Q47 the combined methods, Q52 headroom for a viable local detector.
- **E3 Q43/Q44** separate preserving valid data during cleaning from tracing a missing type check in a different path. Q01 concerns host slowdown, Q07 peak throughput, Q12 missed signatures, Q21 transfer coverage and Q47 priority by endpoint value. Q13 locates a zone by paths, Q33 recalls containment. Q39 assigns a disjoint local restriction to a host with direction given. E(i) needs the transfer record to find reversed direction. This keeps the calibration exclusion intact.
- **E4 Q21/Q55** separate the behavioral cost of expiry from custody under the revised manager policy. Q54 deals with efficient collisions, B(iii) with salt and length, B(iv) with the purpose of storing verifiers. Q06 concerns speed, Q10 new threats under a cost limit, Q11 centralization expense, Q12 data criticality and Q22 false alarms.
- **E5 Q10/Q34** distinguish classifying organized activity for profit from locating evidence of vengeance with no organization or profit clue. **Q19/Q57** distinguish evidence of reliance on client checks from enforcing a different field specification at the right stage. A(iv) uses the role's remaining limits when validation fails. Q14 addresses workload, Q51 inability to run a detector and Q54 loss still preventable.

### Other cross-form and cross-section checks

- **Authentication evidence.** E1 Q30 uses an unrecognized device, E2 Q23 compares live bursts and E3 Q25 evaluates the strength of one account's failure sequence. E1 Q59 narrows a model claim to the account group the records support. E3 B(i) additionally requires independent confirmation that the same candidate was used. E4 Q37 begins after confirmation and assesses remaining accounts. E2 Q25 takes an unusual time at a routine origin, C(ii) takes an unfamiliar origin at a routine time, and E4 Q53 requires the anomaly and exclusion of a later disclosure as its cause. E2 Q44 estimates spread without sign-ins. C(i) needs both exposure and attempts. Q30 distinguishes factor kinds, C(iii) explains why the recorded possession check still matters.
- **Offline and stored evidence.** E1 Q10 uses one account's saved salt before comparing candidate results. E5 B(iii) requires a cross-account comparison. E4 B(ii) explains the visibility limit for a confirmed incident. E5 Q32 critiques an AI conclusion from the log's coverage and an exposure, with offline activity possible but unproven. B(i) and B(ii) still require precomputation evidence and a reset decision. Avoid requiring any mechanism for salt beyond the indexed fact.
- **Radio and topology.** E1 Q24 needs the affected zone and limits of the inference without a scan. E2 A(i) needs gateway diagnostics and A(ii) adds site information to select a confirmation method. E3 Q51 uses one spelling. E4 A(ii) uses simultaneous identifiers at two times under a one-radio premise, while A(i) adds authorization. In segmentation, E1 Q19 uses resource role, E3 Q13 uses paths and E4 Q04 compares protection. E2 D(ii) must apply the mapped boundary to the affected sensor paths. Generic containment already appears at E3 Q33 and E5 Q03 under adjacent LOs. E2 Q60 covers the perimeter, E5 Q12 finds the bypass.
- **Controls and risk.** A high rating alone cannot answer both E1 Q40 and E4 Q51. The former records the harm of actual access, the latter needs evidence of failed restriction. E3 Q55 requires path analysis while E5 Q47 needs incremental harm in matched records. E2 Q06 tests authorization and E5 Q08 tests event matching. E1 Q09 fixes likelihood and E5 Q52 fixes impact. E1 Q34 selects a service with a fixed need, E4 Q38 justifies a source boundary. E5 Q50 narrows an existing service grant with the right source. C(ii) adds a missing source exception.
- **Detection.** The intervention capability at E2 Q11, explicit reporting-only record at E3 Q40 and attribution of paired events at E5 Q46 require different evidence. E1 Q26 measures actual misses and E4 Q52 chooses a cutoff with an alarm budget. E3 Q23 matches a reported label and probability. E5 Q58 interprets a given score without choosing a cutoff. E1 Q45 varies cleanliness at equal stability, E5 Q28 varies stability at known cleanliness. E1 Q54 deals with deletion, E(iv) with isolation. E3 Q06 uses the request process and Q22 follows a confirmed match. A(i–ii) and C(iii) need the approval boundary, consequences and complementary coverage.
- **Data and applications.** E3 Q32 compares with a known malicious file, Q37 with the same file's trusted baseline. E2 Q46 finds which named file changed, E1 Q60 needs the rename invariant as well, and E5 Q43 bounds the interval. Keep Q44 on a different file and A(iii) on live events. E3 Q38 concerns the Zsh option and E4 Q57 a different shell's utility. E1 Q58 allocates limited monitoring across obligations, E(iii) prioritizes queue integrity and E2 Q50 applies one clause. E2 Q09 traces stored content to a browser, E4 Q17 evaluates audience impact. E1 Q04 uses a single field limit, E5 Q29 needs the specific component's own limit. E5 A(i–ii) rests on the separate query evidence. Keep all records inert.
- **Recognition tasks with similar wording risk.** For 1.5.A a generic call for human review cannot settle any key. Access loss, missed detections and an unmet programming requirement each need evidence of the specific defect. E2 Q45 needs the reason a decoy open is suspicious, E5 Q59 the event capable of triggering the decoy. E2 Q58 distinguishes original event times from reporting times. E4 Q05 must match the specific file and notification within the stated window. E1 Q36 uses the sender's encryption decision, E5 Q07 the recipient's paired key after the encryption step is given. E4 Q07 applies the operation to the recorded artifact and D(i) concerns the consequence of disclosure.

The calibration exclusions are satisfied at plan level. The avoided device role and second attack are absent. The plans do not require an excluded four-field MCQ combination. These checks cannot detect wording or answer cues that have yet to be written.

## Section II feasibility and timing

All 70 criteria match their per-exam projections. Each host has six numbered sources, all used, with five verbs, one independently creditable point per subpart and one 2.D Write task within the supported file-permission operations. The skill counts are 11/5/20/12 for 2.A–D and 5/17 for 3.B/D. The verbs total 15 Identify, 18 Explain, 16 Describe, 16 Determine and 5 Write. Each form has at least one substantive joint inference. No device, attack variant, second attack, failure mode or permission task repeats.

L = log, T = table, M = mixed with numbered table. The mapping column gives source kinds used per part A–E. Joint counts distinguish criteria needing two and three sources.

| Exam and host | Device | Sources S1–6 | Kinds by part | Split | Joint 2 / 3 | Password evidence | Other attack | Firewall failure | Write criterion and task |
|---|---|---|---|---|---|---|---|---|---|
| 1 press-elm | Station print server | LTT LTL | LT/LT/T/LT/LT | 2/2/3/3/4 | 8/1 | Tailored dictionary | Ransomware | Shadowed denial | C(iii) remove others' write |
| 2 dew-hub | Orchard gateway | MLT LTT | LM/MT/LT/M/MT | 2/2/3/3/4 | 8/0 | Stolen credential reuse | Jamming | Overbroad source | E(iii) numeric calibration rights |
| 3 cel-forge | Render workstation | TTL LTL | LT/L/LT/T/LT | 2/2/3/3/4 | 8/1 | Password spraying | Trojan | Reversed direction | D(ii) owner execution |
| 4 cairn-kit | Survey laptop | LTT TLT | LT/T/T/T/LT | 3/4/2/2/3 | 4/0 | Offline dictionary | Evil twin | Wrong service port | C(ii) owner-only key file |
| 5 tally-bay | Stockroom database | TLT TTL | LT/T/LT/T/T | 4/3/2/3/2 | 8/0 | Rainbow table | SQL injection | Missing exception | D(ii) add group write |

The common budget is 8 minutes to orient to sources, 35 for answers and 7 to check citations and commands. As a separate plausibility check I allowed 90 seconds per Identify, 120 per Determine or Write, 150 per Describe, 165 per Explain and 15 extra per source beyond the first in each criterion. These are my estimates. They require concise responses, legible short tables and a single clear scoring decision per point.

| Exam | Answer time | Total with reading and review | Most-used source | Feasibility judgment |
|---|---|---|---|---|
| 1 | 33m 30s | 48m 30s | S2, 9 uses | Fits. Separate policy and incident findings in S2. S1 alone cannot establish personalization. Keep S2/S3/S4 easy to align for D(iii). |
| 2 | 31m 45s | 46m 45s | S1, 10 uses | Fits with a compact zone map and clearly numbered access rows. S4 and S5 must establish actual reuse. Keep the numeric task independent of the earlier membership point. |
| 3 | 32m 45s | 47m 45s | S1, 9 uses | Fits. S1 and S3 need distinct approval and process facts. S4 can carry a separate audit finding. The S1/S5/S6 continuity test is the heaviest lookup. |
| 4 | 33m | 48m | S3 and S4, 4 uses each | Fits. Four explanations take time but ten criteria use a single source. Keep key custody distinct from permission changes and repeated observations distinct from authorization. |
| 5 | 33m | 48m | S1, 8 uses | Fits. S1 needs explicit application duties separate from S4 file rights. S2 needs evidence adequate for identification and interpretation. S5 and S6 connect the missing grant to a real denial. |

## Handoff

No blueprint change is requested. Preserve the decisive evidence described above and check actual lengths and timings with the first complete forms. Two implementation details deserve particular care.

1. E4 Q02 can use a terminal excerpt of the mode field for the extended-permission marker. The clean `formats.permissions` grammar requires whitespace after the nine bits in a **complete** long listing, while 5.2.D.4 teaches a trailing plus. Keep the task at recognizing when further review is indicated. No ACL internals are needed.
2. For the five Write criteria, retain numbered evidence for citations and a complete parseable initial listing for command verification. The rule and log sources can use the supported forms, including system events for device diagnostics. Supply default actions and applicable ranges. Score the command and any later effect directly against the sources so an earlier diagnosis cannot cost a second point.

These are execution checks within the existing slots. All nine drafting command entry points are present in the archived CLI. Their availability does not establish production coverage or a green run on future records. I checked the plan and its gates only.

**Final disposition — APPROVE** for the blueprint at `30eaa04521eaa517f6514a2085b636a8e4dd12f4`.
