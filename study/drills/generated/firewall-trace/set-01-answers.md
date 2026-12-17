# Trace a packet through a rule table: set 01 answers

Kind `firewall-trace`, seed 1. Back to the [worksheet](set-01.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | Allowed by rule 20 |
| 2 | C | Denied by rule 2 |
| 3 | B | Denied by rule 3 |
| 4 | C | Denied by rule 10 |
| 5 | C | Denied by rule 1 |
| 6 | A | Denied by rule 2 |
| 7 | C | Denied by rule 1 |
| 8 | B | Denied by rule 10 |
| 9 | D | Denied by rule 1 |
| 10 | B | Allowed by rule 10 |
| 11 | B | Denied by rule 30 |
| 12 | A | Denied by rule 10 |

## Working

1. **A.** Rule 20 is the first rule that matches (rule 10 does not), so the packet is allowed before any later matching rule is read.
2. **C.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is denied before any later matching rule is read.
3. **B.** Rule 3 is the first rule that matches (rules 1, 2 do not), so the packet is denied before any later matching rule is read.
4. **C.** Rule 10 is the first rule that matches, so the packet is denied before any later matching rule is read.
5. **C.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
6. **A.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is denied before any later matching rule is read.
7. **C.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
8. **B.** Rule 10 is the first rule that matches, so the packet is denied before any later matching rule is read.
9. **D.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
10. **B.** Rule 10 is the first rule that matches, so the packet is allowed before any later matching rule is read.
11. **B.** Rule 30 is the first rule that matches (rules 10, 20 do not), so the packet is denied before any later matching rule is read.
12. **A.** Rule 10 is the first rule that matches, so the packet is denied before any later matching rule is read.
