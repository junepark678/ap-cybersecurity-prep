# Who can do what to this file: set 09

Kind `file-access`, seed 9, 12 problems. Framework: LO-5.2.D, EK-5.2.D.1, EK-5.2.D.2, EK-5.2.D.3, EK-5.2.D.4.

The problems are those of `apcy drills generate --kind file-access --seed 9 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-09-answers.md).

Each problem shows one ordinary file in a long listing. An account that owns the file uses the owner triplet only; otherwise a member of the file's group uses the group triplet; everyone else uses the last triplet. Rights from different classes never add together. Execute on a program means running it.

## Problem 1

What can an account that neither owns the file nor belongs to group `readers` do to `hours.txt`?

```text
-rwxr----- 1 mvale readers 5735 Oct 13 08:49 hours.txt
```

- **A.** Read only
- **B.** Read, write and execute
- **C.** No access
- **D.** Read and write

## Problem 2

What can `mvale`, the file's owner do to `shelfmark`?

```text
-r--r----- 1 mvale circulation 9771 Apr 11 19:33 shelfmark
```

- **A.** Read only
- **B.** Read, write and execute
- **C.** Write and execute
- **D.** No access

## Problem 3

Which accounts can read `cuecard`?

```text
-rw--w---- 1 mvale circulation 7605 Jul  5 12:05 cuecard
```

- **A.** Every account
- **B.** No account
- **C.** The owner only
- **D.** Group members and other accounts

## Problem 4

What can an account that neither owns the file nor belongs to group `tutors` do to `overdue-report`?

```text
-rwx--xr-x 1 mvale tutors 1441 Dec  1 10:40 overdue-report
```

- **A.** Read, write and execute
- **B.** Execute only
- **C.** Read and execute
- **D.** Write and execute

## Problem 5

What can `mvale`, the file's owner do to `shelfmark`?

```text
-rw------- 1 mvale tutors 148 Mar 10 09:09 shelfmark
```

- **A.** No access
- **B.** Write only
- **C.** Read and write
- **D.** Execute only

## Problem 6

What can an account in group `catalog` that does not own the file do to `overdue-report`?

```text
-rw------- 1 mvale catalog 8925 Feb  5 15:07 overdue-report
```

- **A.** Read and write
- **B.** Write only
- **C.** Read and execute
- **D.** No access

## Problem 7

What can an account in group `volunteers` that does not own the file do to `notices.txt`?

```text
-r--r----- 1 mvale volunteers 6302 Mar 28 16:18 notices.txt
```

- **A.** No access
- **B.** Read only
- **C.** Write and execute
- **D.** Read, write and execute

## Problem 8

What can an account in group `volunteers` that does not own the file do to `hours.txt`?

```text
-r-xr----- 1 mvale volunteers 5044 Apr  8 18:53 hours.txt
```

- **A.** No access
- **B.** Read and execute
- **C.** Read only
- **D.** Read and write

## Problem 9

What can `mvale`, the file's owner do to `holds.csv`?

```text
-rw--w--w- 1 mvale archivists 8328 Oct  7 07:11 holds.csv
```

- **A.** Read and write
- **B.** Write only
- **C.** No access
- **D.** Write and execute

## Problem 10

What can an account in group `staff` that does not own the file do to `count-seats`?

```text
-rwx-wx--x 1 mvale staff 7676 Sep 10 11:24 count-seats
```

- **A.** Execute only
- **B.** Read and execute
- **C.** Write and execute
- **D.** Read, write and execute

## Problem 11

What can `mvale`, the file's owner do to `reading-list.txt`?

```text
-rwxrwx--- 1 mvale staff 3544 Feb 16 16:51 reading-list.txt
```

- **A.** No access
- **B.** Execute only
- **C.** Read only
- **D.** Read, write and execute

## Problem 12

What can an account that neither owns the file nor belongs to group `catalog` do to `returns.log`?

```text
-r--r----- 1 mvale catalog 8209 May 18 08:59 returns.log
```

- **A.** No access
- **B.** Read and execute
- **C.** Read only
- **D.** Execute only
