# Apply chmod to a listing: set 06 answers

Kind `chmod-apply`, seed 6. Back to the [worksheet](set-06.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | `----------` |
| 2 | B | `---x------` |
| 3 | B | `--w-r-----` |
| 4 | B | `---x-w-r-x` |
| 5 | C | `---xr----x` |
| 6 | B | `-rwx--xrwx` |
| 7 | B | `---x-w---x` |
| 8 | D | `----------` |
| 9 | A | `-r--r--rw-` |
| 10 | A | `--w-------` |
| 11 | D | `---x--xrw-` |
| 12 | B | `-rwxr--r-x` |

## Working

1. **A.** Starting from `-rwx-wx--x`, `a-rwx` gives `----------`.
2. **B.** Starting from `-rwxrw----`, `ug-rw` gives `---x------`.
3. **B.** Starting from `-rw-r--r--`, `uo-r` gives `--w-r-----`.
4. **B.** Starting from `-r-x-w-r-x`, `ug-r` gives `---x-w-r-x`.
5. **C.** Starting from `-r--r-----`, `uo=x` gives `---xr----x`.
6. **B.** Starting from `-rwx--x--x`, `o+rwx` gives `-rwx--xrwx`.
7. **B.** Starting from `---x-w-r-x`, `go-r` gives `---x-w---x`.
8. **D.** Starting from `-rw-r--r--`, `go+rw` gives `-rw-rw-rw-`, then `a-rwx` gives `----------`.
9. **A.** Starting from `-r--r-----`, `o=rw` gives `-r--r--rw-`.
10. **A.** Starting from `-rw-------`, `a-r` gives `--w-------`.
11. **D.** Starting from `-rwxr-xr-x`, `a-rw` gives `---x--x--x`, then `o=rw` gives `---x--xrw-`.
12. **B.** Starting from `-rwxr-x--x`, `g-wx` gives `-rwxr----x`, then `a+r` gives `-rwxr--r-x`.
