# Unit 4 independent clean-room verdict for issue 57

A uses 864752a4b6e59de555ee0281e0e4eb2157fcc240. B uses 4ac489d91186e9bcd0e7f125c12b45dc1fb3f279. The comparison base is d85d58b0253423699a65c401a500ebfc9bb653f4. All line numbers below refer to the respective commit's study/guides/unit-4.md.

## Independent answers recorded before viewing either key

I extracted only the numbered questions between each **Check yourself** label and the next bold label using git show and extract.py. I consulted the scenario evidence preceding A's questions for the ratings, local rules, maintenance and event records. I have not opened the answer lists. The labels identify topic and question in source order.

### A · 4.1

1. **A4.1.1** The notebook is a personal computer for one editor doing everyday work and acts as a server when it responds to audio requests. The notebook form also makes it mobile.
2. **A4.1.2** Trojan describes the deceptive presentation. A keylogger captures the typed information, a form of spyware.
3. **A4.1.3** Impact increases because deletion now loses the only copy and disclosure breaks confidentiality. Physical access likelihood can stay low. Reassess the combined risk.
4. **A4.1.4** An unprotected firmware setup can still permit a different boot source, potentially circumventing installed OS controls. Autorun only concerns what starts when media are inserted into a running system.

### A · 4.2

1. **A4.2.1** The enrollment digest depends on both the password and its original salt. A new salt changes the input, so the stored and recomputed results almost certainly differ. Reuse the account's saved salt and settings to verify.
2. **A4.2.2** Credential stuffing under the course convention. The detector identified matching manufacturer-supplied pairs for devices. Spraying involves a common guess across identities.
3. **A4.2.3** Two kinds, knowledge twice and biometrics once. Removing the fingerprint leaves one kind and ends MFA.
4. **A4.2.4** No. The fourth failure at 09:04 starts a ten-minute lock through 09:14. The live service's limit cannot affect local comparisons against copied records.
5. **A4.2.5** Seventeen distinct inputs must share at least one of sixteen outputs. SHA-256 has 2^256 possible outputs. Counting proves existence without providing a feasible way of obtaining a pair.

### A · 4.3

1. **A4.3.1** No. Support staff alone may install even an approved program. Mira should ask support.
2. **A4.3.2** The installer was quarantined at 12:04. Removal is only reported at 12:30, so at 12:15 she cannot claim deletion.
3. **A4.3.3** No. Both fixes must be running, including OS revision 42. Revision 41 fails the check even with sharing revision 8 active.
4. **A4.3.4** Rule 4 denies it. A new connection from the desk is outbound. Rule 1 covers initiation in the opposite direction and repaired rule 3 allows only the publisher as destination.

### A · 4.4

1. **A4.4.1** Row 6 creates session 64 and row 8 records the same session asking for publishing privileges. That request was denied and did not grant rights. Row 7 separately denies access to the original.
2. **A4.4.2** Row 6 confirms both checks passed, including possession of the issued token. A password leak alone leaves this unexplained.
3. **A4.4.3** The quick spread across accounts suggests spraying. We cannot infer whether one password was repeated or different pairs were tried, so stuffing and other explanations remain possible.
4. **A4.4.4** False positive for suspected intrusion, although the unusual hour was correctly detected.
5. **A4.4.5** Replace all 38. Every copied record may be subjected to offline comparisons with no service-log evidence.

### B · 4.1

1. **B4.1.1** It acts as a server while providing files to other network users.
2. **B4.1.2** A worm is suggested by spread without a user opening an infected file or taking action. That observation supports the hypothesis without proving autonomous replication.
3. **B4.1.3** A networked embedded computer, also an IoT device. A special-purpose platform may lack resources or support for installing general endpoint tools.
4. **B4.1.4** Firmware setup or boot selection is inadequately restricted. Another boot environment can bypass the normal OS sign-in and its access checks. Disk encryption could still protect data.
5. **B4.1.5** Estimate reachability and the harm if compromised. Service disruption or loss of sensitive records may be severe on the circulation server. A replaceable public calendar may suffer far less loss at the same likelihood.
6. **B4.1.6** A logic bomb. The date is the condition that triggers the destructive behavior.

