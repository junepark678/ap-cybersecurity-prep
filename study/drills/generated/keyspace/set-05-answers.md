# Keyspace comparisons: set 05 answers

Kind `keyspace`, seed 5. Back to the [worksheet](set-05.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | B | 2^5 (32) |
| 2 | A | 16,777,216 |
| 3 | B | 512 |
| 4 | D | 2^19 (524,288) |
| 5 | A | 2^8 (256) |
| 6 | D | 3 |
| 7 | A | 9 |
| 8 | B | 2^128 |
| 9 | B | 2^64 |
| 10 | D | 2^4 (16) |
| 11 | D | 2^8 (256) |
| 12 | D | 2^3 (8) |

## Working

1. **B.** 2^20 / 2^15 = 2^5: each of the 5 extra bits doubles the count.
2. **A.** Each of the 24 bits has two values, so there are 2^24 = 16,777,216 keys.
3. **B.** Each of the 9 bits has two values, so there are 2^9 = 512 keys.
4. **D.** The keyspace is 2^20; on average half of it, 2^19, is checked.
5. **A.** 2^21 / 2^13 = 2^8: each of the 8 extra bits doubles the count.
6. **D.** 8 = 2^3, and each added bit doubles the keyspace.
7. **A.** 512 = 2^9, and each added bit doubles the keyspace.
8. **B.** 2^256 / 2^128 = 2^128: each of the 128 extra bits doubles the count.
9. **B.** 2^192 / 2^128 = 2^64: each of the 64 extra bits doubles the count.
10. **D.** The keyspace is 2^5; on average half of it, 2^4, is checked.
11. **D.** 2^32 / 2^24 = 2^8: each of the 8 extra bits doubles the count.
12. **D.** 2^25 / 2^22 = 2^3: each of the 3 extra bits doubles the count.
