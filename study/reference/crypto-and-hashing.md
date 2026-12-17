---
unit: 5
title: Cryptography and hashing quick reference
topics: ["4.2", "5.3", "5.4", "5.6"]
---

# Cryptography and hashing quick reference [coverage: LO-5.3.A, LO-5.3.B, LO-5.4.A, LO-5.4.B, LO-5.4.C, LO-5.6.D, LO-4.2.A, LO-4.2.B]

A one-page summary of the encryption and hashing ideas the course teaches, with every taught command taken apart argument by argument.

**Exam syntax, not deployment advice.** The commands below are printed the way the course prints them so you can read and write them on the exam. They are not a guide to protecting real data. In particular, typing a password on the command line (`-k password`, `-pass pass:...`) leaves it in shell history and lets other users of the machine see it in the process list. Every password and key in this file is a placeholder made up for practice. None of them is a real secret, and none should ever be reused for one.

## Symmetric and asymmetric encryption at a glance [coverage: EK-5.3.A.1, EK-5.3.A.2, EK-5.3.A.4, EK-5.3.A.5, EK-5.3.B.1, EK-5.3.B.2, EK-5.4.A.1, EK-5.4.C.1]

Encryption combines **plaintext** (readable data) with a **key** to produce **ciphertext**. Decryption uses the right key to turn the ciphertext back into the original plaintext. The algorithm defines both steps.

| | Symmetric | Asymmetric (public key) |
|---|---|---|
| Keys | One shared secret key | A related pair: a public key and a private key |
| Encrypt with | The shared key | The recipient's public key |
| Decrypt with | The same shared key | The recipient's private key |
| Key exchange problem | Both sides must already share the key secretly | None: the public key can be published, so strangers can communicate securely without first agreeing on a secret |
| Taught example | AES (Advanced Encryption Standard) | RSA; elliptic curve cryptography (ECC) is named only |
| Taught command | `openssl enc` | `openssl genrsa`, `openssl rsa`, `openssl pkeyutl` |
| Typical uses named in the course | Wi-Fi traffic, browser sessions, files stored on disk, inside processors | Digital signatures and digital certificates (named only) |
| Block or stream | AES is a **block cipher**: it always works on 128-bit (16-byte) blocks, whatever the key length | Not taught as block or stream |

A **block cipher** transforms fixed-size chunks of data into output blocks of the same size. A **stream cipher** processes data element by element (for example bit by bit) as it arrives.

## Which key does what [coverage: EK-5.4.A.2, EK-5.4.A.3, EK-5.4.A.4]

The recipient generates the key pair. The two keys are the same length and, in the course's model, mathematical inverses: what one key encrypts, only its partner decrypts. Every taught procedure encrypts with a public key and decrypts with the matching private key. Stay with that direction on the exam.

| Direction | Who encrypts | Key used to encrypt | Who decrypts | Key used to decrypt |
|---|---|---|---|---|
| Symmetric, A to B | A | Shared key | B | Same shared key |
| Symmetric, B to A | B | Shared key | A | Same shared key |
| Asymmetric, A to B | A | **B's public key** | B | **B's private key** |
| Asymmetric, B to A (the reply) | B | **A's public key** | A | **A's private key** |

Rules to remember:

- To send someone a secret, use **their** public key, never your own.
- A private key never leaves its owner. The public key may be given to anyone.
- If a private key is exposed, stolen, damaged or otherwise compromised, the owner throws the whole pair away and generates a new one. A new public key alone is not enough.
- A symmetric key is used in both directions, so anyone who learns it can read every message in both directions.

## Key length and keyspace [coverage: EK-5.3.A.3, EK-5.4.B.1, EK-5.4.B.2, EK-5.4.B.3, EK-5.4.B.4, EK-5.4.B.5, EK-5.3.B.2]

The **keyspace** is the number of possible keys for an algorithm at a given key length. A binary key of n bits has 2^n possible values. The course gives 2^(n-1), half the keyspace, as the average number of random guesses needed to find the key.

