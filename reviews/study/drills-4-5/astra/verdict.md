# Issue 63 · independent clean-room verdict

**Select A (86/100) as the base. B scores 67/100. Both submissions need changes before acceptance.** A has one blocking calibration conflict, concise feedback and a good mix of exhibits. A single tested port from B clears A’s generator blocker with the original letter distribution intact. B has two blocking conflicts, more unsupported inferences and several computations left outside the verifier.

| Criterion | Weight | A · f62c30b | B · b992706 |
|---|---:|---:|---:|
| Technical accuracy, unique support for the key | 30 | 29 | 22 |
| Teaching value, distractors and option evidence | 25 | 23 | 18 |
| Coverage, demand and fit to short practice | 15 | 14 | 12 |
| Originality and separation from calibration and plans | 15 | 12 | 10 |
| Automation, verification and deliverables | 15 | 8 | 5 |
| **Total** | **100** | **86** | **67** |

The weights are my review rubric. A high content score cannot waive a gate. The scores apply to the submitted records, before any port.

## Blind record and scope

I read issue #63 using the GitHub CLI. Before inspecting any author fields, files or gate output, I streamed the two drill trees through git archive and retained only id, stimulus, stem and options. Both exports held 40 distinct items. I solved each one, recorded reasons, checked the ID sequence and hashed [the standalone blind verdict](/tmp/apcy63-review-drCuia8f/blind-verdict.md) before opening keys. Its SHA-256 is `9615658c9508fef6113b928ec39f93960b225be49069b7f11c56b527af77c4cf`. The [manifest](/tmp/apcy63-review-drCuia8f/blind.sha256) also covers both exports. All three hashes verified again at completion. The appendix reproduces the blind record.

All 80 printed records matched the exports exactly. A and B each agreed with my first-choice answers **40/40**. This measures intended-key recovery. The caveats below concern how well the printed facts rule out competing interpretations. I reviewed all 320 option explanations and 80 student explanations.

I used the repository’s clean framework, scope boundaries, calibration, five plans, registry and Python tooling. Each run had its own locked, offline Python 3.12 environment and a clean-room subset of baseline d7b74288183e9f3d6738a84c015e64f2ab9c8d10 from git archive. I overlaid only the ten topic directories from f62c30baf149f459d770aa7605bde9b6e49f4231 or b992706990fc6d7bfd0fc5aefac25802c8ea14a8. I used fixture exams through the tooling for package isolation. I made no checkout, branch or GitHub edits. I did not run unrelated suites requiring other materials or a hosted workflow. There is no CI link from this local review.

## Results on the submitted records

| Test | A | B |
|---|---|---|
| Source items, topics, three demand labels present in each | 40, 10, yes | 40, 10, yes |
| Recognition / application / reasoning | 10 / 16 / 14 | 10 / 20 / 10 |
| Per-letter counts in Unit 4, then Unit 5 | 4 each, 6 each | 4 each, 6 each |
| Primary objectives | 34/35, missing 5.6.A | 34/35, missing 5.6.B |
| Ruff, validation, registry, safety, style | Pass, no drill warnings | Pass, 3 drill style warnings |
| apcy verify study/drills | 6 computed, 34 conceptual | 6 computed, 34 conceptual |
| apcy dupes | Pass, 40 drills × 0 production exam units | Pass, 40 drills × 0 production exam units |
| Fixture compile and isolation with package present | Pass | Pass |
| Same-LO drill vs plan pairs, including FRQ parts | 242, maximum 1/4 fields | 241, maximum 2/4 fields |
| apcy study drills and apcy study drills --check | **Both exit 1** on Q03 | **Both exit 1** on Q21 and Q05 |
| Generated sheets in submitted topics | 0 of 20 | 0 of 20 |
| Scoped pytest | 1,373 passed | 1,373 passed |

I included the topic drill, duplicate, content context, content lint and all verify test modules. An initial archive omitted two tooling documentation dependencies. After adding the baseline’s CI documentation, duplicate workflow and verification guide, the entire scoped suite passed in each archive. The style warnings in B concern option length at 4.2 q02, 5.1 q02 and 5.3 q04. The three fixture warnings on both runs are unrelated.

**Cross-bank limitation.** The production exam directories on the requested baseline have no drafted exam records. The successful duplicate run cannot establish the 0.50 requirement against future exams. Repeat it and package isolation when actual exam data lands. The five-plan check is substantive. No recorded drill fingerprint matched three parts on the same objective. A had 89 one-part and 153 zero-part pairs. B had 40 two-part, 104 one-part and 97 zero-part pairs. Neither set had any internal same-LO three-part match. All 780 within-set pairs were also scored directly with the repository normalizer and five-word shingles. The maxima were 0.125 for A (5.3 q03 / 5.4 q01) and 0.0213 for B (4.1 q03 / 5.1 q03).

