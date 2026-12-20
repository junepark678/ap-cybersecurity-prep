---
unit: "4-5"
title: Cryptography and hashing quick reference
topics: ["4.2", "4.4", "5.2", "5.3", "5.4", "5.6"]
---

# Cryptography and hashing quick reference [coverage: LO-5.3.A, LO-5.3.B, LO-5.4.A, LO-5.4.B, LO-5.4.C, LO-5.6.D, LO-4.2.A, LO-4.2.B]

- **Need the contents back?** Encrypt the data and protect the decryption key.
- **Checking for changes?** Compare a fresh digest with a trusted baseline.
- **Checking a password?** Use the account's salt and compare the resulting digest.

**Exam syntax, not deployment advice.** Use a separate empty temporary directory for each runnable example and discard it afterward. Command history and process listings can expose passwords. All credentials here are disposable examples. Keep real secrets off command lines.

## Symmetric and asymmetric encryption at a glance [coverage: EK-5.3.A.1, EK-5.3.A.2, EK-5.3.A.4, EK-5.3.A.5, EK-5.3.B.1, EK-5.3.B.2, EK-5.4.A.1, EK-5.4.C.1]

Encryption combines **plaintext** (readable data) with a **key** to produce **ciphertext**. Decryption uses the right key to turn the ciphertext back into the original plaintext. The algorithm defines both steps.

| | Symmetric | Asymmetric (public key) |
|---|---|---|
| Keys | One shared secret key | A related pair of public and private keys |
| Encrypt with | The shared key | The recipient's public key |
| Decrypt with | The same shared key | The recipient's private key |
| Key exchange problem | Both sides must already share the key secretly | No shared secret needed in advance. Verify that the public key really belongs to the recipient |
| Taught example | AES (Advanced Encryption Standard) | RSA and elliptic curve cryptography (ECC) |
| Taught command | `openssl enc` | `openssl genrsa`, `openssl rsa`, `openssl pkeyutl` |
| Typical uses named in the course | Wi-Fi traffic, browser sessions, files stored on disk, inside processors | Digital signatures and certificates |
| Block or stream | AES is a **block cipher** that always works on 128-bit (16-byte) blocks, whatever the key length | Not taught as block or stream |

A **block cipher** transforms fixed-size chunks of data into output blocks of the same size. A **stream cipher** processes data element by element (for example bit by bit) as it arrives.

## Which key does what [coverage: EK-5.4.A.2, EK-5.4.A.3, EK-5.4.A.4]

Circle the **recipient** in each direction. For RSA confidentiality that person owns both keys used for the message. In the course model the recipient generates the pair together as equal-length, mathematically related keys with inverse operations. Actual key files can have different sizes.

| Direction | Who encrypts | Key used to encrypt | Who decrypts | Key used to decrypt |
|---|---|---|---|---|
| Symmetric, A to B | A | Shared key | B | Same shared key |
| Symmetric, B to A | B | Shared key | A | Same shared key |
| Asymmetric, A to B | A | **B's public key** | B | **B's private key** |
| Asymmetric, B to A (the reply) | B | **A's public key** | A | **A's private key** |

Publish the public key and safeguard the private one. If the private key is stolen, exposed or damaged, replace the **whole pair**. Anyone who learns a shared key can read messages encrypted with it in either direction.

## Key length and keyspace [coverage: EK-5.3.A.3, EK-5.4.B.1, EK-5.4.B.2, EK-5.4.B.3, EK-5.4.B.4, EK-5.4.B.5, EK-5.3.B.2]

The **keyspace** counts possible keys. If every n-bit string is equally likely, there are 2^n choices. For a search without repeats, use the course estimate of half the space, 2^(n-1). The exact mean position is (2^n + 1) / 2, so the approximation is most noticeable for tiny keys.

| Key length n (bits) | Keyspace 2^n | Approximate guesses 2^(n-1) |
|---|---|---|
| 1 | 2 | 1 |
| 4 | 16 | 8 |
| 8 | 256 | 128 |
| 16 | 65536 | 32768 |
| 20 | 1048576 | 524288 |

Each extra bit doubles the space. For a uniformly random 128-bit key, that gives 2^128 choices and about 2^127 tries. Longer keys can require more computation. As hardware gets faster, recommended lengths can rise.

**Compare lengths only within one algorithm.** The AES number describes key length. Its block size stays fixed at 128 bits. The RSA size does not count freely chosen secret bits in the same way.

