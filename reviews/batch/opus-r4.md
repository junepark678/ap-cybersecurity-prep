# Batch diversity review: Opus round 4 (rc-2)

## Header

- **Scope:** five-exam batch, cross-exam diversity (P19–P21), after the #103 reworks (Exam 2 Q2, Q34, Q59 and the Q11 explanation, #318; Exam 4 FRQ Part E, #319; Exam 5 FRQ Part A, #320).
- **Stage / round:** Opus, batch round 4.
- **Reviewer model:** claude-opus-5-5, ROOM-CLEAN.
- **Date:** 2026-12-20.
- **Commit reviewed:** `4ae8a70a1b2f6b0102d02e63b53c1beb90e96534` (`integrate/rc2`).

| Exam | exam_hash | frq_hash |
|---|---|---|
| exam-1 | `7d3b6ad14cf35c499437f7ed257237d6853c5c71550a30a268ee2eddbe16194c` | `1eed74a47d2015a66d2466a0a9a89bd3e66572365c7adc62aabe072c91da426d` |
| exam-2 | `7a8652e3a47de270aa307ef5c37484657221608a725375422848aed698353732` | `914727d928bb467b41002e6b2714d140756df405b2a7772c839f955da147e570` |
| exam-3 | `2652418e05098a1ae0589e3b49bfdb02387a3fcca9cc84f33f91fa778980acff` | `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61` |
| exam-4 | `1f57bd8fce6127d9e5de47a42ba27c1c85c1068b5984568c308a523efcbcec80` | `c857d3425464ae960a6c3e6c7d48fe99d086bc642c51f6f3a60b606e7d4dcc8c` |
| exam-5 | `e683eb07d2098a3f76c09fdbafbe8b0c5de8297910b533cc6a9efb7754045e0f` | `431fca0c2bfe1b7fb371a294ba50c9ab46287ef8a8d689743ce34b34728ab7ad` |

## P5 gate

- Compiled and rendered all five exams in the container (`render check: 0 failure(s)` for each).
- Each `exam_hash` above equals the hash on the latest Astra, Opus and Fable round in `reviews/exam-N/ledger.yaml` (Exam 1: Astra r12, Opus r8, Fable r6; Exam 2: Astra r10, Opus r7, Fable r3; Exam 3: Astra r12, Opus r7, Fable r4; Exam 4: Astra r10, Opus r6, Fable r5; Exam 5: Astra r13, Opus r8, Fable r6), all at overall 100.
- `uv run apcy council status exam-N`, N = 1–5: every stage (Astra, Opus, Fable) shows `satisfied: true`, no missing items, no whole-exam criteria due, no unresolved findings and no score below 100. For the Opus stage: Exam 1 8 rounds, Exam 2 7, Exam 3 7, Exam 4 6, Exam 5 8, all satisfied. Raw output is in `opus-r4-tools.txt`.
- Batch order: Astra batch round 6 cleared these five exam and hash pairs at 100 before this round (checked in `ledger.yaml` after my tables were saved).

## Blind re-solve

Solved from the rendered student booklets only, before opening any key, record, report or other brief, and committed as `reviews/batch/opus-r4-blind-solves.yaml` (commit `4efc6059`). Then compared with `build/exam-N/pdf/key.csv` and the scoring guidelines.

| Item | My blind answer | Key / guideline | Result |
|---|---|---|---|
| Exam 2 Q2 | C, counterfeit sign-in page (row 2 forged name-server record, row 3 form submitted at 203.0.113.105) | C | agree |
| Exam 2 Q11 | D, the inline NIPS detects and drops before delivery | D | agree |
| Exam 2 Q34 | C, low / low / low (2 unattended days < 4; 12 × $6 = $72 < $100; the $900 load is not taken) | C | agree |
| Exam 2 Q59 | B, `go-x` on `rwxrwxrwx` leaves `rwxrw-rw-`, so remove write from group and others | B | agree |
| Exam 4 E(i) | S5 row 6 (TCP 4443 to 203.0.113.146), rule 130, port field (4443 vs 443 in S6 row 7) | same | agree, 1/1 |
| Exam 4 E(ii) | Change rule 130's port to 443, keep its other fields; 110, 120, 190 unchanged | same | agree, 1/1 |
| Exam 4 E(iii) | Clock stays in sync through 10.54.0.1 (S5 rows 3 and 10, rule 120); 10.54.0.2 is not authorized, so keep the block | same | agree, 1/1 |
| Exam 5 A(i) | False alarm: rows 5–7 are mistyped TF-09072 with no suffix; row 9 accepts it | same | agree, 1/1 |
| Exam 5 A(ii) | SQL injection: TF-20418 complete after the fifth digit, then a single quote (row 2) | same | agree, 1/1 |
| Exam 5 A(iii) | stockwatch trigger on a rejected lookup with a suffix, fired by row 2; the decoy stays silent because rejected entries never reach a query | same | agree, 1/1 |
| Exam 5 A(iv) | The login can still update quantities on existing rows; the check kept the quote after TF-20418 (row 2) out of any query | same | agree, 1/1 |

All 11 agree, so there is no blind re-solve finding. The FRQ subparts score 7/7 before and after I read the guidelines.

## P20 LO × exam decision table

Built from every item record (`lo`, `ek`, `fingerprint`) and every FRQ part (`lo`, `fingerprint`) at this commit. Each cell lists the item or part id, then the decision (task shape and concept), then the evidence kind. The raw table, with each question sentence and EK, is in `opus-r4-tools.txt`. 79 LO rows, 92 absent cells, no LO absent from more than three exams, and 32 LOs present in all five exams, each tested with a different decision in each exam.

