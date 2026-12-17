# Issue #60 · Independent clean-room verdict

**Choose A (3982140), 91/100. B (7f96057) scores 68/100.** A passes the required gates on base `169bc6e`, teaches the full command inventory with one filename substitution, and consistently distinguishes suspicious activity from confirmed harm. B has stronger worked comparisons and several tests worth taking. Its two failing gates and unsupported conclusions about login success, network redirection and unchanged files rule it out as submitted.

| Criterion | Weight | A | B | Basis |
|---|---:|---:|---:|---|
| Gates, safety and namespace separation | 20 | 20 | 8 | B fails registry and safety on the same filename. Both use study addresses and disposable credentials. |
| Commands, key reasoning and hashes | 20 | 18 | 15 | A covers 17 forms and could clarify the substituted filename. B prints nine exactly and mislabels one AES operand. |
| Evidence coverage and detection tables | 20 | 18 | 18 | A covers all four network clues in examples. B adds digest records and clearer tool comparisons. |
| Accuracy of the conclusions | 20 | 19 | 10 | A gives plausible alternatives and limits. Several B annotations contradict their own caveats. |
| Tests and independent reproducibility | 10 | 7 | 9 | A directly compares files. B tests more structure, helpers and arithmetic. Both leave gaps. |
| Quick-reference teaching quality | 10 | 9 | 8 | A is easier to scan. B offers useful worked sequences but buries key ideas under setup and repeated explanations. |
| **Total** | **100** | **91** | **68** | Scores are reviewer judgments. A required gate failure blocks acceptance regardless of score. |

## Reproduction and gate results

I used the issue body, certified framework and scope boundaries, calibration formats, registry and repository tooling. I extracted the same base into separate temporary archives, then overlaid only `study/reference` and `tests/test_study_reference.py` from each candidate. No checkout changes or remote writes. I excluded UI specs, audits, outside references and other reviews. Base test dependencies were present in the final runs. Four UI-only tests skipped in each archive as intended.

| Local check | A | B |
|---|---|---|
| Locked offline setup, Python 3.12.13, Ruff | Pass | Pass |
| `make -k check` and full pytest | Exit 0, 1,885 passed, 4 skipped | Exit 2, 1,893 passed, 2 failed, 4 skipped |
| Candidate tests alone | 5 passed | 15 passed |
| All 14 registered commands run individually | 14 passed | 12 passed, 2 failed |
| Explicit reference lint, coverage, run-examples | All pass, 19 distinct LO and 85 EK tags | All pass, 20 distinct LO and 106 EK tags |

The default coverage command scans guides. I also ran `apcy study coverage study/reference` and checked the headings against the index. Valid identifiers do not establish that the surrounding text teaches them. The other gates passed, including guard, framework, validation, compilation, style, duplicates, fixture verification and both blueprint checks. The three style warnings were shared fixture warnings. The duplicate check had no bank items to compare.

**Blocking B finding.** Both failed pytest cases are `test_checked_in_fixtures_pass_each_gate` in `tests/test_content_lint.py` (args0 and args1). Running `apcy registry check` and `apcy lint safety` independently reproduced seven findings each at crypto lines 96, 101, 115, 132, 138, 145 and 168. The base file-extension list lacks `enc`, so the scanner interprets `test.enc` as an unregistered, unreserved domain. This is a filename classification problem. I found no exam artifact reuse. Keep A’s `cipher` spelling, explain that it is the ciphertext filename, and retain a narrow operand substitution in the command test. No registry exception is needed.

**Namespace check.** I checked 17 distinct IPs in A and seven in B against the study block `10.42.0.0/16`. Both use `desk-01` and `mvale` where applicable, with the study domain `pinecross.test`. All five exam namespaces are empty at this base. B’s card numbers are fictional patron identifiers. The check establishes separation for the current registry only.

## Command inventory and example verification

Line numbers below refer to the candidate Markdown files. I found 17 command entries marked taught in Unit 5. The issue excludes permission and firewall **tables**. I counted the file-access command forms under the explicit requirement to explain every taught command. Even if the intended scope were only the nine crypto and hash forms, the winner would be unchanged.

