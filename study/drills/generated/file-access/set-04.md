# Who can do what to this file: set 04

Kind `file-access`, seed 4, 12 problems. Framework: LO-5.2.D, EK-5.2.D.1, EK-5.2.D.2, EK-5.2.D.3, EK-5.2.D.4.

The problems are those of `apcy drills generate --kind file-access --seed 4 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-04-answers.md).

Each problem shows one ordinary file in a long listing. An account that owns the file uses the owner triplet only; otherwise a member of the file's group uses the group triplet; everyone else uses the last triplet. Rights from different classes never add together. Execute on a program means running it.

## Problem 1

Which accounts can run `renew-holds`?

```text
-rwx-w---- 1 mvale volunteers 7264 Jan 10 19:23 renew-holds
```

- **A.** Group members and other accounts
- **B.** Every account
- **C.** The owner only
- **D.** No account

## Problem 2

What can an account that neither owns the file nor belongs to group `editors` do to `renew-holds`?

```text
-rw-rw---- 1 mvale editors 5254 Feb 14 17:04 renew-holds
```

- **A.** Read and write
- **B.** Write and execute
- **C.** Write only
- **D.** No access

## Problem 3

Which accounts can read `overdue-report`?

```text
-rw--wxr-- 1 mvale editors 2232 Apr 10 14:50 overdue-report
```

- **A.** No account
- **B.** The owner and other accounts
- **C.** Group members only
- **D.** Every account

## Problem 4

What can an account in group `catalog` that does not own the file do to `reading-list.txt`?

```text
-rw------- 1 mvale catalog 161 Aug  3 15:44 reading-list.txt
```

- **A.** Write only
- **B.** Execute only
- **C.** Read and write
- **D.** No access

## Problem 5

What can an account in group `tutors` that does not own the file do to `overdue-report`?

```text
-r-x------ 1 mvale tutors 6204 Aug  1 08:23 overdue-report
```

- **A.** Read and execute
- **B.** Read, write and execute
- **C.** No access
- **D.** Write only

## Problem 6

Which accounts can change `hours.txt`?

```text
-rwxr--r-- 1 mvale archivists 9747 Oct  9 10:17 hours.txt
```

- **A.** Every account
- **B.** Group members and other accounts
- **C.** The owner only
- **D.** No account

## Problem 7

Which accounts can read `returns.log`?

```text
-rwxr-x--- 1 mvale archivists 9588 May  5 19:59 returns.log
```

- **A.** The owner and group members
- **B.** No account
- **C.** Other accounts only
- **D.** Every account

## Problem 8

What can `mvale`, the file's owner do to `renewals.csv`?

```text
-rw------- 1 mvale editors 2943 Oct 25 19:22 renewals.csv
```

- **A.** Read only
- **B.** Write and execute
- **C.** No access
- **D.** Read and write

## Problem 9

Which accounts can read `label-printer`?

```text
-rwx-w--w- 1 mvale editors 8760 Dec  2 11:01 label-printer
```

- **A.** The owner only
- **B.** Every account
- **C.** Group members and other accounts
- **D.** No account

## Problem 10

What can an account in group `staff` that does not own the file do to `overdue-report`?

```text
-rw-r----- 1 mvale staff 3095 Feb 23 17:48 overdue-report
```

- **A.** Read and write
- **B.** No access
- **C.** Read and execute
- **D.** Read only

## Problem 11

What can an account that neither owns the file nor belongs to group `archivists` do to `returns.log`?

```text
-r-x--x--x 1 mvale archivists 6714 Aug 13 13:47 returns.log
```

- **A.** No access
- **B.** Execute only
- **C.** Write and execute
- **D.** Read and execute

## Problem 12

What can `mvale`, the file's owner do to `reading-list.txt`?

```text
-rwxr-xr-- 1 mvale catalog 2621 Nov 28 20:48 reading-list.txt
```

- **A.** Read only
- **B.** No access
- **C.** Read, write and execute
- **D.** Read and execute
