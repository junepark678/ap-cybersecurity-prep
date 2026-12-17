# Which rule swap changes the verdict: set 04 answers

Kind `rule-swap`, seed 4. Back to the [worksheet](set-04.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | Swap rules 2 and 5 |
| 2 | C | Swap rules 10 and 50 |
| 3 | B | Swap rules 1 and 3 |
| 4 | B | Swap rules 1 and 5 |
| 5 | B | Swap rules 10 and 50 |
| 6 | B | Swap rules 1 and 5 |
| 7 | C | Swap rules 10 and 50 |
| 8 | C | Swap rules 1 and 5 |
| 9 | D | Swap rules 2 and 5 |
| 10 | D | Swap rules 10 and 50 |
| 11 | A | Swap rules 10 and 50 |
| 12 | B | Swap rules 2 and 5 |

## Working

1. **C.** Now rule 2 decides and the packet is allowed. After the swap rule 3 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
2. **C.** Now rule 10 decides and the packet is denied. After the swap rule 30 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
3. **B.** Now rule 1 decides and the packet is denied. After the swap rule 3 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
4. **B.** Now rule 1 decides and the packet is allowed. After the swap rule 3 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
5. **B.** Now rule 10 decides and the packet is allowed. After the swap rule 30 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
6. **B.** Now rule 3 decides and the packet is denied. After the swap rule 5 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
7. **C.** Now rule 10 decides and the packet is allowed. After the swap rule 50 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
8. **C.** Now rule 4 decides and the packet is denied. After the swap rule 5 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
9. **D.** Now rule 2 decides and the packet is allowed. After the swap rule 3 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
10. **D.** Now rule 10 decides and the packet is denied. After the swap rule 20 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
11. **A.** Now rule 10 decides and the packet is denied. After the swap rule 20 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
12. **B.** Now rule 4 decides and the packet is denied. After the swap rule 5 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
