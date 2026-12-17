# Permission string to digits: set 08 answers

Kind `perm-string-to-octal`, seed 8. Back to the [worksheet](set-08.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | D | `446` |
| 2 | B | `720` |
| 3 | B | `710` |
| 4 | D | `400` |
| 5 | C | `440` |
| 6 | D | `500` |
| 7 | A | `440` |
| 8 | A | `620` |
| 9 | A | `775` |
| 10 | C | `640` |
| 11 | D | `640` |
| 12 | B | `644` |

## Working

1. **D.** `r--` is 4, `r--` is 4 and `rw-` is 6, so the mode is `446`.
2. **B.** `rwx` is 7, `-w-` is 2 and `---` is 0, so the mode is `720`.
3. **B.** `rwx` is 7, `--x` is 1 and `---` is 0, so the mode is `710`.
4. **D.** `r--` is 4, `---` is 0 and `---` is 0, so the mode is `400`.
5. **C.** `r--` is 4, `r--` is 4 and `---` is 0, so the mode is `440`.
6. **D.** `r-x` is 5, `---` is 0 and `---` is 0, so the mode is `500`.
7. **A.** `r--` is 4, `r--` is 4 and `---` is 0, so the mode is `440`.
8. **A.** `rw-` is 6, `-w-` is 2 and `---` is 0, so the mode is `620`.
9. **A.** `rwx` is 7, `rwx` is 7 and `r-x` is 5, so the mode is `775`.
10. **C.** `rw-` is 6, `r--` is 4 and `---` is 0, so the mode is `640`.
11. **D.** `rw-` is 6, `r--` is 4 and `---` is 0, so the mode is `640`.
12. **B.** `rw-` is 6, `r--` is 4 and `r--` is 4, so the mode is `644`.
