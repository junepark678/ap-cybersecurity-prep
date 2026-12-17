# Trace a packet through a rule table: set 06 answers

Kind `firewall-trace`, seed 6. Back to the [worksheet](set-06.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | B | Allowed by rule 20 |
| 2 | A | Denied by rule 10 |
| 3 | C | Allowed by rule 10 |
| 4 | D | Allowed by rule 1 |
| 5 | B | Denied by rule 10 |
| 6 | D | Denied by rule 1 |
| 7 | D | Allowed by rule 20 |
| 8 | A | Allowed by rule 10 |
| 9 | D | Allowed by rule 1 |
| 10 | D | Denied by rule 1 |
| 11 | D | Denied by rule 1 |
| 12 | A | Allowed by rule 1 |

## Working

1. **B.** Rule 20 is the first rule that matches (rule 10 does not), so the packet is allowed before any later matching rule is read.
2. **A.** Rule 10 is the first rule that matches, so the packet is denied before any later matching rule is read.
3. **C.** Rule 10 is the first rule that matches, so the packet is allowed before any later matching rule is read.
4. **D.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
5. **B.** Rule 10 is the first rule that matches, so the packet is denied before any later matching rule is read.
6. **D.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
7. **D.** Rule 20 is the first rule that matches (rule 10 does not), so the packet is allowed before any later matching rule is read.
8. **A.** Rule 10 is the first rule that matches, so the packet is allowed before any later matching rule is read.
9. **D.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
10. **D.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
11. **D.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
12. **A.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
