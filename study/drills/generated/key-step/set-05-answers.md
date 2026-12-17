# Which key at each step: set 05 answers

Kind `key-step`, seed 5. Back to the [worksheet](set-05.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | A | The shared secret key |
| 2 | C | The library's public key |
| 3 | B | Mira's private key |
| 4 | D | Mira's private key |
| 5 | C | Mira's private key |
| 6 | D | Mira's public key |
| 7 | A | Mira's private key |
| 8 | A | Mira's public key |
| 9 | A | Mira's private key |
| 10 | A | The library's public key |
| 11 | A | Mira's public key |
| 12 | B | The shared secret key |

## Working

1. **A.** Symmetric encryption uses the one shared secret key for every step.
2. **C.** In step 1 the sender encrypts for the library, so it uses the recipient's public key: the library's public key.
3. **B.** In step 4 the recipient, Mira, decrypts, so the step uses the recipient's own private key: Mira's private key.
4. **D.** In step 2 the recipient, Mira, decrypts, so the step uses the recipient's own private key: Mira's private key.
5. **C.** In step 6 the recipient, Mira, decrypts, so the step uses the recipient's own private key: Mira's private key.
6. **D.** In step 3 the sender encrypts for Mira, so it uses the recipient's public key: Mira's public key.
7. **A.** In step 2 the recipient, Mira, decrypts, so the step uses the recipient's own private key: Mira's private key.
8. **A.** In step 1 the sender encrypts for Mira, so it uses the recipient's public key: Mira's public key.
9. **A.** In step 2 the recipient, Mira, decrypts, so the step uses the recipient's own private key: Mira's private key.
10. **A.** In step 3 the sender encrypts for the library, so it uses the recipient's public key: the library's public key.
11. **A.** In step 3 the sender encrypts for Mira, so it uses the recipient's public key: Mira's public key.
12. **B.** Symmetric encryption uses the one shared secret key for every step.
