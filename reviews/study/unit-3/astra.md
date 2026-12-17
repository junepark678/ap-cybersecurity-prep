# Independent review of the Unit 3 guides for issue 56

A is `ab2261b`. B is `5d5e633`. The comparison base for the gates is `d85d58b`. I worked within ROOM-CLEAN. I read the issue body, extracted both sets of questions with `git show` and a script that cuts at each answer heading, then used the certified Unit 3 index and scope rules. For A's dependent questions I also extracted the pre-question tables, policy context and relevant address lines, including worked examples. Neither answer key was in those extracts. I saved the following responses before opening either key.

## Blind responses to A

### A 3.1

1. ARP poisoning. Inspect the gateway's ARP cache for a changed IP to hardware-address mapping.
2. Look for evidence that someone entered real credentials and that the fake site received them. A redirect or a page view alone cannot establish capture.
3. Availability. Many devices flood the same victim with replies, denying service to legitimate users. That distributed source pattern qualifies as DDoS.
4. The rogue access point already connects directly to the staff LAN. Radio clients enter behind the internet firewall and never traverse its rules.
5. Moderate. A visitor can readily gather device information but gains no demonstrated access to work or print data.

### A 3.2

1. The ban on local accounts fails. Even this one local login evades the central-only requirement.
2. Deny. Passing MFA establishes identity. The role also needs authorization to use this VPN.
3. Redirect the antenna inward and restore enough power to cover both work areas. Retest both areas and the bus stop outside.
4. Disable WPS and look for evidence of individual EAP authentication on the approved server. An allowed device address does not identify the human user.

### A 3.3

1. Assign their switch ports to different VLANs.
2. Deny the new connection. The .40.25 source belongs to the DMZ. Only staff sources qualify to initiate loan requests.
3. Missing intersegment access control. Filtering between the routed ranges must restrict which sources can reach which services.
4. Limit the number of learned hardware addresses via port security. Allow the expected legitimate devices on this specific port, including any shared equipment.

### A 3.4

1. Row 4 denies. Row 1 requires the loaner's address. Row 2 needs destination 22 and a different source. Row 3 needs a staff source. An ephemeral or unusual source port cannot satisfy a destination-port test.
2. Rows 1 and 3. The specific denial in row 1 precedes the staff allowance in row 3. Deny. Row 4 is also a matching denial if moved ahead of 3.
3. `ALLOW inbound TCP port 22 from 10.42.20.14;` directly after row 2 in the preview ACL, before the catch-all denial.
4. Stateful inspection matches the packet to the connection state recorded for an approved exchange.
5. Cover inbound and outbound traffic on the second link too, retaining equivalent filtering on all active internet paths and segment boundaries.

### A 3.5

1. NIPS blocks the protocol. A SIEM correlates the block with lookup failures. A security analyst decides whether to escalate under established procedures.
2. Two alerts, A and B. Zero false positives and zero false negatives. Both benign events are below 70%.
3. Choose anomaly detection if affordable and hybrid is beyond budget. Predictability makes a clean baseline useful. Unfamiliar attacks may deviate enough to stand out without a signature, warranting time spent checking extra false alarms.
4. The 09:07 table establishes that the gateway actually adopted the changed mapping advertised at 09:06. This alone does not establish malicious intent.
5. Identify the actual application or protocol and compare it with expected SSH on port 22. A web request confirmed there would show the mismatch.
6. Look for abnormal electromagnetic noise on the local wireless frequencies during the outage. Intentional interference and attribution still need evidence.

## Blind responses to B

### B 3.1

1. ARP poisoning, an on-path or man-in-the-middle attack in this framework.
2. Credential harvesting by way of DNS poisoning, assuming the library card numbers serve as sign-in credentials.
3. Where broadcast forwarding and replies are enabled, one forged request can cause many hosts to reply to the spoofed victim's address. This amplifies traffic.
4. MAC flooding and MAC spoofing.
5. Moderate, assuming guests can readily learn this information and the exposure is limited to reconnaissance. The scan alone is weak evidence about how easily an ordinary guest can do this.
6. A rogue access point plugged into a live internal jack can take nearby wireless clients straight into the LAN, bypassing the perimeter.

