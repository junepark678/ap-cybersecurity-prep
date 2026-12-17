# Keyspace comparisons: set 06 answers

Kind `keyspace`, seed 6. Back to the [worksheet](set-06.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | 3 |
| 2 | C | 4 |
| 3 | B | 2^64 |
| 4 | C | 2^5 (32) |
| 5 | C | 16,384 |
| 6 | B | 2^64 |
| 7 | A | 2^4 (16) |
| 8 | B | 2^7 (128) |
| 9 | D | 2^5 (32) |
| 10 | C | 2^1 (2) |
| 11 | B | 2^1 (2) |
| 12 | A | 8 |

## Working

1. **A.** 8 = 2^3, and each added bit doubles the keyspace.
2. **C.** 16 = 2^4, and each added bit doubles the keyspace.
3. **B.** 2^192 / 2^128 = 2^64: each of the 64 extra bits doubles the count.
4. **C.** 2^13 / 2^8 = 2^5: each of the 5 extra bits doubles the count.
5. **C.** Each of the 14 bits has two values, so there are 2^14 = 16,384 keys.
6. **B.** 2^256 / 2^192 = 2^64: each of the 64 extra bits doubles the count.
7. **A.** 2^14 / 2^10 = 2^4: each of the 4 extra bits doubles the count.
8. **B.** The keyspace is 2^8; on average half of it, 2^7, is checked.
9. **D.** 2^10 / 2^5 = 2^5: each of the 5 extra bits doubles the count.
10. **C.** 2^8 / 2^7 = 2^1: each of the 1 extra bits doubles the count.
11. **B.** 2^13 / 2^12 = 2^1: each of the 1 extra bits doubles the count.
12. **A.** 256 = 2^8, and each added bit doubles the keyspace.
