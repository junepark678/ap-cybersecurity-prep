# Which key at each step: set 04 answers

Kind `key-step`, seed 4. Back to the [worksheet](set-04.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | C | Mira's public key |
| 2 | C | The shared secret key |
| 3 | D | Mira's private key |
| 4 | A | The library's private key |
| 5 | B | Mira's private key |
| 6 | D | The library's private key |
| 7 | B | The shared secret key |
| 8 | A | The shared secret key |
| 9 | C | Mira's public key |
| 10 | A | The library's public key |
| 11 | A | Mira's private key |
| 12 | A | The library's public key |

## Working

1. **C.** In step 1 the sender encrypts for Mira, so it uses the recipient's public key: Mira's public key.
2. **C.** Symmetric encryption uses the one shared secret key for every step.
3. **D.** In step 4 the recipient, Mira, decrypts, so the step uses the recipient's own private key: Mira's private key.
4. **A.** In step 2 the recipient, the library, decrypts, so the step uses the recipient's own private key: the library's private key.
5. **B.** In step 4 the recipient, Mira, decrypts, so the step uses the recipient's own private key: Mira's private key.
6. **D.** In step 6 the recipient, the library, decrypts, so the step uses the recipient's own private key: the library's private key.
7. **B.** Symmetric encryption uses the one shared secret key for every step.
8. **A.** Symmetric encryption uses the one shared secret key for every step.
9. **C.** In step 3 the sender encrypts for Mira, so it uses the recipient's public key: Mira's public key.
10. **A.** In step 3 the sender encrypts for the library, so it uses the recipient's public key: the library's public key.
11. **A.** In step 2 the recipient, Mira, decrypts, so the step uses the recipient's own private key: Mira's private key.
12. **A.** In step 5 the sender encrypts for the library, so it uses the recipient's public key: the library's public key.