### B 3.2

1. Have the approved authentication server verify every administrator login. The router relies on that service instead of stored local accounts.
2. Pick WPA3. WEP and original WPA are weak, and WPS is insecure pairing that should be disabled. The course groups these three as weak choices.
3. Reduce transmit power and aim the signal back into the clinic. If outsiders can actually join, also fix authentication and authorization.
4. The VPN policy.
5. A device can claim another device's allowed hardware address. Also authenticate users.
6. False. Split tunneling and dual tunneling are alternate names for one practice here.

### B 3.3

1. Use a screened subnet or DMZ for the web service and restrict access from it to the private database.
2. Internal first, DMZ second in the course model.
3. Separate VLANs on the existing switches. Control routing between them to keep traffic isolated.
4. Segmentation can limit lateral movement after compromise and let different segments enforce different levels of protection for sensitive resources.
5. Cap the source hardware addresses learned per switch port and apply the violation policy to attempts beyond that limit so one port cannot fill the table.

### B 3.4

1. Stateful filtering checks whether an approved connection exists. A stateless filter sees only the current packet's fields and cannot verify prior requests.
2. Rule 1 denies. The source is inside the stated /24 and the packet matches the inbound TCP destination port.
3. Allow. The former second rule now comes first and matches every source for this same service.
4. `DENY outbound TCP port 23 from ALL;`
5. Filter both directions on the internet connection and independently protect the DMZ and internal staff segment at their boundaries, including between the two zones.
6. 256 addresses, from `10.42.9.0` through `10.42.9.255`, inclusive.

### B 3.5

1. NIPS. It takes action by blocking the address after detection.
2. Lower the cutoff enough to include scores around 70%. Plan for more false alerts and greater analyst workload.
3. Signature detection is fast and cheap at high volume. It can miss new or altered threats lacking known signatures, and its database needs updates.
4. A compromised baseline can teach the detector that malicious traffic is normal, so it may miss repeat attacks.
5. Suspect jamming. Check for abnormal electromagnetic noise across the affected wireless frequencies. That supports interference but does not prove intent.
6. An application using an unexpected port, here file transfer on the usual web port. Check the actual protocol before drawing conclusions about compromise.
7. Signature detection produces the fewest false positives. Anomaly and hybrid are harder to evade, with no further ranking between them.

---

## Verdict after opening the keys

**Select A, 94/100. B scores 76/100.** A gives a beginner a consistent network to reason about, explains the limits of each observation and keeps its examples within the study registry. B has excellent illustrations, more examples of rule order and a particularly good detector selection exercise. Its printer policy and several unconditional claims need correction, and it fails the registry gate. I would take A forward with a short revision. Exam overlap remains unverified for both.

Blind record SHA-256 `5b3902cbb0d4e3f81353f3193ffcb7da2aa8acdba67c9f66ca7ef91d7d826ffc`. Line numbers below refer to the candidate version of `study/guides/unit-3.md`, including front matter.

### Comparison with the keys

A matched the intended answer on all 24 checks and B on all 30. This records agreement on the substance. The qualifications below matter for how a student's answer should be graded.

