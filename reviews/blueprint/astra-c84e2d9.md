# Astra · Issue #24 · Five-exam blueprint review

**APPROVE** for drafting against merged main `c84e2d937d4873a8c7c33f5d3cfaf556aba4a372`. **No open blueprint findings.** The Exam 3 Q15 objection is resolved. The source-address decision can be answered without making the direction judgment reserved for E(i).

I independently read **all 79 rows** of the LO × exam table, checked **all 300 MCQ slots**, including every set member, and followed **all 70 binary FRQ criteria** to their declared evidence. The two registers below identify each slot and criterion. I compared what information determines the answer after stripping names, particular values and option order. A different verb or exhibit alone would not have resolved a repeated decision.

## Scope and reproducibility

I used the body of issue #24, a selective Git archive of the commit above, and a scoped Git diff from `30eaa04521eaa517f6514a2085b636a8e4dd12f4`. The clean framework, scope, exam format and calibration files have no diff from their certification commit `13f168582f370567c35e911fc40006091c6ee1d0`. I consulted no earlier review, audit, external source or reference material. I made no checkout or GitHub change and drafted no exam content.

I ran these checks offline with the frozen dependency lock and CPython 3.12.13 in the temporary archive.

| Check | Result |
|---|---|
| `uv run apcy blueprint check` | Passed all five production plans against the framework |
| `uv run apcy blueprint check blueprints/fixtures --index blueprints/fixtures/index.yaml --exams 2` | Passed both fixtures |
| `uv run apcy framework check` and `uv run apcy registry check` | Passed for the archived index and pools |
| `uv run pytest -q tests/test_blueprint.py tests/test_exam_plans.py` | 207 passed, including table regeneration comparison, avoid-list checks, cluster assignments, matrix projection and comparison of fingerprints across both sections |

The initial test run lacked a registry lint word list in my archive. I included that tracked configuration file from the same SHA and reran the checks successfully. I independently recomputed slot and topic coverage, demand, key distances and periodicity, counts by quarter, source loads and permission effects. I found no repeated identifiers within corresponding pools across namespaces or overlapping address blocks. Registry checks here apply to reserved names and hosts. No student text exists in this review to test for leaks, timing or actual name use.

## What changed and why the objection closes

The scoped diff of `blueprints/` changes the concept field at `exam-3.yaml` line 228 and its table entry, and adds six within-form and six cross-form reservations to `blueprints/README.md` lines 258–263 and 320–325. The other 299 slots, the other Q15 fields, all five embedded FRQ plans, the entire matrix, the blueprint vocabulary and fixtures are unchanged. The scenario pool and blueprint rules are unchanged. The drafting brief now directs authors to the reservations, same-form matrix, covered-neighbor check and evidence for risk ratings. The new plan tests protect the two concepts and three permission references. Their assertions alone cannot enforce which facts actually determine a future answer.

**Exam 3 Q15.** The old concept included direction and service. The revised 3.4.B.3 slot still asks for an inverse inference from a table, in skill 2.C, hard application, key A, standalone A3.5. Source ranges are disjoint. Direction, destination, service and protocol are invariant across rows and candidates. A student must connect a candidate source to a supplied range and compare the corresponding action to the observed result. Reordering disjoint rows leaves that decision unchanged. A direction error cannot distinguish candidates. Comparable ranges and multiple source-to-action comparisons can support hard difficulty within scope, without general subnet arithmetic. The packet-verdict verification recipes support this structure. A single conspicuous address match would underdeliver the planned difficulty.

In `blueprints/frq-matrix.yaml` lines 325–352, E(i) needs the host rule and actual transfer direction in S5 and S6. E(ii) explains the effect on exports from S1 and S6. E(iii) needs the authorized protocol in S1 and S5. E(iv) checks a different allowed flow across S1, S5 and S6. None follows from matching a source to an action. Q39 separately locates the host needing a local rule, with direction supplied and order immaterial. The change also avoids the calibration exclusion involving overlapping rules and a corrective swap. Across forms, E1 Q33 depends on service and direction, E2 Q54 on the marginal effect of an added denial and E5 Q30 on priority between existing matches.

### Permission references and other new reservations

| Form | Section I boundary | Section II decision and source check |
|---|---|---|
| 1 | Q07 reads current group access. Q51 assesses an observed disruption. | C(i) reads public edit exposure from S5. C(ii) evaluates queue integrity and C(iii) removes write for others using the policy in S2 and current mode in S5. Neither MCQ specifies that change. |
| 2 | Q59 removes execution symbolically. | E(iii) derives a complete numeric mode from job requirements in S1 and ownership in S6. Membership, minimum rights and owner editing remain separate points. |
| 3 | Q19 interprets a supplied mode with owner execution fixed. Q20 diagnoses an edit, and Q21 budgets monitoring by owner. | D(i) diagnoses the missing right and D(ii) grants owner execution from S1 and S2. D(iii) concerns the group's existing rights in S2. The preservation check can use the stipulated scope independently of the submitted command. |
| 4 | Q02 reads the extended-permissions marker. Q07 selects a decryption file from tool output. | C(i–ii) use S3 for excess readers and owner-only access. D(i–ii) use its custody evidence for the secrecy rationale and record. File selection discloses no custody decision. |
| 5 | Q45 identifies a writer while the group write bit stays fixed. | D(i–iii) reconcile S1 and S4 for the unmet editing duty, addition of group write, and unchanged rights of outsiders. Application roles in E are a separate layer. |

