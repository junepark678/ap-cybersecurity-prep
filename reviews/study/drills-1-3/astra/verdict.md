# Issue 62 · independent review of Units 1–3

**Choose A, dc7d376, as the revision base. A scores 86/100 and B, 99b0574, scores 75/100. Both require changes before acceptance.** Both keys agree with all 45 independent responses. A gives students more varied evidence to interpret and addresses more objectives through paired decisions. B has one easy-to-correct automatic exclusion, but several questions teach conclusions stronger than their evidence supports.

## Review record

I read [issue 62](https://github.com/junepark678/ap-cybersecurity-prep/issues/62). Before exposing any keys, author notes, option evidence, solution metadata or hooks, I streamed each candidate’s three unit directories through git archive and projected only id, stimulus, stem and options. I recorded all 90 answers and brief justifications in [the sealed independent solutions](/tmp/clean62judge.ciy4O4t2/blind-verdict.md). Its SHA-256 is `9ebd7c770d68c75646ad55804d9068a7beba127cd5d9c94958eb1e10dc5abf23`. [The manifest](/tmp/clean62judge.ciy4O4t2/sealed.sha256) also covers both blind exports. All three hashes rechecked successfully after comparison.

The [A comparison](/tmp/clean62judge.ciy4O4t2/A.comparison.md) and [B comparison](/tmp/clean62judge.ciy4O4t2/B.comparison.md) map every response to its source key, evidence count, objective, demand and hook. I read all 360 option notes and 90 explanations. One clarification to my sealed B 2.1 q04 note is important. The certified scope places IPS under **corrective**. B correctly uses that convention. My pre-key shorthand about preventing does not describe the course category. The selected patch, D, stands.

I chose the weights below to assess the stated warm-up purpose. Scores reflect the submitted records. Passing all gates remains a separate requirement.

| Criterion | A | B |
|---|---:|---:|
| Key, evidence and technical precision /30 | 28 | 24 |
| Teaching quality, demand and distractors /25 | 22 | 20 |
| Topic and objective coverage /20 | 19 | 16 |
| Originality and separation from planned work /15 | 13 | 10 |
| Gate and delivery readiness /10 | 4 | 5 |
| **Total /100** | **86** | **75** |

## Reproduction and gates

I used separate temporary git archives of the permitted tooling, tests, registries, schemas, fixtures, plans, scope, calibration, framework and drill tree at d7b7428. Each received only the respective candidate’s unit-1 through unit-3 topic directories. I used the locked Python 3.12 environment offline. No changes to either checkout, branch, or GitHub. These are targeted local runs. No unrestricted whole-repository suite or hosted content run is claimed.

| Check on original records | A | B |
|---|---|---|
| validate study/drills | 45 passed | 45 passed |
| verify study/drills | 5 scripted, 40 conceptual | 5 scripted, 40 conceptual |
| registry check, lint safety, lint style | Pass, no drill style warnings | Pass, three drill style warnings |
| blueprint check | 5 passed | 5 passed |
| compile fx-mini, drill isolation against exam tree and compiled package | Pass | Pass |
| dupes and dupes --cross-bank | Pass, 45 × 0 exam comparisons | Pass, 45 × 0 exam comparisons |
| study drills | Exit 1, Q10 and Q04 | Exit 1, Q01 |
| study drills --check | Exit 1, same two exclusions | Exit 1, same exclusion |
| Available topic sheets | 0 of 28 | 0 of 28 |
| pytest topic drills | 49 passed | 49 passed |
| pytest content context, lint and five verification test modules | 1,179 passed | 1,179 passed |

The total is **1,228 targeted tests passed per candidate**. Worksheet generation and checking both stop at plan validation before writing or comparing bytes. Neither submission includes sheets. After corrections, run generation, retain both files in all 14 topic directories, then run the byte check. Run the 0.50 cross-bank gate again when real exam records are present. Zero production units means no measured drill-to-exam text comparison yet. The fixture package exercises isolation only.

[Gate commands](/tmp/clean62judge.ciy4O4t2/gates.sh) · [A log](/tmp/clean62judge.ciy4O4t2/A.log) · [B log](/tmp/clean62judge.ciy4O4t2/B.log) · [Additional checks A](/tmp/clean62judge.ciy4O4t2/A.diagnostic) · [Additional checks B](/tmp/clean62judge.ciy4O4t2/B.diagnostic)

## Exact exclusions and actionable corrections

The generator excludes a matching task shape paired with either the same objective or a matching normalized concept or alias. A three-part match to a same-objective planned fingerprint is a separate failure. No such plan failure was found.

1. **A drill-1-1-q02, Q10.** Both use `infer` on 1.1.C. The incident tells students directly that saved addresses were sent, then asks them to restate the loss. Replace it with two short incident rows, one recording theft from saved autofill with no typing and one recording credentials submitted to a counterfeit form. Ask which pairing correctly describes both losses. A suitable fingerprint is `compare / stored-versus-submitted-data / table-row / forward`. Keep D by placing the correct pairing there. Rebuild all four evidence entries around the two observations.
2. **A drill-3-4-q02, Q04.** Both use `trace` on 3.4.B. Make the source ranges disjoint. Restrict rule 2 to 10.42.7.0 through 10.42.7.255 and remove the catchall fifth row. Give the observed denial and ask which test packet could account for it. Each offered packet now matches just one rule. Use `apply-rule / protocol-and-source-filter / table-row / inverse`, retaining the packet-denied hook and C. Focus the explanation on matching fields, with 3.4.B.3 as the key basis. Avoid simply changing the shape on the existing precedence exercise.
3. **B drill-2-3-q01, Q01.** `choose` plus the word `exposure` in `onlooker-screen-exposure` hits the Q01 alias across objectives 2.3.A and 3.1.C. This is a lexical false positive. The actual question concerns a privacy filter at an occupied workstation. Use the precise concept `workstation-privacy-filter`, preserving the task, evidence, direction and B. Add that the screen is in use to support the evidence against locking an unattended device.

I ran the proposed fingerprints through the base plan checker on transient in-memory copies. All three cleared the plans and exclusions. The revised A firewall inputs also returned C from the original hook. This diagnostic did not modify the records, generate revised sheets or certify revised prose.

## Coverage and originality

| Measure | A | B |
|---|---|---|
| Items by unit | 15 / 13 / 17 | 15 / 13 / 17 |
| Topics | 14, all three demands each | 14, all three demands each |
| Recognition / application / reasoning | 14 / 16 / 15 | 14 / 17 / 14 |
| Keys A,B,C,D in unit 1 | 4,4,3,4 | 3,4,4,4 |
| Keys A,B,C,D in unit 2 | 3,3,4,3 | 3,3,4,3 |
| Keys A,B,C,D in unit 3 | 4,4,5,4 | 5,4,4,4 |
| Total keys A,B,C,D | 11,11,12,11 | 11,11,12,11 |
| Distinct primary objectives, distinct EKs | 40/44, 67 | 40/44, 68 |
| Explicit stimuli | 33 | 21 |
| Easy / medium / hard, estimated total | 14 / 30 / 1, 40m40s | 14 / 18 / 13, 52m |
| Same-LO plan comparisons by 0 / 1 / 2 / ≥3 equal fields | 91 / 77 / 0 / 0 | 64 / 78 / 26 / 0 |
| Highest internal normalized five-gram Jaccard, 990 pairs each | 0.0263 | 0.1731 |

Both achieve the maximum possible distinct primary LO count within topic limits. Topic 2.1 has seven LOs and 3.5 has five. Each permits four items with a single primary LO. Require the secondary decisions to affect the key and document the crosswalk separately.

- **A** covers 2.1.C through the phase in 2.1 q02, 2.1.B through the insider in q03, 2.1.F through the physical and technical controls in q04, and 3.5.D through the relative cost needed to reject hybrid in 3.5 q04. These four are absent as primary tags. The last exercise could explicitly ask students to explain the cost constraint in their selected option.
- **B** lacks primary 2.1.B, D, G and 3.5.B. Its cost comparison touches risk estimation, but the losses are supplied. To extend real assessment, pair adversary class and phase in 2.1 q02, incorporate likelihood and impact into q03, make q04 require identifying the surviving layer and its type, and have 3.5 q03 interpret an AI threshold alongside the difference between alerting and intervention.

Across five plans, B 1.1 q01 is particularly close to exam 2 slot 14. Its message-body and forward fields match, and the concepts both concern eliciting information. Use a different requested act or an in-person reverse prompt. B 3.4 q02 and q04 almost reverse the same SSH and source-block rules. They are B’s closest internal pair. Avoid teaching the solution to one in the other and avoid approaching the Q04 rule-swap exercise. These are editorial concerns below the automatic thresholds. [A plan counts](/tmp/clean62judge.ciy4O4t2/A.scan) · [B plan counts](/tmp/clean62judge.ciy4O4t2/B.scan) · [B two-field pairs](/tmp/clean62judge.ciy4O4t2/B.near)

I separately compared each text field with the repository’s certified EK paraphrases, folding case and punctuation. No question field in either set shared eight consecutive words. In explanations and evidence, A had zero such items and B had 21, seven reaching 12 words. B 2.3 q02 shared 23 consecutive words with 2.3.B.4 and B 2.2 q01 shared 19 with 2.2.A.3. This is an editorial originality signal from clean internal prose only. Rewrite those explanations around what happened to the specific badge or visitor. [Overlap results](/tmp/clean62judge.ciy4O4t2/echo-results.txt)

## Independent teaching and accuracy judgments

### A

The strongest questions isolate the factor that matters. In 1.1 q03 the penalty and sender stay fixed while the deadline changes. In 1.5 q03 both investigations take five minutes, while the alert delays are 42 and one minute. In 2.3 q03 the explicit tie-break prevents two affordable high-risk choices from competing. In 2.4 q03 the video confirms what timing alone could only suggest. The 3.5 q03 score-and-truth comparison is strong preparation for judging AI output. The option explanations usually identify the decisive fact succinctly.

- 3.5 q02 uses `verdict=BLOCK` in the stem but prints `[UFW BLOCK]` in the rows. Use the literal `UFW BLOCK` for students. The existing hook still selects B with that change.
- 1.3 q02 checks the exposed lookup well but only indirectly assesses the protective habit named by 1.3.C. Ask for an action with its privacy effect, or adapt B’s VPN case.
- 3.3 q03 should hold the service, source and test conditions fixed or explicitly ask whether staff and displays can each initiate the same exchange. Different sources could receive different outcomes under a common source-based policy.
- 3.2 q02 checks the presented MAC address. Avoid implying that a listed address proves physical device identity. For q03 describe hiding the network name in announcements instead of disabling all beacon traffic. Reserve stronger claims for the protected payload.
- On the 40 conceptual records the built-in verifier calculates nothing. I separately checked the 1.5 timing, 2.3 budget and 3.5 threshold with a script. All agree with the answers. If these deterministic decisions remain in the set, supply appropriate automated checks or recast them as qualitative decisions where a standard hook is unavailable.

### B

The 1.1 q03 stolen-password scenario makes the already-known and missing factors clear. The 1.3 q03 lookalike case gives students a concrete reason to think beyond a familiar name. The 2.1 q03 proposal comparison makes upkeep a real decision, and 3.5 q03 locates the delay between detection and intervention. B often gives useful feedback on the most plausible wrong answer. Some hard labels overstate difficulty. In 2.3 q03, the only high risk costs just 150 against a 2,000 limit. It needs a genuine tradeoff to justify that label.

- **3.5 q04 has a verification gap.** The source ending .230 actually hits six distinct ports, while .245 repeats one. The logs cannot establish who approved a scan. The top-source hook counts rows only. I changed every destination port to 8080 in memory and the hook still verified C. Ask which source has the most blocked attempts and describe a possible scan in the explanation, or supply a no-approved-scans policy and a verifier that counts distinct ports per source and destination in the window.
- **3.3 q01** allows a plausible literal B because a public server with no firewall could still be separate from staff systems. Require a firewall-controlled public zone. **3.4 q04** relies on an implicit denial of unmatched TCP and UDP packets. State that default or print a final deny-all row. Explicit first-match instructions would also help in q02.
- **2.4 q02** asks which duration is consistent with following another person. A normal opening does not exclude that possibility. Ask which row exceeds the stated range and warrants video review. **1.5 q03** says the morning sample likely sees the event later although the sampling fraction is unknown. Say it could first be reviewed the following morning if sampled.
- **1.4 q03** establishes an exposure route but gives no evidence the model reproduced that particular phrase. Ask which action put the secret at risk. **2.1 q01** assumes the named acquaintance is close to Asha. Supply the relationship in the stem.
- **3.2 q02 and 3.3 q03** should distinguish address filtering from reliable device identity and explicitly specify isolated VLANs with forwarding restricted between them. **3.5 q02** should add that the critical segment requires both known-pattern matching and deviation detection if the key must uniquely defeat the stable-traffic alternative.
- The style gate warns on 1.3 q01, 1.5 q01 and 3.2 q01 for option-length spread. The shared fixture warnings are unrelated. Extra script checks confirmed the cost and upkeep comparison, affordable high-risk fix, door outlier and observed distinct-port pattern.

## Recommended ports into A

1. Adapt **B 1.3 q03** to A 1.3 q02, keeping the application demand and a full-tunnel VPN explicitly carrying all browsing traffic. Keep A’s separate capture-versus-decryption question. Use a different setting from the copied campus network to avoid repeating the same cue.
2. Use **B 2.3 q01’s distractor design** in A 2.3 q01. Make each alternative a real workstation policy with a different purpose, and retain A’s accurate concept and B key. This improves discrimination over building-access distractors.
3. Borrow **B 3.5 q03’s response-delay evidence** as a possible extension to A’s SIEM exercise. Preserve A’s recognition item and AI threshold coverage. A brief automatic-versus-human intervention contrast can go in the explanation.
4. If retaining a message in A 1.1, use **B 1.1 q01’s distinction between pressure and requested act** as a teaching note. Keep A’s in-person elicitation scenario to maintain separation from exam 2 slot 14.

No port requires adopting B’s scan claim, paired firewall tables or repeated framework prose. Re-solve changed questions before opening their new keys, recheck all option evidence and run the unchanged gates after regeneration.