| Set and key lines | Question-by-question agreement in order | Qualifications |
|---|---|---|
| A 3.1, 124–128 | 1 ARP poisoning and gateway table, 2 actual credential capture, 3 availability and DDoS, 4 LAN bypass, 5 moderate | All five supported by the facts. |
| A 3.2, 200–203 | 1 local accounts banned, 2 role excludes user, 3 direction and three retests, 4 disable WPS and verify individual server authentication | All four agree. The two work areas are returns and workroom. |
| A 3.3, 286–289 | 1 VLANs, 2 DMZ denied, 3 missing crossing controls, 4 limit learned addresses by expected interfaces | All four agree. The supplied ranges settle the source group. |
| A 3.4, 409–413 | 1 deny 4, 2 deny 1 before allow 3, 3 add SSH allow after 2, 4 stateful filtering, 5 both directions on backup link | Q2 is ambiguous. Rows 3 and 4 also give opposite decisions if moved first. Row 1 wins in the original order. Q3 has multiple valid placements before row 4. |
| A 3.5, 569–574 | 1 NIPS, SIEM and analyst, 2 two alerts and no errors, 3 anomaly if hybrid unaffordable, 4 accepted mapping, 5 independent application evidence, 6 interference with intent unresolved | Q3 works with the preceding budget example. State that anomaly is affordable and hybrid is beyond budget if the question should stand alone. |
| B 3.1, 289–299 | 1 ARP poisoning on path, 2 harvesting via DNS, 3 broadcast amplification, 4 flooding and spoofing, 5 moderate, 6 perimeter bypass | Q2 assumes card numbers are login credentials. Q3 assumes a forwarding network and responding hosts. Q5 should specify guest access, ease and impact. Q6 concerns the perimeter, while internal filters may still apply. |
| B 3.2, 545–554 | 1 approved server, 2 WPA3, 3 power and direction, 4 VPN, 5 spoofing risk, 6 false | Q2 mixes encryption selection with pairing. Q3 says outsiders can connect. Accept authentication controls or change the prompt to signal spill. |
| B 3.3, 708–717 | 1 DMZ, 2 internal more protected, 3 VLANs, 4 containment and zone-specific controls, 5 per-port cap | Q4 also credits port security as if it followed automatically from segmentation. Make it a separately enabled control. |
| B 3.4, 993–1004 | 1 stateful, 2 original rule 1 denies, 3 new rule 1 allows, 4 outbound TCP destination 23 deny, 5 internet and segment boundaries, 6 inclusive .0–.255 | All six agree. The key correctly allows an NGFW with stateful inspection for Q1. |
| B 3.5, 1408–1419 | 1 NIPS, 2 lower cutoff with more false alerts, 3 signatures and missed novelty, 4 contaminated baseline, 5 noise survey, 6 unexpected application and port, 7 signatures fewest false positives and other two harder to evade | Q4 overstates the result with “never.” Q5 gets the course check right but noise alone cannot establish intent. Q6 should identify a distinct protocol and local expectation, since file transfers can legitimately use HTTP. |

### Gates and independent checks

I used separate temporary archives of the necessary parts of `d85d58b0253423699a65c401a500ebfc9bb653f4`. I overlaid only the guide and any new SVGs from each candidate's own commit relative to parent `5488f37`. I kept the base tools and registry unchanged. Both candidates have the same Unit 3 index and scope file as the base. I used offline `uv sync --locked` and `uv run --locked` with Python 3.12.13. No checkout or GitHub writes were made.

| Gate | A | B |
|---|---|---|
| `apcy study lint` | Pass | Pass |
| `apcy study coverage` | Pass, all 84 Unit 3 IDs mapped | Pass, all 84 Unit 3 IDs mapped |
| `apcy study run-examples` | Pass, zero runnable blocks | Pass, zero runnable blocks |
| `apcy lint safety` | Pass | Pass |
| `apcy registry check` | Pass | **Fail**, seven diagnostics for four addresses |
| `apcy dupes --cross-bank --report-at 0.5 --fail-at 0.5` | Exit 0, default input empty | Exit 0, default input empty |
| Same duplicate gate with the extracted prompts as drill records | 24 prompts, 0 exam units, 0 pairs | 30 prompts, 0 exam units, 0 pairs |
| Worked example, contrast and at least three answered checks in each topic | All five | All five |
| Figures | No SVGs, tables carry the examples | Three linked SVGs parse and render, one minor overlap |