The new references in `tests/test_exam_plans.py` lines 305, 311 and 315 agree with the matrix at lines 71, 317 and 563 and the form projections. I checked the project's permissions helper over all 512 ordinary starting modes for each of the three one-bit changes. Each changed exactly the intended bit in 256 cases and left the 256 already compliant cases unchanged. I also checked all 512 ordinary numeric target modes and the owner-only restriction across all starting modes. This establishes representability. The actual listings must show an unmet duty for a repair to be meaningful.

The remaining new boundaries also hold. E1 Q03 follows process ancestry while E(ii) requires a volume and timeline of file changes. E1 Q50 has no interacting rules, leaving priority to D(i–ii). E3 Q12 concerns detection misses without approval evidence, leaving the two-control explanation to C(iii). E4 Q08 infers a research source without identifying the offline attack in B(i). E4 Q45 concerns network choice and sensitivity without the paired broadcasts in A(i). E5 Q30 has two matching rules, while C(i) needs the missing exception and an explicit terminal denial. The other five cross-form additions separate cause from observed traffic (3.1.A), deletion from selecting a containment response (4.3.B), qualitative benefit from preventable loss (4.4.C), service impact from edit authority and read exposure (5.1.A), and operation selection from password consistency (5.3.B). I checked both ends of each reference.

## Section I counts and pacing

The count tables reconcile with the YAML. Each form has 60 numbered slots and covers all 24 topics, with 1–5 items per topic and at most two per LO. The three repeated LOs within a form are E1 4.4.A, E3 4.4.C and E4 4.4.D. The register below includes both slots for each.

| Exam | Units 1–5 | Skills 1–3 | Distinct LOs / EKs | Inverse | Easy / medium / hard | Hard by quarter | Mean | Seconds |
|---|---|---|---|---|---|---|---|---|
| 1 | 6/10/14/14/16 | 18/24/18 | 59/80 | 4 | 16/29/15 | 3/3/5/4 | 1.983 | 4,255 |
| 2 | 6/10/14/14/16 | 20/23/17 | 60/76 | 3 | 14/32/14 | 3/3/4/4 | 2.000 | 4,270 |
| 3 | 6/10/14/14/16 | 18/23/19 | 59/78 | 14 | 16/29/15 | 3/3/5/4 | 1.983 | 4,255 |
| 4 | 7/10/13/14/16 | 19/23/18 | 59/73 | 18 | 14/31/15 | 4/4/4/3 | 2.017 | 4,295 |
| 5 | 6/10/14/14/16 | 20/22/18 | 60/81 | 16 | 15/29/16 | 4/4/3/5 | 2.017 | 4,300 |

- The five different skill splits total 95/115/90. All letters meet their category shares, including 3.B at 4/3/3/4/4. No category 4 occurs. The five difficulty means stay within 0.017 of 2.000. All 75 hard items require application or judgment. Each form starts with eight easy or medium items. Exam 1 starts with eight mediums. Exam 4 carries two three-hard runs at Q09–11 and Q17–19, the latter crossing a set boundary. Exams 1 and 3 peak in the third quarter and Exam 5 in the last. These are plausible pressure points for timed review.
- Using the design's 50/70/95 seconds leaves 100–145 seconds under the 4,400-second planning cap and 500–545 seconds of the 80-minute section. With 24 individual exhibits and five shared exhibits per form, 60 × 68 + 24 × 55 + 5 × 120 gives 6,000 words. This meets the planned range and inter-form tolerance if realized. Actual length and time remain unmeasured.
- Each key occurs 15 times per exam. Counts of runs of three are 0/2/1/2/1. No longer run, prohibited period or single-letter set occurs. Pairwise grid distances in order 12, 13, 14, 15, 23, 24, 25, 34, 35, 45 are 46, 44, 45, 49, 44, 46, 47, 47, 50, 50. Option order totals are 284 free, 6 numeric and 10 alphabetical. Ordered slots are plausible for quantities, record numbers and short labels.
- The batch covers 298/335 EKs (89.0%) in 388 slot-to-EK links. Of the 79 LOs, 13 occur twice, 22 three times, 15 four times, 26 five times and 3 six times. Of 474 same-LO MCQ pairs, 275 differ in two of shape, evidence and direction and 199 in all three. I also checked the 77 same-form MCQ-to-FRQ pairs sharing an LO and the related decisions across LO boundaries, including Q15. All 370 concept labels are unique. The evidence distinctions below are the basis for the decision.

### Higher-order coverage

