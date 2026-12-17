# Digits to permission string: set 08 answers

Kind `perm-octal-to-string`, seed 8. Back to the [worksheet](set-08.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | D | `-rw-rw--w-` |
| 2 | A | `-rwxrwxr--` |
| 3 | A | `-r--------` |
| 4 | C | `-rw-r--r--` |
| 5 | A | `-rwxr-xr-x` |
| 6 | B | `-rw---x-wx` |
| 7 | A | `-r-xr-x---` |
| 8 | A | `-r-xr--r--` |
| 9 | C | `-rwx-w--w-` |
| 10 | B | `-r-----r-x` |
| 11 | D | `-rw--w--w-` |
| 12 | D | `-rwxrwxr--` |

## Working

1. **D.** 6 is `rw-`, 6 is `rw-` and 2 is `-w-`, after the `-` of a regular file.
2. **A.** 7 is `rwx`, 7 is `rwx` and 4 is `r--`, after the `-` of a regular file.
3. **A.** 4 is `r--`, 0 is `---` and 0 is `---`, after the `-` of a regular file.
4. **C.** 6 is `rw-`, 4 is `r--` and 4 is `r--`, after the `-` of a regular file.
5. **A.** 7 is `rwx`, 5 is `r-x` and 5 is `r-x`, after the `-` of a regular file.
6. **B.** 6 is `rw-`, 1 is `--x` and 3 is `-wx`, after the `-` of a regular file.
7. **A.** 5 is `r-x`, 5 is `r-x` and 0 is `---`, after the `-` of a regular file.
8. **A.** 5 is `r-x`, 4 is `r--` and 4 is `r--`, after the `-` of a regular file.
9. **C.** 7 is `rwx`, 2 is `-w-` and 2 is `-w-`, after the `-` of a regular file.
10. **B.** 4 is `r--`, 0 is `---` and 5 is `r-x`, after the `-` of a regular file.
11. **D.** 6 is `rw-`, 2 is `-w-` and 2 is `-w-`, after the `-` of a regular file.
12. **D.** 7 is `rwx`, 7 is `rwx` and 4 is `r--`, after the `-` of a regular file.
