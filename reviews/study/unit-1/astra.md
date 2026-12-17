# Independent Unit 1 judgment for issue #54

A is `7fc2b4f`. B is `cce04c0`. The common guide gate revision is `d5387af`.

## Independent answers recorded before opening either answer key

I extracted just the five ranges between the stated question and answer markers in each Git blob. There were 22 numbered questions in A and 26 in B. I used the certified Unit 1 index, scope boundaries and the relevant non-key scenario facts for A's dependent questions, including the timestamps, tunnel assumption, alert rule and flawed event summary. I wrote the following answers before looking at the keys. Numbers restart by topic.

### A · 1.1

1. Elicitation can be a friendly in-person request. The pet name might answer the recovery challenge and let someone pose as Mira.
2. Intimidation. Losing a place is the threatened outcome. Adding “Confirm within two minutes” supplies urgency too.
3. Report possible credential capture. The lookalike could receive the typed password even without any software installation.
4. Another person could use the still-valid code first, completing a sign-in in the friend's name.

### A · 1.2

1. Remove none. Server times still show four failures in 21 seconds, outside the usual hours, from an unfamiliar device.
2. The service accepted a tablet sign-in at that time. Ask whether Mira recognizes and authorized that session. The table alone cannot identify the operator.
3. Uniqueness is missing. Give the accounts different, independently generated long random passwords so that the leaked value doesn't work at the other service.
4. Classify the evidence by factor. Password and nickname are both knowledge. Require another factor such as possession of a registered authenticator.

### A · 1.3

1. Reworking tools as defenses evolve points to high skill. Wanting payback indicates revenge.
2. Walking and recording wireless announcements is war driving. Deliberate disruption by radio interference is jamming, a denial of service attack.
3. Evil twin. The operator could record encrypted traffic and see some connection details, but could not read the properly protected HTTPS payload without keys.
4. Check whether the DNS request is separately protected. HTTPS alone leaves a plain lookup observable. The illustrated full tunnel hides it from local observers and the ISP until the VPN exit. The VPN operator can see an unencrypted lookup there.

### A · 1.4

1. Anyone could collect the public title, and a synthetic voice can mimic the organizer. Call through a previously trusted number, use an agreed secret if available, and independently verify permission to disclose the list.
2. Require an independent additional factor such as approval on a registered device. Repeating a voice test leaves the same weakness.
3. The accurate quotation can disclose confidential information even though true. The other incident propagates deliberately planted false information through training.
4. Ask for an empty sign-up template with fictitious placeholders. Deleting a visible chat doesn't establish that retained inputs or training copies are gone.
5. Searching for weaknesses gives no evidence that the tool created harmful software or adapted existing software to cause harm.

### A · 1.5

1. A knowledgeable security technician vets the connection settings. An experienced detection engineer checks the alert rule. Both reviews precede deployment.
2. A knowledgeable programmer should review and test the proposed code before use. Authorized listeners should get the recording and unauthorized listeners should be denied.
3. No. At 09:00:34 the first failure is 33 seconds old. Only three failures remain within 30 seconds, below the four required.
4. Look for a successful enforcement action in the response record and verify the resulting access state. A message by itself establishes only an alert.
5. Check summaries against original records. Here the assistant attributed the later desk success to the tablet, wrongly strengthening the takeover hypothesis.

### B · 1.1

1. (a) Urgency is the clearest cue because of the one-hour cutoff, though loss of the offer is also a consequence. (b) Intimidation by threatened disclosure. (c) Neither.
2. A deadline pushes someone to hurry and skip checks on the sender, requested action and destination.
3. Elicitation of private details. They could help someone impersonate the respondent or answer recovery questions.
4. A valid code could complete the caller's pending attempt to log in as Mira.
5. Malware installation, extraction of stored browser data and capture of credentials entered on a fake page are possible harms.

### B · 1.2