### B · 4.2

1. **B4.2.1** Both results have 256 bits, 32 bytes, from SHA-256's fixed output size.
2. **B4.2.2** Equal unsalted digests expose likely password reuse. Previously computed unsalted matches can reveal common passwords directly. Unique salts remove these shortcuts while leaving individual weak passwords vulnerable.
3. **B4.2.3** Comparisons could have used a copied database offline, producing no sign-in requests or failures at the portal.
4. **B4.2.4** (a) MFA with knowledge and possession. (b) Two knowledge checks, one kind, so no MFA. (c) MFA with possession and biometrics.
5. **B4.2.5** Four failures constrain repeated online guesses against that account, including online brute force. Offline comparisons do not pass through the portal and face no such limit.
6. **B4.2.6** For independent uniform selection from typical alphabets, 26^14 is much larger than even 95^8. The extra length outweighs the smaller alphabet. Predictability or a different alphabet could change this comparison.

### B · 4.3

1. **B4.3.1** An acceptable use policy. A posted restriction is an administrative control. Enforcing it automatically would require a separate technical measure.
2. **B4.3.2** Assuming ordered first match, rule 1 admits the request before the narrower deny is reached. Move the subnet deny above the general allow.
3. **B4.3.3** Quarantine isolates the suspected file while keeping it recoverable once investigation establishes a false positive.
4. **B4.3.4** Timely patching would close that specific vulnerability once the fixed version is active, blocking infection by that path.
5. **B4.3.5** Deny outbound connections using the conventional FTP control service. Match outbound direction and destination port 21, specifying TCP if transport is a separate field. A port restriction alone cannot guarantee a ban on FTP over other ports.
6. **B4.3.6** A new or changed threat can lack a matching known signature. Current definitions still have limits.

### B · 4.4

1. **B4.4.1** A host-based indicator. An unexplained automatic service is a persistent change to the device's configuration.
2. **B4.4.2** Renaming leaves byte-identical files' digests unchanged, so the same hash can match all 40 copies while a single filename misses renamed ones.
3. **B4.4.3** Suspect spraying from the breadth of one failure per account and the burst from one source. These records cannot establish reuse of one guess. Testing different pairs could also fit.
4. **B4.4.4** The controller may lack compute capacity or agent support. A network monitor can observe its traffic externally, though internal actions may be invisible.
5. **B4.4.5** A deviation from a poorly fitted baseline can flag a legitimate weekly surge. Anomaly detection can find unfamiliar threats at the cost of false alarms. A signature detector typically lacks a known malicious pattern matching that benign workload.
6. **B4.4.6** A host monitor can still detect suspicious local changes or processes after perimeter defenses fail, enabling investigation and containment before further damage.

---

## Judgment after opening both keys

**Choose A (864752a), 95/100. B (4ac489d) scores 77/100.** A teaches a reader how to decide what a record establishes, how to test the decision against a policy and what uncertainty remains. Its interview scenario connects four different technical tasks without requiring much setup. B offers more practice and more complete comparison tables, but its strongest worked exercises also teach several unjustified inferences. Use A as the integration base with the small clarifications below. No substantive answer-key blocker found in A.

The read-only pre-key file is [blind.md](blind.md), SHA-256 `e36f0e57edf27ce381b981e330293d51893247bfe1a9eac34e1e588b6d928d97`. Question IDs in the table below continue the IDs in that file. A has 18 and B has 24. The first portion of this report remains byte-for-byte identical to the saved answers.

### Key comparison

“Match” means the answer and decisive reasoning agree. “Qualify” means the intended response is identifiable but the key or prompt needs a condition or a less certain conclusion. This is an evaluation of instructional quality, not a student grade.

