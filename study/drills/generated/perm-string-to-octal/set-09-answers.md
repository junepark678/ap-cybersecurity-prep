# Permission string to digits: set 09 answers

Kind `perm-string-to-octal`, seed 9. Back to the [worksheet](set-09.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | `076` |
| 2 | A | `751` |
| 3 | B | `700` |
| 4 | C | `006` |
| 5 | C | `134` |
| 6 | B | `400` |
| 7 | A | `600` |
| 8 | C | `722` |
| 9 | D | `766` |
| 10 | C | `554` |
| 11 | C | `125` |
| 12 | C | `143` |

## Working

1. **A.** `---` is 0, `rwx` is 7 and `rw-` is 6, so the mode is `076`.
2. **A.** `rwx` is 7, `r-x` is 5 and `--x` is 1, so the mode is `751`.
3. **B.** `rwx` is 7, `---` is 0 and `---` is 0, so the mode is `700`.
4. **C.** `---` is 0, `---` is 0 and `rw-` is 6, so the mode is `006`.
5. **C.** `--x` is 1, `-wx` is 3 and `r--` is 4, so the mode is `134`.
6. **B.** `r--` is 4, `---` is 0 and `---` is 0, so the mode is `400`.
7. **A.** `rw-` is 6, `---` is 0 and `---` is 0, so the mode is `600`.
8. **C.** `rwx` is 7, `-w-` is 2 and `-w-` is 2, so the mode is `722`.
9. **D.** `rwx` is 7, `rw-` is 6 and `rw-` is 6, so the mode is `766`.
10. **C.** `r-x` is 5, `r-x` is 5 and `r--` is 4, so the mode is `554`.
11. **C.** `--x` is 1, `-w-` is 2 and `r-x` is 5, so the mode is `125`.
12. **C.** `--x` is 1, `r--` is 4 and `-wx` is 3, so the mode is `143`.