1. A burst of failures, an unfamiliar tablet and a potentially unusual hour, assuming that time is atypical for the owner. Failures alone do not show successful unauthorized access.
2. A recognizable word, two digits and a final symbol match a common recipe. Predictable choices narrow the likely guesses.
3. Personal names and significant dates make a tailored password dictionary more likely to contain a weak choice. An automated online guessing attempt could test such candidates.
4. Uniqueness. Exposure at one service can put every account using that secret at risk.
5. The additional factor is still required. Tricking a user into relaying a valid code or approving a request could defeat that protection in a susceptible implementation.

### B · 1.3

1. Low skill under the unit's convention, assuming use of the ready-made toolkit as supplied against known weaknesses. Selling access suggests greed.
2. Jamming fits and falls under denial of service. A widespread outage by itself cannot establish deliberate interference.
3. War driving. Beacons identify the kind of wireless network and where signals extend beyond the building. Walking qualifies.
4. An ordinary unencrypted DNS lookup may disclose a domain even when HTTPS protects the page.
5. Assuming traffic goes through the VPN, local observers and the internet provider lose visibility into its contents. The VPN provider can see what emerges from the tunnel, including plaintext, while HTTPS content retains its own encryption.

### B · 1.4

1. Voice impersonation with a synthetic clone could fool the helpline. Require MFA with an independent factor for resets too.
2. Generative tools can produce fluent and polished phishing in many languages. Check sender and request independently even when spelling is perfect.
3. The service may reuse inputs in training. Sensitive material could later surface in other outputs, violating the classmate's privacy.
4. Confirm directly with the school using a dated, current official exam schedule or an authorized staff announcement authored independently of AI.
5. Generating malware and searching large applications for vulnerabilities are two distinct potential abuses.
6. A false statement placed on a page later used for training could be learned and repeated. Inclusion and repetition are conditional.

### B · 1.5

1. A knowledgeable security technician should review the proposed access configuration before it changes.
2. No. A knowledgeable programmer must inspect the proposed code and test the behavior before application. Using the app is insufficient qualification.
3. Millions of routine events can overwhelm available time and attention, burying the few that need investigation.
4. Disconnecting the machine changes its state and counts as corrective action. The system could instead be configured to alert security staff for review.
5. Automated triage can identify a suspicious transfer early enough for a team or a configured response to interrupt it before more confidential data leaves the network.

---

## Decision after reading both guides

**Select A, 95/100. Return B, 64/100, for revision.** A makes students decide what a record supports, then gives them new evidence to reconsider. Its strongest exercise makes the student catch a plausible error in an AI summary using the original login table. A clears the applicable checks on the common base. B has a helpful overview, more diagrams and some strong examples. Its coverage and registry checks fail, and its worked examples sometimes teach conclusions the observations cannot establish. Those issues would matter even if the tags were fixed.

The pre-key section above occupies the first 7,668 bytes. Its SHA-256 was `8d087a2f1c3ed8ec7cacdf3336c3bf7df13c839f471b4e8210d68c1697e471da` before opening the keys. All line numbers below refer to the submitted Markdown in the named candidate. The comparison uses issue #54 and the certified framework and scope boundaries. I made no changes to the checkout or GitHub.

### Comparison with all 48 keyed answers

The table records agreement on the intended answer and identifies qualifications that a student should get credit for. Related problems in the teaching examples are assessed separately.