Each form has 20 recognition, 20 application and 20 judgment slots. I counted demand separately from difficulty, skill category and reasoning direction. Each topic has applied or judgment work across the batch. Topic 1.1 has one application and no judgment. Its applied slot must require reconstructing the loss path. Topic 1.3 has one judgment, and both higher-demand 5.3 items sit on Exam 4. These are the thinnest areas. They are defensible at the introductory scope, with the broader work in 2.1, 3.5 and 5.4 providing further practice. There is no assumption that each topic has judgment on every form. In the four risk-rating families the evidence or reason behind the rating is essential. Generic tier selection would erase real differences in the current plan.

| Topic | Recognition / application / judgment | Evidence of reasoning | Topic | Recognition / application / judgment | Evidence of reasoning |
|---|---|---|---|---|---|
| 1.1 | 5/1/0 | E5 Q35 loss path | 3.4 | 2/6/5 | E3 Q15 inverse rule match |
| 1.2 | 3/2/2 | E3 Q28 residual exposure | 3.5 | 8/8/9 | E1 Q26 confirmed misses |
| 1.3 | 5/0/1 | E4 Q45 sensitivity | 4.1 | 8/4/5 | E2 Q40 essential node |
| 1.4 | 4/1/1 | E4 Q25 corroboration | 4.2 | 5/4/9 | E1 Q37 two constraints |
| 1.5 | 2/0/4 | E2 Q31 missed events | 4.3 | 4/3/5 | E5 Q50 narrow a service |
| 2.1 | 9/6/4 | E4 Q60 cost of avoidance | 4.4 | 2/12/9 | E2 Q52 resource headroom |
| 2.2 | 2/5/5 | E3 Q55 onward reach | 5.1 | 2/6/7 | E4 Q17 viewer impact |
| 2.3 | 3/0/4 | E4 Q34 power coverage | 5.2 | 5/7/2 | E3 Q41 level comparison |
| 2.4 | 3/6/3 | E2 Q37 nuisance alerts | 5.3 | 7/1/1 | E4 Q28 secret handling |
| 3.1 | 3/7/5 | E5 Q09 spillover | 5.4 | 4/4/2 | E3 Q57 strength comparison |
| 3.2 | 4/1/2 | E2 Q27 radio footprint | 5.5 | 2/1/4 | E3 Q43 preservation of valid input |
| 3.3 | 5/2/2 | E1 Q47 zone policies | 5.6 | 3/13/9 | E5 Q43 interval of change |

### Exhibits, shared sets and AI support

The exhibit columns give log, configuration/table, message/document, command output, figure and stem-only counts. Each exam has 40 stimulus-backed slots and five consecutive sets totaling 16 questions. Each set spans at least two skill categories and has one owner. Every layout stays in Q15–55, varies its starts and includes a log, a table and prose. The four-member set moves among the forms. A log or terminal set can contain multiple records, which is important for independence.

| Exam | Exhibit counts | Set ranges in order | AI output decisions |
|---|---|---|---|
| 1 | 13/10/8/5/4/20 | 15–17, 24–26, 32–34, 40–43, 51–53 | Q21 device rating, Q26 cutoff misses, Q39 lost access, Q59 affected accounts |
| 2 | 14/8/10/4/4/20 | 17–19, 23–26, 31–33, 39–41, 48–50 | Q31 missed events, Q33 switch exposure, Q56 event sorting |
| 3 | 13/10/8/5/4/20 | 19–21, 27–29, 34–36, 42–45, 50–52 | Q23 score evidence, Q42 labeling, Q43 filtering proposal, Q45 intervention timing |
| 4 | 12/10/9/5/4/20 | 16–18, 25–27, 33–36, 44–46, 53–55 | Q01 response delay, Q16 script alert, Q30 disruption rating, Q52 threshold tradeoff |
| 5 | 14/9/8/5/4/20 | 18–20, 26–28, 35–38, 43–45, 49–51 | Q18 code review, Q27 scan alert, Q32 limits of reassurance, Q58 score meaning |

The 19 AI reviews use 16 distinct exhibits, with 3 recognition, 5 application and 11 judgment tasks. Each has a display to interrogate. E2 Q31 and Q33 use the same memo for a rule's blind spot and a switch's risk. Q32 draws on policy. E3 Q42, Q43 and Q45 use distinct parts of one memo. Q44 uses a separate path. Even the three recognition tasks require reading the output. An AI subject alone would be insufficient. The spread of inverse items from 3 to 18 is material, though 21 of the 55 inverse items are recognition and all forms retain the same overall demand mix.

**Set independence.** I checked the five groups on each form in order. Each has a plausible way for the student to reason from the exhibit with adjacent prompts hidden.

