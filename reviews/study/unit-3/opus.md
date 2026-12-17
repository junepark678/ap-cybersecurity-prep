# Issue #56 (A6.3 Unit 3 study guide) — independent bake-off verdict

- Reviewer: review sub-agent (ROOM-CLEAN). Sources used: `specs/framework/unit-3.yaml` and `specs/scope-boundaries.md` at `d85d58b`, issue #56 body, repo docs/tools. No references, audits, `specs/ui`, other reviews or agents.
- Candidate A: `ab2261b` (`study/guides/unit-3.md`, 574 lines, ~9.6k words, no figures).
- Candidate B: `5d5e633` (`study/guides/unit-3.md`, 1,546 lines, ~14.7k words, 3 SVGs).
- Both candidates sit on `5488f37` (merge-base with main `930a134`); gates run on `d85d58b` with the candidate files overlaid.

## Step 1 — Blind answers (written before reading either answer key)

Questions were extracted programmatically (A: `### Check yourself` → `**Answers**`; B: `### Check yourself:` → `### Answers:`). For A's context-bound questions I read A's body with every `**Answers**` block stripped; B's questions are self-contained, and I answered them from the framework before reading B's body. 24 (A) + 30 (B) = 54.

### Candidate A (24)

**3.1**
- A1.1 ARP poisoning (the course's on-path / man-in-the-middle example). Check the default gateway's ARP table (IP → MAC pairing for the desk's IP).
- A1.2 A bad record only shows the detour. Success needs evidence that credentials were actually entered on the imitation and then captured/reused, e.g. submissions to the fake page and later sign-ins with those accounts from unexpected sources.
- A1.3 Availability. Many devices simultaneously hit one target, which is the course's definition of distributed (DDoS).
- A1.4 The rogue radio is bridged on to the internal LAN through the jack, so its traffic never crosses the internet firewall; tightening that firewall doesn't touch the path. Fix the jack (disable/port security) instead.
- A1.5 Moderate — easy, but the payoff is information about devices only.

**3.2**
- A2.1 The router-policy requirement to prohibit local user accounts (all logins through the approved authentication server).
- A2.2 No. MFA proves identity; the VPN policy separately limits which roles may connect, and an excluded role has no permission.
- A2.3 Broadcast direction (aim the radio inward/away from the glass doors). Retest both work areas (counter + workroom) and the bus stop.
- A2.4 Disable WPS (WPA3 being on doesn't cover the setup feature). Missing: an individual user-authentication record from EAP on the approved server (e.g. `user=… result=accepted`); a permitted MAC proves only the device.

**3.3**
- A3.1 VLAN.
- A3.2 `10.42.40.25` is in the DMZ block; only staff workstations may make new requests to loans → denied. Deciding fact: its source group (DMZ, not staff).
- A3.3 A filtering point (firewall rules) between the ranges — address plans alone are not access control; isolation is lost.
- A3.4 Port security (cap on learned MAC addresses per port); set by how many devices legitimately use that port.

**3.4**
- A4.1 Row 4 (deny all). Rows 1–3 fail: rule ports are destination ports (80 ≠ 22 for row 2; source port 22 is irrelevant), and `10.42.30.14` is outside `10.42.20.0/24` and isn't `.27`/`.9`.
- A4.2 Row 1 (deny loaner on 80) and row 3 (allow /24 on 80). Row 1 wins because it comes first.
- A4.3 `Allow inbound TCP port 22 from 10.42.20.14;` — anywhere above the final deny (positions 1–4 of the new list); it overlaps neither port-80 row.
- A4.4 Stateful filtering (connection-state tracking / dynamic packet filtering).
- A4.5 On the second link as well — at every point where traffic enters or leaves the internal network to/from the internet, with equivalent rules.

**3.5**
- A5.1 NIPS blocks the protocol; SIEM correlates; a security analyst decides escalation, following SOP.
- A5.2 At ≥70%: A(91) and B(78) alert → 2 alerts, 0 false positives, 0 false negatives (C=68, D=60 quiet and harmless).
- A5.3 Anomaly-based is the only affordable choice that can catch attacks with no signature; its higher false-positive rate (investigation time) is the price of not missing novel attacks.
- A5.4 That the gateway accepted the claim — its table now maps the desk's IP to another device's MAC (duplicate), which explains misdirected replies.
- A5.5 Evidence of the application actually using the connection (application record/protocol identification) showing it is not SSH, plus the expected service for that port.
- A5.6 A frequency scan finding EM noise in the wireless band there. Deliberate jamming (intent/source) still needs evidence — rule out accidental interference.

### Candidate B (30)

**3.1**
- B1.1 ARP poisoning; on-path (man-in-the-middle). (It also involves MAC spoofing.)
- B1.2 Credential harvesting; DNS poisoning.
- B1.3 Every device on the network receives the request and each replies to the spoofed victim address — one request becomes many replies (amplification), coming from many devices at once.
- B1.4 Any two of MAC flooding, MAC spoofing, DoS (also a rogue access point).
- B1.5 Moderate — it mainly helps information gathering about devices.
- B1.6 A rogue AP on an open port puts the radio link directly on the internal LAN, behind the perimeter firewall, so traffic never passes it; the adversary may be outside the building.

**3.2**
- B2.1 The login must be checked by the approved (central) authentication server.
- B2.2 WPA3. WEP and original WPA have documented weaknesses; WPS is also classed as insecure.
- B2.3 Lower signal strength and adjust broadcast direction (also disable beacons / add authentication).
- B2.4 VPN policy.
- B2.5 MAC addresses can be spoofed / it checks devices, not users — pair it with user authentication.
- B2.6 False — they are two names for one thing, which a VPN policy may forbid.

**3.3**
- B3.1 DMZ / screened subnet.
- B3.2 Internal network, then DMZ.
- B3.3 VLAN.
- B3.4 Keeps traffic within a subnet so an attack on one can't reach the rest (containment), and lets segments carry different policies/controls (higher/lower security zones).
- B3.5 It caps how many MAC addresses a single switch port can be assigned/learned, so flooding can't overfill the table and force broadcast mode.

**3.4**
- B4.1 Stateful (dynamic packet filtering): it tracks connection state; stateless sees only each packet's headers and can't know no request was sent.
- B4.2 `10.42.9.15` ∈ `10.42.9.0/24` → rule 1, DENY.
- B4.3 New rule 1 (ALLOW port 22 from ALL) matches first → allowed.
- B4.4 `DENY outbound TCP port 23 from ALL;`
- B4.5 At the single internet connection (ingress/egress) and a dedicated firewall for each segment (public website/DMZ and internal staff), each configured to its own needs.
- B4.6 256; `10.42.9.0` – `10.42.9.255`.

**3.5**
- B5.1 NIPS — it acted (blocked the IP); a NIDS only alerts.
- B5.2 Lower it; expect more false positives / alert overload (alert fatigue).
- B5.3 Signature-based (fast, cheap, suited to high volume); accepts missing novel attacks with no signature (false negatives, easiest to evade).
- B5.4 Otherwise malicious activity is baked into "normal", so it won't be flagged (wrong expected types/volumes).
- B5.5 Jamming; scan the wireless frequencies for EM noise.
- B5.6 Network-based IoC: an application using a port that doesn't match it (port-application mismatch).
- B5.7 Fewest false positives: signature-based. Hardest to evade: anomaly-based and hybrid (the framework doesn't rank between them).

## Step 2 — Key comparison (after reading both keys)

Agreement: my blind answer matches the guide's key on all 54. Where they differ, the difference is in emphasis only, and no key is wrong.

| Q | Blind vs key | Note |
|---|---|---|
| A1.1–A1.5 | match | A1.3: both say the distributed label fits because many responders hit one victim. That reading is defensible under the 3.1.A.4 classification. |
| A2.1–A2.4 | match | A2.3: the key adds "adjust power to restore service". Same answer. |
| A3.1–A3.4 | match | |
| A4.1–A4.5 | match | A4.3: the key says "just after row 2". The rule is valid anywhere above the final deny, since it overlaps neither port-80 row. The key is right but narrower than it needs to be. |
| A5.1–A5.6 | match | A5.5: the key adds that legitimate SSH also uses port 22, a useful caution. |
| B1.1–B1.6 | match | B1.4: the key also accepts a rogue AP. |
| B2.1–B2.6 | match | |
| B3.1–B3.5 | match | B3.4: the key also accepts "port security blocks MAC flooding" as a segmentation reason. The framework files 3.3.B.4 under that LO, so this is OK. |
| B4.1–B4.6 | match | B4.1: the key adds the NGFW nuance, a good addition. |
| B5.1–B5.7 | match | |

**Score: 54/54 keys correct, and none contradict the framework.** A's questions are more applied: several need the reader to go back to a table, such as the threshold recount, the source-port trap and the DMZ source group. B's are more recall-level and self-contained, though B4.2/4.3 are real traces.

## Step 3 — Gates (`d85d58b` + candidate files, in temporary `git archive` trees)

For B, the 3 SVGs were added under `study/assets/`. Each tree ran `uv sync --locked`.

| Gate | base | A | B |
|---|---|---|---|
| `apcy study lint` | pass | pass | pass |
| `apcy study coverage`: Unit 3 LO+EK ids mapped (of 84) | — | **84/84** | **84/84** |
| `apcy study run-examples` | pass | pass (no `runnable` blocks) | pass (no `runnable` blocks) |
| `apcy lint safety` / `lint style` / `guard` / `framework check` | pass | pass | pass |
| `apcy registry check` (namespace `study`) | pass | **pass** | **FAIL**: 7 hits; `203.0.113.140` ×3 (l.844/866/868), `.150` (l.1345), `.200` ×2 (l.1342/1345), `.210` (l.1365) are not registered in `study` |
| `python -m apcy.gates` (`make check` gate list) | rc 0 | **rc 0** | **rc 1** (stops at registry check) |
| `pytest` (1,854 tests) | 1853 pass, 1 skip | 1853 pass, 1 skip* | **1 fail**: `test_content_lint.py::test_checked_in_fixtures_pass_each_gate[args0]` (same registry error) |
| Cross-bank dupes: 54 check-yourself stems as drill items vs `exams/exam-1..5`, `--cross-bank`, report ≥0.5 | — | 0 reported | 0 reported |
| Sanity: same stems vs `exams/fixtures`, report ≥0.3 | — | 0 reported | 0 reported |
| Framework `terms[]` (278 entries, 226 distinct) bolded in the same topic's key-term list | — | **0 missing** | **0 missing** |

\* A had one pytest warning: a tmp-dir cleanup race (`rm_rf … Directory not empty`) from three trees running at once. It is environment noise, not a test result.

Notes:
- **The dupes result is vacuous.** At `d85d58b`, `exams/exam-1..5` contain only READMEs (0 items). The gate passes, but there is nothing yet to compare against.
- **B's failure comes from a newer gate.** At its own base `5488f37`, B passes `registry check`. Guide scanning arrived later, in the #54 commits `d5387af`/`4ae6dfc`/`d85d58b`. Even so, it fails against current main.
- **B's failure has a verified one-line fix.** Add `203.0.113.128/25` to `registry/scenarios.yaml` → `study.address_blocks`; this does not overlap `fixtures`' `203.0.113.0/26` and `/32`. With that change: `registry check` passes, `python -m apcy.gates` gives rc 0, and `pytest tests/test_content_lint.py tests/test_guide_scenarios.py` gives 706 passed. The other way to fix it is to readdress the internet hosts in the guide.
- Word counts per `##` section (key-term lists included):
  - A: 3.1 1,930 · 3.2 1,420 · 3.3 1,392 · 3.4 1,858 · 3.5 2,787.
  - B: 3.1 3,514 · 3.2 1,871 · 3.3 1,391 · 3.4 2,805 · 3.5 4,302, plus a 463-word differences section.
  - Target: about 1,200–1,800, more for the largest topics. A is close to target. B runs well over on 3.1 and 3.4.

## Step 4 — Technical-accuracy read, per topic

### 3.1 Network Vulnerabilities and Attacks
- **A — accurate.**
  - ARP poisoning is placed on the gateway's table, with a note that other devices keep ARP tables too.
  - MAC flooding: names the course's "broadcast mode" simplification, says real switches flood only unknown destinations, and adds that encryption still protects contents. All correct.
  - DNS poisoning → credential harvesting, with the point that a bad record does not prove anyone gave up credentials. Good.
  - Smurf: correct mechanics.
  - Risk worked example: same scanner label, different local ratings for high, moderate and low, all following 3.1.C.4–6. The 3.1.C.3 skill caveat is handled per weakness.
  - Nit: *firewall bypass* is defined as a plain term, not flagged as a working label (framework open point "3").
- **B — accurate.**
  - Same core content, plus explicit framework-rule callouts for ARP on the gateway, MAC flooding as eavesdropping, DNS as credential harvesting, and smurf as DoS/DDoS.
  - Scanner worked example with high, moderate and low ratings is correct. The skill-per-weakness note matches the open point.
  - Nit: the smurf callout frames "many devices reply → DDoS" as non-course usage. The framework's own test ("many devices hit one target together") arguably covers the reflectors, so B's advice ("call it DoS; DDoS when the scenario says many devices attack") is safe but a little over-restrictive.

### 3.2 Managerial Controls and Wireless Security
- **A — accurate.**
  - Policy table covers router, switch, VPN and wireless requirements correctly.
  - Separates permission (role) from proof (MFA), and notes that two passwords are one factor type.
  - Wireless review covers aim/power, beacons, MAC list, individual EAP logins, WPA3/AES-128 and WPS off.
  - Correctly notes that a hidden SSID may still beacon, and that WPS does no encryption (framework open point on 3.2.B.3).
  - Nit: the policy table says "restrict beacon announcements", but the framework's wording is "switched off".
- **B — accurate.**
  - Same four policies. Recognition-only boxes for split tunneling and EAP, with correct background.
  - WPA3/WPA/WEP/WPS table matches the scope rule.
  - Worked example maps each change to a 3.1 weakness, a nice link.
  - Nit: no caveat that beacon suppression or a hidden SSID is weak on real equipment.

### 3.3 Segmentation
- **A — accurate.**
  - VLAN, subnetting and screened subnet each answer a different design question. A notes that a subnet groups addresses while a VLAN is a switch boundary (a common-usage difference).
  - DMZ is ranked below the internal network.
  - Trace table shows the catalog → loans new request being denied, which is breach containment, with a "test from both sides" lesson.
  - Port-security limit is sized to the legitimate devices on the port.
- **B — accurate.**
  - The three methods and four benefits are correct, and the two-firewall-figure open point is handled honestly.
  - The flat vs segmented infected-laptop table is clear.
  - Port-security wording is reconciled with common usage.

### 3.4 Firewalls
- **A — accurate.**
  - Stateless, stateful and NGFW are told apart by the evidence each needs.
  - Separates logical ports from switch ports.
  - Explains direction relative to the protected area.
  - Requirement → 4 rules with the specific deny before the broader allow. A harmless packet is traced to its first matching rule (row 3), and swapping rows changes the outcome.
  - Covers the second internet link.
  - Notation `Deny inbound ALL ALL from ALL;` extends the loose notation and is explained.
- **B — accurate.**
  - Type table; first-match rule; port read as the destination port; /24 = 256 addresses.
  - Four packet traces (A–D); moving a rule leaves a dead rule.
  - Requirement → rules for the printer, with the redundant deny explained.
  - Placement includes the backup link.
  - Nit: packet A, a home patron at `203.0.113.140` reaching `10.42.5.10` directly, quietly implies address translation the course doesn't cover. Harmless.
  - Gate defect: the `203.0.113.x` addresses are unregistered (see Step 3).

### 3.5 Detecting Network Attacks
- **A — accurate.**
  - NIDS, NIPS and SIEM are told apart by what each does after detection, and the analyst decides.
  - IPS is filed as corrective (open point).
  - Threshold example at 80% and 60% with equality is arithmetically correct.
  - Detection-method table follows 3.5.C/D, with no evasion ranking between anomaly and hybrid. Each of three funding choices is justified by its trade-offs.
  - ARP log walkthrough; IoC table with all four kinds (900/50 = 18× correct; the 10:21 port/application mismatch).
  - MAC flooding, DNS and smurf evidence, evil twin and jamming are covered in prose, with a caveat about accidental noise.
  - Nit: *alert volume* and *port-application mismatch* are not flagged as working labels.
- **B — accurate.**
  - Tool table; threshold example at 90/60/30 is arithmetically correct and matches its SVG.
  - Method table correctly marks hybrid speed "not ranked by the course".
  - Two-segment trade-off justification.
  - Evidence table for all six named attacks, plus three log walkthroughs:
    - ARP with duplicate MAC;
    - MAC table 31 → 2,440 → 8,010 (sums correct);
    - smurf to `.255`;
    - IoCs, including a mismatch on TCP 53 and a DNS traffic drop.
  - The working labels are flagged correctly.
  - Nit: "Signature-based has … the most false negatives" goes slightly beyond 3.5.D.4, which says only "easiest to evade". Prefer that wording.

**Neither guide contradicts the framework index or the scope-boundary classification rules.**

## Step 5 — Scoring

| Criterion (weight) | A | B |
|---|---|---|
| Technical accuracy vs framework (30) | 28 | 27 |
| Acceptance criteria and coverage: EK map, worked example + ≥3 CY per topic, confusions as contrasts, packet trace, trade-off justification, terms, common-usage notes (20) | 18 | 19 |
| Teaching quality: worked examples, traces, walkthroughs, figures (20) | 16 | 19 |
| Check-yourself quality (10) | 9 | 8 |
| Gates at `d85d58b` (10) | 10 | 4 |
| Clean-room / registry hygiene (5) | 5 | 4 |
| Length and format fit (5) | 5 | 3 |
| **Total (100)** | **91** | **84** |

Without the registry failure (B with the one-line registry fix), B would score about 91–92, effectively a tie on content.

## Step 6 — Winner

**Winner: A (`ab2261b`).**
- It passes every gate at `d85d58b` as submitted, sits near the length target, and has no accuracy errors.
- Its framework-vs-practice nuance is the most careful of the two: the hidden-SSID beacon caveat, unknown-destination flooding, permission vs proof, and the DMZ-originated request.
- Its check-yourself questions test application rather than recall.

B is the more complete standalone textbook, but it fails `registry check` and one pytest against current main, and it runs well over the length target on 3.1 and 3.4. The margin is narrow. If the orchestrator prefers B, its one required correction is the registry entry or readdressing in B1 below.

## Step 7 — Corrections

**A (winner) — before merge (all minor):**
1. Flag *firewall bypass*, *alert volume* and *port-application mismatch* as working labels rather than course vocabulary (framework open point "3"). B's wording is a good model.
2. 3.2 policy table, wireless row: "restrict beacon announcements" → "switch off beacon frames". Keep the later hidden-SSID caveat.
3. 3.4 answer 3: say the new SSH rule can go anywhere above the final deny, e.g. just after row 2.
4. The PR body must list every place the guide notes a difference from common usage:
   - ARP tables on other devices;
   - broadcast-mode simplification;
   - subnet vs VLAN;
   - hidden SSID still beaconing;
   - WPS not encryption;
   - IPS filed as corrective;
   - relative detection comparisons;
   - the 3.1.C.3 skill caveat.

**B (if chosen):**
1. Required: register `203.0.113.128/25` in `study.address_blocks`, or readdress the 7 unregistered hits (lines 844/866/868/1342/1345×2/1365). The registry fix is verified green.
2. 3.5 confusions: "most false negatives" → "easiest to evade, so most prone to false negatives".
3. 3.2: add a one-line caveat that hiding the network name may not stop all beacons.
4. Optional: trim the key-term lists in 3.1 and 3.4 toward the length target.

## Step 8 — Ports into the winner

**From B into A:**
- The consolidated "Where the framework differs from common usage" table. It also satisfies the PR-listing criterion.
- B's working-label paragraph.
- The MAC address table surge walkthrough (31 → 2,440 → 8,010) and the smurf ICMP-to-`.255` log, as worked tables. A currently covers these in prose only.
- The DNS traffic-drop walkthrough.
- The requirement → rules printer exercise, including the "redundant but documents intent" deny.
- Self-contained ACL check questions: the swap trace and the /24 count.
- The NGFW-includes-stateful note in the stateful answer.
- The SVGs, as concepts. The threshold number line and the segment diagram would need redrawing for A's addressing (`10.42.20/30/40/50`) and A's four-event data, as own artwork under `study/assets/`.

**From A into B:**
- The hidden-SSID beacon caveat, and unknown-destination flooding with "encryption still protects contents".
- Permission vs proof of identity (VPN).
- The DMZ-originated catalog → loans denial as the breach-containment trace, with "test from both sides of a boundary".
- A's applied questions: the source-port-22 trap, the threshold recount, and the DMZ source group.
