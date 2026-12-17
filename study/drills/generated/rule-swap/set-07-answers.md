# Which rule swap changes the verdict: set 07 answers

Kind `rule-swap`, seed 7. Back to the [worksheet](set-07.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | Swap rules 1 and 5 |
| 2 | D | Swap rules 20 and 50 |
| 3 | D | Swap rules 1 and 5 |
| 4 | C | Swap rules 3 and 5 |
| 5 | B | Swap rules 3 and 5 |
| 6 | A | Swap rules 30 and 50 |
| 7 | A | Swap rules 1 and 5 |
| 8 | B | Swap rules 10 and 30 |
| 9 | B | Swap rules 1 and 5 |
| 10 | D | Swap rules 2 and 5 |
| 11 | D | Swap rules 10 and 30 |
| 12 | D | Swap rules 1 and 4 |

## Working

1. **A.** Now rule 1 decides and the packet is denied. After the swap rule 5 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
2. **D.** Now rule 40 decides and the packet is denied. After the swap rule 50 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
3. **D.** Now rule 1 decides and the packet is allowed. After the swap rule 5 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
4. **C.** Now rule 3 decides and the packet is allowed. After the swap rule 5 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
5. **B.** Now rule 3 decides and the packet is allowed. After the swap rule 5 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
6. **A.** Now rule 40 decides and the packet is allowed. After the swap rule 50 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
7. **A.** Now rule 1 decides and the packet is denied. After the swap rule 4 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
8. **B.** Now rule 10 decides and the packet is allowed. After the swap rule 30 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
9. **B.** Now rule 1 decides and the packet is allowed. After the swap rule 5 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
10. **D.** Now rule 2 decides and the packet is allowed. After the swap rule 3 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
11. **D.** Now rule 10 decides and the packet is allowed. After the swap rule 30 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
12. **D.** Now rule 1 decides and the packet is allowed. After the swap rule 4 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
