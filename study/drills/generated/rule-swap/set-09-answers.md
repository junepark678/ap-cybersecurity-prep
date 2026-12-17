# Which rule swap changes the verdict: set 09 answers

Kind `rule-swap`, seed 9. Back to the [worksheet](set-09.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | Swap rules 20 and 40 |
| 2 | C | Swap rules 1 and 5 |
| 3 | D | Swap rules 1 and 3 |
| 4 | B | Swap rules 1 and 5 |
| 5 | B | Swap rules 10 and 50 |
| 6 | A | Swap rules 2 and 4 |
| 7 | A | Swap rules 1 and 5 |
| 8 | A | Swap rules 2 and 5 |
| 9 | D | Swap rules 10 and 50 |
| 10 | B | Swap rules 10 and 30 |
| 11 | A | Swap rules 20 and 30 |
| 12 | C | Swap rules 2 and 4 |

## Working

1. **A.** Now rule 20 decides and the packet is denied. After the swap rule 40 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
2. **C.** Now rule 3 decides and the packet is denied. After the swap rule 5 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
3. **D.** Now rule 1 decides and the packet is denied. After the swap rule 2 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
4. **B.** Now rule 1 decides and the packet is denied. After the swap rule 5 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
5. **B.** Now rule 20 decides and the packet is denied. After the swap rule 50 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
6. **A.** Now rule 3 decides and the packet is allowed. After the swap rule 4 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
7. **A.** Now rule 1 decides and the packet is allowed. After the swap rule 5 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
8. **A.** Now rule 2 decides and the packet is allowed. After the swap rule 3 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
9. **D.** Now rule 10 decides and the packet is allowed. After the swap rule 50 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
10. **B.** Now rule 10 decides and the packet is denied. After the swap rule 20 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
11. **A.** Now rule 20 decides and the packet is allowed. After the swap rule 30 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
12. **C.** Now rule 2 decides and the packet is denied. After the swap rule 3 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