## Blocking conflicts and tested ports

The exclusion compares task shape plus either the same objective or a normalized concept. Changing just the exhibit, direction or concept spelling cannot cure a same-objective repeat.

| Candidate and item | Exact blocker | Substantive fix |
|---|---|---|
| A 5.2 q04 | Q03, 5.2.C + choose | Port B 5.2 q03. Explain a refused write under mandatory access control. The student distinguishes the star property from the read rule. |
| B 4.2 q01 | Q21, 4.2.C + classify | Replace single-card classification with A’s table asking which proposal repeats one factor type. |
| B 4.2 q02 | Q05, 4.2.A + infer | Replace the digest-length inference with A’s explanation of verifying a submitted password against a stored digest. |

**A port tested.** In a third temporary tree I placed B 5.2 q03 at A 5.2 q04, changed the ID and number, exchanged choices A and D with their evidence, set the key to A and moved the runner-up to D. The port preserves the original reasoning slot and balance. Validation, verification (6 computed), registry, safety, style, duplicate detection, generation of 20 sheets and byte checking all passed. [Tested item](/tmp/apcy63-review-drCuia8f/A-port/study/drills/unit-5/topic-5.2/items/q04.yaml) · [gate log](/tmp/apcy63-review-drCuia8f/A-port.log). For a shorter final edit, remove the duplicated model definition from the explanation after retaining the refusal rationale.

**B port tested.** In a fourth temporary tree I used A 4.2 q01 then q02 in B’s first two positions, keeping recognition followed by application and both target objectives. The same gates passed, with 5 computed items, 35 conceptual and 20 checked sheets. Unit 4 remains in tolerance at A/B/C/D = 4/4/5/3. [Gate log](/tmp/apcy63-review-drCuia8f/B-port.log). This combination does not resolve the other B findings. I did not rerun pytest on the two illustrative ports.

**Other useful material.** Borrow B 5.6 q03’s use of time, device and account evidence for a later decoy exercise. Retain A 5.6 q03’s budget-based monitoring choice. A straight substitution there removes A’s only 5.6.B. B 4.4 q02’s contrast between concentrated failures and a burst across accounts is valuable if phrased as a hypothesis for follow-up. A 4.4 q04 has the better wording about uncertainty. Do not add fifth items.

## A · content and corrections

- The 26 items with exhibits get students to interpret evidence efficiently. The printed stem plus options average about 52 words and student feedback including all four reasons about 82. Particularly effective are 4.1 q04, which holds likelihood high while changing impact, 4.3 q02, which separates detection from quarantine, 5.3 q04, which tests an AI recommendation against a trial, and 5.5 q04, which demonstrates why a valid-looking conversion can change a buyer’s intent. The firewall and authentication explanations trace individual rows correctly.
- In 4.4 q03, choice D’s evidence should say the current detector missed **one of two threats**. The aggregate count cannot identify which one. This comparison of observed checkout cost and detections is adjacent to Q13’s signature-detection comparison and plan 1 slot 12 on scanning delay. It is not a literal gate hit. Keep the focus on measured service delay. To add separation, give a checkout time budget and ask which trial breached it while meeting a stated detection goal.
- In 4.2 q01, the item contains no configuration exhibit. Use scenario-fact for the evidence or print the stored salt and settings policy in the setup. In 5.4 q02, describe the generated **private-key file containing the public components** in the explanation, so learners will not expect two files. In 5.3 q01, state that necessary file-format parameters are available, or ask at the level of one AES block. The intended conceptual key is sound.
- In 5.6 q01, explicitly state that each opening triggers the alert and routine work never opens the decoy. Ask which theft could escape it. The explanation should connect unusual access to the alert (5.6.A.2) and the untouched-file blind spot (5.6.C.3). The current topic already teaches elements of 5.6.A indirectly. Strengthen 5.6 q02 by fixing an unchanged baseline and explaining why a mismatch warrants investigation (5.6.A.3 / 5.6.D.3). With five objectives, four records and one primary LO field, leave an explicit secondary objective in the review note after the demand label. Do not put foreign EKs into the primary LO list.
- 4.4 q02 gives concrete monitor sizes and capacities that determine a unique feasible allocation. It is the clearest candidate for an additional printed-table check. A short alternative is to make feasibility qualitative and ask students to justify competing monitoring needs. Leave 5.6 q04 as contextual log interpretation. Both events 1 and 3 mention script tags, so a simple substring hook would discard the lesson.

