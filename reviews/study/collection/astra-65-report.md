# Astra independent final study gate · #65

**APPROVE** for the study collection at `6c353d403c98f8375ba8ba01e853d89cb01d2e6c`.

The three required gates passed. I reproduced all 85 conceptual keys and 120 generated answers from student sheets, resolved all 79 checklist routes to their intended guide headings and found guide coverage for all 335 essential knowledge IDs. No accuracy, safety, classification, or broken-route finding remains open. No author fix request or tracker deferral is needed for this ruling.

## Scope and independence

I read [issue #65](https://github.com/junepark678/ap-cybersecurity-prep/issues/65) and used an isolated Git archive of the named commit. I worked independently under ROOM-CLEAN. No prohibited reference material was read. I used the repository's clean framework, tools, original study collection and general knowledge only. I did not access course originals or extracts, screenshots, exam software or clones, mock exam items, discovery files, audits, previous reviews or other reports. The four study reference sheets are part of the collection under review. I made no checkout edits or GitHub writes and did not delegate. This ruling covers the clean study gate only.

**Blind seal** · `astra-65-blind.json` · SHA-256 `b66a933d3e5c9662dd7a0967e76ca4bea0e1ebefec85137d411c0f6400cf4beb`.

I read only the 24 student topic worksheets and the ten set 01 student worksheets for the solve. I selected the conceptual answers and traced each generated task using the stated conventions. I used independent bit operations for conversions and mode changes and an inclusive-window counter for the login records. I wrote the responses, made the file read-only and recorded its digest before opening any answer sheet, YAML with answers or generator logic. I checked the digest again before comparison. The tables preserve all choices and responses alongside their keys. Abbreviations and separators are normalized only for comparison.

## Verification and discrepancies

| Check | Result | Evidence or resolution |
|---|---|---|
| `apcy study lint` | Pass | Exit 0 in an offline environment built from the frozen lock using CPython 3.12.13. |
| `apcy study coverage --require-full` | Pass | Exit 0. Independent ID and link checks below. |
| `apcy study run-examples` | Pass | Exit 0. I separately reran all 22 executable blocks in fresh directories and compared standard output to the supplied output. All matched. I also compared recovered bytes in both randomized Unit 5 examples. |
| Conceptual drills | 85/85 | Student answers match the answer headings and YAML keys. I read the explanations and checked all 24 sheet pairs byte for byte with the repository's in-memory topic renderers. |
| Generated drills | 120/120 | All ten kinds have twelve matching answers in set 01. I separately verified the first and skipped matches for packet traces and all four alternative swaps per problem. Each swap task has exactly one change of action. |
| Other generated sets | Structural check passed | All 100 pairs have 12 prompts and 12 numbered answers and link to each other. An additional, optional `apcy drills generate --check` could not run to completion because the scoped archive excludes the scenario registry. No regeneration result is claimed. The requested blind check is set 01 for each kind. |
| Worked material | No unresolved discrepancy | Four full reference checks and five or more independent worked checks per unit follow. |
| Glossary | No conflicting definition | Two raw comparisons differed only in emphasis. The term table records the distinctions that could change interpretation. |
| Study navigation | Pass | All 79 rows resolve. Five complete routes are recorded with links to the reviewed commit. |

## Coverage and plan

I parsed the clean units independently, compared their objective and knowledge ID sets with each guide's coverage tags and checked item metadata against the index. For each checklist entry I checked the exact objective paraphrase, topic membership, guide filename, heading fragment and LO tag, worksheet path, paired answer file and the study index links. I also checked the plan, glossary and guide navigation targets. Each of the 363 destinations in the study index exists.

| Unit | Suggested periods | Topics with sheets | LO rows resolved | EK IDs mapped | Topic items |
|---|---:|---:|---:|---:|---:|
| 1 | 10 | 5/5 | 13/13 | 40/40 | 15 |
| 2 | 21 | 4/4 | 15/15 | 76/76 | 13 |
| 3 | 26 | 5/5 | 16/16 | 68/68 | 17 |
| 4 | 23 | 4/4 | 16/16 | 71/71 | 16 |
| 5 | 30 | 6/6 | 19/19 | 80/80 | 24 |
| Total | 110 | 24/24 | 79/79 | 335/335 | 85 |

The item metadata names 74 distinct primary objectives. I traced the other five to secondary checks in the questions and review notes. Topic 2.1 Q3 tests the insider's legitimate access (2.1.B), Q2 tests the phase of first access (2.1.C), and Q4 tests encryption's type and function (2.1.F). Topic 3.5 Q4 depends on relative cost (3.5.D). Topic 5.6 Q1 and Q2 test decoy use and baseline matching (5.6.A). The checklist labels practice by topic, so the same worksheet legitimately appears on several rows.

The plan orders the first pass by 10, 21, 23, 26 and 30 suggested periods. The first three weeks group these as 31, 49 and 30. They are relative weights, with a heavier second week. Weeks 4–8 pair five practice slots with unit reviews and give a fallback for unreleased exams. The checklist explicitly marks release status. I did not inspect exam content.

## Term consistency and classification

I checked 832 glossary entries. All 93 aliases resolve to an entry with the same guide targets. The 739 direct entries contain 894 definition-to-section comparisons, of which 114 entries occur in multiple sections and 70 cross unit files. All 1,021 guide links, including aliases, resolve. After normalizing line wrapping, 892 quotes matched directly. Two more matched after removing bold markers. No repeated term had incompatible text in the linked key-term lists.

| Term or potential difference | Sources compared | Resolution |
|---|---|---|
| Advanced Encryption Standard, asymmetric encryption | Glossary 49 and 83, Units 3 and 5 | Unit 5 additionally emphasizes block size and key pair respectively. The words and meaning agree. |
| Compromise | Units 1.2 and 2.2, glossary | Account compromise in the login example means unauthorized access. The general asset sense includes alteration, disruption and loss. The narrower statement concerns an account. |
| Access control list, first match | Units 3.4, 4.3, 5.2 and the permissions and firewall references | Network and host lists use first complete match. A file ACL can name additional principals and a mask. The resource determines the applicable rule. |
| Port, open network port, open port | Units 2.2, 3.1, 3.4, 4.1 | Physical jack and switch attachment are distinct from the numbered destination of a service. The glossary identifies each context. |
| IP, MAC | Units 2.1, 3.1, 5.2 and glossary | Standalone aliases lead to intellectual property and mandatory access control. Network address entries give the other meanings. Unit 3 expands Internet Protocol and media access control. Unit 5 explicitly separates the two MAC senses. |
| Baseline, checksum, hash and signature | Units 3.5, 4.2–4.4, 5.4, 5.6 and both log and crypto references | A clean behavior profile differs from a trusted file digest. A digest can serve as a checksum. A malware signature is a pattern. A digital signature supports signer and integrity checks. |
| Credential stuffing, spraying, dictionary, brute force | Units 1.2, 4.2, 4.4, login set and both log and crypto references | Stolen and factory pairs count as stuffing. A common guess across users suggests spraying. The online/offline distinction depends on where comparisons occur. The generated cutoff is local to the exercise. |
| Multifactor authentication and location | Units 1, 3 and 4 | Two different kinds of proof are required. A required location counts in this framework. Recording an address alone supplies no extra check. |
| Alert threshold, false positive, false negative | Unit 3.5, threshold figure, log reference and Topic 3.5 Q3 | The guide explicitly counts equality in its exercise. The reference describes an above-threshold case, with 82 strictly between 80 and 90. The index leaves the local policy to the organization. No keyed result depends on an unstated equality rule. |
| Urgency, intimidation, scarcity, pretexting | Units 1.1 and 2.1 | The introductory pair expands to seven tactics. A deadline, threatened harm, a limited supply and a fabricated purpose each supply different cues. |
| Piggybacking and tailgating | Units 2.2, 2.4 and log reference | Knowing admission after deception versus an unnoticed follower. Neither a duration nor one badge alone establishes awareness. |
| Corrective, detective, preventative | Units 1.5, 2.1, 3.5 and log reference | IPS intervention is corrective. IDS, SIEM and cameras are detective. Encryption and locks are preventative. Type and function are separate. |
| Layered defense | Unit 2.1 and its figure | Six named layers and five control groups are separately labeled. No conversion is required. |
| High, moderate and low risk | Units 2.2, 3.1, 4.1 and 5.1 | All use exposure and consequences. A physical foothold, network reconnaissance, a weak device login and limited exposure of sensitive data illustrate the different moderate cases. The sample rating grid is local. |
| Screened subnet, DMZ, subnet, VLAN | Units 3.3–3.4 and topic drills | A screened subnet is the DMZ. Address grouping, logical switching and enforced crossing rules play distinct roles. |
| WPS, WPA3 and beacon | Unit 3.2, Topics 1.3 and 3.2 | The guide retains the index's weak-choice classification and explains enrollment versus traffic protection. A hidden name can leave beacons present. |
| Keyspace, key length and block size | Units 3.2, 5.3–5.4, crypto reference and generated sheets | A set and its size support the same counts. The half-space estimate assumes distinct guesses. AES blocks stay fixed. RSA sizes cannot rank AES strength. |
| Role-based, rule-based, discretionary and mandatory access | Unit 5.2, glossary, Topic 5.2 and level diagram | The four models stay separate. Bell-LaPadula prevents reading up and writing down. |
| Control character, sanitization, rejection, reflected and stored XSS | Units 5.1, 5.5, 5.6, log reference and request practice | Special punctuation depends on the receiving language. Cleaning and accepting differs from refusing. Type I reflects a request and Type II persists. Unexpected tokens support suspicion alone. |
| Honeypot, decoy, accounting and DLP | Unit 5.6, log reference and Topic 5.6 | The file is the local decoy example. Alerts require touching it. Logs tie actions to accounts and DLP can cover real transfers. |

A few glossary quotations rely on a preceding sentence. For example, the words “them” in switch security policy and “that limited ability” in low-skilled refer to minimum protections and dependency on other people's tools. I verified both antecedents in the linked sections. This limits those entries as standalone flashcards, while the linked definitions remain consistent and usable for the requested routes.

## Fiction and safety

I scanned all 363 study files, including the 14 SVGs and all generated variants. All 4,205 IPv4 occurrences use the private 10.42 or 172.25 prefixes. The only example web host found is `pinecross.test`. The other host string is an XML namespace. I inspected SVG text, element types and references. The diagrams use static local shapes, labels and internal references. The scenarios use invented people, organizations, account histories, timings and business records. Real standards, software names and generic system filenames serve as teaching vocabulary.

The executable blocks print sample strings or perform local operations on throwaway files. The examples warn about command-line passwords, use isolated practice data and avoid live services. The application and incident material uses inert, blocked, redacted or paper examples. The path diagram and isolated tokens are for recognizing evidence. The sheets require no contact with a target, submission of a payload or use of real credentials.

## Five walked routes

On each route I opened the checklist, followed its Guide link, returned to the same checklist row to open the topic sheet and used the study index’s Answers link after sealing. The topic sheets keep the answer separate. The links below identify the actual row, heading and question used at the reviewed revision.

| Checklist | Guide | Worksheet | Answer | Deciding evidence |
|---|---|---|---|---|
| [1.2.A](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/checklist.md#L18) | [Worked example · Which rows belong together?](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/guides/unit-1.md#worked-example--which-rows-belong-together-coverage-lo-12a-ek-12a1-ek-12a2) | [1.2 Q2](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/drills/unit-1/topic-1.2/worksheet.md#question-2) | [Index](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/README.md#L30) → [B](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/drills/unit-1/topic-1.2/answers.md#question-2--b) | Rows 2, 3 and 5 are the three failures in the closed interval. |
| [2.2.A](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/checklist.md#L38) | [Follow the people at the door](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/guides/unit-2.md#follow-the-people-at-the-door-coverage-lo-22a-ek-22a1-ek-22a2-ek-22a3-ek-22a4-ek-22a5-ek-22a6) | [2.2 Q1](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/drills/unit-2/topic-2.2/worksheet.md#question-1) | [Index](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/README.md#L40) → [D](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/drills/unit-2/topic-2.2/answers.md#question-1--d) | The employee never saw the follower, which makes the entry tailgating. |
| [3.4.B](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/checklist.md#L57) | [Read a rule from one side of the boundary](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/guides/unit-3.md#read-a-rule-from-one-side-of-the-boundary-coverage-lo-34b-ek-34b1-ek-34b2-ek-34b3) | [3.4 Q2](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/drills/unit-3/topic-3.4/worksheet.md#question-2) | [Index](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/README.md#L52) → [C](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/drills/unit-3/topic-3.4/answers.md#question-2--c) | Only the TCP 443 request from the .7 range meets the denial in row 2. |
| [4.3.D](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/checklist.md#L79) | [Worked example · Which transfers can leave the desk?](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/guides/unit-4.md#worked-example--which-transfers-can-leave-the-desk-coverage-lo-43d-ek-43d1-ek-43d2-ek-43d3-ek-43d4) | [4.3 Q4](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/drills/unit-4/topic-4.3/worksheet.md#question-4) | [Index](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/README.md#L60) → [D](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/drills/unit-4/topic-4.3/answers.md#question-4--d) | A, B and C stop at 1, 4 and 3. Only D reaches the TCP allowance at 2. |
| [5.2.D](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/checklist.md#L93) | [Decode a file listing and change its permissions](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/guides/unit-5.md#decode-a-file-listing-and-change-its-permissions-coverage-lo-52d-ek-52d1-ek-52d2-ek-52d3-ek-52d4-ek-52d5-ek-52d6-ek-52d7) | [5.2 Q3](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/drills/unit-5/topic-5.2/worksheet.md#question-3) | [Index](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/README.md#L66) → [A](https://github.com/junepark678/ap-cybersecurity-prep/blob/6c353d403c98f8375ba8ba01e853d89cb01d2e6c/study/drills/unit-5/topic-5.2/answers.md#question-3--a) | Removing both writes changes 660 to 440, leaving both reads. |

## Independent reference checks

### Permissions

The listing for draft has one link, owner mvale, group editors, 864 bytes and the indicated modification time. Reading the type separately gives a regular file and 6, 4, 0. The owner wins even with group membership. An additional ACL marker calls for inspecting the ACL and adds no bit. Enumerating read, write and execute as 4, 2 and 1 gives `--- --x -w- -wx r-- r-x rw- rwx` in digit order 0–7. A numeric assignment replaces the three triplets, while a symbolic operation masks only selected bits. These predictions also agree with the executable listings.

| Example | Derivation | Final listing mode |
|---|---|---|
| 1 private draft | 640 to 600 removes group read | `-rw-------` |
| 2 unusual mode | 640 to 543 gives 4+1, 4, 2+1 | `-r-xr---wx` |
| 3 shared proof | 660 to 440 removes both writes | `-r--r-----` |
| 4 tool | 755 to 750 clears other | `-rwxr-x---` |
| 5 owner edit | 440 plus owner write gives 640 | `-rw-r-----` |
| 6 group edit | 640 plus group write gives 660 | `-rw-rw----` |
| 7 notices | 644 minus other read gives 640 | `-rw-r-----` |
| 8 roster | 664 minus group and other read and write gives 600 | `-rw-------` |
| 9 binary | 600 union owner and group read and execute gives 750 | `-rwxr-x---` |
| 10 catalog | 754 with execute removed everywhere gives 644 | `-rw-r--r--` |

### Firewall tables

I applied each row as a conjunction, stopping at the first true row. The example SSH row means inbound TCP destination port 22 from the stated maintenance prefix. An inbound TCP wildcard still excludes UDP and outbound traffic. The two sample intervals contain 49 − 40 + 1 = 10 addresses and 8002 − 8000 + 1 = 3 ports. The /24 contains 256 addresses, with third octet 9 throughout, excluding 90.

| Trace | Recomputed first decision and reason |
|---|---|
| 1 | 1 allow. The .49 endpoint belongs to the HTTPS interval. |
| 2 | 5 deny. The .50 source misses it, then port and direction exclude 2–4. |
| 3 | 2 deny. The broad SSH rule consumes every potential match of 3. |
| 4 | 4 allow. Only that row admits the outbound UDP 123 request from the specified host. Other outbound misses reach the implicit deny. |
| 5 | 2 allow after exchanging the two rows' contents. Third octet 9 now reaches the exception first. |
| 6 | 3 deny. Third octet 8 misses that exception. |

The swapped reference numbers identify positions. The generated worksheet explicitly retains row labels while moving rows. Both conventions yield the same action for a given ordering. Header-only, connection-aware and application-aware tests require progressively more information. Same-segment traffic can bypass a network boundary. Either filter on the actual path can deny delivery.

### Cryptography and hashing

| Example or table | Independent computation or decision |
|---|---|
| Both directions | Symmetric A to B and B to A each use the same shared secret for both operations. For confidentiality A to B uses B public then B private. The reply uses A public then A private. Exposure of a private key calls for replacing that pair. |
| Keyspace | Counting binary choices gives 2, 16, 256, 65,536 and 1,048,576 for n = 1, 4, 8, 16 and 20. Their halves are 1, 8, 128, 32,768 and 524,288. At 128 bits the pair is 2^128 and 2^127. The mean rank is half a guess higher when counting from one. |
| Comparisons | AES-256 exceeds AES-128 in key length with fixed 16-byte blocks. RSA-4096 exceeds RSA-2048 in modulus length. Raw lengths do not order RSA against AES. |
| Shared setup | One padded block of empty input encrypts to 16 bytes. Base64 gives 24 characters plus a newline, 25 bytes. I regenerated `lU9k8uTobp7ugtICFmhImQ==` with the first IV and `RAvI0RNWGJpkeoXCkFQIKw==` with the second. |
| AES | I also ran the exam-form password commands on the disposable sample. Encryption produced 48 bytes with the local defaults. Decryption reproduced all 25 input bytes. The expected legacy derivation warning appeared. |
| RSA | I also ran the exam-form generation, PEM public export and short-message encryption and decryption. The ciphertext was 2048 / 8 = 256 bytes, and recovery into the original name preserved the sample bytes. The runnable form uses a separate output name. |
| Three shell examples | SHA-256 over the first 25 bytes gave H0 below with the GNU tool, shasum, PowerShell Get-FileHash and an independent library digest. PowerShell uppercases the hexadecimal digits. |
| File modification | Timestamp and mode changes leave H0 unchanged. Changing the IV changes the text and yields H1. The empty file gives HE. A difference establishes a content difference under these conditions. A match cannot exclude a copy, reversal of an edit or collision. |
| Hash and password tables | A fixed 256-bit result takes 64 hex digits and cannot uniquely represent unbounded inputs. Different per-account salts separate equal passwords in practice. Reuse the saved salt on verification. Identical unsalted inputs have identical outputs. A salt does not stop live guesses. The table's single-account guesses, spraying and stolen or default pair reuse reach the login service. Its dictionary, exhaustive and precomputed comparisons use a copied database and produce no login event. |
| Key file modes | Long listings and ACL inspection separate the ordinary bits from extra rules. 750 gives full, read-execute, none. 543 gives read-execute, read, write-execute. 777 gives full rights to all. Adding owner and group read-execute preserves writes and other permissions. |

- H0 = `f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867`
- H1 = `924066d62f3a26724f315b2130b8b1eaace9492e2ee455346a46e290559cb1c6`
- HE = `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

### Log indicators

I distinguished the client request from response size and status, system events from authentication results, firewall decisions from completed connections, ARP claims from accepted mappings and digest snapshots from access records.

| Excerpt or table | Re-derived evidence and limit |
|---|---|
| SQL | Rows 3–6 span 39 s. The ratio 98,211 / 4,120 is 23.84. The quote and keyword, inappropriate numeric-field words and two 500s merit checking. Row 2 has ordinary punctuation. Disclosure is unproved. |
| Reflected XSS | The encoded brackets decode to the same empty tags as row 1. Row 3 fetches a normal script resource. Neither reflection nor execution follows from the requests. |
| Stored XSS | Guestbook row 2 has empty tags. Two later views each show two entries. Rendering still needs checking. |
| Overflow | I counted 240 repeated characters versus 11 in the ordinary title. The empty response and fault share a second given clock alignment. Restart follows in 1 s. Causation is open. |
| Traversal | One literal and one encoded parent step give 200 and 403 respectively. The resolved target remains unknown. |
| Unusual access | Two daytime circulation opens precede an overnight payroll open, removable copy 38 s later and deletion another 32 s later. The user identity behind the account is unresolved. |
| Decoy | One 02:16:44 open triggers the alert. A scanner could account for it. Other files remain unobserved by this control. |
| Digest comparison | H0 becomes H1 for the sample. HE equals HE for the empty file. Only the sample shows a content change. |
| Guessing | Five failures for mvale over 5 s, then an acceptance 1 s later. Mistakes are also possible. |
| Stolen-password clue | Two morning successes from the same source contrast with 03:12 from a different source. Neither identity nor first-try success is established. |
| Spray | Six distinct cards in 2 s, five failures and one success. Common password use requires separate evidence. |
| Stuffing | Three failures and one success in 1 s followed by the default warning. The framework includes factory pairs. Setup remains possible. |
| Host, behavior, file | Two denied requests, install, service start 3 s later, firewall change and a known-digest alert 2 s after that. The denials cannot establish later elevation. |
| Door | Three ordinary grants last 4, 5 and 4 s. The 37 s grant stands out. The denied entry lasts 0 s. Duration alone cannot decide awareness or number of entrants. |
| ARP | The gateway changes from suffix 00:01 to c8:11 in two claims 10 s apart, reusing the other host's announced suffix. Confirm against inventory and accepted mappings. |
| Firewall | Six distinct blocked ports in 1 s suggest scanning. A separate allowed outbound SYN toward the watchlist address establishes only the decision. |
| Sensor | Mail uses 8100 against policy 25. A minute with 214 sources has 7,200 / 180 = 40 times baseline. Check service condition before inferring outage. |
| Other network clues | A burst of diverse source addresses tests switch capacity, broadcast requests with concentrated replies suggest amplification, an unexplained drop calls for DNS checks, lookalike names for radio surveys and local wireless failure for noise measurements. Each has plausible alternatives. |
| Threshold and tools | 82 exceeds 80 and falls below 90. The higher cutoff suppresses this alert regardless of truth. Known-pattern checks favor busy or constrained systems, baseline checks favor stable environments and combined detection costs most. Detection alerts, prevention can act, SIEM correlates, endpoint services aggregate, DLP watches data use and transfers. Manual review and digest comparisons look back. Missing records and offline activity limit conclusions. |

## Guide examples re-derived

I read all five units, including their self-checks and feedback. The following tables record independent predictions and the evidence that decides them. All agree with the published results.

### Unit 1

| Topic and example | Recalculation |
|---|---|
| 1.1 Read the message twice | Suspension threatens harm, two minutes induces haste, and the requested code is a secret. Verify through a separate trusted contact. The deadline gives no evidence of the code's actual expiration. |
| 1.2 Which rows belong together? | Monday's correction takes 16 s. The four tablet failures are spaced 7 s apart, spanning 21 s. The next success is on the desk 6 h 36 min 44 s later. The history shows no tablet success. |
| 1.3 Inspect a network name | The second printed string has a trailing space before the closing bracket. Reject that mismatch. Even equality would leave ownership unresolved. |
| 1.3 Bystander and tunnel | A plain lookup can reveal a name despite page encryption. With the specified tunnel that lookup becomes visible at the provider end. Page contents remain protected through that provider. |
| 1.4 Speaker and claim | A public calendar date and resemblance establish neither the speaker nor a fee. The known-number callback and private word check the speaker. The current schedule and staffed desk independently disconfirm the fee. |
| 1.5 Reviewers | Permissions and firewall settings go to the technician, application instructions to a programmer, and the alert rule to a detection engineer before use. |
| 1.5 Test the warning | 8 × 3,600 = 28,800 inspections leave 971,200 of one million. Window counts are 1, 1, 1, 2, 3, 4, 0. The first alert is 02:14:25. At 09:00:34 in the separate check, the first failure is 33 s old and only three remain. A warning alone leaves access unchanged. |

### Unit 2

| Topic and example | Recalculation |
|---|---|
| 2.1 Reconstruct a night | Public listing, first login, return capability, wider export rights, export, then concealment demonstrate reconnaissance, initial access, persistence, lateral movement, taking action and evading detection in order. The original two facts alone establish phases 2 and 5. |
| 2.1 Two repairs | Likely × severe is high for the schedule. Possible × substantial is moderate for labels. Unlikely × substantial moves labels to low. The protester's interest in the audience explains target value. |
| 2.1 Annual risk | 6 × (400 + 50) gives 2,700 per year. Inventory value is 40 × 400 = 16,000. |
| 2.1 Scheduling mitigation | 800/4 = 200 before and 800/20 = 40 after. Saving 160 less 60 setup and 50 maintenance leaves 50. |
| 2.1 Work orders | Lock protects confidentiality through physical prevention. SIEM monitors integrity through technical detection. Reader repair restores availability through physical correction. The monthly requirement is managerial. |
| 2.2 Three doorway accounts | Deliberate admission through deception is piggybacking, an unseen follower is tailgating, and a count of two leaves awareness and permission open. |
| 2.2 Walk-through | Open private slips, a cheap corridor key and a hard-to-reach spare sign holder rate high, moderate and low. Direct access, onward access and negligible exposure distinguish the rows. |
| 2.3 Two tiers | All desks need unattended-session, paper, equipment and power safeguards. Address processing adds the stricter angle, storage and backup power controls even if only occasional. |
| 2.3 Door decision | Daytime access admits the badge to the corridor at 10:05. No equipment role means denial at the server room at 10:06. Neither presentation counts entrants. |
| 2.3 Power and funding | 8 − 3 leaves 5 minutes, and generator power covers minute 12. A 10-minute start leaves a 2-minute gap. Six minutes against nine leaves 3. Spending 120 + 210 out of 350 leaves 20, insufficient for the 30 lock. |
| 2.4 Camera and positions | Live monitoring supports immediate response and saved footage supports a later search. Fixed guard at the one crossing, patrol outside and sensor plus interior view in the closed room fit movement and sight lines. |
| 2.4 Long opening | Only 18 and 13 exceed 8. Review 09:46:20–38 and 14:07:30–43. The prior denial is 5 s before the second opening, motion 9 s after it closed. The cart explains the first. The unseen unauthorized follower supports tailgating in the second. No proof of theft. |

### Unit 3

| Topic and example | Recalculation |
|---|---|
| 3.1 Write a risk finding | Reachable unencrypted loan traffic, a visible device list and a difficult attack on a duplicate clock justify high, moderate and low despite scanner labels medium, medium and high. |
| 3.2 Wireless installation | Aim inward and retest both work areas plus the bus stop. Verify beacon suppression separately from name hiding. Activate the list and individual checks. 128 meets the AES minimum, WPA3 passes and enabled WPS fails. |
| 3.3 Tablet and loans | Third octets 20, 30, 40, 50 identify staff, visitors, DMZ and loans. The tablet reaches catalog only, staff reach loans subject to login, and the catalog cannot initiate to loans. Opening DMZ access changes that last result while the tablet still fails directly. |
| 3.4 Loans and preview | A wrong inbound loan service meets the third denial, while an unauthorized outbound service reaches the default. At preview, the loaner and desk resolve to 1 deny and 3 allow in original order, both 3 allow with 3 first and both 4 deny with 4 first. The administration exception checks destination port 22. A visitor's source port 22 confers nothing. |
| 3.4 Printer | The tablet's TCP 9100 request passes the first rule. Other sources on that service hit the second, other services the third. Removing the second leaves the verdicts intact. |
| 3.5 Alert counts | Inclusive 80%, 70% and 60% produce respectively 1, 2 and 4 alerts, 0, 0 and 2 false positives and 1, 0 and 0 misses. Event D scores exactly 60%. |
| 3.5 Detector choice | Busy catalog with little review capacity favors signatures. Predictable updates and limited funding favor anomaly checks. Critical loans with staff and budget support both. 95 lies outside 40–60 and 45 can still be the wrong type. |
| 3.5 ARP and switch | At 09:06 the desk is claimed at suffix 20-31. At 09:07 the accepted mapping confirms the change. The three switch totals minus port 7 counts are 31−1, 2,440−2,410 and 8,010−7,980, all 30. |
| 3.5 DNS and broadcast | (420−84)/420 = 80% decline while the returned address changes. The direct checks still pass. The catalog receives unsolicited replies after 4,000 broadcast requests naming it as source, identifying the likely victim. |
| 3.5 Connection extracts | The watchlist destination, 46-host unauthorized probe, 900/50 = 18-fold spike and preview application on port 22 each merit review. Only the application record establishes the last mismatch. |

### Unit 4

| Topic and example | Recalculation |
|---|---|
| 4.1 Risk rating | The exposed unpatched sharing service endangers unpublished audio, the restricted password-only tablet risks recoverable bookings and the disconnected player risks a short loss of public material. High, moderate, low. Making the player the only confidential copy changes impact. |
| 4.2 Empty input and labels | For SHA-256 and SHA-512, dividing bits by four yields 64 and 128 hex digits. I recomputed the three SHA-256 prefixes for the original, lowercase and line-feed cases as `71c66a10b084`, `931614cdc651`, `63bf3556f503`. Nine inputs exceed eight three-bit values and 17 exceed 16 four-bit values. |
| 4.2 Factors and history | Two knowledge checks and two biometric readings each supply one kind. Token plus password gives two, as does required location plus password in this model. Logging alone adds nothing. A fifth previous password falls in the six-hash window. |
| 4.2 Configure the desk | Length 13 and missing a digit each fail independently. 52/26 doubles the alphabet at one position. The fourth consecutive failure at 09:04 starts ten minutes of lockout, so 09:10 and 09:12 fail and 09:14 ends the lock. |
| 4.3 Maintenance and policy | By 12:15 quarantine is recorded and removal is still pending until 12:30. OS 42 passes. Active sharing revision 7 fails despite the download. Ten falls short of 14. The drive label requires asset records. Autorun is a separate gap. |
| 4.3 Transfers | The five rows give 1 allow, 2 deny, 3 allow, 3 allow, 4 deny. Narrowing 3 to the publisher moves the fourth request to 4 deny, also blocking a new reverse request to the review terminal. |
| 4.4 Files and monitoring | Both empty files give HE regardless of name. For eight devices, 6 × 8 = 48 and 10 × 8 = 80. A budget of 60 leaves 12 locally or a shortfall of 20 centrally. No local detector fits the unsupported recorder. |
| 4.4 Evening session | Three failures over 7 s leave room for another try. Session 64 passes both factors outside normal hours. Rows 7–8 deny both the unedited file and extra rights. The separate 38-record leak requires all 38 resets. |

### Unit 5

| Topic and example | Recalculation |
|---|---|
| 5.1 Promises, bounds and path | Listening, editing the date and denying use affect confidentiality, integrity and availability respectively. Writing 55 into 40 overruns by 15. Rejecting 70 before copying overruns by zero. The first parent step leaves the image area and three reach the top in the supplied diagram. |
| 5.1 Write the risk entry | Daily public access with severe harm, excess shift access with limited harm and seldom-edited replaceable captions rate high, moderate, low. |
| 5.2 Why can Mira edit? | Job assignment, individual owner grant, request-time restriction and central levels identify role-based, discretionary, rule-based and mandatory control. Losing the job can leave an owner grant. Internal reads Public/Internal and writes Internal/Restricted under the two confidentiality rules alone. |
| 5.2 Permission checks | 640 becomes 660 then 640. Starting again at 640, adding owner/group read and execute gives 750, all read gives 754 and clearing execute gives 644. Removing group execute alone from 750 gives 740. The ACL mask caps both groups at read. |
| 5.3 AES and recovery | 48/16 = 3 original blocks with either key length and 64/16 = 4. The disposable round trip gives 48 and 48 bytes. Matching content needs a byte or digest comparison. |
| 5.4 Keys and work | The pickup uses Mira's pair, the return the speaker's. For 8, 9 and 12 binary bits the spaces are 256, 512 and 4,096 with estimates 128, 256 and 2,048. Adding four bits gives 16 times the space and going from 10 to 13 gives 8 times. |
| 5.4 RSA | Exporting the public portion keeps the private file local. A 12-byte token yields a 256-byte block and 12 recovered bytes. A replacement pair cannot recover a message meant for the lost private key. |
| 5.5 Release slips | Trim the authorized outer spaces to preserve 0042. Reject the internal dash and too-short 42. Preserve a title's apostrophe as data. An existing identifier still requires authorization. |
| 5.6 Night and monitoring | The ordinary 16:48 open contrasts with the off-site 02:13 copy. The decoy alert at 02:14 leaves 2 minutes before the queue move. The move alone leaves delivery unknown. |
| 5.6 Digest | 640 to 600 leaves HE unchanged. Hashing the two Aisle labels with one line feed reproduced both full 64-digit entries, starting `53593e04` and `dee22250`. A change alone supplies no intent. |
| 5.6 Requests | A–D suggest injection, scripting, oversize input and path escape. 8,700 cookie bytes alone exceed 4,096. E is a plausible title. Each attempted delivery and its outcome need separate evidence. |

## Conceptual drills

I chose each option from the student sheet. The table compares those choices with both the published answer headings and the underlying item keys. Each row identifies the primary objective on the item.

| Topic | Question | LO | Blind | Published | YAML | Result |
|---|---:|---|---|---|---|---|
| 1.1 | 1 | 1.1.A | B | B | B | Match |
| 1.1 | 2 | 1.1.B | A | A | A | Match |
| 1.1 | 3 | 1.1.C | D | D | D | Match |
| 1.2 | 1 | 1.2.B | C | C | C | Match |
| 1.2 | 2 | 1.2.A | B | B | B | Match |
| 1.2 | 3 | 1.2.C | D | D | D | Match |
| 1.3 | 1 | 1.3.A | A | A | A | Match |
| 1.3 | 2 | 1.3.C | C | C | C | Match |
| 1.3 | 3 | 1.3.B | B | B | B | Match |
| 1.4 | 1 | 1.4.A | C | C | C | Match |
| 1.4 | 2 | 1.4.B | A | A | A | Match |
| 1.4 | 3 | 1.4.A | D | D | D | Match |
| 1.5 | 1 | 1.5.B | B | B | B | Match |
| 1.5 | 2 | 1.5.A | A | A | A | Match |
| 1.5 | 3 | 1.5.B | C | C | C | Match |
| 2.1 | 1 | 2.1.E | D | D | D | Match |
| 2.1 | 2 | 2.1.A | A | A | A | Match |
| 2.1 | 3 | 2.1.D | B | B | B | Match |
| 2.1 | 4 | 2.1.G | C | C | C | Match |
| 2.2 | 1 | 2.2.A | D | D | D | Match |
| 2.2 | 2 | 2.2.B | B | B | B | Match |
| 2.2 | 3 | 2.2.C | C | C | C | Match |
| 2.3 | 1 | 2.3.A | B | B | B | Match |
| 2.3 | 2 | 2.3.B | A | A | A | Match |
| 2.3 | 3 | 2.3.B | D | D | D | Match |
| 2.4 | 1 | 2.4.A | A | A | A | Match |
| 2.4 | 2 | 2.4.B | D | D | D | Match |
| 2.4 | 3 | 2.4.C | C | C | C | Match |
| 3.1 | 1 | 3.1.A | C | C | C | Match |
| 3.1 | 2 | 3.1.B | B | B | B | Match |
| 3.1 | 3 | 3.1.C | D | D | D | Match |
| 3.2 | 1 | 3.2.A | C | C | C | Match |
| 3.2 | 2 | 3.2.B | A | A | A | Match |
| 3.2 | 3 | 3.2.B | B | B | B | Match |
| 3.3 | 1 | 3.3.A | D | D | D | Match |
| 3.3 | 2 | 3.3.B | C | C | C | Match |
| 3.3 | 3 | 3.3.B | A | A | A | Match |
| 3.4 | 1 | 3.4.A | B | B | B | Match |
| 3.4 | 2 | 3.4.B | C | C | C | Match |
| 3.4 | 3 | 3.4.D | A | A | A | Match |
| 3.4 | 4 | 3.4.C | D | D | D | Match |
| 3.5 | 1 | 3.5.A | A | A | A | Match |
| 3.5 | 2 | 3.5.E | B | B | B | Match |
| 3.5 | 3 | 3.5.B | D | D | D | Match |
| 3.5 | 4 | 3.5.C | C | C | C | Match |
| 4.1 | 1 | 4.1.B | B | B | B | Match |
| 4.1 | 2 | 4.1.A | D | D | D | Match |
| 4.1 | 3 | 4.1.C | B | B | B | Match |
| 4.1 | 4 | 4.1.D | A | A | A | Match |
| 4.2 | 1 | 4.2.A | C | C | C | Match |
| 4.2 | 2 | 4.2.C | B | B | B | Match |
| 4.2 | 3 | 4.2.D | D | D | D | Match |
| 4.2 | 4 | 4.2.B | C | C | C | Match |
| 4.3 | 1 | 4.3.A | A | A | A | Match |
| 4.3 | 2 | 4.3.B | C | C | C | Match |
| 4.3 | 3 | 4.3.C | A | A | A | Match |
| 4.3 | 4 | 4.3.D | D | D | D | Match |
| 4.4 | 1 | 4.4.A | D | D | D | Match |
| 4.4 | 2 | 4.4.B | B | B | B | Match |
| 4.4 | 3 | 4.4.C | C | C | C | Match |
| 4.4 | 4 | 4.4.D | A | A | A | Match |
| 5.1 | 1 | 5.1.B | C | C | C | Match |
| 5.1 | 2 | 5.1.A | A | A | A | Match |
| 5.1 | 3 | 5.1.C | D | D | D | Match |
| 5.1 | 4 | 5.1.B | B | B | B | Match |
| 5.2 | 1 | 5.2.B | B | B | B | Match |
| 5.2 | 2 | 5.2.A | D | D | D | Match |
| 5.2 | 3 | 5.2.D | A | A | A | Match |
| 5.2 | 4 | 5.2.C | A | A | A | Match |
| 5.3 | 1 | 5.3.A | D | D | D | Match |
| 5.3 | 2 | 5.3.B | C | C | C | Match |
| 5.3 | 3 | 5.3.A | B | B | B | Match |
| 5.3 | 4 | 5.3.B | C | C | C | Match |
| 5.4 | 1 | 5.4.A | A | A | A | Match |
| 5.4 | 2 | 5.4.C | B | B | B | Match |
| 5.4 | 3 | 5.4.B | C | C | C | Match |
| 5.4 | 4 | 5.4.A | D | D | D | Match |
| 5.5 | 1 | 5.5.A | B | B | B | Match |
| 5.5 | 2 | 5.5.B | A | A | A | Match |
| 5.5 | 3 | 5.5.A | D | D | D | Match |
| 5.5 | 4 | 5.5.B | B | B | B | Match |
| 5.6 | 1 | 5.6.C | C | C | C | Match |
| 5.6 | 2 | 5.6.D | D | D | D | Match |
| 5.6 | 3 | 5.6.B | C | C | C | Match |
| 5.6 | 4 | 5.6.E | A | A | A | Match |

## Generated practice, set 01

Each section compares the twelve blind answers with the published key. In packet and swap answers, A means allow and D means deny. The slash separates two swapped rule numbers. For key exchanges the slash separates encryption from decryption, with a comma between the two messages. In login answers the two counts precede the leading source and the suggested pattern.

### chmod

| No. | Blind | Published | Result |
|---:|---|---|---|
| 1 | `-rw--w---x group` | `-rw--w---x — group` | Match |
| 2 | `-r--r----- owner` | `-r--r----- — owner` | Match |
| 3 | `-r-xrwx--- group` | `-r-xrwx--- — group` | Match |
| 4 | `------x--- owner, group, other` | `------x--- — owner, group, other` | Match |
| 5 | `-rwxr----- owner, group, other` | `-rwxr----- — owner, group, other` | Match |
| 6 | `-rw-rwx--- owner, other` | `-rw-rwx--- — owner, other` | Match |
| 7 | `----r--rw- owner, other` | `----r--rw- — owner, other` | Match |
| 8 | `----r--r-- owner` | `----r--r-- — owner` | Match |
| 9 | `-r-xr--r-- owner` | `-r-xr--r-- — owner` | Match |
| 10 | `-rwxrwxr-- owner, group` | `-rwxrwxr-- — owner, group` | Match |
| 11 | `-r---w---- group` | `-r---w---- — group` | Match |
| 12 | `--wx-wxrwx group, other` | `--wx-wxrwx — group, other` | Match |

### file-access

| No. | Blind | Published | Result |
|---:|---|---|---|
| 1 | `owner read` | `owner — read` | Match |
| 2 | `other none` | `other — none` | Match |
| 3 | `other read execute` | `other — read, execute` | Match |
| 4 | `group read execute` | `group — read, execute` | Match |
| 5 | `owner none` | `owner — none` | Match |
| 6 | `other none` | `other — none` | Match |
| 7 | `group execute` | `group — execute` | Match |
| 8 | `other read` | `other — read` | Match |
| 9 | `other none` | `other — none` | Match |
| 10 | `other read write execute` | `other — read, write, execute` | Match |
| 11 | `other` | `other` | Match |
| 12 | `owner read` | `owner — read` | Match |

### key-exchange

| No. | Blind | Published | Result |
|---:|---|---|---|
| 1 | `shared / shared, J public / J private` | `shared → shared / J public → J private` | Match |
| 2 | `H public / H private, shared / shared` | `H public → H private / shared → shared` | Match |
| 3 | `K public / K private, shared / shared` | `K public → K private / shared → shared` | Match |
| 4 | `J public / J private, shared / shared` | `J public → J private / shared → shared` | Match |
| 5 | `D public / D private, shared / shared` | `D public → D private / shared → shared` | Match |
| 6 | `shared / shared, H public / H private` | `shared → shared / H public → H private` | Match |
| 7 | `I public / I private, L public / L private` | `I public → I private / L public → L private` | Match |
| 8 | `shared / shared, H public / H private` | `shared → shared / H public → H private` | Match |
| 9 | `shared / shared, C public / C private` | `shared → shared / C public → C private` | Match |
| 10 | `shared / shared, E public / E private` | `shared → shared / E public → E private` | Match |
| 11 | `A public / A private, E public / E private` | `A public → A private / E public → E private` | Match |
| 12 | `F public / F private, D public / D private` | `F public → F private / D public → D private` | Match |

### keyspace

| No. | Blind | Published | Result |
|---:|---|---|---|
| 1 | `2^184` | `2^184` | Match |
| 2 | `2^111` | `2^111` | Match |
| 3 | `+8 = 171` | `+8 → 171 bits` | Match |
| 4 | `A 512` | `A, factor 512` | Match |
| 5 | `+12 = 61` | `+12 → 61 bits` | Match |
| 6 | `B 8192` | `B, factor 8192` | Match |
| 7 | `2^116` | `2^116` | Match |
| 8 | `A 2` | `A, factor 2` | Match |
| 9 | `2^131` | `2^131` | Match |
| 10 | `B 2048` | `B, factor 2048` | Match |
| 11 | `+6 = 160` | `+6 → 160 bits` | Match |
| 12 | `+4 = 56` | `+4 → 56 bits` | Match |

### login-window

| No. | Blind | Published | Result |
|---:|---|---|---|
| 1 | `172.25.111.248=5, 172.25.111.72=4 / 172.25.111.248 / credential stuffing` | `172.25.111.248 = 5, 172.25.111.72 = 4 — 172.25.111.248 — credential stuffing` | Match |
| 2 | `172.25.229.71=7, 172.25.229.150=6 / 172.25.229.71 / credential stuffing` | `172.25.229.71 = 7, 172.25.229.150 = 6 — 172.25.229.71 — credential stuffing` | Match |
| 3 | `10.42.183.74=6, 10.42.183.154=4 / 10.42.183.74 / password spraying` | `10.42.183.74 = 6, 10.42.183.154 = 4 — 10.42.183.74 — password spraying` | Match |
| 4 | `10.42.51.108=7, 10.42.51.102=4 / 10.42.51.108 / credential stuffing` | `10.42.51.108 = 7, 10.42.51.102 = 4 — 10.42.51.108 — credential stuffing` | Match |
| 5 | `10.42.165.125=7, 10.42.165.213=4 / 10.42.165.125 / password spraying` | `10.42.165.125 = 7, 10.42.165.213 = 4 — 10.42.165.125 — password spraying` | Match |
| 6 | `10.42.227.196=5, 10.42.227.69=6 / 10.42.227.69 / credential stuffing` | `10.42.227.196 = 5, 10.42.227.69 = 6 — 10.42.227.69 — credential stuffing` | Match |
| 7 | `10.42.68.87=7, 10.42.68.251=6 / 10.42.68.87 / password spraying` | `10.42.68.87 = 7, 10.42.68.251 = 6 — 10.42.68.87 — password spraying` | Match |
| 8 | `10.42.214.243=6, 10.42.214.45=4 / 10.42.214.243 / online guessing` | `10.42.214.243 = 6, 10.42.214.45 = 4 — 10.42.214.243 — online guessing` | Match |
| 9 | `10.42.87.128=6, 10.42.87.144=5 / 10.42.87.128 / credential stuffing` | `10.42.87.128 = 6, 10.42.87.144 = 5 — 10.42.87.128 — credential stuffing` | Match |
| 10 | `172.25.228.1=4, 172.25.228.51=5 / 172.25.228.51 / insufficient evidence` | `172.25.228.1 = 4, 172.25.228.51 = 5 — 172.25.228.51 — insufficient evidence` | Match |
| 11 | `10.42.226.39=5, 10.42.226.57=4 / 10.42.226.39 / credential stuffing` | `10.42.226.39 = 5, 10.42.226.57 = 4 — 10.42.226.39 — credential stuffing` | Match |
| 12 | `10.42.75.213=7, 10.42.75.222=5 / 10.42.75.213 / credential stuffing` | `10.42.75.213 = 7, 10.42.75.222 = 5 — 10.42.75.213 — credential stuffing` | Match |

### numeric-to-string

| No. | Blind | Published | Result |
|---:|---|---|---|
| 1 | `-wx-wxrw-` | `-wx-wxrw-` | Match |
| 2 | `rwxr--r--` | `rwxr--r--` | Match |
| 3 | `rw--w----` | `rw--w----` | Match |
| 4 | `r-x-w-r--` | `r-x-w-r--` | Match |
| 5 | `r---wx--x` | `r---wx--x` | Match |
| 6 | `-w--w-rwx` | `-w--w-rwx` | Match |
| 7 | `----w--w-` | `----w--w-` | Match |
| 8 | `--xrw----` | `--xrw----` | Match |
| 9 | `r--r-----` | `r--r-----` | Match |
| 10 | `-wx--xrw-` | `-wx--xrw-` | Match |
| 11 | `rw---xr-x` | `rw---xr-x` | Match |
| 12 | `-w-rwx--x` | `-w-rwx--x` | Match |

### packet-trace

| No. | Blind | Published | Result |
|---:|---|---|---|
| 1 | `2A` | `rule 2 — Allow` | Match |
| 2 | `2D` | `rule 2 — Deny` | Match |
| 3 | `2A` | `rule 2 — Allow` | Match |
| 4 | `2D` | `rule 2 — Deny` | Match |
| 5 | `20A` | `rule 20 — Allow` | Match |
| 6 | `2D` | `rule 2 — Deny` | Match |
| 7 | `30A` | `rule 30 — Allow` | Match |
| 8 | `2D` | `rule 2 — Deny` | Match |
| 9 | `30D` | `rule 30 — Deny` | Match |
| 10 | `2A` | `rule 2 — Allow` | Match |
| 11 | `3A` | `rule 3 — Allow` | Match |
| 12 | `40A` | `rule 40 — Allow` | Match |

### request-class

| No. | Blind | Published | Result |
|---:|---|---|---|
| 1 | `none` | `no indicator` | Match |
| 2 | `none` | `no indicator` | Match |
| 3 | `XSS` | `cross-site scripting` | Match |
| 4 | `XSS` | `cross-site scripting` | Match |
| 5 | `SQL injection` | `SQL injection` | Match |
| 6 | `directory traversal` | `directory traversal` | Match |
| 7 | `none` | `no indicator` | Match |
| 8 | `XSS` | `cross-site scripting` | Match |
| 9 | `buffer overflow` | `buffer overflow` | Match |
| 10 | `buffer overflow` | `buffer overflow` | Match |
| 11 | `none` | `no indicator` | Match |
| 12 | `directory traversal` | `directory traversal` | Match |

### rule-swap

| No. | Blind | Published | Result |
|---:|---|---|---|
| 1 | `20/50A` | `rules 20 and 50 — Allow` | Match |
| 2 | `20/40A` | `rules 20 and 40 — Allow` | Match |
| 3 | `10/30A` | `rules 10 and 30 — Allow` | Match |
| 4 | `1/3A` | `rules 1 and 3 — Allow` | Match |
| 5 | `1/3A` | `rules 1 and 3 — Allow` | Match |
| 6 | `30/60D` | `rules 30 and 60 — Deny` | Match |
| 7 | `1/3A` | `rules 1 and 3 — Allow` | Match |
| 8 | `1/6A` | `rules 1 and 6 — Allow` | Match |
| 9 | `10/50D` | `rules 10 and 50 — Deny` | Match |
| 10 | `3/6A` | `rules 3 and 6 — Allow` | Match |
| 11 | `2/4A` | `rules 2 and 4 — Allow` | Match |
| 12 | `10/60A` | `rules 10 and 60 — Allow` | Match |

### string-to-numeric

| No. | Blind | Published | Result |
|---:|---|---|---|
| 1 | `315` | `315` | Match |
| 2 | `544` | `544` | Match |
| 3 | `754` | `754` | Match |
| 4 | `137` | `137` | Match |
| 5 | `217` | `217` | Match |
| 6 | `672` | `672` | Match |
| 7 | `372` | `372` | Match |
| 8 | `572` | `572` | Match |
| 9 | `413` | `413` | Match |
| 10 | `775` | `775` | Match |
| 11 | `220` | `220` | Match |
| 12 | `272` | `272` | Match |

## Files read

This is the complete repository-relative inventory of 440 files read directly or processed by the checks. It includes the study files checked for safety or link structure, the build metadata used by the offline environment, clean framework inputs and the Python modules loaded by the commands. Only the ten generated sets numbered 01 received the blind solve. The issue brief was the sole non-file input beyond general knowledge.

<details><summary>Clean specifications and environment inputs · 10 files</summary>

```text
pyproject.toml
specs/framework/README.md
specs/framework/skills.yaml
specs/framework/unit-1.yaml
specs/framework/unit-2.yaml
specs/framework/unit-3.yaml
specs/framework/unit-4.yaml
specs/framework/unit-5.yaml
specs/scope-boundaries.md
uv.lock
```

</details>

<details><summary>Study collection · 363 files</summary>

```text
study/README.md
study/assets/unit-1-privacy.svg
study/assets/unit-2-attack-phases.svg
study/assets/unit-2-defense-layers.svg
study/assets/unit-2-library-floorplan.svg
study/assets/unit-3-alert-threshold.svg
study/assets/unit-3-arp-poisoning.svg
study/assets/unit-3-segments.svg
study/assets/unit-4-first-match.svg
study/assets/unit-4-password-checks.svg
study/assets/unit-4-salted-hashing.svg
study/assets/unit-5/levels.svg
study/assets/unit-5/permission-string.svg
study/assets/unit-5/public-key-flow.svg
study/assets/unit-5/traversal-climb.svg
study/checklist.md
study/drills/README.md
study/drills/generated/chmod/seed-01-12-answers.md
study/drills/generated/chmod/seed-01-12.md
study/drills/generated/chmod/seed-02-12-answers.md
study/drills/generated/chmod/seed-02-12.md
study/drills/generated/chmod/seed-03-12-answers.md
study/drills/generated/chmod/seed-03-12.md
study/drills/generated/chmod/seed-04-12-answers.md
study/drills/generated/chmod/seed-04-12.md
study/drills/generated/chmod/seed-05-12-answers.md
study/drills/generated/chmod/seed-05-12.md
study/drills/generated/chmod/seed-06-12-answers.md
study/drills/generated/chmod/seed-06-12.md
study/drills/generated/chmod/seed-07-12-answers.md
study/drills/generated/chmod/seed-07-12.md
study/drills/generated/chmod/seed-08-12-answers.md
study/drills/generated/chmod/seed-08-12.md
study/drills/generated/chmod/seed-09-12-answers.md
study/drills/generated/chmod/seed-09-12.md
study/drills/generated/chmod/seed-10-12-answers.md
study/drills/generated/chmod/seed-10-12.md
study/drills/generated/file-access/seed-01-12-answers.md
study/drills/generated/file-access/seed-01-12.md
study/drills/generated/file-access/seed-02-12-answers.md
study/drills/generated/file-access/seed-02-12.md
study/drills/generated/file-access/seed-03-12-answers.md
study/drills/generated/file-access/seed-03-12.md
study/drills/generated/file-access/seed-04-12-answers.md
study/drills/generated/file-access/seed-04-12.md
study/drills/generated/file-access/seed-06-12-answers.md
study/drills/generated/file-access/seed-06-12.md
study/drills/generated/file-access/seed-10-12-answers.md
study/drills/generated/file-access/seed-10-12.md
study/drills/generated/file-access/seed-13-12-answers.md
study/drills/generated/file-access/seed-13-12.md
study/drills/generated/file-access/seed-14-12-answers.md
study/drills/generated/file-access/seed-14-12.md
study/drills/generated/file-access/seed-26-12-answers.md
study/drills/generated/file-access/seed-26-12.md
study/drills/generated/file-access/seed-53-12-answers.md
study/drills/generated/file-access/seed-53-12.md
study/drills/generated/key-exchange/seed-01-12-answers.md
study/drills/generated/key-exchange/seed-01-12.md
study/drills/generated/key-exchange/seed-02-12-answers.md
study/drills/generated/key-exchange/seed-02-12.md
study/drills/generated/key-exchange/seed-04-12-answers.md
study/drills/generated/key-exchange/seed-04-12.md
study/drills/generated/key-exchange/seed-05-12-answers.md
study/drills/generated/key-exchange/seed-05-12.md
study/drills/generated/key-exchange/seed-11-12-answers.md
study/drills/generated/key-exchange/seed-11-12.md
study/drills/generated/key-exchange/seed-15-12-answers.md
study/drills/generated/key-exchange/seed-15-12.md
study/drills/generated/key-exchange/seed-25-12-answers.md
study/drills/generated/key-exchange/seed-25-12.md
study/drills/generated/key-exchange/seed-32-12-answers.md
study/drills/generated/key-exchange/seed-32-12.md
study/drills/generated/key-exchange/seed-55-12-answers.md
study/drills/generated/key-exchange/seed-55-12.md
study/drills/generated/key-exchange/seed-69-12-answers.md
study/drills/generated/key-exchange/seed-69-12.md
study/drills/generated/keyspace/seed-01-12-answers.md
study/drills/generated/keyspace/seed-01-12.md
study/drills/generated/keyspace/seed-02-12-answers.md
study/drills/generated/keyspace/seed-02-12.md
study/drills/generated/keyspace/seed-03-12-answers.md
study/drills/generated/keyspace/seed-03-12.md
study/drills/generated/keyspace/seed-04-12-answers.md
study/drills/generated/keyspace/seed-04-12.md
study/drills/generated/keyspace/seed-05-12-answers.md
study/drills/generated/keyspace/seed-05-12.md
study/drills/generated/keyspace/seed-06-12-answers.md
study/drills/generated/keyspace/seed-06-12.md
study/drills/generated/keyspace/seed-07-12-answers.md
study/drills/generated/keyspace/seed-07-12.md
study/drills/generated/keyspace/seed-08-12-answers.md
study/drills/generated/keyspace/seed-08-12.md
study/drills/generated/keyspace/seed-09-12-answers.md
study/drills/generated/keyspace/seed-09-12.md
study/drills/generated/keyspace/seed-17-12-answers.md
study/drills/generated/keyspace/seed-17-12.md
study/drills/generated/login-window/seed-01-12-answers.md
study/drills/generated/login-window/seed-01-12.md
study/drills/generated/login-window/seed-02-12-answers.md
study/drills/generated/login-window/seed-02-12.md
study/drills/generated/login-window/seed-03-12-answers.md
study/drills/generated/login-window/seed-03-12.md
study/drills/generated/login-window/seed-04-12-answers.md
study/drills/generated/login-window/seed-04-12.md
study/drills/generated/login-window/seed-05-12-answers.md
study/drills/generated/login-window/seed-05-12.md
study/drills/generated/login-window/seed-06-12-answers.md
study/drills/generated/login-window/seed-06-12.md
study/drills/generated/login-window/seed-07-12-answers.md
study/drills/generated/login-window/seed-07-12.md
study/drills/generated/login-window/seed-08-12-answers.md
study/drills/generated/login-window/seed-08-12.md
study/drills/generated/login-window/seed-09-12-answers.md
study/drills/generated/login-window/seed-09-12.md
study/drills/generated/login-window/seed-10-12-answers.md
study/drills/generated/login-window/seed-10-12.md
study/drills/generated/numeric-to-string/seed-01-12-answers.md
study/drills/generated/numeric-to-string/seed-01-12.md
study/drills/generated/numeric-to-string/seed-04-12-answers.md
study/drills/generated/numeric-to-string/seed-04-12.md
study/drills/generated/numeric-to-string/seed-06-12-answers.md
study/drills/generated/numeric-to-string/seed-06-12.md
study/drills/generated/numeric-to-string/seed-07-12-answers.md
study/drills/generated/numeric-to-string/seed-07-12.md
study/drills/generated/numeric-to-string/seed-10-12-answers.md
study/drills/generated/numeric-to-string/seed-10-12.md
study/drills/generated/numeric-to-string/seed-11-12-answers.md
study/drills/generated/numeric-to-string/seed-11-12.md
study/drills/generated/numeric-to-string/seed-158-12-answers.md
study/drills/generated/numeric-to-string/seed-158-12.md
study/drills/generated/numeric-to-string/seed-18-12-answers.md
study/drills/generated/numeric-to-string/seed-18-12.md
study/drills/generated/numeric-to-string/seed-45-12-answers.md
study/drills/generated/numeric-to-string/seed-45-12.md
study/drills/generated/numeric-to-string/seed-88-12-answers.md
study/drills/generated/numeric-to-string/seed-88-12.md
study/drills/generated/packet-trace/seed-01-12-answers.md
study/drills/generated/packet-trace/seed-01-12.md
study/drills/generated/packet-trace/seed-02-12-answers.md
study/drills/generated/packet-trace/seed-02-12.md
study/drills/generated/packet-trace/seed-03-12-answers.md
study/drills/generated/packet-trace/seed-03-12.md
study/drills/generated/packet-trace/seed-04-12-answers.md
study/drills/generated/packet-trace/seed-04-12.md
study/drills/generated/packet-trace/seed-05-12-answers.md
study/drills/generated/packet-trace/seed-05-12.md
study/drills/generated/packet-trace/seed-06-12-answers.md
study/drills/generated/packet-trace/seed-06-12.md
study/drills/generated/packet-trace/seed-07-12-answers.md
study/drills/generated/packet-trace/seed-07-12.md
study/drills/generated/packet-trace/seed-08-12-answers.md
study/drills/generated/packet-trace/seed-08-12.md
study/drills/generated/packet-trace/seed-09-12-answers.md
study/drills/generated/packet-trace/seed-09-12.md
study/drills/generated/packet-trace/seed-10-12-answers.md
study/drills/generated/packet-trace/seed-10-12.md
study/drills/generated/request-class/seed-01-12-answers.md
study/drills/generated/request-class/seed-01-12.md
study/drills/generated/request-class/seed-02-12-answers.md
study/drills/generated/request-class/seed-02-12.md
study/drills/generated/request-class/seed-03-12-answers.md
study/drills/generated/request-class/seed-03-12.md
study/drills/generated/request-class/seed-04-12-answers.md
study/drills/generated/request-class/seed-04-12.md
study/drills/generated/request-class/seed-05-12-answers.md
study/drills/generated/request-class/seed-05-12.md
study/drills/generated/request-class/seed-06-12-answers.md
study/drills/generated/request-class/seed-06-12.md
study/drills/generated/request-class/seed-07-12-answers.md
study/drills/generated/request-class/seed-07-12.md
study/drills/generated/request-class/seed-08-12-answers.md
study/drills/generated/request-class/seed-08-12.md
study/drills/generated/request-class/seed-09-12-answers.md
study/drills/generated/request-class/seed-09-12.md
study/drills/generated/request-class/seed-12-12-answers.md
study/drills/generated/request-class/seed-12-12.md
study/drills/generated/rule-swap/seed-01-12-answers.md
study/drills/generated/rule-swap/seed-01-12.md
study/drills/generated/rule-swap/seed-02-12-answers.md
study/drills/generated/rule-swap/seed-02-12.md
study/drills/generated/rule-swap/seed-03-12-answers.md
study/drills/generated/rule-swap/seed-03-12.md
study/drills/generated/rule-swap/seed-04-12-answers.md
study/drills/generated/rule-swap/seed-04-12.md
study/drills/generated/rule-swap/seed-05-12-answers.md
study/drills/generated/rule-swap/seed-05-12.md
study/drills/generated/rule-swap/seed-06-12-answers.md
study/drills/generated/rule-swap/seed-06-12.md
study/drills/generated/rule-swap/seed-07-12-answers.md
study/drills/generated/rule-swap/seed-07-12.md
study/drills/generated/rule-swap/seed-08-12-answers.md
study/drills/generated/rule-swap/seed-08-12.md
study/drills/generated/rule-swap/seed-09-12-answers.md
study/drills/generated/rule-swap/seed-09-12.md
study/drills/generated/rule-swap/seed-10-12-answers.md
study/drills/generated/rule-swap/seed-10-12.md
study/drills/generated/string-to-numeric/seed-01-12-answers.md
study/drills/generated/string-to-numeric/seed-01-12.md
study/drills/generated/string-to-numeric/seed-03-12-answers.md
study/drills/generated/string-to-numeric/seed-03-12.md
study/drills/generated/string-to-numeric/seed-04-12-answers.md
study/drills/generated/string-to-numeric/seed-04-12.md
study/drills/generated/string-to-numeric/seed-05-12-answers.md
study/drills/generated/string-to-numeric/seed-05-12.md
study/drills/generated/string-to-numeric/seed-109-12-answers.md
study/drills/generated/string-to-numeric/seed-109-12.md
study/drills/generated/string-to-numeric/seed-27-12-answers.md
study/drills/generated/string-to-numeric/seed-27-12.md
study/drills/generated/string-to-numeric/seed-39-12-answers.md
study/drills/generated/string-to-numeric/seed-39-12.md
study/drills/generated/string-to-numeric/seed-55-12-answers.md
study/drills/generated/string-to-numeric/seed-55-12.md
study/drills/generated/string-to-numeric/seed-67-12-answers.md
study/drills/generated/string-to-numeric/seed-67-12.md
study/drills/generated/string-to-numeric/seed-84-12-answers.md
study/drills/generated/string-to-numeric/seed-84-12.md
study/drills/unit-1/topic-1.1/answers.md
study/drills/unit-1/topic-1.1/items/q01.yaml
study/drills/unit-1/topic-1.1/items/q02.yaml
study/drills/unit-1/topic-1.1/items/q03.yaml
study/drills/unit-1/topic-1.1/worksheet.md
study/drills/unit-1/topic-1.2/answers.md
study/drills/unit-1/topic-1.2/items/q01.yaml
study/drills/unit-1/topic-1.2/items/q02.yaml
study/drills/unit-1/topic-1.2/items/q03.yaml
study/drills/unit-1/topic-1.2/worksheet.md
study/drills/unit-1/topic-1.3/answers.md
study/drills/unit-1/topic-1.3/items/q01.yaml
study/drills/unit-1/topic-1.3/items/q02.yaml
study/drills/unit-1/topic-1.3/items/q03.yaml
study/drills/unit-1/topic-1.3/worksheet.md
study/drills/unit-1/topic-1.4/answers.md
study/drills/unit-1/topic-1.4/items/q01.yaml
study/drills/unit-1/topic-1.4/items/q02.yaml
study/drills/unit-1/topic-1.4/items/q03.yaml
study/drills/unit-1/topic-1.4/worksheet.md
study/drills/unit-1/topic-1.5/answers.md
study/drills/unit-1/topic-1.5/items/q01.yaml
study/drills/unit-1/topic-1.5/items/q02.yaml
study/drills/unit-1/topic-1.5/items/q03.yaml
study/drills/unit-1/topic-1.5/worksheet.md
study/drills/unit-2/topic-2.1/answers.md
study/drills/unit-2/topic-2.1/items/q01.yaml
study/drills/unit-2/topic-2.1/items/q02.yaml
study/drills/unit-2/topic-2.1/items/q03.yaml
study/drills/unit-2/topic-2.1/items/q04.yaml
study/drills/unit-2/topic-2.1/worksheet.md
study/drills/unit-2/topic-2.2/answers.md
study/drills/unit-2/topic-2.2/items/q01.yaml
study/drills/unit-2/topic-2.2/items/q02.yaml
study/drills/unit-2/topic-2.2/items/q03.yaml
study/drills/unit-2/topic-2.2/worksheet.md
study/drills/unit-2/topic-2.3/answers.md
study/drills/unit-2/topic-2.3/items/q01.yaml
study/drills/unit-2/topic-2.3/items/q02.yaml
study/drills/unit-2/topic-2.3/items/q03.yaml
study/drills/unit-2/topic-2.3/worksheet.md
study/drills/unit-2/topic-2.4/answers.md
study/drills/unit-2/topic-2.4/items/q01.yaml
study/drills/unit-2/topic-2.4/items/q02.yaml
study/drills/unit-2/topic-2.4/items/q03.yaml
study/drills/unit-2/topic-2.4/worksheet.md
study/drills/unit-3/topic-3.1/answers.md
study/drills/unit-3/topic-3.1/items/q01.yaml
study/drills/unit-3/topic-3.1/items/q02.yaml
study/drills/unit-3/topic-3.1/items/q03.yaml
study/drills/unit-3/topic-3.1/worksheet.md
study/drills/unit-3/topic-3.2/answers.md
study/drills/unit-3/topic-3.2/items/q01.yaml
study/drills/unit-3/topic-3.2/items/q02.yaml
study/drills/unit-3/topic-3.2/items/q03.yaml
study/drills/unit-3/topic-3.2/worksheet.md
study/drills/unit-3/topic-3.3/answers.md
study/drills/unit-3/topic-3.3/items/q01.yaml
study/drills/unit-3/topic-3.3/items/q02.yaml
study/drills/unit-3/topic-3.3/items/q03.yaml
study/drills/unit-3/topic-3.3/worksheet.md
study/drills/unit-3/topic-3.4/answers.md
study/drills/unit-3/topic-3.4/items/q01.yaml
study/drills/unit-3/topic-3.4/items/q02.yaml
study/drills/unit-3/topic-3.4/items/q03.yaml
study/drills/unit-3/topic-3.4/items/q04.yaml
study/drills/unit-3/topic-3.4/worksheet.md
study/drills/unit-3/topic-3.5/answers.md
study/drills/unit-3/topic-3.5/items/q01.yaml
study/drills/unit-3/topic-3.5/items/q02.yaml
study/drills/unit-3/topic-3.5/items/q03.yaml
study/drills/unit-3/topic-3.5/items/q04.yaml
study/drills/unit-3/topic-3.5/worksheet.md
study/drills/unit-4/topic-4.1/answers.md
study/drills/unit-4/topic-4.1/items/q01.yaml
study/drills/unit-4/topic-4.1/items/q02.yaml
study/drills/unit-4/topic-4.1/items/q03.yaml
study/drills/unit-4/topic-4.1/items/q04.yaml
study/drills/unit-4/topic-4.1/worksheet.md
study/drills/unit-4/topic-4.2/answers.md
study/drills/unit-4/topic-4.2/items/q01.yaml
study/drills/unit-4/topic-4.2/items/q02.yaml
study/drills/unit-4/topic-4.2/items/q03.yaml
study/drills/unit-4/topic-4.2/items/q04.yaml
study/drills/unit-4/topic-4.2/worksheet.md
study/drills/unit-4/topic-4.3/answers.md
study/drills/unit-4/topic-4.3/items/q01.yaml
study/drills/unit-4/topic-4.3/items/q02.yaml
study/drills/unit-4/topic-4.3/items/q03.yaml
study/drills/unit-4/topic-4.3/items/q04.yaml
study/drills/unit-4/topic-4.3/worksheet.md
study/drills/unit-4/topic-4.4/answers.md
study/drills/unit-4/topic-4.4/items/q01.yaml
study/drills/unit-4/topic-4.4/items/q02.yaml
study/drills/unit-4/topic-4.4/items/q03.yaml
study/drills/unit-4/topic-4.4/items/q04.yaml
study/drills/unit-4/topic-4.4/worksheet.md
study/drills/unit-5/topic-5.1/answers.md
study/drills/unit-5/topic-5.1/items/q01.yaml
study/drills/unit-5/topic-5.1/items/q02.yaml
study/drills/unit-5/topic-5.1/items/q03.yaml
study/drills/unit-5/topic-5.1/items/q04.yaml
study/drills/unit-5/topic-5.1/worksheet.md
study/drills/unit-5/topic-5.2/answers.md
study/drills/unit-5/topic-5.2/items/q01.yaml
study/drills/unit-5/topic-5.2/items/q02.yaml
study/drills/unit-5/topic-5.2/items/q03.yaml
study/drills/unit-5/topic-5.2/items/q04.yaml
study/drills/unit-5/topic-5.2/worksheet.md
study/drills/unit-5/topic-5.3/answers.md
study/drills/unit-5/topic-5.3/items/q01.yaml
study/drills/unit-5/topic-5.3/items/q02.yaml
study/drills/unit-5/topic-5.3/items/q03.yaml
study/drills/unit-5/topic-5.3/items/q04.yaml
study/drills/unit-5/topic-5.3/worksheet.md
study/drills/unit-5/topic-5.4/answers.md
study/drills/unit-5/topic-5.4/items/q01.yaml
study/drills/unit-5/topic-5.4/items/q02.yaml
study/drills/unit-5/topic-5.4/items/q03.yaml
study/drills/unit-5/topic-5.4/items/q04.yaml
study/drills/unit-5/topic-5.4/worksheet.md
study/drills/unit-5/topic-5.5/answers.md
study/drills/unit-5/topic-5.5/items/q01.yaml
study/drills/unit-5/topic-5.5/items/q02.yaml
study/drills/unit-5/topic-5.5/items/q03.yaml
study/drills/unit-5/topic-5.5/items/q04.yaml
study/drills/unit-5/topic-5.5/worksheet.md
study/drills/unit-5/topic-5.6/answers.md
study/drills/unit-5/topic-5.6/items/q01.yaml
study/drills/unit-5/topic-5.6/items/q02.yaml
study/drills/unit-5/topic-5.6/items/q03.yaml
study/drills/unit-5/topic-5.6/items/q04.yaml
study/drills/unit-5/topic-5.6/worksheet.md
study/glossary.md
study/guides/README.md
study/guides/unit-1.md
study/guides/unit-2.md
study/guides/unit-3.md
study/guides/unit-4.md
study/guides/unit-5.md
study/plan.md
study/reference/README.md
study/reference/crypto-and-hashing.md
study/reference/firewall-tables.md
study/reference/log-indicators.md
study/reference/permissions.md
```

</details>

<details><summary>Tooling read or imported · 67 files</summary>

```text
tools/apcy/__init__.py
tools/apcy/assemble.py
tools/apcy/blocks.py
tools/apcy/blueprint.py
tools/apcy/blueprint_cli.py
tools/apcy/blueprint_constants.py
tools/apcy/calibration.py
tools/apcy/cli.py
tools/apcy/content_artifacts.py
tools/apcy/content_lint.py
tools/apcy/content_text.py
tools/apcy/council.py
tools/apcy/drafted.py
tools/apcy/drill_bank.py
tools/apcy/drill_checks.py
tools/apcy/drill_sheets.py
tools/apcy/drills/__init__.py
tools/apcy/drills/crypto.py
tools/apcy/drills/files.py
tools/apcy/drills/model.py
tools/apcy/drills/network.py
tools/apcy/drills/records.py
tools/apcy/dupes/__init__.py
tools/apcy/dupes/bank.py
tools/apcy/dupes/checks.py
tools/apcy/dupes/guides.py
tools/apcy/dupes/minhash.py
tools/apcy/dupes/normalize.py
tools/apcy/dupes/report.py
tools/apcy/dupes/waivers.py
tools/apcy/example_grammar.py
tools/apcy/framework.py
tools/apcy/framework_constants.py
tools/apcy/frq.py
tools/apcy/guard.py
tools/apcy/keyrules.py
tools/apcy/package.py
tools/apcy/pdf/__init__.py
tools/apcy/pdf/blocks.py
tools/apcy/pdf/checks.py
tools/apcy/pdf/documents.py
tools/apcy/pdf/report.py
tools/apcy/pdf/student.py
tools/apcy/rulelib.py
tools/apcy/schemas.py
tools/apcy/study.py
tools/apcy/validate.py
tools/apcy/verify/__init__.py
tools/apcy/verify/helpers/__init__.py
tools/apcy/verify/helpers/addresses.py
tools/apcy/verify/helpers/firewall.py
tools/apcy/verify/helpers/hashes.py
tools/apcy/verify/helpers/indicators.py
tools/apcy/verify/helpers/keys.py
tools/apcy/verify/helpers/logs.py
tools/apcy/verify/helpers/permissions.py
tools/apcy/verify/hooks/__init__.py
tools/apcy/verify/hooks/addresses.py
tools/apcy/verify/hooks/firewall.py
tools/apcy/verify/hooks/hashes.py
tools/apcy/verify/hooks/keys.py
tools/apcy/verify/hooks/logs.py
tools/apcy/verify/hooks/permissions.py
tools/apcy/verify/items.py
tools/apcy/verify/registry.py
tools/apcy/verify/runner.py
tools/apcy/yamlio.py
```

</details>