| Comparison | Can you conclude which is stronger? |
|---|---|
| AES-256 versus AES-128 | AES-256 has the longer key within AES |
| RSA-4096 versus RSA-2048 | RSA-4096 has the longer key within RSA |
| RSA-2048 versus AES-256 | No ranking from lengths across different algorithms |
| AES-128 with a 128-bit block versus AES-256 with a 128-bit block | AES-256 has the stronger key even with identical block sizes |

## Taught commands [coverage: LO-5.3.B, LO-5.4.C, LO-5.6.D]

Follow the file names. `-in` identifies the source and `-out` names the file to write or overwrite. The first two lines of each runnable example just make the same 25 bytes of sample text, including the final newline. `touch` creates an empty file. OpenSSL transforms it using a public demonstration key (`-K`), fixed starting value (`-iv`), no salt (`-nosalt`) and Base64 text output (`-a`). This repeatable setup is for practice data only.

### AES file encryption and decryption [coverage: EK-5.3.B.3, EK-5.3.B.4]

AES (exam syntax)

```text
openssl enc -aes-128-cbc -e -in soundclip -k PracticeOnly5 -out sealedclip
openssl enc -aes-128-cbc -d -in sealedclip -k PracticeOnly5 -out checkclip
```

| Argument | Meaning |
|---|---|
| `openssl` | The command-line cryptography tool OpenSSL. AES Crypt and web tools also support symmetric encryption. |
| `enc` | The OpenSSL subcommand for symmetric encryption and decryption. |
| `-aes-128-cbc` | Select AES with a 128-bit key in CBC mode. |
| `-e` | Encrypt. |
| `-d` | Decrypt. |
| `-in soundclip` | Read plaintext from `soundclip` for encryption. |
| `-in sealedclip` | Read ciphertext from `sealedclip` for decryption. |
| `-k PracticeOnly5` | The password. OpenSSL derives the AES key from it, so decryption must use the same password. `PracticeOnly5` is a throwaway value. |
| `-out sealedclip` | Write the encrypted result to the file `sealedclip`. |
| `-out checkclip` | Write the decrypted result to the file `checkclip`. This preserves the original `soundclip`. |

The runnable version uses the accepted spelling `-pass pass:PracticeOnly5` for the same disposable password on both lines. OpenSSL may warn about its password derivation. Random salt can change the ciphertext each run. Compare the two plaintext lines and their SHA-256 digests.

```sh runnable
touch empty
openssl enc -aes-128-cbc -e -a -nosalt -K 000102030405060708090a0b0c0d0e0f -iv 00000000000000000000000000000000 -in empty -out soundclip
cat soundclip
openssl enc -aes-128-cbc -e -in soundclip -pass pass:PracticeOnly5 -out sealedclip
openssl enc -aes-128-cbc -d -in sealedclip -pass pass:PracticeOnly5 -out checkclip
cat checkclip
sha256sum soundclip checkclip
```

```text expected-output
lU9k8uTobp7ugtICFmhImQ==
lU9k8uTobp7ugtICFmhImQ==
f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867  soundclip
f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867  checkclip
```

### RSA key generation, public export and file encryption [coverage: EK-5.4.C.2, EK-5.4.C.3, EK-5.4.A.4]

RSA with a short message (exam syntax). Other tools include RSA Encryption Tool and web applications.

```text
openssl genrsa -out deskpair.pem 2048
openssl rsa -pubout -in deskpair.pem -outform PEM -out deskshare.pem
openssl pkeyutl -encrypt -pubin -inkey deskshare.pem -in pickup -out wrapped
openssl pkeyutl -decrypt -inkey deskpair.pem -in wrapped -out unwrapped
```

| Command | Argument | Meaning |
|---|---|---|
| `openssl genrsa` | `genrsa` | Generate an RSA key pair. |
| | `-out deskpair.pem` | Write the pair to `deskpair.pem`. This file holds the **private** key, so it must be protected. |
| | `2048` | Key length in bits. |
| `openssl rsa` | `rsa` | Read or convert an RSA key. |
| | `-pubout` | Output only the public part of the key. |
| | `-in deskpair.pem` | Read the key pair generated above. |
| | `-outform PEM` | Write the output in PEM format using Base64 text between `BEGIN` and `END` lines. PEM is also OpenSSL's default. |
| | `-out deskshare.pem` | Write the public key to `deskshare.pem`. This is the file you share. |
| `openssl pkeyutl` (encrypt) | `pkeyutl` | Use a public or private key on data. |
| | `-encrypt` | Encrypt. |
| | `-pubin` | The key file given to `-inkey` holds a public key. |
| | `-inkey deskshare.pem` | Encrypt with the recipient's **public** key. |
| | `-in pickup` | Read the plaintext from `pickup`. |
| | `-out wrapped` | Write the ciphertext to `wrapped`. |
| `openssl pkeyutl` (decrypt) | `-decrypt` | Decrypt. |
| | `-inkey deskpair.pem` | Decrypt with the **private** key (no `-pubin`, because this file is the private key). |
| | `-in wrapped` | Read the ciphertext. |
| | `-out unwrapped` | Write the recovered plaintext to `unwrapped`, a new file, so `pickup` stays available for comparison. |

