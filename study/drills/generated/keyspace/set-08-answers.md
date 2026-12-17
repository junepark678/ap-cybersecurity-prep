# Keyspace comparisons: set 08 answers

Kind `keyspace`, seed 8. Back to the [worksheet](set-08.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | B | 2^128 |
| 2 | C | 2^64 |
| 3 | A | 16,384 |
| 4 | C | 2^6 (64) |
| 5 | A | 256 |
| 6 | A | 128 |
| 7 | A | 2 |
| 8 | B | 2^12 (4,096) |
| 9 | C | 10 |
| 10 | B | 2^11 (2,048) |
| 11 | B | 16,777,216 |
| 12 | B | 2^10 (1,024) |

## Working

1. **B.** 2^256 / 2^128 = 2^128: each of the 128 extra bits doubles the count.
2. **C.** 2^192 / 2^128 = 2^64: each of the 64 extra bits doubles the count.
3. **A.** Each of the 14 bits has two values, so there are 2^14 = 16,384 keys.
4. **C.** 2^30 / 2^24 = 2^6: each of the 6 extra bits doubles the count.
5. **A.** Each of the 8 bits has two values, so there are 2^8 = 256 keys.
6. **A.** Each of the 7 bits has two values, so there are 2^7 = 128 keys.
7. **A.** 4 = 2^2, and each added bit doubles the keyspace.
8. **B.** 2^33 / 2^21 = 2^12: each of the 12 extra bits doubles the count.
9. **C.** 1,024 = 2^10, and each added bit doubles the keyspace.
10. **B.** The keyspace is 2^12; on average half of it, 2^11, is checked.
11. **B.** Each of the 24 bits has two values, so there are 2^24 = 16,777,216 keys.
12. **B.** 2^20 / 2^10 = 2^10: each of the 10 extra bits doubles the count.
