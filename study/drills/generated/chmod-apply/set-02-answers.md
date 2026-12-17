# Apply chmod to a listing: set 02 answers

Kind `chmod-apply`, seed 2. Back to the [worksheet](set-02.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | `-rw-------` |
| 2 | A | `-r--r--r-x` |
| 3 | D | `-r-------x` |
| 4 | B | `-rw--w----` |
| 5 | C | `-r--rw--w-` |
| 6 | B | `--------w-` |
| 7 | C | `-rw--w----` |
| 8 | C | `--w---x--x` |
| 9 | A | `--w-------` |
| 10 | C | `----------` |
| 11 | C | `-rw-----w-` |
| 12 | B | `-rwxrwxr--` |

## Working

1. **A.** Starting from `-r--r-----`, `u+w` gives `-rw-r-----`, then `g-r` gives `-rw-------`.
2. **A.** Starting from `-r-xr-xr-x`, `ug-wx` gives `-r--r--r-x`.
3. **D.** Starting from `-r--rw---x`, `g-rw` gives `-r-------x`.
4. **B.** Starting from `-rw-rw----`, `go-rx` gives `-rw--w----`.
5. **C.** Starting from `-r-xrw--w-`, `a-x` gives `-r--rw--w-`.
6. **B.** Starting from `-rw--w--w-`, `ug-w` gives `-r------w-`, then `u-r` gives `--------w-`.
7. **C.** Starting from `-rw-rw----`, `g-r` gives `-rw--w----`.
8. **C.** Starting from `--w---xr-x`, `o-rw` gives `--w---x--x`.
9. **A.** Starting from `-rw-------`, `ug-r` gives `--w-------`.
10. **C.** Starting from `-r--r--r--`, `g+rw` gives `-r--rw-r--`, then `a-rwx` gives `----------`.
11. **C.** Starting from `-rw--w--w-`, `g-rwx` gives `-rw-----w-`.
12. **B.** Starting from `-r--r--r--`, `ug=rwx` gives `-rwxrwxr--`.