| Framework entry | A · crypto-and-hashing.md | B · crypto-and-hashing.md |
|---|---|---|
| EK-5.2.D.4, .6, .7 · 8 | 172–186 covers listing, ACL inspection, numeric and symbolic modes in bullets. I ran the six concrete forms on disposable files. Modes 750, 543 and 777 matched the permission helper. Adding `ug+rx` changed 604 to 754. Both templates explain their placeholders. | Absent. Test lines 96–108 filter out topic 5.2 before counting nine. |
| EK-5.3.B.4 · 2 | 51–67 explains both AES commands, the password placeholder, input, output and runnable flag substitution. | 96–132 prints both exactly. Line 108 wrongly suggests `test` supplies the ciphertext for decryption. The printed decrypt command reads `test.enc`. Explain each input separately. |
| EK-5.4.C.3 · 4 | 82–97 explains generation, extraction, public encryption and private decryption, including the overwrite. | 138–187 gives a particularly useful argument-by-argument table and identifies the default PEM output. |
| EK-5.6.D.2 · 3 | 126–149 names all three tools, files and algorithm arguments. | 189–233 groups the three forms in a compact table and shows the PowerShell fields. |

A matches 13 forms literally and all 17 with just the ciphertext operand normalized in four commands. B matches nine literally. Both sheets label exam syntax and warn against real command-line secrets. I separately ran each sheet’s printed AES and RSA exam forms on a disposable 16-byte input and confirmed exact recovery, including the RSA output name. The runnable blocks correctly substitute `-pass` for `-k` and rely on default PEM where the closed grammar excludes `-outform`.

For every runnable block I used the base parser and argument validator, a new empty directory and isolated subprocesses. All seven stdout streams matched the printed output byte for byte. I also compared the recovered files with copies taken before encryption. Sizes below are observed byte counts on OpenSSL 4.1.1.

| Example | A | B |
|---|---|---|
| AES | L69, 16 → 48 → 16, equal bytes. Printed sizes alone would be insufficient. A’s test reads both files. | L115, 25 → 48 → 25, equal bytes. Printed content and both digests agree. |
| RSA | L99, 16 → 256 → 16, equal bytes. Public export and private recovery succeeded. | L168, 25 → 256 → 25, equal bytes. The 256-byte ciphertext agrees with the 2048-bit example. |
| Bash hash | L129, empty file, SHA-256 begins `e3b0c44298fc`. | L201, 25 bytes including the newline, SHA-256 begins `f4ae84cd28dc`. |
| Zsh and PowerShell | L137–149, same empty-file digest. | L211–233, same 25-byte digest. |
| Metadata and content change | No separate block. The text distinguishes a content change from copying or restoration. | L264, mode changed from 644 to 600 and timestamp changed with the digest unchanged. Replacing the bytes changed the digest to `924066d62f3a…`. Both printed evidence pairs also agree. |

Both candidates correctly keep Zsh and PowerShell outside the runnable suite. As independent spot checks I ran both installed tools against each file and compared all 64 digits with the hash helper and Python SHA-256, allowing case differences. PowerShell path and display width are environment-dependent.

Both key tables agree with the key helper for both directions. A makes the recipient easy to identify and adds public-key ownership verification. B’s keyspace rows for 1, 4, 8, 16 and 20 bits match the index’s half-space convention. A more accurately labels it an approximation for a search without repeats. For one bit the mean successful position is 1.5, so B should label the column as the course approximation. Both correctly separate AES block size from key length and limit bit-count comparisons to one algorithm.

Both explain salting, online versus offline guessing, spraying, stolen and default credentials, dictionary, exhaustive and precomputed attacks. B’s salt comparison is especially clear. B crypto L256 asserts equal content categorically despite acknowledging collisions at L243. Its test L209 requires that wording. Use A’s calibrated conclusion of strong evidence with a secure hash and trusted baseline. Also replace B log L185’s claim that different algorithms never match with a requirement to compare like algorithms.

## Log evidence by EK and example

