# Who can do what to this file: set 08

Kind `file-access`, seed 8, 12 problems. Framework: LO-5.2.D, EK-5.2.D.1, EK-5.2.D.2, EK-5.2.D.3, EK-5.2.D.4.

The problems are those of `apcy drills generate --kind file-access --seed 8 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-08-answers.md).

Each problem shows one ordinary file in a long listing. An account that owns the file uses the owner triplet only; otherwise a member of the file's group uses the group triplet; everyone else uses the last triplet. Rights from different classes never add together. Execute on a program means running it.

## Problem 1

What can an account that neither owns the file nor belongs to group `readers` do to `renew-holds`?

```text
-r--rw-rw- 1 mvale readers 8456 Apr 12 21:20 renew-holds
```

- **A.** Read only
- **B.** Read and write
- **C.** Read and execute
- **D.** Write and execute

## Problem 2

What can an account in group `archivists` that does not own the file do to `hours.txt`?

```text
-rw-----wx 1 mvale archivists 6501 Sep 28 18:54 hours.txt
```

- **A.** Write and execute
- **B.** Read, write and execute
- **C.** Read and write
- **D.** No access

## Problem 3

Which accounts can change `notices.txt`?

```text
------xrwx 1 mvale tutors 3288 Apr 25 15:30 notices.txt
```

- **A.** Every account
- **B.** The owner and group members
- **C.** Other accounts only
- **D.** No account

## Problem 4

What can an account in group `tutors` that does not own the file do to `count-seats`?

```text
-rw------- 1 mvale tutors 193 Feb  7 15:38 count-seats
```

- **A.** Read, write and execute
- **B.** Write and execute
- **C.** Read and write
- **D.** No access

## Problem 5

Which accounts can run `overdue-report`?

```text
---x-w---x 1 mvale editors 857 Mar 22 13:48 overdue-report
```

- **A.** Group members only
- **B.** No account
- **C.** The owner and other accounts
- **D.** Every account

## Problem 6

What can an account in group `staff` that does not own the file do to `returns.log`?

```text
-rwxrw---- 1 mvale staff 4065 Apr 23 11:18 returns.log
```

- **A.** No access
- **B.** Read and execute
- **C.** Read, write and execute
- **D.** Read and write

## Problem 7

Which accounts can change `count-seats`?

```text
-rw--w---- 1 mvale circulation 8876 Apr 27 12:07 count-seats
```

- **A.** The owner and group members
- **B.** Other accounts only
- **C.** No account
- **D.** Every account

## Problem 8

What can `mvale`, the file's owner do to `count-seats`?

```text
-r-xr-xr-- 1 mvale circulation 6504 Apr 11 10:45 count-seats
```

- **A.** Read and execute
- **B.** Write only
- **C.** Read, write and execute
- **D.** Read only

## Problem 9

What can `mvale`, the file's owner do to `overdue-report`?

```text
-rw------- 1 mvale staff 9091 Dec  1 17:42 overdue-report
```

- **A.** Write only
- **B.** Read and write
- **C.** Write and execute
- **D.** No access

## Problem 10

What can an account in group `editors` that does not own the file do to `overdue-report`?

```text
-rw--w--w- 1 mvale editors 5122 Sep 17 13:57 overdue-report
```

- **A.** Read and execute
- **B.** Read, write and execute
- **C.** Read and write
- **D.** Write only

## Problem 11

What can `mvale`, the file's owner do to `renew-holds`?

```text
-r-x--x--x 1 mvale readers 4831 Dec 17 10:01 renew-holds
```

- **A.** No access
- **B.** Write and execute
- **C.** Read and execute
- **D.** Execute only

## Problem 12

What can an account in group `circulation` that does not own the file do to `fines.csv`?

```text
-rwx-wx-w- 1 mvale circulation 8585 Jul 15 15:29 fines.csv
```

- **A.** Execute only
- **B.** Write only
- **C.** Read, write and execute
- **D.** Write and execute
