# Apply chmod to a listing: set 09

Kind `chmod-apply`, seed 9, 12 problems. Framework: LO-5.2.D, EK-5.2.D.4, EK-5.2.D.5, EK-5.2.D.7.

The problems are those of `apcy drills generate --kind chmod-apply --seed 9 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-09-answers.md).

Each problem shows a file's long listing and then one `chmod` command. Apply the command and choose the permission string a new listing would show. Clauses separated by commas apply left to right; `u`, `g`, `o` and `a` name owner, group, others and all three.

## Problem 1

Which permission string does `ls -l label-printer` show after the command?

```text
$ ls -l label-printer
-rwxrw---x 1 mvale readers 9387 Sep 23 16:40 label-printer
$ chmod ug+x label-printer
```

- **A.** `---xrwxrwx`
- **B.** `-rwxrwx--x`
- **C.** `-rw-rw---x`
- **D.** `-rwxrw---x`

## Problem 2

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-rw-r--r-- 1 mvale circulation 7762 Dec 15 11:31 overdue-report
$ chmod ug+x overdue-report
```

- **A.** `-rwxr-xr--`
- **B.** `-rw-r-xr--`
- **C.** `-rw-r--r--`
- **D.** `-rwxr--r--`

## Problem 3

Which permission string does `ls -l hours.txt` show after the command?

```text
$ ls -l hours.txt
--wxr-x-w- 1 mvale volunteers 9622 Nov  4 09:49 hours.txt
$ chmod g=r,u=r hours.txt
```

- **A.** `--wxr-x-w-`
- **B.** `-r--r---w-`
- **C.** `-r--r-x-w-`
- **D.** `-r--r-xr--`

## Problem 4

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
-rwxrw-rw- 1 mvale catalog 6276 Aug  7 10:09 renew-holds
$ chmod go-r,uo+wx renew-holds
```

- **A.** `--wxrw-rwx`
- **B.** `-rwxrw-rwx`
- **C.** `-rwx-w--wx`
- **D.** `-rwxrw-rw-`

## Problem 5

Which permission string does `ls -l shelfmark` show after the command?

```text
$ ls -l shelfmark
-rwx------ 1 mvale staff 6969 Jan  5 19:26 shelfmark
$ chmod ug-r shelfmark
```

- **A.** `--wx------`
- **B.** `--------wx`
- **C.** `-rwxr-----`
- **D.** `-rwx------`

## Problem 6

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
-rw-rw--w- 1 mvale staff 1561 Jun 26 18:07 renew-holds
$ chmod go+wx renew-holds
```

- **A.** `-rw-rw--w-`
- **B.** `-rwxrw--w-`
- **C.** `-rw-r-----`
- **D.** `-rw-rwx-wx`

## Problem 7

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
---xrw---x 1 mvale tutors 6367 Mar  4 13:58 count-seats
$ chmod o+rx count-seats
```

- **A.** `---xrw-r-x`
- **B.** `-r-xrw---x`
- **C.** `---xrw----`
- **D.** `---xrw---x`

## Problem 8

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
-rw------- 1 mvale archivists 3448 Oct 16 16:58 count-seats
$ chmod ug=wx,a-rwx count-seats
```

- **A.** `-rw-------`
- **B.** `-----wx---`
- **C.** `----------`
- **D.** `-rwxrwxrwx`

## Problem 9

Which permission string does `ls -l fines.csv` show after the command?

```text
$ ls -l fines.csv
-rw------- 1 mvale archivists 4366 Dec  8 07:02 fines.csv
$ chmod g+rw fines.csv
```

- **A.** `-rw-rw-rw-`
- **B.** `-rw-rw----`
- **C.** `-rw----rw-`
- **D.** `-rw-------`

## Problem 10

Which permission string does `ls -l intake-notes.txt` show after the command?

```text
$ ls -l intake-notes.txt
-rwx------ 1 mvale readers 6630 Feb  7 12:04 intake-notes.txt
$ chmod uo-r intake-notes.txt
```

- **A.** `--wx------`
- **B.** `-rwx---r--`
- **C.** `-rwx------`
- **D.** `--------wx`

## Problem 11

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
-r-------- 1 mvale staff 4936 Jul 18 08:34 count-seats
$ chmod go=x,a-rw count-seats
```

- **A.** `------x--x`
- **B.** `-r--------`
- **C.** `---x------`
- **D.** `------x---`

## Problem 12

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-r-------- 1 mvale archivists 8151 Mar 26 10:44 overdue-report
$ chmod a-r overdue-report
```

- **A.** `----------`
- **B.** `-r--r--r--`
- **C.** `---x------`
- **D.** `-r--------`