**Cross-bank evidence is incomplete.** The normal loader reads YAML in exam and drill banks. It ignores guide Markdown. I converted each extracted question without its answer into one temporary drill prompt, preserved the ACL accompanying B 3.4 Q2 and checked that the gate loaded every prompt with a nonempty body. The base contains zero nonfixture exam units. The zero-pair output cannot establish originality or rule out shared scenarios and decisions. Rerun against a populated exam bank at the issue's 0.50 cutoff and separately check the examples for scenario reuse. I did not compare to outside materials or inspect any PR.

**Registry blocker for B.** The unowned addresses are `203.0.113.140` (844, 866 and table starting 868), `203.0.113.200` (1342 and block starting 1345), `203.0.113.150` (1345 block) and `203.0.113.210` (1365 paragraph). The study namespace owns `10.42.0.0/16`. Use a simulated outside zone within that block, for example `10.42.60.0/24`, and update the introduction and network figure too. Do not assign the entire documentation /24 to study because part belongs to fixtures.

### Coverage by topic

Both guides map every ID below within the corresponding topic, independently of the title and B's recap. The term column counts distinct case-insensitive index labels with a matching bold entry in that topic's key-terms lists. The unit has 226 distinct labels once repeats across topics are removed. Label presence alone does not measure definition quality.

| Topic | LOs in each | EKs in each | Term labels in each | A questions | B questions | A words | B words |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3.1 | 3/3 | 17/17 | 65/65 | 5 | 6 | 1,814 | 3,283 |
| 3.2 | 2/2 | 8/8 | 29/29 | 4 | 6 | 1,314 | 1,712 |
| 3.3 | 2/2 | 7/7 | 21/21 | 4 | 5 | 1,271 | 1,258 |
| 3.4 | 4/4 | 13/13 | 52/52 | 5 | 6 | 1,674 | 2,514 |
| 3.5 | 5/5 | 23/23 | 82/82 | 6 | 7 | 2,526 | 3,817 |
| Unit | 16/16 | 68/68 | 226/226 distinct | 24 | 30 | 8,599 | 12,584 |

Word counts are approximate. I counted whitespace tokens containing a word character, including tables, checks, answers and terms, excluding coverage tags, image links and text outside the five topic sections. The issue allows longer major topics. B repeats more content, particularly in 3.1 and 3.5. All of A's third-level headings carry LO and EK tags. B's 15 question, answer and glossary headings carry only LOs. The automated lint accepts them. Add the relevant EK tags to meet the issue's subsection wording.

### Technical verdict by topic

#### 3.1 Network vulnerabilities and attacks

**A passes with minor clarification (25–128).** The gateway and switch lookups at 29–40 explain how two different tables fail. The distinctions among poisoning, spoofing and flooding, the on-path and eavesdropping examples, and the conditions for ICMP amplification are accurate for the framework. The three risk ratings at 87–103 are especially strong. The site's cleartext notices to the entire segment explain why unauthenticated access is immediately consequential. The low rating establishes limited effect as well as limited access. At 53, name the impersonated authoritative server explicitly and say the course uses DNS poisoning as its example of credential harvesting. Preserve the caveat about the need to show actual collection. At 81, use a definition of joining as gaining network access, since requesting admission can fail.

**B needs qualifications (51–152, 187–269, 315–356).** The four mappings and scanner example are easy to find. Replace the unconditional claims that a switch sends every frame out every port and every device responds to a broadcast with explicit assumptions of the course example. In practice the affected traffic can be limited to unknown destinations on one segment, and only responding devices add replies. One changed gateway mapping establishes redirection in one direction. It does not ensure full bidirectional access to plaintext. DDoS is a subtype of DoS, so amend 262–263. At 230–247 the worked rating would be stronger if it supplied the staff-LAN fact before the conclusion and explained the easy serious harm, plus the limited operational effect of tampering with the display. An address-count cap alone does not exclude the first unknown device (355–356).

#### 3.2 Managerial controls and wireless security

**A passes (132–203).** The sample policies distinguish central login, permitted roles, MFA, equipment admission and radio coverage. The six-row review checks key size and treats WPA3, WPS and user authentication independently. The distinction at 175 between a hidden name and complete beacon silence is important. The examples do not require EAP or split-tunneling internals. At 179, narrow “does no encryption itself” to “WPS enrolls devices and is not the protocol protecting ordinary wireless data.”

