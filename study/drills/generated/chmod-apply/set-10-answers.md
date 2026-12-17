# Apply chmod to a listing: set 10 answers

Kind `chmod-apply`, seed 10. Back to the [worksheet](set-10.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | D | `-----wxr--` |
| 2 | C | `-rwx-wx--x` |
| 3 | A | `--w-rwxrwx` |
| 4 | C | `-rw-r---w-` |
| 5 | D | `-r--r-xrwx` |
| 6 | C | `-r--r-----` |
| 7 | A | `-r--r--r--` |
| 8 | D | `-r-xrwxrwx` |
| 9 | A | `-rw-r-xr-x` |
| 10 | B | `-rwxrwxrwx` |
| 11 | B | `-rw-r--r--` |
| 12 | B | `----------` |

## Working

1. **D.** Starting from `-r---wxr--`, `u-rw` gives `-----wxr--`.
2. **C.** Starting from `-rw--w----`, `a+x` gives `-rwx-wx--x`.
3. **A.** Starting from `-rw-------`, `ug-rx` gives `--w-------`, then `go+rwx` gives `--w-rwxrwx`.
4. **C.** Starting from `-rw-r-----`, `go+w` gives `-rw-rw--w-`, then `g=r` gives `-rw-r---w-`.
5. **D.** Starting from `-r--r-xrw-`, `go+x` gives `-r--r-xrwx`.
6. **C.** Starting from `-rw-r-----`, `ug-wx` gives `-r--r-----`.
7. **A.** Starting from `-rwxr--r--`, `a=r` gives `-r--r--r--`.
8. **D.** Starting from `-r-xrwx--x`, `o+rw` gives `-r-xrwxrwx`.
9. **A.** Starting from `-rw-------`, `go=rw` gives `-rw-rw-rw-`, then `go=rx` gives `-rw-r-xr-x`.
10. **B.** Starting from `-rw-rw--w-`, `go+rx` gives `-rw-rwxrwx`, then `u=rwx` gives `-rwxrwxrwx`.
11. **B.** Starting from `-rw-------`, `go+r` gives `-rw-r--r--`.
12. **B.** Starting from `-rw-------`, `u-rwx` gives `----------`.
