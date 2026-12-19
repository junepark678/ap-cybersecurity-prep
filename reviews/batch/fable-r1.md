# Batch diversity review: Fable stage, round 1

## Header

- **Scope:** the five exams as one batch, full review
- **Stage:** fable
- **Round:** 1
- **Reviewer model:** claude-fable-5-2
- **Date:** 2026-12-20
- **Commit reviewed:** `d582fb55bc49fdf8ce63f262f6f9092d10c68992`
- **Exam hashes:**

| Exam | `exam_hash` |
|---|---|
| exam-1 | `7d3b6ad14cf35c499437f7ed257237d6853c5c71550a30a268ee2eddbe16194c` |
| exam-2 | `14efd829c8ab340603d44d198e555722e78e200bce51474915e997317bf12477` |
| exam-3 | `2652418e05098a1ae0589e3b49bfdb02387a3fcca9cc84f33f91fa778980acff` |
| exam-4 | `544ffa83d8a916f76ffaefc28374bff6c98dd377b2336ae4c3712e307d8641d0` |
| exam-5 | `381479eba573324f724ea1560853c2ebba14b08b50c6ab2d97d4e7593b1101a3` |

The hashes from `apcy hash`, from `build/exam-N/hashes.json` after a fresh render, and from the latest round of each stage in each exam ledger all agree. The raw output is in [`fable-r1-tools.txt`](fable-r1-tools.txt).

## P5 gate

`apcy council status` reports `"cleared": true` for all five exams at these hashes. Astra, Opus and Fable are each satisfied on every exam, with no missing item, no unresolved finding and no score below 100. The batch review may proceed.

| Exam | Astra rounds | Opus rounds | Fable rounds | Cleared |
|---|---|---|---|---|
| exam-1 | 12 | 8 | 6 | yes |
| exam-2 | 7 | 5 | 2 | yes |
| exam-3 | 12 | 7 | 4 | yes |
| exam-4 | 7 | 4 | 3 | yes |
| exam-5 | 10 | 6 | 5 | yes |

## P20 · LO × exam table of decisions

I built this table from the item records, the set stimuli and the FRQ records at the commit above, before opening any earlier batch report. Each cell gives the item or part, the decision it asks for and the evidence the student uses. "See" points to the row where a part that carries two LOs is described. A script checked that all 300 items and all 70 FRQ parts sit in the right cells (output in the tools file).

### Unit 1

| LO | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 |
|---|---|---|---|---|---|
| 1.1.A | absent | Q14: name the action an impostor wants (hand over private contact details). Evidence: message body. | Q11: say how a caller's pressure changes (urgency, then intimidation). Evidence: two quoted lines of a call. | absent | absent |
| 1.1.B | Q15: explain why a pay warning makes a worker skip checking (fear). Evidence: set message. | absent | absent | Q56: explain how a countdown raises the chance of an unsafe click (no time to think). Evidence: one-line scenario. | absent |
| 1.1.C | absent | absent | Q27: pick which service is likelier to be entered and where reading does more harm. Evidence: which code was disclosed, what each service holds. | absent | Q35: name the direct loss from typing into a counterfeit page. Evidence: set report of what the driver did. |
| 1.2.A | Q30: pick the two failed sign-in clusters worth investigating. Evidence: log devices against the two the user recognises. | Q23: pick the interval whose failure rate is unusual and the threat that explains it. Evidence: counts per interval in a set log. | absent | absent | absent |
| 1.2.B | FRQ A(ii): say which recovered list matches the repeated failures and what ties it to the holder. Evidence: log account and process number, list table. | Q03: explain why swapping random digits for a graduation year is more predictable. Evidence: scenario. | absent | Q08: infer the research source behind early guesses of pet nicknames. Evidence: scenario. | absent |
| 1.2.C | Q05: choose the password-manager setup that resists guessing and limits reuse damage. Evidence: scenario. | absent | Q28: judge the outsider's access after a late code (login fails, old session survives). Evidence: policy clause times. | absent | Q36: choose the enrollment that meets two goals (unrelated password, phone approval). Evidence: set policy goals. |
| 1.3.A | absent | absent | Q60: classify an adversary as high-skilled. Evidence: wrote a new tool. | absent | Q34: pick the note that supports a revenge motive. Evidence: four notes. |
| 1.3.B | Q25: predict which transfers a jamming test interrupts. Evidence: which devices use the wireless link. | absent | absent | Q44: classify a terminal observation as war driving. Evidence: set message. | absent |
| 1.3.C | absent | Q51: say who can read an unencrypted request sent through a VPN. Evidence: two-route diagram. | absent | Q45: choose which file to send now on a posted public network and which to hold. Evidence: travel policy, file sensitivity. | absent |
| 1.4.A | absent | Q05: predict the effect of fluent AI text on a "bad translation" check. Evidence: scenario. | Q08: explain how recordings let an adversary pass a voice check. Evidence: scenario. | Q26: name the weakness behind a model's false hours (polluted training pages). Evidence: set investigation notes. | absent |
| 1.4.B | Q17: pick the check that still works if the voice is imitated (agreed phrase, no hint). Evidence: set rule. | absent | absent | Q25: pick the pair of independent records that tests an AI summary. Evidence: set message. | Q53: pick the practice that keeps phone numbers out of a chatbot. Evidence: scenario. |
| 1.5.A | Q39: choose the access plan and who reviews it before deployment. Evidence: two plans against role needs. | Q31: choose the pre-deployment review that tests both alert kinds an AI rule would miss. Evidence: set message. | absent | absent | Q18: pick the review outcome that holds an AI code change (receipt still shows a private number). Evidence: set message, receipt requirement. |
| 1.5.B | absent | absent | Q42: explain how AI labels help the desk (flag similar sign-ins first). Evidence: set labelled rows. | Q01: judge the effect of an AI proposal on response delay and staff alerts. Evidence: monitor log in alert mode. | Q22: pick the automated result that supports a suspicion sampling hid small uploads. Evidence: scenario. |

### Unit 2