**B needs revision (438–550, 578–583).** The recognition guidance, WPS classification and policy-to-setting table are useful. Keep the written no-beacon requirement as a course example and explain what evidence would verify the setting. Have the student check AES and the actual key length against the policy. Treat WPS as a separate pairing option in the table, explanation and Q2. For Q3, change “can connect” to “detects a strong signal” if the key is testing coverage. Otherwise address unauthorized admission in the key. Define split tunneling briefly in the glossary using the explanation already at 440–442.

#### 3.3 Segmentation

**A passes (207–289).** The examples show the different jobs of VLANs, address ranges and enforced policies. The DMZ is less protected in the course model. The four connection outcomes follow the supplied rules, and the exception exercise at 255 shows why a successful test at the lobby can miss a newly open path elsewhere. Port security is correctly described as a separate control, with an explicit response to a second source and a reason to choose the cap by attachment.

**B needs qualification (605–680, 706–717, 730–746).** The topology and comparison of flat and segmented networks teach the effect of a rule well. The claims at 623–624 and 646–653 overstate what subnetting alone ensures. The table itself permits public web traffic across zones. Explain that firewall rules restrict routed access and that permitted services remain reachable. A per-port learning cap is configured separately from subnetting. State the response to excess sources and avoid guaranteeing the switch table can never fill. Replace the circular switch-port definition at 745 with the physical connection where a device attaches to the switch.

#### 3.4 Firewalls

**A passes with one question edit (293–413).** The three levels of inspection, ingress and egress, purpose of distinct segment policies and backup placement are well grounded. The direction, criterion and action table at 337 supports EK 3.4.B.3 directly. The preview ACL explicitly fixes the server, new traffic and destination-port interpretation. The repository firewall helper confirms the desk matches row 3, the visitor row 4 and the administrator row 2. The loaner matches 1, 3 and 4, with row 1 deciding. Moving row 3 first permits it. At 402 ask “Ignoring the final catch-all, which two rows match the loaner’s web request? Which acts first?” Alternatively ask for every matching row and revise 410 to list all three. In 367–376 label the all-protocol wildcard as this table's convention. The index explicitly demonstrates ALL in the port and source fields, and the repository helper also supports it for protocols.

**B requires a policy correction (831–933).** The four packets match rows 1, 2, 3 and 4 respectively. Reordering denies Mira's request as stated, and Q2–3 also trace correctly. However, the printer requirement says everything else entering staff is blocked (918–920). All three rows at 926–928 match only TCP. An inbound UDP packet to 9100 from `10.42.8.40` matches none of them. A default deny would resolve that part only if specified. Also, the permit has no destination restriction, so a reading-room source can reach that TCP port on any staff host within the ACL's scope. Bind this rule to the printer, spell out the treatment of all other new inbound traffic and legitimate replies, or explicitly narrow the exercise to new TCP requests to that printer. At 874–876 and 1067 call this a catch-all for inbound TCP. At 894–897 distinguish full coverage by an earlier rule from partial overlap. At 844–846 describe the address as the destination observed at the DMZ boundary, without implying that a public client can route directly to a private address.

#### 3.5 Detection

**A passes with light edits (417–574).** The NIDS, NIPS, SIEM and analyst roles, corrective IPS classification, clean baseline and trade-offs agree with the index. For 80%, 70% and 60%, the computed triples of alerts, false positives and false negatives are (1,0,1), (2,0,0) and (4,2,0). The three funding cases address all methods. The log lesson distinguishes a transmitted claim from a stored mapping and a connection attempt from confirmed passage. The spike is exactly 18 times the normal upper limit. The evidence for radio interference is appropriately separated from intent. At 481 say signatures are faster than anomaly detection at high volume. The index gives no separate hybrid speed ranking. At 534 explicitly mention that DNS poisoning can be hard to detect and the traffic drop is a clue worth checking.