| Questions | Key lines | Comparison in question order |
| --- | --- | --- |
| A4.1.1–4 | 90–93 | 1 match, personal computer and server. A mobile description is also possible. 2 match, trojan and keylogger. 3 match, higher impact. 4 match, unprotected boot choices. |
| A4.2.1–5 | 209–213 | 1 match, original salt. 2 match, default pairs under stuffing. 3 match, two kinds falling to one. 4 match, neither at 09:12 nor protection of a copy. 5 match, 17 distinct inputs and no efficient constructive implication. |
| A4.3.1–4 | 314–317 | 1 match, support alone. 2 match, quarantine precedes removal. 3 match, both revisions required. 4 match, rule 4 rejects the new reverse-direction connection. |
| A4.4.1–5 | 411–415 | 1 match, rows 6 and 8, session 64, denied. 2 match, token success unexplained. 3 match, suspected spraying with alternatives. 4 match, false positive. 5 match, all 38. |
| B4.1.1–6 | 179–184 | 1 match, serving files. 2 qualify, worm is a plausible lead. Absence of user activity cannot establish replication or rule out another automated cause. 3 match, embedded IoT with limited resources. 4 match, boot settings and OS checks. 5 match, consequences. 6 match, date-triggered logic bomb. |
| B4.2.1–6 | 424–429 | 1 match, 256 bits. 2 qualify, direct reuse clues and generic precomputation are lost, but learning weak passwords remains possible. 3 match as one explanation, offline comparisons. 4 match, yes/no/yes. 5 match, online guess limit only. 6 match in direction and scale. The key uses 94 symbols, my answer used an upper bound of 95. Specify independent choices and whether four classes are allowed or required. |
| B4.3.1–6 | 576–581 | 1 match, acceptable use policy. 2 match, first allow wins until reordered. 3 match, recoverability. 4 match, patch that flaw. 5 qualify, outbound direction and destination port 21 cover the conventional control connection. A service-aware rule and a port rule have different coverage. 6 match, no matching signature. |
| B4.4.1–6 | 764–769 | 1 match, host configuration. 2 match, unchanged content. 3 qualify, spraying best fits the speed and spread but cannot be uniquely identified from those facts. 4 match, constrained controller. 5 match, benign spikes can cause false positives. 6 match, containment after earlier defenses fail. |

All 18 A answers agree. All 24 B answers identify the intended learning point, with four material qualifications at B4.1.2, B4.2.2, B4.3.5 and B4.4.3. The worked explanations below have additional issues independent of those answers.

### Technical verdict by topic

