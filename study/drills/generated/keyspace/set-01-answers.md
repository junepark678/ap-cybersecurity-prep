# Keyspace comparisons: set 01 answers

Kind `keyspace`, seed 1. Back to the [worksheet](set-01.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | 2 |
| 2 | C | 2^9 (512) |
| 3 | B | 2^128 |
| 4 | B | 2^2 (4) |
| 5 | A | 2^64 |
| 6 | A | 2^11 (2,048) |
| 7 | A | 2^64 |
| 8 | C | 2^3 (8) |
| 9 | B | 8,388,608 |
| 10 | B | 2^10 (1,024) |
| 11 | A | 1,024 |
| 12 | C | 2^4 (16) |

## Working

1. **A.** 4 = 2^2, and each added bit doubles the keyspace.
2. **C.** 2^20 / 2^11 = 2^9: each of the 9 extra bits doubles the count.
3. **B.** 2^256 / 2^128 = 2^128: each of the 128 extra bits doubles the count.
4. **B.** 2^24 / 2^22 = 2^2: each of the 2 extra bits doubles the count.
5. **A.** 2^256 / 2^192 = 2^64: each of the 64 extra bits doubles the count.
6. **A.** The keyspace is 2^12; on average half of it, 2^11, is checked.
7. **A.** 2^192 / 2^128 = 2^64: each of the 64 extra bits doubles the count.
8. **C.** 2^25 / 2^22 = 2^3: each of the 3 extra bits doubles the count.
9. **B.** Each of the 23 bits has two values, so there are 2^23 = 8,388,608 keys.
10. **B.** 2^15 / 2^5 = 2^10: each of the 10 extra bits doubles the count.
11. **A.** Each of the 10 bits has two values, so there are 2^10 = 1,024 keys.
12. **C.** 2^17 / 2^13 = 2^4: each of the 4 extra bits doubles the count.
