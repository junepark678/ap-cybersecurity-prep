# Who can do what to this file: set 01

Kind `file-access`, seed 1, 12 problems. Framework: LO-5.2.D, EK-5.2.D.1, EK-5.2.D.2, EK-5.2.D.3, EK-5.2.D.4.

The problems are those of `apcy drills generate --kind file-access --seed 1 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-01-answers.md).

Each problem shows one ordinary file in a long listing. An account that owns the file uses the owner triplet only; otherwise a member of the file's group uses the group triplet; everyone else uses the last triplet. Rights from different classes never add together. Execute on a program means running it.

## Problem 1

Which accounts can run `label-printer`?

```text
-rwx--x--- 1 mvale circulation 7764 Jun 13 18:41 label-printer
```

- **A.** The owner and group members
- **B.** Every account
- **C.** Other accounts only
- **D.** No account

## Problem 2

What can an account in group `tutors` that does not own the file do to `cuecard`?

```text
-r-x-wxrw- 1 mvale tutors 2467 Jul 11 10:17 cuecard
```

- **A.** Write and execute
- **B.** Read and write
- **C.** Read, write and execute
- **D.** Read and execute

## Problem 3

What can an account in group `readers` that does not own the file do to `holds.csv`?

```text
-rw--w--w- 1 mvale readers 2268 Feb 15 14:24 holds.csv
```

- **A.** Read and write
- **B.** Write only
- **C.** Read, write and execute
- **D.** Write and execute

## Problem 4

What can `mvale`, the file's owner do to `holds.csv`?

```text
-rwxrwx-w- 1 mvale editors 1322 Jan  3 07:03 holds.csv
```

- **A.** Read only
- **B.** Write only
- **C.** Read, write and execute
- **D.** Read and write

## Problem 5

What can an account that neither owns the file nor belongs to group `volunteers` do to `renewals.csv`?

```text
-r-xr-x--x 1 mvale volunteers 6553 Sep 12 15:29 renewals.csv
```

- **A.** No access
- **B.** Read only
- **C.** Execute only
- **D.** Read and execute

## Problem 6

Which accounts can read `shelfmark`?

```text
-r-x--x-wx 1 mvale archivists 7714 Jul 18 16:52 shelfmark
```

- **A.** Group members and other accounts
- **B.** No account
- **C.** Every account
- **D.** The owner only

## Problem 7

What can an account that neither owns the file nor belongs to group `volunteers` do to `shelfmark`?

```text
---x------ 1 mvale volunteers 505 Jan 11 20:00 shelfmark
```

- **A.** Write only
- **B.** No access
- **C.** Write and execute
- **D.** Execute only

## Problem 8

What can an account that neither owns the file nor belongs to group `archivists` do to `hours.txt`?

```text
-r--r-xrw- 1 mvale archivists 7069 Jan 23 18:41 hours.txt
```

- **A.** Read and execute
- **B.** Read and write
- **C.** Read only
- **D.** Read, write and execute

## Problem 9

What can `mvale`, the file's owner do to `renew-holds`?

```text
---x---r-x 1 mvale catalog 3394 Aug 18 07:55 renew-holds
```

- **A.** Write only
- **B.** Execute only
- **C.** Read and execute
- **D.** No access

## Problem 10

What can `mvale`, the file's owner do to `cuecard`?

```text
-rwxr-x--- 1 mvale catalog 1704 Sep 13 19:36 cuecard
```

- **A.** Read only
- **B.** Read, write and execute
- **C.** No access
- **D.** Read and execute

## Problem 11

What can an account that neither owns the file nor belongs to group `staff` do to `holds.csv`?

```text
-rw-r----- 1 mvale staff 4495 Jul  3 21:14 holds.csv
```

- **A.** Read and write
- **B.** No access
- **C.** Write and execute
- **D.** Read only

## Problem 12

What can `mvale`, the file's owner do to `returns.log`?

```text
-rwx-w--w- 1 mvale archivists 2775 Jun 16 12:24 returns.log
```

- **A.** Read only
- **B.** Read, write and execute
- **C.** Write only
- **D.** Read and write
