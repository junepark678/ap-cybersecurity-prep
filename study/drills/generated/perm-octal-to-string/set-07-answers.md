# Digits to permission string: set 07 answers

Kind `perm-octal-to-string`, seed 7. Back to the [worksheet](set-07.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | D | `---x---r--` |
| 2 | D | `-r-x------` |
| 3 | B | `-r-x------` |
| 4 | B | `-rw--w-rw-` |
| 5 | D | `-rw-------` |
| 6 | C | `-rwxrwxr--` |
| 7 | D | `-r-x--x---` |
| 8 | A | `-rw-r-----` |
| 9 | A | `-r--r-----` |
| 10 | A | `-rwx-w----` |
| 11 | B | `--wxrw----` |
| 12 | C | `-rwx--x---` |

## Working

1. **D.** 1 is `--x`, 0 is `---` and 4 is `r--`, after the `-` of a regular file.
2. **D.** 5 is `r-x`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
3. **B.** 5 is `r-x`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
4. **B.** 6 is `rw-`, 2 is `-w-` and 6 is `rw-`, after the `-` of a regular file.
5. **D.** 6 is `rw-`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
6. **C.** 7 is `rwx`, 7 is `rwx` and 4 is `r--`, after the `-` of a regular file.
7. **D.** 5 is `r-x`, 1 is `--x` and 0 is `---`, after the `-` of a regular file.
8. **A.** 6 is `rw-`, 4 is `r--` and 0 is `---`, after the `-` of a regular file.
9. **A.** 4 is `r--`, 4 is `r--` and 0 is `---`, after the `-` of a regular file.
10. **A.** 7 is `rwx`, 2 is `-w-` and 0 is `---`, after the `-` of a regular file.
11. **B.** 3 is `-wx`, 6 is `rw-` and 0 is `---`, after the `-` of a regular file.
12. **C.** 7 is `rwx`, 1 is `--x` and 0 is `---`, after the `-` of a regular file.
