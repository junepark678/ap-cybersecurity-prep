# Who can do what to this file: set 10 answers

Kind `file-access`, seed 10. Back to the [worksheet](set-10.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | Write only |
| 2 | A | The owner and group members |
| 3 | A | No access |
| 4 | A | Read and execute |
| 5 | D | Execute only |
| 6 | B | Read and write |
| 7 | D | Read and write |
| 8 | D | The owner only |
| 9 | C | Execute only |
| 10 | D | Read only |
| 11 | A | No access |
| 12 | D | Read and write |

## Working

1. **C.** That account uses the owner triplet `-w-`.
2. **A.** The read position is set in owner, group of `rw- r-- ---`.
3. **A.** That account uses the other triplet `---`.
4. **A.** That account uses the other triplet `r-x`.
5. **D.** That account uses the group triplet `--x`.
6. **B.** That account uses the owner triplet `rw-`.
7. **D.** That account uses the group triplet `rw-`.
8. **D.** The execute position is set in owner of `r-x --- ---`.
9. **C.** That account uses the owner triplet `--x`.
10. **D.** That account uses the other triplet `r--`.
11. **A.** That account uses the other triplet `---`.
12. **D.** That account uses the group triplet `rw-`.
