# Which key at each step: set 03 answers

Kind `key-step`, seed 3. Back to the [worksheet](set-03.md).

Every answer below was computed from the printed problem by the repository's checking helpers, which also confirmed that no other option is correct.

| Problem | Option | Answer |
| --- | --- | --- |
| 1 | D | Mira's public key |
| 2 | A | The shared secret key |
| 3 | A | Mira's private key |
| 4 | A | The library's public key |
| 5 | D | The shared secret key |
| 6 | A | The shared secret key |
| 7 | C | The library's private key |
| 8 | D | The library's public key |
| 9 | A | The library's private key |
| 10 | D | The library's public key |
| 11 | C | The library's private key |
| 12 | A | Mira's private key |

## Working

1. **D.** In step 1 the sender encrypts for Mira, so it uses the recipient's public key: Mira's public key.
2. **A.** Symmetric encryption uses the one shared secret key for every step.
3. **A.** In step 2 the recipient, Mira, decrypts, so the step uses the recipient's own private key: Mira's private key.
4. **A.** In step 3 the sender encrypts for the library, so it uses the recipient's public key: the library's public key.
5. **D.** Symmetric encryption uses the one shared secret key for every step.
6. **A.** Symmetric encryption uses the one shared secret key for every step.
7. **C.** In step 4 the recipient, the library, decrypts, so the step uses the recipient's own private key: the library's private key.
8. **D.** In step 1 the sender encrypts for the library, so it uses the recipient's public key: the library's public key.
9. **A.** In step 2 the recipient, the library, decrypts, so the step uses the recipient's own private key: the library's private key.
10. **D.** In step 5 the sender encrypts for the library, so it uses the recipient's public key: the library's public key.
11. **C.** In step 4 the recipient, the library, decrypts, so the step uses the recipient's own private key: the library's private key.
12. **A.** In step 4 the recipient, Mira, decrypts, so the step uses the recipient's own private key: Mira's private key.
