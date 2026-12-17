# Keyspace comparisons: set 03 answers

Kind `keyspace`, seed 3. Back to the [worksheet](set-03.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | D | 6 |
| 2 | C | 1,048,576 |
| 3 | C | 2^8 (256) |
| 4 | B | 2^128 |
| 5 | D | 2^10 (1,024) |
| 6 | D | 2^11 (2,048) |
| 7 | B | 2^2 (4) |
| 8 | C | 6 |
| 9 | B | 2^11 (2,048) |
| 10 | B | 2^19 (524,288) |
| 11 | D | 2^7 (128) |
| 12 | C | 2^9 (512) |

## Working

1. **D.** 64 = 2^6, and each added bit doubles the keyspace.
2. **C.** Each of the 20 bits has two values, so there are 2^20 = 1,048,576 keys.
3. **C.** 2^16 / 2^8 = 2^8: each of the 8 extra bits doubles the count.
4. **B.** 2^256 / 2^128 = 2^128: each of the 128 extra bits doubles the count.
5. **D.** 2^25 / 2^15 = 2^10: each of the 10 extra bits doubles the count.
6. **D.** 2^23 / 2^12 = 2^11: each of the 11 extra bits doubles the count.
7. **B.** 2^26 / 2^24 = 2^2: each of the 2 extra bits doubles the count.
8. **C.** 64 = 2^6, and each added bit doubles the keyspace.
9. **B.** 2^20 / 2^9 = 2^11: each of the 11 extra bits doubles the count.
10. **B.** The keyspace is 2^20; on average half of it, 2^19, is checked.
11. **D.** 2^23 / 2^16 = 2^7: each of the 7 extra bits doubles the count.
12. **C.** 2^23 / 2^14 = 2^9: each of the 9 extra bits doubles the count.
