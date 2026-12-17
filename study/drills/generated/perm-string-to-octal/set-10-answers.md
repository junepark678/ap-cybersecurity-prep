# Permission string to digits: set 10 answers

Kind `perm-string-to-octal`, seed 10. Back to the [worksheet](set-10.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | B | `620` |
| 2 | B | `644` |
| 3 | A | `511` |
| 4 | C | `744` |
| 5 | A | `500` |
| 6 | B | `640` |
| 7 | C | `640` |
| 8 | B | `315` |
| 9 | A | `425` |
| 10 | A | `751` |
| 11 | B | `766` |
| 12 | B | `571` |

## Working

1. **B.** `rw-` is 6, `-w-` is 2 and `---` is 0, so the mode is `620`.
2. **B.** `rw-` is 6, `r--` is 4 and `r--` is 4, so the mode is `644`.
3. **A.** `r-x` is 5, `--x` is 1 and `--x` is 1, so the mode is `511`.
4. **C.** `rwx` is 7, `r--` is 4 and `r--` is 4, so the mode is `744`.
5. **A.** `r-x` is 5, `---` is 0 and `---` is 0, so the mode is `500`.
6. **B.** `rw-` is 6, `r--` is 4 and `---` is 0, so the mode is `640`.
7. **C.** `rw-` is 6, `r--` is 4 and `---` is 0, so the mode is `640`.
8. **B.** `-wx` is 3, `--x` is 1 and `r-x` is 5, so the mode is `315`.
9. **A.** `r--` is 4, `-w-` is 2 and `r-x` is 5, so the mode is `425`.
10. **A.** `rwx` is 7, `r-x` is 5 and `--x` is 1, so the mode is `751`.
11. **B.** `rwx` is 7, `rw-` is 6 and `rw-` is 6, so the mode is `766`.
12. **B.** `r-x` is 5, `rwx` is 7 and `--x` is 1, so the mode is `571`.