| Topic | A | B |
| --- | --- | --- |
| 4.1 Device vulnerabilities and attacks | **Pass.** Lines 15–52 explain role and form, overlapping malware behaviors, firmware versus autorun and the difference between a listener and exploitation. Lines 54–66 explicitly combine reachability, likelihood and consequences for all three ratings. The Telnet example is appropriately contextualized. | **Revise.** Lines 30–60 and 92–116 offer good classification and a useful written risk record. Lines 64, 120 and 180 infer too much from a click or its absence. Running an attachment also fits a trojan. Add evidence of an infected host replicating into other files or autonomous propagation between machines. Lines 70, 104 and 112 should establish an affected version and accessibility before calling a public flaw an easy target. |
| 4.2 Authentication | **Pass.** Lines 99–129 distinguish repeated input, changed bytes, a prefix versus full verification, collisions, pre-images and verification with the enrollment salt. Lines 131–181 distinguish where a comparison occurs from the credential source, count required factor kinds, then derive a concrete lock interval. The three distinct sample prefixes check out. | **Substantive changes needed.** The six factor combinations at 287–294 and policy choices at 321–349 are useful. The three example digest prefixes and runnable output check out. Lines 210–212 contradict the pigeonhole example by claiming impossibility and a guarantee of equality. Lines 231–245, 268–272, 349 and 359 conflate demonstration hashing, uniqueness, table lookup and per-guess cost. Lines 302, 319 and 341 confuse permitting a larger alphabet with imposing a composition requirement and assume universal word-list coverage. |
| 4.3 Protecting devices | **Pass.** Lines 219–261 separate policy, install authority, scan outcome and active patch level. The revision 42/8 check is a clear policy-to-evidence exercise. Lines 267–295 define the direction, destination port, ordered evaluation and handling of replies. The repair retains the authorized path, rejects the unwanted one and identifies the content-control limitation. | **Substantive changes needed.** The P1–P4/E1–E7 comparison at 481–521 and rule trace at 523–533 are strong teaching formats. A filename cannot establish written passwords. A drive label alone is weak ownership evidence. The reordered deny fixes the tested FTP path but leaves arbitrary outbound transfers permitted, contrary to the broad wording of P4. The text at 475 describes a final catch-all, while rule 6 covers only inbound requests and rule 4 covers remaining outbound requests. |
| 4.4 Detecting attacks on devices | **Pass.** Lines 323–359 distinguish host, file and behavior evidence, cost and performance, and why an endpoint intervention can still matter. Lines 363–390 join authentication to later authorization decisions without claiming an unauthorized read. They distinguish evidence of the guesses from mere timing and require every exposed account to reset. | **Substantive changes needed.** Lines 587–649 use a sound content-versus-name demonstration and correctly total the equipment costs. Lines 651–726 and 766 repeatedly turn plausible hypotheses into determinations. A factory username and a successful result do not establish a factory password. The attempt pattern cannot establish the same password across accounts. A recorded lock cannot establish that submissions stopped. The all-account reset at 717 is appropriate. |

### Corrections in priority order

**For A before publication**

1. At 83 and 90 specify “Which usual personal-use category and which network role?” to remove the third plausible answer suggested by the mobile-computer definition at 71. Keep credit for a well-supported additional description.
2. At 144–148 distinguish candidate selection from where verification happens. The framework illustrates dictionary and exhaustive comparisons offline. The broader terms can describe candidate choice in other contexts. Make the course convention as visible here as it is for defaults and location. At 118–129 explicitly distinguish the earlier general SHA-256 file example from a purpose-built password hashing function, and at 174 say history compares each stored record using its own saved salt.
3. At 273–280 label the last column “Service” or explicitly mark it as the exercise's service-aware abstraction. The prose already discloses the convention. At 357 connect a changed pattern directly to the term “evasion.” These are refinements, not failures of the example.
4. Keep the list of course-specific conventions ready for the eventual PR. Lines 66, 143, 161 and 179 cover the low-tier Telnet illustration, factory credentials within stuffing, required location as a factor and differing views of scheduled expiration. Lines 233, 248 and 283 use antivirus/anti-malware equivalence, the small targeted patch and ordered first-match rules. Lines 384–390 revisit the attack distinction. No PR was created or reviewed.

**For B before any wholesale adoption**