| Exam | Distinct evidence within each of its five sets |
|---|---|
| 1 | Callback pressure, claimed authority and verification policy can be read separately. The radio log separates the affected area, controlled outage and scored outcomes. Boundary paths, an outbound decision and an inbound exception use different traffic facts. Facilities evidence covers rating, layers, guard cue and remaining barrier. The audit stream separates impact, attribution and an unchanged copy. |
| 2 | Insider authority, media policy and copy exposure have separate cues. Failure bursts, password history, off-hours success and privilege events need distinct records. The switch memo separates the two AI judgments from the policy. Rollout inventory separates route, likelihood and update coverage. Storage terms support purpose, exposure and an explicit monitoring duty. |
| 3 | The three staff files permit separate mode, edit and budget decisions. Code loss, residual exposure and pretext use different facts. The entry log supports route, awareness and physical control. The AI memo is the tightest prose set because it needs separate paths and a timeline within the prose budget. The wireless inventory supports settings, spelling and disclosure. |
| 4 | Script evidence, viewer consequences and submission chronology can be scored independently. The advisory distinguishes verification, polluted sources and motive. Overnight operations separate outage impact, power continuity, control implementation and patrol coverage. Travel distinguishes survey, trust and payload. The notice separates sign-in chronology, digest retirement and password custody. |
| 5 | Code requirements, trust assumptions and lifecycle controls are distinct. Switch reach, the scan and the clean baseline use separate evidence. The account report separates loss path, safeguards, rights and pressure. Terminal evidence needs separate files for the change interval and reporting deadline, with writer authority read independently. Appliance role, service scope and processing capacity use different columns. |

### Drafting workload

The A3.1–A3.9 standalone loads are **16, 12, 21, 24, 31, 29, 27, 29, 31**, totaling 220. A3.10 holds 39 questions in 12 document sets and A3.11 holds 41 in 13 technical sets. The 80 set slots have no split ownership. All 11 clusters fit the 45-slot cap. A3.5 and A3.11 each have 14 hard decisions. The technical sets require the most evidence checking, but shared exhibits keep the number of independent cases there at 13. Whole-set review and checking the technical reasoning are practical at these sizes.

## Section I · All 79 LO rows and 300 decisions

Each column identifies the exam and each cell identifies the slot and what must distinguish its answer. A dash means the form does not use the LO. I found no row in which the decisions are interchangeable across the plans. This conclusion depends on the documented reservations, including the distinction between inferring supporting evidence and simply restating a supplied conclusion.

