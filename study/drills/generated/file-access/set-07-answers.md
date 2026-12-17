# Who can do what to this file: set 07 answers

Kind `file-access`, seed 7. Back to the [worksheet](set-07.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | Read only |
| 2 | B | The owner only |
| 3 | A | Read and write |
| 4 | C | No access |
| 5 | B | No access |
| 6 | B | Write and execute |
| 7 | B | Group members and other accounts |
| 8 | A | Read and write |
| 9 | B | The owner only |
| 10 | C | Write and execute |
| 11 | C | Execute only |
| 12 | B | Read and write |

## Working

1. **A.** That account uses the group triplet `r--`.
2. **B.** The write position is set in owner of `rwx --- ---`.
3. **A.** That account uses the owner triplet `rw-`.
4. **C.** That account uses the other triplet `---`.
5. **B.** That account uses the other triplet `---`.
6. **B.** That account uses the owner triplet `-wx`.
7. **B.** The execute position is set in group, other of `r-- -wx -wx`.
8. **A.** That account uses the owner triplet `rw-`.
9. **B.** The read position is set in owner of `rw- --- ---`.
10. **C.** That account uses the other triplet `-wx`.
11. **C.** That account uses the group triplet `--x`.
12. **B.** That account uses the owner triplet `rw-`.
