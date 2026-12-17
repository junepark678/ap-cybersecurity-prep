# Keyspace comparisons: set 04 answers

Kind `keyspace`, seed 4. Back to the [worksheet](set-04.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | B | 2 |
| 2 | C | 262,144 |
| 3 | C | 256 |
| 4 | C | 16 |
| 5 | A | 2 |
| 6 | C | 2^22 |
| 7 | B | 32,768 |
| 8 | C | 2^8 (256) |
| 9 | B | 4,194,304 |
| 10 | B | 5 |
| 11 | C | 2^10 (1,024) |
| 12 | B | 2^13 (8,192) |

## Working

1. **B.** 4 = 2^2, and each added bit doubles the keyspace.
2. **C.** Each of the 18 bits has two values, so there are 2^18 = 262,144 keys.
3. **C.** Each of the 8 bits has two values, so there are 2^8 = 256 keys.
4. **C.** Each of the 4 bits has two values, so there are 2^4 = 16 keys.
5. **A.** 4 = 2^2, and each added bit doubles the keyspace.
6. **C.** The keyspace is 2^23; on average half of it, 2^22, is checked.
7. **B.** Each of the 15 bits has two values, so there are 2^15 = 32,768 keys.
8. **C.** The keyspace is 2^9; on average half of it, 2^8, is checked.
9. **B.** Each of the 22 bits has two values, so there are 2^22 = 4,194,304 keys.
10. **B.** 32 = 2^5, and each added bit doubles the keyspace.
11. **C.** 2^29 / 2^19 = 2^10: each of the 10 extra bits doubles the count.
12. **B.** The keyspace is 2^14; on average half of it, 2^13, is checked.