I full-matched every row against its family in `specs/calibration.yaml`, checked row prefixes and used the base log or digest parser. **A passed 47 rows in 20 excerpts** including the three ARP table cells. The totals were 25 system, 10 auth, 4 compact web, 2 combined web, 3 firewall and 3 ARP. **B passed 71 rows in 18 excerpts** including two digest lists. The totals were 22 system, 20 auth, 14 combined web, 7 firewall, 4 ARP and 4 digest. The following matrix identifies the evidence and checks its interpretation. Ranges identify printed data rows in `log-indicators.md`.

| EK and event | A | B |
|---|---|---|
| EK-1.2.A.2, EK-4.4.D.1 · guessing | 29–31, three failures for one user and source over two seconds. Saved-password retry is plausible. | 198–203, five failures then a success. Failures span five elapsed seconds and all six rows span six. A success warrants investigation and precaution, without establishing who signed in. |
| EK-4.4.D.2 · stolen password | 41–42, changed address and overnight hour. Appropriately allows remote work. | 218–220, two daytime successes then a new overnight address. “Never used” and “first-try” require fuller history than these three successes provide. |
| EK-4.4.D.3 · spray | 52–53, 24 failures across 24 accounts, then 31 across 31. Cannot infer overlap or a common password. | 235–240, six cards over two elapsed seconds, one success. Line 244 claims a common password and compromise. Neither follows from the rows. The caveat at L248 undercuts that claim. |
| EK-4.4.D.4 · stuffing | 64–66, one source and three device denials carrying an explicit factory-pair signal. | 255–259, four attempts, a success and a default warning. The extra label distinguishes this from a spray. It cannot establish who used the login or that the default was never changed and restored. |
| EK-4.4.D.5 · offline guessing | 74–78 explains why a service has no attempts to record and when to reset. | 211 and 371 correctly explain the same blind spot. No invented login evidence needed. |
| EK-2.4.C.3, EK-2.2.A.2–3 · piggybacking and tailgating | 269, 19 seconds versus 4. 279–280, 15 versus 3 plus a count of two. Good separation of extra entry from awareness. | 298–302, 37 seconds versus 4–5 and a denied badge at zero. Correctly withholds entrant count and awareness. |
| EK-3.5.E.3 · ARP poisoning | 114–116, the first IP switches to the second MAC. Good inventory check and no claim the mapping was accepted. | 320–323, two later gateway claims use another device’s MAC. L328 overstates redirection. Check the accepted table and traffic before concluding any rerouting. |
| EK-3.5.E.7 · network indicators | 162–164, three blocked ports in one second. 174–175, flagged destination, unexpected port and 7,200 versus 180 requests, exactly 40×. Good caveats about authorization and demand. | 339–345, six blocked probes and one allowed outbound attempt to a flagged address. An allowed initial packet cannot establish a completed connection. Volume and app mismatch appear only in prose. |
| EK-4.4.A.4–6 · host, file and behavior | 189–191, install, known-malware digest and setting change. 202–204, denied elevation followed by file activity. The denial remains distinct from later access. | 274–278, two denials, install, service start and disabled protection. Approval status at L282–283 requires a change record or explicit scenario assumption. File indicators are described. |
| EK-5.6.A.1–2 · unusual access and decoys | 202–204, decoy open and restricted copy. The backup alternative and limits on external transfer are appropriate. | 137–141, normal files then overnight payroll access, copy and deletion. 156, decoy alert. Strong sequence and benign scanner alternative. |
| EK-5.6.A.3, EK-5.6.C.3 · changed digest and invisible reads | Crypto 112–124 and log 210, 308–310 cover the rule and limits. No paired digest example in the log sheet. | 172–173 and 179–180, one changed pair and one matching pair, both verified. Describe the matching pair as no detected difference at the two measurements. |
| EK-5.6.E.1 · SQL injection | 221–222, unexpected keyword in a numeric field and rejection. A modest signal with a practical follow-up. | 37–42, useful ordinary title and apostrophe controls. Response ratio 98,211 ÷ 4,120 ≈ 23.84. Suspicious rows span **39 seconds**, contradicting L51. L48’s server error cannot establish a database failure. |
| EK-5.6.E.2 · XSS | 233–234, detector summary and rejected input. A safe example, though the detector supplies the classification for the reader. | 64–66 and 76–79, useful distinction between reflected and stored indicators and a normal script resource. A request or referral cannot prove a visitor’s identity, intent, reflection or execution. |
| EK-5.6.E.3 · overflow attempt | 244–245, 40 digits in a two-digit field. The normal request has the larger response. Excellent check on which length matters. | 94–95 and 99–100, 240 versus 11 characters and a simultaneous crash, restart one second later. Correlation supports investigation. A specific memory overwrite remains unproven. |
| EK-5.6.E.4 · traversal | 256–257, anomalous parent segment and denial. No evidence of file disclosure. | 115–117, ordinary, suspicious and encoded request variants. The status and size cannot establish the returned file. |

