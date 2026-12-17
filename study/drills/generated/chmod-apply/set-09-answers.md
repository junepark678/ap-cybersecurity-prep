# Apply chmod to a listing: set 09 answers

Kind `chmod-apply`, seed 9. Back to the [worksheet](set-09.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | B | `-rwxrwx--x` |
| 2 | A | `-rwxr-xr--` |
| 3 | B | `-r--r---w-` |
| 4 | C | `-rwx-w--wx` |
| 5 | A | `--wx------` |
| 6 | D | `-rw-rwx-wx` |
| 7 | A | `---xrw-r-x` |
| 8 | C | `----------` |
| 9 | B | `-rw-rw----` |
| 10 | A | `--wx------` |
| 11 | A | `------x--x` |
| 12 | A | `----------` |

## Working

1. **B.** Starting from `-rwxrw---x`, `ug+x` gives `-rwxrwx--x`.
2. **A.** Starting from `-rw-r--r--`, `ug+x` gives `-rwxr-xr--`.
3. **B.** Starting from `--wxr-x-w-`, `g=r` gives `--wxr---w-`, then `u=r` gives `-r--r---w-`.
4. **C.** Starting from `-rwxrw-rw-`, `go-r` gives `-rwx-w--w-`, then `uo+wx` gives `-rwx-w--wx`.
5. **A.** Starting from `-rwx------`, `ug-r` gives `--wx------`.
6. **D.** Starting from `-rw-rw--w-`, `go+wx` gives `-rw-rwx-wx`.
7. **A.** Starting from `---xrw---x`, `o+rx` gives `---xrw-r-x`.
8. **C.** Starting from `-rw-------`, `ug=wx` gives `--wx-wx---`, then `a-rwx` gives `----------`.
9. **B.** Starting from `-rw-------`, `g+rw` gives `-rw-rw----`.
10. **A.** Starting from `-rwx------`, `uo-r` gives `--wx------`.
11. **A.** Starting from `-r--------`, `go=x` gives `-r----x--x`, then `a-rw` gives `------x--x`.
12. **A.** Starting from `-r--------`, `a-r` gives `----------`.
