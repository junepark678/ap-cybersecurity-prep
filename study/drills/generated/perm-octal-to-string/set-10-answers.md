# Digits to permission string: set 10 answers

Kind `perm-octal-to-string`, seed 10. Back to the [worksheet](set-10.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | `-rw-rw----` |
| 2 | B | `-rwx--x---` |
| 3 | C | `-r--------` |
| 4 | D | `-r-x----w-` |
| 5 | C | `-rw-------` |
| 6 | B | `-r-x---r-x` |
| 7 | C | `-rwxr-xr-x` |
| 8 | A | `-r--r-----` |
| 9 | A | `-rw-rw----` |
| 10 | B | `-r--r-----` |
| 11 | C | `-rwxr-x---` |
| 12 | C | `-rwx-w----` |

## Working

1. **C.** 6 is `rw-`, 6 is `rw-` and 0 is `---`, after the `-` of a regular file.
2. **B.** 7 is `rwx`, 1 is `--x` and 0 is `---`, after the `-` of a regular file.
3. **C.** 4 is `r--`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
4. **D.** 5 is `r-x`, 0 is `---` and 2 is `-w-`, after the `-` of a regular file.
5. **C.** 6 is `rw-`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
6. **B.** 5 is `r-x`, 0 is `---` and 5 is `r-x`, after the `-` of a regular file.
7. **C.** 7 is `rwx`, 5 is `r-x` and 5 is `r-x`, after the `-` of a regular file.
8. **A.** 4 is `r--`, 4 is `r--` and 0 is `---`, after the `-` of a regular file.
9. **A.** 6 is `rw-`, 6 is `rw-` and 0 is `---`, after the `-` of a regular file.
10. **B.** 4 is `r--`, 4 is `r--` and 0 is `---`, after the `-` of a regular file.
11. **C.** 7 is `rwx`, 5 is `r-x` and 0 is `---`, after the `-` of a regular file.
12. **C.** 7 is `rwx`, 2 is `-w-` and 0 is `---`, after the `-` of a regular file.