| Key length n (bits) | Keyspace 2^n | Average guesses 2^(n-1) |
|---|---|---|
| 1 | 2 | 1 |
| 4 | 16 | 8 |
| 8 | 256 | 128 |
| 16 | 65536 | 32768 |
| 20 | 1048576 | 524288 |

Each extra bit doubles both the keyspace and the average guessing effort. At real key lengths the numbers are written as powers: a 128-bit key has 2^128 possible keys and needs 2^127 guesses on average.

Rules for comparing lengths:

- **Within one algorithm, longer is stronger.** AES-256 is stronger than AES-128, and RSA-4096 is stronger than RSA-2048.
- **Across algorithms, bit counts do not compare.** You cannot conclude that RSA-2048 is stronger than AES-128 because 2048 is bigger than 128, or that it is weaker. The bit count measures strength only within one algorithm.
- **Longer keys cost time.** They increase security but need more computation to encrypt and decrypt.
- **Recommendations go up over time.** Faster, more efficient computers shorten guessing time, so recommended sizes for both symmetric and asymmetric keys rise periodically.
- **Key length is not block size.** AES always uses 128-bit blocks. The "128" in AES-128 is the key length.

| Comparison | Can you conclude which is stronger? |
|---|---|
| AES-256 versus AES-128 | Yes: AES-256, same algorithm and a longer key |
| RSA-4096 versus RSA-2048 | Yes: RSA-4096, same algorithm and a longer key |
| RSA-2048 versus AES-256 | No: different algorithms |
| AES-128 with a 128-bit block versus AES-256 with a 128-bit block | Yes: AES-256, because the block size is the same for both and only the key differs |

## Taught commands [coverage: LO-5.3.B, LO-5.4.C, LO-5.6.D]

Each command below is shown first exactly as the course prints it, then broken into its arguments. After that comes a `runnable` block: a version that the repository's checks actually execute, followed by its expected output. The runnable versions differ from the printed ones only where the check's safe command list requires it, and each difference is explained.

### How the runnable blocks set up a test file [coverage: EK-5.3.B.4]

The checks run each block in an empty temporary folder, and their safe command list cannot type text into a file. So each block starts with two setup lines that create a small, repeatable test file:

```text
touch empty
openssl enc -aes-128-cbc -e -a -nosalt -K 000102030405060708090a0b0c0d0e0f -iv 00000000000000000000000000000000 -in empty -out test
```

The first line creates an empty file. The second encrypts that empty file under a fixed, published demonstration key (`-K`) and starting value (`-iv`), with no salt (`-nosalt`), and writes the result as text (`-a`). Because every input is fixed, the output is the same 25 bytes every time: the line `lU9k8uTobp7ugtICFmhImQ==`. Treat these two lines as setup only. They are not taught commands, and the exam does not ask about `-K`, `-iv`, `-nosalt` or `-a`.

### AES: encrypt and decrypt a file [coverage: EK-5.3.B.3, EK-5.3.B.4]

As the course prints it (exam syntax):

```text
openssl enc -aes-128-cbc -e -in test -k password -out test.enc
openssl enc -aes-128-cbc -d -in test.enc -k password -out text
```

| Argument | Meaning |
|---|---|
| `openssl` | The command-line cryptography tool OpenSSL. AES Crypt and web tools can do the same job; only OpenSSL commands are taught. |
| `enc` | The OpenSSL subcommand for symmetric encryption and decryption. |
| `-aes-128-cbc` | The cipher: AES with a 128-bit key. The `cbc` suffix names a chaining mode, which the course does not explain; you only need to read it as "AES, 128-bit key". |
| `-e` | Encrypt. |
| `-d` | Decrypt. |
| `-in test` | Read the input from the file `test` (plaintext when encrypting, ciphertext when decrypting). |
| `-k password` | The password. OpenSSL derives the AES key from it, so decryption must use the same password. `password` is a placeholder. |
| `-out test.enc` | Write the encrypted result to the file `test.enc`. |
| `-out text` | Write the decrypted result to the file `text`. The course's decryption command uses the name `text`, not `test`, so the recovered file sits beside the original instead of replacing it. |

Runnable round trip: encrypt, decrypt, then confirm the recovered file `text` is identical to the original `test`.

