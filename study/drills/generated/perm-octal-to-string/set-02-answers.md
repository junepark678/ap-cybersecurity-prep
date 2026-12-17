# Digits to permission string: set 02 answers

Kind `perm-octal-to-string`, seed 2. Back to the [worksheet](set-02.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | `--wx--xrwx` |
| 2 | D | `-rwxr-xr--` |
| 3 | C | `-rwxrw----` |
| 4 | D | `-rwx---rw-` |
| 5 | A | `-rwx--x---` |
| 6 | A | `-rw-r--r--` |
| 7 | B | `-rw-rw----` |
| 8 | C | `-r-xr-----` |
| 9 | C | `----r-----` |
| 10 | C | `-rw-------` |
| 11 | A | `---xrw---x` |
| 12 | A | `----r-x--x` |

## Working

1. **A.** 3 is `-wx`, 1 is `--x` and 7 is `rwx`, after the `-` of a regular file.
2. **D.** 7 is `rwx`, 5 is `r-x` and 4 is `r--`, after the `-` of a regular file.
3. **C.** 7 is `rwx`, 6 is `rw-` and 0 is `---`, after the `-` of a regular file.
4. **D.** 7 is `rwx`, 0 is `---` and 6 is `rw-`, after the `-` of a regular file.
5. **A.** 7 is `rwx`, 1 is `--x` and 0 is `---`, after the `-` of a regular file.
6. **A.** 6 is `rw-`, 4 is `r--` and 4 is `r--`, after the `-` of a regular file.
7. **B.** 6 is `rw-`, 6 is `rw-` and 0 is `---`, after the `-` of a regular file.
8. **C.** 5 is `r-x`, 4 is `r--` and 0 is `---`, after the `-` of a regular file.
9. **C.** 0 is `---`, 4 is `r--` and 0 is `---`, after the `-` of a regular file.
10. **C.** 6 is `rw-`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
11. **A.** 1 is `--x`, 6 is `rw-` and 1 is `--x`, after the `-` of a regular file.
12. **A.** 0 is `---`, 5 is `r-x` and 1 is `--x`, after the `-` of a regular file.