### Additional network examples

The Unit 3 open point explicitly says LO-3.5.E extends beyond reading log files. I did not penalize B for explaining these five sensor or traffic checks in its table at L355–365. Its test’s `LOG_BLIND` label is too strong. A shows how an instrumented service might record the measurements and includes alternatives and limits.

| EK | A rows | Verified reading |
|---|---|---|
| EK-3.5.E.1 · evil twin | 89–90 | One look-alike name in a survey. Inventory and transmitter location matter. |
| EK-3.5.E.2 · jamming | 101–103 | East goes from 18 to zero connected with high noise. West remains connected. Intent remains unknown. |
| EK-3.5.E.4 · MAC flooding | 126–127 | One to 920 new sources over equal windows and a full table. A newly attached switch is an alternative. |
| EK-3.5.E.5 · DNS poisoning | 138–140 | Visits drop from 418 to 7 in equal windows, with an unexpected answer. Check approved changes. |
| EK-3.5.E.6 · Smurf | 150–151 | One to 650 broadcast requests in equal intervals. The example supplies the broadcast address. Victim impact requires further evidence. |

### What the helpers actually check

- A’s test checks regexes and row numbers, including a table extracted by its exact header. Its family-set assertion still passed when I removed the spray section in a disposable copy. Add a per-EK presence check and semantic parsing. Keep A’s direct byte equality test.
- B checks the parser, EK sections, some numeric claims, namespace tokens, key directions and hash outputs. Its command test still passed when I removed the AES input explanation in a disposable copy. It checks words anywhere in code spans. Its round-trip test inspects expected hashes, complemented by a separate execution test.
- Parsing and grouping differ. A’s spray and stuffing rows use `source=`, which the source grouper skips. B’s numbered cards are outside the account grouper’s recognized forms. B’s guestbook rows 76–77 parse, but grouping by source raises `LogError` because of punctuation attached to the address. These rows meet the calibration requirement. Reuse in computed questions would need separate field checks.

## Recommended corrections and ports

1. **Keep A’s structure and tests for exact recovery.** Explain the extensionless ciphertext operand in the student text. Preserve the password warning and short setup. Keep key comparison within one algorithm. Add a short phrase about generating a pair together and replacing both keys after compromise.
2. **Port B’s strongest teaching devices selectively.** Use the compact three-shell and salt comparisons, a short pair of verified baseline/current digest lists, and a normal input beside a suspicious one. Keep A’s distinctions between alert, attempt, acceptance and harm. Avoid B’s repeated fixed-key setup and unnecessary live-looking details.
3. **Strengthen A’s detection tables.** Both cover signature, anomaly and hybrid methods, NIDS, NIPS, SIEM, EDR, DLP, decoys, digests and log analysis. Borrow B’s separate timing column, AI probability and threshold example (EK-3.5.B.2–4), corrective classification for NIPS, and explicit relative false-negative risk. Add B’s missing-records caveat (EK-2.1.C.7).
4. **Port the useful tests without freezing prose.** Check each required EK against an excerpt, parse all rows and digest pairs, and test key direction, counts and elapsed times. Avoid equating tag presence with delivery. For example, B tags EK-5.6.B.3 and EK-5.5.B.2 without explaining regulatory monitoring requirements or the distinction between sanitizing and rejecting input. Its topic lists omit tagged topics as well.
5. **For publication**, list the EK mapping above in the PR and attach the actual merged-base content run and gate summary. This verdict records local archive results only. No hosted run or PR was reviewed or created.

