# Apply chmod to a listing: set 05 answers

Kind `chmod-apply`, seed 5. Back to the [worksheet](set-05.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | D | `-rw-rwxrwx` |
| 2 | D | `--wx-wx-w-` |
| 3 | B | `-rw--wx---` |
| 4 | D | `--w--w----` |
| 5 | C | `----------` |
| 6 | D | `-rw--w-rw-` |
| 7 | B | `-rwx-wx---` |
| 8 | C | `-r-xr-xr-x` |
| 9 | D | `---x--x---` |
| 10 | A | `-rwxr--rw-` |
| 11 | A | `-r--rwxrwx` |
| 12 | C | `-rw-r--rw-` |

## Working

1. **D.** Starting from `-rw-rw-rw-`, `go+rwx` gives `-rw-rwxrwx`.
2. **D.** Starting from `--wx-wxrw-`, `o-rx` gives `--wx-wx-w-`.
3. **B.** Starting from `-rw-------`, `g+wx` gives `-rw--wx---`.
4. **D.** Starting from `-rw--w--w-`, `ug-r` gives `--w--w--w-`, then `o-wx` gives `--w--w----`.
5. **C.** Starting from `-rwxrw-r--`, `u-x` gives `-rw-rw-r--`, then `a-rw` gives `----------`.
6. **D.** Starting from `-rw--w--w-`, `uo+rw` gives `-rw--w-rw-`.
7. **B.** Starting from `-rwx-wx--x`, `o-rx` gives `-rwx-wx---`.
8. **C.** Starting from `-r-xr--r--`, `uo=x` gives `---xr----x`, then `a=rx` gives `-r-xr-xr-x`.
9. **D.** Starting from `-r--------`, `u+rwx` gives `-rwx------`, then `ug=x` gives `---x--x---`.
10. **A.** Starting from `-r-x------`, `g+r` gives `-r-xr-----`, then `uo+rw` gives `-rwxr--rw-`.
11. **A.** Starting from `-rwx-w---x`, `a-wx` gives `-r--------`, then `go+rwx` gives `-r--rwxrwx`.
12. **C.** Starting from `--wxr---w-`, `ug-x` gives `--w-r---w-`, then `a+r` gives `-rw-r--rw-`.