In the runnable version OpenSSL defaults to PEM, so the export omits `-outform PEM`. The new RSA pair produces a 256-byte ciphertext block (2048 ÷ 8).

```sh runnable
touch empty
openssl enc -aes-128-cbc -e -a -nosalt -K 000102030405060708090a0b0c0d0e0f -iv 00000000000000000000000000000000 -in empty -out pickup
openssl genrsa -out deskpair.pem 2048
openssl rsa -pubout -in deskpair.pem -out deskshare.pem
openssl pkeyutl -encrypt -pubin -inkey deskshare.pem -in pickup -out wrapped
openssl pkeyutl -decrypt -inkey deskpair.pem -in wrapped -out unwrapped
stat -c %s wrapped
cat unwrapped
sha256sum pickup unwrapped
```

```text expected-output
256
lU9k8uTobp7ugtICFmhImQ==
f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867  pickup
f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867  unwrapped
```

The first output line gives the ciphertext size in bytes. The last two lines compare the input and recovered content.

### Hash a file on each of three shells [coverage: EK-5.6.D.1, EK-5.6.D.2]

| Shell | Command (exam syntax) | Arguments |
|---|---|---|
| Bash | `sha256sum soundclip` | `sha256sum` computes a SHA-256 digest. `soundclip` is the file to hash. |
| Zsh | `shasum -a 256 soundclip` | `shasum` computes SHA-family digests. `-a 256` picks the SHA-256 algorithm. `soundclip` is the file. |
| PowerShell | `Get-FileHash soundclip -Algorithm SHA256` | `Get-FileHash` computes a file digest. `soundclip` is the file. `-Algorithm SHA256` picks SHA-256. |

All three print the same 64 hexadecimal digits for the same file, because the file content and the algorithm are the same. PowerShell prints the digits in capitals, and hexadecimal is not case sensitive. A website or a dedicated program can compute the same digest.

Bash (runnable)

```sh runnable
touch empty
openssl enc -aes-128-cbc -e -a -nosalt -K 000102030405060708090a0b0c0d0e0f -iv 00000000000000000000000000000000 -in empty -out soundclip
sha256sum soundclip
```

```text expected-output
f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867  soundclip
```

The two remaining examples show expected output for the same bytes. Their tools may be unavailable locally.

Zsh (expected output only)

```text
shasum -a 256 soundclip
```

```text
f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867  soundclip
```

PowerShell (expected output only, with an illustrative path and column widths)

```text
Get-FileHash soundclip -Algorithm SHA256
```

```text
Algorithm       Hash                                                                   Path
---------       ----                                                                   ----
SHA256          F4AE84CD28DC4CD787D782195F4CE745C24EB333BAF4E022315AFFBACE92D867       C:\lab\soundclip
```

## Hash properties [coverage: EK-4.2.A.1, EK-4.2.A.2, EK-4.2.A.3, EK-4.2.A.4]

Whatever goes in, a one-letter note or a whole disk image, a cryptographic hash function returns an output of one set length. This sheet mostly calls that output a digest, short for message digest, and from that name comes the function's other title, message digest function. `Get-FileHash` labels the same value Hash, and download pages often call it a checksum. The same deterministic steps run on every input, and no key is involved. SHA-256 is the one you will run most often here, and SHA-512 is its longer relative. MD5 and SHA-1 still turn up in older systems, but both are deprecated, as the note below the table explains.

| Property | What it means | Why it matters |
|---|---|---|
| Repeatable | The same input with the same algorithm always gives the same digest | A stored digest can be recomputed and compared later |
| Fixed length | Every digest from one algorithm has the same length, whatever the input size (SHA-256 is always 256 bits, 64 hex digits) | A huge file and a one-letter file give digests of equal size |
| Collisions must exist | An n-bit digest has only 2^n values, but inputs are unlimited, so some different inputs share a digest | "Collision resistant" means hard to find, not impossible |
| Collision resistant | Finding two inputs with the same digest is impractical | Otherwise an adversary could swap in different content with a matching digest |
| Pre-image resistant | Working back from a digest to an input is impractical | Stored password digests do not directly reveal the passwords |
| One-way | There is no key and no "decrypt" step | You cannot recover a file from its digest |

