# Keyspace comparisons: set 10 answers

Kind `keyspace`, seed 10. Back to the [worksheet](set-10.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | 64 |
| 2 | B | 2^64 |
| 3 | C | 512 |
| 4 | A | 2^8 (256) |
| 5 | A | 2^128 |
| 6 | B | 2^5 (32) |
| 7 | C | 2,048 |
| 8 | C | 2^9 (512) |
| 9 | C | 2^8 (256) |
| 10 | B | 512 |
| 11 | D | 2^1 (2) |
| 12 | B | 4 |

## Working

1. **A.** Each of the 6 bits has two values, so there are 2^6 = 64 keys.
2. **B.** 2^192 / 2^128 = 2^64: each of the 64 extra bits doubles the count.
3. **C.** Each of the 9 bits has two values, so there are 2^9 = 512 keys.
4. **A.** 2^18 / 2^10 = 2^8: each of the 8 extra bits doubles the count.
5. **A.** 2^256 / 2^128 = 2^128: each of the 128 extra bits doubles the count.
6. **B.** The keyspace is 2^6; on average half of it, 2^5, is checked.
7. **C.** Each of the 11 bits has two values, so there are 2^11 = 2,048 keys.
8. **C.** The keyspace is 2^10; on average half of it, 2^9, is checked.
9. **C.** 2^26 / 2^18 = 2^8: each of the 8 extra bits doubles the count.
10. **B.** Each of the 9 bits has two values, so there are 2^9 = 512 keys.
11. **D.** 2^15 / 2^14 = 2^1: each of the 1 extra bits doubles the count.
12. **B.** 16 = 2^4, and each added bit doubles the keyspace.
