# Who can do what to this file: set 03

Kind `file-access`, seed 3, 12 problems. Framework: LO-5.2.D, EK-5.2.D.1, EK-5.2.D.2, EK-5.2.D.3, EK-5.2.D.4.

The problems are those of `apcy drills generate --kind file-access --seed 3 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-03-answers.md).

Each problem shows one ordinary file in a long listing. An account that owns the file uses the owner triplet only; otherwise a member of the file's group uses the group triplet; everyone else uses the last triplet. Rights from different classes never add together. Execute on a program means running it.

## Problem 1

Which accounts can read `renew-holds`?

```text
-r-------- 1 mvale editors 8810 Nov  5 21:17 renew-holds
```

- **A.** Group members and other accounts
- **B.** The owner only
- **C.** No account
- **D.** Every account

## Problem 2

What can `mvale`, the file's owner do to `reading-list.txt`?

```text
-r-xr--r-- 1 mvale circulation 1322 Dec 27 08:57 reading-list.txt
```

- **A.** Read only
- **B.** Read and execute
- **C.** Write and execute
- **D.** Read, write and execute

## Problem 3

Which accounts can read `fines.csv`?

```text
-rw------- 1 mvale volunteers 4638 Sep 18 08:48 fines.csv
```

- **A.** The owner only
- **B.** Group members and other accounts
- **C.** Every account
- **D.** No account

## Problem 4

What can an account in group `circulation` that does not own the file do to `overdue-report`?

```text
-rwx-w--w- 1 mvale circulation 6191 Sep  4 16:15 overdue-report
```

- **A.** Execute only
- **B.** Read and write
- **C.** Read, write and execute
- **D.** Write only

## Problem 5

What can an account in group `staff` that does not own the file do to `renew-holds`?

```text
-rw-rw-r-- 1 mvale staff 3046 Jun  9 17:12 renew-holds
```

- **A.** Write only
- **B.** Read and write
- **C.** Write and execute
- **D.** Read only

## Problem 6

Which accounts can read `count-seats`?

```text
-rwx------ 1 mvale tutors 2627 Nov 11 16:52 count-seats
```

- **A.** Group members and other accounts
- **B.** No account
- **C.** The owner only
- **D.** Every account

## Problem 7

What can an account in group `volunteers` that does not own the file do to `reading-list.txt`?

```text
-r--r----- 1 mvale volunteers 1295 Sep 11 11:28 reading-list.txt
```

- **A.** Execute only
- **B.** Write only
- **C.** No access
- **D.** Read only

## Problem 8

Which accounts can read `overdue-report`?

```text
-rwxr----- 1 mvale circulation 5150 Jun 17 11:51 overdue-report
```

- **A.** The owner and group members
- **B.** No account
- **C.** Every account
- **D.** Other accounts only

## Problem 9

What can an account that neither owns the file nor belongs to group `readers` do to `label-printer`?

```text
--w--wx--x 1 mvale readers 2312 Aug 24 17:27 label-printer
```

- **A.** Write and execute
- **B.** Read, write and execute
- **C.** Execute only
- **D.** Write only

## Problem 10

Which accounts can change `label-printer`?

```text
-------rw- 1 mvale catalog 6271 Jan 25 09:03 label-printer
```

- **A.** No account
- **B.** Every account
- **C.** The owner and group members
- **D.** Other accounts only

## Problem 11

Which accounts can change `reading-list.txt`?

```text
-rw------- 1 mvale editors 5119 Dec 28 21:57 reading-list.txt
```

- **A.** Group members and other accounts
- **B.** The owner only
- **C.** No account
- **D.** Every account

## Problem 12

Which accounts can read `holds.csv`?

```text
-r--r----- 1 mvale staff 5066 Sep  4 10:07 holds.csv
```

- **A.** Other accounts only
- **B.** The owner and group members
- **C.** No account
- **D.** Every account