| Topic | A | B |
|---|---|---|
| 1.1 | Q1–4 agree with lines 136–146, including the distinction between one use and who uses the code first. | Q1–5 match the intended ideas at 231–242. Q1a works best as a question about the dominant cue. The course defines intimidation by a threatened consequence, so requiring a punishment is too narrow. Q4 should say access is possible if this is the missing step in a live sign-in. |
| 1.2 | Q1–4 agree at 289–300. The clock source, successful authentication, uniqueness and factor type each get a separate explanation. | Q1–5 agree in substance at 456–467. Q1 correctly conditions the time clue on the owner. In Q2 the predictable recipe reduces likely candidates, but the scenario supplies no basis for assuming every combination can be tried quickly against the live site. |
| 1.3 | Q1–4 agree at 450–462, including walking, capture of ciphertext and the route taken by the unencrypted lookup. | Q1–4 give the intended labels at 689–695. Q1 assumes reliance on an unmodified toolkit, Q2 asks what fits rather than what is proven, and Q4 assumes plain DNS. Q5 at 696–697 gets the observers right but answers a question about *contents* with a statement about seeing *traffic*. The VPN operator still cannot read the protected HTTPS content. The SVG makes the distinction better than the key. |
| 1.4 | Q1–5 agree at 619–634. Especially good evidence tests in Q1 and Q5. | Q1–6 agree in substance at 949–961. For Q4, ask for a current, durable, authoritative record. A teacher can point to it. For Q6, distinguish possible repetition from guaranteed output. |
| 1.5 | Q1–5 agree at 807–823. The Q3 window starts at 09:00:04, leaving three failures. Q4 requires evidence the restriction took effect. | Q1–5 agree at 1153–1162. In Q1 either an access setting or a firewall rule suffices to identify the reviewer. The prompt does not establish that both change. |

All 22 of A's answers are defensible as written. I found the intended concepts in all 26 of B's answers, with the most consequential gap in 1.3 Q5. I would accept an answer that explicitly preserves independent HTTPS protection.

### Technical review by topic

| Topic | A | B |
|---|---|---|
| 1.1 | **Sound.** Lines 42–87 separate the requested action from the two pressure cues and explain fear and haste. Lines 95–114 distinguish private facts, a still-usable code, software and credential capture. One small ambiguity at 100–103 links the sender's two-minute deadline to the code's useful lifetime. The service determines expiry. | **Correct the example.** Lines 69–79 teach three action types. Lines 178–185 claim all three occur, but the requests are a link and two instances of elicitation. No one asks Mira to open a file. At 187–189 the only displayed text claims a code was sent. Show an independently received code and treat a pending login as a possibility. Keep the pressure table and trusted callback. |
| 1.2 | **Sound.** The 16-second correction, four failures over 21 seconds and later desktop success all reconcile at 180–232. The old-password retry is a credible alternative. The text distinguishes a granted session from unauthorized access, covers guesses and reuse, and teaches independent factors at 234–272. | **Revise the evidence trace.** Lines 306–317 teach the right standard. The baseline at 322–324 does not justify dismissing Friday 07:55 as routine at 346. The Friday afternoon attempt is outside the specified volunteer days too. A reused address and accepted password at 347–357 raise serious suspicion but do not identify an actor, establish a gaming-site leak, or rule out other access. The row establishes an incomplete sign-in. Ask Mira to check that attempt and review other sessions. Replace the guarantees about random passwords and guessing lists at 399, 420 and 495 with probability language. At 497–498 require distinct factor types, as B later does at 994. |
| 1.3 | **Sound.** Lines 332–350 separate reliance on purchased tools from demonstrated adaptation and name six unranked motives. Lines 361–374 correctly classify jamming and walking surveys, and distinguish capture from reading. Lines 383–431 test an exact SSID, preserve the risk of a perfect copy, and condition the privacy decision on exposed data, full tunneling and plain DNS. | **Good coverage with caveats.** Lines 515–559 and 586–596 separate skills, motives and wireless effects. The course definition of a zero day does not require actual use, despite 521–523 and 707. The look-alike exercise at 631–655 is useful, but a mismatch alone gives no probability of malice and an exact match only makes a candidate. State the example assumes no link encryption and plain DNS. Preserve the sensitivity judgment at 613–615 and clarify the VPN key. |
| 1.4 | **Sound.** Six distinct AI uses and four defenses appear at 507–599. The comparison at 539–544 requires evidence before attributing a false claim to tampering with training. The aunt's identity and the fee are checked independently. At 519–524 a sentence about previously conspicuous wording becoming easier to remove would make the historical change clearer. | **Mostly sound.** The six uses, four responses and prompt-sorting table at 752–917 teach the intended distinctions. The family agreement at 867–870 should explicitly be private to Mira and her grandfather, matching 929–930 and 991. At 822–823 explain that protection depends on the secret staying private. At 789–790 avoid a guarantee of exhaustive public-web coverage within minutes. |
| 1.5 | **Strongest topic.** Lines 678–700 assign the correct three reviewers before use. The 28,800-event calculation, rule trace and out-of-window test at 704–754 are correct. The assistant's misleading summary is marked as a draft and corrected at 756–765. A warning and a verified access change are clearly different at 769–786. | **Keep the printer exception and reviewer table.** Lines 1020–1075 show why each role matters. The code example should say who can read or decrypt the stored numbers after the fix. Lines 1079–1085 collapse events into recorded logs and assume labeled training, neither a universal requirement. The 24-hour block has indeed expired by Friday 16:51. Lines 1106–1121 and 1196–1209 go beyond the evidence in confirming the actor, absence of damage and one adversary across all incidents. State any extra facts as scenario assumptions or retain uncertainty. At 1184–1185 distinguish actual harm or intent from confidence in a model's label. |

