# Keyspace comparisons: set 02 answers

Kind `keyspace`, seed 2. Back to the [worksheet](set-02.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | 2^15 (32,768) |
| 2 | B | 2^7 (128) |
| 3 | C | 2^64 |
| 4 | B | 3 |
| 5 | A | 2^10 (1,024) |
| 6 | B | 512 |
| 7 | B | 2^5 (32) |
| 8 | A | 2^19 (524,288) |
| 9 | A | 2,048 |
| 10 | B | 2 |
| 11 | B | 2^64 |
| 12 | C | 2^9 (512) |

## Working

1. **C.** The keyspace is 2^16; on average half of it, 2^15, is checked.
2. **B.** 2^29 / 2^22 = 2^7: each of the 7 extra bits doubles the count.
3. **C.** 2^192 / 2^128 = 2^64: each of the 64 extra bits doubles the count.
4. **B.** 8 = 2^3, and each added bit doubles the keyspace.
5. **A.** 2^31 / 2^21 = 2^10: each of the 10 extra bits doubles the count.
6. **B.** Each of the 9 bits has two values, so there are 2^9 = 512 keys.
7. **B.** 2^26 / 2^21 = 2^5: each of the 5 extra bits doubles the count.
8. **A.** The keyspace is 2^20; on average half of it, 2^19, is checked.
9. **A.** Each of the 11 bits has two values, so there are 2^11 = 2,048 keys.
10. **B.** 4 = 2^2, and each added bit doubles the keyspace.
11. **B.** 2^256 / 2^192 = 2^64: each of the 64 extra bits doubles the count.
12. **C.** 2^27 / 2^18 = 2^9: each of the 9 extra bits doubles the count.
