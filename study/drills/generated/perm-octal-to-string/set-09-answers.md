# Digits to permission string: set 09 answers

Kind `perm-octal-to-string`, seed 9. Back to the [worksheet](set-09.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | `-r-x--x--x` |
| 2 | C | `-rwxrwx--x` |
| 3 | B | `----r---wx` |
| 4 | A | `--w-rwxr-x` |
| 5 | A | `-rwx------` |
| 6 | C | `-r-x------` |
| 7 | A | `-rwx-w----` |
| 8 | D | `---xrw-r-x` |
| 9 | A | `-rw-rw----` |
| 10 | A | `-rw-r-----` |
| 11 | B | `-r--------` |
| 12 | A | `-r-xr-x---` |

## Working

1. **C.** 5 is `r-x`, 1 is `--x` and 1 is `--x`, after the `-` of a regular file.
2. **C.** 7 is `rwx`, 7 is `rwx` and 1 is `--x`, after the `-` of a regular file.
3. **B.** 0 is `---`, 4 is `r--` and 3 is `-wx`, after the `-` of a regular file.
4. **A.** 2 is `-w-`, 7 is `rwx` and 5 is `r-x`, after the `-` of a regular file.
5. **A.** 7 is `rwx`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
6. **C.** 5 is `r-x`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
7. **A.** 7 is `rwx`, 2 is `-w-` and 0 is `---`, after the `-` of a regular file.
8. **D.** 1 is `--x`, 6 is `rw-` and 5 is `r-x`, after the `-` of a regular file.
9. **A.** 6 is `rw-`, 6 is `rw-` and 0 is `---`, after the `-` of a regular file.
10. **A.** 6 is `rw-`, 4 is `r--` and 0 is `---`, after the `-` of a regular file.
11. **B.** 4 is `r--`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
12. **A.** 5 is `r-x`, 5 is `r-x` and 0 is `---`, after the `-` of a regular file.
