# Apply chmod to a listing: set 07 answers

Kind `chmod-apply`, seed 7. Back to the [worksheet](set-07.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | `--w---xrwx` |
| 2 | B | `----r-----` |
| 3 | B | `--wx--x--x` |
| 4 | D | `-rwxr--r--` |
| 5 | D | `-rwx-w----` |
| 6 | C | `-r-xr-----` |
| 7 | C | `-rw--w--w-` |
| 8 | D | `--wx-wx-wx` |
| 9 | C | `-----wxr--` |
| 10 | C | `-r-xr-x---` |
| 11 | D | `-rw------x` |
| 12 | C | `----------` |

## Working

1. **C.** Starting from `--w-r-x---`, `go=x` gives `--w---x--x`, then `o+rwx` gives `--w---xrwx`.
2. **B.** Starting from `-r--r--r--`, `uo+x` gives `-r-xr--r-x`, then `uo-rx` gives `----r-----`.
3. **B.** Starting from `-rwx--x---`, `o=x` gives `-rwx--x--x`, then `uo-r` gives `--wx--x--x`.
4. **D.** Starting from `-rwxr-----`, `a+r` gives `-rwxr--r--`.
5. **D.** Starting from `-r--------`, `g+w` gives `-r---w----`, then `u+rwx` gives `-rwx-w----`.
6. **C.** Starting from `-r-xr-x--x`, `go-wx` gives `-r-xr-----`.
7. **C.** Starting from `-rw--w----`, `go+w` gives `-rw--w--w-`.
8. **D.** Starting from `-rwx--x---`, `a=wx` gives `--wx-wx-wx`.
9. **C.** Starting from `-r--r--r--`, `g=wx` gives `-r---wxr--`, then `u-r` gives `-----wxr--`.
10. **C.** Starting from `-r-x------`, `ug=rx` gives `-r-xr-x---`.
11. **D.** Starting from `-rw-r--r--`, `go=x` gives `-rw---x--x`, then `g-x` gives `-rw------x`.
12. **C.** Starting from `-r--------`, `a-rx` gives `----------`.