## B · content and corrections

- B’s best evidence is the contrast between read and write rules in 5.2 q03, the distinct mistakes in 5.2 q02, and the correlated indicators in 5.6 q03. The set uses 15 displayed exhibits. Its average stem plus options is about 73 words, with about 139 words of feedback. The extra length often repeats what the learner just read. In 4.1 q04 the alternatives about turning a trojan into a worm and controlling sign-in or updates are too implausible. Use plausible confusions between identifying, quarantining and patching. The two 4.1 study-hall items share a scenario ID. Give q04 its own distinct ID.
- **Scope and evidence.** At 4.3 q02 supply which displayed sources belong to each address range, as required by scope, or substitute literal hosts. Preserve the first-match trap. At 4.3 q03 specify a signature-only scanner with no matching local pattern. The database date alone cannot establish that no other pattern matches. At 4.4 q02 ask which account merits investigation for possible guessing. A success after failures also fits ordinary user error.
- **Risk and access.** At 4.1 q03 give explicit exposure or likelihood for the critical flaw. At 5.1 q03 comparing a key with unspecified other systems cannot establish weakness. State that a review found the key below the approved minimum for that algorithm, describe access and likelihood, and distinguish limited exposure from severe consequences. Remove the implication that a lack of reported attacks establishes odds. At 5.1 q04 restrict the consequence to changing customer orders. Edit permission alone does not establish deletion rights.
- **Precision.** At 5.2 q01 ask which record contains health or treatment information under the course categories. The campus scenario does not supply the institutional facts needed to assert a legal coverage determination. This is a question-design observation based on the clean framework only. At 5.3 q02 use a password prompt like A’s example. At 5.4 q04 name a tiny practice file suitable for a single public-key operation. The size of the CSV is unspecified.
- **Computations.** At 5.3 q04 describe the length as the exponent n in 2^n. At 5.4 q02 C agrees with 5.4.B.2. Explicitly state distinct guesses and the course half-space approximation before calling the full space a worst case. Independent trials allowing repetition have a different expectation. Both items declare calculate and verification none. Add printed-field hooks or replace the calculations. The existing keys.keyspace-size accepts one printed bit length and possible key counts. It cannot check an inverse length or an average. A direct 5.4.B calculation with a forward scenario also risks plan 1 slot 55, so check any rewrite against that slot. B 4.2 q04’s exact character policy and 5.1 q02’s path normalization are likewise deterministic and lack hooks.
- **Unsupported conclusions.** In 5.5 q02 evidence C and 5.5 q03, punctuation surviving a filter does not establish that the input is interpreted as a query instruction. Specify an unsafe query-building assumption or ask which protection is still unverified. A maximum input length alone says nothing about allocated storage. In 5.6 q02, label the matching digests as strong evidence of equal contents. A digest cannot prove who copied which file, or that a rename occurred. Replace the identical reasons for A, B and C with a pair-specific mismatch.
- **5.6.B needs instruction.** Give 5.6 q01 a budget and a classified collection plus an immediate-alert requirement, then explain both the choice under cost constraints and when it can fire. Alternatively adapt A’s monitoring-plan item and fold the timing contrast into B’s decoy-log exercise, while preserving a genuine recognition question.

## Originality and verification details

B has some close conceptual neighbors even where the strings differ. B 4.1 q02 shares classify and forward with plan 1 slot 44 and also tests identifying an embedded controller. B 4.1 q03 shares scenario-fact and consequence with plan 5 slot 17 on sensitive endpoint risk. B 4.3 q02 shares table-row and forward with plan 3 slot 39 on host precedence. Change the decisive evidence or task, for example classify a portable device instead of the embedded controller, vary service interruption instead of data sensitivity, and use an outbound restriction with printed source facts. B 4.4 q04 is also close to Q13 in substance. A 4.4 q03’s quantitative pilot supplies a more distinct exercise. These are editorial cautions separate from the three exact avoid failures.

I checked consecutive lowercase alphanumeric words in student-facing material against the approved framework paraphrases. A had no 11-word run. B’s feedback had six runs of 11–16 words at 4.4 q01–02, 5.1 q01, 5.2 q01 and q04, and 5.5 q03. Rewrite those passages around the case evidence. This small local comparison says nothing about overlap with outside material.