```sh runnable
touch empty
openssl enc -aes-128-cbc -e -a -nosalt -K 000102030405060708090a0b0c0d0e0f -iv 00000000000000000000000000000000 -in empty -out test
cat test
openssl enc -aes-128-cbc -e -in test -pass pass:practice-only -out test.enc
openssl enc -aes-128-cbc -d -in test.enc -pass pass:practice-only -out text
cat text
sha256sum test text
```

```text expected-output
lU9k8uTobp7ugtICFmhImQ==
lU9k8uTobp7ugtICFmhImQ==
f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867  test
f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867  text
```

Differences from the printed form: `-pass pass:practice-only` replaces `-k password`. Both pass a password the same way; the checks accept only the `-pass` spelling. OpenSSL may also print a warning about how it turns the password into a key. That warning goes to the error stream and is not on the exam. The ciphertext in `test.enc` changes on every run, because OpenSSL adds random salt, so the block compares the plaintext and the recovered file instead of the ciphertext.

### RSA: generate a key pair, extract the public key, encrypt and decrypt [coverage: EK-5.4.C.2, EK-5.4.C.3, EK-5.4.A.4]

As the course prints it (exam syntax):

```text
openssl genrsa -out rsa.pem 2048
openssl rsa -pubout -in rsa.pem -outform PEM -out public.pem
openssl pkeyutl -encrypt -pubin -inkey public.pem -in test -out test.enc
openssl pkeyutl -decrypt -inkey rsa.pem -in test.enc -out test
```

| Command | Argument | Meaning |
|---|---|---|
| `openssl genrsa` | `genrsa` | Generate an RSA key pair. |
| | `-out rsa.pem` | Write the pair to `rsa.pem`. This file holds the **private** key, so it must be protected. |
| | `2048` | Key length in bits. |
| `openssl rsa` | `rsa` | Read or convert an RSA key. |
| | `-pubout` | Output only the public part of the key. |
| | `-in rsa.pem` | Read the key pair generated above. |
| | `-outform PEM` | Write the output in PEM format: Base64 text between `BEGIN` and `END` lines. PEM is also OpenSSL's default. |
| | `-out public.pem` | Write the public key to `public.pem`. This is the file you share. |
| `openssl pkeyutl` (encrypt) | `pkeyutl` | Use a public or private key on data. |
| | `-encrypt` | Encrypt. |
| | `-pubin` | The key file given to `-inkey` holds a public key. |
| | `-inkey public.pem` | Encrypt with the recipient's **public** key. |
| | `-in test` | Read the plaintext from `test`. |
| | `-out test.enc` | Write the ciphertext to `test.enc`. |
| `openssl pkeyutl` (decrypt) | `-decrypt` | Decrypt. |
| | `-inkey rsa.pem` | Decrypt with the **private** key (no `-pubin`, because this file is the private key). |
| | `-in test.enc` | Read the ciphertext. |
| | `-out test` | Write the recovered plaintext to `test`, replacing the original file of the same name. |

Runnable round trip: generate, extract, encrypt, decrypt, then compare the original with the recovered file.

```sh runnable
touch empty
openssl enc -aes-128-cbc -e -a -nosalt -K 000102030405060708090a0b0c0d0e0f -iv 00000000000000000000000000000000 -in empty -out test
openssl genrsa -out rsa.pem 2048
openssl rsa -pubout -in rsa.pem -out public.pem
openssl pkeyutl -encrypt -pubin -inkey public.pem -in test -out test.enc
openssl pkeyutl -decrypt -inkey rsa.pem -in test.enc -out text
stat -c %s test.enc
cat text
sha256sum test text
```

```text expected-output
256
lU9k8uTobp7ugtICFmhImQ==
f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867  test
f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867  text
```

Differences from the printed form: `-outform PEM` is left out because PEM is the default output and the checks do not accept that option. The decrypted output goes to `text` instead of back over `test`, so the two files can be compared. The ciphertext is 256 bytes, which is 2048 bits, the length of the key. The key pair is new on every run, so the block never prints a key.

### Hash a file on each of three shells [coverage: EK-5.6.D.1, EK-5.6.D.2]

