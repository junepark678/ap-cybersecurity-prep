# Which rule swap changes the verdict: set 02 answers

Kind `rule-swap`, seed 2. Back to the [worksheet](set-02.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | B | Swap rules 1 and 3 |
| 2 | D | Swap rules 10 and 40 |
| 3 | B | Swap rules 10 and 30 |
| 4 | A | Swap rules 10 and 30 |
| 5 | C | Swap rules 1 and 5 |
| 6 | C | Swap rules 10 and 30 |
| 7 | C | Swap rules 1 and 3 |
| 8 | C | Swap rules 20 and 30 |
| 9 | D | Swap rules 10 and 40 |
| 10 | A | Swap rules 1 and 5 |
| 11 | C | Swap rules 1 and 2 |
| 12 | D | Swap rules 1 and 3 |

## Working

1. **B.** Now rule 1 decides and the packet is allowed. After the swap rule 3 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
2. **D.** Now rule 10 decides and the packet is allowed. After the swap rule 40 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
3. **B.** Now rule 10 decides and the packet is denied. After the swap rule 30 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
4. **A.** Now rule 10 decides and the packet is denied. After the swap rule 20 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
5. **C.** Now rule 3 decides and the packet is denied. After the swap rule 5 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
6. **C.** Now rule 10 decides and the packet is denied. After the swap rule 30 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
7. **C.** Now rule 1 decides and the packet is allowed. After the swap rule 2 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
8. **C.** Now rule 20 decides and the packet is allowed. After the swap rule 30 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
9. **D.** Now rule 10 decides and the packet is denied. After the swap rule 20 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
10. **A.** Now rule 1 decides and the packet is allowed. After the swap rule 2 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
11. **C.** Now rule 1 decides and the packet is allowed. After the swap rule 2 is the first match and the packet is denied; each other swap leaves the first matching rule's action unchanged.
12. **D.** Now rule 1 decides and the packet is denied. After the swap rule 3 is the first match and the packet is allowed; each other swap leaves the first matching rule's action unchanged.
