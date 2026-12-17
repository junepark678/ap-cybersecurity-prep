# Digits to permission string: set 03 answers

Kind `perm-octal-to-string`, seed 3. Back to the [worksheet](set-03.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | B | `-rwx-wxr-x` |
| 2 | B | `-r-xr--r--` |
| 3 | C | `-rwxrwx--x` |
| 4 | B | `-rw-r-----` |
| 5 | B | `-rwx--x---` |
| 6 | B | `-rwxr-----` |
| 7 | C | `-rw-rw-r--` |
| 8 | A | `-rw-rw----` |
| 9 | C | `-rwxr-----` |
| 10 | D | `-r--------` |
| 11 | B | `-rwxrwx-wx` |
| 12 | B | `-r--------` |

## Working

1. **B.** 7 is `rwx`, 3 is `-wx` and 5 is `r-x`, after the `-` of a regular file.
2. **B.** 5 is `r-x`, 4 is `r--` and 4 is `r--`, after the `-` of a regular file.
3. **C.** 7 is `rwx`, 7 is `rwx` and 1 is `--x`, after the `-` of a regular file.
4. **B.** 6 is `rw-`, 4 is `r--` and 0 is `---`, after the `-` of a regular file.
5. **B.** 7 is `rwx`, 1 is `--x` and 0 is `---`, after the `-` of a regular file.
6. **B.** 7 is `rwx`, 4 is `r--` and 0 is `---`, after the `-` of a regular file.
7. **C.** 6 is `rw-`, 6 is `rw-` and 4 is `r--`, after the `-` of a regular file.
8. **A.** 6 is `rw-`, 6 is `rw-` and 0 is `---`, after the `-` of a regular file.
9. **C.** 7 is `rwx`, 4 is `r--` and 0 is `---`, after the `-` of a regular file.
10. **D.** 4 is `r--`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
11. **B.** 7 is `rwx`, 7 is `rwx` and 3 is `-wx`, after the `-` of a regular file.
12. **B.** 4 is `r--`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
