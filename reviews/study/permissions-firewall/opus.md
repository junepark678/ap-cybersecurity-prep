# Bakeoff verdict: #59 (A6.6 Linux permissions and firewall rule-table reference)

**Room:** ROOM-CLEAN. Only the certified repository framework (`specs/framework/unit-*.yaml`, including both `not_taught` lists and the open-point notes), the repository helpers, gates and tooling, and general knowledge were used. Not consulted: any external source, `specs/ui`, audits, reference material or other reviews.

**Method.** Each candidate was overlaid on a clean `git archive` of base `169bc6e`. Only `study/reference/` and `tests/test_study_reference.py` came from the candidate. Both candidate commits branch from an older base, so their other changes (tooling, `app/` and docs) are older copies of what `169bc6e` already holds. They were deliberately left out of the overlay. Before reading either candidate's printed answers, all 20 `chmod` examples and all 12 packet traces were solved by hand from the printed start state and table. The full gate set, the full pytest suite and ruff were then run on each overlay. Mutation probes were run against each candidate's tests. No checkout edits, GitHub writes or agents.

| | A `58f1fcb` | B `6b1e17d` |
|---|---|---|
| `python -m apcy.gates`, all 14 gates (guard, study lint/coverage/run-examples, registry, safety, style, dupes, verify, …) | pass | pass |
| Full pytest | 1891 passed, 1 skipped | 1904 passed, 1 skipped |
| Candidate test file | 8 passed | 21 passed |
| ruff | clean | clean |
| Words (body tokens / raw `wc -w`), permissions | 907 / 1063 | 1238 / 1475 |
| Words (body tokens / raw `wc -w`), firewall | 939 / 1137 | 1426 / 1744 |
| Printed answers wrong | 0 of 16 | 0 of 16 |

## Scores

| Criterion (weight) | A | B |
|---|---|---|
| Accuracy of examples, tables and prose (30) | 29 | 29 |
| Helper-backed tests and acceptance coverage (25) | 14 | 24 |
| Gates, lint, registry and safety (10) | 10 | 10 |
| Pedagogy and fit to the course framework (25) | 18 | 22 |
| Scope fidelity to the issue (10) | 8 | 10 |
| **Total (100)** | **79** | **95** |

## Winner: **B** (`6b1e17d`)

B covers every scope bullet and every acceptance criterion with a test of its own. It also teaches the course's one-line rule notation, which A leaves out. A is accurate and tighter, but its tests cover only the conversion table and the traces. It relies on gates for the rest and leaves three acceptance criteria with no test at all.

## Independent verification of each example

My answers were derived first; ✓ means the candidate printed the same result.

### A: permissions (start → command → after)

| # | Start | Command | My before / after | Printed |
|---|---|---|---|---|
| 1 | 640 | `chmod 600` | `-rw-r-----` / `-rw-------` | ✓ |
| 2 | 600 | `chmod 640` | `-rw-------` / `-rw-r-----` | ✓ |
| 3 | 660 | `chmod 440` | `-rw-rw----` / `-r--r-----` | ✓ |
| 4 | 755 | `chmod 750` | `-rwxr-xr-x` / `-rwxr-x---` | ✓ |
| 5 | 440 | `u+w` | `-r--r-----` / `-rw-r-----` | ✓ |
| 6 | 640 | `g+w` | `-rw-r-----` / `-rw-rw----` | ✓ |
| 7 | 644 | `o-r` | `-rw-r--r--` / `-rw-r-----` | ✓ |
| 8 | 664 | `go-rw` | `-rw-rw-r--` / `-rw-------` | ✓ |
| 9 | 640 | `ug+x` | `-rw-r-----` / `-rwxr-x---` | ✓ |
| 10 | 754 | `a-x` | `-rwxr-xr--` / `-rw-r--r--` | ✓ |

The eight-row digit table and the worked `draft` example (`rw-r-----` = 640) are correct.

### B: permissions (start → command → after, digits)