| LO | Exam 1 | Exam 2 | Exam 3 | Exam 4 | Exam 5 |
|---|---|---|---|---|---|
| 1.1.A | *absent* | Q14: infer information-elicitation (message-body) | Q11: compare deadline-versus-threat (scenario-fact) | *absent* | *absent* |
| 1.1.B | Q15: explain fear-driven-compliance (message-body) | *absent* | *absent* | Q56: predict compressed-deliberation (scenario-fact) | *absent* |
| 1.1.C | *absent* | *absent* | Q27: predict exposed-login-code (message-body) | *absent* | Q35: trace counterfeit-sign-in-loss (message-body) |
| 1.2.A | Q30: locate atypical-login-cluster (log-line) | Q23: compare guessing-warning-pattern (event-sequence) | *absent* | *absent* | *absent* |
| 1.2.B | FRQ A(ii): justify tailored-dictionary-guessing (incident-finding) | Q03: explain predictable-date-substitution (scenario-fact) | *absent* | Q08: infer dictionary-guess-source (scenario-fact) | *absent* |
| 1.2.C | Q05: choose unique-passphrase-storage (scenario-fact) | *absent* | Q28: evaluate code-sharing-residual-risk (policy-clause) | *absent* | Q36: compare personal-hints-and-second-factor (policy-clause) |
| 1.3.A | *absent* | *absent* | Q60: classify novel-tool-capability (scenario-fact) | *absent* | Q34: locate adversary-motivation (scenario-fact) |
| 1.3.B | Q25: predict jammed-wireless-availability (log-line) | *absent* | *absent* | Q44: classify beacon-survey-activity (message-body) | *absent* |
| 1.3.C | *absent* | Q51: trace vpn-observer-shift (diagram-element) | *absent* | Q45: choose trusted-name-and-data-sensitivity (policy-clause) | *absent* |
| 1.4.A | *absent* | Q05: predict fluent-message-trust (scenario-fact) | Q08: explain synthetic-voice-trust (scenario-fact) | Q26: infer polluted-training-sources (message-body) | *absent* |
| 1.4.B | Q17: apply-rule shared-secret-check (policy-clause) | *absent* | *absent* | Q25: choose independent-checks (message-body) | Q53: explain chatbot-disclosure-restraint (scenario-fact) |
| 1.5.A | Q39: evaluate proposed-access-restriction (config-setting) | Q31: predict unreviewed-detection-rule (message-body) | *absent* | *absent* | Q18: compare code-review-accountability (message-body) |
| 1.5.B | *absent* | *absent* | Q42: explain rapid-event-labeling (message-body) | Q01: evaluate automatic-response-delay (alert-detail) | Q22: infer event-volume-bottleneck (scenario-fact) |
| 2.1.A | Q16: classify authority-claim (message-body) | *absent* | Q29: infer fabricated-support-role (message-body) | *absent* | Q38: compare scarcity-versus-urgency-effects (message-body) |
| 2.1.B | *absent* | Q17: infer authorized-insider-status (message-body) | *absent* | Q27: locate cause-driven-motive (message-body) | Q10: compare organized-financial-motive (scenario-fact) |
| 2.1.C | *absent* | Q28: trace initial-foothold-sequence (log-line) | Q46: compare persistence-versus-movement (event-sequence) | *absent* | Q56: infer missing-activity-records (log-line) |
| 2.1.D | Q57: document risk-register-completeness (table-row) | Q07: compare adversary-capability-weight (scenario-fact) | *absent* | Q24: classify threatened-intangible-asset (scenario-fact) | Q33: translate annual-operational-loss-record (table-row) |
| 2.1.E | *absent* | Q42: evaluate retained-exposure (scenario-fact) | *absent* | Q60: compare activity-retirement-cost (scenario-fact) | *absent* |
| 2.1.F | *absent* | *absent* | Q18: explain corrective-versus-detective (scenario-fact) | Q35: classify control-type-and-function (config-setting) | *absent* |
| 2.1.G | Q43: predict surviving-access-barrier (policy-clause) | *absent* | Q24: choose complementary-controls (scenario-fact) | *absent* | *absent* |
| 2.2.A | Q18: classify discarded-record-recovery (scenario-fact) | *absent* | Q35: compare assisted-entry-awareness (log-line) | Q31: locate visual-observation-route (diagram-element) | Q01: infer duplicated-badge-activity (event-sequence) |
| 2.2.B | Q49: trace single-power-dependency (diagram-element) | Q19: explain physical-copy-exposure (message-body) | *absent* | Q33: prioritize outage-severity (table-row) | *absent* |
| 2.2.C | Q40: document open-records-room-rating (message-body) | Q34: apply-rule unlikely-low-value-loss (scenario-fact) | Q55: evaluate secondary-access-foothold (diagram-element) | Q51: justify uncontrolled-entry-rating (scenario-fact) | Q47: compare indirect-physical-risk (table-row) |
| 2.3.A | *absent* | Q53: classify clean-desk-requirement (scenario-fact) | Q30: locate badge-training-objective (scenario-fact) | *absent* | *absent* |
| 2.3.B | Q41: choose badge-and-cabinet-layers (policy-clause) | Q15: prioritize perimeter-and-entry-barriers (diagram-element) | Q36: explain single-person-passage (log-line) | Q34: compare standby-power-coverage (table-row) | Q25: evaluate removable-device-controls (scenario-fact) |
| 2.4.A | Q42: explain guard-intervention-cue (message-body) | *absent* | Q10: infer motion-sensor-purpose (scenario-fact) | Q50: locate recorded-camera-coverage (diagram-element) | Q02: classify personnel-reporting (scenario-fact) |
| 2.4.B | Q23: choose tamper-resistant-sightline (diagram-element) | Q37: evaluate hallway-nuisance-alarms (diagram-element) | *absent* | Q36: apply-rule guard-coverage-plan (table-row) | Q16: locate stationary-guard-at-vestibule-chokepoint (diagram-element) |
| 2.4.C | Q35: compare abnormal-door-dwell (log-line) | Q06: infer motion-alert-corroboration (alert-detail) | Q34: trace camera-route-reconstruction (event-sequence) | *absent* | Q08: apply-rule closed-zone-breaker-tampering (log-line) |
| 3.1.A | Q22: trace flooded-switch-broadcast-capture (scenario-fact) | Q02: classify misdirected-name-record (log-line) | Q26: infer broadcast-denial-signal (log-line) | Q58: explain false-address-binding (diagram-element) | Q39: predict broadcast-exposure (scenario-fact) |
| 3.1.B | Q32: trace unfiltered-disruption-route (table-row) | Q33: evaluate exposed-switch-risk (message-body) | Q31: explain unauthorized-access-point-path (diagram-element) | Q46: trace exposed-wireless-payload (message-body) | Q26: predict peer-device-reach (event-sequence) |
| 3.1.C | Q31: document low-yield-network-exposure (scenario-fact) | Q10: evaluate traffic-integrity-rating (table-row) | Q52: justify scanner-disclosure-record (table-row) | Q30: document service-interruption-risk (log-line) | Q09: compare critical-segment-spillover (diagram-element) |
| 3.2.A | *absent* | Q32: apply-rule port-security-record (policy-clause) | Q48: classify remote-tunnel-policy (scenario-fact) | Q49: locate wireless-policy-scope (scenario-fact) | Q24: explain router-account-policy (policy-clause) |
| 3.2.B | Q38: apply-rule wireless-encryption-upgrade (scenario-fact) | Q27: choose signal-footprint-adjustment (diagram-element)<br>FRQ D(i): choose wireless-policy-and-encryption (policy-clause) | Q50: compare beacon-and-protection-settings (config-setting) | *absent* | *absent* |
| 3.3.A | Q19: classify screened-subnet-role (diagram-element) | Q08: choose virtual-lan-recognition (scenario-fact)<br>FRQ D(iii): locate separated-control-segment (diagram-element) | Q13: locate screened-zone-between-public-and-private-networks (diagram-element) | Q04: compare public-zone-versus-internal-segment (scenario-fact) | Q03: compare largest-subnet-sets-breach-reach (diagram-element) |
| 3.3.B | Q47: choose isolation-and-zone-policy (diagram-element) | FRQ D(ii): predict sensor-zone-isolation (diagram-element) | Q33: predict restricted-cross-zone-impact (scenario-fact) | Q32: explain switch-port-limit (config-setting) | Q21: compare distinct-zone-safeguards (scenario-fact) |
| 3.4.A | Q13: explain connection-state-awareness (message-body) | *absent* | *absent* | Q19: compare return-traffic-treatment (table-row) | Q48: locate application-inspection-capability (scenario-fact) |
| 3.4.B | Q33: apply-rule outbound-service-decision (table-row) | Q54: predict protocol-mismatched-outbound-deny (config-setting) | Q15: infer source-address-and-action-match (table-row) | *absent* | Q30: evaluate redundant-rule-under-wider-deny (config-setting) |
| 3.4.C | *absent* | Q60: choose all-internet-boundaries (scenario-fact) | Q58: prioritize independent-zone-filters (diagram-element) | *absent* | Q12: locate uncovered-egress-path (diagram-element) |
| 3.4.D | Q34: choose server-port-inbound-exception (config-setting) | Q01: apply-rule explicit-final-denial (table-row) | *absent* | Q38: justify required-source-boundary (config-setting) | *absent* |
| 3.5.A | Q11: explain multi-device-correlation (log-line) | Q11: explain inline-automatic-blocking (scenario-fact) | Q40: locate passive-sensor-cannot-stop-attempts (log-line) | Q15: infer network-record-origin (scenario-fact) | Q46: compare sensor-and-blocker-events (log-line) |
| 3.5.B | Q26: evaluate model-cutoff-misses (alert-detail) | Q56: explain high-volume-event-sorting (alert-detail) | Q23: infer maliciousness-probability (alert-detail) | Q52: choose lowered-alarm-threshold (alert-detail) | Q58: apply-rule model-score-interpretation (log-line) |
| 3.5.C | Q45: evaluate clean-traffic-baseline (table-row) | Q47: choose hybrid-monitoring-for-critical-service (scenario-fact) | Q07: prioritize peak-traffic-monitor-with-current-signatures (scenario-fact) | Q10: justify novel-threat-resource-fit (scenario-fact) | Q28: apply-rule baseline-suitability (log-line) |
| 3.5.D | Q02: predict investigation-fatigue (scenario-fact) | Q36: evaluate service-loss-after-a-missed-attack (log-line) | Q56: evaluate detector-cost-claim (scenario-fact) | Q06: infer traffic-volume-behind-network-detection-lag (scenario-fact) | Q14: prioritize alert-workload-reduction (table-row) |
| 3.5.E | Q24: infer look-alike-broadcast-triangulation (log-line) | Q16: trace switch-address-surge (event-sequence)<br>FRQ A(i): classify wireless-jamming (event-sequence)<br>FRQ A(ii): choose interference-confirmation (diagram-element) | Q51: locate deceptive-network-name (table-row) | Q39: justify redirection-record-check (log-line)<br>FRQ A(i): compare evil-twin (cross-source-match)<br>FRQ A(ii): locate persistent-impersonation-signal-across-scans (event-sequence)<br>FRQ A(iii): choose repeated-radio-surveys (table-row) | Q27: evaluate unusual-internal-scan (alert-detail) |
| 4.1.A | Q44: classify embedded-controller-exposure (scenario-fact) | Q55: infer shared-service-role (scenario-fact) | *absent* | Q48: compare handheld-computing-role (diagram-element) | Q49: locate connected-appliance-role (table-row) |
| 4.1.B | Q01: trace self-propagating-malware (log-line)<br>FRQ E(i): classify ransomware (alert-detail) | Q57: classify memory-resident-threat (command-output) | Q53: compare conditional-trigger-versus-concealed-control (scenario-fact)<br>FRQ C(i): classify trojan (cross-source-match) | *absent* | Q05: locate disguised-software-indicator (log-line) |
| 4.1.C | *absent* | Q39: infer unpatched-system-route (table-row) | Q49: trace removable-media-autorun (log-line) | Q42: infer firmware-configuration-risk (scenario-fact) | Q11: compare unfiltered-service-access (command-output) |
| 4.1.D | Q21: document remote-device-risk (table-row) | Q40: evaluate essential-node-likelihood (config-setting) | Q03: apply-rule limited-device-damage (scenario-fact) | Q09: infer storage-extortion-severity (log-line) | Q17: compare sensitive-endpoint-rating (scenario-fact) |
| 4.2.A | Q10: compare salted-verification-outcomes (crypto-parameter) | Q21: choose retired-hash-replacement (crypto-parameter) | Q54: explain repeatable-digest-length (scenario-fact) | Q54: explain deprecated-digest-collision-weakness (policy-clause)<br>FRQ B(iii): prioritize salt-and-length-controls (crypto-parameter)<br>FRQ B(iv): explain stored-verifier-purpose (crypto-parameter) | Q31: compare collision-risk-conditions (scenario-fact)<br>FRQ B(iii): predict distinct-salts-equal-passwords-different-digests (incident-finding) |
| 4.2.B | Q28: compare service-lockout-limits (scenario-fact) | Q44: predict reuse-across-accounts (log-line)<br>FRQ C(i): compare credential-stuffing (cross-source-match) | Q09: compare relative-risk-of-unchanged-factory-logins (log-line)<br>FRQ B(i): infer password-spraying (event-sequence) | Q37: evaluate account-risk-across-a-confirmed-password-spray (event-sequence)<br>FRQ B(i): infer offline-dictionary-attack (incident-finding) | Q37: evaluate password-only-rights (message-body)<br>FRQ B(i): classify rainbow-table-attack (crypto-parameter) |
| 4.2.C | Q37: evaluate pre-access-identity-checks-under-recall-and-copying-constraints (scenario-fact)<br>FRQ B(ii): choose second-factor-and-throttling (policy-clause) | Q30: compare possession-and-biometric-pair (scenario-fact)<br>FRQ C(iii): explain independent-proof-of-possession (cross-source-match) | *absent* | *absent* | Q15: predict changed-location-acceptance (scenario-fact) |
| 4.2.D | Q08: apply-rule lockout-threshold (table-row)<br>FRQ B(i): explain temporary-lockout-purpose (policy-clause)<br>FRQ B(ii): choose second-factor-and-throttling (policy-clause) | Q24: choose history-window-setting (log-line) | Q14: evaluate length-and-complexity-policy (config-setting) | Q21: predict predictable-replacements-under-mandatory-expiry (config-setting)<br>FRQ B(iii): prioritize salt-and-length-controls (crypto-parameter) | Q41: document minimum-length-compliance (scenario-fact)<br>FRQ B(ii): document exposed-account-reset-policy (incident-finding) |
| 4.3.A | *absent* | Q18: classify peripheral-use-policy (policy-clause) | Q06: apply-rule managed-installation-request (message-body)<br>FRQ A(i): locate installation-approval-boundary (policy-clause)<br>FRQ A(ii): compare unapproved-plugin-impact (event-sequence)<br>FRQ C(iii): explain approval-plus-scanning (policy-clause) | Q55: document password-policy-revision (policy-clause) | *absent* |
| 4.3.B | Q54: explain removal-deletes-confirmed-malicious-file (scenario-fact)<br>FRQ E(iv): explain containment-by-quarantine (alert-detail) | *absent* | Q22: choose known-malware-containment (scenario-fact)<br>FRQ C(iii): explain approval-plus-scanning (policy-clause) | Q29: infer matching-signature-evidence (scenario-fact) | *absent* |
| 4.3.C | *absent* | Q41: choose os-and-application-updates (config-setting) | *absent* | Q40: document security-update-status (command-output) | Q13: evaluate update-coverage-gap (log-line) |
| 4.3.D | Q50: apply-rule unauthorized-transfer-filter (config-setting)<br>FRQ D(i): apply-rule shadowed-deny (config-setting)<br>FRQ D(ii): document reorder-shadowed-host-denial (table-row)<br>FRQ D(iii): predict retained-printer-access (log-line) | FRQ B(i): compare overbroad-source-range (table-row)<br>FRQ B(ii): justify restrict-to-maintenance-range (config-setting) | Q39: document local-acl-placement-for-internal-traffic (table-row)<br>FRQ E(i): trace reversed-filter-direction (log-line)<br>FRQ E(ii): explain export-limiting-effect (event-sequence)<br>FRQ E(iii): document outbound-protocol-constraint (config-setting)<br>FRQ E(iv): apply-rule unaffected-render-traffic (table-row) | FRQ E(i): locate incorrect-service-port (cross-source-match)<br>FRQ E(ii): construct approved-destination-service (table-row)<br>FRQ E(iii): predict unlisted-time-server-rejection (table-row) | Q50: choose service-specific-source-filter (table-row)<br>FRQ C(i): trace missing-allow-before-default-deny (cross-source-match)<br>FRQ C(ii): choose limited-stockroom-exception (cross-source-match) |
| 4.4.A | Q03: trace prior-process-events (event-sequence)<br>Q48: locate unexpected-service-entry (command-output)<br>FRQ E(i): classify ransomware (alert-detail)<br>FRQ E(ii): trace mass-file-change-timeline (event-sequence) | Q26: infer elevated-access-trail (event-sequence) | Q32: compare known-malware-digest (crypto-parameter)<br>FRQ B(ii): choose multi-account-activity-monitor (log-line)<br>FRQ C(i): classify trojan (cross-source-match)<br>FRQ C(ii): locate unexpected-background-process (log-line) | Q03: apply-rule system-event-indicator (log-line) | Q40: infer expected-behavior-indicator (log-line) |
| 4.4.B | Q14: choose per-device-licence-coverage (scenario-fact) | Q52: evaluate detector-fit-under-cpu-and-memory-limits (scenario-fact) | Q47: prioritize sensitive-endpoint-pair (table-row) | Q11: compare central-alerting-budget (table-row) | Q51: justify limited-local-capacity (table-row) |
| 4.4.C | Q12: apply-rule endpoint-scan-latency-against-alert-deadline (table-row) | Q12: explain late-interception-value (scenario-fact) | Q01: evaluate resource-contention (scenario-fact)<br>Q12: predict signature-evasion-gap (log-line) | Q22: infer low-false-alarm-profile (scenario-fact) | Q54: prioritize preventable-loss-after-perimeter-bypass (scenario-fact) |
| 4.4.D | Q59: infer distributed-source-spray-scope (log-line)<br>FRQ A(i): classify online-password-testing (event-sequence)<br>FRQ A(ii): justify tailored-dictionary-guessing (incident-finding) | Q25: locate successful-login-outside-stated-hours (log-line)<br>FRQ C(i): compare credential-stuffing (cross-source-match)<br>FRQ C(ii): locate anomalous-session-origin (event-sequence) | Q25: evaluate lockout-paced-account-failures (event-sequence)<br>FRQ B(i): infer password-spraying (event-sequence)<br>FRQ B(ii): choose multi-account-activity-monitor (log-line) | Q14: compare default-login-burst (event-sequence)<br>Q53: explain suspicious-origin-predating-reported-exposure (message-body)<br>FRQ B(ii): justify absence-of-login-attempts (incident-finding) | Q32: justify logged-use-after-hash-exposure (alert-detail)<br>FRQ B(ii): document exposed-account-reset-policy (incident-finding) |
| 5.1.A | Q51: evaluate shared-edit-disruption (log-line) | Q22: predict unencrypted-media-theft (scenario-fact) | Q20: trace unauthorized-edit-path (permission-bits) | Q13: explain excessive-administrator-reach (scenario-fact) | Q06: infer illicit-read-severity (log-line) |
| 5.1.B | Q46: trace excess-input-damage (scenario-fact) | Q09: infer persistent-script-effect (log-line) | Q44: trace unchecked-input-boundary (policy-clause) | Q17: evaluate repeated-viewer-exposure (event-sequence) | Q19: infer input-trust-assumption (message-body) |
| 5.1.C | Q09: evaluate sensitive-record-loss (scenario-fact) | Q49: document restricted-data-risk (message-body) | Q05: apply-rule low-sensitivity-file-rating (scenario-fact) | Q23: translate data-integrity-risk-record (table-row) | Q52: justify regulated-file-loss (scenario-fact) |
| 5.2.A | Q20: choose lifecycle-protection-pair (scenario-fact) | Q48: explain handling-label-purpose (policy-clause) | *absent* | Q20: classify sensitive-record-class (scenario-fact) | *absent* |
| 5.2.B | *absent* | Q13: explain key-management-policy (scenario-fact) | Q16: classify web-protection-scope (scenario-fact) | *absent* | *absent* |
| 5.2.C | Q29: evaluate restricted-role-bundle (scenario-fact) | FRQ E(ii): locate least-privilege-bound (policy-clause) | Q41: apply-rule confidentiality-level-decision (table-row) | Q43: infer discretionary-owner-authority (scenario-fact)<br>FRQ D(ii): document custody-review-record (access-matrix) | Q60: document rule-based-operation-condition (config-setting)<br>FRQ A(iv): explain input-check-and-restricted-role (policy-clause)<br>FRQ E(i): classify inventory-role-assignment (policy-clause)<br>FRQ E(ii): compare application-versus-file-authority (table-row) |
| 5.2.D | Q07: infer effective-group-access (permission-bits)<br>FRQ C(i): locate public-edit-exposure (permission-bits)<br>FRQ C(ii): predict queue-integrity-after-restriction (policy-clause)<br>FRQ C(iii): construct remove-other-write (permission-bits) | Q59: apply-rule symbolic-execute-removal (permission-bits)<br>FRQ E(i): apply-rule technician-group-membership (access-matrix)<br>FRQ E(iii): construct numeric-calibration-mode (policy-clause)<br>FRQ E(iv): infer retained-owner-editing (table-row) | Q19: predict proposed-mode-outcome (permission-bits)<br>FRQ D(i): justify missing-script-right (permission-bits)<br>FRQ D(ii): construct grant-owner-execute (cross-source-match)<br>FRQ D(iii): compare unchanged-group-rights (permission-bits) | Q02: locate extended-permission-indicator (permission-bits)<br>FRQ C(i): compare excess-private-key-readers (access-matrix)<br>FRQ C(ii): construct owner-only-key-file (access-matrix) | Q45: compare authorized-writer-class (command-output)<br>FRQ D(i): evaluate stock-edit-access-gap (permission-bits)<br>FRQ D(ii): apply-rule add-group-write (access-matrix)<br>FRQ D(iii): justify unchanged-outsider-access (policy-clause) |
| 5.3.A | Q27: classify ciphertext-state (scenario-fact) | Q20: compare shared-key-search-effort (scenario-fact) | *absent* | Q28: choose shared-secret-handling (scenario-fact) | Q23: explain chunk-processing-characteristic (scenario-fact) |
| 5.3.B | Q06: apply-rule select-file-decryption-operation (command-output) | Q04: compare invariant-block-size (crypto-parameter) | Q59: explain stored-file-aes (scenario-fact) | Q59: trace password-consistency-across-file-operations (command-output) | Q42: locate symmetric-tool-recognition (command-output) |
| 5.4.A | Q36: explain public-encryption-role (scenario-fact) | Q43: choose private-key-custody (scenario-fact) | *absent* | FRQ D(i): explain protected-recipient-secret (policy-clause) | Q07: infer recipient-key-requirement (scenario-fact) |
| 5.4.B | Q55: calculate binary-keyspace (scenario-fact) | *absent* | Q57: evaluate same-algorithm-strength (crypto-parameter) | Q47: infer key-length-from-average-guesses (scenario-fact) | Q04: predict hardware-speed-and-key-choice (scenario-fact) |
| 5.4.C | *absent* | Q35: locate public-export-artifact (command-output) | Q02: classify asymmetric-family-recognition (scenario-fact) | Q07: apply-rule decryption-key-selection (command-output) | *absent* |
| 5.5.A | *absent* | Q38: evaluate vendor-accountability (scenario-fact) | Q04: choose protective-initial-settings (config-setting) | *absent* | Q20: evaluate development-stage-safeguards (policy-clause) |
| 5.5.B | Q56: explain data-entry-checks (scenario-fact) | *absent* | Q43: evaluate unsafe-character-filtering (message-body) | Q41: predict rejected-untrusted-data (scenario-fact) | Q57: apply-rule boundary-validation-change (config-setting)<br>FRQ A(iv): explain input-check-and-restricted-role (policy-clause) |
| 5.6.A | Q52: locate audit-attribution (log-line) | Q45: explain why-decoy-access-is-unusual (scenario-fact) | Q37: infer digest-inventory-signal (log-line) | Q18: trace audit-sequence-for-submission (event-sequence) | Q59: predict which-file-event-triggers-decoy-alert (scenario-fact)<br>FRQ A(iii): choose live-query-event-review (event-sequence) |
| 5.6.B | Q58: apply-rule monitoring-gaps-across-regulated-data-classes (scenario-fact)<br>FRQ E(iii): prioritize queue-integrity-monitor (policy-clause) | Q50: choose classification-led-monitoring (policy-clause) | Q21: evaluate transfer-monitoring-across-staff-file-owners (command-output) | Q12: compare closer-monitoring-for-sensitive-data (scenario-fact) | Q55: justify affordable-integrity-monitoring (scenario-fact) |
| 5.6.C | Q53: predict unchanged-copy-blind-spot (alert-detail) | Q58: compare live-and-late-alerts (log-line) | Q45: explain immediate-review-benefit (message-body) | Q05: infer decoy-notification-timing (log-line) | Q44: evaluate retrospective-review-limit (command-output)<br>FRQ A(iii): choose live-query-event-review (event-sequence) |
| 5.6.D | Q60: compare baseline-digest-mismatch (command-output) | Q46: locate modified-release-file (table-row) | Q38: locate missing-sha256-option-mismatch (command-output) | Q57: choose matching-digest-utility (command-output) | Q43: trace change-window-between-last-match-and-first-mismatch (crypto-parameter) |
| 5.6.E | Q04: locate excessive-request-length (log-line) | Q29: trace suspicious-query-field (event-sequence) | Q17: compare abnormal-path-evidence (log-line) | Q16: infer client-script-alert (alert-detail) | Q29: evaluate oversized-cookie-report-claim (alert-detail)<br>FRQ A(i): evaluate count-alert-on-entry-mistakes (log-line)<br>FRQ A(ii): infer sql-injection (cross-source-match) |

