# Permission string to digits: set 05 answers

Kind `perm-string-to-octal`, seed 5. Back to the [worksheet](set-05.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | `566` |
| 2 | B | `711` |
| 3 | A | `214` |
| 4 | B | `654` |
| 5 | B | `510` |
| 6 | D | `600` |
| 7 | C | `554` |
| 8 | C | `620` |
| 9 | C | `622` |
| 10 | D | `511` |
| 11 | D | `025` |
| 12 | C | `774` |

## Working

1. **A.** `r-x` is 5, `rw-` is 6 and `rw-` is 6, so the mode is `566`.
2. **B.** `rwx` is 7, `--x` is 1 and `--x` is 1, so the mode is `711`.
3. **A.** `-w-` is 2, `--x` is 1 and `r--` is 4, so the mode is `214`.
4. **B.** `rw-` is 6, `r-x` is 5 and `r--` is 4, so the mode is `654`.
5. **B.** `r-x` is 5, `--x` is 1 and `---` is 0, so the mode is `510`.
6. **D.** `rw-` is 6, `---` is 0 and `---` is 0, so the mode is `600`.
7. **C.** `r-x` is 5, `r-x` is 5 and `r--` is 4, so the mode is `554`.
8. **C.** `rw-` is 6, `-w-` is 2 and `---` is 0, so the mode is `620`.
9. **C.** `rw-` is 6, `-w-` is 2 and `-w-` is 2, so the mode is `622`.
10. **D.** `r-x` is 5, `--x` is 1 and `--x` is 1, so the mode is `511`.
11. **D.** `---` is 0, `-w-` is 2 and `r-x` is 5, so the mode is `025`.
12. **C.** `rwx` is 7, `rwx` is 7 and `r--` is 4, so the mode is `774`.
