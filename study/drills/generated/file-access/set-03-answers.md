# Who can do what to this file: set 03 answers

Kind `file-access`, seed 3. Back to the [worksheet](set-03.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | B | The owner only |
| 2 | B | Read and execute |
| 3 | A | The owner only |
| 4 | D | Write only |
| 5 | B | Read and write |
| 6 | C | The owner only |
| 7 | D | Read only |
| 8 | A | The owner and group members |
| 9 | C | Execute only |
| 10 | D | Other accounts only |
| 11 | B | The owner only |
| 12 | B | The owner and group members |

## Working

1. **B.** The read position is set in owner of `r-- --- ---`.
2. **B.** That account uses the owner triplet `r-x`.
3. **A.** The read position is set in owner of `rw- --- ---`.
4. **D.** That account uses the group triplet `-w-`.
5. **B.** That account uses the group triplet `rw-`.
6. **C.** The read position is set in owner of `rwx --- ---`.
7. **D.** That account uses the group triplet `r--`.
8. **A.** The read position is set in owner, group of `rwx r-- ---`.
9. **C.** That account uses the other triplet `--x`.
10. **D.** The write position is set in other of `--- --- rw-`.
11. **B.** The write position is set in owner of `rw- --- ---`.
12. **B.** The read position is set in owner, group of `r-- r-- ---`.