## P21 FRQ matrix

Built from `exams/exam-N/frq.yaml` and `build/exam-N/hashes.json` at this commit (raw data in `opus-r4-tools.txt`). Kinds: L log, T table, M mixed. "Source kinds to parts" lists the kinds of the sources each part's evidence rows cite.

| Exam and hash | Device | Source kinds in order | Split | Source kinds to parts | Password-attack variant | Second attack | Firewall failure | Permission task | Write command |
|---|---|---|---|---|---|---|---|---|---|
| exam-1 `7d3b6ad14cf3` | station print server | L T T L T L | 2/2/3/3/4 (R3) | A: L+T · B: L+T · C: T · D: T+L · E: T+L | online guessing from a tailored word list (A) | ransomware (E) | shadowed deny: a general allow sits above a host deny (D) | remove others' write from a queue file (C) | `chmod o-w release.csv` |
| exam-2 `7a8652e3a47d` | orchard sensor gateway | M L T L T T | 2/2/3/3/4 (R3) | A: M+L · B: M+T · C: L+T · D: M · E: M+T | credential stuffing (C) | wireless jamming (A) | allow with an overbroad source range (B) | exact numeric mode so the group reads only and others get nothing (E) | `chmod 640 calibration.csv` |
| exam-3 `2652418e0509` | animation render workstation | T T L L T L | 2/2/3/3/4 (R3) | A: T+L · B: L · C: T+L · D: T+T · E: T+T+L | password spraying (B) | trojan (C) | rule with the wrong direction misses outbound traffic (E) | grant the owner execute only (D) | `chmod u+x render.sh` |
| exam-4 `1f57bd8fce61` | field survey laptop | L T T T L T | 3/4/2/2/3 | A: L+T · B: T · C: T · D: T · E: L+T | offline dictionary attack, digests computed during the run (B) | evil twin (A) | allow carries the wrong service port: it admits 4443 and leaves the 443 upload to the final deny (E) | owner-only private key, group and others lose read (C) | `chmod 600 survey.key` |
| exam-5 `e683eb07d209` | stockroom database host | T L T T T L | 4/3/2/3/2 | A: T+L · B: T · C: T+T+L · D: T+T · E: T+T | rainbow table, an index built before the theft (B) | SQL injection (A) | missing allow: a newly authorized source falls to the default deny (C) | add group write, others stay empty (D) | `chmod 660 orders.csv` |

