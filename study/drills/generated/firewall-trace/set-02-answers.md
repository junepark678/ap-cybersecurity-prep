# Trace a packet through a rule table: set 02 answers

Kind `firewall-trace`, seed 2. Back to the [worksheet](set-02.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | D | Allowed by rule 20 |
| 2 | A | Allowed by rule 1 |
| 3 | A | Denied by rule 10 |
| 4 | B | Denied by rule 3 |
| 5 | B | Denied by rule 1 |
| 6 | D | Denied by rule 1 |
| 7 | D | Allowed by rule 2 |
| 8 | D | Denied by rule 1 |
| 9 | A | Denied by rule 2 |
| 10 | D | Denied by rule 2 |
| 11 | C | Denied by rule 1 |
| 12 | A | Denied by rule 1 |

## Working

1. **D.** Rule 20 is the first rule that matches (rule 10 does not), so the packet is allowed before any later matching rule is read.
2. **A.** Rule 1 is the first rule that matches, so the packet is allowed before any later matching rule is read.
3. **A.** Rule 10 is the first rule that matches, so the packet is denied before any later matching rule is read.
4. **B.** Rule 3 is the first rule that matches (rules 1, 2 do not), so the packet is denied before any later matching rule is read.
5. **B.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
6. **D.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
7. **D.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is allowed before any later matching rule is read.
8. **D.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
9. **A.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is denied before any later matching rule is read.
10. **D.** Rule 2 is the first rule that matches (rule 1 does not), so the packet is denied before any later matching rule is read.
11. **C.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
12. **A.** Rule 1 is the first rule that matches, so the packet is denied before any later matching rule is read.
