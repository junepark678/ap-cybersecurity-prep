# Digits to permission string: set 01 answers

Kind `perm-octal-to-string`, seed 1. Back to the [worksheet](set-01.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | B | `-r-xrwx---` |
| 2 | A | `-r---wx-wx` |
| 3 | C | `-r-x---r--` |
| 4 | C | `-rwx------` |
| 5 | C | `-rwx-wx-w-` |
| 6 | D | `-r--r-----` |
| 7 | B | `-r--r-xr-x` |
| 8 | D | `----rw-rwx` |
| 9 | A | `-rwx-wx-w-` |
| 10 | A | `-r--------` |
| 11 | D | `--wx--xrw-` |
| 12 | B | `-r-x------` |

## Working

1. **B.** 5 is `r-x`, 7 is `rwx` and 0 is `---`, after the `-` of a regular file.
2. **A.** 4 is `r--`, 3 is `-wx` and 3 is `-wx`, after the `-` of a regular file.
3. **C.** 5 is `r-x`, 0 is `---` and 4 is `r--`, after the `-` of a regular file.
4. **C.** 7 is `rwx`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
5. **C.** 7 is `rwx`, 3 is `-wx` and 2 is `-w-`, after the `-` of a regular file.
6. **D.** 4 is `r--`, 4 is `r--` and 0 is `---`, after the `-` of a regular file.
7. **B.** 4 is `r--`, 5 is `r-x` and 5 is `r-x`, after the `-` of a regular file.
8. **D.** 0 is `---`, 6 is `rw-` and 7 is `rwx`, after the `-` of a regular file.
9. **A.** 7 is `rwx`, 3 is `-wx` and 2 is `-w-`, after the `-` of a regular file.
10. **A.** 4 is `r--`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
11. **D.** 3 is `-wx`, 1 is `--x` and 6 is `rw-`, after the `-` of a regular file.
12. **B.** 5 is `r-x`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