Collision checks:

- **Device, second attack, firewall failure and permission task:** all five differ in every column. The reworked Exam 4 failure (a mis-set port on an allow) differs from Exam 2's overbroad source range: Exam 4's wrong value both admits an unlisted service and drops the required one, and the field is the port, not the source scope. The reworked Exam 5 second attack (SQL injection) appears in no other FRQ.
- **Password-attack variant:** the five differ. Exam 1 (online, tailored list) and Exam 4 (offline, published list hashed during the run) share only the word "dictionary". Each turns on a different axis: online versus offline in Exam 1, computed during the run versus precomputed in Exam 4. Exam 5's precomputed index is the complement of Exam 4's.
- **Split:** Exams 1–3 use the planned R3 split. Exams 4 and 5 use 3/4/2/2/3 and 4/3/2/3/2: they differ from each other and from the R3 split.
- **Source kinds to parts:** no exam repeats another's whole mapping. Exam 4 and Exam 5 match on Part A (log + table) and Part B (table only), but C, D and E differ.
- **Write command:** `chmod` in every exam, as expected. The permission tasks differ (o-w, exact 640, u+x, 600, 660).
- **Scenario settings, namespaces, key grids, set layouts, reading load and difficulty:** `apcy dupes` reports 0 failing, 0 waived and 0 leak candidates over 300 items and 70 FRQ parts. `apcy keys check --complete` and `apcy blueprint conform --complete` pass on all five exams, so the key grids, reading load and difficulty limits hold. Each exam uses its own organizations (Elmloop, Dewbasket/Oatspire/Cinderbay/Russetwheel/Spiralfin/Reedmarsh, Thorncap/Firline/Highreed, Cairnpath/Spindlevale/Fernpocket/Marblebrook, Tallyfern/Rivermint/Slatebird/Bricklace/Goldfinch Bay).