1. **Evidence discipline, 496, 519, 685–688, 703, 709–715, 721–722, 747 and 766.** Require confirmed file contents or mark E5 for investigation. A log entry establishes a lock decision and a later success after expiry. It cannot reveal whether anyone continued trying. Mark row 8 of set B as apparently routine pending corroboration. For set C either supply independent confirmation of default-pair use or ask what is suspected and what remains unknown. A success on a device's original username can occur after a password change. The same distinction applies to a suspected spray. Reconcile the 07:58 sign-in with the stated 08:00 start at 667–684 and specify whether the local card requirement at 345 applied to remote access on March 4.
2. **Policy trace, 475, 486, 502–533, 568 and 571–580.** Narrow P4 to the standard FTP control connection in the model or state that the general file-transfer ban remains unverified. Explain the two direction-specific fallback rows and label the columns. State that the source is within the denied range so Q2 tests rule order without requiring subnet arithmetic, per scope line 16. Use “prohibit” at 439 to keep the policy distinct from its enforcement.
3. **Hashing and factor claims, 210–212, 231–245, 268–272, 296, 302, 319, 341, 349, 353, 359, 416 and 425.** Teach computational impracticality and strong evidence of integrity. Label the tiny-salt fast-hash illustration as pedagogical only. Explain that independent salts separate records and frustrate shared precomputation without guaranteeing different digests or substantially slowing each comparison against a single record. Describe precomputation as speeding a possible match within its coverage. A single incident can compromise more than one factor. Distinguish the allowed character set from restrictions on valid strings. Avoid “every dictionary list.”
4. **Scope and editing.** B's worked examples are worth keeping selectively. Shorten repeated lists and policy restatements. The glossary at 738 defines EDR too narrowly as a paid service. Distinguish endpoint detection and response capabilities from optional outsourced management. Supply a light backdrop for B's first-match and salted-hashing figures before reusing them on dark pages. Both leave dark labels on transparency.
5. **Scenario hygiene.** The registry gate passes. Nevertheless the example table at 709–713 uses literal account names including `admin`, a fixtures username at registry/scenarios.yaml line 70. Other table identifiers are outside the named study roster at lines 55–64. For strict scenario separation use generic role descriptions and a confirmed-default indicator, or register distinct study names. Treat this as a manual concern, not a reported failure from the gate.

### Useful material to port from B into A

- **Highest value** comes from adapting three rows of B 287–294 after A 163. Include repeated knowledge, two biometric readers and an enforced location check. Add one case where an address is only logged.
- Reuse the idea of B 603–616 as a short runnable demonstration next to A 334. Preserve the warning that a ubiquitous empty-file hash has no useful threat specificity. Specify a fresh working directory because touching an existing file does not empty it.
- Add one explicit “outside the written policy” finding from the structure of B 515–521 to A 252–259. Use a locally invented observation that does not require a new identifier. Ask separately whether the device complies and whether the policy is adequate.
- If space permits, borrow B 690–703's log-table format for one small ambiguous case. Keep A 382–390's demand for independent evidence. Avoid merging all three extra log sets or importing B's unqualified conclusions.

### Coverage and gate evidence

Both guides map every Unit 4 identifier in the coverage report. I compared the emitted identifiers with the certified index and checked definitions separately. The targets below count distinct terms within each topic, including terms repeated across topics. Word estimates include tables, glossaries, exercises and feedback. They omit metadata, coverage tags, figure markup, fence labels and punctuation-only tokens. This is an editorial length check, not a gate.

| Topic | Both guides LO / EK | A glossary | B glossary | A / B questions | A / B words |
| --- | --- | --- | --- | --- | --- |
| 4.1 | 4 / 19 | 37/37 | 37/37 | 4 / 6 | 1,552 / 2,757 |
| 4.2 | 4 / 24 | 47/47 | 46/47 locally | 5 / 6 | 1,905 / 3,433 |
| 4.3 | 4 / 11 | 16/16 | 16/16 | 4 / 6 | 1,404 / 2,028 |
| 4.4 | 4 / 17 | 20/20 | 20/20 | 5 / 6 | 1,645 / 2,655 |
| Unit 4 | **16 / 71** | **113/113 unique** | **113/113 unique** | **18 / 24** | **6,506 / 10,873** |

B defines “authentication” at 152 in 4.1, so its 4.2 glossary omission is a local lookup inconvenience only. The additional cross-topic EK tags on B 477 and 636 correspond to autorun and embedded hardware. B's practice headings at 166, 411, 563 and 751 have LO-only tags. Add relevant EK tags if keeping them as separate instructional subsections. Both guides have at least one worked example, explicit confusion contrasts and answered practice in every topic. A's long 4.2 is justified by its 24 EKs. B's total is about 67% higher and three topics exceed 1,800 words before the glossary and checks.

