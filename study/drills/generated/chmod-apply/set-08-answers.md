# Apply chmod to a listing: set 08 answers

Kind `chmod-apply`, seed 8. Back to the [worksheet](set-08.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | `-rw-r---w-` |
| 2 | D | `-r--------` |
| 3 | D | `-rw-rwxrwx` |
| 4 | D | `-rw-rwxr-x` |
| 5 | C | `-------r--` |
| 6 | D | `-rwxr-xr--` |
| 7 | A | `--w-------` |
| 8 | D | `--wxrw-rwx` |
| 9 | B | `-r-xr----x` |
| 10 | D | `-r-xr-x--x` |
| 11 | D | `-r-xrwxr--` |
| 12 | D | `-rwxrw-r--` |

## Working

1. **C.** Starting from `-rw-r-----`, `uo+w` gives `-rw-r---w-`.
2. **D.** Starting from `-rw-------`, `a-w` gives `-r--------`.
3. **D.** Starting from `-rw--w----`, `go+rwx` gives `-rw-rwxrwx`.
4. **D.** Starting from `-rw-r-xr-x`, `g=rwx` gives `-rw-rwxr-x`.
5. **C.** Starting from `-rw-r--r--`, `g+rwx` gives `-rw-rwxr--`, then `ug=` gives `-------r--`.
6. **D.** Starting from `-rw-r--r--`, `ug+rx` gives `-rwxr-xr--`.
7. **A.** Starting from `-rw-r-----`, `a-r` gives `--w-------`.
8. **D.** Starting from `--wx-----x`, `go+rw` gives `--wxrw-rwx`.
9. **B.** Starting from `-r-xr-----`, `o+x` gives `-r-xr----x`.
10. **D.** Starting from `-r-xr-----`, `go+rx` gives `-r-xr-xr-x`, then `o-r` gives `-r-xr-x--x`.
11. **D.** Starting from `-r--r--r--`, `ug+rx` gives `-r-xr-xr--`, then `g+w` gives `-r-xrwxr--`.
12. **D.** Starting from `-rwxr--r--`, `g+w` gives `-rwxrw-r--`.
