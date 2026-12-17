# Trace a packet through a rule table: set 04 answers

Kind `firewall-trace`, seed 4. Back to the [worksheet](set-04.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | Denied by rule 2 |
| 2 | A | Allowed by rule 1 |
| 3 | C | Allowed by rule 1 |
| 4 | A | Denied by rule 1 |
| 5 | A | Denied by rule 40 |
| 6 | A | Allowed by rule 1 |
| 7 | C | Denied by rule 2 |
| 8 | A | Denied by rule 20 |
| 9 | D | Allowed by rule 3 |
| 10 | A | Allowed by rule 1 |
| 11 | D | Denied by rule 1 |
| 12 | A | Denied by rule 2 |

## Working

1. **C.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is denied before any later matching rule is read.
2. **A.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
3. **C.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
4. **A.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
5. **A.** Rule 40 is the first rule that matches (rules 10, 20, 30 do not), so the packet is denied before any later matching rule is read.
6. **A.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
7. **C.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is denied before any later matching rule is read.
8. **A.** Rule 20 is the first rule that matches (rule 10 does not), so the packet is denied before any later matching rule is read.
9. **D.** Rule 3 is the first rule that matches (rules 1, 2 do not), so the packet is allowed before any later matching rule is read.
10. **A.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
11. **D.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
12. **A.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is denied before any later matching rule is read.
