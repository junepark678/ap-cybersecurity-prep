# Which rule swap changes the verdict: set 10 answers

Kind `rule-swap`, seed 10. Back to the [worksheet](set-10.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | Swap rules 1 and 5 |
| 2 | A | Swap rules 1 and 2 |
| 3 | C | Swap rules 1 and 3 |
| 4 | D | Swap rules 2 and 5 |
| 5 | B | Swap rules 1 and 5 |
| 6 | B | Swap rules 1 and 3 |
| 7 | C | Swap rules 2 and 5 |
| 8 | C | Swap rules 10 and 50 |
| 9 | D | Swap rules 2 and 5 |
| 10 | A | Swap rules 1 and 5 |
| 11 | D | Swap rules 20 and 40 |
| 12 | B | Swap rules 3 and 4 |

## Working

1. **C.** Now rule 2 decides and the packet is allowed. After the swap rule 5 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
2. **A.** Now rule 1 decides and the packet is allowed. After the swap rule 2 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
3. **C.** Now rule 1 decides and the packet is allowed. After the swap rule 3 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
4. **D.** Now rule 2 decides and the packet is denied. After the swap rule 3 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
5. **B.** Now rule 2 decides and the packet is allowed. After the swap rule 5 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
6. **B.** Now rule 1 decides and the packet is allowed. After the swap rule 3 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
7. **C.** Now rule 2 decides and the packet is denied. After the swap rule 4 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
8. **C.** Now rule 10 decides and the packet is allowed. After the swap rule 20 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
9. **D.** Now rule 3 decides and the packet is allowed. After the swap rule 5 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
10. **A.** Now rule 1 decides and the packet is allowed. After the swap rule 5 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
11. **D.** Now rule 30 decides and the packet is allowed. After the swap rule 40 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
12. **B.** Now rule 3 decides and the packet is allowed. After the swap rule 4 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
