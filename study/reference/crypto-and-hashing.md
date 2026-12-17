---
unit: "4–5"
title: Keys, file encryption and hashes
topics: ["4.2", "4.4", "5.2", "5.3", "5.4", "5.6"]
---

# Keys, file encryption and hashes [coverage: LO-5.3.A, LO-5.4.A, LO-5.6.D]

- **Need the contents back?** Encrypt plaintext into ciphertext and keep the key needed to decrypt it.
- **Need to check for a change?** Compare the file's hash with a trusted earlier digest.
- **Need to verify a password?** Compare salted hashes.

## Who needs which key? [coverage: EK-5.3.A.1, EK-5.3.A.2, EK-5.3.A.4, EK-5.4.A.1, EK-5.4.A.2, EK-5.4.A.3, EK-5.4.A.4, EK-5.4.C.1]

| Confidential exchange | Symmetric (AES) | Asymmetric (RSA example) |
| --- | --- | --- |
| Before sending | Both ends need the same secret key. | Each recipient creates a related key pair, shares the public key and protects the private key. |
| Desk sends to vault | Desk encrypts with the shared key. Vault decrypts with it. | Desk encrypts with **vault public**. Vault decrypts with **vault private**. |
| Vault replies to desk | Vault encrypts with the shared key. Desk decrypts with it. | Vault encrypts with **desk public**. Desk decrypts with **desk private**. |
| Exposure | Anyone with the shared key can read traffic encrypted with it. | Publication of the public key is expected. Replace the pair if the private key is compromised or lost. |

In the RSA column, circle the **recipient** in each direction. The recipient owns both keys
used for that message. Check that the public key really belongs to them. A certificate helps bind an
identity to a public key. A digital signature lets a verifier check origin and integrity.
RSA and elliptic curve cryptography (ECC) are asymmetric families.

## What the bit count measures [coverage: EK-5.3.A.3, EK-5.3.A.5, LO-5.3.B, EK-5.3.B.1, EK-5.3.B.2, LO-5.4.B, EK-5.4.B.1, EK-5.4.B.2, EK-5.4.B.3, EK-5.4.B.4, EK-5.4.B.5]

- **Block size** counts data bits processed together. AES can protect files on disk or data in
  transit. It encrypts 128-bit (16-byte) blocks even with a 256-bit key. A stream cipher works through successive units such as individual bits.
- **Keyspace** counts possible keys. With all `n`-bit strings equally likely, there are `2^n`
  choices. Searching without repeats takes about half that many tries on average,
  `2^(n-1)`. An 8-bit toy key gives 256 choices and roughly 128 tries. Adding one bit doubles
  the space. At twice the checking speed, the same search takes half the time.
- **Compare lengths only within one algorithm.** AES-256 has a larger keyspace than AES-128.
  RSA-4096 is stronger than RSA-2048, but the RSA bit count cannot rank it against AES.
  Longer keys can cost more processing time. Faster hardware can change suitable key sizes.

## Read the OpenSSL commands [coverage: EK-5.3.B.4, LO-5.4.C, EK-5.4.C.3]

**Exam syntax only.** These disposable examples are unsuitable for deployment. Keep real secrets
off command lines where history or process listings can expose them. Use a separate empty
temporary directory for each runnable block. Discard all its files afterward.

`openssl` runs the tool. The next word selects an operation. Throughout, `-in` names the file
to read and `-out` names the file to write or overwrite. Follow those two filenames to trace
the data. A filename alone says nothing about what the file contains.

### AES round trip [coverage: EK-5.3.B.4]

```text
openssl enc -aes-128-cbc -e -in test -k password -out cipher
openssl enc -aes-128-cbc -d -in cipher -k password -out text
```

- `enc` handles symmetric encryption. `-aes-128-cbc` selects AES with a 128-bit key in CBC mode.
- `-e` encrypts the original file `test` into the ciphertext file `cipher`.
  `-d` decrypts that ciphertext to a new file named `text`. Its bytes should match `test`.
- `-k password` supplies a placeholder password from which OpenSSL derives the key.
  Both directions need the same password. The runnable form uses the runner's accepted
  spelling `-pass pass:toy`, where `pass:` marks a literal disposable value.

In both runnable blocks, `rand` generates `16` random bytes as a toy message in `test`.
Decryption writes to `restored`. The Linux utility `stat` reports on both files, with `-c`
selecting a format and `%s` requesting size in bytes. Equal sizes are a quick check.
The accompanying tests compare every byte. OpenSSL may also warn about legacy key
derivation on its diagnostic stream.

```sh runnable
openssl rand -out test 16
openssl enc -aes-128-cbc -e -in test -pass pass:toy -out cipher
openssl enc -aes-128-cbc -d -in cipher -pass pass:toy -out restored
stat -c %s test restored
```
```text expected-output
16
16
```

### RSA round trip [coverage: EK-5.4.C.3]

```text
openssl genrsa -out rsa.pem 2048
openssl rsa -pubout -in rsa.pem -outform PEM -out public.pem
openssl pkeyutl -encrypt -pubin -inkey public.pem -in test -out cipher
openssl pkeyutl -decrypt -inkey rsa.pem -in cipher -out test
```

1. **Generate.** `genrsa` creates RSA private key material including the public information.
   `2048` is the key size in bits. Keep the file `rsa.pem` private.
