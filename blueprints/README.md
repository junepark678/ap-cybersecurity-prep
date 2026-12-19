# Five practice exam blueprints

[Exam 1](exam-1.yaml) · [Exam 2](exam-2.yaml) · [Exam 3](exam-3.yaml) · [Exam 4](exam-4.yaml) · [Exam 5](exam-5.yaml) · [FRQ matrix](frq-matrix.yaml) · [Vocabulary](vocab.yaml) · [Scenario pools](../registry/scenarios.yaml)

The exam files assign the MCQ work by `cluster` and `number`. A shared set has a single
`set_id`, exhibit type and owner. The comment before the set reserves its subject.
The [matrix](frq-matrix.yaml) adds the device hostname, evidence roles and four
distinguishing decisions to each exam's Section II record. Keep its common fields
in sync with the exam files. Each source reference uses the source's position
starting at S1.

See [exam format](../specs/exam-format.md) for the published format and its limits,
[blueprint rules](../docs/drafting/blueprint-rules.md) for the design constraints and
[contracts](../docs/contracts.md#blueprints) for record definitions. Section I has
60 questions in 80 minutes and contributes 70%. Section II has one device analysis
in 50 minutes and contributes 30%. Each of skill categories 1–3 accounts for
25–40% of Section I. Section II assesses categories 2 and 3.

## Design assumptions and rulings

**All other quantities, allocations and case choices in this document are practice
assumptions under R6 or R3, or measurements of those plans.** Framework counts
refer to the [certified index](../specs/framework/). Question counts, order and
scoring decisions drawn from the sample are practice choices where the operational
format leaves them open.

- **Coverage.** Aim for 6 / 10 / 14 / 14 / 16 by unit, within 5–8 / 9–12 / 12–15 /
  12–15 / 14–17. Exam 4 shifts one network slot to personal security for the travel
  and information-integrity briefs. Each form covers all 24 topics with 1–5 slots
  each. Use an LO at most twice per form and at least twice across the batch.
  Count only MCQ key bases toward the 60% EK minimum. A repeated LO must differ
  in at least two of task shape, evidence kind and direction.
- **Skills.** The nominal split is 20 / 20 / 20. The form-specific splits below
  allow more control decisions where a case covers both diagnosis and mitigation.
  Use 15–24 per category, a different split on each form, at least 15% per letter
  within each category except for the minimum of one 3.B, and no category 4.
  Plan 3–6 AI output reviews per form. Review a displayed recommendation, score
  or alert against evidence. An AI topic by itself earns no such tag.
- **Alignment choices.** Tag the decision being assessed. In topic 4.2 the
  collision-risk decision uses 1.A and password exposure judgments use 1.C.
  The calibration also places risk analysis in this authentication topic. In
  Exam 3, question 18 uses 3.A for the detective function in 2.1.F.3. Focus on
  how a monitor reveals activity and keep the index's distinction between
  detective and corrective functions.
- **Cognitive demand.** Each form reserves 20 recognition, 20 application and
  20 judgment decisions independently of difficulty. The comment next to
  `number` records this editorial target. Recognition can use an exhibit as
  context for a directly recalled property. Application requires interpreting
  case details. Judgment weighs competing constraints. Each demand comment is required
  by the batch tests and determines the published count table. A
  `calibration_anchor` names a line grammar in the [calibration](../specs/calibration.yaml)
  or is `none`. No slot points to an example question.
- **Sets.** Use five consecutive groups of 3–4 members, all within positions
  15–55. Reserve 16 slots in sets per form (allowed 15–18). Each layout differs.
  Members must stand independently and cover at least two skill categories per
  set. A3.1–9 own the 220 standalones by topic, A3.10 owns the documents and
  A3.11 owns the technical evidence. The latter two divide 80 slots. No cluster
  may exceed 45. The form files take precedence over early cluster estimates.
- **Exhibits.** Reserve 40 stimulus-backed slots including sets. Target 13 logs,
  10 configurations or tables, 8 messages or documents, 5 command outputs,
  4 figures and 20 stem-only slots, each within two. A log, a configuration or
  table and a prose exhibit each anchor a set on every form.
- **Answer order.** Use four options with a single best answer. Plan 15 of each
  letter. Use ascending order for numbers or ordered alternatives and alphabetic
  order for short term lists. A free slot expects unordered alternatives. Select
  distractors to respect the planned position in natural order. A run may reach
  three at most twice. Reject periods 2–6 over any span of at least
  `max(8, 2 × period)`, uniform sets and pairs of grids differing at fewer than
  40 positions.
- **Difficulty.** Target 15 / 30 / 15 easy, medium and hard, each within two.
  Keep the first eight accessible or moderate, with 3–5 hard in each quarter.
  Weight the levels 1 / 2 / 3 and keep each mean within 0.1 of the batch mean.
- **Reading and time.** Aim for an average of 45–75 words per prompt and choices,
  up to 150 words per shared prose exhibit, and 5,500–7,000 total words within
  8% of the batch mean. Count a shared exhibit once. A working budget of
  68 words per question, 55 per individual exhibit and 120 per set gives
  6,000 words per form. Allow 50 / 70 / 95 seconds by difficulty, including
  reading, within 4,400 seconds overall. These assumptions give 4,255 / 4,270 /
  4,255 / 4,295 / 4,300 seconds respectively. Check actual loads after drafting.
  Assume no calculator or reference sheet. No raw-score conversion or cutoffs
  are inferred.
- **Scope and names.** Apply the [scope boundaries](../specs/scope-boundaries.md)
  to every assigned EK. Keep named-only knowledge at recognition. Give ranges,
  decision criteria, exposure and impact facts where a rating or control depends
  on them. Use each exam's own fictional namespace, including for file names.
  People and their usernames correspond by position. Study has a separate pool.
- **Direction.** Reserve at least three inverse decisions per form. Give the
  conclusion and ask which observation supports it. Keep an observation that
  raises suspicion distinct from one that establishes the conclusion.

## Shared evidence reservations (R6)

Each cell gives the inclusive range and the subject of the single exhibit. The
column number is the suffix of the set ID. The case descriptions are planning
labels only.

| Form | s01 | s02 | s03 | s04 | s05 |
|---|---|---|---|---|---|
| 1 | 15–17 callback memo | 24–26 radio event log | 32–34 boundary table | 40–43 facilities brief | 51–53 file audit log |
| 2 | 17–19 media bulletin | 23–26 login and policy log | 31–33 AI switch review | 39–41 rollout table | 48–50 storage terms |
| 3 | 19–21 staff file listing | 27–29 approval-code bulletin | 34–36 door and camera log | 42–45 AI triage memo | 50–52 wireless inventory |
| 4 | 16–18 application log | 25–27 public information advisory | 33–36 overnight controls table | 44–46 travel brief | 53–55 password incident notice |
| 5 | 18–20 application review | 26–28 switch log | 35–38 sign-in report | 43–45 file monitoring output | 49–51 appliance table |

## Device analysis assumptions (R3 and R6)

Use one host and six row-numbered sources per form (allowed 5–6). A mixed source
includes a numbered table for citations. Reserve one independently scorable
binary criterion per subpart, 14 in all, with 2–4 per part A–E. Use Identify,
Explain, Describe, Determine and Write on every form. Write requires a file
permission command. Every form includes joint evidence and has a distinct mapping
of source kinds to parts. The point splits below implement R3.

| Form and device | Points A–E | Password evidence | Second attack | Firewall failure | Permission change |
|---|---|---|---|---|---|
| 1 · Station print server | 2/2/3/3/4 | Tailored dictionary guessing | Ransomware | Earlier allow shadows deny | Remove write for others |
| 2 · Orchard sensor gateway | 2/2/3/3/4 | Reuse of confirmed stolen credentials | Wireless jamming | Source range too broad | Set numeric rights from calibration duties |
| 3 · Render workstation | 2/2/3/3/4 | Password spraying | Trojan | Filter direction reversed | Grant owner script execution |
| 4 · Field survey laptop | 3/4/2/2/3 | Offline dictionary attack | Evil twin | Wrong service port | Limit key file to owner |
| 5 · Stockroom database host | 4/3/2/3/2 | Rainbow table attack | SQL injection | Required exception missing before default deny | Add group write while preserving other rights |

Reserve 8 minutes to read and mark sources, 35 minutes to answer the 14
criteria (2½ minutes each), and 7 minutes to review citations and commands.
This is a planning assumption to check against timed solves.

For Exam 1, S1 records the burst of failures. S2 must independently confirm
that the list used details specific to the account holder. A burst alone cannot
establish how the list was assembled. Also compare the first applicable rule with an observed connection. Exam 2
requires an exposure report alongside sign-ins to distinguish credential reuse
from guessing. Exam 3 relates installation history to approved software. In
Exams 4 and 5, provide confirmed incident findings distinguishing a word list
from precomputed matches. Authentication logs cannot establish offline trials.
Compare the observed and authorized broadcasts on Exam 4. Compare the service
rules with the recorded denial on Exam 5. Keep incident descriptions at the
level of defensive evidence, with no working malicious input.

### Distinct decisions across sections

- Exam 1 Q08 implements a lockout policy. Match the required duration and
  account class to a table row, then select its failure threshold from
  ascending values. Q28 compares two services with equally exposed hashes
  and different lockout settings. Judge the residual risk given the impact
  at each service and the fact that offline trials bypass both. Keep the effect
  of lockout on repeated online guesses out of both keys. B(i) explains that
  effect from S2. B(ii) combines S1's failure pattern and S2's policy to
  prescribe throttling together with an independent second factor.
- Exam 1 Q37 evaluates safeguards for individual access. Every proposal
  already pairs a knowledge check with a possession check. Give the order
  of verification and access, how difficult each secret is to guess and
  remember, and how easily each token can be obtained or copied. Require
  verification of identity before access (4.2.C.1) and a pair that meets
  both the recall and copying constraints (4.2.C.2–3). Counting factor
  kinds cannot settle this choice. Omit explanations of factor independence
  and leave adding another factor to B(ii).
- Exam 2 Q30 owns the two-kinds rule (4.2.C.6). Compare pairs drawn from
  held items and biometric traits, including two different examples of the
  same kind. Omit passwords and exposure evidence. C(iii) uses the sign-in
  method recorded in S4 and S5's exposure details to explain why replaying a stolen
  password would still leave a possession check unsatisfied.
- Exam 2 Q44 uses a password audit log for one person's services. Supply
  reuse findings and the consequences of access at each service, without
  passwords or sign-in events. Predict how far harm from one disclosure
  could spread. Reserve evidence of actual attempts for C(i), which needs
  the match between S4 sign-ins and S5's confirmed exposure to distinguish
  credential stuffing from guessing.
- Exam 3 Q06 uses the request instructions in a message. State that needed
  software is unlisted and require the correct submission route and details.
  A(i) locates the approval boundary in S1. A(ii) uses S1 and S3 to explain
  the impact of an installation outside it. Q22 starts with a confirmed
  signature match and selects quarantine and removal as the response.
  Leave the reason to combine controls to C(iii). Use S1's approval rules
  and S3's installation history to explain the different gaps covered by
  authorization and scanning.
- Exam 1 Q24 decides whether a zone's reports show the jamming pattern.
  Supply device totals and connection results for the same interval in
  several zones. The zone with the most failures still keeps most of its
  devices connected, so the pattern is absent. No zone loses every device,
  so the exhibit never shows the complete loss that Exam 2 A(i) scores
  (batch round 2, #53). Do not ask for the affected
  zone or a frequency scan (batch round 1, #53). All options should
  address the same interference hypothesis. Q25 predicts loss of access
  during a separate, controlled interference event. Q26 uses independently
  verified outcomes and a model cutoff. Neither neighbor nor the model
  may give away the zone or the strength of Q24's evidence. Check each
  question with the other two covered. Exam 2 A(i) identifies the attack
  from S2's gateway diagnostics alone. A(ii) requires S1 and S2 to describe
  where and how to check for electromagnetic noise.
- Exam 1 Q59 requires testing the scope of a model alert across sources.
  Rapid failures across many distinct accounts come from several outside
  addresses, with no retries on one account. Require students to reject a
  proposal to narrow the alert to one source (batch round 1, #53). The logs
  cannot establish password equality. Exam 3 B(i) instead requires the attack
  variant. Include in S4 a numbered audit event independently confirming
  reuse of one candidate password across the attempted accounts, without
  recording any password or naming the attack. Require the finding and the
  sign-in pattern together. Exam 4 Q37 starts after confirmation and asks
  which accounts remain at risk.
- Exam 1 Q10 asks which sign-in succeeds for one account. Show the saved
  verifier, its salt and candidate digest outputs. Require students to select
  the run using that account's saved salt before comparing its digest with
  the verifier. Never ask students to infer whether two accounts use the
  same password. Exam 5 B(iii) owns that cross-account comparison.
- Exam 5 Q50 narrows an existing appliance rule. The source is already
  correct and must keep access to one service. Choose the destination port
  and protocol that remove unintended access to other services. Exam 5
  C(ii) instead adds a missing exception for an authorized source ahead
  of a default deny.
- Exam 1 Q54 asks what happens to a confirmed malicious file after removal.
  E(iv) asks how quarantine isolates a file that remains on the device.
- Exam 1 Q58 combines the supplied monitoring duties of two data classes.
  Weigh gaps in existing coverage against limited capacity.
  E(iii) prioritizes queue integrity after an alert.
  Exam 2 Q50 applies a single classification clause in the storage terms.
- Exam 2 Q25 uses a normal sign-in window and a success timestamp. All
  origins are routine. C(ii) uses an unfamiliar origin during normal hours.
- Exam 3 Q09 compares risk using logged factory credential status, reachability
  and account privileges. Include a credential change that affects the ranking.
  B(i) identifies spraying. On Exam 4 Q37 the campaign is already confirmed.
  Assess how far the risk extends after one account is secured, given the
  sequence of attempts across accounts. Supply the common-password finding
  separately from the sign-in records. Q14 uses a burst of attempts with
  default credentials.
- Exam 4 Q53 supplies a confirmed exposure time and a successful sign-in
  from an unusual network that predates it. Require both conclusions.
  The unexpected origin suggests possible credential theft, and the timing
  excludes this particular exposure as its cause. Include alternatives that
  each get just one conclusion right. B(ii) concerns the visibility of offline guesses.
- Exam 4 Q54 uses the digest retirement clause and asks why efficient
  collisions matter. Q55 documents a revision replacing written passwords
  with a secure password manager (4.3.A.2). Supply the notice's custody
  requirements and permitted users. Exclude length, dictionary-word bans,
  expiry and salting. Q21 handles expiry. B(iii) uses S4's verifier findings
  to prioritize salt and length controls. Exam 5 B(iii) reserves the effect
  of distinct salts on equal passwords.
- Exam 4 A(ii) asks which repeated observation in S1 warrants investigation
  for impersonation. State in the scenario that the site operates only one
  radio for this network. Require two scan times showing the same network
  name advertised concurrently by different radio identifiers. Contrast this
  with a single transmitter changing channels. The pattern alone cannot
  establish intent. A(i) still needs S2 to compare authorization. Exam 3 Q51
  uses the spelling of a network name in a single observation.
- Exam 5 Q32 tests an AI alert's conclusion against the period covered by
  authentication logs and a confirmed hash exposure. A later successful
  sign-in can be the use of a recovered password without proving recovery
  (batch round 1, #53). Print only events after the copy, so no option is
  settled by its time relative to the copy (batch round 2). Reserve the attack variant,
  reset duty and salt effect for B(i)–(iii).
- Exam 5 Q44 evaluates a scheduled digest review against a reporting
  deadline in the terminal output. A(iii) chooses live review of query
  events from the sequence in S2. Q57 applies a field specification to an
  input check in a configuration. Reserve the reason for pairing that
  check with a restricted application role for A(iv). Use S1's permitted
  operations and S2's validation events to explain what the role still
  limits if validation fails. Keep database attack identification in A(i).

### Separating related decisions within each form (#23)

These reservations specify what determines each decision. They keep the same
positions, keys, difficulty, demand and skill-category totals.

| Form | Evidence and decision |
|---|---|
| 1 | Q03 traces a later process event to an earlier one. Leave file-change volume and ransom alerts to E(ii). Q50 filters an unauthorized transfer with one rule or disjoint rules. D(i) and D(ii) own the effect of rule order. |
| 1 | Q07 reads effective group access. Reserve the others-write repair for C(iii). Q51 assesses service disruption visible in an edit log. C(ii) assesses queue integrity after a mode change. |
| 3 | Q15 infers which traffic could have produced a recorded verdict. Use disjoint source address blocks and hold direction, service, protocol and destination constant in every row and candidate. Only source address and action decide. E(i) diagnoses reversed direction, E(iii) specifies the protocol and E(iv) preserves unrelated traffic. |
| 3 | Q12 predicts which logged sample evades signature detection. Omit approval controls. C(iii) needs the approval and scanning evidence in S1 and S3. Q19 reads a proposed mode change with owner execute held constant so D(ii) retains that repair. |
| 4 | Q07 selects the file needed for decryption from tool output. Leave key custody to C and D(i). Q08 infers the research source from observed guesses without naming the attack tested by B(i). Q45 weighs data sensitivity and the trusted network name without the duplicate names used in A(i). |
| 5 | Q30 identifies a rule made redundant by an earlier outbound denial whose range contains it (Astra round 8, #53). C(i) diagnoses the missing exception using a numbered final deny. Q45 identifies an authorized writer with group write held constant, leaving its repair to D(ii). |
| 1 | Q12 applies a time limit to the relevant scan timing on a constrained endpoint. Require the relative speed of the scan methods to identify the applicable table row. Q14 weighs per-device licence costs against required coverage. |
| 2 | Q01 implements an explicit final denial. Use the table's required exceptions to place the fallback so all exceptions remain usable. Q54 predicts which named outbound traffic an added deny fails to stop because the deny names the wrong protocol (batch round 2, #53). Keep the fallback out of Q54 and overlapping exceptions out of Q01. Neither asks for a rule trace or a swap. |
| 2 | Q36 evaluates service loss attributable to a confirmed missed attack amid other logged faults. Q47 only requires recognition of the combined detection methods for a critical service. Q52 weighs processor and memory limits against required headroom on a device capable of local monitoring. |
| 3 | Q01 concerns slowdown of the host application. Q07 weighs peak network throughput and whether signatures are current. Q21 uses the owners in the staff file listing to assess transfer coverage across groups under a cost limit, independently of Q19–20. Q47 alone prioritizes hybrid protection by asset criticality. |
| 3 | Q13 locates a screened subnet from the public and private paths in a diagram. Q33 predicts how isolation limits the impact of a breach. |
| 3 | Q32 compares a file with a known malware digest. Q37 uses the file's own trusted baseline to recognize evidence of change. Q38 locates in the terminal output why a reported mismatch is not yet evidence of change: the Zsh command omitted the SHA-256 option (3.A, batch round 2). This preserves coverage of 5.6.A.3 at Q37 without repeating the digest comparison. Exam 4 Q57 selects a utility and file for a different shell. Keep Exam 3 Q54 on fixed output length. |
| 3 | Q43 evaluates the AI memo's proposed sanitization against the characters that must be removed and the valid data that must survive. Q44 follows a separate input path in the memo's policy to find where a type check is skipped. Neither answer should identify the other's field or defect. |
| 4 | Q06 infers which traffic load would account for a wider detection speed gap with other conditions fixed. Q10 weighs unfamiliar threats against resources. Exam 3 Q56 judges a claim about which unlabeled bid is which method from setup and running costs, with no method to choose. Q22 concerns false alarms only. Q11 compares the cost of centralized endpoint alerting. Q12 allocates closer monitoring by data sensitivity with cost and service impact held equal. |
| 5 | Q10 identifies the adversary category from organized cross-border activity for profit. Q34 starts with vengeance and locates evidence of that motive alone. Omit financial cues and group identity from Q34. |
| 5 | Q19 starts with suspected reliance on client checks. Infer which detail in the design review supports that suspicion from where the web application runs and what type of input it accepts. Omit fixes. Q57 supplies a different field's specification and processing order. Set the check before use, accepting the required format and excluding unsafe control characters. Omit role permissions and query events. |
| 5 | Q51 uses the appliance table to justify why a local detector cannot run. Q14 addresses alert workload. Q54 weighs harm already incurred against loss that endpoint intervention could still prevent after other safeguards failed. |

**Exam 3 Q39 and the calibration exclusion.** Document which host's local
ACL must receive a specified restriction for traffic within a compromised
segment. Use the host assignments and paths in the table to preserve access
on a second machine. Supply the direction and use disjoint rules so reordering
them cannot affect the answer. This uses the local ACL aspect of 4.3.D.2.
Section II E(i) diagnoses a reversed direction from transfer records.

### Separating related decisions across forms (#23)

E1–E5 identify the exams. Each entry names the evidence that must decide
the key. Check that the decisions still differ after removing names, numbers
and option order. In a shared exhibit, check each member with its neighbors
covered and keep their answers out of the other prompts and options.

| LO | Evidence and decision |
|---|---|
| 1.2.A | E1 Q30 locates attempts from a device the owner does not recognize, with normal timing and volume. E2 Q23 compares failure bursts over a stated interval on a live service. E3 Q25 (4.4.D) spaces one account's failures to stay under a lockout rather than bursting them. Keep the success outside normal hours for E2 Q25. |
| 1.5.A | Require a qualified review of a specific defect in each AI proposal. E1 Q39 evaluates a setting that would remove required access. E2 Q31 predicts which events a proposed detection rule would miss. E5 Q18 compares a proposed code change with an unmet requirement the programmer must check. Use a separate requirement from Q19. Naming a reviewer alone never settles the choice. |
| 2.1.F | E3 Q18 explains how a detective control reveals activity and how a corrective response differs. E4 Q35 holds the function constant across plausible choices and uses the table's implementation detail to settle the control type. |
| 2.2.C | E1 Q40 records the severity of direct access to sensitive records when physical access defeats a safeguard. E4 Q51 starts with a high rating and requires evidence that entry controls fail to restrict access to sensitive assets. |
| 2.2.C | E3 Q55 evaluates what becomes reachable from a low-value device when physical access defeats a control. Mark the onward path and the barriers that still hold on the diagram. E5 Q47 compares two risk records with equal low immediate value and equal likelihood. Only one row gives onward access. Require the difference in potential harm in the recorded ratings. Avoid a bare choice of tier in both. |
| 2.4.B | E4 Q36 uses overnight staffing and exterior coverage requirements to plan patrols. E5 Q16 locates the vestibule choke point where the diagram shows traffic converging for continuous guard coverage. |
| 2.4.C | E2 Q06 supplies the camera observation with the motion alert. Use what the camera shows to judge whether entry was unauthorized. E5 Q08 starts with a motion alert in a zone closed at that hour. Use the stated zone and time window to find the clip of a person that confirms the breach and describe what the recorded action shows: switching off panel breakers cuts power without destroying equipment. Describe both actions rather than naming them, because the framework gives them no attack names. Leave piggybacking and tailgating to E3 Q35 and dumpster diving and shoulder surfing to E3 Q34 (batch round 2, Astra round 8 and Fable round 4, #53). |
| 3.3.A | E1 Q19 classifies a segment by the public-facing resources shown on it. E3 Q13 uses the paths between public and private networks with service roles hidden. E4 Q04 starts with the public zone identified. Recognize its typically weaker protection relative to a separate internal subnet while retaining the isolation provided by segmentation. E5 Q03 compares two plans that are already segmented, with equal device totals and equal subnet counts. The largest subnet decides how many other devices one compromise could reach. Leave the before-and-after split, and which peers stay exposed after it, to E2 D(ii) (Astra batch round 3, #53). |
| 3.4.C | E2 Q60 chooses a combination of filters covering all stated internet boundaries. E5 Q12 locates the particular outbound route that bypasses the filters shown on a diagram. |
| 3.4.D | E1 Q34 implements an inbound exception using the required service and destination port in the boundary table. E4 Q38 fixes the service and uses the configuration and supplied address ranges to justify the required source limit. Keep rule order immaterial. |
| 3.5.A | E2 Q11 explains the intervention an inline NIPS can make. E3 Q40 locates the record explaining why attempts continued after a single sensor's alert. Give the sensor mode, since absence of a block alone cannot identify a NIDS. Print no paired NIPS alert (batch round 2, #53). E5 Q46 compares paired records of one event from a known NIDS and NIPS. Attribute the notification and the recorded intervention to their respective sources. |
| 3.5.B | E1 Q26 compares model scores with independently confirmed events to assess actual misses at a high cutoff. Keep location out of the model assessment. E4 Q52 uses a stated detection target and a limit on false alarms to choose how far to lower a cutoff. Supply true and false alert counts at each proposed setting. |
| 3.5.B | E3 Q23 works back from a reported classification to the alert detail that supports it. Match the model's label and maliciousness probability for the same event among unrelated percentages. E5 Q58 applies a fully supplied alert rule to one logged score. Check what the alert means given the estimated probability of malicious activity. An alert alone cannot confirm an attack. Leave cutoff selection and its costs out of both. |
| 3.5.C | E1 Q45 selects a baseline from equally steady periods. Compare capture intervals with independently verified periods of compromise and recovery. Require a representative capture known to be clean throughout. E5 Q28 starts with known-clean intervals in the switch log. Identify the pattern of types and volumes steady enough for the stated tolerance, independently of Q27's scan alert. |
| 5.1.B | E2 Q09 infers how stored content reaches a later viewer's browser from submission and retrieval logs. E4 Q17 uses the number and privileges of repeat viewers to assess the consequences. Keep attack markers and detection in E4 Q16. |
| 5.1.C | E1 Q09 holds likelihood high. Evaluate which property of sensitive records is lost and how serious that loss is under the stated impact criteria. E5 Q52 holds the impact of regulated disclosure high. Justify the risk entry from the likelihood of access under the given exposure conditions. Include an equally regulated file that is unlikely to be reached. |
| 5.4.A | E1 Q36 explains whose public key the sender uses for confidentiality. E5 Q07 starts with successful recovery without a prearranged shared secret. Infer which matching key the recipient needed from the pair. Give the encryption step and omit key custody decisions. |
| 5.5.B | E1 Q56 explains the general purpose of checking field contents. E3 Q43 evaluates cleaning a value for continued use. E4 Q41 predicts the resubmission consequence of rejection. E5 Q57 implements the check at the required processing boundary. |
| 5.6.A | E2 Q45 explains why access to a decoy is suspicious in light of normal work duties. E5 Q59 identifies the monitored decoy among genuine files. Predict which operation can trigger the decoy alert amid edits to real files. Keep timing out of both. |
| 5.6.C | E2 Q58 compares automated and retrospective log reports of the same event. Use event, alert and review times to distinguish live warning from a later report bearing the original event time. E4 Q05 starts with a claim of near-immediate decoy notification. Match the decoy open and notification by file and time within a supplied interval. |
| 5.6.C | E3 Q45 tests the AI memo's claim about what prompt review can save. Give completed and pending actions at the time of intervention and explain which loss can still be limited. E5 Q44 uses a known change and a scheduled digest run to test whether evidence will arrive by a deadline. Supply a change time for a different file from Q43 so the output leaves Q43's comparison window open. E1 Q53 alone tests an unchanged copy escaping digest detection. |
| 5.6.D | E1 Q60 compares same-algorithm terminal results across a rename. Supply file identities and a rename known to preserve content. Require both the expected digest agreement for the rename and recognition of a separate mismatch. E2 Q46 locates a changed release file from paired baseline and current values in a table with fixed names. E3 Q37 starts with a suspected change and selects the log evidence comparing that file with its trusted baseline. Keep attribution and intent open. |
| 5.6.E | E1 Q04 locates a single outlier against the stated limit for one request-length field. E5 Q29 starts with one forwarded request already over the cookie limit and decides what a report may claim: an attempt, not its outcome, and not a script attack. A normal reply cannot show the attempt failed (batch round 2, #53). |

Additional decisions that share a framework statement across forms

| LO | Evidence and decision |
|---|---|
| 3.1.A | E1 Q22 traces how frames with many claimed addresses lead a switch to broadcast traffic to the adversary, with no address counts to read (batch round 2, #53). E5 Q39 supplies the flooding and asks how the chance of capture changes and what a captured report reveals. |
| 3.4.B | E1 Q33 uses service and direction. E3 Q15 uses only source address and verdict. E2 Q54 predicts the effect of adding a deny that names the wrong protocol. E5 Q30 finds the rule made redundant by an earlier outbound denial over a wider range, with every direction in the certified grammar (Astra round 8). Leave a deny hidden behind an earlier allow to E1 D(i) (batch round 2, #53). |
| 4.3.B | E1 Q54 concerns the effect of removing a confirmed file. E3 Q22 chooses containment for a known match without defining removal in an option. |
| 4.4.C | E2 Q12 explains the value of a late interception without quantities. E5 Q54 compares losses already incurred with the amount still preventable. |
| 5.1.A | E1 Q51 establishes disruption after edits. E3 Q20 identifies the class whose permissions made an edit possible. E5 Q06 assesses exposure from unauthorized reading. |
| 5.3.B | E1 Q06 selects the decryption operation. E4 Q59 traces whether both operations use the same password. Neither key depends on a cipher suffix or an output filename. |

## Verification

The generated tables below summarize key distances and same-LO pairs. Wording,
independent solvability and actual reading time require drafted items.

Run `make setup && make check` from the repository root. The following checks
can also be run individually. The tables are derived from the plans. Run
`uv run python tests/blueprint_tables.py` to refresh them after an approved edit.

| Check | Evidence for this batch |
|---|---|
| `uv run apcy blueprint check` | Five complete forms against `specs/framework`, no waivers. Counts and all ten key distances appear below. |
| `uv run apcy registry check` | Exam, study and fixture ownership. The isolated test also runs the registry check without exam content. |
| `uv run pytest -q tests/test_exam_plans.py` | Cross-checks cluster boundaries, set skills, demand, anchors, matrix, registry reservations and generated tables. Checks repeated facts across objectives and compares planned fingerprints across both sections. |
| Calibration exclusions | For every avoided MCQ, reject the same shape paired with either its LO or normalized concept regardless of exhibit or direction. Exclude both the sample device role and its second attack independently. |
| `uv run apcy blueprint check blueprints/fixtures --index blueprints/fixtures/index.yaml --exams 2` | The miniature batch uses the same vocabulary. Refresh it with `uv run python tests/blueprint_fixture_gen.py --write` when the vocabulary changes. |

<!-- Derived by tests/blueprint_tables.py -->
## Section I counts and distances

All allocations below are R6 assumptions. Counts include set members.

| Unit | exam-1 | exam-2 | exam-3 | exam-4 | exam-5 |
|---|---|---|---|---|---|
| 1 | 6 | 6 | 6 | 7 | 6 |
| 2 | 10 | 10 | 10 | 10 | 10 |
| 3 | 14 | 14 | 14 | 13 | 14 |
| 4 | 14 | 14 | 14 | 14 | 14 |
| 5 | 16 | 16 | 16 | 16 | 16 |

| Topic | exam-1 | exam-2 | exam-3 | exam-4 | exam-5 |
|---|---|---|---|---|---|
| 1.1 | 1 | 1 | 2 | 1 | 1 |
| 1.2 | 2 | 2 | 1 | 1 | 1 |
| 1.3 | 1 | 1 | 1 | 2 | 1 |
| 1.4 | 1 | 1 | 1 | 2 | 1 |
| 1.5 | 1 | 1 | 1 | 1 | 2 |
| 2.1 | 3 | 4 | 4 | 4 | 4 |
| 2.2 | 3 | 2 | 2 | 3 | 2 |
| 2.3 | 1 | 2 | 2 | 1 | 1 |
| 2.4 | 3 | 2 | 2 | 2 | 3 |
| 3.1 | 3 | 3 | 3 | 3 | 3 |
| 3.2 | 1 | 2 | 2 | 1 | 1 |
| 3.3 | 2 | 1 | 2 | 2 | 2 |
| 3.4 | 3 | 3 | 2 | 2 | 3 |
| 3.5 | 5 | 5 | 5 | 5 | 5 |
| 4.1 | 3 | 4 | 3 | 3 | 4 |
| 4.2 | 4 | 4 | 3 | 3 | 4 |
| 4.3 | 2 | 2 | 3 | 3 | 2 |
| 4.4 | 5 | 4 | 5 | 5 | 4 |
| 5.1 | 3 | 3 | 3 | 3 | 3 |
| 5.2 | 3 | 3 | 3 | 3 | 2 |
| 5.3 | 2 | 2 | 1 | 2 | 2 |
| 5.4 | 2 | 2 | 2 | 2 | 2 |
| 5.5 | 1 | 1 | 2 | 1 | 2 |
| 5.6 | 5 | 5 | 5 | 5 | 5 |

| Skill | exam-1 | exam-2 | exam-3 | exam-4 | exam-5 |
|---|---|---|---|---|---|
| 1.A | 6 | 7 | 6 | 7 | 7 |
| 1.B | 5 | 5 | 6 | 5 | 5 |
| 1.C | 3 | 4 | 3 | 3 | 4 |
| 1.D | 4 | 4 | 3 | 4 | 4 |
| 2.A | 7 | 6 | 8 | 6 | 6 |
| 2.B | 6 | 4 | 4 | 4 | 4 |
| 2.C | 6 | 5 | 6 | 7 | 7 |
| 2.D | 5 | 8 | 5 | 6 | 5 |
| 3.A | 5 | 4 | 8 | 5 | 6 |
| 3.B | 4 | 3 | 3 | 4 | 4 |
| 3.C | 4 | 5 | 4 | 5 | 3 |
| 3.D | 5 | 5 | 4 | 4 | 5 |

| Stimulus | exam-1 | exam-2 | exam-3 | exam-4 | exam-5 |
|---|---|---|---|---|---|
| log | 13 | 14 | 13 | 12 | 14 |
| config-table | 10 | 8 | 10 | 10 | 9 |
| message-document | 8 | 10 | 8 | 9 | 8 |
| command-output | 5 | 4 | 5 | 5 | 5 |
| figure | 4 | 4 | 4 | 4 | 4 |
| stem-only | 20 | 20 | 20 | 20 | 20 |

| Difficulty | exam-1 | exam-2 | exam-3 | exam-4 | exam-5 |
|---|---|---|---|---|---|
| easy | 16 | 14 | 16 | 14 | 15 |
| medium | 29 | 32 | 29 | 31 | 29 |
| hard | 15 | 14 | 15 | 15 | 16 |

| Planned key | exam-1 | exam-2 | exam-3 | exam-4 | exam-5 |
|---|---|---|---|---|---|
| A | 15 | 15 | 15 | 15 | 15 |
| B | 15 | 15 | 15 | 15 | 15 |
| C | 15 | 15 | 15 | 15 | 15 |
| D | 15 | 15 | 15 | 15 | 15 |

| Option order | exam-1 | exam-2 | exam-3 | exam-4 | exam-5 |
|---|---|---|---|---|---|
| free | 54 | 57 | 56 | 57 | 54 |
| natural-numeric | 2 | 1 | 3 | 1 | 5 |
| alpha | 4 | 2 | 1 | 2 | 1 |

| Cluster (batch total) | exam-1 | exam-2 | exam-3 | exam-4 | exam-5 |
|---|---|---|---|---|---|
| A3.1 (16) | 3 | 4 | 3 | 3 | 3 |
| A3.2 (12) | 1 | 3 | 3 | 2 | 3 |
| A3.3 (21) | 4 | 5 | 3 | 3 | 6 |
| A3.4 (24) | 5 | 4 | 5 | 5 | 5 |
| A3.5 (31) | 4 | 8 | 6 | 7 | 6 |
| A3.6 (29) | 7 | 5 | 6 | 5 | 6 |
| A3.7 (27) | 7 | 2 | 8 | 6 | 4 |
| A3.8 (29) | 7 | 6 | 4 | 7 | 5 |
| A3.9 (31) | 6 | 7 | 6 | 6 | 6 |
| A3.10 (39) | 7 | 9 | 7 | 9 | 7 |
| A3.11 (41) | 9 | 7 | 9 | 7 | 9 |

| Cognitive demand | exam-1 | exam-2 | exam-3 | exam-4 | exam-5 |
|---|---|---|---|---|---|
| recognition | 20 | 20 | 20 | 20 | 20 |
| application | 20 | 20 | 20 | 20 | 20 |
| judgment | 20 | 20 | 20 | 20 | 20 |

| Form checks | exam-1 | exam-2 | exam-3 | exam-4 | exam-5 |
|---|---|---|---|---|---|
| Skill categories 1 / 2 / 3 | 18 / 24 / 18 | 20 / 23 / 17 | 18 / 23 / 19 | 19 / 23 / 18 | 20 / 22 / 18 |
| AI output reviews | 4 | 3 | 4 | 4 | 4 |
| In sets | 16 | 16 | 16 | 16 | 16 |
| Distinct LOs | 59 | 60 | 59 | 59 | 60 |
| Distinct EKs | 80 | 76 | 78 | 73 | 81 |
| Mean difficulty | 1.983 | 2.000 | 1.983 | 2.017 | 2.017 |
| Hard by quarter | 3 / 3 / 5 / 4 | 3 / 3 / 4 / 4 | 3 / 3 / 5 / 4 | 4 / 4 / 4 / 3 | 4 / 4 / 3 / 5 |

| Key positions differing | exam-1 | exam-2 | exam-3 | exam-4 | exam-5 |
|---|---|---|---|---|---|
| exam-1 | — | 46 | 47 | 44 | 46 |
| exam-2 | 46 | — | 44 | 44 | 46 |
| exam-3 | 47 | 44 | — | 44 | 45 |
| exam-4 | 44 | 44 | 44 | — | 51 |
| exam-5 | 46 | 46 | 45 | 51 | — |

| Planned keys by question | exam-1 | exam-2 | exam-3 | exam-4 | exam-5 |
|---|---|---|---|---|---|
| 1–10 | CDBCDDABAB | ACAACCBCDA | DAACBDDCDA | CABDCCCDCB | DBCBBCDBBC |
| 11–20 | DAACBCDBBD | DABACBDDAD | DDABABCCCB | BABDCBBDCC | AADDCADBDC |
| 21–30 | BCADCDADAA | CCBBCBBAAD | CAADADCBAC | BAADADBABD | DDABACDCAA |
| 31–40 | CABDCBBACC | CADCBCABDC | CBDCBBCADD | CBDAADBDBC | ACBDDCAADA |
| 41–50 | AADABADDCB | DABDBBDADD | BDCCACBCDB | BDAACDCACA | CBCCBCDBCA |
| 51–60 | CDBBDCACBC | DCACCABBBD | BDAABDBAAB | DDDBACBACA | BBAADBCBAD |

| Set · positions and skills | exam-1 | exam-2 | exam-3 | exam-4 | exam-5 |
|---|---|---|---|---|---|
| s01 | 15–17 · 1.B, 1.A, 2.A | 17–19 · 1.A, 2.A, 1.B | 19–21 · 2.D, 1.B, 3.B | 16–18 · 3.D, 1.C, 3.A | 18–20 · 2.C, 1.B, 2.B |
| s02 | 24–26 · 3.D, 1.A, 3.C | 23–26 · 1.A, 2.D, 3.D, 3.A | 27–29 · 1.C, 2.C, 1.A | 25–27 · 2.B, 1.A, 1.A | 26–28 · 1.B, 3.D, 3.B |
| s03 | 32–34 · 1.B, 2.C, 2.D | 31–33 · 3.C, 2.D, 1.C | 34–36 · 3.D, 1.A, 2.A | 33–36 · 1.C, 2.B, 2.A, 3.B | 35–38 · 1.B, 2.B, 1.C, 1.A |
| s04 | 40–43 · 1.D, 2.B, 3.A, 2.C | 39–41 · 1.B, 1.D, 2.B | 42–45 · 3.A, 2.C, 1.B, 3.C | 44–46 · 1.A, 2.B, 1.B | 43–45 · 3.D, 3.C, 2.C |
| s05 | 51–53 · 1.C, 3.A, 3.C | 48–50 · 2.A, 1.D, 3.B | 50–52 · 2.D, 3.D, 1.D | 53–55 · 3.D, 2.A, 2.D | 49–51 · 1.A, 2.D, 3.B |

## Section II source kinds by part

| Part | exam-1 | exam-2 | exam-3 | exam-4 | exam-5 |
|---|---|---|---|---|---|
| A | log + table | log + mixed | log + table | log + table | log + table |
| B | log + table | mixed + table | log | table | table |
| C | table | log + table | log + table | table | log + table |
| D | log + table | mixed | table | table | table |
| E | log + table | mixed + table | log + table | log + table | table |

The planned grids differ in 44–51 positions. Of the 474 same-LO slot pairs, 275 differ in two fingerprint fields and 199 differ in all three. The plans use 300 distinct MCQ concept labels.

## Section I fingerprints by LO and exam

The batch uses 298 of 335 EKs (89.0%). Cells give question number, task shape, evidence kind, direction and concept. The minimum distance Δ counts differences in the first three fingerprint fields across all pairs for that LO, including pairs on one form. Concept does not count.

| LO (min Δ) | exam-1 | exam-2 | exam-3 | exam-4 | exam-5 |
|---|---|---|---|---|---|
| 1.1.A (2) | — | **14** infer / message-body / forward<br>information-elicitation | **11** compare / scenario-fact / forward<br>deadline-versus-threat | — | — |
| 1.1.B (3) | **15** explain / message-body / forward<br>fear-driven-compliance | — | — | **56** predict / scenario-fact / consequence<br>compressed-deliberation | — |
| 1.1.C (2) | — | — | **27** predict / message-body / consequence<br>exposed-login-code | — | **35** trace / message-body / forward<br>counterfeit-sign-in-loss |
| 1.2.A (2) | **30** locate / log-line / inverse<br>atypical-login-cluster | **23** compare / event-sequence / inverse<br>guessing-warning-pattern | — | — | — |
| 1.2.B (2) | — | **03** explain / scenario-fact / forward<br>predictable-date-substitution | — | **08** infer / scenario-fact / inverse<br>dictionary-guess-source | — |
| 1.2.C (2) | **05** choose / scenario-fact / remedy<br>unique-passphrase-storage | — | **28** evaluate / policy-clause / consequence<br>code-sharing-residual-risk | — | **36** compare / policy-clause / remedy<br>personal-hints-and-second-factor |
| 1.3.A (2) | — | — | **60** classify / scenario-fact / forward<br>novel-tool-capability | — | **34** locate / scenario-fact / inverse<br>adversary-motivation |
| 1.3.B (3) | **25** predict / log-line / consequence<br>jammed-wireless-availability | — | — | **44** classify / message-body / forward<br>beacon-survey-activity | — |
| 1.3.C (3) | — | **51** trace / diagram-element / consequence<br>vpn-observer-shift | — | **45** choose / policy-clause / remedy<br>trusted-name-and-data-sensitivity | — |
| 1.4.A (2) | — | **05** predict / scenario-fact / consequence<br>fluent-message-trust | **08** explain / scenario-fact / forward<br>synthetic-voice-trust | **26** infer / message-body / forward<br>polluted-training-sources | — |
| 1.4.B (2) | **17** apply-rule / policy-clause / remedy<br>shared-secret-check | — | — | **25** choose / message-body / remedy<br>independent-checks | **53** explain / scenario-fact / remedy<br>chatbot-disclosure-restraint |
| 1.5.A (2) | **39** evaluate / config-setting / remedy<br>proposed-access-restriction | **31** predict / message-body / consequence<br>unreviewed-detection-rule | — | — | **18** compare / message-body / forward<br>code-review-accountability |
| 1.5.B (3) | — | — | **42** explain / message-body / forward<br>rapid-event-labeling | **01** evaluate / alert-detail / consequence<br>automatic-response-delay | **22** infer / scenario-fact / inverse<br>event-volume-bottleneck |
| 2.1.A (2) | **16** classify / message-body / forward<br>authority-claim | — | **29** infer / message-body / inverse<br>fabricated-support-role | — | **38** compare / message-body / consequence<br>scarcity-versus-urgency-effects |
| 2.1.B (2) | — | **17** infer / message-body / forward<br>authorized-insider-status | — | **27** locate / message-body / inverse<br>cause-driven-motive | **10** compare / scenario-fact / forward<br>organized-financial-motive |
| 2.1.C (2) | — | **28** trace / log-line / forward<br>initial-foothold-sequence | **46** compare / event-sequence / forward<br>persistence-versus-movement | — | **56** infer / log-line / consequence<br>missing-activity-records |
| 2.1.D (2) | **57** document / table-row / forward<br>risk-register-completeness | **07** compare / scenario-fact / forward<br>adversary-capability-weight | — | **24** classify / scenario-fact / inverse<br>threatened-intangible-asset | **33** translate / table-row / consequence<br>annual-operational-loss-record |
| 2.1.E (2) | — | **42** evaluate / scenario-fact / consequence<br>retained-exposure | — | **60** compare / scenario-fact / remedy<br>activity-retirement-cost | — |
| 2.1.F (2) | — | — | **18** explain / scenario-fact / forward<br>corrective-versus-detective | **35** classify / config-setting / forward<br>control-type-and-function | — |
| 2.1.G (3) | **43** predict / policy-clause / consequence<br>surviving-access-barrier | — | **24** choose / scenario-fact / remedy<br>complementary-controls | — | — |
| 2.2.A (2) | **18** classify / scenario-fact / forward<br>discarded-record-recovery | — | **35** compare / log-line / forward<br>assisted-entry-awareness | **31** locate / diagram-element / inverse<br>visual-observation-route | **01** infer / event-sequence / forward<br>duplicated-badge-activity |
| 2.2.B (2) | **49** trace / diagram-element / consequence<br>single-power-dependency | **19** explain / message-body / consequence<br>physical-copy-exposure | — | **33** prioritize / table-row / forward<br>outage-severity | — |
| 2.2.C (2) | **40** document / message-body / forward<br>open-records-room-rating | **34** apply-rule / scenario-fact / forward<br>unlikely-low-value-loss | **55** evaluate / diagram-element / consequence<br>secondary-access-foothold | **51** justify / scenario-fact / inverse<br>uncontrolled-entry-rating | **47** compare / table-row / forward<br>indirect-physical-risk |
| 2.3.A (2) | — | **53** classify / scenario-fact / forward<br>clean-desk-requirement | **30** locate / scenario-fact / inverse<br>badge-training-objective | — | — |
| 2.3.B (2) | **41** choose / policy-clause / remedy<br>badge-and-cabinet-layers | **15** prioritize / diagram-element / remedy<br>perimeter-and-entry-barriers | **36** explain / log-line / remedy<br>single-person-passage | **34** compare / table-row / remedy<br>standby-power-coverage | **25** evaluate / scenario-fact / remedy<br>removable-device-controls |
| 2.4.A (2) | **42** explain / message-body / inverse<br>guard-intervention-cue | — | **10** infer / scenario-fact / inverse<br>motion-sensor-purpose | **50** locate / diagram-element / forward<br>recorded-camera-coverage | **02** classify / scenario-fact / forward<br>personnel-reporting |
| 2.4.B (2) | **23** choose / diagram-element / remedy<br>tamper-resistant-sightline | **37** evaluate / diagram-element / consequence<br>hallway-nuisance-alarms | — | **36** apply-rule / table-row / remedy<br>guard-coverage-plan | **16** locate / diagram-element / forward<br>stationary-guard-at-vestibule-chokepoint |
| 2.4.C (2) | **35** compare / log-line / forward<br>abnormal-door-dwell | **06** infer / alert-detail / forward<br>motion-alert-corroboration | **34** trace / event-sequence / forward<br>camera-route-reconstruction | — | **08** apply-rule / log-line / inverse<br>closed-zone-breaker-tampering |
| 3.1.A (2) | **22** trace / scenario-fact / forward<br>flooded-switch-broadcast-capture | **02** classify / log-line / forward<br>misdirected-name-record | **26** infer / log-line / inverse<br>broadcast-denial-signal | **58** explain / diagram-element / forward<br>false-address-binding | **39** predict / scenario-fact / consequence<br>broadcast-exposure |
| 3.1.B (2) | **32** trace / table-row / consequence<br>unfiltered-disruption-route | **33** evaluate / message-body / consequence<br>exposed-switch-risk | **31** explain / diagram-element / forward<br>unauthorized-access-point-path | **46** trace / message-body / forward<br>exposed-wireless-payload | **26** predict / event-sequence / consequence<br>peer-device-reach |
| 3.1.C (2) | **31** document / scenario-fact / forward<br>low-yield-network-exposure | **10** evaluate / table-row / forward<br>traffic-integrity-rating | **52** justify / table-row / inverse<br>scanner-disclosure-record | **30** document / log-line / consequence<br>service-interruption-risk | **09** compare / diagram-element / consequence<br>critical-segment-spillover |
| 3.2.A (2) | — | **32** apply-rule / policy-clause / remedy<br>port-security-record | **48** classify / scenario-fact / forward<br>remote-tunnel-policy | **49** locate / scenario-fact / inverse<br>wireless-policy-scope | **24** explain / policy-clause / forward<br>router-account-policy |
| 3.2.B (2) | **38** apply-rule / scenario-fact / remedy<br>wireless-encryption-upgrade | **27** choose / diagram-element / remedy<br>signal-footprint-adjustment | **50** compare / config-setting / forward<br>beacon-and-protection-settings | — | — |
| 3.3.A (2) | **19** classify / diagram-element / forward<br>screened-subnet-role | **08** choose / scenario-fact / forward<br>virtual-lan-recognition | **13** locate / diagram-element / inverse<br>screened-zone-between-public-and-private-networks | **04** compare / scenario-fact / inverse<br>public-zone-versus-internal-segment | **03** compare / diagram-element / consequence<br>largest-subnet-sets-breach-reach |
| 3.3.B (2) | **47** choose / diagram-element / remedy<br>isolation-and-zone-policy | — | **33** predict / scenario-fact / consequence<br>restricted-cross-zone-impact | **32** explain / config-setting / consequence<br>switch-port-limit | **21** compare / scenario-fact / forward<br>distinct-zone-safeguards |
| 3.4.A (3) | **13** explain / message-body / forward<br>connection-state-awareness | — | — | **19** compare / table-row / consequence<br>return-traffic-treatment | **48** locate / scenario-fact / inverse<br>application-inspection-capability |
| 3.4.B (2) | **33** apply-rule / table-row / forward<br>outbound-service-decision | **54** predict / config-setting / consequence<br>protocol-mismatched-outbound-deny | **15** infer / table-row / inverse<br>source-address-and-action-match | — | **30** evaluate / config-setting / forward<br>redundant-rule-under-wider-deny |
| 3.4.C (2) | — | **60** choose / scenario-fact / remedy<br>all-internet-boundaries | **58** prioritize / diagram-element / remedy<br>independent-zone-filters | — | **12** locate / diagram-element / forward<br>uncovered-egress-path |
| 3.4.D (2) | **34** choose / config-setting / remedy<br>server-port-inbound-exception | **01** apply-rule / table-row / remedy<br>explicit-final-denial | — | **38** justify / config-setting / inverse<br>required-source-boundary | — |
| 3.5.A (2) | **11** explain / log-line / forward<br>multi-device-correlation | **11** explain / scenario-fact / consequence<br>inline-automatic-blocking | **40** locate / log-line / inverse<br>passive-sensor-cannot-stop-attempts | **15** infer / scenario-fact / forward<br>network-record-origin | **46** compare / log-line / consequence<br>sensor-and-blocker-events |
| 3.5.B (2) | **26** evaluate / alert-detail / consequence<br>model-cutoff-misses | **56** explain / alert-detail / forward<br>high-volume-event-sorting | **23** infer / alert-detail / inverse<br>maliciousness-probability | **52** choose / alert-detail / remedy<br>lowered-alarm-threshold | **58** apply-rule / log-line / forward<br>model-score-interpretation |
| 3.5.C (2) | **45** evaluate / table-row / remedy<br>clean-traffic-baseline | **47** choose / scenario-fact / forward<br>hybrid-monitoring-for-critical-service | **07** prioritize / scenario-fact / remedy<br>peak-traffic-monitor-with-current-signatures | **10** justify / scenario-fact / inverse<br>novel-threat-resource-fit | **28** apply-rule / log-line / inverse<br>baseline-suitability |
| 3.5.D (2) | **02** predict / scenario-fact / consequence<br>investigation-fatigue | **36** evaluate / log-line / consequence<br>service-loss-after-a-missed-attack | **56** evaluate / scenario-fact / forward<br>detector-cost-claim | **06** infer / scenario-fact / inverse<br>traffic-volume-behind-network-detection-lag | **14** prioritize / table-row / remedy<br>alert-workload-reduction |
| 3.5.E (2) | **24** infer / log-line / forward<br>partial-zone-loss-short-of-jamming-pattern | **16** trace / event-sequence / forward<br>switch-address-surge | **51** locate / table-row / forward<br>deceptive-network-name | **39** justify / log-line / inverse<br>redirection-record-check | **27** evaluate / alert-detail / forward<br>unusual-internal-scan |
| 4.1.A (2) | **44** classify / scenario-fact / forward<br>embedded-controller-exposure | **55** infer / scenario-fact / inverse<br>shared-service-role | — | **48** compare / diagram-element / forward<br>handheld-computing-role | **49** locate / table-row / forward<br>connected-appliance-role |
| 4.1.B (2) | **01** trace / log-line / forward<br>self-propagating-malware | **57** classify / command-output / forward<br>memory-resident-threat | **53** compare / scenario-fact / forward<br>conditional-trigger-versus-concealed-control | — | **05** locate / log-line / inverse<br>disguised-software-indicator |
| 4.1.C (2) | — | **39** infer / table-row / consequence<br>unpatched-system-route | **49** trace / log-line / consequence<br>removable-media-autorun | **42** infer / scenario-fact / forward<br>firmware-configuration-risk | **11** compare / command-output / forward<br>unfiltered-service-access |
| 4.1.D (2) | **21** document / table-row / forward<br>remote-device-risk | **40** evaluate / config-setting / forward<br>essential-node-likelihood | **03** apply-rule / scenario-fact / forward<br>limited-device-damage | **09** infer / log-line / consequence<br>storage-extortion-severity | **17** compare / scenario-fact / consequence<br>sensitive-endpoint-rating |
| 4.2.A (2) | **10** compare / crypto-parameter / consequence<br>salted-verification-outcomes | **21** choose / crypto-parameter / remedy<br>retired-hash-replacement | **54** explain / scenario-fact / forward<br>repeatable-digest-length | **54** explain / policy-clause / consequence<br>deprecated-digest-collision-weakness | **31** compare / scenario-fact / inverse<br>collision-risk-conditions |
| 4.2.B (2) | **28** compare / scenario-fact / consequence<br>service-lockout-limits | **44** predict / log-line / consequence<br>reuse-across-accounts | **09** compare / log-line / forward<br>relative-risk-of-unchanged-factory-logins | **37** evaluate / event-sequence / forward<br>account-risk-across-a-confirmed-password-spray | **37** evaluate / message-body / consequence<br>password-only-rights |
| 4.2.C (2) | **37** evaluate / scenario-fact / remedy<br>pre-access-identity-checks-under-recall-and-copying-constraints | **30** compare / scenario-fact / forward<br>possession-and-biometric-pair | — | — | **15** predict / scenario-fact / consequence<br>changed-location-acceptance |
| 4.2.D (2) | **08** apply-rule / table-row / remedy<br>lockout-threshold | **24** choose / log-line / remedy<br>history-window-setting | **14** evaluate / config-setting / remedy<br>length-and-complexity-policy | **21** predict / config-setting / consequence<br>predictable-replacements-under-mandatory-expiry | **41** document / scenario-fact / forward<br>minimum-length-compliance |
| 4.3.A (2) | — | **18** classify / policy-clause / forward<br>peripheral-use-policy | **06** apply-rule / message-body / remedy<br>managed-installation-request | **55** document / policy-clause / remedy<br>password-policy-revision | — |
| 4.3.B (2) | **54** explain / scenario-fact / forward<br>removal-deletes-confirmed-malicious-file | — | **22** choose / scenario-fact / remedy<br>known-malware-containment | **29** infer / scenario-fact / inverse<br>matching-signature-evidence | — |
| 4.3.C (2) | — | **41** choose / config-setting / remedy<br>os-and-application-updates | — | **40** document / command-output / remedy<br>security-update-status | **13** evaluate / log-line / consequence<br>update-coverage-gap |
| 4.3.D (2) | **50** apply-rule / config-setting / remedy<br>unauthorized-transfer-filter | — | **39** document / table-row / forward<br>local-acl-placement-for-internal-traffic | — | **50** choose / table-row / remedy<br>service-specific-source-filter |
| 4.4.A (2) | **03** trace / event-sequence / inverse<br>prior-process-events<br><br>**48** locate / command-output / inverse<br>unexpected-service-entry | **26** infer / event-sequence / forward<br>elevated-access-trail | **32** compare / crypto-parameter / forward<br>known-malware-digest | **03** apply-rule / log-line / forward<br>system-event-indicator | **40** infer / log-line / inverse<br>expected-behavior-indicator |
| 4.4.B (2) | **14** choose / scenario-fact / remedy<br>per-device-licence-coverage | **52** evaluate / scenario-fact / forward<br>detector-fit-under-cpu-and-memory-limits | **47** prioritize / table-row / remedy<br>sensitive-endpoint-pair | **11** compare / table-row / forward<br>central-alerting-budget | **51** justify / table-row / inverse<br>limited-local-capacity |
| 4.4.C (2) | **12** apply-rule / table-row / consequence<br>endpoint-scan-latency-against-alert-deadline | **12** explain / scenario-fact / consequence<br>late-interception-value | **01** evaluate / scenario-fact / forward<br>resource-contention<br><br>**12** predict / log-line / consequence<br>signature-evasion-gap | **22** infer / scenario-fact / inverse<br>low-false-alarm-profile | **54** prioritize / scenario-fact / remedy<br>preventable-loss-after-perimeter-bypass |
| 4.4.D (2) | **59** infer / log-line / forward<br>distributed-source-spray-scope | **25** locate / log-line / inverse<br>successful-login-outside-stated-hours | **25** evaluate / event-sequence / forward<br>lockout-paced-account-failures | **14** compare / event-sequence / inverse<br>default-login-burst<br><br>**53** explain / message-body / consequence<br>suspicious-origin-predating-reported-exposure | **32** justify / alert-detail / forward<br>logged-use-after-hash-exposure |
| 5.1.A (2) | **51** evaluate / log-line / consequence<br>shared-edit-disruption | **22** predict / scenario-fact / consequence<br>unencrypted-media-theft | **20** trace / permission-bits / consequence<br>unauthorized-edit-path | **13** explain / scenario-fact / forward<br>excessive-administrator-reach | **06** infer / log-line / forward<br>illicit-read-severity |
| 5.1.B (2) | **46** trace / scenario-fact / consequence<br>excess-input-damage | **09** infer / log-line / forward<br>persistent-script-effect | **44** trace / policy-clause / forward<br>unchecked-input-boundary | **17** evaluate / event-sequence / consequence<br>repeated-viewer-exposure | **19** infer / message-body / inverse<br>input-trust-assumption |
| 5.1.C (2) | **09** evaluate / scenario-fact / forward<br>sensitive-record-loss | **49** document / message-body / forward<br>restricted-data-risk | **05** apply-rule / scenario-fact / inverse<br>low-sensitivity-file-rating | **23** translate / table-row / forward<br>data-integrity-risk-record | **52** justify / scenario-fact / consequence<br>regulated-file-loss |
| 5.2.A (2) | **20** choose / scenario-fact / remedy<br>lifecycle-protection-pair | **48** explain / policy-clause / forward<br>handling-label-purpose | — | **20** classify / scenario-fact / forward<br>sensitive-record-class | — |
| 5.2.B (2) | — | **13** explain / scenario-fact / forward<br>key-management-policy | **16** classify / scenario-fact / inverse<br>web-protection-scope | — | — |
| 5.2.C (2) | **29** evaluate / scenario-fact / remedy<br>restricted-role-bundle | — | **41** apply-rule / table-row / forward<br>confidentiality-level-decision | **43** infer / scenario-fact / forward<br>discretionary-owner-authority | **60** document / config-setting / forward<br>rule-based-operation-condition |
| 5.2.D (2) | **07** infer / permission-bits / forward<br>effective-group-access | **59** apply-rule / permission-bits / remedy<br>symbolic-execute-removal | **19** predict / permission-bits / consequence<br>proposed-mode-outcome | **02** locate / permission-bits / inverse<br>extended-permission-indicator | **45** compare / command-output / forward<br>authorized-writer-class |
| 5.3.A (2) | **27** classify / scenario-fact / forward<br>ciphertext-state | **20** compare / scenario-fact / consequence<br>shared-key-search-effort | — | **28** choose / scenario-fact / remedy<br>shared-secret-handling | **23** explain / scenario-fact / inverse<br>chunk-processing-characteristic |
| 5.3.B (2) | **06** apply-rule / command-output / remedy<br>select-file-decryption-operation | **04** compare / crypto-parameter / forward<br>invariant-block-size | **59** explain / scenario-fact / forward<br>stored-file-aes | **59** trace / command-output / forward<br>password-consistency-across-file-operations | **42** locate / command-output / inverse<br>symmetric-tool-recognition |
| 5.4.A (2) | **36** explain / scenario-fact / forward<br>public-encryption-role | **43** choose / scenario-fact / remedy<br>private-key-custody | — | — | **07** infer / scenario-fact / inverse<br>recipient-key-requirement |
| 5.4.B (2) | **55** calculate / scenario-fact / forward<br>binary-keyspace | — | **57** evaluate / crypto-parameter / consequence<br>same-algorithm-strength | **47** infer / scenario-fact / inverse<br>key-length-from-average-guesses | **04** predict / scenario-fact / consequence<br>hardware-speed-and-key-choice |
| 5.4.C (2) | — | **35** locate / command-output / forward<br>public-export-artifact | **02** classify / scenario-fact / forward<br>asymmetric-family-recognition | **07** apply-rule / command-output / remedy<br>decryption-key-selection | — |
| 5.5.A (2) | — | **38** evaluate / scenario-fact / consequence<br>vendor-accountability | **04** choose / config-setting / remedy<br>protective-initial-settings | — | **20** evaluate / policy-clause / remedy<br>development-stage-safeguards |
| 5.5.B (2) | **56** explain / scenario-fact / forward<br>data-entry-checks | — | **43** evaluate / message-body / remedy<br>unsafe-character-filtering | **41** predict / scenario-fact / consequence<br>rejected-untrusted-data | **57** apply-rule / config-setting / remedy<br>boundary-validation-change |
| 5.6.A (2) | **52** locate / log-line / forward<br>audit-attribution | **45** explain / scenario-fact / forward<br>why-decoy-access-is-unusual | **37** infer / log-line / inverse<br>digest-inventory-signal | **18** trace / event-sequence / inverse<br>audit-sequence-for-submission | **59** predict / scenario-fact / consequence<br>which-file-event-triggers-decoy-alert |
| 5.6.B (2) | **58** apply-rule / scenario-fact / remedy<br>monitoring-gaps-across-regulated-data-classes | **50** choose / policy-clause / remedy<br>classification-led-monitoring | **21** evaluate / command-output / remedy<br>transfer-monitoring-across-staff-file-owners | **12** compare / scenario-fact / forward<br>closer-monitoring-for-sensitive-data | **55** justify / scenario-fact / inverse<br>affordable-integrity-monitoring |
| 5.6.C (2) | **53** predict / alert-detail / consequence<br>unchanged-copy-blind-spot | **58** compare / log-line / forward<br>live-and-late-alerts | **45** explain / message-body / consequence<br>immediate-review-benefit | **05** infer / log-line / inverse<br>decoy-notification-timing | **44** evaluate / command-output / forward<br>retrospective-review-limit |
| 5.6.D (2) | **60** compare / command-output / forward<br>baseline-digest-mismatch | **46** locate / table-row / forward<br>modified-release-file | **38** locate / command-output / inverse<br>missing-sha256-option-mismatch | **57** choose / command-output / remedy<br>matching-digest-utility | **43** trace / crypto-parameter / forward<br>change-window-between-last-match-and-first-mismatch |
| 5.6.E (2) | **04** locate / log-line / forward<br>excessive-request-length | **29** trace / event-sequence / forward<br>suspicious-query-field | **17** compare / log-line / inverse<br>abnormal-path-evidence | **16** infer / alert-detail / forward<br>client-script-alert | **29** evaluate / alert-detail / inverse<br>oversized-cookie-report-claim |
