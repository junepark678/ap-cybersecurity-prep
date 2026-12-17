# Who can do what to this file: set 07

Kind `file-access`, seed 7, 12 problems. Framework: LO-5.2.D, EK-5.2.D.1, EK-5.2.D.2, EK-5.2.D.3, EK-5.2.D.4.

The problems are those of `apcy drills generate --kind file-access --seed 7 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-07-answers.md).

Each problem shows one ordinary file in a long listing. An account that owns the file uses the owner triplet only; otherwise a member of the file's group uses the group triplet; everyone else uses the last triplet. Rights from different classes never add together. Execute on a program means running it.

## Problem 1

What can an account in group `editors` that does not own the file do to `count-seats`?

```text
-rw-r--r-- 1 mvale editors 3288 Oct 12 14:36 count-seats
```

- **A.** Read only
- **B.** Execute only
- **C.** Write only
- **D.** Read and write

## Problem 2

Which accounts can change `label-printer`?

```text
-rwx------ 1 mvale circulation 2547 Oct 17 21:38 label-printer
```

- **A.** Group members and other accounts
- **B.** The owner only
- **C.** Every account
- **D.** No account

## Problem 3

What can `mvale`, the file's owner do to `notices.txt`?

```text
-rw--w--w- 1 mvale catalog 7771 Jun  2 12:22 notices.txt
```

- **A.** Read and write
- **B.** Write only
- **C.** Read, write and execute
- **D.** Write and execute

## Problem 4

What can an account that neither owns the file nor belongs to group `catalog` do to `label-printer`?

```text
-rwxr-x--- 1 mvale catalog 1035 Oct  9 10:55 label-printer
```

- **A.** Read, write and execute
- **B.** Execute only
- **C.** No access
- **D.** Read and execute

## Problem 5

What can an account that neither owns the file nor belongs to group `archivists` do to `holds.csv`?

```text
-r-------- 1 mvale archivists 1428 Oct 14 20:23 holds.csv
```

- **A.** Execute only
- **B.** No access
- **C.** Read only
- **D.** Read and execute

## Problem 6

What can `mvale`, the file's owner do to `reading-list.txt`?

```text
--wxr-x-wx 1 mvale archivists 9499 Nov 26 09:12 reading-list.txt
```

- **A.** Read only
- **B.** Write and execute
- **C.** Read and execute
- **D.** Read, write and execute

## Problem 7

Which accounts can run `count-seats`?

```text
-r---wx-wx 1 mvale staff 6504 Nov 23 12:29 count-seats
```

- **A.** The owner only
- **B.** Group members and other accounts
- **C.** Every account
- **D.** No account

## Problem 8

What can `mvale`, the file's owner do to `renewals.csv`?

```text
-rw--w---- 1 mvale circulation 5558 Apr 23 14:51 renewals.csv
```

- **A.** Read and write
- **B.** Read only
- **C.** No access
- **D.** Write only

## Problem 9

Which accounts can read `hours.txt`?

```text
-rw------- 1 mvale readers 331 Jun 22 14:39 hours.txt
```

- **A.** Every account
- **B.** The owner only
- **C.** Group members and other accounts
- **D.** No account

## Problem 10

What can an account that neither owns the file nor belongs to group `volunteers` do to `label-printer`?

```text
-rw-rw--wx 1 mvale volunteers 3399 Aug 23 20:54 label-printer
```

- **A.** Read, write and execute
- **B.** Execute only
- **C.** Write and execute
- **D.** Read and write

## Problem 11

What can an account in group `volunteers` that does not own the file do to `renew-holds`?

```text
--wx--x--- 1 mvale volunteers 9381 Mar 17 12:42 renew-holds
```

- **A.** No access
- **B.** Read, write and execute
- **C.** Execute only
- **D.** Write and execute

## Problem 12

What can `mvale`, the file's owner do to `overdue-report`?

```text
-rw-r----- 1 mvale readers 3469 Feb 17 13:15 overdue-report
```

- **A.** Read only
- **B.** Read and write
- **C.** No access
- **D.** Execute only
