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
