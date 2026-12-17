# Trace a packet through a rule table: set 03 answers

Kind `firewall-trace`, seed 3. Back to the [worksheet](set-03.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | Allowed by rule 2 |
| 2 | A | Allowed by rule 1 |
| 3 | C | Denied by rule 10 |
| 4 | B | Denied by rule 1 |
| 5 | C | Allowed by rule 10 |
| 6 | D | Allowed by rule 1 |
| 7 | D | Denied by rule 5 |
| 8 | B | Allowed by rule 3 |
| 9 | C | Allowed by rule 10 |
| 10 | A | Denied by rule 2 |
| 11 | A | Allowed by rule 1 |
| 12 | B | Denied by rule 2 |

## Working

1. **C.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is allowed before any later matching rule is read.
2. **A.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
3. **C.** Rule 10 is the first rule that matches, so the packet is denied before any later matching rule is read.
4. **B.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
5. **C.** Rule 10 is the first rule that matches, so the packet is allowed before any later matching rule is read.
6. **D.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
7. **D.** Rule 5 is the first rule that matches (rules 1, 2, 3, 4 do not), so the packet is denied before any later matching rule is read.
8. **B.** Rule 3 is the first rule that matches (rules 1, 2 do not), so the packet is allowed before any later matching rule is read.
9. **C.** Rule 10 is the first rule that matches, so the packet is allowed before any later matching rule is read.
10. **A.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is denied before any later matching rule is read.
11. **A.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
12. **B.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is denied before any later matching rule is read.
