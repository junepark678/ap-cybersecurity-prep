# Framework scope boundaries for drafting

Use the matching learning objective and essential knowledge statements to
decide how much depth a question can require.

## Named or introduced at recognition level

- Digital signatures and certificates: purpose and trust role, without
  certificate validation or signature workflows.
- EDR, DLP, and SIEM: recognize their functions and apply high-level selection
  criteria when the objective calls for them. Supply any vendor-specific details.
- Deep packet inspection: recognize it as an NGFW capability.
- Split tunneling and EAP: recognize each in a policy or wireless-security
  context. Supply implementation details if a stimulus needs them.
- VLANs and subnets: recognize segmentation and explain isolation effects.
  Supply address ranges when an item depends on them.

## Absent depth to exclude from required prior knowledge

- OSI-layer enumeration, TCP handshake and flag semantics, TLS internals,
  and DNS or DHCP protocol operation beyond the objectives' attack context.
- General subnet arithmetic, vendor firewall CLI syntax, Windows event IDs,
  packet-analysis software, and scanner command syntax.
- CVSS scoring, MITRE ATT&CK mapping, and formal incident-response phase models.
- Forensics procedures, malware reverse engineering, cloud security
  architecture, and disaster-recovery or backup design.

## Classification and terminology rules

- **2.1.A.** Distinguish pretexting, authority, intimidation, consensus,
  scarcity, familiarity, and urgency. Test the main persuasive cue.
- **2.1.C.** Use reconnaissance, initial access, persistence, lateral movement,
  taking action, and evading detection as phase labels. A case may model a subset.
- **2.1.E.** Separate avoidance, transfer, mitigation, and acceptance. Residual
  risk is the exposure left after controls are applied.
- **2.1.F.** Distinguish control type (physical, technical, managerial) from
  function (preventative, detective, corrective). In this framework IPS is
  corrective, IDS/SIEM and cameras are detective, and locks and encryption are
  preventative.
- **2.1.G.4.** The statement names six layers, while the topic's figure
  groups controls into five different groups. Name the grouping an item uses
  and never ask for a conversion between the two.
- **2.2.A.** Piggybacking involves an authorized person being induced to grant
  entry. Tailgating involves slipping in without their awareness.
- **2.2.C, 3.1.C, 4.1.D, 5.1.C.** Apply high, moderate, and low risk with
  explicit facts about exposure, likelihood, and consequences.
- **3.2.B.** Favor WPA3. Treat WEP, original WPA, and WPS as weak choices.
- **3.3.A, 3.4.A–D.** Screened subnet and DMZ refer to the same segmentation
  pattern. A stateless firewall evaluates header fields, a stateful firewall
  uses connection state, and an NGFW can apply application-aware inspection.
  Use the action of the first matching ACL rule.
- **3.5.A–D.** NIDS alerts, NIPS can intervene, and SIEM combines evidence
  across sources. Signature detection looks for known patterns, anomaly
  detection needs a baseline, and hybrid detection combines both.
- **4.2.A–B, 4.4.D.** Salt separates otherwise identical password hashes.
  Account lockout and authentication logs apply to online attempts.
  Distinguish reuse of stolen or default credentials from spraying common
  passwords across accounts.
- **5.2.C–D.** Role-based, rule-based, discretionary, and mandatory access
  control are four separate models; always use the full name, because MAC
  here means mandatory access control and is unrelated to the hardware-address
  MAC of Unit 3. Bell–LaPadula permits read down and write up within its
  confidentiality rules. Interpret Linux permission triplets as owner, group,
  and other.
- **5.3.A, 5.4.A.** AES is symmetric with a 128-bit block size. RSA and ECC
  are asymmetric. Compare key lengths within the same algorithm and use the
  recipient's public key for confidentiality.
- **4.2.A, 5.6.D.** Hash comparison checks for content changes. A hash algorithm's
  output length is fixed. Treat MD5 and SHA-1 as deprecated for secure use.
