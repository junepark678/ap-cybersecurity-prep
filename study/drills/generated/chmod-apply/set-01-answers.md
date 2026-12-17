# Apply chmod to a listing: set 01 answers

Kind `chmod-apply`, seed 1. Back to the [worksheet](set-01.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | `----------` |
| 2 | C | `--w--w--w-` |
| 3 | C | `-rwxr-xr--` |
| 4 | A | `--w-rw-rw-` |
| 5 | D | `----------` |
| 6 | B | `-rw-------` |
| 7 | D | `----r-----` |
| 8 | C | `-rw--w----` |
| 9 | C | `-rw------x` |
| 10 | D | `-r-xrwxr-x` |
| 11 | C | `-rw-rw-rw-` |
| 12 | C | `-rwxr--rwx` |

## Working

1. **A.** Starting from `-rw--w----`, `a=` gives `----------`.
2. **C.** Starting from `-rwx-w--w-`, `o=rx` gives `-rwx-w-r-x`, then `uo=w` gives `--w--w--w-`.
3. **C.** Starting from `-rwxr-x--x`, `o-wx` gives `-rwxr-x---`, then `o=r` gives `-rwxr-xr--`.
4. **A.** Starting from `-rw--w--w-`, `u-r` gives `--w--w--w-`, then `go+r` gives `--w-rw-rw-`.
5. **D.** Starting from `-rwx------`, `ug-rwx` gives `----------`.
6. **B.** Starting from `-rw-r-----`, `go-r` gives `-rw-------`.
7. **D.** Starting from `----r--r-x`, `o-rx` gives `----r-----`.
8. **C.** Starting from `-r--r-----`, `ug+rw` gives `-rw-rw----`, then `go-rx` gives `-rw--w----`.
9. **C.** Starting from `-rw-rw---x`, `g-rw` gives `-rw------x`.
10. **D.** Starting from `-rwxr-xr-x`, `u-w` gives `-r-xr-xr-x`, then `g+w` gives `-r-xrwxr-x`.
11. **C.** Starting from `-rw--w--w-`, `a+r` gives `-rw-rw-rw-`.
12. **C.** Starting from `-rwxr--r--`, `uo=rwx` gives `-rwxr--rwx`.
