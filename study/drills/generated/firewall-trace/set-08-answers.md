# Trace a packet through a rule table: set 08 answers

Kind `firewall-trace`, seed 8. Back to the [worksheet](set-08.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | Allowed by rule 1 |
| 2 | D | Denied by rule 1 |
| 3 | C | Allowed by rule 1 |
| 4 | C | Allowed by rule 1 |
| 5 | A | Denied by rule 2 |
| 6 | A | Allowed by rule 30 |
| 7 | D | Denied by rule 2 |
| 8 | B | Allowed by rule 20 |
| 9 | D | Allowed by rule 1 |
| 10 | B | Allowed by rule 10 |
| 11 | D | Allowed by rule 3 |
| 12 | B | Allowed by rule 10 |

## Working

1. **A.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
2. **D.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
3. **C.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
4. **C.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
5. **A.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is denied before any later matching rule is read.
6. **A.** Rule 30 is the first rule that matches (rules 10, 20 do not), so the packet is allowed before any later matching rule is read.
7. **D.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is denied before any later matching rule is read.
8. **B.** Rule 20 is the first rule that matches (rule 10 does not), so the packet is allowed before any later matching rule is read.
9. **D.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
10. **B.** Rule 10 is the first rule that matches, so the packet is allowed before any later matching rule is read.
11. **D.** Rule 3 is the first rule that matches (rules 1, 2 do not), so the packet is allowed before any later matching rule is read.
12. **B.** Rule 10 is the first rule that matches, so the packet is allowed before any later matching rule is read.
