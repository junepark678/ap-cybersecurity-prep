# Permission string to digits: set 03 answers

Kind `perm-string-to-octal`, seed 3. Back to the [worksheet](set-03.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | `622` |
| 2 | A | `550` |
| 3 | B | `423` |
| 4 | B | `420` |
| 5 | D | `414` |
| 6 | B | `774` |
| 7 | B | `500` |
| 8 | D | `732` |
| 9 | A | `370` |
| 10 | A | `711` |
| 11 | B | `005` |
| 12 | B | `775` |

## Working

1. **C.** `rw-` is 6, `-w-` is 2 and `-w-` is 2, so the mode is `622`.
2. **A.** `r-x` is 5, `r-x` is 5 and `---` is 0, so the mode is `550`.
3. **B.** `r--` is 4, `-w-` is 2 and `-wx` is 3, so the mode is `423`.
4. **B.** `r--` is 4, `-w-` is 2 and `---` is 0, so the mode is `420`.
5. **D.** `r--` is 4, `--x` is 1 and `r--` is 4, so the mode is `414`.
6. **B.** `rwx` is 7, `rwx` is 7 and `r--` is 4, so the mode is `774`.
7. **B.** `r-x` is 5, `---` is 0 and `---` is 0, so the mode is `500`.
8. **D.** `rwx` is 7, `-wx` is 3 and `-w-` is 2, so the mode is `732`.
9. **A.** `-wx` is 3, `rwx` is 7 and `---` is 0, so the mode is `370`.
10. **A.** `rwx` is 7, `--x` is 1 and `--x` is 1, so the mode is `711`.
11. **B.** `---` is 0, `---` is 0 and `r-x` is 5, so the mode is `005`.
12. **B.** `rwx` is 7, `rwx` is 7 and `r-x` is 5, so the mode is `775`.