**Verification environment.** I used the issue body and certified framework and scope at d85d58b, unchanged from the wall-log certification at 13f1685. In two independent temporary git archives I overlaid only each candidate's guide and SVGs on the d85d58b tools, tests, registry and clean gate inputs. The two candidates share parent d5387af and add only their study files relative to that parent. Running with the newer tools avoids accidentally rolling back the shared tooling changes. I used `uv sync --locked` offline with Python 3.12.13. No checkout, original tracked content, GitHub issue, branch or PR was changed.

| Verification | A | B |
| --- | --- | --- |
| Study lint and coverage | Pass, 87/87 | Pass, 87/87 |
| Study run-examples | Pass, 0 runnable blocks, worked tables satisfy the alternative | Pass, 2 runnable blocks executed |
| Safety lint and study registry | Pass | Pass |
| Framework check and clean-room guard in scoped archives | Pass | Pass |
| All registered commands via `uv run python -m apcy.gates` | 14/14 pass | 14/14 pass |
| Focused pytest suites for study, guide scenarios, content lint, content context and duplicates | 1,084 passed, one temporary directory cleanup warning | 1,084 passed |
| Distinct printed SHA-256 input prefixes independently checked | 3/3 | 3/3 |
| Local SVG parsing, rendering and description review | 1/1 | 3/3, transparency caveat above |
| Duplicate threshold 0.50, temporary question records | 18 prompts × 0 exam units | 24 prompts × 0 exam units |

The initial focused test run omitted a workflow file needed by one documentation test. I added the unchanged d85d58b workflow file to both archives and reran the full focused selection. All tests then passed. The registered style checks report the same three option-length warnings on fixture content in both runs. These do not concern either guide.

**Cross-bank limit.** The default duplicate check reads YAML drill and exam records and sees zero guide questions. I therefore exported the already-extracted prompts without keys into temporary drill-bank FRQ parts, asserted 18 and 24 nonempty normalized bodies and ran `uv run apcy dupes --cross-bank --drills <temporary-prompt-directory> --report-at 0.5 --fail-at 0.5` in each archive. Both exited 0 with no reported or waived pairs. The five production exam directories contain only README files at this base. Fixtures are deliberately excluded by the default exam scan. **There were zero possible cross-bank comparisons.** Neither scenario independence from future exam items nor absence of future matches is established. Repeat with the populated production bank before treating it as substantive clearance. Verifying convention disclosures in a PR was outside this review.

### Scoring and disposition

Issue 57 supplies the criteria without numerical weights. I used the following independent weighting. Technical accuracy drives the selection. I applied the same empty-bank limitation to both candidates without taking points from either.

| Criterion | Weight | A | B | Deciding evidence |
| --- | --- | --- | --- | --- |
| Technical accuracy and strength of inferences | 35 | 34 | 23 | A limits conclusions to observed events. B overstates collision resistance, file evidence and log attribution. |
| Framework, scope and terminology | 20 | 19 | 18 | Both cover all IDs and unit terms. B relies on an implicit range and has a few imprecise definitions. |
| Worked examples and practical transfer | 20 | 19 | 17 | A tests the actual policy after repair. B supplies runnable demonstrations and a broader policy matrix with a gap in enforcement. |
| Independent practice and feedback | 15 | 14 | 13 | A's prompts require joining evidence. B has more varied recall practice, with four qualifications. |
| Readability, length and presentation | 10 | 9 | 6 | A stays close to the requested topic lengths. B's extra tables help scanning but add substantial repetition. |
| **Total** | **100** | **95** | **77** | **A wins.** |

Retain A's evidence-based explanations and connected library case. Prioritize B's factor matrix and one runnable demonstration of hash consistency across filenames. Restrict further additions to material that improves a student's decision without substantially expanding reading time.
