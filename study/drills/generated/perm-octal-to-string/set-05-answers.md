# Digits to permission string: set 05 answers

Kind `perm-octal-to-string`, seed 5. Back to the [worksheet](set-05.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | D | `-rw---x--x` |
| 2 | B | `-rw-r-----` |
| 3 | D | `-r---wx-w-` |
| 4 | B | `-rwx--x---` |
| 5 | D | `-r-x--xr-x` |
| 6 | A | `-rw-rw----` |
| 7 | C | `--w--w--wx` |
| 8 | A | `---x------` |
| 9 | D | `-rw-r-----` |
| 10 | D | `-r-xr-x--x` |
| 11 | D | `-r---wx-w-` |
| 12 | C | `--w--wxrwx` |

## Working

1. **D.** 6 is `rw-`, 1 is `--x` and 1 is `--x`, after the `-` of a regular file.
2. **B.** 6 is `rw-`, 4 is `r--` and 0 is `---`, after the `-` of a regular file.
3. **D.** 4 is `r--`, 3 is `-wx` and 2 is `-w-`, after the `-` of a regular file.
4. **B.** 7 is `rwx`, 1 is `--x` and 0 is `---`, after the `-` of a regular file.
5. **D.** 5 is `r-x`, 1 is `--x` and 5 is `r-x`, after the `-` of a regular file.
6. **A.** 6 is `rw-`, 6 is `rw-` and 0 is `---`, after the `-` of a regular file.
7. **C.** 2 is `-w-`, 2 is `-w-` and 3 is `-wx`, after the `-` of a regular file.
8. **A.** 1 is `--x`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
9. **D.** 6 is `rw-`, 4 is `r--` and 0 is `---`, after the `-` of a regular file.
10. **D.** 5 is `r-x`, 5 is `r-x` and 1 is `--x`, after the `-` of a regular file.
11. **D.** 4 is `r--`, 3 is `-wx` and 2 is `-w-`, after the `-` of a regular file.
12. **C.** 2 is `-w-`, 3 is `-wx` and 7 is `rwx`, after the `-` of a regular file.