**Order of work.** I solved the eleven items blind and committed the answers (`4efc6059`). Then I compared them with the keys, built the P20 table and P21 matrix from the records, and judged the pairs below. I committed the tables (`5024e19c`) before I opened any earlier batch report, `disputes.md` or any per-exam report. The pair judgments below were formed before that reading. Afterwards I added the history rulings and the coverage.

## Flagged pairs

I masked names, numbers, addresses and option order. Then I compared each reworked cell with every cell under the same LO, and FRQ parts with MCQs, that asks for a decision from the same kind of evidence.

### Exam 2 Q34 (2.2.C.4) against the risk-rating cells

**No repeat.**

- **Q34's decision.** Q34 applies two printed cutoffs: it counts only unescorted days (2 < 4) and prices the removable stock (12 × $6 = $72 < $100). It ignores the $900 kiln load as a dependent asset that is not taken. Then it supplies from EK 2.2.C.4 the overall rating that the stem does not define: unlikely plus low value gives low. A, with moderate overall, is the 2.2.C.3 foothold reading, which the facts exclude.
- **Exam 1 Q40 (2.2.C.1–2).** It shares only the answer format: likelihood, impact and overall risk with a reason. Its decision is that an open records room with readable deeds and no sign-in is high/severe/high. Its distractors test whether a catalog login or a vault removal step really protects the paper. It has no cutoffs, no counting and no low outcome. Fable round 3 on Exam 2 asked the batch stage to look at this pair again. Different EK, evidence (an inspection report against stated cutoffs) and direction.
- **Exam 2 Q49 (5.1.C.3).** This is in-exam, not batch. Its excerpt supplies a combination rule, and the deciding facts are excess read rights, monthly opportunity and moderate harm. It is a different scale and a different object.
- **The rest of 2.2.C.** E3 Q55 traces which onward edit is reachable through checks. E4 Q51 picks the time and dial that justify keeping a high rating. E5 Q47 raises a low-value device to moderate because it gives onward access (2.2.C.3). Q47 is the closest: it is the mirror case of Q34's distractor A. But Q47 compares two devices that differ only in onward access, while Q34 has one asset, two numeric cutoffs and no onward route. The decisions differ.
- **Low-risk entries on other LOs.** E1 Q31 (3.1.C) rates a flaw low because few people can trigger it and a one-second delay costs little. E3 Q03 (4.1.D.4) chooses the impact note that supports low. E3 Q05 (5.1.C.4) chooses the file that is both rarely read and harmless. They share the generic idea that unlikely plus little harm gives low, but on other LOs. None counts supervised days or prices what can be taken. Under P20 these are different rows, and the evidence differs.

