# Which rule swap changes the verdict: set 08 answers

Kind `rule-swap`, seed 8. Back to the [worksheet](set-08.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | D | Swap rules 10 and 40 |
| 2 | A | Swap rules 10 and 30 |
| 3 | A | Swap rules 10 and 40 |
| 4 | B | Swap rules 10 and 50 |
| 5 | D | Swap rules 3 and 5 |
| 6 | B | Swap rules 10 and 30 |
| 7 | A | Swap rules 2 and 3 |
| 8 | B | Swap rules 2 and 4 |
| 9 | C | Swap rules 1 and 4 |
| 10 | D | Swap rules 30 and 40 |
| 11 | D | Swap rules 1 and 4 |
| 12 | B | Swap rules 10 and 30 |

## Working

1. **D.** Now rule 10 decides and the packet is denied. After the swap rule 40 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
2. **A.** Now rule 10 decides and the packet is allowed. After the swap rule 20 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
3. **A.** Now rule 20 decides and the packet is denied. After the swap rule 40 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
4. **B.** Now rule 10 decides and the packet is allowed. After the swap rule 30 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
5. **D.** Now rule 3 decides and the packet is allowed. After the swap rule 5 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
6. **B.** Now rule 10 decides and the packet is allowed. After the swap rule 30 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
7. **A.** Now rule 2 decides and the packet is allowed. After the swap rule 3 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
8. **B.** Now rule 2 decides and the packet is denied. After the swap rule 4 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
9. **C.** Now rule 1 decides and the packet is allowed. After the swap rule 3 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
10. **D.** Now rule 30 decides and the packet is denied. After the swap rule 40 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
11. **D.** Now rule 3 decides and the packet is allowed. After the swap rule 4 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
12. **B.** Now rule 10 decides and the packet is denied. After the swap rule 30 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