| Shell | Command (exam syntax) | Arguments |
|---|---|---|
| Bash | `sha256sum testfile` | `sha256sum` computes a SHA-256 digest; `testfile` is the file to hash. |
| Zsh | `shasum -a 256 testfile` | `shasum` computes SHA-family digests; `-a 256` picks the SHA-256 algorithm; `testfile` is the file. |
| PowerShell | `Get-FileHash testfile -Algorithm SHA256` | `Get-FileHash` computes a file digest; `testfile` is the file; `-Algorithm SHA256` picks SHA-256. |

All three print the same 64 hexadecimal digits for the same file, because the file content and the algorithm are the same. PowerShell prints the digits in capitals, and hexadecimal is not case sensitive. A website or a dedicated program can compute the same digest.

Bash, runnable:

```sh runnable
touch empty
openssl enc -aes-128-cbc -e -a -nosalt -K 000102030405060708090a0b0c0d0e0f -iv 00000000000000000000000000000000 -in empty -out testfile
sha256sum testfile
```

```text expected-output
f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867  testfile
```

The other two shells are not available on every machine, so the checks do not run them. Their expected output for the same `testfile` is shown below; it is not executed.

Zsh:

```text
shasum -a 256 testfile
```

```text
f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867  testfile
```

PowerShell (the full path depends on where the file is saved, and column widths vary with the window):

```text
Get-FileHash testfile -Algorithm SHA256
```

```text
Algorithm       Hash                                                                   Path
---------       ----                                                                   ----
SHA256          F4AE84CD28DC4CD787D782195F4CE745C24EB333BAF4E022315AFFBACE92D867       C:\lab\testfile
```

## Hash properties [coverage: EK-4.2.A.1, EK-4.2.A.2, EK-4.2.A.3, EK-4.2.A.4]

A cryptographic hash function (message digest function) feeds data of any size through fixed steps and produces a binary string of constant length, called the hash, checksum or message digest. Named examples: MD5, SHA-1, SHA-256, SHA-512, NTHash and RIPEMD-160.

| Property | What it means | Why it matters |
|---|---|---|
| Repeatable | The same input with the same algorithm always gives the same digest | A stored digest can be recomputed and compared later |
| Fixed length | Every digest from one algorithm has the same length, whatever the input size (SHA-256 is always 256 bits, 64 hex digits) | A huge file and a one-letter file give digests of equal size |
| Collisions must exist | An n-bit digest has only 2^n values, but inputs are unlimited, so some different inputs share a digest | "Collision resistant" means hard to find, not impossible |
| Collision resistant | Finding two inputs with the same digest is impractical | Otherwise an adversary could swap in different content with a matching digest |
| Pre-image resistant | Working back from a digest to an input is impractical | Stored password digests do not directly reveal the passwords |
| One-way, not encryption | There is no key and no "decrypt" step | You cannot recover a file from its digest; you can only compare digests |

MD5 and SHA-1 are deprecated for secure use because efficient ways to cause collisions are known. SHA-256 and SHA-512 are not deprecated.

## What a matching digest shows, and what it does not [coverage: EK-5.6.A.3, EK-5.6.D.1, EK-5.6.D.3, EK-5.6.C.2, EK-5.6.C.3]

A **baseline** digest is recorded while the file is known to be good. Later the digest is computed again with the same algorithm and compared.

| Result | What it shows | What it does not show |
|---|---|---|
| Digests match | The file content is the same as it was at the baseline | That nobody **read or copied** the file (disclosure leaves the content unchanged); that the file is safe or benign (it shows only that it is unchanged); that the baseline itself was taken from a clean file; that the name, permissions or timestamps are unchanged, since only content is hashed; that the content never changed and was then put back between the two measurements |
| Digests differ | The content changed at some point between the two measurements, which may be evidence of malicious activity | Who changed it, when, how, or whether the change was malicious (an approved edit also changes the digest); what changed, or how much (a one-character edit changes the digest as completely as a rewrite) |
| Different algorithms | Nothing: a SHA-256 digest cannot be compared with an MD5 or SHA-512 digest of the same file | Anything about the file |

