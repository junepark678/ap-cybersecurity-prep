# Trace a packet through a rule table: set 07 answers

Kind `firewall-trace`, seed 7. Back to the [worksheet](set-07.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | Denied by rule 40 |
| 2 | C | Denied by rule 1 |
| 3 | D | Denied by rule 30 |
| 4 | A | Denied by rule 10 |
| 5 | C | Denied by rule 2 |
| 6 | B | Allowed by rule 1 |
| 7 | A | Allowed by rule 10 |
| 8 | A | Allowed by rule 1 |
| 9 | B | Denied by rule 10 |
| 10 | D | Allowed by rule 1 |
| 11 | D | Denied by rule 1 |
| 12 | D | Allowed by rule 1 |

## Working

1. **C.** Rule 40 is the first rule that matches (rules 10, 20, 30 do not), so the packet is denied before any later matching rule is read.
2. **C.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
3. **D.** Rule 30 is the first rule that matches (rules 10, 20 do not), so the packet is denied before any later matching rule is read.
4. **A.** Rule 10 is the first rule that matches, so the packet is denied before any later matching rule is read.
5. **C.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is denied before any later matching rule is read.
6. **B.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
7. **A.** Rule 10 is the first rule that matches, so the packet is allowed before any later matching rule is read.
8. **A.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
9. **B.** Rule 10 is the first rule that matches, so the packet is denied before any later matching rule is read.
10. **D.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
11. **D.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
12. **D.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
