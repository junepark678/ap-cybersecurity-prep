# Trace a packet through a rule table: set 09 answers

Kind `firewall-trace`, seed 9. Back to the [worksheet](set-09.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | Denied by rule 2 |
| 2 | C | Denied by rule 1 |
| 3 | D | Allowed by rule 40 |
| 4 | D | Allowed by rule 10 |
| 5 | C | Allowed by rule 2 |
| 6 | D | Denied by rule 1 |
| 7 | B | Allowed by rule 30 |
| 8 | B | Denied by rule 10 |
| 9 | A | Allowed by rule 10 |
| 10 | B | Allowed by rule 2 |
| 11 | C | Denied by rule 10 |
| 12 | A | Allowed by rule 20 |

## Working

1. **C.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is denied before any later matching rule is read.
2. **C.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
3. **D.** Rule 40 is the first rule that matches (rules 10, 20, 30 do not), so the packet is allowed before any later matching rule is read.
4. **D.** Rule 10 is the first rule that matches, so the packet is allowed before any later matching rule is read.
5. **C.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is allowed before any later matching rule is read.
6. **D.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
7. **B.** Rule 30 is the first rule that matches (rules 10, 20 do not), so the packet is allowed before any later matching rule is read.
8. **B.** Rule 10 is the first rule that matches, so the packet is denied before any later matching rule is read.
9. **A.** Rule 10 is the first rule that matches, so the packet is allowed before any later matching rule is read.
10. **B.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is allowed before any later matching rule is read.
11. **C.** Rule 10 is the first rule that matches, so the packet is denied before any later matching rule is read.
12. **A.** Rule 20 is the first rule that matches (rule 10 does not), so the packet is allowed before any later matching rule is read.
