# Who can do what to this file: set 09 answers

Kind `file-access`, seed 9. Back to the [worksheet](set-09.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | No access |
| 2 | A | Read only |
| 3 | C | The owner only |
| 4 | C | Read and execute |
| 5 | C | Read and write |
| 6 | D | No access |
| 7 | B | Read only |
| 8 | C | Read only |
| 9 | A | Read and write |
| 10 | C | Write and execute |
| 11 | D | Read, write and execute |
| 12 | A | No access |

## Working

1. **C.** That account uses the other triplet `---`.
2. **A.** That account uses the owner triplet `r--`.
3. **C.** The read position is set in owner of `rw- -w- ---`.
4. **C.** That account uses the other triplet `r-x`.
5. **C.** That account uses the owner triplet `rw-`.
6. **D.** That account uses the group triplet `---`.
7. **B.** That account uses the group triplet `r--`.
8. **C.** That account uses the group triplet `r--`.
9. **A.** That account uses the owner triplet `rw-`.
10. **C.** That account uses the group triplet `-wx`.
11. **D.** That account uses the owner triplet `rwx`.
12. **A.** That account uses the other triplet `---`.
