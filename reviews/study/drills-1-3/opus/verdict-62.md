# Issue #62 bake-off verdict: A dc7d376 vs B 99b0574

Judge: review sub-agent (Opus 5.5). Date: 2026-12-17. Room: ROOM-CLEAN. I read only repo framework/scope/calibration/plans/tooling, the
candidate records and this issue. I opened no reviews/, audits/, UI specs, discovery files or outside references. I made no checkout, no
GitHub change and no subagent. All test trees were temporary git-archive extracts in the scratchpad.

## 0. Blind-solve seal

Before I viewed any key, I exported both candidates with `git archive <sha> study/drills` and passed them through `tools/export_blind.py`,
which keeps only id, stimulus, stem and options. I solved all 90 items. I wrote the answers to `blind/answers.md` and hashed that file
before running any key reveal:

    sha256 6c231bfa0a30cd59585cc6fdc1ad7ff01d8b17dc8da29d162d439540388f51c8  blind/answers.md

The sealed file is reproduced verbatim in the appendix. It still matches the hash.

**Key comparison after the reveal: A 45/45, B 45/45 (90/90).** No key disputes. Two items are flagged for wording, not for their key:
A 3-5-q02 (token mismatch) and B 3-5-q02 (the key rests on an implied preference; my answer was low-confidence).

## 1. Gates (d7b7428 + candidate unit-1..3 topic dirs)

| Gate | A pristine | B pristine |
|---|---|---|
| `apcy validate study/drills` | ok (45) | ok (45) |
| `apcy verify study/drills` | ok, 5 script-verified / 40 conceptual | ok, 5 script-verified / 40 conceptual |
| `apcy study drills --check` | **FAIL** rc=1 (2 avoid collisions; then 28 sheets missing) | **FAIL** rc=1 (1 avoid collision; then 28 sheets missing) |
| `apcy lint style` (fixed tree) | pass, 0 drill warnings | pass, 3 non-failing length-ratio warnings (1-3-q01, 1-5-q01, 3-2-q01) |
| `apcy lint safety`, `registry check`, `guard` | pass | pass |
| `apcy dupes` | 0 failing / 0 reported; drills vs exams 45 × 0 (no exam items yet) | same |
| Blueprint fingerprint (≥3 parts on same LO) in `study drills --check` | none | none |
| Exam isolation (id/scenario/artifact) | pass | pass |
| `make check` after fixes below + `apcy study drills` | **rc=0**, 2287 passed / 19 skipped | **rc=0**, 2287 passed / 19 skipped |

Note: an earlier run on `cp -a` copies showed 2 failures in `tests/test_frq.py`. The cause was the copied `.venv`, whose subprocess
python pointed at the original tree. Fresh archive trees with their own `uv sync` pass, so this is not a candidate defect.

Neither candidate committed `worksheet.md`/`answers.md`. The acceptance criterion "sheets generated (`--check` passes)" fails for both
as submitted.

### Avoid / fingerprint collisions and actionable corrections

**A (dc7d376): 2 avoid collisions**
1. `study/drills/unit-1/topic-1.1/items/q02.yaml`: matches **avoid.mcq Q10** (shape `infer` on LO 1.1.C).
   Fix: `fingerprint.task_shape: infer` → `trace`. The item traces download → harm, so the new shape describes it accurately. Verified: clears the gate.
2. `study/drills/unit-3/topic-3.4/items/q02.yaml`: matches **avoid.mcq Q04** (shape `trace` on LO 3.4.B).
   Fix: `fingerprint.task_shape: trace` → `apply-rule`. The item applies first-match to four packets. Verified: clears the gate. Keep
   `concept` free of `precedence`/`rule-order`/`first-match`, because those are Q04 aliases and would collide under any shape.
3. Then run `uv run apcy study drills` and commit the 28 generated sheets.
4. Wording fix (not a gate failure): `unit-3/topic-3.5/items/q02.yaml` stem code `verdict=BLOCK` names a field the log never prints (the
   log uses `[UFW BLOCK]`). Change it to `code: UFW BLOCK`. Verified: verify, lint and `--check` still pass.

