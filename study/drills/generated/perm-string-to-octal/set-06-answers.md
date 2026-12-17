# Permission string to digits: set 06 answers

Kind `perm-string-to-octal`, seed 6. Back to the [worksheet](set-06.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | `664` |
| 2 | C | `762` |
| 3 | C | `274` |
| 4 | D | `511` |
| 5 | D | `400` |
| 6 | C | `511` |
| 7 | A | `475` |
| 8 | B | `600` |
| 9 | D | `544` |
| 10 | D | `476` |
| 11 | A | `137` |
| 12 | B | `660` |

## Working

1. **C.** `rw-` is 6, `rw-` is 6 and `r--` is 4, so the mode is `664`.
2. **C.** `rwx` is 7, `rw-` is 6 and `-w-` is 2, so the mode is `762`.
3. **C.** `-w-` is 2, `rwx` is 7 and `r--` is 4, so the mode is `274`.
4. **D.** `r-x` is 5, `--x` is 1 and `--x` is 1, so the mode is `511`.
5. **D.** `r--` is 4, `---` is 0 and `---` is 0, so the mode is `400`.
6. **C.** `r-x` is 5, `--x` is 1 and `--x` is 1, so the mode is `511`.
7. **A.** `r--` is 4, `rwx` is 7 and `r-x` is 5, so the mode is `475`.
8. **B.** `rw-` is 6, `---` is 0 and `---` is 0, so the mode is `600`.
9. **D.** `r-x` is 5, `r--` is 4 and `r--` is 4, so the mode is `544`.
10. **D.** `r--` is 4, `rwx` is 7 and `rw-` is 6, so the mode is `476`.
11. **A.** `--x` is 1, `-wx` is 3 and `rwx` is 7, so the mode is `137`.
12. **B.** `rw-` is 6, `rw-` is 6 and `---` is 0, so the mode is `660`.