| # | Start | Command | My before / after / digits | Printed |
|---|---|---|---|---|
| 1 | 644 | `chmod 600` | `-rw-r--r--` / `-rw-------` / 600 | ✓ |
| 2 | 600 | `chmod 640` | `-rw-------` / `-rw-r-----` / 640 | ✓ |
| 3 | 644 | `chmod 755` | `-rw-r--r--` / `-rwxr-xr-x` / 755 | ✓ |
| 4 | 777 | `chmod 750` | `-rwxrwxrwx` / `-rwxr-x---` / 750 | ✓ |
| 5 | 640 | `chmod 543` | `-rw-r-----` / `-r-xr---wx` / 543 | ✓ |
| 6 | 640 | `g+w` | `-rw-r-----` / `-rw-rw----` / 660 | ✓ |
| 7 | 644 | `o-r` | `-rw-r--r--` / `-rw-r-----` / 640 | ✓ |
| 8 | 600 | `ug+rx` | `-rw-------` / `-rwxr-x---` / 750 | ✓ |
| 9 | 755 | `go-rx` | `-rwxr-xr-x` / `-rwx------` / 700 | ✓ |
| 10 | 664 | `a-w` | `-rw-rw-r--` / `-r--r--r--` / 444 | ✓ |

The eight-row conversion table and the letters-to-digits table (`rwxr-x---` = 750) are correct.

### A: firewall traces

Rows before the swap: 1 Allow In TCP 443 from 10.42.8.40–49; 2 Deny In TCP 22 from ALL; 3 Allow In TCP 22 from 10.42.9.0/24; 4 Allow Out UDP 123 from 10.42.6.12; 5 Deny In ALL ALL from ALL. The stated default is deny. After the swap, rows 2 and 3 exchange contents.

| # | Packet | My first match | Printed | Later rules explained? |
|---|---|---|---|---|
| 1 | In TCP 443 from .8.49 | Rule 1 Allow (inclusive end) | ✓ | yes (2–5) |
| 2 | In TCP 443 from .8.50 | Rule 5 Deny (explicit) | ✓ | yes (last; before the default) |
| 3 | In TCP 22 from .9.7 | Rule 2 Deny; rule 3 shadowed | ✓ | partly: names rule 3 only |
| 4 | Out UDP 123 from .6.12 | Rule 4 Allow | ✓ | yes (5) |
| 5 | In TCP 22 from .9.7 (after the swap) | Rule 2 Allow | ✓ | partly: names rule 3 only |
| 6 | In TCP 22 from .8.7 (after the swap) | Rule 3 Deny | ✓ | yes (4 and 5) |

`shadowed_rules` gives `{3: 2}` before the swap and `{}` after it, as the prose says.

### B: firewall traces

Main table: 10 Allow In TCP 443 ALL→.1.20; 20 Allow In TCP 22 .10.5–.10.9→.1.20; 30 Deny In TCP 22 ALL; 40 Allow In UDP 53 .10.0/24; 45 Deny Out TCP 20-21; 50 Deny ALL. Shadow table: 10 Deny In TCP ALL from .50.0/24; 20 Allow In TCP 443 .50.0/24→.1.20; 30 Allow staff 443; 40 Deny ALL. The swap table exchanges 10 and 20.

| # | Packet | My first match | Printed | Later rules explained? |
|---|---|---|---|---|
| 1 | In TCP 443 .50.23→.1.20 | 10 Allow | ✓ | yes (20–50) |
| 2 | In TCP 22 .10.7→.1.20 | 20 Allow | ✓ | yes (30–50; rule 30 would deny) |
| 3 | In TCP 22 .50.23→.1.20 | 30 Deny | ✓ | yes (40–50) |
| 4 | In UDP 161 .10.8→.1.20 | 50 Deny (explicit) | ✓ | yes (last; the implicit default if deleted) |
| 5 | In TCP 443 .50.61→.1.20 (shadow table) | 10 Deny; rule 20 shadowed | ✓ | yes (20–40) |
| 6 | Same packet (after the swap) | 10 Allow | ✓ | yes (20–40) |

The extra claims in trace 6 also hold. Wi-Fi TCP 22 is denied by rule 20, and Wi-Fi UDP 53 is denied by rule 40.

## Acceptance criteria

