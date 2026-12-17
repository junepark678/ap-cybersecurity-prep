# Issue #59 · Independent clean-room verdict

**Choose A (`58f1fcb`) over B (`6b1e17d`) on base `169bc6e`.** A teaches the rule that matters most here. Every constrained field still has to match, even on the last row. Its two adjacent source addresses, repeated SSH packet and final outside-prefix check each isolate a single cause. B gets every printed answer right but gives two incorrect firewall generalizations that can change a student's next answer.

| Reviewer criterion | Weight | A | B |
|---|---:|---:|---:|
| Accuracy of examples and surrounding explanations | 40 | 40 | 29 |
| Sequencing, practice value and ease of lookup | 25 | 24 | 20 |
| Verification of printed material and regression protection | 20 | 16 | 19 |
| Scope, brevity and framework alignment | 15 | 15 | 13 |
| **Total** | **100** | **95** | **81** |

These are my weights. I gave the most weight to whether students can apply the explanation to a new case. Both candidates meet the enumerated mechanical checks. A is usable as written. B needs corrections before publication.

## Decisive findings

1. **B treats an inbound TCP deny as universal.** In `firewall-tables.md` lines 64–74, the example with inbound direction and TCP still tests both fields. I evaluated that row alone with an allow default. B's own inbound UDP 161 packet and an outbound TCP 443 packet both reached the default with no matching rule. Use B's actual rule 50 as the universal example. A later row is unreachable only for packets covered earlier. A's rule 5 and its outbound explanation at lines 74–89 make the distinction clear.
2. **B overstates which traffic falls to rule 40.** In lines 169–171, try inbound TCP 443 from `10.42.50.61` to `10.42.1.21`. Rule 10 fails on destination. The helper returns **deny at rule 20**, although the port is still 443. Say that every remaining inbound TCP packet from the Wi-Fi prefix hits 20. Other inbound protocols from that prefix fall to 40. The tests at lines 272–278 check another port and another protocol but miss this destination change.
3. **B invites an incorrect access decision.** In `permissions.md` lines 23–38 the eleventh character is `+`. The owner and group names also matter. The claim that only the first ten characters matter conflicts with the later ACL warning at lines 296–307. Distinguish reading standard bits from deciding access. Give the plain listing first, then introduce the marker and `getfacl`. In example 7, say “remove read access for others.” Removing `o-r` does not hide the filename. Add A's empty practice directory instruction before asking learners to run commands, especially the setup with `777`.
4. **Keep boundaries precise.** B's firewall line 205 lists reading firewall logs under “Not required for this course.” Remove that bullet. Logs are outside this issue, and the framework includes firewalls as evidence sources and reading packet or connection records in 3.5. A limits the ACL viewer to recognition, uses ordinary files and avoids guessing a default when none is given, consistent with 5.2.D and the 4.3.D.2 open point.

## Independent solutions and verification

I recorded the solutions from commands, rule rows and packet fields before reading the answer blocks, trace conclusions or candidate tests. I then ran the base example runner, independently parsed the printed inputs into the base helpers and compared them with the frozen answers and the printed results.

### Permissions

Both long listings show standard mode `640`. B also signals an ACL. Both eight-row tables give the following correct conversions. I checked the sums, triplets and both directions with `Mode` and `decode`.

| Digit | Triplet | Sum | Digit | Triplet | Sum |
|---:|---|---|---:|---|---|
| 0 | `---` | 0 | 4 | `r--` | 4 |
| 1 | `--x` | 1 | 5 | `r-x` | 4 + 1 |
| 2 | `-w-` | 2 | 6 | `rw-` | 4 + 2 |
| 3 | `-wx` | 2 + 1 | 7 | `rwx` | 4 + 2 + 1 |

Every row below passed. The starting and ending strings matched system output, and `permissions.chmod` reproduced the numbers and strings. B also prints the ending digits. Each row shows the second command's mode argument.

| Block | Start | Change | End | Before → after |
|---|---|---|---|---|
| A01 | `640` | `600` | `600` | `-rw-r-----` → `-rw-------` |
| A02 | `600` | `640` | `640` | `-rw-------` → `-rw-r-----` |
| A03 | `660` | `440` | `440` | `-rw-rw----` → `-r--r-----` |
| A04 | `755` | `750` | `750` | `-rwxr-xr-x` → `-rwxr-x---` |
| A05 | `440` | `u+w` | `640` | `-r--r-----` → `-rw-r-----` |
| A06 | `640` | `g+w` | `660` | `-rw-r-----` → `-rw-rw----` |
| A07 | `644` | `o-r` | `640` | `-rw-r--r--` → `-rw-r-----` |
| A08 | `664` | `go-rw` | `600` | `-rw-rw-r--` → `-rw-------` |
| A09 | `640` | `ug+x` | `750` | `-rw-r-----` → `-rwxr-x---` |
| A10 | `754` | `a-x` | `644` | `-rwxr-xr--` → `-rw-r--r--` |
| B01 | `644` | `600` | `600` | `-rw-r--r--` → `-rw-------` |
| B02 | `600` | `640` | `640` | `-rw-------` → `-rw-r-----` |
| B03 | `644` | `755` | `755` | `-rw-r--r--` → `-rwxr-xr-x` |
| B04 | `777` | `750` | `750` | `-rwxrwxrwx` → `-rwxr-x---` |
| B05 | `640` | `543` | `543` | `-rw-r-----` → `-r-xr---wx` |
| B06 | `640` | `g+w` | `660` | `-rw-r-----` → `-rw-rw----` |
| B07 | `644` | `o-r` | `640` | `-rw-r--r--` → `-rw-r-----` |
| B08 | `600` | `ug+rx` | `750` | `-rw-------` → `-rwxr-x---` |
| B09 | `755` | `go-rx` | `700` | `-rwxr-xr-x` → `-rwx------` |
| B10 | `664` | `a-w` | `444` | `-rw-rw-r--` → `-r--r--r--` |

