# Trace a packet through a rule table: set 10 answers

Kind `firewall-trace`, seed 10. Back to the [worksheet](set-10.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | B | Denied by rule 2 |
| 2 | A | Denied by rule 2 |
| 3 | B | Denied by rule 3 |
| 4 | A | Allowed by rule 10 |
| 5 | D | Denied by rule 10 |
| 6 | B | Denied by rule 1 |
| 7 | A | Denied by rule 2 |
| 8 | B | Denied by rule 1 |
| 9 | C | Allowed by rule 4 |
| 10 | C | Denied by rule 10 |
| 11 | C | Allowed by rule 1 |
| 12 | C | Allowed by rule 10 |

## Working

1. **B.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is denied before any later matching rule is read.
2. **A.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is denied before any later matching rule is read.
3. **B.** Rule 3 is the first rule that matches (rules 1, 2 do not), so the packet is denied before any later matching rule is read.
4. **A.** Rule 10 is the first rule that matches, so the packet is allowed before any later matching rule is read.
5. **D.** Rule 10 is the first rule that matches, so the packet is denied before any later matching rule is read.
6. **B.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
7. **A.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is denied before any later matching rule is read.
8. **B.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
9. **C.** Rule 4 is the first rule that matches (rules 1, 2, 3 do not), so the packet is allowed before any later matching rule is read.
10. **C.** Rule 10 is the first rule that matches, so the packet is denied before any later matching rule is read.
11. **C.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
12. **C.** Rule 10 is the first rule that matches, so the packet is allowed before any later matching rule is read.