| LO | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 |
|---|---|---|---|---|---|
| 1.1.A | — | Q14 solicited information | Q11 deadline or threatened harm | — | — |
| 1.1.B | Q15 why fear induces compliance | — | — | Q56 what time pressure removes from deliberation | — |
| 1.1.C | — | — | Q27 consequence of revealing an approval code | — | Q35 path from false page to loss of credentials |
| 1.2.A | Q30 unfamiliar device at a normal time | Q23 unusual frequency within a window | — | — | — |
| 1.2.B | — | Q03 predictable date variation | — | Q08 personal research evidenced by guesses | — |
| 1.2.C | Q05 storage supporting unique secrets | — | Q28 residual weakness if codes are shared | — | Q36 combined personal-hint and second-factor defenses |
| 1.3.A | — | — | Q60 skill shown by novel tools | — | Q34 evidence of revenge |
| 1.3.B | Q25 availability during known interference | — | — | Q44 recognizing a radio survey | — |
| 1.3.C | — | Q51 who can observe tunneled traffic | — | Q45 connection choice given sensitivity and verified name | — |
| 1.4.A | — | Q05 persuasive effect of fluent text | Q08 why a familiar simulated voice gains trust | Q26 compromise of source material | — |
| 1.4.B | Q17 application of a shared check | — | — | Q25 independent corroboration of public claims | Q53 avoiding disclosure to a chatbot |
| 1.5.A | Q39 setting removes needed access | Q31 events a proposed rule overlooks | — | — | Q18 unmet software requirement requiring review |
| 1.5.B | — | — | Q42 speed of event classification | Q01 effect on response delay | Q22 event volume behind a processing bottleneck |
| 2.1.A | Q16 claimed authority | — | Q29 invented support pretext | — | Q38 limited supply or time pressure |
| 2.1.B | — | Q17 legitimate insider access | — | Q27 ideological motivation | Q10 organized financial purpose |
| 2.1.C | — | Q28 order of initial access | Q46 persistence or movement | — | Q56 missing records after activity |
| 2.1.D | Q57 completeness of a risk record | Q07 capability in likelihood estimates | — | Q24 intangible asset at stake | Q33 annual operational loss entry |
| 2.1.E | — | Q42 exposure remaining after treatment | — | Q60 cost of eliminating the activity | — |
| 2.1.F | — | — | Q18 revealing activity or correcting it | Q35 implementation type with function held fixed | — |
| 2.1.G | Q43 barrier still effective after failure | — | Q24 controls with complementary coverage | — | — |
| 2.2.A | Q18 recovery of discarded records | — | Q35 awareness of the accompanying entrant | Q31 visual access path | Q01 evidence of badge duplication |
| 2.2.B | Q49 disruption path through one power dependency | Q19 consequence of a portable copy | — | Q33 ranking outages by severity | — |
| 2.2.C | Q40 direct loss from uncontrolled access | Q34 evidence for low likelihood and low value | Q55 tracing reachable assets beyond a foothold | Q51 justification for a stated high rating | Q47 contrasting recorded impacts at equal likelihood |
| 2.3.A | — | Q53 desk-clearing requirement | Q30 purpose of badge training | — | — |
| 2.3.B | Q41 room and cabinet safeguards | Q15 perimeter and entry priorities | Q36 reason for single-person passage | Q34 power continuity coverage | Q25 controls on removable devices |
| 2.4.A | Q42 guard intervention cue | — | Q10 purpose of motion sensing | Q50 camera coverage from a map | Q02 human reporting channel |
| 2.4.B | Q23 tampering and line of sight | Q37 nuisance activity in a corridor | — | Q36 patrol plan under staffing limits | Q16 fixed post at converging paths |
| 2.4.C | Q35 abnormal door-open interval | Q06 whether video supports unauthorized entry | Q34 route reconstructed across cameras | — | Q08 camera record matching a known event by time and zone |
| 3.1.A | Q22 address surge implies flooding | Q02 misdirected name lookup | Q26 evidence for broadcast denial | Q58 false address binding | Q39 traffic exposed given known flooding |
| 3.1.B | Q32 unfiltered route to disruption | Q33 switch exposure under a proposal | Q31 route through an unapproved access point | Q46 visible wireless content | Q26 which peers are reachable |
| 3.1.C | Q31 low potential gain | Q10 integrity risk from altering traffic | Q52 scanner evidence of information disclosure | Q30 interruption severity | Q09 potential spread into critical segments |
| 3.2.A | — | Q32 documentation of a port policy | Q48 remote tunnel requirement | Q49 evidence a wireless rule applies | Q24 purpose of router account controls |
| 3.2.B | Q38 stronger wireless encryption | Q27 change in signal footprint | Q50 combined visibility and protection settings | — | — |
| 3.3.A | Q19 public resources identify the zone | Q08 virtual segmentation recognition | Q13 topology identifies the zone with services hidden | Q04 relative protection of a known public zone | Q03 containment shown by subnet boundaries |
| 3.3.B | Q47 isolation plus appropriate zone controls | — | Q33 reach remaining after a breach | Q32 consequence of a port limit | Q21 contrasting safeguards for distinct zones |
| 3.4.A | Q13 connection memory | — | — | Q19 different return traffic outcomes | Q48 application inspection capability |
| 3.4.B | Q33 outbound service verdict | Q54 ineffectual added denial | Q15 possible source for a known action | — | Q30 first of two existing matches |
| 3.4.C | — | Q60 combination covering every boundary | Q58 independent filters for internal zones | — | Q12 specific unfiltered exit |
| 3.4.D | Q34 inbound service and destination port | Q01 final denial preserving exceptions | — | Q38 evidence for a source boundary at fixed service | — |
| 3.5.A | Q11 cross-device correlation | Q11 inline intervention | Q40 explicit passive reporting | Q15 origin of a network record | Q46 attribution of alert and intervention in paired records |
| 3.5.B | Q26 actual missed events under a cutoff | Q56 high-volume sorting | Q23 probability supporting a classification | Q52 setting satisfying detection and false-alarm limits | Q58 meaning of one score under a supplied rule |
| 3.5.C | Q45 clean period among steady captures | Q47 combined detection for a critical service | Q07 throughput and signature currency | Q10 unfamiliar threats within resource limits | Q28 stability among known-clean intervals |
| 3.5.D | Q02 investigation fatigue | Q36 attributable service loss | Q56 monitoring budget decision | Q06 load behind detection lag | Q14 reducing workload under constraints |
| 3.5.E | Q24 location and limits of interference evidence | Q16 address surge in a switch log | Q51 deceptive name in one observation | Q39 record supporting redirection | Q27 evidence for an internal scan |
| 4.1.A | Q44 embedded controller | Q55 shared service host | — | Q48 handheld device role | Q49 networked appliance |
| 4.1.B | Q01 autonomous spread | Q57 memory residency | Q53 conditional trigger or encryption | — | Q05 evidence of disguise |
| 4.1.C | — | Q39 route through missing patches | Q49 automatic start from media | Q42 firmware settings | Q11 service exposure without filtering |
| 4.1.D | Q21 remote exposure rating | Q40 likelihood for an essential node | Q03 limited consequences | Q09 severity of loss of access to storage | Q17 comparing exposure of sensitive endpoints |
| 4.2.A | Q10 verify a run against one account's salt and digest | Q21 choose a replacement for a retired hash | Q54 fixed output size | Q54 reason efficient collisions matter | Q31 distinguish possible collisions from feasible discovery |
| 4.2.B | Q28 residual exposure despite different lockouts | Q44 reach of one disclosure across reused secrets | Q09 changed factory credentials and privileges | Q37 accounts remaining exposed after a confirmed spray | Q37 rights at risk behind one password |
| 4.2.C | Q37 verification order, recall and copying constraints | Q30 independence of possession and biometric checks | — | — | Q15 effect of a changed location |
| 4.2.D | Q08 threshold from policy table | Q24 history window for reuse | Q14 tradeoff between length and complexity | Q21 predictable replacements under expiry | Q41 record length compliance |
| 4.3.A | — | Q18 peripheral use rule | Q06 request procedure for unlisted software | Q55 custody requirements in a policy revision | — |
| 4.3.B | Q54 result of removal | — | Q22 containment given a confirmed match | Q29 evidence of a signature match | — |
| 4.3.C | — | Q41 combined system and application updates | — | Q40 record update status from output | Q13 exposure left by incomplete coverage |
| 4.3.D | Q50 block an unauthorized transfer without overlap | — | Q39 select the local host for a restriction | — | Q50 narrow service access for an already correct source |
| 4.4.A | Q03 earlier process event<br>Q48 unexpected service entry | Q26 privilege trail | Q32 match to known malware digest | Q03 system event meeting an indicator rule | Q40 evidence against expected behavior |
| 4.4.B | Q14 license count and cost | Q52 CPU and memory headroom | Q47 criticality of an endpoint pair | Q11 centralized monitoring cost | Q51 evidence that local execution is infeasible |
| 4.4.C | Q12 scan speed against deadline | Q12 why late interception has value | Q01 application slowdown<br>Q12 missed sample under signatures | Q22 low false-alarm profile | Q54 portion of loss still preventable |
| 4.4.D | Q59 scope across account groups | Q25 success outside normal hours | Q25 burst against one account | Q14 default credential burst<br>Q53 unusual origin predating disclosure | Q32 limits of an all-clear from online evidence |
| 5.1.A | Q51 service disruption after edits | Q22 loss of readable media | Q20 class permitting an edit | Q13 excessive administrative reach | Q06 severity of illicit reading |
| 5.1.B | Q46 harm from excess input | Q09 persistence from submission to retrieval | Q44 skipped type check on one path | Q17 impact by viewer count and privilege | Q19 evidence of reliance on client checks |
| 5.1.C | Q09 lost property and impact given high likelihood | Q49 record restricted-data risk | Q05 evidence for low sensitivity | Q23 translate an integrity finding | Q52 likelihood given severe disclosure impact |
| 5.2.A | Q20 safeguards across data states | Q48 purpose of handling labels | — | Q20 sensitivity classification | — |
| 5.2.B | — | Q13 key-management policy purpose | Q16 scope of web application protection | — | — |
| 5.2.C | Q29 minimum role bundle | — | Q41 operation allowed by confidentiality levels | Q43 owner discretion | Q60 operation subject to a distinct rule |
| 5.2.D | Q07 current group rights | Q59 symbolic execution removal | Q19 outcome of a supplied numeric change | Q02 extended rights marker | Q45 writer class with group write fixed |
| 5.3.A | Q27 encrypted state | Q20 secret search effort | — | Q28 appropriate secret handling | Q23 fixed-size processing |
| 5.3.B | Q06 recovery operation | Q04 invariant block size | Q59 algorithm for stored files | Q59 password consistency across operations | Q42 recognition of a symmetric tool |
| 5.4.A | Q36 sender's use of the public key | Q43 private key custody | — | — | Q07 matching key required by the recipient |
| 5.4.B | Q55 size of the binary space | — | Q57 compare strength within one algorithm | Q47 infer length from mean effort | Q04 hardware speed and choice of length |
| 5.4.C | — | Q35 exported public artifact | Q02 asymmetric family | Q07 file needed for decryption | — |
| 5.5.A | — | Q38 vendor responsibility | Q04 protection in initial settings | — | Q20 safeguards during development |
| 5.5.B | Q56 purpose of input checks | — | Q43 remove unsafe characters while preserving valid input | Q41 consequence of rejection | Q57 place and configure the check before use |
| 5.6.A | Q52 attribution of an edit | Q45 reason decoy access is suspicious | Q37 baseline evidence supporting suspected change | Q18 submission history | Q59 operation that triggers a decoy alert |
| 5.6.B | Q58 coverage gaps across two classes with limited capacity | Q50 single contractual monitoring duty | Q21 transfer coverage by owner and cost | Q12 value of data at equal cost | Q55 budget evidence for integrity checks |
| 5.6.C | Q53 unchanged copies evade change detection | Q58 event, alert and retrospective report times | Q45 loss still preventable at intervention | Q05 file and interval supporting prompt notification | Q44 scheduled review against reporting deadline |
| 5.6.D | Q60 rename invariance plus separate mismatch | Q46 changed file under fixed names | Q38 algorithm flag in Zsh | Q57 matching utility in another shell | Q43 change interval bounded by observations |
| 5.6.E | Q04 outlier against one field limit | Q29 suspicious query field sequence | Q17 abnormal path evidence | Q16 evaluate a script alert | Q29 component-specific limit among large requests |