### Verification and coverage

I used separate selective Git archives with each candidate's exact guide and SVGs, plus the same `d5387af` tools, registry, schemas, locked Python environment and certified framework. Both candidate snapshots predate the populated study namespace. Results below describe their guide content on the requested common base. I used CPython 3.12.13 with `uv sync --offline --locked`. Both archives passed all 169 tests in the study and guide-scenario suites. The test suites exercise the tools. Candidate results come from running the commands on each guide.

| Topic | Required LO / EK | A mapped LO / EK | B mapped LO / EK | Terms in both lists, per topic | Checks A / B | Approx. words A / B |
|---|---|---|---|---|---|---|
| 1.1 | 3 / 8 | 3 / 8 | 0 / 0 | 19 | 4 / 5 | 1,263 / 2,178 |
| 1.2 | 3 / 7 | 3 / 7 | 0 / 0 | 19 | 4 / 5 | 1,422 / 2,192 |
| 1.3 | 3 / 8 | 3 / 8 | 0 / 0 | 31 | 4 / 5 | 1,520 / 2,284 |
| 1.4 | 2 / 10 | 2 / 10 | 0 / 0 | 33 | 5 / 6 | 1,633 / 2,359 |
| 1.5 | 2 / 7 | 2 / 7 | 0 / 0 | 23 | 5 / 5 | 1,566 / 1,856 |
| Unit | 13 / 40 | 13 / 40 | 0 / 0 | 125 topic entries, 120 distinct | 22 / 26 | 7,404 / 10,869 |

I matched all 129 framework term occurrences, allowing repeated terms to share a definition in a topic. Both guides include all 125 topic entries as individually emphasized terms with definitions. Word estimates include exercises, answers, tables and glossary text, excluding coverage tags, image markup, link targets and non-topic sections. The target allows longer large topics. B runs long even in the first two topics.