2. **Extract.** `rsa` reads the RSA key file. `-pubout` exports only the public part to
   the file `public.pem`. `-outform PEM` selects the text format, also the default used below.
3. **Encrypt.** `pkeyutl` performs a public-key operation. `-encrypt` takes the small message
   in `test` and writes ciphertext to the file `cipher`. `-inkey` identifies the key file.
   `-pubin` tells the tool that this file contains a public key.
4. **Decrypt.** `-decrypt` reads that ciphertext. Without `-pubin`, the key input is private.
   The exam form writes over `test`. The runnable version preserves it for comparison.

```sh runnable
openssl rand -out test 16
openssl genrsa -out rsa.pem 2048
openssl rsa -pubout -in rsa.pem -out public.pem
openssl pkeyutl -encrypt -pubin -inkey public.pem -in test -out cipher
openssl pkeyutl -decrypt -inkey rsa.pem -in cipher -out restored
stat -c %s test restored
```
```text expected-output
16
16
```

## Compare file digests [coverage: LO-4.2.A, EK-4.2.A.1, EK-4.2.A.2, EK-4.2.A.3, EK-4.2.A.4, EK-5.6.A.3, EK-5.6.D.1, EK-5.6.D.2, EK-5.6.D.3]

A hash function maps any number of input bytes to a fixed-length digest. SHA-256 produces
256 bits (64 hexadecimal digits). Identical bytes under the same algorithm give the same
result, even after a rename. A secure hash makes recovering an input or finding two
different inputs with the same digest impractical. Such **collisions** must exist because
an `n`-bit digest has only `2^n` values. MD5 and SHA-1 have known collision weaknesses and
are deprecated for secure use.

| Compare using the same algorithm and a trusted baseline | Conclusion |
| --- | --- |
| Digests differ | The measured bytes differ. A legitimate edit and malicious tampering can both do this. |
| Digests match | Strong evidence of equal content with a secure hash. Collisions preclude absolute proof. The comparison cannot identify the author, establish safety, reveal copying or rule out a change that was undone. |

**Bash exam syntax.** In an empty directory, `touch testfile` creates a zero-byte file.
`sha256sum` selects SHA-256 and `testfile` is the input path in all three examples.

```bash runnable
touch testfile
sha256sum testfile
```
```text expected-output
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  testfile
```

**Zsh exam syntax.** `shasum -a 256 testfile` uses the SHA utility with `-a` selecting
algorithm `256` (SHA-256). Expected output only for the same empty file.

```text
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  testfile
```

**PowerShell exam syntax.** `Get-FileHash testfile -Algorithm SHA256` computes a file digest.
`-Algorithm` takes the name `SHA256`. Expected Hash field only, with the same value in uppercase.

```text
E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855
```

## Salt and password attacks [coverage: EK-4.2.A.5, EK-4.2.A.6, LO-4.2.B, EK-4.2.B.1, EK-4.2.B.2, EK-4.2.B.3, EK-4.2.B.4, EK-4.2.B.5, EK-4.2.B.6, EK-4.2.B.7, EK-4.4.D.5]

A password database can store a digest and a separate random **salt** for each account,
keeping the plaintext password out of the database. At login, hash the submitted password
with that account's salt and compare the result with the stored digest. Two accounts
with the same password and different salts should have different digests. This defeats reuse
of a single unsalted lookup table across accounts. A weak password can still be guessed.

| Family | What distinguishes it | What defenders can see or do |
| --- | --- | --- |
| Online guessing | Repeated guesses at a live account | A burst of failures. Rate limits and lockouts can slow it. |
| Password spraying | A common password across many accounts | A burst spread across users, sometimes few failures per user. |
| Credential stuffing | Reuse of stolen pairs or, in this course, factory defaults | Check for default-account alerts or evidence of reuse. Unique passwords and changing defaults limit exposure. |
| Offline dictionary | A list of likely words or patterns checked against exposed hashes | No sign-in records. Predictable passwords are especially vulnerable. |
| Offline brute force | The entire candidate space is considered | No sign-in records. Long random passwords enlarge that space. |
| Rainbow table | Precomputed matches for unsalted hashes | No sign-in records. Per-account salts limit the value of precomputation. |

A stolen password can grant the owner's privileges. Multifactor authentication adds another
check. Reset every affected password after a hash database leak. See
[log indicators](log-indicators.md) for what the service can observe.

## Reading file access commands [coverage: LO-5.2.D, EK-5.2.D.4, EK-5.2.D.6, EK-5.2.D.7]

Read these as exam syntax when checking who can access key files.

- `ls -l` lists files in long format. A trailing `+` on the permissions signals extra access
  rules. `getfacl filename` displays the access control list for the named file.
- `chmod ### filename` changes the target's mode. Replace the three marks with owner, group
  and other digits, adding read (4), write (2) and execute (1) for each.
  `chmod 750 test` gives all three rights, read and execute, then none.
  `chmod 543 test` gives read and execute, read, then write and execute.
  `chmod 777 test` gives everyone all three rights, exposing a private key.
- In `chmod <entity><+|-><permission> filename`, join the selected classes
  (`u` owner, `g` group, `o` others, `a` all), operation (`+` add, `-` remove) and
  rights (`r` read, `w` write, `x` execute). `chmod ug+rx testfile` adds read and
  execute for the owner and group of `testfile`, leaving other rights alone.
