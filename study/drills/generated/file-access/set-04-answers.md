# Who can do what to this file: set 04 answers

Kind `file-access`, seed 4. Back to the [worksheet](set-04.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | The owner only |
| 2 | D | No access |
| 3 | B | The owner and other accounts |
| 4 | D | No access |
| 5 | C | No access |
| 6 | C | The owner only |
| 7 | A | The owner and group members |
| 8 | D | Read and write |
| 9 | A | The owner only |
| 10 | D | Read only |
| 11 | B | Execute only |
| 12 | C | Read, write and execute |

## Working

1. **C.** The execute position is set in owner of `rwx -w- ---`.
2. **D.** That account uses the other triplet `---`.
3. **B.** The read position is set in owner, other of `rw- -wx r--`.
4. **D.** That account uses the group triplet `---`.
5. **C.** That account uses the group triplet `---`.
6. **C.** The write position is set in owner of `rwx r-- r--`.
7. **A.** The read position is set in owner, group of `rwx r-x ---`.
8. **D.** That account uses the owner triplet `rw-`.
9. **A.** The read position is set in owner of `rwx -w- -w-`.
10. **D.** That account uses the group triplet `r--`.
11. **B.** That account uses the other triplet `--x`.
12. **C.** That account uses the owner triplet `rwx`.