| Issue #54 criterion | A | B |
|---|---|---|
| Study lint and full unit mapping | Pass. All teaching subsections carry valid LO and EK tags. | Fail. 223 unknown-ID diagnostics for 53 distinct bare IDs. All intended IDs appear under the correct topics if prefixes are ignored. The coverage command exits successfully but its report shows all 53 uncovered. A separate Unit 1-only run with `--require-full` passes A and fails B. |
| Run examples and hands-on work | Pass. One runnable local print comparison with matched output, plus pressure, login and alert traces. | Pass. Zero runnable blocks. Worked tables meet the alternative in scope. |
| Safety and study registry | Both pass. | Safety passes. Registry fails seven times across three unregistered values. The domain `pinecross-card.test` is flagged at 159, 181, 210 and 886. The table starting at 326 contains `203.0.113.77` and `203.0.113.91`, and the table at 1104 repeats the first address. |
| Worked examples, three or more answered checks and corrected confusions | Pass for all five topics. | Pass structurally for all five topics, with the corrections above. |
| Glossaries and original local figures | All entries present. One local SVG with title, description and alt text. | All entries present. Four local SVGs with titles, descriptions and alt text. Revise the definitions identified above. |
| Classification and common-usage notes | Content passes. Include the callouts below in the PR. | Core classification labels are present. Fix the three-act mismatch and conflicting definitions. Include the callouts below if selected. |
| Cross-bank check at 0.5 and exam scenario reuse | No hits, zero applicable exam pairs. | No hits, zero applicable exam pairs. |
| Suspicion versus proof | Pass at 199–232 and 756–765. | The distinction appears at 313–317 and 344–347, but later claims exceed the evidence. Partial. |
| Independent pre-key answers and technical read | 22 answers and five topic reads complete. | 26 answers and five topic reads complete. |

**Duplicate evidence is limited.** The production exam directories at all three revisions contain only README files. The duplicate tool normally reads YAML banks. I supplied the extracted prompts as temporary drill parts with no keys or synthetic options, confirmed all 22 and 26 loaded with nonempty bodies, and ran `apcy dupes --cross-bank` with both thresholds at 0.5. Both runs had zero findings. A separate positive control for each candidate detected an exact copy at 1.000 and correctly exited 1. No production exam content existed to assess reuse against. Repeat with a populated bank and check scenario decisions separately. Test fixtures are excluded. The SVG check covers local structure and content, with no outside provenance comparison. I did not inspect a PR or other reviews.

### PR callouts and fixes

For **A**, list the two Unit 1 pressure tactics and their possible overlap (50–52, 62–70), a live login versus proof of unauthorized access (215–232), distinct kinds of authentication evidence (268–272, 298–300), the two skill groups, zero-day terminology and unranked motives (332–344, 468–470), jamming as denial of service and walking as war driving (361–368), capture versus decryption and exact-name limits (370–374, 396–400), a sensitivity-based decision on open Wi-Fi and VPN visibility (411–431), person-to-person verification versus account MFA and conditional reuse of prompts (556–599), and the three named pre-use reviewers plus alerts versus interventions (678–700, 769–780). I would clarify the code-expiry wording and add one sentence about why polished phishing is easier today. A short explanation of coverage tags would also help first-time readers.

For **B**, first supply `LO-` and `EK-` prefixes in all tags and update the six navigation fragments at 40–45. Use registered study artifacts or obtain appropriate new study allocations. Preserve the distinction between an outside source and the library network. Then correct the request count, sign-in evidence, VPN answer and model terminology before shortening repeated summaries. B's explicit framework notes are at 101–106, 296–298, 506–508, 544–547, 593–596, 613–615, 626–627, 914–917 and 1042–1045. They cover the pressure labels, live guessing, separate skill and motive classification, jamming, wireless judgment, VPN visibility, prompt reuse and named review roles. Also flag the walking and capture distinctions at 568–584 and 659–671.

### Scores and disposition

Issue #54 gives acceptance criteria without numerical weights. I used the same 100-point rubric for both. A missing production bank or unseen PR cost neither guide points.

| Dimension | Maximum | A | B |
|---|---|---|---|
| Technical accuracy, classification and use of evidence | 35 | 33 | 22 |
| Teaching from scratch and worked examples | 25 | 24 | 21 |
| Quality of checks and feedback | 15 | 15 | 12 |
| Required format, mapping, glossary and scenario gates | 20 | 20 | 6 |
| Readability, navigation and length | 5 | 3 | 3 |
| **Total** | **100** | **95** | **64** |

**A wins.** Its feedback identifies the mistaken inference a learner might make and gives them a way to check it. B's navigable structure and illustrations are strengths, but neither compensates for failed acceptance checks or for reasoning that treats a plausible story as established fact.