MD5 and SHA-1 are deprecated for secure use because efficient ways to cause collisions are known. SHA-256 and SHA-512 are not deprecated.

## What a matching digest shows, and what it does not [coverage: EK-5.6.A.3, EK-5.6.D.1, EK-5.6.D.3, EK-5.6.C.2, EK-5.6.C.3]

A **baseline** digest is recorded while the file is known to be good. Later the digest is computed again with the same algorithm and compared.

| Result | What it shows | What it does not show |
|---|---|---|
| Digests match | With a secure hash and trusted baseline, strong evidence that the contents agree at the two measurements | Whether anyone **read or copied** the file, changed it and restored it, renamed it or changed metadata. A match cannot establish the original was safe or rule out a collision. |
| Digests differ | The measured bytes differ, assuming reliable records and the same algorithm | What changed, by how much, who changed it or why. Even an approved one-byte edit can change the digest. |
| Different algorithms | No valid comparison. Recompute with the same algorithm. | Whether the content changed |

A digest check looks back at changes. In this runnable example, `touch` updates the timestamp and `chmod 600` sets owner-only read and write access. Then the setup runs with a different starting value to replace the contents.

```sh runnable
touch empty
openssl enc -aes-128-cbc -e -a -nosalt -K 000102030405060708090a0b0c0d0e0f -iv 00000000000000000000000000000000 -in empty -out soundclip
sha256sum soundclip
touch soundclip
chmod 600 soundclip
sha256sum soundclip
openssl enc -aes-128-cbc -e -a -nosalt -K 000102030405060708090a0b0c0d0e0f -iv 00000000000000000000000000000001 -in empty -out soundclip
sha256sum soundclip
```

```text expected-output
f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867  soundclip
f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867  soundclip
924066d62f3a26724f315b2130b8b1eaace9492e2ee455346a46e290559cb1c6  soundclip
```

The first two digests match because metadata operations leave the file bytes alone. The third differs because the content changed.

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
| Repeated guessing at one account | Online | Many passwords against one account | The login service | Many failures for one account | Lockout or rate limits, MFA |
| Password spraying | Online | One common password against many accounts | A list of account names | Attempts across many accounts in seconds, often from one address | Ban common passwords, MFA |
| Credential stuffing | Online | Stolen username and password pairs, or factory default credentials on devices | Leaked credentials or a device's default login | A burst of attempts, often from one address | No password reuse, change defaults, MFA |
| Dictionary attack | Offline | Candidate digests from a word list | Stolen digests | No | Long, uncommon passwords and a policy barring dictionary words |
| Brute force | Offline | Every possible candidate | Stolen digests, a lot of computing time | No | Length and complexity grow the candidate space |
| Rainbow table | Offline | Lookup in a precomputed index of password and digest pairs | Stolen **unsalted** digests | No | Per-account salt |

Reusing passwords or small variations across services spreads the damage from a leak. Without another safeguard such as multifactor authentication (MFA), a stolen password can grant all the owner's permissions. See [log indicators](log-indicators.md) to distinguish a suspicious sign-in from a confirmed intrusion.

## Reading file access commands [coverage: LO-5.2.D, EK-5.2.D.4, EK-5.2.D.6, EK-5.2.D.7]

These exam forms help you read access settings on key files. The examples that change access are for interpretation only.

- `ls -l` lists files in long format. The `-l` view includes mode bits. A trailing plus flags added access rules.
- `getfacl filename` displays the access control list for the file named by `filename`.
- `chmod ### filename` replaces every permission on the named file at once. Each mark becomes one digit, written for the owner first, then the group, then others. Build a digit by adding the rights it grants: read 4, write 2, execute 1.
- `chmod 711 sorter` keeps every right for the owner of `sorter` and lets the group and others run it but not read or change it.
- `chmod 770 sorter` gives the owner and the group full control of `sorter` and shuts out everyone else.
- `chmod 466 sorter` leaves the owner of `sorter` with read alone while the group and others may read and write. The owner is still judged by the first digit.
- `chmod <entity><+|-><permission> filename` adjusts only the rights you name on the file. Pick the classes (`u` owner, `g` group, `o` others, `a` all), then `+` to grant or `-` to revoke, then one or more of `r`, `w` and `x`.
- `chmod go-w sorter` takes write away from the group and others on `sorter` and leaves every other right as it was.