The native verifier checked the packet rule, failure counts, permission change, digest match and recipient key in each set, plus A’s symmetric key or B’s digest width. I also ran [supplemental checks](/tmp/apcy63-review-drCuia8f/supplement.py) on 14 printed problems, including the memory allocation, version rows, command roles, path, character policy, course arithmetic and detection data. All computed results agreed with the keys. These checks include item-specific assertions and do not substitute for registered hooks. I executed no commands copied from candidate content.

[Plan and coverage output](/tmp/apcy63-review-drCuia8f/plans.log) · [Similarity scores](/tmp/apcy63-review-drCuia8f/originality.log) · [Additional checks](/tmp/apcy63-review-drCuia8f/supplement.log) · [A pytest](/tmp/apcy63-review-drCuia8f/A.tests-final.log) · [B pytest](/tmp/apcy63-review-drCuia8f/B.tests-final.log) · [A generation](/tmp/apcy63-review-drCuia8f/A.generate.log) · [A check](/tmp/apcy63-review-drCuia8f/A.check.log) · [B generation](/tmp/apcy63-review-drCuia8f/B.generate.log) · [B check](/tmp/apcy63-review-drCuia8f/B.check.log)

---

# Issue 63 independent blind solutions

Only ID, stimulus, stem and options were available in the question exports. Each short ID below expands to drill-{unit}-{topic}-q{two-digit number}. Letters are the best available choices. I recorded qualifications where the wording warrants care.

## A f62c30baf149f459d770aa7605bde9b6e49f4231

| ID | Choice | Why |
|---|---|---|
| 4.1.01 | B | A keylogger records keystrokes in order. |
| 4.1.02 | D | The built-in roller controller is part of a larger machine. |
| 4.1.03 | B | Insertion triggered execution offline without the attendant opening anything. |
| 4.1.04 | A | With likelihood already high, ruin of the collection greatly increases impact. |
| 4.2.01 | C | Recompute with the same hash parameters including salt, then compare. |
| 4.2.02 | B | Both password and answer are knowledge checks. |
| 4.2.03 | D | Six past hashes are needed to check the full prohibited history. |
| 4.2.04 | C | Reuse exposes booking. The missing card blocks archive access. |
| 4.3.01 | A | A password manager specifically protects credentials. |
| 4.3.02 | C | The file stayed constant while the signature database changed before the hit. |
| 4.3.03 | A | Only record 1 shows the corrected version installed and in use. |
| 4.3.04 | D | TCP 443 from .32 reaches allow 2. A, B, C hit denies 1, 4, 3. |
| 4.4.01 | D | A program in a suspicious folder is a file artifact. |
| 4.4.02 | B | Both methods fit in 600 MB. Only signatures fit in 120 MB. |
| 4.4.03 | C | Hits increase from one to two while checkout time rises from 1 to 4 seconds. |
| 4.4.04 | A | aflint has three failures on lines 2, 4, 6 versus two, one and zero. |
| 5.1.01 | C | Writing beyond the buffer can corrupt adjacent memory. |
| 5.1.02 | A | Guest may read the proof but has no listed write or administrative power. |
| 5.1.03 | D | Likely exposure of highly sensitive records is a high confidentiality risk. |
| 5.1.04 | B | An independent route to the same discussion favors persistence over a specific shared link. |
| 5.2.01 | B | Key storage is part of cryptographic key management. |
| 5.2.02 | D | Editing uses the data actively. The other phases are storage or transit. |
| 5.2.03 | A | Removing user and group write leaves read, read, none. |
| 5.2.04 | A | Roles map duties to permissions. A request-time hold rule can override edits independently. |
| 5.3.01 | D | At the AES primitive level, ciphertext and the matching key suffice. File modes may also need an IV or nonce. |
| 5.3.02 | C | Explicit encrypt mode, input index.txt and output lessons.bin. |
| 5.3.03 | B | Symmetric encryption uses the shared secret both ways. |
| 5.3.04 | C | AES blocks remain 16 bytes. 54 seconds fits within 60. |
| 5.4.01 | A | The intended recipient Kim controls the private decryption key. |
| 5.4.02 | B | genrsa creates new RSA key material of the requested size. The private key file contains the public components. |
| 5.4.03 | C | Only the longer RSA choice over shorter RSA is justified by a within-family bit comparison. |
| 5.4.04 | D | The copied private key still matches only the first message’s encryption key. |
| 5.5.01 | B | Public access is already off without user intervention. |
| 5.5.02 | A | Form 1 strips a space and proceeds. Form 2 saves nothing. |
| 5.5.03 | D | Leadership and patching are in place. Late disclosure cost customers mitigation time. |
| 5.5.04 | B | No single quantity is confirmed. Any conversion chooses a value for the buyer. |
| 5.6.01 | C | Access to real data can bypass a decoy entirely. |
| 5.6.02 | D | Only seats.csv repeats the full index.txt digest (03596f…2014a2). |
| 5.6.03 | C | Pay for immediate transfer logs on loans. Nightly comparison covers poster integrity. |
| 5.6.04 | A | Event 1 has script markup in Title, unlike the permitted Example field. Rejection still documents an attempt worth checking. |