A digest check finds a change only when someone looks, so it is retrospective: it reveals evidence after the event, not while the attack is happening.

Runnable: a baseline, then a change to the file's timestamp and permissions only, then a change to its content.

```sh runnable
touch empty
openssl enc -aes-128-cbc -e -a -nosalt -K 000102030405060708090a0b0c0d0e0f -iv 00000000000000000000000000000000 -in empty -out testfile
sha256sum testfile
touch testfile
chmod 600 testfile
sha256sum testfile
openssl enc -aes-128-cbc -e -a -nosalt -K 000102030405060708090a0b0c0d0e0f -iv 00000000000000000000000000000001 -in empty -out testfile
sha256sum testfile
```

```text expected-output
f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867  testfile
f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867  testfile
924066d62f3a26724f315b2130b8b1eaace9492e2ee455346a46e290559cb1c6  testfile
```

The first two digests match even though the timestamp and permissions changed. The third differs because the content changed.

## Salting stored passwords [coverage: EK-4.2.A.5, EK-4.2.A.6, EK-4.2.B.7, EK-4.4.D.1]

Systems store a digest of each password instead of the password itself. At sign-in the system hashes the password typed and accepts it if the result matches the stored digest. A stolen database then does not directly reveal anyone's password.

A **salt** is a set of random bits generated separately for each account and combined with the password before hashing. The salt is stored with the digest.

| | Without salt | With a per-account salt |
|---|---|---|
| Two accounts with the same password | Same stored digest, so cracking one cracks both and the match is visible | Different stored digests, because the salts differ |
| Precomputed tables of password and digest pairs (rainbow tables) | Can match a stolen digest quickly | A table would have to be rebuilt for every salt value, so precomputation stops paying off |
| Sign-in check | Hash the typed password and compare | Add that account's stored salt, hash, and compare |

Salt does not make a weak password strong, and it does not stop online guessing at the login screen. If a database of password digests is stolen, every password in it must be treated as exposed and every affected account needs a reset, salted or not.

## The password-attack family [coverage: EK-4.2.B.1, EK-4.2.B.2, EK-4.2.B.3, EK-4.2.B.4, EK-4.2.B.5, EK-4.2.B.6, EK-4.2.B.7, EK-4.4.D.5]

An **online** attack makes guesses against a live login service. An **offline** attack works on a copy of stolen password digests, comparing candidate digests with them on the attacker's own computer. An offline attack makes no login attempts, so the service has nothing to rate-limit or log.

| Attack | Online or offline | What is tried | What the adversary needs | Visible in authentication logs? | Main safeguards |
|---|---|---|---|---|---|
| Repeated guessing at one account | Online | Many passwords against one account | The login service | Yes: many failures for one account | Lockout or rate limits, MFA |
| Password spraying | Online (implied by the course) | One common password against many accounts | A list of account names | Yes: one attempt each on many accounts within seconds, often from one address | Ban common passwords, MFA |
| Credential stuffing | Online (implied by the course) | Stolen username and password pairs, or factory default credentials on devices | Leaked credentials or a device's default login | Yes: a burst of attempts, often from one address | No password reuse, change defaults, MFA |
| Dictionary attack | Offline | Candidate digests from a word list | Stolen digests | No | Long, uncommon passwords; password policy that bars dictionary words |
| Brute force | Offline | Every possible candidate | Stolen digests, a lot of computing time | No | Length and complexity grow the candidate space |
| Rainbow table | Offline (implied by the course) | Lookup in a precomputed index of password and digest pairs | Stolen **unsalted** digests | No | Per-account salt |

Things to keep straight:

- The course explicitly files dictionary and brute-force attacks as offline. It never labels spraying or stuffing as online in so many words, but treats both as visible in authentication logs, which only an online attack can be.
- The course's credential stuffing includes default credentials, such as preset administrative logins on switches, routers and IoT devices, as well as stolen ones. Follow that filing on the exam.
- Reusing a password, or a slight variation of it, on several services spreads the damage when one service is breached. An adversary targeting one person often starts with that person's leaked credentials.
- Without MFA or another safeguard, one stolen password gives the adversary every permission the real user has.