**Close cases.** For 2.2.C the contrast between E3 and E5 is reachable paths in a diagram versus comparative harm in already recorded ratings. For 3.3.A and 3.3.B, subnet isolation recurs. Explaining an indicated boundary on E5 Q03 and predicting remaining reach in E3 Q33 are close enough that a generic isolation slogan would lose the distinction. In 3.5.B, E3 and E5 separate evidence for a label from interpreting a score under a supplied rule. In 5.6.A and 5.6.D, baseline evidence, known malware, a rename, a release inventory and a bounded change interval require different comparisons. The same-form repeats in 4.4.A, 4.4.C and 4.4.D use different evidence or different effects, as shown in both entries of their cells.

## Section II · All 70 criteria and the 50-minute window

Each form uses one registered device, six numbered sources and 14 separately scored decisions in parts A–E. Each uses all five verbs, one Write task for permissions, and only skill categories 2 and 3. Across the 30 sources I counted 17 tables, 12 logs and one mixed exhibit. All source IDs resolve and every source is used. Of the 70 criteria, 32 cite one source, 36 cite two and two cite three. The 110 references in the matrix agree with the exam files. The five devices, password variants, second attacks, firewall failures, permission tasks and part-to-source-kind mappings differ. Each form has a credible joint inference, even if some additional references serve mainly as context.

