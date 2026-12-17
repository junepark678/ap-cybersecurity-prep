# Which key at each step: set 06 answers

Kind `key-step`, seed 6. Back to the [worksheet](set-06.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | The shared secret key |
| 2 | C | Mira's public key |
| 3 | D | Mira's public key |
| 4 | B | Mira's private key |
| 5 | A | The library's public key |
| 6 | A | The library's private key |
| 7 | C | The shared secret key |
| 8 | A | Mira's private key |
| 9 | C | Mira's private key |
| 10 | B | Mira's private key |
| 11 | A | The library's public key |
| 12 | D | The library's private key |

## Working

1. **C.** Symmetric encryption uses the one shared secret key for every step.
2. **C.** In step 5 the sender encrypts for Mira, so it uses the recipient's public key: Mira's public key.
3. **D.** In step 1 the sender encrypts for Mira, so it uses the recipient's public key: Mira's public key.
4. **B.** In step 4 the recipient, Mira, decrypts, so the step uses the recipient's own private key: Mira's private key.
5. **A.** In step 3 the sender encrypts for the library, so it uses the recipient's public key: the library's public key.
6. **A.** In step 2 the recipient, the library, decrypts, so the step uses the recipient's own private key: the library's private key.
7. **C.** Symmetric encryption uses the one shared secret key for every step.
8. **A.** In step 2 the recipient, Mira, decrypts, so the step uses the recipient's own private key: Mira's private key.
9. **C.** In step 4 the recipient, Mira, decrypts, so the step uses the recipient's own private key: Mira's private key.
10. **B.** In step 2 the recipient, Mira, decrypts, so the step uses the recipient's own private key: Mira's private key.
11. **A.** In step 1 the sender encrypts for the library, so it uses the recipient's public key: the library's public key.
12. **D.** In step 2 the recipient, the library, decrypts, so the step uses the recipient's own private key: the library's private key.
