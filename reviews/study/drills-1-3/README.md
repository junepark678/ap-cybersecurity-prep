# Issue 62 · Units 1–3 topic drills

The integration starts at `bb46588`. The two judges agreed on every original answer and split on teaching quality. [Astra](astra/verdict.md) preferred A (`dc7d376`, 86 to 75) for its exhibits, varied decisions and coverage. [Opus](opus/verdict-62.md) preferred B (`99b0574`, 88.5 to 84.5) for its explanations and harder applications. Both requested changes.

I used A as the starting point for 34 questions and B for 11. A often made the crucial evidence easier to inspect. B supplied strong cases where a plausible alternative fails a particular constraint. I rewrote explanations around the printed evidence and recorded the closest distractor for each of the 12 judgment questions.

## Sealed responses

- [Astra’s responses](astra/blind-verdict.md) match the [original seal](astra/sealed.sha256). All three entries in that manifest passed at the source. The two temporary JSON projections and other temporary files linked in the original verdict are outside this archive.
- [Opus’s responses](opus/blind/answers.md) match the digest in the verdict and its verbatim appendix.
- The five original files were copied byte for byte. Run `sha256sum -c SHA256SUMS` in this directory to check the archived copies. Each judge’s 45 responses for A and 45 for B were also checked against the respective Git records.

The seals cover the candidates. I re-solved the integrated set from question text with the options shuffled and matched 45/45 after mapping back to the original letters. This was an editorial check by the integrator, who had seen the source keys. Neither judge reviewed the revised bank.

## Choices by final position

Each cell names the source candidate and its original question number in the same topic. A second source indicates a substantive contribution to the rewrite.

| Topic | q01 | q02 | q03 | q04 |
|---|---|---|---|---|
| 1.1 | A1 · in-person request separates disclosure from observation | A3 · vary the deadline while holding sender and threat fixed | B3 · separate email sign-in from club recovery in a table | |
| 1.2 | A1 · compare a fixed suffix with family clues and random choices | A2 · both endpoints count, with a success inside and a distinct whole-log distractor | A3 · contrast reuse, a second factor and a different password | |
| 1.3 | A1 · identify motive from a quotation | B3 + A2 · follow plain-text lookups through a full VPN tunnel | A3 · distinguish recorded traffic from readable content | |
| 1.4 | B1 · trace a profile to public cast and schedule information | A2 · same voice result, different second factor | A3 · require confirmed sources for the false date and leaked number | |
| 1.5 | A1 · distinguish intervention from notification | A2 · pair access and alert proposals with specialists | B3 + A3 · a replay shows an immediate warning and human response, with no guarantee of sampling | |
| 2.1 | A1 · follow the replacement bill to the insurer | A2 · identify both personal trust and first access | A3 · separate an authorized insider, excess rights and the asset | A4 · classify the surviving control and explain what it prevented |
| 2.2 | A1 · awareness separates two entry tactics | B2 · show the outage and checks on records and equipment | B3 · distinguish access to a corridor from direct access to private records | |
| 2.3 | B1 · infer which problem a filter solves at an occupied desk | A2 · pair badge revocation with USB controls | A3 · weigh severity, funding and physical prevention against cheaper recording | |
| 2.4 | A1 · require live observation and replay | A2 · combine expected activity with sensitivity | A3 + B2 · two long openings, different video findings and a staff account | |
| 3.1 | A1 · distinguish an assumed hardware address from a changed address table | A2 · limit the inference to what a passive survey shows | B3 · require explicit difficulty and limited impact for low risk | |
| 3.2 | A1 · recognize a wired port policy | A2 · check the presented address separately from the user | A3 + B3 · judge encryption after capture with a hidden or visible network name | |
| 3.3 | B1 · require firewall controls on a separate public zone | A2 + B2 · apply an explicit range with misleading partial matches | B3 · separate VLAN containment from port limits with forwarding disabled | |
| 3.4 | A1 · distinguish packet fields from state and content | A2 · recover a denied packet from disjoint cases | A3 · preserve the current range and identify one exception | A4 + B3 · apply a staff policy on the actual internal route |
| 3.5 | B3 · recognize the intervention missing from a prompt alert | A2 · filter literal `UFW BLOCK` rows before counting sources | A3 · compare two detector errors with investigated outcomes | A4 + B2 · require both checks on loan records and enforce the lab cost limit |