### Exam 2 Q59 (5.2.D.5, 5.2.D.7) against the 5.2.D cells and the FRQ permission parts

**No repeat.**

- **Q59's decision.** Q59 applies a completed symbolic `go-x` to `rwxrwxrwx` with no fresh listing (777 → 766). It then records the change still needed against a requirement (744): group and others keep write. The point is that a minus removes only the named bit, and that both classes still need fixing (C fixes only the group).
- **Section I 5.2.D.** E1 Q07 reads one member's access to two files. E3 Q19 reports the group triplet before and after a proposed numeric `754`, with no requirement left to meet. E4 Q02 picks `getfacl` for the `+` file. E5 Q45 reads which classes the current bits let write.
- **FRQ permission parts.** None derives a remaining repair from a symbolic change already made. Exam 1 C finds a public write bit and writes `o-w`. Exam 2 E is in-exam: membership, `640` and owner retention. Exam 3 D finds missing execute and writes `u+x`. Exam 4 C lists every non-owner reader and writes `600`. Exam 5 D finds a missing group write and writes `660`.
- **Closest pair: Exam 1 C.** Both cells remove write from non-owner classes. But Exam 1 C(i) locates the bit in a static listing and C(iii) constructs `o-w`. Q59 has to evaluate someone else's symbolic command, find two classes still writable and choose the follow-up. Different evidence (a before-and-after command against a listing) and direction (residual against construct).

### Exam 2 Q2 (3.1.A.3) against the 1.1, 1.2 and spoofing cells

**No repeat.**

