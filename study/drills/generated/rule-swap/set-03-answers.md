# Which rule swap changes the verdict: set 03 answers

Kind `rule-swap`, seed 3. Back to the [worksheet](set-03.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | Swap rules 1 and 5 |
| 2 | B | Swap rules 10 and 30 |
| 3 | D | Swap rules 1 and 3 |
| 4 | A | Swap rules 1 and 5 |
| 5 | A | Swap rules 1 and 5 |
| 6 | C | Swap rules 2 and 5 |
| 7 | A | Swap rules 2 and 4 |
| 8 | B | Swap rules 1 and 4 |
| 9 | C | Swap rules 30 and 50 |
| 10 | D | Swap rules 2 and 3 |
| 11 | D | Swap rules 1 and 3 |
| 12 | A | Swap rules 1 and 5 |

## Working

1. **C.** Now rule 1 decides and the packet is allowed. After the swap rule 3 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
2. **B.** Now rule 10 decides and the packet is denied. After the swap rule 30 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
3. **D.** Now rule 1 decides and the packet is denied. After the swap rule 3 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
4. **A.** Now rule 1 decides and the packet is denied. After the swap rule 5 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
5. **A.** Now rule 3 decides and the packet is denied. After the swap rule 5 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
6. **C.** Now rule 2 decides and the packet is allowed. After the swap rule 5 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
7. **A.** Now rule 2 decides and the packet is denied. After the swap rule 4 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
8. **B.** Now rule 3 decides and the packet is denied. After the swap rule 4 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
9. **C.** Now rule 30 decides and the packet is allowed. After the swap rule 50 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
10. **D.** Now rule 2 decides and the packet is allowed. After the swap rule 3 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
11. **D.** Now rule 2 decides and the packet is allowed. After the swap rule 3 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
12. **A.** Now rule 1 decides and the packet is allowed. After the swap rule 2 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