| LO | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 |
|---|---|---|---|---|---|
| 2.1.A | Q16: name the response a second caller tries to trigger (obedience to authority). Evidence: set call notes. | absent | Q29: pick the observation that supports pretexting. Evidence: set call review. | absent | Q38: say which pressure still applies once scarcity is removed (urgency). Evidence: two notices' terms. |
| 2.1.B | absent | Q17: say what makes an editor an insider threat. Evidence: set incident note. | absent | Q27: pick the finding that marks a group as hacktivists. Evidence: set findings. | Q10: match two cooperating crews to a threat type (transnational criminal organisation). Evidence: scenario. |
| 2.1.C | absent | Q28: pick the sequence that is reconnaissance then initial access. Evidence: portal log. | Q46: label two events as persistence and lateral movement. Evidence: event log, starting access. | absent | Q56: say what a transfer plus a history edit shows (exfiltration, covering tracks). Evidence: independent recorder log. |
| 2.1.D | Q57: complete a risk-register row (low likelihood, high severity). Evidence: register table, rating rules. | Q07: forecast which group is likelier to succeed and the outage length. Evidence: experience, backup takeover time. | absent | Q24: pick the observation that shows reputational harm. Evidence: scenario. | Q33: pick the entry giving annual frequency and annual loss. Evidence: estimates table (arithmetic). |
| 2.1.E | absent | Q42: say what a control changed (likelihood down, impact same, residual accepted). Evidence: before and after ratings, tolerance statement. | absent | Q60: choose the cost-effective avoidance plan. Evidence: expected loss against plan costs. | absent |
| 2.1.F | absent | absent | Q18: tell a detective control from a corrective one. Evidence: alert and restore steps. | Q35: give the type of a stated detective control and how it detects. Evidence: set table row 9. | absent |
| 2.1.G | Q43: say what an intruder with one approved session can reach. Evidence: layered copy policy. | absent | Q24: choose the pair of controls that covers two different risks. Evidence: scenario. | absent | absent |
| 2.2.A | Q18: name the attack (dumpster diving). Evidence: scenario. | absent | Q35: tell piggybacking from tailgating at two doors. Evidence: set interview rows. | Q31: locate where a bystander could read a screen. Evidence: floor-plan figure. | Q01: name the attack that explains two scans 20 minutes apart (cloned card). Evidence: badge log times. |
| 2.2.B | Q49: trace which services stop when one outlet strip is unplugged. Evidence: power diagram. | Q19: say what unattended sheets and a keystroke recorder exposed. Evidence: set incident message. | absent | Q33: rank which physical threat is the greatest risk before backup power. Evidence: set table likelihood and harm. | absent |
| 2.2.C | Q40: write the risk entry for an open records room. Evidence: set inspection findings. | Q34: pick the entry that belongs in the low-risk section. Evidence: rating rules, four entries. | Q55: assess the risk of edits at a court display. Evidence: access figure, which data the display can change. | Q51: justify a high rating for one of two dials. Evidence: test results, what each dial controls. | Q47: compare two devices' ratings by indirect harm. Evidence: risk-record table. |
| 2.3.A | absent | Q53: pick the incident a clean desk policy reduces. Evidence: four incidents. | Q30: pick the past incident a new training module (physical access) addresses. Evidence: four findings. | absent | absent |
| 2.3.B | Q41: choose the badge reader and cabinet lock that meet a proposal. Evidence: set policy. | Q15: place a gate and a turnstile on a site plan. Evidence: figure with traffic arrows. | Q36: name the safeguard that stops the entries in two rows (turnstile). Evidence: set interview rows. | Q34: choose the standby power plan within budget for a 10-hour outage. Evidence: set table. | Q25: choose the pair that stops infected USB drives and laptop theft. Evidence: scenario. |
| 2.4.A | Q42: pick the sequence that explains an intervention (guard saw it). Evidence: set delivery report. | absent | Q10: say what a motion sensor alone can report. Evidence: scenario. | Q50: locate the area both recorded and shown live. Evidence: camera-feed figure. | Q02: name the detection method (employee observation). Evidence: scenario. |
| 2.4.B | Q23: choose the camera wall that covers two doors and is out of reach. Evidence: four view panels, mounting heights. | Q37: judge the effect of moving a motion detector. Evidence: floor-plan figure. | absent | Q36: choose the guard assignment that meets overnight rules. Evidence: set table row 10. | Q16: place one stationary guard where each entry can be checked in time. Evidence: figure, timing limits. |
| 2.4.C | Q35: pick the door event that suggests a second person on one scan. Evidence: dwell times against each door's normal range. | Q06: say what footage establishes around an alert (visitor entered unescorted). Evidence: log with camera notes, escort rule. | Q34: match one visitor to an attack and a route. Evidence: set camera times. | absent | Q08: pick the clip that confirms a breach and say what it shows. Evidence: camera log, zone and six-second window. |

### Unit 3

| LO | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 |
|---|---|---|---|---|---|
| 3.1.A | Q22: pick the sequence that describes how MAC flooding works and what it gains. Evidence: scenario of frames with many source addresses. | Q02: name the attack behind a wrong page (DNS poisoning). Evidence: site-check log rows. | Q26: explain timeouts under a suspected smurf attack (reply burst used up capacity). Evidence: monitor log. | Q58: explain why an untrusted device receives a frame after ARP poisoning. Evidence: inventory and gateway entry figure. | Q39: predict how a listener's capture chance changes once flooding is stated, and what a captured report holds. Evidence: what is sent and what stays on disk. |
| 3.1.B | Q32: trace the path a flood took without meeting a traffic limit. Evidence: set path table. | Q33: assess an AI claim about likelihood and impact of access through an exposed jack. Evidence: set message. | Q31: explain why a tablet read office files and not student files (rogue radio link bypassed one firewall). Evidence: network figure. | Q46: say what a listener could read after one protection failed. Evidence: set message. | Q26: say which device a controlled tablet could reach before isolation. Evidence: set connection times. |
| 3.1.C | Q31: write the register entry for a hard-to-trigger, harmless delay (low). Evidence: scenario. | Q10: challenge a high rating because the controlling message is hard to alter. Evidence: network test table. | Q52: pick the note that explains high likelihood and moderate risk for a directory weakness. Evidence: set scanner table. | Q30: correct an AI entry upward to high. Evidence: exercise log, deadline consequence. | Q09: compare risk before and after a layout change (likelihood same, harm grows). Evidence: segment figure. |
| 3.2.A | absent | Q32: pick the installation entry that records port security and a disabled port. Evidence: set policy. | Q48: name the policy that applies and the outcome (VPN, deny by role). Evidence: scenario. | Q49: pick the requirement that belongs in a guest wireless policy. Evidence: scenario. | Q24: explain why a standard bans local accounts on routers. Evidence: policy excerpt. |
| 3.2.B | Q38: choose the encryption change to make and log (WEP to WPA3). Evidence: procedure, supported protocols. | Q27: choose the antenna direction and power for two points. Evidence: coverage figure. FRQ D(i): give an encryption change and a join-control change for a gateway radio, each tied to a weakness. Evidence: S1. | Q50: choose the profile that hides the network and compare frame protection. Evidence: set profile settings. | absent | absent |
| 3.3.A | Q19: name the role of a zone (screened subnet). Evidence: service diagram. | Q08: name the arrangement (VLAN per group). Evidence: scenario. FRQ D(iii): read the address range of the control area and name subnetting. Evidence: S1 map. | Q13: locate the screened subnet among unlabeled segments. Evidence: allowed connection directions in a figure. | Q04: pick the comparison that supports the screened-subnet label. Evidence: scenario. | Q03: choose the subnet plan with the smaller worst-case reach. Evidence: two plans' subnet sizes. |
| 3.3.B | Q47: choose which groups to combine and where login is required. Evidence: requirements figure. | FRQ D(ii): explain which sensors a flood reaches before and after a split. Evidence: S1 proposed change. | Q33: predict what a desk can still do when the other subnet is flooded. Evidence: which server sits on which subnet. | Q32: explain how per-port address limits contain MAC flooding. Evidence: switch settings table. | Q21: choose the access checks for two zones. Evidence: scenario. |
| 3.4.A | Q13: explain how a session list helps screening (stateful). Evidence: excerpt. | absent | absent | Q19: compare two inbound policies on a reply and an unsolicited packet with identical headers. Evidence: policy table. | Q48: name the next-generation firewall feature that separates two programs on one port. Evidence: scenario. |
| 3.4.B | Q33: pick the outbound packet the rule table allows. Evidence: set rule table (direction, port, protocol). | Q54: pick the packet that still passes after a deny with the wrong protocol is inserted. Evidence: rule table, first match, ranges. | Q15: pick the packet that could have produced an allow verdict. Evidence: rule table ranges, default deny. | absent | Q30: name the rule that can never decide and the rule that shadows it. Evidence: access control list. |
| 3.4.C | absent | Q60: choose two firewall locations for two internet links. Evidence: prose site description. | Q58: place three firewalls and say where the tightest policy goes. Evidence: location figure. | absent | Q12: find traffic that bypasses both firewalls during one outage and place a new firewall. Evidence: route figure. |
| 3.4.D | Q34: choose the rule to add for a new inbound delivery source. Evidence: set rule table. | Q01: choose the explicit final deny that keeps two connections. Evidence: required-access table. | absent | Q38: write the source range that admits two groups only. Evidence: address table. | absent |
| 3.5.A | Q11: explain how a SIEM raised an alert from two harmless events. Evidence: records joined by session number. | Q11: say what an inline NIPS can do by itself. Evidence: scenario. | Q40: locate the row that shows why a sensor did not stop sign-ins (passive mode). Evidence: sign-in and sensor log. | Q15: name the source for refused connections (firewall log). Evidence: scenario. | Q46: say which alert prompted a block. Evidence: time gap and source in a combined log. |
| 3.5.B | Q26: judge whether a 90% cutoff misses attacks. Evidence: set score table with review results. | Q56: explain how an AI monitor helps (classifies, flags 22). Evidence: case log. | Q23: locate the row that supports a classification and a probability. Evidence: model output log. | Q52: choose a cutoff that meets two limits. Evidence: replay score counts. | Q58: read what one alert score means. Evidence: detector output row. |
| 3.5.C | Q45: choose the capture to use as a baseline (clean and representative). Evidence: capture table against compromise times. | Q47: choose the detection approach for a critical service (hybrid). Evidence: scenario. | Q07: choose the faster method that also needs today's patterns (signature, updated). Evidence: scenario. | Q10: justify anomaly detection within a budget. Evidence: bids, expected threats. | Q28: choose the sample steady enough for a baseline. Evidence: set log rates against a tolerance. |
| 3.5.D | Q02: name the risk alert fatigue creates. Evidence: scenario. | Q36: size the service loss due to a false negative. Evidence: incident timeline. | Q56: test a cost claim about three bids. Evidence: setup and annual fees (arithmetic). | Q06: explain a wider anomaly-alert lag (more traffic). Evidence: scenario. | Q14: choose the one segment change that cuts alert load. Evidence: detection table. |
| 3.5.E | Q24: place the device broadcasting a look-alike name. Evidence: signal strength at three access points in a set log. | Q16: name the attack and compute the net gain in sources. Evidence: per-port counts. FRQ A(i): name jamming from the extent of link loss. FRQ A(ii): describe an on-site channel test. Evidence: S1 map, S2 log. | Q51: pick the broadcast to investigate as an evil twin. Evidence: set survey table of names. | Q39: pick the finding that justifies a DNS poisoning check. Evidence: visit counts. FRQ A(i): name the attack and the radio. FRQ A(ii): find the repeated double broadcast. FRQ A(iii): plan repeat scans. Evidence: S1 scan log, S2 register. | Q27: reject an AI statement about an event (unapproved scan). Evidence: set alert and switch record. |

