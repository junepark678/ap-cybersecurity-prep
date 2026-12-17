# Who can do what to this file: set 06

Kind `file-access`, seed 6, 12 problems. Framework: LO-5.2.D, EK-5.2.D.1, EK-5.2.D.2, EK-5.2.D.3, EK-5.2.D.4.

The problems are those of `apcy drills generate --kind file-access --seed 6 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-06-answers.md).

Each problem shows one ordinary file in a long listing. An account that owns the file uses the owner triplet only; otherwise a member of the file's group uses the group triplet; everyone else uses the last triplet. Rights from different classes never add together. Execute on a program means running it.

## Problem 1

What can an account that neither owns the file nor belongs to group `tutors` do to `label-printer`?

```text
-r-xr----- 1 mvale tutors 9141 Jan  5 09:09 label-printer
```

- **A.** Read only
- **B.** Read and execute
- **C.** No access
- **D.** Read, write and execute

## Problem 2

What can an account that neither owns the file nor belongs to group `circulation` do to `overdue-report`?

```text
-rw--w---- 1 mvale circulation 2112 Jun 26 15:00 overdue-report
```

- **A.** Read and write
- **B.** No access
- **C.** Write and execute
- **D.** Write only

## Problem 3

What can an account that neither owns the file nor belongs to group `circulation` do to `renew-holds`?

```text
--wxrw---x 1 mvale circulation 5631 Mar 22 14:23 renew-holds
```

- **A.** Read and write
- **B.** Read, write and execute
- **C.** Execute only
- **D.** Write and execute

## Problem 4

What can an account in group `editors` that does not own the file do to `returns.log`?

```text
-r-x--x--- 1 mvale editors 5832 Jul 24 19:40 returns.log
```

- **A.** Execute only
- **B.** Read and write
- **C.** Read and execute
- **D.** No access

## Problem 5

Which accounts can run `label-printer`?

```text
-r--r-xr-- 1 mvale tutors 8876 Jan  4 17:26 label-printer
```

- **A.** Every account
- **B.** Group members only
- **C.** No account
- **D.** The owner and other accounts

## Problem 6

What can `mvale`, the file's owner do to `returns.log`?

```text
-r-xr--r-- 1 mvale circulation 4581 Jun 27 16:22 returns.log
```

- **A.** No access
- **B.** Read and execute
- **C.** Read and write
- **D.** Read only

## Problem 7

What can `mvale`, the file's owner do to `overdue-report`?

```text
---xr----x 1 mvale tutors 9116 Aug 15 18:11 overdue-report
```

- **A.** Read and execute
- **B.** No access
- **C.** Read only
- **D.** Execute only

## Problem 8

What can an account that neither owns the file nor belongs to group `tutors` do to `notices.txt`?

```text
-r-x--x--x 1 mvale tutors 6389 Apr  1 19:54 notices.txt
```

- **A.** Read and execute
- **B.** Execute only
- **C.** Read, write and execute
- **D.** Read only

## Problem 9

Which accounts can run `renew-holds`?

```text
-rw-r---wx 1 mvale readers 3379 Aug  3 19:34 renew-holds
```

- **A.** Every account
- **B.** Other accounts only
- **C.** The owner and group members
- **D.** No account

## Problem 10

Which accounts can change `returns.log`?

```text
-r-x-w-r-x 1 mvale catalog 7685 Nov  3 15:49 returns.log
```

- **A.** Group members only
- **B.** Every account
- **C.** The owner and other accounts
- **D.** No account

## Problem 11

What can an account that neither owns the file nor belongs to group `archivists` do to `reading-list.txt`?

```text
-rw-r-x--- 1 mvale archivists 3645 Sep 25 12:22 reading-list.txt
```

- **A.** Read, write and execute
- **B.** Read and write
- **C.** Read and execute
- **D.** No access

## Problem 12

What can an account in group `catalog` that does not own the file do to `overdue-report`?

```text
-rw--w--w- 1 mvale catalog 8644 Jul  5 20:06 overdue-report
```

- **A.** Write only
- **B.** Read and write
- **C.** Execute only
- **D.** No access
