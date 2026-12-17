# Permission string to digits: set 04 answers

Kind `perm-string-to-octal`, seed 4. Back to the [worksheet](set-04.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | `540` |
| 2 | B | `540` |
| 3 | A | `412` |
| 4 | C | `600` |
| 5 | D | `710` |
| 6 | C | `740` |
| 7 | C | `743` |
| 8 | B | `722` |
| 9 | D | `701` |
| 10 | D | `400` |
| 11 | C | `644` |
| 12 | C | `510` |

## Working

1. **C.** `r-x` is 5, `r--` is 4 and `---` is 0, so the mode is `540`.
2. **B.** `r-x` is 5, `r--` is 4 and `---` is 0, so the mode is `540`.
3. **A.** `r--` is 4, `--x` is 1 and `-w-` is 2, so the mode is `412`.
4. **C.** `rw-` is 6, `---` is 0 and `---` is 0, so the mode is `600`.
5. **D.** `rwx` is 7, `--x` is 1 and `---` is 0, so the mode is `710`.
6. **C.** `rwx` is 7, `r--` is 4 and `---` is 0, so the mode is `740`.
7. **C.** `rwx` is 7, `r--` is 4 and `-wx` is 3, so the mode is `743`.
8. **B.** `rwx` is 7, `-w-` is 2 and `-w-` is 2, so the mode is `722`.
9. **D.** `rwx` is 7, `---` is 0 and `--x` is 1, so the mode is `701`.
10. **D.** `r--` is 4, `---` is 0 and `---` is 0, so the mode is `400`.
11. **C.** `rw-` is 6, `r--` is 4 and `r--` is 4, so the mode is `644`.
12. **C.** `r-x` is 5, `--x` is 1 and `---` is 0, so the mode is `510`.
