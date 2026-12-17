# Who can do what to this file: set 05

Kind `file-access`, seed 5, 12 problems. Framework: LO-5.2.D, EK-5.2.D.1, EK-5.2.D.2, EK-5.2.D.3, EK-5.2.D.4.

The problems are those of `apcy drills generate --kind file-access --seed 5 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-05-answers.md).

Each problem shows one ordinary file in a long listing. An account that owns the file uses the owner triplet only; otherwise a member of the file's group uses the group triplet; everyone else uses the last triplet. Rights from different classes never add together. Execute on a program means running it.

## Problem 1

What can an account that neither owns the file nor belongs to group `readers` do to `returns.log`?

```text
-rwx-w---- 1 mvale readers 9634 Mar 18 19:00 returns.log
```

- **A.** Read and write
- **B.** Write only
- **C.** No access
- **D.** Read, write and execute

## Problem 2

What can an account in group `tutors` that does not own the file do to `renew-holds`?

```text
-rw------- 1 mvale tutors 4039 Oct  6 14:24 renew-holds
```

- **A.** Read and write
- **B.** Execute only
- **C.** Write only
- **D.** No access

## Problem 3

What can an account that neither owns the file nor belongs to group `volunteers` do to `shelfmark`?

```text
--w-rw--wx 1 mvale volunteers 5802 Dec 19 08:02 shelfmark
```

- **A.** Read and write
- **B.** Read, write and execute
- **C.** Write and execute
- **D.** Write only

## Problem 4

What can `mvale`, the file's owner do to `label-printer`?

```text
-rw-r--r-- 1 mvale archivists 4605 May  1 19:17 label-printer
```

- **A.** Read and execute
- **B.** Read, write and execute
- **C.** Read and write
- **D.** Read only

## Problem 5

What can an account that neither owns the file nor belongs to group `catalog` do to `count-seats`?

```text
-rwx------ 1 mvale catalog 2689 May 19 13:00 count-seats
```

- **A.** Write and execute
- **B.** Execute only
- **C.** Read, write and execute
- **D.** No access

## Problem 6

Which accounts can read `overdue-report`?

```text
-r-xr----- 1 mvale editors 7874 Mar 19 14:12 overdue-report
```

- **A.** Other accounts only
- **B.** No account
- **C.** The owner and group members
- **D.** Every account

## Problem 7

What can `mvale`, the file's owner do to `fines.csv`?

```text
-rwxr-xr-- 1 mvale volunteers 8633 Sep 18 07:03 fines.csv
```

- **A.** Read and execute
- **B.** Read, write and execute
- **C.** Read only
- **D.** Execute only

## Problem 8

What can an account that neither owns the file nor belongs to group `volunteers` do to `hours.txt`?

```text
----rw-r-x 1 mvale volunteers 7120 Feb 20 20:29 hours.txt
```

- **A.** Read and write
- **B.** Read, write and execute
- **C.** No access
- **D.** Read and execute

## Problem 9

What can an account in group `tutors` that does not own the file do to `label-printer`?

```text
--wx-wxr-x 1 mvale tutors 5222 Feb 17 09:40 label-printer
```

- **A.** Read, write and execute
- **B.** Write and execute
- **C.** Read and execute
- **D.** Execute only

## Problem 10

Which accounts can read `hours.txt`?

```text
--wx-w-r-- 1 mvale catalog 4444 Nov  2 21:28 hours.txt
```

- **A.** The owner and group members
- **B.** No account
- **C.** Every account
- **D.** Other accounts only

## Problem 11

Which accounts can read `returns.log`?

```text
-rw-rw--w- 1 mvale archivists 7732 May 23 16:15 returns.log
```

- **A.** Every account
- **B.** No account
- **C.** Other accounts only
- **D.** The owner and group members

## Problem 12

What can an account that neither owns the file nor belongs to group `readers` do to `fines.csv`?

```text
-rwx-w---- 1 mvale readers 8242 Mar 23 17:49 fines.csv
```

- **A.** Execute only
- **B.** Write only
- **C.** Read, write and execute
- **D.** No access
