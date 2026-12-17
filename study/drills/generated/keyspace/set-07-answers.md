# Keyspace comparisons: set 07 answers

Kind `keyspace`, seed 7. Back to the [worksheet](set-07.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | B | 2^64 |
| 2 | B | 64 |
| 3 | C | 2^7 (128) |
| 4 | B | 9 |
| 5 | B | 64 |
| 6 | B | 262,144 |
| 7 | A | 2^20 (1,048,576) |
| 8 | B | 131,072 |
| 9 | B | 1,048,576 |
| 10 | A | 2^7 (128) |
| 11 | D | 2^4 (16) |
| 12 | C | 2^7 (128) |

## Working

1. **B.** 2^256 / 2^192 = 2^64: each of the 64 extra bits doubles the count.
2. **B.** Each of the 6 bits has two values, so there are 2^6 = 64 keys.
3. **C.** The keyspace is 2^8; on average half of it, 2^7, is checked.
4. **B.** 512 = 2^9, and each added bit doubles the keyspace.
5. **B.** Each of the 6 bits has two values, so there are 2^6 = 64 keys.
6. **B.** Each of the 18 bits has two values, so there are 2^18 = 262,144 keys.
7. **A.** The keyspace is 2^21; on average half of it, 2^20, is checked.
8. **B.** Each of the 17 bits has two values, so there are 2^17 = 131,072 keys.
9. **B.** Each of the 20 bits has two values, so there are 2^20 = 1,048,576 keys.
10. **A.** The keyspace is 2^8; on average half of it, 2^7, is checked.
11. **D.** 2^27 / 2^23 = 2^4: each of the 4 extra bits doubles the count.
12. **C.** The keyspace is 2^8; on average half of it, 2^7, is checked.