## B b992706990fc6d7bfd0fc5aefac25802c8ea14a8

| ID | Choice | Why |
|---|---|---|
| 4.1.01 | A | Recording every keystroke identifies a keylogger. |
| 4.1.02 | C | A fixed-purpose board controlling a lift belongs to that machine. |
| 4.1.03 | C | Sensitive patron information raises impact alongside a known unpatched critical flaw. |
| 4.1.04 | D | Without the scanner, a known threat can miss local detection and isolation. |
| 4.2.01 | D | The issued card is something one possesses. |
| 4.2.02 | B | Forty hex digits correspond to 160 bits, the SHA-1 width among the full digests listed. |
| 4.2.03 | A | A word list is likely to contain the ordinary word and unlikely to contain the random string. |
| 4.2.04 | C | C passes length and all four character classes. A is short, B lacks capitals, D lacks lowercase. |
| 4.3.01 | B | The approved list and request procedure govern installing programs. |
| 4.3.02 | D | A and B hit the first deny. C falls through to 5. D matches 3. |
| 4.3.03 | A | The local database predates the new signature. Assumes signature-only detection with no generic hit. |
| 4.3.04 | C | study-02 alone still has the pre-fix 5.1 reader. System patching addresses a different issue. |
| 4.4.01 | B | Matching the malware digest ties evidence directly to file contents. |
| 4.4.02 | A | Three failed sign-ins mention orenn, versus one each in the earlier burst. Counts alone cannot prove guessing. |
| 4.4.03 | D | Software cannot be added to the board. Reserve the paid tool for sensitive records and use free protection on the screen. |
| 4.4.04 | B | The transfer departs from baseline while the modified file no longer matches known signatures. |
| 5.1.01 | D | Stored script executes for later visitors. |
| 5.1.02 | A | Three parent steps remove covers, pinecross and www, leaving /srv. |
| 5.1.03 | B | Best intended tier for sensitive data with weak protection. Relative key lengths alone cannot establish weakness or likelihood. |
| 5.1.04 | C | Order editing exceeds stated needs and lets an attacker alter orders. Deletion is not explicitly granted. |
| 5.2.01 | C | Clinic treatment and billing are the medical category. The campus example leaves coverage assumptions unclear. |
| 5.2.02 | A | Group loses write, others remain read-only, owner stays read/write. |
| 5.2.03 | D | No write down prevents copying high-level information into the public file. |
| 5.2.04 | B | It defines encryption algorithm, key size and generation. |
| 5.3.01 | C | Keyspace is the collection of possible keys. |
| 5.3.02 | D | Only D matches encryption direction, 128-bit choice and both file roles. Avoid real passwords in arguments. |
| 5.3.03 | A | Bulk encryption by a single team favors a secret symmetric key kept apart from backups. |
| 5.3.04 | B | 65,536 is two to the sixteenth power for a full binary keyspace. |
| 5.4.01 | B | The recipient Asha uses her own private key to decrypt. |
| 5.4.02 | C | The course’s likely half-space approximation gives 524,288 distinct trials. Independent guesses with replacement would instead give D. |
| 5.4.03 | D | Strength cannot be compared across these families by dividing printed bit lengths. |
| 5.4.04 | A | Send only the public component and use public-key encryption. The file must be small enough for one RSA operation. |
| 5.5.01 | C | The initial configuration protects the device from first use. |
| 5.5.02 | D | Removing unwanted punctuation produces a valid number instead of rejecting the submission. |
| 5.5.03 | B | The likely target is SQL injection, assuming unchecked text concatenation. The stated use of a query does not establish unsafe construction. |
| 5.5.04 | A | The dated report provides timely disclosure and concrete remediation details. |
| 5.6.01 | B | A decoy can alert on opening, ahead of periodic reviews. |
| 5.6.02 | D | loans.csv and boats.txt share e14a12…7e66ef. Strong evidence of a match, not absolute proof. |
| 5.6.03 | C | The decoy, unusual hour and atypical device together justify investigation. |
| 5.6.04 | A | The database condition is on row 4. Row 3 looks like browser script markup. |