The plan reserves 8 minutes for reading, 35 for answers and 7 for review. For an independent plausibility check I allowed 90 seconds per Identify, 135 per Determine, 150 per Explain or Describe, 120 per Write and 20 extra for each source beyond the first in a criterion. These are judgment estimates for concise evidence-based responses. The initial read allows about 80 seconds per source and the final check about 30 seconds per criterion.

| Exam | Split A–E | Skills 2/3 | Criteria using 1/2/3 sources | Answer time | Total with reading and review | Main source of time pressure |
|---|---|---|---|---|---|---|
| 1 | 2/2/3/3/4 | 9/5 | 5/8/1 | 34m05s | 49m05s | S2 needed nine times and D(iii) integrates three sources |
| 2 | 2/2/3/3/4 | 10/4 | 6/8/0 | 32m25s | 47m25s | Mixed S1 supports ten criteria including the numeric mode |
| 3 | 2/2/3/3/4 | 10/4 | 5/8/1 | 33m50s | 48m50s | S1 needed nine times and the final flow check uses three sources |
| 4 | 3/4/2/2/3 | 9/5 | 10/4/0 | 33m05s | 48m05s | Eight explanations or descriptions, offset by repeated use of S3 and S4 |
| 5 | 4/3/2/3/2 | 10/4 | 6/8/0 | 33m25s | 48m25s | Four opening decisions, then distinguishing application and file authority |

**Feasible at blueprint level on all five.** Raising the extra-source time from 20 to 30 seconds adds 100 seconds to Exams 1 and 3. They would then need 50m45s and 50m30s respectively with the full review allowance. The other three remain within 50 minutes. Compact, clearly numbered exhibits and short independently scorable responses matter, especially for E1 S2, E2 S1 and E3 S1. These estimates cannot certify actual reading and typing times. No source rows, prompts or student responses have been timed.

### Criterion register

Each entry identifies the part and subpart, evidence references and distinct reasoning assessed. I checked the required verbs and skills in both representations. Shared evidence supports separate outcomes where a label, its corroboration, a repair and the effect of that repair can each earn credit independently.

#### Exam 1 · Station print server

S1 records the burst and S2 establishes how the list was tailored. A label and a supporting observation can earn separately. The policy also anchors the file and firewall duties. D(iii) is the slowest comparison. The S6 sequence must support the file event independently of the password incident.

| Criterion | Verb | Sources | Decision |
|---|---|---|---|
| A(i) | Determine | S1+S2 | Classify the targeted guessing pattern |
| A(ii) | Identify | S1+S2 | Corroborate use of personal details in the list |
| B(i) | Explain | S2 | Explain the purpose of temporary lockout |
| B(ii) | Describe | S1+S2 | Combine throttling and independent authentication |
| C(i) | Identify | S5 | Find exposure to edits by others |
| C(ii) | Explain | S2+S5 | Explain the integrity effect on the queue |
| C(iii) | Write | S2+S5 | Remove write access for others |
| D(i) | Determine | S3+S4 | Resolve the observed denial bypass by priority |
| D(ii) | Describe | S2+S3 | Constrain the overly general permission |
| D(iii) | Explain | S2+S3+S4 | Account for preserved legitimate printer access |
| E(i) | Identify | S6 | Recognize ransomware evidence |
| E(ii) | Describe | S6 | Reconstruct the mass-change timeline |
| E(iii) | Determine | S2+S6 | Prioritize monitoring of queue integrity |
| E(iv) | Explain | S6 | Explain isolation of a retained file |

#### Exam 2 · Orchard sensor gateway

The zone map and numbered access duties make S1 an effective common reference if kept compact. S2 gives the symptom, leaving corroboration to A(ii). S4 paired with S5 distinguishes reuse of exposed credentials from generic guessing. The E criteria split membership, policy, implementation and effect.

