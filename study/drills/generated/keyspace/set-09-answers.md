# Keyspace comparisons: set 09 answers

Kind `keyspace`, seed 9. Back to the [worksheet](set-09.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | D | 2^12 (4,096) |
| 2 | B | 7 |
| 3 | B | 4,096 |
| 4 | C | 2^8 (256) |
| 5 | B | 512 |
| 6 | A | 2^8 (256) |
| 7 | A | 2,097,152 |
| 8 | C | 2^18 (262,144) |
| 9 | B | 9 |
| 10 | A | 2^17 (131,072) |
| 11 | D | 16 |
| 12 | A | 512 |

## Working

1. **D.** 2^17 / 2^5 = 2^12: each of the 12 extra bits doubles the count.
2. **B.** 128 = 2^7, and each added bit doubles the keyspace.
3. **B.** Each of the 12 bits has two values, so there are 2^12 = 4,096 keys.
4. **C.** The keyspace is 2^9; on average half of it, 2^8, is checked.
5. **B.** Each of the 9 bits has two values, so there are 2^9 = 512 keys.
6. **A.** 2^28 / 2^20 = 2^8: each of the 8 extra bits doubles the count.
7. **A.** Each of the 21 bits has two values, so there are 2^21 = 2,097,152 keys.
8. **C.** The keyspace is 2^19; on average half of it, 2^18, is checked.
9. **B.** 512 = 2^9, and each added bit doubles the keyspace.
10. **A.** The keyspace is 2^18; on average half of it, 2^17, is checked.
11. **D.** Each of the 4 bits has two values, so there are 2^4 = 16 keys.
12. **A.** Each of the 9 bits has two values, so there are 2^9 = 512 keys.
