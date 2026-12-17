# Issue #63 blind solve — recorded BEFORE any key, evidence, metadata or verification was viewed
Source: blindA.md / blindB.md (id, stimulus, stem, options only; exported via git archive f62c30b / b992706).

## Candidate A (f62c30b)
| id | ans | reasoning |
|---|---|---|
| 4-1-q01 | B | keylogger = records keystrokes; A rootkit, C ransomware, D worm |
| 4-1-q02 | D | built-in roller chip is embedded; others are PC/mobile/server |
| 4-1-q03 | B | autorun from removable media; offline so network options irrelevant |
| 4-1-q04 | A | raises impact (physical loss); D only tweaks already-high likelihood with trivial impact |
| 4-2-q01 | C | rehash with same salt/settings, compare |
| 4-2-q02 | B | password + security question = both knowledge |
| 4-2-q03 | D | history 2 -> 6 |
| 4-2-q04 | C | booking single factor open; archive needs card |
| 4-3-q01 | A | credential guidance = password manager |
| 4-3-q02 | C | signature update added pattern |
| 4-3-q03 | A | only record 1 runs July edition |
| 4-3-q04 | D | first-match: A hits rule1 deny; B UDP->rule4; C 8443 rule3; D rule2 allow |
| 4-4-q01 | D | file in malware-associated folder = file IOC; rest behavioral |
| 4-4-q02 | B | server 440<=600 hybrid; controller 120 fits only sig 90 |
| 4-4-q03 | C | 2 vs 1 threats, 4s vs 1s |
| 4-4-q04 | A | aflint 3 fails (lines 2,4,6), mvale 2, lneri 1 |
| 5-1-q01 | C | buffer overflow |
| 5-1-q02 | A | guest read on proof only |
| 5-1-q03 | D | high likelihood+sensitive read-only -> high confidentiality |
| 5-1-q04 | B | second reader via bookmark sees it -> stored |
| 5-2-q01 | B | key storage = crypto policy |
| 5-2-q02 | D | in use = open in editor |
| 5-2-q03 | A | rw-rw---- minus ug w -> r--r----- |
| 5-2-q04 | A | RBAC duties + rule-based hold |
| 5-3-q01 | D | ciphertext + key |
| 5-3-q02 | C | -e in index.txt out lessons.bin |
| 5-3-q03 | B | symmetric shared key |
| 5-3-q04 | C | AES block 16 bytes regardless of key; 54<60 |
| 5-4-q01 | A | recipient private |
| 5-4-q02 | B | genrsa generates key pair (private key file) |
| 5-4-q03 | C | same-algorithm comparison only. NOTE: B (RSA-4096 > AES-128) is factually true (~140-bit vs 128-bit security) though not justifiable "by bit counts alone" — mild double-key risk |
| 5-4-q04 | D | old pair message only |
| 5-5-q01 | B | sharing off by default |
| 5-5-q02 | A | form1 strips space (sanitize), form2 rejects |
| 5-5-q03 | D | gap is prompt disclosure (transparency) |
| 5-5-q04 | B | ambiguous range -> reject and re-ask |
| 5-6-q01 | C | decoy only detects decoy access |
| 5-6-q02 | D | seats.csv digest equals index.txt |
| 5-6-q03 | C | DLP real-time for loans, digest nightly posters (free) |
| 5-6-q04 | A | script tags in Title (plain text) |

## Candidate B (b992706)
| id | ans | reasoning |
|---|---|---|
| 4-1-q01 | A | keylogger |
| 4-1-q02 | C | fixed instructions inside lift = embedded |
| 4-1-q03 | C | adds sensitive data (impact) + unpatched critical flaw (likelihood) |
| 4-1-q04 | D | no local detection/quarantine |
| 4-2-q01 | D | possession |
| 4-2-q02 | B | 40 hex = 160 bits = SHA-1 |
| 4-2-q03 | A | dictionary hits word, not random |
| 4-2-q04 | C | A 10 chars; B no upper; D no lower; C 17 chars all classes |
| 4-3-q01 | B | approved list + request form |
| 4-3-q02 | D | A,B hit rule1 (10.42.9.0/24); C falls to rule5; D rule3 /16 allow |
| 4-3-q03 | A | stale DB misses |
| 4-3-q04 | C | study-02 on 5.1 |
| 4-4-q01 | B | digest match = file IOC |
| 4-4-q02 | A | orenn 3 fails from one IP; others spray |
| 4-4-q03 | D | EDR on laptop, sig on screen, none on controller |
| 4-4-q04 | B | anomaly baseline |
| 5-1-q01 | D | stored XSS |
| 5-1-q02 | A | /srv/www/pinecross/covers + ../ x3 = /srv -> /srv/etc/passwd (B /etc/passwd would need 4+ levels). If key is B, key is WRONG |
| 5-1-q03 | B | moderate; A's "whatever its likelihood" reasoning flawed. Tier rating debatable — check framework tiers |
| 5-1-q04 | C | customer orders edit is overbroad |
| 5-2-q01 | C | clinic treatment notes = PHI |
| 5-2-q02 | A | rw-rw-r-- minus go w -> rw-r--r-- |
| 5-2-q03 | D | star property no write down |
| 5-2-q04 | B | AES key length clause |
| 5-3-q01 | C | keyspace |
| 5-3-q02 | D | -aes-128-cbc -e in seats out lessons |
| 5-3-q03 | A | symmetric, team keeps key |
| 5-3-q04 | B | 2^16 |
| 5-4-q01 | B | recipient private |
| 5-4-q02 | C | average half of 2^20 = 2^19 |
| 5-4-q03 | D | compare within one algorithm |
| 5-4-q04 | A | public.pem, -encrypt -pubin. NOTE: raw RSA pkeyutl caps input ~245 bytes; a real loans.csv likely exceeds it |
| 5-5-q01 | C | secure by default |
| 5-5-q02 | D | strip chars = sanitize |
| 5-5-q03 | B | quotes/semicolons reach SQL. NOTE: D arguable via nested <scr<script>ipt> single-pass bypass |
| 5-5-q04 | A | prompt detailed disclosure |
| 5-6-q01 | B | decoy alert real-time |
| 5-6-q02 | D | loans = boats digest |
| 5-6-q03 | C | decoy touched off-hours unfamiliar device |
| 5-6-q04 | A | row 4 SQLi, row 3 XSS |
