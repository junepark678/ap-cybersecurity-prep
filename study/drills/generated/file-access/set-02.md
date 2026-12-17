# Who can do what to this file: set 02

Kind `file-access`, seed 2, 12 problems. Framework: LO-5.2.D, EK-5.2.D.1, EK-5.2.D.2, EK-5.2.D.3, EK-5.2.D.4.

The problems are those of `apcy drills generate --kind file-access --seed 2 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-02-answers.md).

Each problem shows one ordinary file in a long listing. An account that owns the file uses the owner triplet only; otherwise a member of the file's group uses the group triplet; everyone else uses the last triplet. Rights from different classes never add together. Execute on a program means running it.

## Problem 1

What can an account in group `readers` that does not own the file do to `overdue-report`?

```text
-rw-r----- 1 mvale readers 7109 Nov 28 19:21 overdue-report
```

- **A.** Read and write
- **B.** Read only
- **C.** No access
- **D.** Read and execute

## Problem 2

What can `mvale`, the file's owner do to `overdue-report`?

```text
-r--r-xr-x 1 mvale catalog 7870 Apr 24 12:03 overdue-report
```

- **A.** Read only
- **B.** Write only
- **C.** Execute only
- **D.** Read and execute

## Problem 3

What can an account in group `tutors` that does not own the file do to `hours.txt`?

```text
-rwxrwx--x 1 mvale tutors 2220 Mar 23 15:31 hours.txt
```

- **A.** Execute only
- **B.** Read, write and execute
- **C.** Write and execute
- **D.** No access

## Problem 4

Which accounts can read `overdue-report`?

```text
-r-x--x--x 1 mvale catalog 3491 Jan  1 07:29 overdue-report
```

- **A.** Every account
- **B.** The owner only
- **C.** Group members and other accounts
- **D.** No account

## Problem 5

What can `mvale`, the file's owner do to `overdue-report`?

```text
-rw--wxrwx 1 mvale catalog 7521 Jul  8 07:46 overdue-report
```

- **A.** Execute only
- **B.** Read, write and execute
- **C.** Read and write
- **D.** Write and execute

## Problem 6

Which accounts can run `overdue-report`?

```text
-rwxrwxr-- 1 mvale catalog 5491 Apr  8 19:20 overdue-report
```

- **A.** The owner and group members
- **B.** Every account
- **C.** No account
- **D.** Other accounts only

## Problem 7

Which accounts can read `hours.txt`?

```text
---xr----x 1 mvale tutors 1802 Mar  6 12:49 hours.txt
```

- **A.** Group members only
- **B.** No account
- **C.** The owner and other accounts
- **D.** Every account

## Problem 8

What can an account that neither owns the file nor belongs to group `readers` do to `hours.txt`?

```text
-rw--w---- 1 mvale readers 6352 Jan 22 15:19 hours.txt
```

- **A.** No access
- **B.** Read and execute
- **C.** Write only
- **D.** Read and write

## Problem 9

What can `mvale`, the file's owner do to `reading-list.txt`?

```text
-r-x--x--x 1 mvale editors 6770 Jul  1 21:48 reading-list.txt
```

- **A.** Execute only
- **B.** Read and write
- **C.** Read and execute
- **D.** Write and execute

## Problem 10

What can `mvale`, the file's owner do to `hours.txt`?

```text
----rw-r-x 1 mvale volunteers 2053 Jun 25 10:03 hours.txt
```

- **A.** No access
- **B.** Read, write and execute
- **C.** Read and execute
- **D.** Read and write

## Problem 11

What can an account in group `circulation` that does not own the file do to `overdue-report`?

```text
--w--wx-w- 1 mvale circulation 4290 Jan 19 20:24 overdue-report
```

- **A.** Read, write and execute
- **B.** No access
- **C.** Write only
- **D.** Write and execute

## Problem 12

What can `mvale`, the file's owner do to `fines.csv`?

```text
-r-xr----- 1 mvale readers 8842 Apr 21 21:06 fines.csv
```

- **A.** Read and execute
- **B.** No access
- **C.** Read only
- **D.** Read and write
