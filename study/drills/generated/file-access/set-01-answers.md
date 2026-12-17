# Who can do what to this file: set 01 answers

Kind `file-access`, seed 1. Back to the [worksheet](set-01.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | The owner and group members |
| 2 | A | Write and execute |
| 3 | B | Write only |
| 4 | C | Read, write and execute |
| 5 | C | Execute only |
| 6 | D | The owner only |
| 7 | B | No access |
| 8 | B | Read and write |
| 9 | B | Execute only |
| 10 | B | Read, write and execute |
| 11 | B | No access |
| 12 | B | Read, write and execute |

## Working

1. **A.** The execute position is set in owner, group of `rwx --x ---`.
2. **A.** That account uses the group triplet `-wx`.
3. **B.** That account uses the group triplet `-w-`.
4. **C.** That account uses the owner triplet `rwx`.
5. **C.** That account uses the other triplet `--x`.
6. **D.** The read position is set in owner of `r-x --x -wx`.
7. **B.** That account uses the other triplet `---`.
8. **B.** That account uses the other triplet `rw-`.
9. **B.** That account uses the owner triplet `--x`.
10. **B.** That account uses the owner triplet `rwx`.
11. **B.** That account uses the other triplet `---`.
12. **B.** That account uses the owner triplet `rwx`.