### Unit 4

| LO | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 |
|---|---|---|---|---|---|
| 4.1.A | Q44: classify a barrier controller and name its weakness (embedded, little malware detection). Evidence: scenario. | Q55: pick the finding that shows a desktop was a server. Evidence: scenario. | absent | Q48: pick the handheld device and the risk of its design. Evidence: device figure. | Q49: classify a device and name the access that endangers a batch (IoT appliance, anyone can adjust). Evidence: set service table. |
| 4.1.B | Q01: explain how a program reached a display with nobody signed in (worm). Evidence: device activity log. FRQ E(i): name ransomware from a notice. Evidence: S6 log. | Q57: classify a threat that runs through a utility in memory (fileless). Evidence: diagnostic report. | Q53: tell a logic bomb from a rootkit. Evidence: two descriptions. FRQ C(i): name a trojan by comparing apparent purpose with behaviour. Evidence: S1 table, S3 log. | absent | Q05: locate the row that establishes a trojan and does not only raise suspicion. Evidence: system log. |
| 4.1.C | absent | Q39: pick the route an outsider could use through a listed flaw. Evidence: set station table. | Q49: explain a file loss after a drive was connected (autorun). Evidence: wing log. | Q42: name the risk of open UEFI settings. Evidence: scenario. | Q11: find the service reachable although no rule covers its port. Evidence: listening-ports and rules output. |
| 4.1.D | Q21: correct an AI "low" rating of a public sign to moderate. Evidence: sign table, staff judgment. | Q40: document the rating under a two-condition rule (high). Evidence: set settings. | Q03: pick the impact note that supports a low rating. Evidence: scenario. | Q09: record likelihood and impact of a boarding delay (high). Evidence: storage log. | Q17: compare ratings of two tablets (lobby high, office moderate). Evidence: scenario. |
| 4.2.A | Q10: pick the sign-in that passes a salted check. Evidence: simulated digests per salt. | Q21: record the change that replaces a retired hash and keeps the format. Evidence: configuration report. | Q54: explain how one hash supports fixed-width storage and later checks. Evidence: scenario. | Q54: say what separates MD5 and SHA-1 from recommended hashes. Evidence: set policy change. FRQ B(iii): choose two of four proposals. FRQ B(iv): explain a check without a readable copy and why not all six fell. Evidence: S4 table. | Q31: pick the condition that guarantees a collision. Evidence: scenario. FRQ B(iii): say whether two accounts with one password would share a digest under salting. Evidence: S3 table. |
| 4.2.B | Q28: rank remaining risk of two services after hashes were copied (lockout misses offline trials). Evidence: scenario. | Q44: predict added harm from one disclosed, reused password. Evidence: audit log. FRQ C(i): name credential stuffing from a burst and an exposure list. Evidence: S4 log, S5 table. | Q09: pick the device with the greatest remaining risk from factory logins. Evidence: change log times. FRQ B(i): name password spraying from timing and account pattern. Evidence: S4 log. | Q37: say which accounts still carry risk after a confirmed spray. Evidence: gateway log. FRQ B(i): name an offline dictionary attack from how candidates were picked and when digests were computed. Evidence: S4 table. | Q37: assess likelihood and extent of harm from a password-only account. Evidence: set message. FRQ B(i): name a rainbow table attack from precomputed pairs and file timing. Evidence: S3 table. |
| 4.2.C | Q37: choose the two checks that limit recall trouble and copied credentials. Evidence: scenario. FRQ B(ii): add a different factor kind. Evidence: S2 table. | Q30: choose a true multifactor pair. Evidence: scenario. FRQ C(iii): say whether exposed data alone completes a sign-in. Evidence: S4 log, S5 table. | absent | absent | Q15: predict the result of two requests under a location factor. Evidence: scenario. |
| 4.2.D | Q08: read the lockout threshold for a required duration. Evidence: profile table. FRQ B(i): explain how a lockout limits guesses. FRQ B(ii): set a lockout that stops a burst earlier. Evidence: S1 log, S2 table. | Q24: compute the history value that meets two reuse limits. Evidence: set policy log. | Q14: choose the length and complexity setting for a new policy. Evidence: settings table. | Q21: forecast the effect of shorter expiry on a disclosed password. Evidence: policy table, trial result. FRQ B(iii): choose two of four proposals. Evidence: S4 table. | Q41: record compliance of two computers with a minimum length. Evidence: scenario. FRQ B(ii): write the reset requirement and judge the 90-day age. Evidence: S3 table. |
| 4.3.A | absent | Q18: name the measure a booth rule illustrates (acceptable use). Evidence: set rule. | Q06: pick the request that follows an installation policy. Evidence: message. FRQ A(i): name the full match an artist must find. FRQ A(ii): explain how blocking the install protects originals. FRQ C(iii): pair an install safeguard with a recurring check. Evidence: S1 table, S3 log. | Q55: revise a password policy (manager, separate sign-ins, shred the card). Evidence: set policy change. | absent |
| 4.3.B | Q54: explain what removal does. Evidence: scenario. FRQ E(iv): explain how quarantine limits harm while keeping the file. Evidence: S6 log. | absent | Q22: choose the two antivirus actions in order. Evidence: scenario. FRQ C(iii): see 4.3.A. | Q29: pick the similarity that explains a signature match. Evidence: scenario. | absent |
| 4.3.C | absent | Q41: choose the update plan that covers an OS flaw and an application flaw. Evidence: set station table. | absent | Q40: record the update still needed. Evidence: update report output. | Q13: say which devices a patch protects. Evidence: update server log. |
| 4.3.D | Q50: choose the host firewall change that revokes one service on a shared server. Evidence: allow table. FRQ D(i): check a logged decision against rule order. FRQ D(ii): revise the table to enforce a policy. FRQ D(iii): trace two requests after an inserted deny. Evidence: S2, S3 tables, S4 log. | FRQ B(i): give the verdict and deciding rule for a tablet request. FRQ B(ii): edit one rule's source range. Evidence: S1 map, S3 table. | Q39: record which device's rules change and the rule to add. Evidence: segment table, local ACL. FRQ E(i): find the field that made a rule miss. FRQ E(ii): explain the risk reduction. FRQ E(iii): choose TCP over ALL for a new deny. FRQ E(iv): test a submission before and after. Evidence: S1, S5 tables, S6 log. | FRQ E(i): find the blocked upload and the wrong field. FRQ E(ii): write the repaired rule. FRQ E(iii): trace one connection after the repair. Evidence: S5 log, S6 table. | Q50: choose port and protocol settings for two allow rules. Evidence: set service table. FRQ C(i): show which rule blocked three packets. FRQ C(ii): write one new allow rule. Evidence: S1, S5 tables, S6 log. |
| 4.4.A | Q03: trace the earlier event that started a process. Evidence: process log. Q48: find the service entry that calls for investigation. Evidence: service list. FRQ E(i): see 4.1.B. FRQ E(ii): describe the progression of damage with times and counts. Evidence: S6 log. | Q26: explain how grouping by session identifies the account that used new rights. Evidence: set log. | Q32: pick the file whose digest matches a known sample. Evidence: digest output. FRQ B(ii): see 4.4.D. FRQ C(i): see 4.1.B. FRQ C(ii): say whether a background task disclosed or altered data. Evidence: S3 log. | Q03: pick the event that meets a monitor rule. Evidence: system log, maintenance window. | Q40: pick the rows that support an alert and count the bids sent. Evidence: request log. |
| 4.4.B | Q14: choose the cheapest licence purchase that covers the devices. Evidence: counts and prices (arithmetic). | Q52: test two detectors against processor and memory reserves. Evidence: scenario numbers. | Q47: choose two endpoints for hybrid detection. Evidence: endpoint table. | Q11: choose alerting plans within a budget. Evidence: price table. | Q51: explain why one device cannot run a detector and why signature matching is suggested. Evidence: set device table. |
| 4.4.C | Q12: record whether a scan misses an alert deadline. Evidence: trial table (arithmetic). | Q12: explain why stopping one program still helps after a bypass. Evidence: scenario. | Q01: explain playback stutter during scans. Evidence: scenario. Q12: pick the sample likelier to escape and the method that scanned it. Evidence: trial log. | Q22: classify alerts on clean files and say how often to expect them. Evidence: scenario. | Q54: choose the one response that saves the most orders. Evidence: four copy progress counts. |
| 4.4.D | Q59: judge an alert-scope recommendation for a multi-source spray. Evidence: authentication log. FRQ A(i): decide online or offline guessing. FRQ A(ii): see 1.2.B. Evidence: S1 log, S2 table. | Q25: pick the event that suggests a stolen password (outside stated hours). Evidence: set log. FRQ C(i): see 4.2.B. FRQ C(ii): pick the row that suggests someone else got in. Evidence: S4 log. | Q25: assess failures paced under a lockout window. Evidence: sign-in log. FRQ B(i): see 4.2.B. FRQ B(ii): write an alert rule grouped by source. Evidence: S4 log. | Q14: pick three attempts that support credential stuffing by timing and credential type. Evidence: audit log. Q53: draw a conclusion from a sign-in that came before a reported exposure. Evidence: set notice. FRQ B(ii): explain why the log holds no trace of guesses. Evidence: S4 table. | Q32: pick the finding that overturns an AI assessment (later sign-in may use a recovered password). Evidence: log after a hash copy. FRQ B(ii): see 4.2.D. |

