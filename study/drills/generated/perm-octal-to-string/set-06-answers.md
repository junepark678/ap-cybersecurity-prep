# Digits to permission string: set 06 answers

Kind `perm-octal-to-string`, seed 6. Back to the [worksheet](set-06.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | D | `-rwx-w--w-` |
| 2 | D | `-rwxrwx--x` |
| 3 | B | `-r-x------` |
| 4 | B | `-rw--wxr--` |
| 5 | C | `-rw-r-----` |
| 6 | B | `-rwx--x--x` |
| 7 | D | `--wxr-xr-x` |
| 8 | C | `-r-x------` |
| 9 | B | `-rw-r-----` |
| 10 | C | `-rw-------` |
| 11 | D | `-rw-------` |
| 12 | C | `----r-xr--` |

## Working

1. **D.** 7 is `rwx`, 2 is `-w-` and 2 is `-w-`, after the `-` of a regular file.
2. **D.** 7 is `rwx`, 7 is `rwx` and 1 is `--x`, after the `-` of a regular file.
3. **B.** 5 is `r-x`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
4. **B.** 6 is `rw-`, 3 is `-wx` and 4 is `r--`, after the `-` of a regular file.
5. **C.** 6 is `rw-`, 4 is `r--` and 0 is `---`, after the `-` of a regular file.
6. **B.** 7 is `rwx`, 1 is `--x` and 1 is `--x`, after the `-` of a regular file.
7. **D.** 3 is `-wx`, 5 is `r-x` and 5 is `r-x`, after the `-` of a regular file.
8. **C.** 5 is `r-x`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
9. **B.** 6 is `rw-`, 4 is `r--` and 0 is `---`, after the `-` of a regular file.
10. **C.** 6 is `rw-`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
11. **D.** 6 is `rw-`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
12. **C.** 0 is `---`, 5 is `r-x` and 4 is `r--`, after the `-` of a regular file.
