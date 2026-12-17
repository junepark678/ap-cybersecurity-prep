# Who can do what to this file: set 10

Kind `file-access`, seed 10, 12 problems. Framework: LO-5.2.D, EK-5.2.D.1, EK-5.2.D.2, EK-5.2.D.3, EK-5.2.D.4.

The problems are those of `apcy drills generate --kind file-access --seed 10 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-10-answers.md).

Each problem shows one ordinary file in a long listing. An account that owns the file uses the owner triplet only; otherwise a member of the file's group uses the group triplet; everyone else uses the last triplet. Rights from different classes never add together. Execute on a program means running it.

## Problem 1

What can `mvale`, the file's owner do to `overdue-report`?

```text
--w-rw--wx 1 mvale editors 268 Aug  9 11:38 overdue-report
```

- **A.** Write and execute
- **B.** Read, write and execute
- **C.** Write only
- **D.** Read and write

## Problem 2

Which accounts can read `reading-list.txt`?

```text
-rw-r----- 1 mvale volunteers 8217 May  3 09:43 reading-list.txt
```

- **A.** The owner and group members
- **B.** Other accounts only
- **C.** Every account
- **D.** No account

## Problem 3

What can an account that neither owns the file nor belongs to group `circulation` do to `label-printer`?

```text
-rw------- 1 mvale circulation 6078 Nov 25 15:59 label-printer
```

- **A.** No access
- **B.** Read and write
- **C.** Write and execute
- **D.** Read, write and execute

## Problem 4

What can an account that neither owns the file nor belongs to group `circulation` do to `notices.txt`?

```text
-rw-rwxr-x 1 mvale circulation 8748 Nov 16 17:45 notices.txt
```

- **A.** Read and execute
- **B.** Read, write and execute
- **C.** Read only
- **D.** Read and write

## Problem 5

What can an account in group `readers` that does not own the file do to `shelfmark`?

```text
-r-x--x--- 1 mvale readers 5364 Nov 15 12:16 shelfmark
```

- **A.** No access
- **B.** Read and execute
- **C.** Read only
- **D.** Execute only

## Problem 6

What can `mvale`, the file's owner do to `intake-notes.txt`?

```text
-rw-r----- 1 mvale catalog 3399 Sep  3 14:20 intake-notes.txt
```

- **A.** No access
- **B.** Read and write
- **C.** Read and execute
- **D.** Read only

## Problem 7

What can an account in group `archivists` that does not own the file do to `renew-holds`?

```text
-rw-rw--w- 1 mvale archivists 4655 Sep 26 15:29 renew-holds
```

- **A.** Write only
- **B.** Write and execute
- **C.** Read, write and execute
- **D.** Read and write

## Problem 8

Which accounts can run `label-printer`?

```text
-r-x------ 1 mvale editors 1313 Oct 26 16:18 label-printer
```

- **A.** Every account
- **B.** No account
- **C.** Group members and other accounts
- **D.** The owner only

## Problem 9

What can `mvale`, the file's owner do to `overdue-report`?

```text
---xrwxr-- 1 mvale tutors 9257 Feb  4 08:42 overdue-report
```

- **A.** Read, write and execute
- **B.** Write and execute
- **C.** Execute only
- **D.** Read only

## Problem 10

What can an account that neither owns the file nor belongs to group `readers` do to `renew-holds`?

```text
-rwxrw-r-- 1 mvale readers 5866 Apr 14 16:07 renew-holds
```

- **A.** Read, write and execute
- **B.** Write only
- **C.** Read and write
- **D.** Read only

## Problem 11

What can an account that neither owns the file nor belongs to group `catalog` do to `cuecard`?

```text
-r-------- 1 mvale catalog 787 Dec 19 20:31 cuecard
```

- **A.** No access
- **B.** Read only
- **C.** Read, write and execute
- **D.** Read and write

## Problem 12

What can an account in group `editors` that does not own the file do to `label-printer`?

```text
-rw-rw--w- 1 mvale editors 8939 Jul 25 12:26 label-printer
```

- **A.** Execute only
- **B.** No access
- **C.** Write only
- **D.** Read and write