| Criterion | A | B |
|---|---|---|
| Lint, coverage tags, safety and registry gates pass | gates ✓ | gates ✓ and a direct test |
| Ten `chmod` examples run and match | gate only. No count or helper test | gate ✓, a count test and a cross-check against the `chmod` helper |
| Six traces tested with the firewall helper on the printed table and packet | ✓ (parsed from the page) | ✓ (parsed from the page; the nearest preceding table) |
| Eight-row table tested against the permissions helper | ✓ | ✓ (also the letters-to-digits table) |
| Under 1,800 words per file | ✓ but **no test** | ✓ with a test. The firewall file has little headroom (1744 raw tokens) |
| `not_taught` only in the labelled list | ✓ by my scan, **no test** | ✓ with a test that reads both framework `not_taught` lists |
| Each trace names the first match and explains why later rules are never reached | traces 3 and 5 explain only part, **no test** | ✓ with a test that checks the stated range against the table |

**Mutation probes.**

- One wrong `chmod` expected-output line: A's pytest passed and only the `study run-examples` gate caught it. B's pytest failed.
- Wrong first-match rule, a changed packet, or a wrong conversion row: both suites failed, as they should.
- Wrong "never reached" range: B failed. A has no test for it.

## Pedagogy and framework fit

- **Course notation.** EK-3.4.D.2 expects students to read and write the one-line form `Allow inbound TCP port 22 from ALL;`. B maps it onto table columns and uses the framework's `DENY inbound TCP ALL from ALL;` as the explicit final deny. A never shows the notation, which is A's largest content gap.
- **Default action.** The framework never states what happens on no match (the unit 4 open point). Both handle this correctly. A gives a default and warns that "a miss alone cannot tell you the outcome". B says a question should state the default, and its own tables end in an explicit deny.
- **Framework exemplars.** B uses `chmod 750 test`, `543`, `777` and `chmod ug+rx testfile`. A uses none of 543, 777 or `ug+rx`. B shows `stat -c %a` beside `%A`, which ties letters to digits on every example.
- **A's strengths:** owner, then group, then others precedence ("the owner uses `rw-` even if in the group"); "find the protected network first" to settle direction; a single table that runs from shadow to swap to a changed source; a "cover the second line and predict" recall instruction. A's numeric examples 1 and 2 are exact inverses, which wastes one slot.
- **B's strengths:** an ASCII triplet diagram; "compare whole numbers between the dots" (`10.42.5.7` is not in `10.42.50.0/24`); when to choose numeric or symbolic; tables comparing firewall types and network with host firewalls. B also has a firewall "Not required" list, which the issue did not ask for and which matches the framework (/24 only, no product syntax).

## Corrections and ports for B before merge

1. **Correction (B, firewall columns table):** the Direction row reads "Inbound (arriving) or Outbound (leaving)", but rules 50 and 40 use `ALL` in that column. Add "or ALL (both)".
2. **Port from A (permissions):** add A's one-triplet rule after B's permission-string section. Check owner first, then group, then others; an owner who is also in the group still uses the owner triplet. This is what "who can change this file" questions test.
3. **Port from A (permissions, examples intro):** "Cover the last lines and predict them from the second `chmod`."
4. **Port from A (firewall columns):** "Find the protected network or device first so you know which way traffic is moving."
5. **Word budget:** the firewall file is at 1744 raw tokens. Make any port to it a swap, not an addition, so it stays under 1,800 by any counting.
6. **Nit (B, firewall):** ICMP in the Protocol row is outside the framework's notation. It is harmless, and the helper supports it, but it can be dropped.
7. **Nit (B, tests):** `test_reference_passes_registry_and_safety_gates` copies the sheets into `study/guides/` so the gates will read them. At this base the registry and safety gates already read `study/reference/` directly, so the test can point at the repository root.

## If A were chosen instead

Add the one-line rule notation section. In traces 3 and 5, both of which stop at rule 2, say that rules 3 to 5 are never reached, not only rule 3. Add tests for word count, `not_taught` and the ten-example count with a `chmod` helper cross-check (B's tests port almost directly). Replace one of the inverse examples 1 and 2 with `543` or `777`.
