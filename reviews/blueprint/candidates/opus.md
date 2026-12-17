# #23 bakeoff verdict: A2.2 blueprints (A `e39c566` vs B `e4889ee`)

**Judge room:** ROOM-CLEAN. Evidence comes only from repository files at these commits and on `main` `3ba5884`: the issue body, `docs/drafting/*`, `specs/exam-format.md`, `specs/calibration.yaml` (its `avoid`, `sample_mcq` and `formats` records), `specs/framework/*`, the candidates' `blueprints/`, `registry/` and tests. No external sources, UI material, audits or other reviews were consulted.

**Winner: A (`e39c566`), 78 to 70 (weighted, out of 100).** Port five items from B before freezing (see "Best ports").

---

## 1. How each candidate was put on current `main`

Neither candidate merges onto `3ba5884` as-is. `git merge-tree` reports conflicts for both, in `blueprints/README.md`, both fixtures, `vocab.yaml`, `docs/contracts.md`, `registry/scenarios.yaml` and three `tools/apcy/content_*.py` files. B also conflicts in `tests/test_content_lint.py`. Nearly all of these come from their shared base `5488f37`, which predates the squash merges of A0.6 (#125) and A0.8 (#121). The candidates did not cause them.

To test on `main`, each candidate's own delta (`5488f37..candidate`) was applied to a `git archive` of `3ba5884`. All hunks applied cleanly except two:

| File | Resolution | Effect |
|---|---|---|
| `registry/scenarios.yaml` | Took the candidate's whole file. Both already keep `main`'s study reservations (Pinecross Library, Mira Vale, `mvale`, `desk-01`, `pinecross.test`, `10.42.0.0/16`). | none |
| `docs/contracts.md` (one sentence on the registry) | Kept `main`'s sentence. | Doc only. Each candidate must rewrite this sentence when it rebases. |

Both candidates need the same rebase. Neither is cheaper to land than the other.

## 2. Gate and test results on `main` + candidate

| Check | A | B |
|---|---|---|
| `apcy blueprint check` (5 forms, `specs/framework`) | exit 0, ok, no waivers | exit 0, ok, no waivers |
| `apcy registry check` (repo) | exit 0 | exit 0 |
| `check_registry` on a copy holding only `registry/` | 0 | 0 |
| `apcy study lint` (main's study guides against the new study namespace) | exit 0 | exit 0 |
| Full `pytest -q` | 1890 passed, 1 skipped | 1896 passed, 1 skipped |
| `ruff check tests tools` | clean | clean |
| Batch test added | `tests/test_exam_plans.py` + `tests/blueprint_tables.py` | `tests/test_blueprint_batch.py` |

## 3. Acceptance criteria

| Criterion | A | B |
|---|---|---|
| Blueprint check passes, zero waivers | ✅ | ✅ |
| Registry check passes on the registry alone | ✅ (also tested in isolation) | ✅ (verified in isolation by the judge; B has no test for it) |
| Every slot has a cluster; no cluster over 45 | ✅ max A3.11 = 41 | ✅ max A3.10 / A3.11 = 40 |
| Avoid-list test added; no slot matches | ✅ Strict test: same shape plus the sample's LO **or** its concept. 0 hits. | ⚠️ Passes its own test, which only matches concept substrings. Under A's rule it has 10 hits, 4 of them three-of-four tuple matches (§5). |
| LO × exam table; repeated LOs differ in ≥2 parts | ✅ 79 rows; 474 pairs: 276 differ in 2 parts, 198 in all 3 | ✅ 79 rows; 490 pairs: 207 differ in 2 parts, 283 in all 3 |
| FRQ matrix: no repeated device, attack variant, second attack, failure mode or permission task; avoid pairing excluded | ✅ | ✅ |
| Five different skill splits; key grids differ in ≥40 positions | ✅ distances 44–50 | ✅ distances 41–48 |
| README states every assumption the course description leaves open (R6) | ✅ Most complete (§7) | ⚠️ Omits the 20/20/20 demand target and the no-calculator assumption, and gives no Section I time budget (§7) |
| R3: Exams 1–3 use 2/2/3/3/4; Exams 4–5 use other splits and mappings | ✅ 3/4/2/2/3 and 4/3/2/3/2 | ✅ 3/3/2/4/2 and 4/2/2/3/3 |
| Every slot has `planned_key`; grids pass the key rules alone | ✅ | ✅ |

Both pass every mechanical gate. They differ on the criteria that need judgment.

## 4. Score table

| # | Dimension (out of 10) | A | B | Deciding evidence |
|---|---|---:|---:|---|
| 1 | Mechanical acceptance criteria | 10 | 10 | §2–3 |
| 2 | Avoid-list rigour, MCQ and FRQ | 8 | 4 | A: 0 same-shape/same-LO hits, but 20 slots anchored to avoid-listed sample IDs. B: 10 same-shape/same-LO slots; Exam 1's FRQ follows the calibration FRQ criteria in order (11/14 verbs in place); Exam 1's email set repeats the sample email set's LO triple (§5) |
| 3 | FRQ matrix design (R3, variety, cross-source reasoning) | 8 | 6 | A: 4–9 two-source criteria per form, 3–4 Describe. B: 4–5 two-source criteria, 5–7 Describe, Exams 1–3 reuse the same E(iii)/E(iv) template. B follows the issue's suggested failure modes and permission tasks exactly; A substitutes two (§6) |
| 4 | Real fingerprint diversity | 7 | 8 | Both have 300 distinct concepts and no same-EK pair with the same shape. B has more same-LO pairs differing in all three parts (58% vs 42%). A's Exam 1 has only 1 `inverse` slot. B concentrates LOs (3.5.E ×10, 5.1.B ×8; A's maximum is 6) |
| 5 | Educational feasibility and LO/skill alignment | 8 | 6 | Category-3 skills on non-detection topics: A 1, B 12. B is heavy on 3.D (7–9 per form) and has 3.B = 2 on Exams 2 and 5. B has some trivia or copied-example slots (§8) |
| 6 | Spec conformance and R6 README | 9 | 6 | B: Exams 2, 3 and 5 have no configuration/table set (exam-format.md requires one), with no form difference noted; no recognition/application/judgment plan. A plans and tests both (§7) |
| 7 | Scenario registry | 6 | 9 | B: one coherent world per exam; 11–12 orgs and 13–16 people per exam; lookalike domains for phishing; per-exam IPv6 /48 and documentation /28 blocks; written address plan. A: 6 unrelated orgs and 3 blocks per exam; no lookalikes, no IPv6 |
| 8 | Tests and maintainability | 7 | 7 | A has the stricter avoid test, set-kind and two-category checks, and a README freshness check, but its demand plan lives in YAML comments that a regex parses. B's matrix tests are good (named parts exist, `source_mapping` recomputed) but its avoid aliases are hand-kept and it has no isolated registry test |
| 9 | Drafter usability | 7 | 8 | B: concrete concept labels, `formats.*` anchors, a set-theme header, `device_role`. A: a set-reservation table and a bound FRQ `host` and `password_ek`, but abstract labels (`resource-contention`, `data-entry-checks`) and anchors that point at sample questions |
| | **Raw total (of 90)** | **70** | **64** | |
| | **Weighted, scaled to 100** | **78** | **70** | Dimensions 2, 5 and 6 count ×1.25 because they set what drafters inherit (A 76.25, B 68.0, out of 97.5) |

A wins on dimensions 2, 3, 5 and 6, which decide whether 300 drafted items stay original and aligned. B wins on the registry and on drafter ergonomics, and both of those can be ported.

## 5. Avoid list and "renamed fingerprint" findings

**B: near-collisions** (same `task_shape` and same LO as an avoid-list sample; the "matching" columns compare against the calibration tuple):

| Slot | B fingerprint (shape / evidence / direction / concept) | Avoid entry | Parts matching |
|---|---|---|---|
| exam-2 q47 (LO 2.1.B) | classify / message-body / forward / `ransomware-profit-criminal-group` | Q17 classify · low-skill adversary · article · technique → adversary class | shape, evidence, direction; only the adversary class changes |
| exam-2 q37 (LO 4.2.C) | choose / scenario-fact (stem-only) / remedy / `possession-factor-protection` | Q06 choose · biometric · none · requirements → factor | shape, evidence, direction |
| exam-1 q16 (LO 1.1.A) | locate / message-header / inverse / `sender-domain-mismatch` | Q08 locate · urgency · email · named tactic → message feature | shape, evidence, direction |
| exam-2 q17 (LO 3.5.E) | classify / alert-detail / forward / `evil-twin-similar-ssid` | Q14 classify · ARP poisoning · arp_log · change → attack type | shape, direction (log → attack type) |
| exam-3 q29 (LO 4.2.A) | infer / table-row / inverse / `salt-makes-equal-passwords-differ` | Q05 infer · hash collision · digests · digest groups → inference | shape, evidence family |
| exam-3 q39, exam-4 q3 (LO 4.2.C) | classify / … / `mfa-needs-two-kinds`, `factor-category-sort` | Q21 classify · location factor | shape |
| exam-3 q17 (5.1.B), exam-4 q14 (4.4.A), exam-5 q22 (5.2.C) | various | Q20, Q12, Q03 | shape and LO only |

- **B, Exam 1, set `exam-1-s01` (q16–q19).** This email set uses LOs 1.1.A, 1.1.C and 2.1.A, the same three LOs as the calibration's sample email set (Q08–Q10), and its first member keeps Q08's shape. It reads as a reskin of that set.
- **B, Exam 1 FRQ.** It follows the calibration FRQ's criteria in order, matching 11 of 14 verbs by position. Each part plays the same role: policy explain/strengthen, auth-log classify/cite, permissions read/propose/chmod, firewall rejection/bounded fix/side effect, then a second attack with "automatic block" and "another safeguard". Exams 2 and 3 each match 9 of 14 and reuse the E(iii) "prevention system" + E(iv) "added safeguard" ending. A's forms match 1–3 of 14. B swaps the device and the attacks but keeps the structure, which is the "merely renamed" pattern this issue exists to prevent.
- **A: anchors.** No collisions, but 33 slots set `calibration_anchor` to a sample question ID, and 20 of those IDs are avoid-listed: exam-1 q20, q30, q41, q47; exam-2 q2, q19, q41, q58, q60; exam-3 q4, q24, q26, q31; exam-4 q25, q28, q31, q45; exam-5 q1, q5, q6 (pointing at Q05, Q06, Q08, Q09, Q10, Q13, Q17). This conflicts with the drafter brief ("draft … not toward any sample question"). It sends drafters to the very records they must not echo.

## 6. FRQ matrix

| Exam | A: device · password · 2nd attack · firewall failure · permission · split | B: device · password · 2nd attack · firewall failure · permission · split |
|---|---|---|
| 1 | station print server · single-account online guessing · ransomware · shadowed deny · remove other write · 2/2/3/3/4 | retail inventory DB host · spraying · SQL injection · rule order · numeric chmod · 2/2/3/3/4 |
| 2 | orchard sensor gateway · credential stuffing · wireless jamming · overbroad source range · numeric mode · 2/2/3/3/4 | clinic file server · default-credential stuffing · ARP poisoning · source scope · remove others write · 2/2/3/3/4 |
| 3 | render workstation · spraying · trojan · reversed filter direction · owner execute · 2/2/3/3/4 | building-automation gateway · tailored dictionary · smurf · wrong port · execute on script · 2/2/3/3/4 |
| 4 | field survey laptop · offline dictionary · evil twin · wrong port · owner-only key · 3/4/2/2/3 | developer workstation · rainbow table · trojanized build tool · state tracking · owner-only key · 3/3/2/4/2 |
| 5 | stockroom DB host · rainbow table · SQL injection · missing allow before default deny · add group write · 4/3/2/3/2 | warehouse label print server · stolen-credential reuse · buffer overflow · missing default deny · group-only read · 4/2/2/3/3 |

- **Both:** every password variant is one the framework names (4.2.B.2–7, 1.2.B.2, 4.4.D.1–5). Every form has a permission-command Write, only skill categories 2 and 3, six row-numbered sources and at least one two-source criterion. The avoid pairing (Linux web server + online password attack + directory traversal) is excluded.
- **A:** its "reversed filter direction" (Exam 3) is supported by the framework (3.4.B rule direction), but it replaces the issue's suggested "state tracking". Its "add group write" (Exam 5) is not on the issue's suggested permission list. The issue calls that list a "starting point", so neither is a failure, but both are departures. Exam 1's "single-account online guessing" is the most generic online password attack, the same family as the avoided FRQ's attack. That is legal because the pairing differs, but it is a weak choice.
- **B:** it follows the suggested lists exactly and themes each registry world around its device. Exams 2 (`default-credential-stuffing`, 4.2.B.5/4.4.D.4) and 5 (`stolen-credential-reuse`, 4.2.B.3/4.4.D.2) are both credential-reuse families, though they rest on different EKs. The matrix names no registry hostname for the device; A's binds `host`.
- **FRQ timing (both):** neither sets a Section II working budget. Fifty minutes for six row-numbered sources and 14 criteria is about 3.5 minutes per criterion with reading included. B's 5–7 Describe criteria per form (A has 3–4) make that tighter. Add an assumption to the README: a row cap per source, a total source word cap, and about 10 minutes reading plus 40 minutes writing. Prefer A's verb balance.

## 7. R6 and spec conformance

| Assumption (exam-format.md / blueprint-rules.md) | A | B |
|---|---|---|
| 20 recognition / 20 application / 20 judgment | Planned per slot (in comments) and tested | Not planned and not stated |
| Sets include at least one log, one configuration/table and one prose exhibit | All 5 forms; tested | Exams 2, 3 and 5 have no `config-table` set (sets are command-output/log/message or figure/log/message); no form difference noted |
| Every set spans at least two skill categories | Tested | Holds (no test) |
| Reading load and Section I timing | Working budget: 68 words per question; 50/70/95 s by difficulty, giving 4,255–4,300 s per form | Says "A2.2 plans none; drafting checks them" |
| No calculator or reference sheet | Stated | Not stated |
| Skill splits near the nominal 20/20/20 | 18/24/18 reaches the 24 ceiling | 18–20 / 21–23 / 18–19, closer to nominal |
| Difficulty | Within ±2 of target | Exactly 15/30/15; means 2.00 |

## 8. Educational feasibility (LO rows)

- **A.** Only one category-3 skill sits outside a detection topic: exam-3 q18 (3.A on 2.1.F), which the README justifies. Stimulus type and evidence kind agree on all 300 slots. Labels are abstract but sound: for example, exam-1 q45 `clean-traffic-baseline` on 3.5.C.2, and exam-4 q8 `dictionary-guess-source` on 1.2.B.2.
- **B.** Twelve category-3 slots sit on non-detection LOs whose framework action is "recognize" or "explain": exam-1 q5, exam-2 q21, q38, q42, exam-3 q15, q38, exam-4 q38, q59, exam-5 q9, q26, q33, q58. One of them, exam-2 q38 (3.A `quarantine-isolates-file`, 4.3.B), tags a corrective control as monitoring. Some slots are weak as items:
  - exam-1 q3 `aes-block-always-128` (2.A) is recall dressed as a mitigation skill.
  - exam-5 q35 `mobile-device-battery-form` is trivia.
  - exam-1 q30 `unpatched-mail-server-high` restates 4.1.D.2's own example.
  - exam-5 q45 and q47 tag `alert-detail` evidence on a message-document stimulus.

  On the plus side, B's labels are concrete and directly draftable, for example `openssl-decrypt-flag` and `sha256sum-in-bash`.

## 9. Required corrections to the winner (A) before freeze

1. **Anchors.** Set `calibration_anchor` on all 33 sample-ID slots to `none`, or to a `formats.*` grammar where the stimulus is a log, table or command output (port 1). The 20 avoid-listed ones in §5 come first. Drop the anchor-to-sample assertions in `test_demand_and_calibration_links`.
2. **Exam 1 FRQ password variant.** Replace `single-account-online-guessing` (A(i)) with B's `tailored-dictionary-guessing` (EK 1.2.B.2; B Exam 3 B(ii), with the posted-details message source S6). This moves the form away from the avoided FRQ's attack family. A Exam 4 (offline dictionary, 4.2.B.6) stays distinct.
3. **Direction balance.** Exam 1 has one `inverse` slot. Change two or three forward slots on repeated LOs to `inverse`, keeping the ≥2-part rule, for example exam-1 q1 or q52.
4. **Demand data.** Comments are not schema data. Either record the recognition/application/judgment plan in the README table generated by `blueprint_tables.py`, or note in the README that the `# demand` comment on each `number` line is load-bearing.
5. **FRQ timing assumption.** Add a Section II budget to the README, as described in §6.
6. **Rebase.** Rewrite the `docs/contracts.md` registry sentence on top of `main`'s wording (study reserves Pinecross; exam namespaces now filled).

## 10. Best ports from B into A

| # | Port | From B | Into A | Why |
|---|---|---|---|---|
| 1 | `formats.*` calibration anchors | e.g. exam-1 q4, q8 (`formats.auth_log`), q22 and q27 (`formats.digests`), q31–q33 (`formats.web_log_combined`), q40–q42 (`formats.firewall_network`), q43 (`formats.firewall_host`) | A's log, config-table and command-output slots, replacing sample IDs; e.g. exam-1 q30 (Q08 → `formats.auth_log`), exam-2 q58 (Q13 → `formats.firewall_log` or `none`), exam-5 q5 and q6 (Q08 and Q10 → `formats.system_log`) | Gives drafters a line grammar without pointing them at sample questions |
| 2 | Registry address plan and lookalikes | Per exam: an IPv6 /48 (`2001:db8:2N::/48`), a `192.0.2.x/28`, a `192.168.2N.0/24`; phishing lookalikes such as `harb0rline-support.test` and `bramblewood-billing.test` | Add one `2001:db8:` /48, one `192.0.2.x/28` and two lookalike domains to each A namespace, built from A's own org names (e.g. an `elmloop` lookalike for exam-1's message sets s01 and s04) | Phishing and message sets need lookalikes, and the network items need documentation ranges |
| 3 | Larger people/username pools | B has 13–16 people per exam | Raise A to 12 or more people per exam | A has 8 people for 60 slots plus the FRQ |
| 4 | Matrix integrity tests | `test_matrix_names_real_parts`, `test_matrix_source_mapping_matches_parts` | `tests/test_exam_plans.py` | Checks that every named decision maps to an existing part, and recomputes the source mapping |
| 5 | State-tracking failure mode (optional) | B Exam 4 A(i)–A(iii) (`state-tracking-missing-drops-replies`, 3.4.A + 4.3.D, log + table) | Swap it into A Exam 3 E(i)–E(iv) in place of `reversed-filter-direction`, or keep A's choice and note the departure from the issue's starting list in the README | Brings A to the issue's five suggested modes |

**Do not port:** B's alias-based avoid test, which is weaker than A's; B's Exam 1–3 FRQ part structure; or B's `exam-1-s01` LO triple.

## 11. If B were chosen instead (minimum fixes)

These are listed so the decision can be checked. They are more work than A's list in §9:

- Re-plan the 10 slots in §5, starting with exam-2 q47, exam-2 q37, exam-1 q16 and exam-2 q17.
- Re-plan the Exam 1 FRQ subpart order and verbs, and vary the E(iii)/E(iv) ending on Exams 2 and 3.
- Add a config-table set to Exams 2, 3 and 5.
- Add the 20/20/20 demand plan and the missing README assumptions.
- Re-tag the 12 off-topic category-3 slots in §8.
- Port A's stricter avoid test.

---

*Method notes.* Gates and tests ran on `main` `3ba5884` with each candidate's own delta applied as described in §1; no branch or working tree was changed. Cross-candidate statistics were computed from the blueprint YAML: the stimulus/evidence agreement table, same-LO and same-EK pair distances, the avoid-list match under both candidates' rules, the FRQ verb-by-position comparison against `specs/calibration.yaml`, and the skill-topic alignment.