**B (99b0574): 1 avoid collision**
1. `study/drills/unit-2/topic-2.3/items/q01.yaml`: matches **avoid.mcq Q01** through the concept alias `exposure` (shape `choose`).
   Fix: `fingerprint.concept: onlooker-screen-exposure` → `onlooker-screen-visibility`. Verified: clears the gate. Do not use
   "exposure" in any `choose` concept.
2. Then run `uv run apcy study drills` and commit the 28 generated sheets.
3. Wording fix (recommended): in `unit-3/topic-3.5/items/q02.yaml` the loan-records row says "Steady and predictable". That cue
   points to anomaly-based detection (option C), while the key (D, hybrid) rests on a preference the framework only *implies* when cost
   is not a limit (unit-3 note: "does not say what is preferred when cost is not a limit, although the preceding statement implies
   hybrid"). Change the Traffic cell to e.g. "Moderate, varies by day", and reword `option_evidence.C` and `runner_up.why` so they no
   longer cite steady traffic. Verified: the edited item passes validate, verify, lint and `--check`.

No candidate item reaches 0.50 similarity against an exam item. The exam bank is still empty, so issue #62's sequencing note applies:
re-run on main after A3.

## 2. Comparison

| Dimension | A | B |
|---|---|---|
| Keys (blind agreement) | 45/45 | 45/45 |
| LO coverage, units 1–3 | 40/44 (missing 2.1.B, 2.1.C, 2.1.F, 3.5.D) | 40/44 (missing 2.1.B, 2.1.D, 2.1.G, 3.5.B) |
| Recognition / application / reasoning in every topic | yes | yes |
| Key balance per unit (±3) | U1 4/4/3/4, U2 3/3/4/3, U3 4/4/5/4 | U1 3/4/4/4, U2 3/3/4/3, U3 5/4/4/4 |
| Difficulty easy/medium/hard | 14/30/1 | 14/18/13 |
| Judgment items with runner_up | 1 | 12 |
| Items with an exhibit (stimulus) | 33 | 21 |
| Distinct task shapes | 14 | 11 (classify ×12) |
| Mean explanation / evidence words | 48 / 40 | 73 / 54 |
| Computable items with a hook | 5 | 5 |

The 40/44 coverage is the most either can reach. Topic 2.1 has 7 LOs and topic 3.5 has 5, with at most 4 items per topic.

**Technical accuracy.** Both are accurate and follow the framework's filings: tailgating vs piggybacking by awareness, IPS filed as
corrective, cost order sig < anomaly < hybrid, router policy for Telnet, and the detection-engineer / security-technician / programmer
reviewer split. A has one wording defect (`verdict=BLOCK`). A 3-5-q04 depends on the student knowing that hybrid is the costliest
method; this is taught in 3.5.D, so it is acceptable. B has one contestable key (3-5-q02, mitigated by a runner_up but still worth the
edit above). B's logs reuse a constant pid `[212]`, which is cosmetic.

**Teaching.** B is stronger. Each evidence line is prefixed Supported/Defeated, there are 12 runner_up notes that name the tempting
distractor, and the explanations add follow-on advice (e.g. 1-4-q03 tells the student to re-agree the phrase in person). Its hard
reasoning items are well built: 1-1-q03 (OTP vs challenge answers), 1-5-q03 (lead time against 02:10–02:50), 2-2-q03 (moderate
foothold distractor vs high), 3-1-q03 (low/moderate/high discrimination) and 3-3-q03 (segmentation vs port security). A's explanations
are correct and concise but thinner, and A is almost flat at medium (1 hard).

**Coverage and format.** A gives more exhibit practice (33 stimuli: logs, rule tables, cross-source door sensor plus video) and a
wider spread of task shapes, so it is closer to exam presentation. B relies more on stem-only items, and 12 of its 45 are classify.

**Originality.** Both are wholly original. All scenario names come from the `study` registry pool. Neither has guide or exam overlap
(`dupes` 0 reported; guide-dupe and isolation tests pass). B prefixes scenario ids `study-…`, which helps isolation audits.

## 3. Scores (weights: keys 20, gates 15, technical 20, teaching 20, coverage and calibration 15, originality 10)

| | Keys | Gates | Technical | Teaching | Coverage/calibration | Originality | **Total /100** |
|---|---|---|---|---|---|---|---|
| A dc7d376 | 10 | 8.0 | 8.5 | 7.5 | 8.0 | 8.5 | **84.5** |
| B 99b0574 | 10 | 8.5 | 8.5 | 9.0 | 8.5 | 8.0 | **88.5** |

## 4. Winner: **B (99b0574)**, conditional on corrections B1–B2 (required) and B3 (recommended).

### Ports from A into B (optional; topic caps of 3–4 items limit them)
- **A 3-5-q03** (AI threshold → false alarm vs missed attack, LO 3.5.B). This covers B's missing 3.5.B. Port it only if B 3-5-q02
  cannot be fixed with the wording edit, as a reasoning-demand replacement. Otherwise the swap would drop 3.5.C coverage.
- **A 2-4-q03** (door-sensor table plus video excerpt, cross-source). This is a model for adding a second exhibit to B 2-4-q02, which
  is single-source. Port the idea, not the text.
- **A 2-1-q04** (layered safeguards, LO 2.1.G) or **A 2-1-q03** (threat vs vulnerability, LO 2.1.D). These are candidates only if
  topic 2.1 is ever allowed a fifth item. Topic 2.1 is at the cap of 4, and each swap would lose one of B's LOs there.
- From A's style: keep its terse exhibit captions and its wider spread of shapes. Consider re-shaping 2–3 of B's 12 `classify` items,
  but re-run `--check` after any shape change for avoid aliases.

## Appendix: sealed blind answers (verbatim, sha256 above)

# Issue #62 blind solve — sealed before any key was viewed
Judge: review sub-agent (Opus 5.5). Source: git archive of study/drills from dc7d376 (A) and 99b0574 (B),
exported by tools/export_blind.py with only id, stimulus, stem, options. Framework (specs/framework/unit-1..3.yaml at d7b7428)
consulted for course-convention items, as a student would. No keys, evidence, explanations, metadata, verification seen.

## Candidate A (dc7d376)
| item | ans | reasoning |
|---|---|---|
| 1-1-q01 | B | elicitation = drawing details out in conversation |
| 1-1-q02 | D | file exfiltrated browser-saved autofill; actor typed/spoke nothing |
| 1-1-q03 | A | only difference is 2 days vs 2 minutes -> urgency |
| 1-2-q01 | C | word+2 digits+symbol is the predictable recipe |
| 1-2-q02 | B | Failed at 02:14:00, :08, :20 = 3 (line 4 Accepted) |
| 1-2-q03 | D | library needs device code; college differs -> club only |
| 1-3-q01 | A | notoriety/attention |
| 1-3-q02 | C | plaintext DNS reveals site name only |
| 1-3-q03 | D | rogue AP captured ciphertext |
| 1-4-q01 | B | automated recon |
| 1-4-q02 | A | older admits on voice; newer needs phone |
| 1-4-q03 | C | poisoning vs leak of user input |
| 1-5-q01 | D | suspension is corrective action |
| 1-5-q02 | A | access-control config -> security technician; detection rule -> detection engineer (fw 1.5) |
| 1-5-q03 | B | warning 42 min vs 1 min; investigation 5 min both |
| 2-1-q01 | D | insurance = transfer |
| 2-1-q02 | A | familiarity + initial access |
| 2-1-q03 | B | insider; excess edit rights |
| 2-1-q04 | C | encryption (technical) held after lock (physical) failed |
| 2-2-q01 | D | unnoticed follower = tailgating (A is piggybacking) |
| 2-2-q02 | C | availability loss only |
| 2-2-q03 | B | high -> low once sensitive material gone |
| 2-3-q01 | B | privacy filter |
| 2-3-q02 | C | reader enforces list; lock secures laptop |
| 2-3-q03 | A | affordable: 580 H, 230 M, 440 H -> High tie -> 440 laptops |
| 2-4-q01 | A | live + recorded |
| 2-4-q02 | D | empty room + confidential records |
| 2-4-q03 | C | tailgater during 14 s opening |
| 3-1-q01 | C | presenting another's MAC |
| 3-1-q02 | B | beacon heard outside -> info about network |
| 3-1-q03 | A | easy + significant -> high |
| 3-2-q01 | C | port security on switch |
| 3-2-q02 | A | MAC filter + login |
| 3-2-q03 | D | WPA3 protects contents |
| 3-3-q01 | B | DMZ separates public services |
| 3-3-q02 | C | .79 inclusive |
| 3-3-q03 | D | asymmetric connection result |
| 3-4-q01 | B | header port check |
| 3-4-q02 | C | TCP443 from .7.18 hits rule 2 deny |
| 3-4-q03 | A | .89 outside .90-.130 |
| 3-4-q04 | D | internal route bypassed edge firewall |
| 3-5-q01 | D | analyst investigates/responds |
| 3-5-q02 | B | .32 has 3 BLOCKs. DEFECT: stem names `verdict=BLOCK` but log prints `[UFW BLOCK]` |
| 3-5-q03 | A | 84%>=70 harmless = FP; 58% attack = FN |
| 3-5-q04 | C | anomaly + clean baseline; hybrid costliest (fw 3.5) — stimulus doesn't name the costliest, relies on fw ranking |

## Candidate B (99b0574)
| item | ans | reasoning |
|---|---|---|
| 1-1-q01 | C | reply with card no. + pet name = elicitation |
| 1-1-q02 | A | urgency; intimidation/fear |
| 1-1-q03 | B | already has password; needs fresh SMS code |
| 1-2-q01 | B | 02:14:03,:11,:19,:36 = 4 |
| 1-2-q02 | D | Pickle19! |
| 1-2-q03 | C | MFA survives captured unique password |
| 1-3-q01 | A | evil twin |
| 1-3-q02 | D | unmodifiable kit -> known unpatched flaw |
| 1-3-q03 | B | VPN |
| 1-4-q01 | C | automated recon |
| 1-4-q02 | A | user input retained |
| 1-4-q03 | D | phrase only ever typed into training chatbot |
| 1-5-q01 | B | detection engineer |
| 1-5-q02 | C | lock = corrective, autonomous |
| 1-5-q03 | D | real-time triage before 02:50; daily sample later |
| 2-1-q01 | C | familiarity |
| 2-1-q02 | B | lateral movement |
| 2-1-q03 | A | cost-effective (5000>1200) + low upkeep |
| 2-1-q04 | D | patch technical/corrective; camera detective, policy managerial, IPS corrective per fw |
| 2-2-q01 | D | tailgating (unnoticed) |
| 2-2-q02 | A | disruption/availability |
| 2-2-q03 | C | sensitive asset in unrestricted space = high (A = moderate foothold) |
| 2-3-q01 | B | privacy filter |
| 2-3-q02 | A | card reader logs + revokes |
| 2-3-q03 | D | High risk, $150 |
| 2-4-q01 | B | motion sensor detects |
| 2-4-q02 | C | 17 s open |
| 2-4-q03 | C | varying patrol |
| 3-1-q01 | B | smurf = DoS |
| 3-1-q02 | D | MAC flooding |
| 3-1-q03 | A | hard to exploit + minimal impact |
| 3-2-q01 | A | Telnet + firewall = router policy (fw 3.2) |
| 3-2-q02 | C | MAC filtering |
| 3-2-q03 | B | hidden nets still transmit |
| 3-3-q01 | D | screened subnet |
| 3-3-q02 | C | 10.42.60.217 |
| 3-3-q03 | A | seg contains; port security stops flood |
| 3-4-q01 | D | stateless |
| 3-4-q02 | B | rule 2 first match denies (rule 3 shadowed) |
| 3-4-q03 | A | sensitive segment stricter |
| 3-4-q04 | A | 10.42.20.200 port 22 TCP |
| 3-5-q01 | C | sig < anomaly < hybrid (fw 3.5) |
| 3-5-q02 | D (low confidence) | kiosks high volume -> signature; loans critical + budget any -> hybrid per fw; BUT "steady and predictable" cues anomaly -> C defensible. AMBIGUITY FLAG |
| 3-5-q03 | B | NIPS blocks automatically |
| 3-5-q04 | C | .230 sweeps 21,22,23,25,110,139 |