| Criterion | Verb | Sources | Decision |
|---|---|---|---|
| A(i) | Identify | S2 | Recognize likely interference from radio diagnostics |
| A(ii) | Describe | S1+S2 | Select a location and means of confirmation |
| B(i) | Determine | S1+S3 | Detect excessive permitted source scope |
| B(ii) | Explain | S1+S3 | Justify the maintenance boundary |
| C(i) | Determine | S4+S5 | Connect attempts to confirmed stolen credentials |
| C(ii) | Identify | S4 | Locate the unusual successful origin |
| C(iii) | Explain | S4+S5 | Explain the remaining possession requirement |
| D(i) | Describe | S1 | Combine wireless policy with technical protection |
| D(ii) | Explain | S1 | Explain the effect of isolating the sensor zone |
| D(iii) | Identify | S1 | Locate the separate control segment |
| E(i) | Determine | S1+S6 | Resolve technician group membership |
| E(ii) | Identify | S1 | Identify the minimum required privilege |
| E(iii) | Write | S1+S6 | Derive the numeric permission change |
| E(iv) | Describe | S1+S6 | Describe remaining owner edit access |

#### Exam 3 · Render workstation

S4 needs the independent common-candidate audit fact as well as the multi-account pattern. A(i–ii) concern authorization, while C(i–iii) depend on observed process behavior and the separate benefits of two controls. The workflow, host table and transfers make E(iv) a genuine three-source check.

| Criterion | Verb | Sources | Decision |
|---|---|---|---|
| A(i) | Identify | S1 | Locate the approval boundary |
| A(ii) | Explain | S1+S3 | Assess the impact of an unapproved installation |
| B(i) | Determine | S4 | Distinguish spraying using the audit finding |
| B(ii) | Describe | S4 | Select monitoring across accounts |
| C(i) | Determine | S1+S3 | Classify the disguised program |
| C(ii) | Identify | S3 | Locate the unexpected process |
| C(iii) | Explain | S1+S3 | Explain how approval and scanning cover different gaps |
| D(i) | Determine | S1+S2 | Diagnose the missing script right |
| D(ii) | Write | S1+S2 | Grant owner execution |
| D(iii) | Describe | S2 | Describe the unchanged group rights |
| E(i) | Identify | S5+S6 | Diagnose the reversed traffic direction |
| E(ii) | Explain | S1+S6 | Explain the effect on unauthorized exports |
| E(iii) | Describe | S1+S5 | Specify the required protocol constraint |
| E(iv) | Determine | S1+S5+S6 | Determine what happens to unrelated authorized traffic |

#### Exam 4 · Field survey laptop

Repeated scans supply persistence. Authorization additionally needs the approved list. S4 needs confirmed use of a word list, since an absence of online events cannot identify the offline method. S3 supports access changes and the separate rationale and record for custody.

| Criterion | Verb | Sources | Decision |
|---|---|---|---|
| A(i) | Determine | S1+S2 | Compare broadcasts to authorized radios |
| A(ii) | Identify | S1 | Isolate the repeated signal across two scans |
| A(iii) | Describe | S1+S2 | Select recurring observation against the approved list |
| B(i) | Determine | S4 | Infer the offline word-list method |
| B(ii) | Explain | S4 | Explain why login records miss these attempts |
| B(iii) | Describe | S4 | Prioritize salt and length protections |
| B(iv) | Explain | S4 | Explain the stored verifier's purpose |
| C(i) | Determine | S3 | Find unnecessary private-key readers |
| C(ii) | Write | S3 | Restrict access to the owner |
| D(i) | Explain | S3 | Explain why the recipient secret needs protection |
| D(ii) | Describe | S3 | Document the custody review |
| E(i) | Identify | S5+S6 | Diagnose the wrong service port |
| E(ii) | Describe | S6 | Specify the approved destination service |
| E(iii) | Explain | S5+S6 | Explain continued rejection of unrelated traffic |

#### Exam 5 · Stockroom database host

S2 must support classification from inert observations, with S1 supplying the permitted field behavior and role boundary. S3 needs the confirmed precomputed comparison finding. S5 and S6 jointly explain the denial. The last two parts separate file-class rights from application roles.

| Criterion | Verb | Sources | Decision |
|---|---|---|---|
| A(i) | Determine | S2 | Recognize query injection evidence |
| A(ii) | Identify | S1+S2 | Locate markers inconsistent with the permitted data |
| A(iii) | Describe | S2 | Select timely review of query events |
| A(iv) | Explain | S1+S2 | Explain the additional protection of role limits |
| B(i) | Identify | S3 | Recognize precomputed matching |
| B(ii) | Describe | S3 | Record the reset duty for exposed accounts |
| B(iii) | Explain | S3 | Explain how different salts affect equal secrets |
| C(i) | Determine | S5+S6 | Diagnose an absent exception before final denial |
| C(ii) | Describe | S1+S5 | Define the limited authorized exception |
| D(i) | Determine | S1+S4 | Identify the editing access gap |
| D(ii) | Write | S1+S4 | Add group write without changing other rights |
| D(iii) | Explain | S1+S4 | Explain preserved outsider restrictions |
| E(i) | Identify | S1 | Recognize role assignment |
| E(ii) | Explain | S1+S4 | Compare application authority with file rights |

## Ruling boundary

The plans are fit to freeze for drafting at the reviewed commit. The remaining checks concern realization in future items, especially evidence isolation in shared sets, meaningful difficulty, citation burden and measured time. This ruling is limited to the blueprint. Hash pins, change control, issue status and repository-wide gate reporting are separate orchestration work.