### Unit 5

| LO | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 |
|---|---|---|---|---|---|
| 5.1.A | Q51: assess next shift's risk of an omission from shared edit access. Evidence: set log counts (8 of 10 shifts). | Q22: predict the outcome of a stolen unencrypted laptop (disclosure, no loss of use). Evidence: scenario, offline copy. | Q20: say which account and class could have made an edit. Evidence: set listing, sign-in records. | Q13: explain how a hijacked administrator account can lock others out. Evidence: scenario. | Q06: assess whether tonight's read will succeed and what it exposes. Evidence: file audit log, byte counts. |
| 5.1.B | Q46: pick the sequence by which an overflow stops sales. Evidence: scenario. | Q09: explain how a script ran (stored comment). Evidence: bulletin and browser log. | Q44: pick the submission that passes a check and sends a wrong type. Evidence: set order policy. | Q17: compare stored and reflected forms by chance of compromise and impact. Evidence: set visit log, one-in-four chance. | Q19: pick the design detail that shows trust in browser-side screening. Evidence: set design message. |
| 5.1.C | Q09: assess combined confidentiality risk of two linkable reports (high). Evidence: scenario. | Q49: document likelihood, impact and risk under current permissions (moderate). Evidence: set message. | Q05: pick the entry that supports a low rating. Evidence: rating rule, four files. | Q23: translate trial counts into a risk entry (likely, moderate integrity). Evidence: worksheet table. | Q52: justify a high rating for one of two files. Evidence: request counts. |
| 5.2.A | Q20: choose the pair for data in transit and shared views. Evidence: scenario. | Q48: say what two filing marks tell staff about two collections. Evidence: set handling guide. | absent | Q20: classify a register as PII and choose what to publish. Evidence: scenario. | absent |
| 5.2.B | absent | Q13: name the risk a separate key vault reduces. Evidence: scenario. | Q16: name the policy provision that says whether a repair was on time. Evidence: scenario. | absent | absent |
| 5.2.C | Q29: allocate grants across a common role and two jobs by least privilege. Evidence: scenario duties. | FRQ E(ii): name least privilege and pick the one panel right a relief worker needs at a shift handover. Evidence: S1 handover row. | Q41: pick the request that a new user level unblocks under Bell-LaPadula. Evidence: request table. | Q43: say what discretionary control lets an owner do. Evidence: scenario. FRQ D(ii): write the custody entry at a shift handover (custodian keeps read and write, incoming worker gets nothing). Evidence: S3 custody notice. | Q60: record a rule-based decision (subject, object, operation, deciding rule). Evidence: ordered rule table. FRQ A(iv): explain why an input check is paired with login limits. FRQ E(i): name role-based control. FRQ E(ii): compare rights before and after a job transfer. Evidence: S1, S4 tables. |
| 5.2.D | Q07: read what a group member can do with two files. Evidence: listing. FRQ C(i): find the file others can edit. FRQ C(ii): explain what the policy would prevent. FRQ C(iii): write the command (`o-w`). Evidence: S2 table, S5 listing. | Q59: choose the symbolic command that removes execute from group and others. Evidence: listing. FRQ E(i): give a member's access and class. FRQ E(iii): write a numeric command (640). FRQ E(iv): give another account's access and the fact that sets its class. Evidence: S1 table, S6 listing. | Q19: record the group's bits before and after `chmod 754`. Evidence: set listing. FRQ D(i): say whether a missing execute bit blocks all users or some. FRQ D(ii): write the command (`u+x`). FRQ D(iii): describe a group member's access before and after. Evidence: S1 table, S2 listing. | Q02: find the file with an access control list mark and give the command to show it. Evidence: listing. FRQ C(i): name the accounts that can read a key file and their classes. FRQ C(ii): write the command (600). Evidence: S3 listing and notice. | Q45: say which classes may write. Evidence: set listing. FRQ D(i): find the class that falls short. FRQ D(ii): write the command (660). FRQ D(iii): give one account's access after the fix. Evidence: S1 table, S4 listing. |
| 5.3.A | Q27: name the stored form and who can read it (ciphertext, key holder). Evidence: scenario. | Q20: say how a larger keyspace changes average guessing time. Evidence: scenario. | absent | Q28: choose how to share a symmetric key (separate channel). Evidence: scenario. | Q23: pick the test results that show a block cipher and confidentiality. Evidence: scenario. |
| 5.3.B | Q06: pick the flag that decrypts. Evidence: command output. | Q04: compare strength and block size across AES key lengths. Evidence: settings table. | Q59: explain how AES protects a copied disk. Evidence: scenario. | Q59: record which test used the original password. Evidence: command transcript. | Q42: find the host with a symmetric encryption tool. Evidence: inventory output. |
| 5.4.A | Q36: choose the key to encrypt with and say why (recipient's public key). Evidence: scenario. | Q43: record the response to a leaked private key (replace the pair). Evidence: scenario. | absent | FRQ D(i): explain why another reader of the private key file undermines the sender's protection. Evidence: S3 custody notice. | Q07: name the key that decrypts two messages across a sender's key change. Evidence: scenario timeline. |
| 5.4.B | Q55: compute the keyspace of an 8-bit key. Evidence: scenario. | absent | Q57: choose a profile for stronger keys within a time limit. Evidence: test table. | Q47: infer key length from average guesses. Evidence: scenario (arithmetic). | Q04: predict how faster hardware moves key-size advice. Evidence: scenario. |
| 5.4.C | absent | Q35: find the exported public key file. Evidence: command transcript. | Q02: classify RSA and ECC as asymmetric. Evidence: scenario. | Q07: pick the private key file that decrypts. Evidence: export rows for two pairs. | absent |
| 5.5.A | absent | Q38: judge a vendor's response to a defect (fix led, notice too late). Evidence: scenario. | Q04: choose the installation whose defaults protect from the start. Evidence: defaults table. | absent | Q20: choose the development plan that meets a release policy. Evidence: set policy. |
| 5.5.B | Q56: say what purpose an input check serves. Evidence: scenario. | absent | Q43: choose which characters to keep and remove from a byline. Evidence: set message, requirements. | Q41: predict what happens to a form when validation rejects input. Evidence: scenario. | Q57: choose where and how to validate a six-character label. Evidence: processing-order table. FRQ A(iv): see 5.2.C. |
| 5.6.A | Q52: say which account broke a rule and how staff can tell. Evidence: set file activity log. | Q45: explain why opening a decoy file is worth investigating. Evidence: scenario. | Q37: pick the comparison that shows one file changed. Evidence: digest inventory log. | Q18: trace the save that supplied a published notice. Evidence: set audit log. | Q59: predict which action triggers a honeypot alert. Evidence: scenario (two folders, list against preview). FRQ A(iii): design a trigger that warns during repeated rejections. Evidence: S2 log times. |
| 5.6.B | Q58: choose two monitors that close the gaps for two data classes. Evidence: duties against current coverage. FRQ E(iii): choose what to monitor first, the approach and an alert condition. Evidence: S2 table, S6 log. | Q50: choose the monitoring for a read and a transfer under a clause. Evidence: set policy clause. | Q21: choose the subscriptions that cover the most files in budget. Evidence: set listing owners. | Q12: choose which file gets closer monitoring (the sensitive one). Evidence: scenario. | Q55: pick the monthly totals that justify local checks. Evidence: prices (arithmetic). |
| 5.6.C | Q53: predict the alerts of a digest monitor and a transfer monitor after a copy. Evidence: set log, monitor rules. | Q58: say whether an alert and a report each came in time. Evidence: transfer log clock. | Q45: test an AI claim that an alert leaves time to cancel. Evidence: set message times. | Q05: find the rows that show a notification within three seconds. Evidence: decoy event log. | Q44: say how late the earliest scheduled report is. Evidence: set report schedule. FRQ A(iii): see 5.6.A. |
| 5.6.D | Q60: explain two results (renamed file still matches, another changed). Evidence: hash output. | Q46: find the file that differs from its required revision. Evidence: digest prefix table. | Q38: say why a check is not valid yet (wrong algorithm option). Evidence: shell output. | Q57: choose the utility and file for a pending comparison. Evidence: PowerShell output. | Q43: give the earliest mismatch and the narrowest interval for the change. Evidence: set digest reports. |
| 5.6.E | Q04: flag the request whose full URL exceeds a limit. Evidence: two-part length log (arithmetic). | Q29: say what the log shows about SQL keywords (one keyword, in one field). Evidence: request log joined by ID. | Q17: pick the two requests that show repeated directory traversal. Evidence: catalog request log. | Q16: name the threat an AI alert points to (script in a reader's browser). Evidence: set alert. | Q29: write a report statement about an oversized cookie that claims no more than the log shows. Evidence: gateway alert, reply sizes. FRQ A(i): name SQL injection from rejected lookups. FRQ A(ii): cite two marks and where the valid part number ends. Evidence: S1 table, S2 log. |

## P21 · FRQ matrix

| Exam and hash | Device | Source kinds in order | Split | Source kinds to parts | Password-attack variant | Second attack | Firewall failure | Permission task | Write command |
|---|---|---|---|---|---|---|---|---|---|
| exam-1 `7d3b6ad14cf3` | Station print server `press-elm` (Elmloop Transit) | log, table, table, log, table, log | 2/2/3/3/4 | A: log, table. B: log, table. C: table, table. D: table, table, log. E: table, log. | Online guessing from a list tailored to the account holder | Ransomware | A broad allow sits above a specific deny, so the deny never decides (rule order) | Remove write from others on a data file | `chmod o-w release.csv` |
| exam-2 `14efd829c8ab` | Orchard sensor gateway `dew-hub` (Dewbasket Orchards) | mixed, log, table, log, table, table | 2/2/3/3/4 | A: mixed, log. B: mixed, table. C: log, table. D: mixed. E: mixed, table. | Credential stuffing from an exposure list | Wireless jamming | An allow rule's source range is too wide (/16 where /28 is meant) | Set a file so the group reads only and others have nothing | `chmod 640 calibration.csv` |
| exam-3 `2652418e0509` | Animation render workstation `cel-forge` (Celgrove Studio) | table, table, log, log, table, log | 2/2/3/3/4 | A: table, log. B: log. C: table, log. D: table, table. E: table, table, log. | Password spraying | Trojan | A rule is written for the wrong direction, so the request falls to another rule | Give the owner execute on a script | `chmod u+x render.sh` |
| exam-4 `544ffa83d8a9` | Field survey laptop `cairn-kit` (Cairnpath Survey) | log, table, table, table, log, table | 3/4/2/2/3 | A: log, table. B: table. C: table. D: table. E: log, table. | Offline dictionary attack on a copied password file (digests computed during the run) | Evil twin | An allow rule names the wrong port (4443 where 443 is meant) | Make a private key file readable and writable by its owner alone | `chmod 600 survey.key` |
| exam-5 `381479eba573` | Stockroom database host `tally-bay` (Tallyfern Supply) | table, log, table, table, table, log | 4/3/2/3/2 | A: table, log. B: table. C: table, table, log. D: table, table. E: table, table. | Rainbow table attack on a copied password file (pairs computed before the theft) | SQL injection | No allow rule exists, so the default deny decides | Add group write to a shared data file | `chmod 660 orders.csv` |

Collision rules applied to my matrix:

| Rule | Result |
|---|---|
| Device repeats | None. Five device types, five organisations. |
| Password-attack variant repeats | None. Five variants. Exams 1 and 4 both draw guesses from a list, and exams 4 and 5 both work offline on a copied file. Both pairs are ruled on under "Pairs judged". |
| Second attack repeats | None. |
| Firewall failure repeats | None. Five different faults: order, source range, direction, port, missing rule. |
| Permission task repeats | None. Five different tasks. Every Write part is a `chmod`, which P21 expects. |
| Exam 4 or 5 uses 2/2/3/3/4 | No. |
| Exams 4 and 5 share a split | No (3/4/2/2/3 and 4/3/2/3/2). |
| Exam 4 or 5 repeats a mapping of source kinds to parts | No. No two exams share the full mapping. |

Other P21 records, from my own counts (raw output in the tools file):

| Record | Result |
|---|---|
| Scenario settings | No scenario slug is shared between exams. Each exam uses its own organisations. |
| Namespaces | No registered name of one exam appears in another exam's records. `apcy registry check` passes. |
| Key grids | Every exam is 15/15/15/15. Pairwise differences are 44 to 51 of 60, above the limit of 40. |
| Set layouts | Sets start at Q15, 24, 32, 40, 51 in exam 1. Q17, 23, 31, 39, 48 in exam 2. Q19, 27, 34, 42, 50 in exam 3. Q16, 25, 33, 44, 53 in exam 4. Q18, 26, 35, 43, 49 in exam 5. No two layouts match. |
| Reading load | 6,029 to 6,448 words. Every exam is inside 5,500 to 7,000 and within 3.6% of the batch mean of 6,222. |
| Mean difficulty | 1.983 to 2.017 against a batch mean of 2.000. |
| LO coverage | All 79 LOs appear at least twice. 297 of 335 EK ids are cited (88.7%). |

## Candidates noted before reading earlier reports

I wrote this list before opening any earlier batch report, so that my own reading is on record. The rulings come later in this report.

1. Row 3.1.A: exam 1 Q22 and exam 5 Q39 both rest on EK 3.1.A.2 (MAC flooding).
2. Row 3.4.B: exam 1 Q33, exam 2 Q54 and exam 3 Q15 each ask which of four packets a rule table allows.
3. One port on TCP and on UDP is the deciding detail in exam 1 FRQ D(iii), exam 2 Q54, exam 3 FRQ E(iii) and exam 5 Q50.
4. Row 3.5.E: exam 1 Q24, exam 3 Q51 and exam 4 FRQ A all rest on EK 3.5.E.1 (evil twin).
5. Row 5.2.C: exam 2 FRQ E(ii) and exam 4 FRQ D(ii) both settle access at a shift handover by least privilege. Exam 1 Q29 also allocates by least privilege.
6. Row 4.2.B: exam 4 FRQ B(i) and exam 5 FRQ B(i) both turn on when the digests were computed for a copied password file.
7. Row 5.6.E: exam 2 Q29 and exam 5 FRQ A(i) and A(ii) both look for SQL marks in a parts lookup log.
8. Row 3.5.C: exam 1 Q45 and exam 5 Q28 both choose a baseline capture.
9. Row 5.6.A: exam 2 Q45 and exam 5 Q59 both rest on a decoy file that nobody has cause to open.
10. Row 5.6.D with 5.6.A and 4.4.A: exam 1 Q60, exam 2 Q46, exam 3 Q37 and exam 5 Q43 each compare digests with a baseline.
11. Row 3.3.A: exam 1 Q19, exam 3 Q13 and exam 4 Q04 all rest on EK 3.3.A.1 (screened subnet).
12. Rows 3.3.A and 3.3.B: exam 5 Q03 and exam 2 FRQ D(ii) both count the other devices in a subnet.
13. Rows 2.4.C, 2.2.A and 2.2.B: exam 5 Q08 against exam 2 Q06, exam 1 Q18 and exam 1 Q49.
14. Row 3.5.A: exam 3 Q40 against exam 2 Q11 and exam 5 Q46.
15. Exam 3 set s02 and exam 5 set s03 run the same LOs on a sign-in report.
16. Password spraying is the subject of exam 1 Q59, exam 3 FRQ B and exam 4 Q37.
17. Offline guessing that leaves no log trace is used in exam 1 Q28, exam 4 FRQ B(ii) and exam 5 Q32.

## Patterns visible only across the batch

The brief for this stage asks for patterns that earlier stages may have stopped seeing. I counted these from the records. The numbers are in the tools file.

| Pattern | What I found | Ruling |
|---|---|---|
| Key letter by position | No question number has the same key in all five exams. Four numbers have the same key in four exams (Q12 A, Q23 A, Q29 A, Q31 C). With 60 positions and four letters, chance alone gives three or four such positions (60 × 15/256 ≈ 3.5). | Not a pattern a student could use. |
| Key letter by difficulty | Hard items are keyed A 18, B 15, C 19, D 23. Easy items are keyed A 20, B 21, C 19, D 15. | Within chance for 75 hard and 75 easy items. |
| Key letter by unit | Unit 3 keys D on 25 of 69 items. Unit 5 keys D on 13 of 80. A chi-square test over units and letters gives about 17.4 on 12 degrees of freedom (p about 0.13). | Within chance. Worth watching if Unit 3 items are edited again. |
| Longest run of one key | 2, 3, 3, 3 and 3. | Within the rule. |
| Risk-rating LOs | 2.2.C, 3.1.C, 4.1.D and 5.1.C each appear in all five exams, and each cell ends in a likelihood and impact rating. The cells differ in what the student does: write an entry, correct an AI entry, challenge a rating, justify a rating, or compare two assets. | Not "tested the same way in every exam". The LO text itself asks for a risk rating. |
| An AI under-rates a risk | Exam 1 Q21 (row 4.1.D) and exam 4 Q30 (row 3.1.C) both print an AI entry that says "Low risk" and ask for the corrected entry. | Different rows, different evidence and different results (moderate from an unlikely but disruptive edit, high from an easy and costly outage). No repeat. The frame is shared. |
| One port on TCP and on UDP | Exam 1 FRQ S3 and S4 (port 631), exam 2 Q54 (port 53), exam 3 FRQ S1 and S5 (port 4700) and exam 5 set s05 (port 8121). | Ruled on below. Four exams now use the device, so no further item should adopt it. |
| Log and table formats | Four FRQs (exams 1, 3, 4 and 5) show a firewall log in the same line format and a rule table with the same seven columns. | A shared format, not a shared decision. The five firewall faults differ. |
| Near-identical usernames | Exam 3 uses `asorrel` and exam 4 uses `asorel`. | Different registered names. `apcy registry check` passes. A cosmetic echo only. |
| EK ids used in three or more exams | 3.3.A.1, 3.5.B.3, 4.1.B.2, 4.1.D.2, 5.1.A.3, 5.2.D.3, 5.5.A.1, 5.5.B.2 (four exams), 5.6.C.2 and 5.6.D.3. | I compared every such group in the P20 table. Each holds different decisions. |
| EK 3.5.E.1 in three exams | Exam 1 Q24, exam 3 Q51 and exam 4 FRQ A. EK 3.5.E.3 and 3.5.E.6 are never the basis of a 3.5.E cell. | Ruled on below. The spread inside 3.5.E is uneven, but every LO and 88.7% of EK ids are covered, which meets the batch rule. |

## Pairs judged

Each ruling compares the two cells after removing names, numbers, addresses and option order, as P20 requires. My test is whether the step the two cells share settles the scored decision in both. A shared fact that feeds two different decisions is not a repeat.

### Pairs the brief flagged

| Pair | Ruling | Reason |
|---|---|---|
| Exam 1 Q22 and exam 5 Q39 (EK 3.1.A.2) | No repeat | Q22 asks which sequence describes the attack, against three other named mechanisms. Q39 states the mechanism in its stem and asks how the capture chance moves and what a captured report holds. The answer to Q39 turns on data in transit against data kept on disk, which Q22 never raises. This is the closest same-EK pair in Unit 3, because Q22's key is the premise of Q39. It stays inside the rule. |
| Exam 1 Q24 and exam 2 FRQ A(i) | No repeat | Q24 places a transmitter whose look-alike name is given, from signal strength at three known sites. A(i) names jamming from the loss of every link in one zone. Neither the evidence nor the decision is shared now. |
| Exam 1 Q24 and the other 3.5.E cells | No repeat | Exam 3 Q51 finds the look-alike name in a survey, which Q24 supplies. Exam 2 Q16, exam 4 Q39 and exam 5 Q27 rest on other clauses (MAC flooding counts, a fall in visits, a scan). |
| Exam 1 Q24 and exam 4 FRQ A | No repeat | Exam 4 A(i) finds an unapproved radio identifier under the correct name. A(ii) finds two identifiers broadcasting at once. A(iii) plans repeat scans. Its scoring rules reject signal strength alone. Both sources print `ssid=` and `signal=` fields, but exam 4 never uses the signal value to decide anything. The shared field names are a log format. |
| Exam 2 Q54 and exam 1 FRQ D(iii) | No repeat | Both need the fact that a TCP rule does not match UDP on the same port. In Q54 that fact only shows that some UDP packet can pass. The key is then chosen among three UDP packets by the source ranges and the rule order. D(iii) traces two logged requests after an insertion and says which rule decides each. |
| Exam 2 Q54 and exam 3 FRQ E(iii) | No repeat | E(iii) chooses TCP over ALL for a new deny so that a required UDP service keeps working. Q54 is given the faulty rule and sorts packets through it. The shared fact settles neither. |
| Exam 1 Q33 and exam 2 Q54 | No repeat | The answer form is the same ("the outbound packet that is allowed"). Q33 matches one host's request by direction, port and protocol in a table with no overlapping rules. Q54 depends on rule order across overlapping ranges and on a rule written for the wrong protocol. |
| Exam 3 Q40 and exam 2 Q11 | No repeat | Q40 finds the log row that records passive mode, working back from sign-ins that continued. Q11 has no stimulus and states what an inline NIPS can do. They are two sides of one contrast, on different EK ids. |
| Exam 5 Q08 and exam 2 Q06 (EK 2.4.C.2) | No repeat | Q06 decides from the order of a staff exit and a visitor entry that an escort rule was broken. Q08 picks the clip that falls in the alerted zone and window, sets aside an animal clip, and reads what the person did. |
| Exam 5 Q08 and exam 1 Q18 or Q49 | No repeat | Q18 names dumpster diving from a stem. Q49 traces which services share one power source. Q08's keyed clip shows power being cut, but Q08 does not ask which services stop. |
| Exam 3 set s02 and exam 5 set s03 | No repeat | I agree with the withdrawal of batch-opus-r1-09. Both sets run 1.1.C, 1.2.C and 2.1.A in order on a short report, and exam 5 inserts 4.2.B. No item decision repeats: likelihood and impact across two services against the direct loss from a counterfeit page, a late code and a surviving session against an enrollment choice, and pretexting evidence against urgency once scarcity is removed. The sets differ in length, position and stimulus rows, so the layouts do not match under P21. |
| Exam 5 Q03 and every backup or recovery cell | No repeat | The brief's label does not fit the item. Q03 sits on LO 3.3.A and asks which of two subnet plans (8/8/8 or 4/4/16) leaves fewer other devices reachable in the worst case. It is not a backup or recovery item. I compared it with the backup and recovery cells anyway (exam 2 Q22, exam 2 Q07, exam 4 Q34) and found nothing shared. |
| Exam 5 Q03 and the segmentation cells | No repeat | The nearest cell is exam 2 FRQ D(ii), which follows one sensor's flood before and after a split. Both count the other devices in a subnet. Q03 compares the largest subnet of two finished plans and has no before and after. I agree that batch-astra-r3-01 is fixed. |

### Pairs I raised myself

| Pair | Ruling | Reason |
|---|---|---|
| Exam 2 FRQ E(ii) and exam 4 FRQ D(ii) (row 5.2.C) | No repeat, and the closest pair no earlier report discusses | Both parts are set at a shift handover, and both are settled by giving a person only the access the stated duties need. I verified the two parts, their sources and their scoring rules. They differ in what is scored. Exam 2 asks for the name of the principle and one right out of three for the incoming worker. Exam 4 asks for a four-item access record (subject, object, operations, reason), its answer leaves the incoming worker with nothing, and its scoring rule refuses the label "least privilege" alone. The frozen plan pins different concepts (`least-privilege-bound` and `custody-review-record`). I hold this short of a repeat because the answers, the forms and the deciding evidence differ. A stricter reader could take one point here. See observation 1. |
| Exam 1 FRQ D(iii) and exam 3 FRQ E(iii) (row 4.3.D) | No repeat | No earlier report compares these two directly. Both put a TCP and a UDP flow on one port and both involve a deny for every protocol. Exam 1 gives the deny and its position and asks which rule decides each of two logged requests. Its UDP flow is unwanted traffic that stays blocked. Exam 3 asks the student to choose the protocol so that a required UDP service is not caught. One traces and the other designs, and the results differ. |
| Exam 2 Q45 and exam 5 Q59 (EK 5.6.A.2) | No repeat | Both rest on the fact that routine work never opens a decoy. Q45 asks why an alert is worth a look. Q59 asks which of four actions raises the alert, which also needs the student to work out which of two files is the decoy and to tell listing from opening. Q45's key is one premise of Q59, as with Q22 and Q39. |
| Exam 4 FRQ B and exam 5 FRQ B | No repeat | Both describe a copied file of unsalted digests and count the accounts recovered. B(i) in each turns on when the digests were computed, with opposite answers that the framework treats as two attacks (dictionary and rainbow table). The remaining parts differ: a silent log, a choice of two controls out of four and a verifier's purpose in exam 4, against a reset rule and salted digests in exam 5. Once exams 1 to 3 hold the three online variants, two offline variants must share this skeleton. |
| Exam 1 FRQ A and exam 4 FRQ B (list-based guessing) | No repeat | Exam 1 decides online against offline from a sign-in burst and ties a recovered list to the account holder. Exam 4 decides how candidates were chosen and when digests were computed. No FRQ uses brute force. |
| Exam 2 Q29 and exam 5 FRQ A(i) and A(ii) (EK 5.6.E.1) | No repeat | Both show a parts lookup log with SQL words in it. Q29 joins three log lines by request and field order to find which field holds a keyword, and rules out the application's own template. A(i) names the attack and A(ii) cites two marks past the end of a valid part number. The setting is close. The decisions are not. |
| Exam 1 Q45 and exam 5 Q28 (EK 3.5.C.2) | No repeat | Q45 holds steadiness equal and tests whether a capture is clean and representative. Q28 holds cleanliness equal and tests steadiness against a tolerance. |
| Digest comparison in exam 1 Q60, exam 2 Q46, exam 3 Q37 and exam 5 Q43 | No repeat | Each has its own deciding step: a rename that leaves a digest unchanged, a required revision among several, the right baseline for one file, and the interval between the last match and the first mismatch. |
| Screened subnet in exam 1 Q19, exam 3 Q13 and exam 4 Q04 | No repeat | A role from the services hosted, a segment from the connection directions, and a justification of the label. |
| Password spraying in exam 1 Q59, exam 3 FRQ B and exam 4 Q37 | No repeat | The scope of an alert across four sources, naming the attack and writing a per-source alert, and the accounts still at risk afterwards. |
| Offline guessing leaves no log trace: exam 1 Q28, exam 4 FRQ B(ii) and exam 5 Q32 | No repeat | Ranking two services' remaining risk, explaining a silent log, and judging what a later successful sign-in can show. |
| Credential stuffing in exam 2 FRQ C(i) and exam 4 Q14 | No repeat | Exam 2 names the attack from a burst and an exposure list. Exam 4 states the attack and asks which three rows support it by timing and by factory defaults. |
| Exam 1 FRQ C(iii) and exam 2 Q59 (symbolic `chmod`) | No repeat | One writes a command that removes write from others on a data file. The other picks the command that removes execute from group and others on a script while keeping read. P21 expects `chmod` to recur and bars only a repeated permission task. |
| Exam 2 Q52 and exam 5 Q51 (EK 4.4.B.1) | No repeat | Q52 tests two detectors against two reserves by arithmetic. Q51 explains from a table why one device was ruled out and why signature matching was suggested. |

## Scores

| Score | Value | Findings that lowered it |
|---|---:|---|
| diversity | **100** | none |
| overall | **100** | Equal to diversity (P19) |

All five exams are covered at the hashes in the header, so both scores are set.

## Findings

No finding this round. Fable owns no earlier batch finding. Batch findings carry no criterion (P19).

### Observations (no deduction)

1. **Two FRQ parts share the shift-handover frame.** Exam 2 FRQ E(ii) (`exams/exam-2/frq.yaml`, S1 row "Shift handover") and exam 4 FRQ D(ii) (`exams/exam-4/frq.yaml`, S3 rows "Custody review" and "Next shift") both settle access at a handover from the stated duties. I rule it short of a repeat for the reasons in "Pairs I raised myself". If either FRQ is reopened for another reason, the cheaper side is exam 2: renaming the S1 row and the phrase "for the shift handover" in the prompt (for example to a delivery check) removes the shared frame without touching a decision, a score or the frozen plan. I do not ask for that edit now, because it would reopen a cleared exam for a surface echo.
2. **The protocol field on a shared port is used in four exams.** See the pattern table. Each use carries a different decision. A fifth use would start to look like a habit, so future firewall edits should pick another field.
3. **EK 3.5.E.1 carries three of the 3.5.E cells, and 3.5.E.3 and 3.5.E.6 carry none.** This is a coverage choice inside one LO, within the batch rule. I mention it because exam 1 Q24 moved onto 3.5.E.1 in the last fix.
4. **The task notes describe exam 5 Q03 as a backup or recovery item.** It is a subnet reach item on LO 3.3.A. I judged it against both kinds of cell.
5. **Usernames `asorrel` (exam 3) and `asorel` (exam 4)** differ by one letter. No rule is broken.

### Earlier findings: my view of each status

Fable owns none of these. I checked each against the current records through my own P20 table.

| ID | Recorded status | My view | What the records show now |
|---|---|---|---|
| batch-astra-r1-01 | fixed | Agree | Exam 1 D(ii) moves a host deny above a general allow. Exam 2 B(ii) narrows a source range. |
| batch-astra-r1-02 | fixed | Agree | Exam 1 Q24 places a transmitter by signal strength. Exam 2 A(i) and A(ii) diagnose jamming and plan a noise test. |
| batch-astra-r1-03 | fixed | Agree | Exam 2 Q54 turns on protocol and ordered ranges. Exam 3 Q15 rebuilds a source from disjoint ranges and a default deny. |
| batch-astra-r1-04 | fixed | Agree | Exam 1 Q34 varies port and direction with TCP fixed. Exam 1's FRQ still shows TCP and UDP on port 631, where the UDP flow is unwanted traffic. I ruled on that pair above. |
| batch-astra-r1-05 | fixed | Agree | Exam 1 Q59 rejects narrowing an alert to one source. Exam 3 B(ii) writes a per-source alert that ignores one user's retries. |
| batch-astra-r1-06 | fixed | Agree | Exam 4 B(ii) explains a silent log. Exam 5 Q32 judges what a later success can show. |
| batch-astra-r1-07 | fixed | Agree | Exam 1 E(i) names ransomware from a payment notice. Exam 3 Q53 separates a logic bomb from a rootkit. |
| batch-astra-r1-08 | fixed | Agree | Exam 4 Q12 holds impact equal and decides by sensitivity. Exam 1 E(iii) weighs damage, value and review time. |
| batch-astra-r3-01 | fixed | Agree | Exam 5 Q03 compares the largest subnet in two plans. Exam 2 D(ii) follows one sender before and after a split. |
| batch-opus-r1-01 | fixed | Agree | Exam 1 Q04 adds two URL parts to find a long request. Exam 5 Q29 judges what a report may claim. |
| batch-opus-r1-02 | fixed | Agree | Exam 3 Q56 tests a claim about which bid is which. Exam 4 Q10 justifies anomaly detection under a limit. |
| batch-opus-r1-03 | fixed | Agree | Exam 5 Q32 logs only events after the copy. Exam 4 Q53 excludes an exposure that came after the sign-in. |
| batch-opus-r1-04 | fixed | Agree | Exam 3 Q35 separates piggybacking from tailgating. Exam 5 Q08 confirms a breach by zone, window and clip content. |
| batch-opus-r1-05 | fixed | Agree | Same change as batch-astra-r1-02. Only exam 2 A(i) applies the jamming test. |
| batch-opus-r1-06 | fixed | Agree | A deny under a broader allow is only in exam 1 FRQ D. Exam 2 Q54 has a protocol fault and exam 5 Q30 a redundant deny. |
| batch-opus-r1-07 | fixed | Agree | Exam 2 Q23 compares a rate with a stated normal. Exam 3 Q25 reads failures paced under a lockout window. |
| batch-opus-r1-08 | fixed | Agree | Exam 3 Q38 asks whether a check is valid at all. Exam 4 Q57 picks a utility and a file. |
| batch-opus-r1-09 | withdrawn | Agree with the withdrawal | No item decision repeats and the layouts do not match. The dispute in `disputes.md` is sound. |
| batch-opus-r1-10 | fixed | Agree | Exam 1 Q22 traces the mechanism with no counts. Exam 2 Q16 infers flooding from per-port counts. |
| batch-opus-r1-11 | fixed | Agree | Exam 3 Q40 reads one sensor's mode row. Exam 5 Q46 attributes a block among paired alerts. |

## Coverage

- **Read in full, before any earlier batch report:** `docs/drafting/review-brief.md`, the batch rules in `docs/drafting/blueprint-rules.md`, all 300 item records (stem, every option, key, explanation, stimulus and fingerprint), all 25 set stimuli, and all five FRQ records (sources, 70 parts, model responses and scoring rules). I read them through script dumps ordered by LO, then again in a compact form while writing each P20 cell.
- **Tables saved first.** Commit `226d9db` on this branch holds the P20 table, the P21 matrix and my candidate list. I opened the earlier batch reports only after that commit.
- **One slip in that order.** Before the tables were saved, I printed the last 40 lines of `reviews/batch/ledger.yaml` to see the entry shape. That showed me the one-line summaries and statuses of batch-opus-r1-02 to r1-11 from Opus round 3. I had opened no report file at that point. Every pair those lines name was already in the brief's list of flagged pairs or in my own notes, but my reading of those rows was not fully blind.
- **Read after saving:** `reviews/batch/ledger.yaml` in full. `astra-r5.md` and `opus-r3.md` from the FRQ matrix to the end. `disputes.md` in full. The round 2 fix summary in full, and the round 1 fix summary through its findings and distinctness sections. The original text of batch-astra-r1-04 in `astra-r1.md`. The cross-exam passages of each exam's latest Fable report (exam 1 round 6, exam 2 round 2, exam 3 round 4, exam 4 round 3, exam 5 round 5).
- **Not read in full:** the bodies of `astra-r1.md` to `astra-r4.md`, `opus-r1.md`, `opus-r1-tables.md` and `opus-r2.md`. I searched them for the cells I ruled on (the handover parts, exam 1 D(iii) against exam 3 E(iii), and the decoy items) and took each finding's history from the ledger, which records every round, and from the two latest reports, which restate every finding. I did not read the per-exam Fable reports beyond their cross-exam passages.
- **Not done:** `make check`, as instructed. I did not solve items again or inspect rendered pages. This is a batch round, each exam's own ledger covers correctness and presentation, and the batch score has no presentation criterion. The render ran and reported 0 failures for all five exams.
- **ROOM-CLEAN:** I worked only from files in this repository and the two briefs. I did not open `audits/`, `clones/`, `bluebook-refs/`, the course description or any scratchpad discovery file, and every search excluded those folders.
- **Tool output:** [`fable-r1-tools.txt`](fable-r1-tools.txt). The render, `council status` for each exam, `council check`, `validate`, `verify` (82 script-verified, 218 conceptual), `dupes` (300 items, 70 FRQ parts, 0 failing, 0 waived, 0 reported, 0 leak candidates), `keys check --complete`, `blueprint conform --complete`, `blueprint check` and `registry check` all passed. The two pytest files gave 120 passed. The batch counts come from short scripts over the item records, which the tools file lists with their output.

## Ledger entry

Appended to `reviews/batch/ledger.yaml`:

```yaml
- stage: fable
  reviewer_model: claude-fable-5-2
  date: 2026-12-20
  exams:
  - exam: exam-1
    exam_hash: 7d3b6ad14cf35c499437f7ed257237d6853c5c71550a30a268ee2eddbe16194c
  - exam: exam-2
    exam_hash: 14efd829c8ab340603d44d198e555722e78e200bce51474915e997317bf12477
  - exam: exam-3
    exam_hash: 2652418e05098a1ae0589e3b49bfdb02387a3fcca9cc84f33f91fa778980acff
  - exam: exam-4
    exam_hash: 544ffa83d8a916f76ffaefc28374bff6c98dd377b2336ae4c3712e307d8641d0
  - exam: exam-5
    exam_hash: 381479eba573324f724ea1560853c2ebba14b08b50c6ab2d97d4e7593b1101a3
  scores:
    diversity: 100
    overall: 100
  findings: []
  report: reviews/batch/fable-r1.md
```
