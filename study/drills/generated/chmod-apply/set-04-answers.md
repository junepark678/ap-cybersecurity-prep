# Apply chmod to a listing: set 04 answers

Kind `chmod-apply`, seed 4. Back to the [worksheet](set-04.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | D | `--w-rwx-w-` |
| 2 | A | `-rwx----w-` |
| 3 | B | `-r-x--x--x` |
| 4 | C | `-rw----rwx` |
| 5 | C | `-rw-rw----` |
| 6 | A | `-r-------x` |
| 7 | B | `-rwx-w--wx` |
| 8 | B | `-rwxrwxrwx` |
| 9 | B | `---x---rw-` |
| 10 | B | `-r-x-wx-wx` |
| 11 | B | `-r---wx-w-` |
| 12 | B | `-rwx-wx---` |

## Working

1. **D.** Starting from `----rwxrw-`, `uo-rx` gives `----rwx-w-`, then `u=w` gives `--w-rwx-w-`.
2. **A.** Starting from `--w-----w-`, `u+rx` gives `-rwx----w-`.
3. **B.** Starting from `-r-x------`, `go=x` gives `-r-x--x--x`.
4. **C.** Starting from `-rw-------`, `o+rwx` gives `-rw----rwx`.
5. **C.** Starting from `-rwx--x--x`, `a-wx` gives `-r--------`, then `ug+rw` gives `-rw-rw----`.
6. **A.** Starting from `-r--------`, `o+x` gives `-r-------x`.
7. **B.** Starting from `-rw--w--w-`, `uo+wx` gives `-rwx-w--wx`.
8. **B.** Starting from `-rwxrwx--x`, `go+rw` gives `-rwxrwxrwx`.
9. **B.** Starting from `-rwxrw-rw-`, `ug-rw` gives `---x---rw-`.
10. **B.** Starting from `-rwxrwxrwx`, `u-w` gives `-r-xrwxrwx`, then `go=wx` gives `-r-x-wx-wx`.
11. **B.** Starting from `-r--------`, `go+wx` gives `-r---wx-wx`, then `uo-x` gives `-r---wx-w-`.
12. **B.** Starting from `---x-wx---`, `u+rwx` gives `-rwx-wx---`.