### Firewall traces

All twelve answers agree with `parse_rule_table`, `parse_packet(whole=True)` and `evaluate`. All twelve name the first match and explain the stop. Each row below identifies the remaining rules skipped because that first match decides the packet. Inputs are inbound unless marked outbound. All B packets target `10.42.1.20`. A has no destination-address restriction.

| Trace | Source and destination service | First match | Reason and stopping point |
|---|---|---|---|
| A1 | `10.42.8.49` TCP 443 | 1 allow | Upper endpoint included. Skip 2–5. |
| A2 | `10.42.8.50` TCP 443 | 5 deny | Outside the range, wrong port for 2–3, wrong direction for 4. Last inbound row decides before the default. |
| A3 | `10.42.9.7` TCP 22 | 2 deny | Rule 1 needs 443. All sources match 2, shadowing 3. Skip 3–5. |
| A4 | `10.42.6.12` outbound UDP 123 | 4 allow | Rules 1–3 are inbound. Exact match at 4 skips 5. |
| A5 | `10.42.9.7` TCP 22 | 2 allow | Wrong port for 1. The swapped exception covers the source. Skip 3–5. |
| A6 | `10.42.8.7` TCP 22 | 3 deny | Wrong port for 1 and outside the prefix in 2. Broad deny skips 4–5. |
| B1 | `10.42.50.23` TCP 443 | 10 allow | Right server and port, any source. Skip 20–50. |
| B2 | `10.42.10.7` TCP 22 | 20 allow | Port misses 10. Source within .5–.9 and server matches. Skip 30–50. |
| B3 | `10.42.50.23` TCP 22 | 30 deny | Port misses 10 and source misses 20. Any source at 30. Skip 40–50. |
| B4 | `10.42.10.8` UDP 161 | 50 deny | Rules 10–30 need TCP, 40 needs 53, 45 is outbound. Final universal rule leaves no later row. |
| B5 | `10.42.50.61` TCP 443 | 10 deny | Broad inbound TCP deny covers the whole exception. Skip 20–40. |
| B6 | `10.42.50.61` TCP 443 | 10 allow | Same packet now meets the exception first. Skip 20–40. |

The helper found precisely A3's rule 3 shadowed by 2 and B5's rule 20 shadowed by 10, with no shadows after either swap. Changing A4's source to `10.42.6.13` produces implicit deny under A's stated policy. Removing B4's rule 50 produces an implicit decision under either default. I confirmed its action changes when the default changes. B's test at lines 249–253 exercises only the helper's deny default.

## What to carry into A

- Keep A's owner precedence, predict-before-reveal prompt, permission scenarios and boundary pairs. B's small triplet diagram, two rules for preserving unnamed permissions, and final octal readout are worth borrowing. A's plain-language host example explains same-segment traffic well. Add B's “dynamic packet filtering” synonym if space permits.
- Port B's exact count of ten runnable pairs, numeric and symbolic cross-check, length limit and framework exclusion scan. Adapt the scan to A's shorter heading and use the whole-file count. On a disposable copy, deleting A's tenth pair left all eight reference tests, lint and the remaining examples green. B caught the same deletion.
- Keep A's compact checks for the precise swap, identical replay and unchanged outside-source denial. Changing only B6's source to `10.42.50.62` left all B firewall tests green. Changing only A5's source to `10.42.9.8` failed A's replay check. Add a check for A's implicit miss above. Avoid locking tests to exact explanatory sentences.
- Both tests read the actual conversion table and six printed packet descriptions. A checks each bit's contribution. B checks sums and reverse conversion but leaves the “Grants” descriptions unchecked. I verified those manually. B's additional registry copy into the guides directory duplicates coverage on this base, where registry and safety already scan both directories.

## Reproduction and evidence

I used separate temporary Git archives of `169bc6e` and overlaid only each candidate's `study/reference` and `tests/test_study_reference.py`. I used issue #59 and the certified framework as the curriculum sources. Base tests, tooling and their fixtures stayed fixed. No checkout or GitHub changes were made.

| Local check | A | B |
|---|---:|---:|
| Reference tests passed | 8 | 21 |
| Archive pytest passed | 1,887 | 1,900 |
| Unrelated tests skipped | 5 | 5 |
| Registered gates passed | 14/14 | 14/14 |
| Full-file words, permissions | 1,063 | 1,475 |
| Full-file words, firewall | 1,137 | 1,744 |
| Listed exclusions outside labelled sections | 0 | 0 |

Python 3.12.13, locked offline setup, Ruff and `make -k check` passed on both final archives. An initial reduced archive omitted base documentation fixtures needed by eight unrelated tests. I restored those fixtures from the same base and reran both builds. Four UI checks and one calibration check skipped because those specifications were excluded. The only style warnings were in shared exam fixtures.

Study lint, example execution, registry, safety and framework checks passed. I also ran `apcy study coverage study/reference` explicitly because the default coverage command maps guides. All headings have valid tags. I checked all 40 indexed `not_taught` entries and reviewed the scope by hand. The length check uses the issue's under-1,800-word proxy. Physical pagination remains for A7.1. These are local composite builds, so there is no hosted `content` run link for them.
