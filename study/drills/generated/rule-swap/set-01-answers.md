# Which rule swap changes the verdict: set 01 answers

Kind `rule-swap`, seed 1. Back to the [worksheet](set-01.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | Swap rules 10 and 40 |
| 2 | B | Swap rules 1 and 3 |
| 3 | B | Swap rules 3 and 4 |
| 4 | A | Swap rules 10 and 50 |
| 5 | D | Swap rules 1 and 5 |
| 6 | C | Swap rules 1 and 4 |
| 7 | A | Swap rules 2 and 5 |
| 8 | B | Swap rules 10 and 50 |
| 9 | C | Swap rules 1 and 4 |
| 10 | C | Swap rules 1 and 3 |
| 11 | B | Swap rules 20 and 50 |
| 12 | B | Swap rules 2 and 4 |

## Working

1. **A.** Now rule 20 decides and the packet is denied. After the swap rule 40 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
2. **B.** Now rule 2 decides and the packet is allowed. After the swap rule 3 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
3. **B.** Now rule 3 decides and the packet is allowed. After the swap rule 4 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
4. **A.** Now rule 30 decides and the packet is allowed. After the swap rule 50 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
5. **D.** Now rule 3 decides and the packet is denied. After the swap rule 5 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
6. **C.** Now rule 1 decides and the packet is allowed. After the swap rule 4 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
7. **A.** Now rule 2 decides and the packet is denied. After the swap rule 5 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
8. **B.** Now rule 20 decides and the packet is denied. After the swap rule 50 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
9. **C.** Now rule 1 decides and the packet is denied. After the swap rule 4 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
10. **C.** Now rule 1 decides and the packet is allowed. After the swap rule 2 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
11. **B.** Now rule 20 decides and the packet is allowed. After the swap rule 40 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
12. **B.** Now rule 2 decides and the packet is allowed. After the swap rule 4 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