- **Q2's decision.** Q2 links a forged name-server record (row 2) to where the browser submitted the form (row 3) and names the route: a counterfeit sign-in page.
- **Exam 5 Q35 (1.1.C.3).** This is the only other cell whose answer involves a counterfeit sign-in page. Its report states outright that the page belonged to an outsider and asks which loss follows. Q2 asks the student to infer the counterfeit page from DNS records, and the loss is not in question. Different LO, evidence (log against narrative report) and decision (route against consequence).
- **The other cells.** 1.1.A, 1.1.B and 1.1.C ask for the information requested, the pressure tactic or which service is likelier to be misused. 1.2.A and 1.2.B ask for failure-rate patterns, personal predictability and dictionary sources. In 3.1.A, E1 Q22 covers flooding, E3 Q26 smurf timeouts, E4 Q58 an ARP binding and E5 Q39 broadcast exposure. E4 Q39 (3.5.E.5) only justifies checking for DNS poisoning from a traffic drop. The look-alike radio cells (E1 Q24, E3 Q51, E4 A) use signal strength, a name or identifiers. No other cell follows a changed site address to a form submission.

### Exam 2 Q11 (explanation sentence only)

**Unchanged decision.** It asks whether an inline NIPS needs separate equipment to detect and drop. E3 Q40 finds a passive sensor's mode row. E5 Q46 attributes a block among paired NIDS and NIPS alerts (batch-opus-r1-11 stays fixed).

### Exam 4 FRQ Part E against the 4.3.D cells

**No repeat.**

- **Part E's decisions.** E(i) finds the allowed connection that the required-service list does not authorize and names the rule and the field that departs from policy (the port). E(ii) corrects the table so that it allows exactly the three services. The fix also restores the 443 upload that the final deny was blocking. E(iii) predicts that time sync continues through the listed server and rules that the block of the unlisted server is intended.
- **Exam 2 Q54 (3.4.B.2).** It picks the packet that a protocol-mismatched deny fails to stop among overlapping ranges. There is no wrong allow and no required-service list.
- **Exam 1.** D(i–ii) traces a specific deny shadowed by a broad allow and reorders it. D(iii) inserts a deny and traces two protocols. Q50 revokes FTP to one server while keeping web. In Exam 4 nothing is shadowed and no service is revoked.
- **Exam 2 B (closest pair).** Both B(ii) and E(ii) edit one field of one existing allow in place. B narrows an overbroad source range for a hypothetical tablet: one field is too wide. E's port holds the wrong value: it admits an unlisted port and leaves the required one to the deny, and the whole resulting table is scored. The field, the failure mode and the evidence differ (a single proposed request against cross-matched log rows and a service list). Fable round 4 on Exam 4 recorded the same comparison.
- **Exam 3 E(iii) and E5 C.** Exam 3 E(iii) chooses a protocol so that a new top deny spares same-port UDP. Exam 5 C(i–ii) traces a needed packet to the default deny and adds a single-source allow. E(iii) is the inverse of Exam 5 C: a blocked packet that should stay blocked. But Exam 5 C asks the student to add an allow for an authorized source, while E(iii) asks for a prediction from another allowed path and a judgment against the list. Different decisions.
- **Exam 3 Q39 and Exam 5 Q50.** Exam 3 Q39 places a local ACL. Exam 5 Q50 assigns port and protocol per source. Neither overlaps Part E.

### Exam 5 FRQ Part A against the 5.6.E, 5.6.A, 5.6.C and 5.5.B cells

**No repeat.**

