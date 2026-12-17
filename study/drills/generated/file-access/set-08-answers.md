# Who can do what to this file: set 08 answers

Kind `file-access`, seed 8. Back to the [worksheet](set-08.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | B | Read and write |
| 2 | D | No access |
| 3 | C | Other accounts only |
| 4 | D | No access |
| 5 | C | The owner and other accounts |
| 6 | D | Read and write |
| 7 | A | The owner and group members |
| 8 | A | Read and execute |
| 9 | B | Read and write |
| 10 | D | Write only |
| 11 | C | Read and execute |
| 12 | D | Write and execute |

## Working

1. **B.** That account uses the other triplet `rw-`.
2. **D.** That account uses the group triplet `---`.
3. **C.** The write position is set in other of `--- --x rwx`.
4. **D.** That account uses the group triplet `---`.
5. **C.** The execute position is set in owner, other of `--x -w- --x`.
6. **D.** That account uses the group triplet `rw-`.
7. **A.** The write position is set in owner, group of `rw- -w- ---`.
8. **A.** That account uses the owner triplet `r-x`.
9. **B.** That account uses the owner triplet `rw-`.
10. **D.** That account uses the group triplet `-w-`.
11. **C.** That account uses the owner triplet `r-x`.
12. **D.** That account uses the group triplet `-wx`.