The 1.1 replacement retires A2’s single-loss inference (Q10). The 2.3 policy question reverses B1’s decision and supplies both existing and new rules (Q01). The 3.4 test removes overlapping rules and the catchall, so reordering rows cannot affect the answer (Q04). No solution depends on assuming an unprinted firewall default, inferring a scan’s authorization, guessing whether a chatbot reproduced a secret, or treating a traffic profile alone as decisive for hybrid detection.

## Coverage and verification

| Unit | Topics | Items | Recognition / application / reasoning | A / B / C / D | Primary objectives |
|---|---:|---:|---|---|---:|
| 1 | 5 | 15 | 5 / 5 / 5 | 4 / 4 / 4 / 3 | 13 |
| 2 | 4 | 13 | 4 / 5 / 4 | 3 / 3 / 3 / 4 | 12 |
| 3 | 5 | 17 | 5 / 6 / 6 | 4 / 4 / 5 / 4 | 15 |
| Total | 14 | 45 | 14 / 16 / 15 | 11 / 11 / 12 / 11 | 40 |

A record takes one primary objective. Four additional objectives affect the key in topics with more objectives than permitted questions. In 2.1, q02 requires **2.1.C** for the phase, q03 requires **2.1.B** for the actor and q04 requires **2.1.F** for the type and function. In 3.5, q04 requires **3.5.D** to reject a technically suitable lab plan on cost. All four appear in the respective review notes. The bank has 78 distinct primary-objective EK tags, 38 questions with exhibits and 45 distinct study scenarios.

| Computed question | Registered hook | Independent check |
|---|---|---|
| 1.2 q02 | `logs.count-matching` | Rows 2, 3 and 5 fall inside the inclusive window and show failures. |
| 3.3 q02 | `addresses.in-network` | The permitted first three numbers are 10.42.60. The peer ending in 217 qualifies. |
| 3.4 q02 | `firewall.packet-denied` | Packets A through D match rules 1, 3, 2 and 4 respectively. Rule 2 denies. |
| 3.4 q03 | `addresses.outside-network` | The source ending in 89 is below the inclusive lower limit of 90. |
| 3.5 q02 | `logs.top-source` | Source .32 has three blocks. Source .20 has four entries but just one block. |

The other 40 questions are conceptual. The replay and funding decision ask for a judgment. The detector review compares known outcomes. No arithmetic or unregistered verifier is assumed.

## Follow-up review

The independent solve of c8575b9 matched 45 of 45 keys. The reviewer found that 3.5 q03 asked about the consequence of raising a threshold, a decision already planned for Exam 1 Q26. The revised question keeps the investigation table and correct letter D. It now asks students to distinguish the two observed errors and explain why a proposed classification fails. Its fingerprint describes a forward comparison. No intervention or prediction is required.

## Local checks at initial integration

- Generated and byte-checked 14 worksheets and 14 answer sheets. The check passed again with the compiled `fx-mini` package present. The topic drill suite passed all 49 tests.
- Each computed answer followed the matching option through all 24 orderings in memory. Changing a printed outcome, range, firewall action or log marker moved each answer as expected. All 24 reorderings of the disjoint firewall rules, renumbered in order, preserved the original verdict.
- Validation, registry, safety and style passed. The three option-length warnings belong to `fx-verify`. Across five plans, 95 same-objective comparisons matched zero fingerprint fields and 73 matched one. No avoid exclusion remained.
- The default duplicate check reported no findings, waivers or leaks. Across 990 internal pairs the highest normalized five-word Jaccard score was 0.0274. An additional comparison against the clean Units 1–3 EK paraphrases found no shared sequence of eight words in the question, explanations or option notes.
- `uv run apcy dupes --cross-bank` exits 1 at this base. It finds 112 guide questions and zero production exam units. The 45 × 0 drill comparison establishes no production similarity result. Rerun after the exam bank lands.
- `uv run apcy dupes --cross-bank --drills study/drills exams/fixtures` exercised 45 × 96 fixture comparisons. I revised 1.2 q02 after its original numeric options matched a fixture. The rerun had zero failing, waived or reported pairs. All five leak candidates were confined to fixtures.
- `make setup && make check` passed locally on Python 3.12.13. Ruff passed, pytest reported 2,287 passed and 19 skipped, and all 19 registered commands passed. Those commands include the clean-room guard, study lint, full guide coverage and examples, fixture and drill validation and verification, sheet consistency, FRQ and framework checks, fixture compilation, registry, safety, style, duplicate checks, five plans, two fixture plans and the council check (zero ledgers).
- The hosted content workflow runs for pull requests and pushes to `main` or `cand/**`. The integration branch push alone produces no hosted content run.