- **A(i), 5.6.E: is a count alert an attack?** The student decides from entry contents: mistyped numbers with no suffix. No other cell asks for a false-alarm determination from what rejected entries contain. E1 Q04 locates an overlong URL. E3 Q17 compares paths. E4 Q16 interprets a script alert. E5 Q29 limits a report claim about a cookie. E4 Q22 (4.4.C.3) is given a low-false-alarm profile. E3 B(ii) (4.4.A and 4.4.D) is told to ignore single-user retries, but it states that as a design constraint and does not ask for a judgment.
- **A(ii), 5.6.E.1 against Exam 2 Q29.** Both rest on the same EK: SQL tokens in a data field. Exam 2 Q29 supplies the hypothesis and asks which request and field carries a keyword. The trick is joining field order across services and excluding the application's own template words. A(ii) asks the student to name the attack and to split a complete valid part number (S1 row 2) from the appended text. The appended text can be punctuation (`'`, `--`) as well as keywords. The two cells share the words FROM and WHERE but not the trick: field attribution against format boundary. This is the closest Part A pair. It is distinct.
- **A(iii), 5.6.A and 5.6.C.3: which addition would have warned?** The student chooses a stockwatch trigger and explains why a decoy row stays silent: a rejected lookup never reaches a query. EK 5.6.C.3 has two halves. Exam 1 Q53 tests the digest half: an unchanged copy is invisible to a digest check, together with a destination-scoped transfer monitor. A(iii) tests the decoy half: a decoy misses activity that never touches it. The halves are complementary, not repeated. Exam 5 Q59 (5.6.A.2) is in-exam: it decides which file is the honeypot and that a preview, not a listing, opens it. A(iii) needs the application pipeline instead. Exam 2 Q45 explains why opening a decoy is unusual. Exam 4 Q05 pairs openings with alert receipts for timing. Exam 2 Q58, Exam 3 Q45 and Exam 5 Q44 judge timing. Exam 3 B(ii) also designs a trigger, but it must group by source and exclude one user's retries. A(iii) accepts any trigger that fires on a bayops row.
- **A(iv), 5.5.B and 5.2.C: defense in depth.** The student weighs the input check against what a restricted login can still change (quantity updates). E5 Q57 places and states a check. E1 Q56 gives a check's purpose. E3 Q43 judges a filtering proposal. E4 Q41 predicts what a rejection does. No 5.2.C cell weighs a least-privilege login against an input check.
- **Observation, no deduction.** The A(iii) fingerprint concept is still `live-query-event-review`, the label from before #320, and it appears that way in my P20 cell. The decision is now a log trigger against a decoy's blind spot, and I judged the cell on its prompt, rules and model response. Fable round 6 on Exam 5 noted that a test pins the label. Relabelling it, for example as `log-trigger-versus-decoy-blind-spot`, would help future batch tables. It does not change any collision result.

## Scores

| Score | Value | Findings that lowered it |
|---|---:|---|
| diversity | **100** | none |
| overall | **100** | equal to diversity (P19) |

## Findings

No new finding. No Opus batch finding is open or disputed. The blind re-solve agreed on all 11 items, so it adds no finding.

### Earlier Opus findings

The #103 reworks touch only Exam 2 Q2, Q11 (explanation), Q34 and Q59, Exam 4 FRQ Part E and Exam 5 FRQ Part A (`git diff 91ed27e4 4ae8a70a -- exams/`: those files plus READMEs, page-proof and `released.yaml`). Every cell behind an earlier Opus finding is unchanged, or was rechecked above.

| ID | Status in round 3 | Status now | Reason |
|---|---|---|---|
| batch-opus-r1-01 | fixed | **fixed** | Exam 1 Q04 and Exam 5 Q29 are unchanged. Part A adds no length or cookie decision. |
| batch-opus-r1-02 | fixed | **fixed** | Exam 3 Q56 and Exam 4 Q10 are unchanged. |
| batch-opus-r1-03 | fixed | **fixed** | Exam 4 Q53 and Exam 5 Q32 are unchanged. Neither was reworked. |
| batch-opus-r1-04 | fixed | **fixed** | Exam 3 Q34 and Q35 and Exam 5 Q08 are unchanged. |
| batch-opus-r1-05 | fixed | **fixed** | Exam 1 Q24 and Exam 2 FRQ A are unchanged. |
| batch-opus-r1-06 | fixed | **fixed** | The narrow deny under a broad allow is still only in Exam 1 D. The reworked Exam 4 E is a wrong-port allow with no shadowing. Exam 2 Q54 and Exam 5 Q30 are unchanged. |
| batch-opus-r1-07 | fixed | **fixed** | Exam 2 Q23 and Exam 3 Q25 are unchanged. Exam 2 Q2 has no failure rate. |
| batch-opus-r1-08 | fixed | **fixed** | Exam 3 Q38 and Exam 4 Q57 are unchanged. |
| batch-opus-r1-09 | withdrawn | **withdrawn** | Dispute ruled in round 2. Exam 3 s02 and Exam 5 s03 are unchanged. |
| batch-opus-r1-10 | fixed | **fixed** | Exam 1 Q22 and Exam 2 Q16 are unchanged. The new Exam 2 Q2 is DNS poisoning, not flooding. |
| batch-opus-r1-11 | fixed | **fixed** | Exam 3 Q40 and Exam 5 Q46 are unchanged. Exam 2 Q11's decision is unchanged. |

### Other stages' findings (observations; the owning stage keeps the status)

| ID | What I see at this commit |
|---|---|
| batch-astra-r1-01 | Fixed. Exam 1 D(ii) reorders a host deny and Exam 2 B(ii) narrows a source range. The new Exam 4 E(ii) edits a wrong port in place, which is a different field and failure (see the flagged pairs). |
| batch-astra-r1-02 | Fixed. Exam 1 Q24 locates by signal strength. Exam 2 A diagnoses area-wide loss and places a noise test. |
| batch-astra-r1-03 | Fixed. Exam 2 Q54 (protocol, overlapping ranges) against Exam 3 Q15 (interior source among disjoint ranges). |
| batch-astra-r1-04 | Fixed. Every Exam 1 Q34 option is TCP. The same-port UDP contrast is only in Exam 3 E(iii). |
| batch-astra-r1-05 | Fixed. Exam 1 Q59 against Exam 3 B(ii). The new Exam 5 A(iii) trigger needs no per-source grouping or single-user exclusion. |
| batch-astra-r1-06 | Fixed. Exam 4 B(ii) explains the silent log. Exam 5 Q32 limits attribution. Neither was reworked. |
| batch-astra-r1-07 | Fixed. Exam 1 E(i) against Exam 3 Q53. |
| batch-astra-r1-08 | Fixed. Exam 4 Q12 against Exam 1 E(iii). |
| batch-astra-r3-01 | Fixed. Exam 2 D(ii) against Exam 5 Q03. |

Fable batch round 1 had no findings. `disputes.md` holds only the batch-opus-r1-09 entry, which was ruled before this round. No new dispute needs an answer.

## Coverage

- **Read in full:** `docs/drafting/review-brief.md` P5, P14–P21, P27–P28 and P34–P37. The rendered student booklets for Exam 2 Section I pp. 1–4 and 20–21, Exam 4 Section II (all 19 pages) and Exam 5 Section II (all 19 pages), read as text for the blind solves. The Exam 4 and Exam 5 scoring guidelines for Parts E and A (Exam 5 pp. 1–2, Exam 4 pp. 6–8). `key.csv` rows for Exam 2.
- **Records:** every item record (300) and every FRQ part (70) at this commit, through the script dump behind the P20 table (LO, EK, fingerprint and question sentence). I read the full stem, options and stimulus of each compared cell: Exam 1 Q07, Q09, Q31, Q40, Q50, Q53 and FRQ C, D and E; Exam 2 Q02, Q25, Q29, Q34, Q40, Q44, Q45, Q49, Q54, Q58, Q59 and FRQ B and E; Exam 3 Q03, Q05, Q19, Q20, Q27, Q43, Q55 and FRQ B, D and E; Exam 4 Q02, Q05, Q38, Q39, Q51, Q53, Q58 and FRQ C and E; Exam 5 Q32, Q35 (with s03), Q45, Q47, Q50, Q57, Q58, Q59 and FRQ A, C and D. I also read the EK statements for 2.2.C, 3.1.A, 4.3.D, 5.2.D, 5.5.B, 5.6.A, 5.6.C and 5.6.E.
- **Read after saving the tables:** `reviews/batch/ledger.yaml`; my `opus-r3.md` (findings, rulings, coverage); `astra-r6.md` from P21 to the end; and `disputes.md` in full. From the per-exam reports I read the batch-relevant passages and scores: Exam 2 Fable r3 (observations and C1–C4), and the cross-exam lines of Exam 2 Astra r8–r10 and Opus r6–r7, Exam 4 Astra r8–r10, Opus r5–r6 and Fable r4–r5, and Exam 5 Astra r11–r13, Opus r7–r8 and Fable r6.
- **Not read in full:** the bodies of the per-exam reports beyond those passages, and `astra-r6.md` sections before P21, which hold Astra's own tables. Each per-exam stage scored its own exam at 100, and this round rescores only cross-exam diversity.
- **Not done (light verification):** `make check`, re-solving items outside the eleven named ones, and page-by-page inspection of rendered pages. The batch score has no presentation criterion.
- **Tool output:** `reviews/batch/opus-r4-tools.txt`. `validate`, `verify` (82 script-verified, 218 conceptual), `dupes` (300 items, 70 FRQ parts, 0 failing, 0 leak candidates), `keys check --complete`, `blueprint conform --complete` and `council check` all exited 0 over the five exams. `pytest` on `tests/test_exam_plans.py` and `tests/test_blueprint_freeze.py` gave 120 passed. `council status` for all five exams is included.

## Ledger entry

Appended to `reviews/batch/ledger.yaml`: an Opus round with the five pairs in the header, `diversity: 100`, `overall: 100`, and the eleven round 1 Opus findings at the statuses above (ten fixed, one withdrawn).