**B needs corrections to inference (1097–1105, 1128–1240, 1272–1419).** The three computed triples at 90%, 60% and 30% are (1,0,2), (3,0,0) and (5,2,0). The side-by-side detector choice handles conflicting constraints particularly well. Correct 1380, which equates ease of evasion with the largest observed count of false negatives. The framework ranks evasion difficulty only. False negatives can also arise from threshold choice (1198). Replace the categorical claims at 1299–1304 with a suspected unauthorized change pending inventory verification. A changed entry supports redirection, while actual forwarding and intent require more evidence. Apply the same qualifications as in 3.1 to 1319–1320 and 1336. At 1361–1363 supply the printer policy, scan authorization and expected service before asking the student to identify indicators. In the glossary, 1426–1427 groups four distinct devices by their role as log sources without defining what a server does. Give each a short definition. An ARP message can request a mapping as well as announce it (1498).

### Scoring and decision

Issue 56 supplies acceptance criteria but no numeric weights. I used this 100-point rubric for both. I scored the registry failure under compliance, separately from the technical defects. The empty exam bank is a shared evidence gap and carries no comparative penalty.

| Dimension | Maximum | A | B | Main reason for difference |
|---|---:|---:|---:|---|
| Technical accuracy and framework distinctions | 35 | 33 | 25 | A handles the limits of the evidence and isolation more precisely. B overstates several results and leaves the printer requirement unmet. |
| Worked examples and hands-on reasoning | 20 | 19 | 17 | A makes each relevant assumption visible. B offers more traces but omits some prerequisites for the log and ACL decisions. |
| Check quality and answer explanations | 15 | 14 | 12 | A has one nonunique pair and some dependent questions. B has several broad prompts with narrowly keyed answers. |
| Teaching from scratch and navigation | 15 | 13 | 12 | A has a coherent progression and compact glossaries. B offers better diagrams and review aids but repeats more and has a few thin definitions. |
| Coverage, format, registry and safety | 15 | 15 | 10 | Both map all IDs and terms. B fails ownership and leaves 15 subsections without EK tags. |
| **Total** | **100** | **94** | **76** | **A wins.** |

### Recommended revision and useful ports

1. Fix A 3.4 Q2 and its answer first. Incorporate the short clarifications above, particularly the explicit DNS classification and the detection speed comparison.
2. Adapt B's segment map to A's staff, visitors, DMZ and loans groups. Use A's four supplied ranges and two DMZ servers. Omit the external address label or use a registered training zone. The map is the most valuable addition because it connects the 3.3 route decisions to 3.4 firewall placement.
3. Adapt B's before-and-after ARP diagram to A's 09:00, 09:06 and 09:07 evidence. Move the warning label away from the red arrow, which crosses the text in the rendered B SVG. Show confirmed redirection separately from possible onward forwarding. If using B's threshold number line, redraw it with A's four scores, 80/70/60 cutoffs and inclusive equality.
4. Borrow B's short comparison of flat and segmented reachability, before-and-after ACL swap and juxtaposed detection budgets. A already has the three detector choices, so condense these additions into one table or a short check. Preserve A's address plan and its sharper distinction between observed and inferred behavior.
5. Use B's classification recap as a model for a short PR checklist. For A, call out the gateway-focused ARP example, simplified switch flooding and attack categories (36–62), skill and risk by finding (87–103), split and dual tunneling (156), beacon suppression and WPS (175–179), segment and subnet terminology, DMZ rank and port learning (221–223, 267–271), firewall state and rule notation (307, 333, 367–387), corrective IPS and detective IDS/SIEM (429), relative detector rankings (477–493), and radio surveys beyond logs (546–550). Confirm PR wording separately when a PR exists.
6. Repeat the adapted cross-bank comparison when the exam bank is populated. The gate evidence in this report pertains only to the supplied base and the unmodified candidate content.

### Local evidence

I reviewed the three candidate SVGs rendered locally. I did not compare their provenance against any external source.
