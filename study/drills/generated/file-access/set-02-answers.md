# Who can do what to this file: set 02 answers

Kind `file-access`, seed 2. Back to the [worksheet](set-02.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | B | Read only |
| 2 | A | Read only |
| 3 | B | Read, write and execute |
| 4 | B | The owner only |
| 5 | C | Read and write |
| 6 | A | The owner and group members |
| 7 | A | Group members only |
| 8 | A | No access |
| 9 | C | Read and execute |
| 10 | A | No access |
| 11 | D | Write and execute |
| 12 | A | Read and execute |

## Working

1. **B.** That account uses the group triplet `r--`.
2. **A.** That account uses the owner triplet `r--`.
3. **B.** That account uses the group triplet `rwx`.
4. **B.** The read position is set in owner of `r-x --x --x`.
5. **C.** That account uses the owner triplet `rw-`.
6. **A.** The execute position is set in owner, group of `rwx rwx r--`.
7. **A.** The read position is set in group of `--x r-- --x`.
8. **A.** That account uses the other triplet `---`.
9. **C.** That account uses the owner triplet `r-x`.
10. **A.** That account uses the owner triplet `---`.
11. **D.** That account uses the group triplet `-wx`.
12. **A.** That account uses the owner triplet `r-x`.
