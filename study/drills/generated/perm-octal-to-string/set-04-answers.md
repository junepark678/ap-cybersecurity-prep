# Digits to permission string: set 04 answers

Kind `perm-octal-to-string`, seed 4. Back to the [worksheet](set-04.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | `-rwx---rwx` |
| 2 | B | `-r--r-----` |
| 3 | A | `--wxr-xr-x` |
| 4 | B | `-r-x-wxrw-` |
| 5 | A | `-rw-------` |
| 6 | B | `-rw-------` |
| 7 | B | `-rw-rw--w-` |
| 8 | B | `-rw-------` |
| 9 | A | `-rwxrw----` |
| 10 | A | `-r-xr--r--` |
| 11 | C | `----rw-rw-` |
| 12 | D | `-r-xrwx---` |

## Working

1. **C.** 7 is `rwx`, 0 is `---` and 7 is `rwx`, after the `-` of a regular file.
2. **B.** 4 is `r--`, 4 is `r--` and 0 is `---`, after the `-` of a regular file.
3. **A.** 3 is `-wx`, 5 is `r-x` and 5 is `r-x`, after the `-` of a regular file.
4. **B.** 5 is `r-x`, 3 is `-wx` and 6 is `rw-`, after the `-` of a regular file.
5. **A.** 6 is `rw-`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
6. **B.** 6 is `rw-`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
7. **B.** 6 is `rw-`, 6 is `rw-` and 2 is `-w-`, after the `-` of a regular file.
8. **B.** 6 is `rw-`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
9. **A.** 7 is `rwx`, 6 is `rw-` and 0 is `---`, after the `-` of a regular file.
10. **A.** 5 is `r-x`, 4 is `r--` and 4 is `r--`, after the `-` of a regular file.
11. **C.** 0 is `---`, 6 is `rw-` and 6 is `rw-`, after the `-` of a regular file.
12. **D.** 5 is `r-x`, 7 is `rwx` and 0 is `---`, after the `-` of a regular file.
