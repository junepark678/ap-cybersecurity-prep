# Who can do what to this file: set 06 answers

Kind `file-access`, seed 6. Back to the [worksheet](set-06.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | No access |
| 2 | B | No access |
| 3 | C | Execute only |
| 4 | A | Execute only |
| 5 | B | Group members only |
| 6 | B | Read and execute |
| 7 | D | Execute only |
| 8 | B | Execute only |
| 9 | B | Other accounts only |
| 10 | A | Group members only |
| 11 | D | No access |
| 12 | A | Write only |

## Working

1. **C.** That account uses the other triplet `---`.
2. **B.** That account uses the other triplet `---`.
3. **C.** That account uses the other triplet `--x`.
4. **A.** That account uses the group triplet `--x`.
5. **B.** The execute position is set in group of `r-- r-x r--`.
6. **B.** That account uses the owner triplet `r-x`.
7. **D.** That account uses the owner triplet `--x`.
8. **B.** That account uses the other triplet `--x`.
9. **B.** The execute position is set in other of `rw- r-- -wx`.
10. **A.** The write position is set in group of `r-x -w- r-x`.
11. **D.** That account uses the other triplet `---`.
12. **A.** That account uses the group triplet `-w-`.
