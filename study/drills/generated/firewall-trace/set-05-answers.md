# Trace a packet through a rule table: set 05 answers

Kind `firewall-trace`, seed 5. Back to the [worksheet](set-05.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | Allowed by rule 2 |
| 2 | C | Denied by rule 1 |
| 3 | A | Denied by rule 1 |
| 4 | C | Denied by rule 1 |
| 5 | D | Denied by rule 10 |
| 6 | D | Denied by rule 1 |
| 7 | D | Allowed by rule 1 |
| 8 | D | Denied by rule 1 |
| 9 | D | Allowed by rule 3 |
| 10 | A | Allowed by rule 10 |
| 11 | D | Denied by rule 2 |
| 12 | C | Allowed by rule 1 |

## Working

1. **A.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is allowed before any later matching rule is read.
2. **C.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
3. **A.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
4. **C.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
5. **D.** Rule 10 is the first rule that matches, so the packet is denied before any later matching rule is read.
6. **D.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
7. **D.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
8. **D.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
9. **D.** Rule 3 is the first rule that matches (rules 1, 2 do not), so the packet is allowed before any later matching rule is read.
10. **A.** Rule 10 is the first rule that matches, so the packet is allowed before any later matching rule is read.
11. **D.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is denied before any later matching rule is read.
12. **C.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
