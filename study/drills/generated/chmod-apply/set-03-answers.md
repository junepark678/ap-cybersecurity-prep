# Apply chmod to a listing: set 03 answers

Kind `chmod-apply`, seed 3. Back to the [worksheet](set-03.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | D | `--w--wx---` |
| 2 | C | `-r-x---r--` |
| 3 | D | `-r--r--rwx` |
| 4 | D | `--w-r-----` |
| 5 | C | `-rwxr-----` |
| 6 | D | `-rw-r----x` |
| 7 | A | `--wx--x---` |
| 8 | D | `-r-x--x-wx` |
| 9 | D | `---x------` |
| 10 | A | `-rwxrwx---` |
| 11 | A | `-rwxrwxrwx` |
| 12 | C | `-rwx-w--wx` |

## Working

1. **D.** Starting from `-rwx-wx--x`, `o-rx` gives `-rwx-wx---`, then `u-rx` gives `--w--wx---`.
2. **C.** Starting from `-rwx-w--w-`, `o+rw` gives `-rwx-w-rw-`, then `a-w` gives `-r-x---r--`.
3. **D.** Starting from `-r--rw-r-x`, `uo+w` gives `-rw-rw-rwx`, then `ug-w` gives `-r--r--rwx`.
4. **D.** Starting from `-r-xr-----`, `u=w` gives `--w-r-----`.
5. **C.** Starting from `-rwxr-xr--`, `go-x` gives `-rwxr--r--`, then `o-rx` gives `-rwxr-----`.
6. **D.** Starting from `-rwxr-x--x`, `ug-x` gives `-rw-r----x`.
7. **A.** Starting from `-rwx------`, `u-r` gives `--wx------`, then `ug+x` gives `--wx--x---`.
8. **D.** Starting from `-r----x-w-`, `uo+x` gives `-r-x--x-wx`.
9. **D.** Starting from `-rwxr-----`, `g-rw` gives `-rwx------`, then `ug-rw` gives `---x------`.
10. **A.** Starting from `-rw-------`, `g+rx` gives `-rw-r-x---`, then `ug+wx` gives `-rwxrwx---`.
11. **A.** Starting from `-rwxr-x---`, `go+rwx` gives `-rwxrwxrwx`.
12. **C.** Starting from `-rw--w--w-`, `uo+wx` gives `-rwx-w--wx`.
