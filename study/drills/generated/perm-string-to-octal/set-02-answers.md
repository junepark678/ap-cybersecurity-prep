# Permission string to digits: set 02 answers

Kind `perm-string-to-octal`, seed 2. Back to the [worksheet](set-02.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | D | `511` |
| 2 | D | `600` |
| 3 | B | `620` |
| 4 | C | `345` |
| 5 | A | `710` |
| 6 | A | `711` |
| 7 | A | `700` |
| 8 | B | `500` |
| 9 | A | `662` |
| 10 | B | `400` |
| 11 | C | `620` |
| 12 | D | `711` |

## Working

1. **D.** `r-x` is 5, `--x` is 1 and `--x` is 1, so the mode is `511`.
2. **D.** `rw-` is 6, `---` is 0 and `---` is 0, so the mode is `600`.
3. **B.** `rw-` is 6, `-w-` is 2 and `---` is 0, so the mode is `620`.
4. **C.** `-wx` is 3, `r--` is 4 and `r-x` is 5, so the mode is `345`.
5. **A.** `rwx` is 7, `--x` is 1 and `---` is 0, so the mode is `710`.
6. **A.** `rwx` is 7, `--x` is 1 and `--x` is 1, so the mode is `711`.
7. **A.** `rwx` is 7, `---` is 0 and `---` is 0, so the mode is `700`.
8. **B.** `r-x` is 5, `---` is 0 and `---` is 0, so the mode is `500`.
9. **A.** `rw-` is 6, `rw-` is 6 and `-w-` is 2, so the mode is `662`.
10. **B.** `r--` is 4, `---` is 0 and `---` is 0, so the mode is `400`.
11. **C.** `rw-` is 6, `-w-` is 2 and `---` is 0, so the mode is `620`.
12. **D.** `rwx` is 7, `--x` is 1 and `--x` is 1, so the mode is `711`.
