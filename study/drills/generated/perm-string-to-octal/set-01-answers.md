# Permission string to digits: set 01 answers

Kind `perm-string-to-octal`, seed 1. Back to the [worksheet](set-01.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | `254` |
| 2 | D | `431` |
| 3 | C | `774` |
| 4 | C | `770` |
| 5 | D | `052` |
| 6 | D | `662` |
| 7 | B | `660` |
| 8 | B | `751` |
| 9 | A | `544` |
| 10 | D | `740` |
| 11 | C | `322` |
| 12 | C | `673` |

## Working

1. **A.** `-w-` is 2, `r-x` is 5 and `r--` is 4, so the mode is `254`.
2. **D.** `r--` is 4, `-wx` is 3 and `--x` is 1, so the mode is `431`.
3. **C.** `rwx` is 7, `rwx` is 7 and `r--` is 4, so the mode is `774`.
4. **C.** `rwx` is 7, `rwx` is 7 and `---` is 0, so the mode is `770`.
5. **D.** `---` is 0, `r-x` is 5 and `-w-` is 2, so the mode is `052`.
6. **D.** `rw-` is 6, `rw-` is 6 and `-w-` is 2, so the mode is `662`.
7. **B.** `rw-` is 6, `rw-` is 6 and `---` is 0, so the mode is `660`.
8. **B.** `rwx` is 7, `r-x` is 5 and `--x` is 1, so the mode is `751`.
9. **A.** `r-x` is 5, `r--` is 4 and `r--` is 4, so the mode is `544`.
10. **D.** `rwx` is 7, `r--` is 4 and `---` is 0, so the mode is `740`.
11. **C.** `-wx` is 3, `-w-` is 2 and `-w-` is 2, so the mode is `322`.
12. **C.** `rw-` is 6, `rwx` is 7 and `-wx` is 3, so the mode is `673`.
