# Apply chmod to a listing: set 02

Kind `chmod-apply`, seed 2, 12 problems. Framework: LO-5.2.D, EK-5.2.D.4, EK-5.2.D.5, EK-5.2.D.7.

The problems are those of `apcy drills generate --kind chmod-apply --seed 2 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-02-answers.md).

Each problem shows a file's long listing and then one `chmod` command. Apply the command and choose the permission string a new listing would show. Clauses separated by commas apply left to right; `u`, `g`, `o` and `a` name owner, group, others and all three.

## Problem 1

Which permission string does `ls -l fines.csv` show after the command?

```text
$ ls -l fines.csv
-r--r----- 1 mvale editors 8865 Dec  4 09:07 fines.csv
$ chmod u+w,g-r fines.csv
```

- **A.** `-rw-------`
- **B.** `-r--------`
- **C.** `-r---w----`
- **D.** `-r--r-----`

## Problem 2

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-r-xr-xr-x 1 mvale volunteers 5677 Jun 23 07:59 overdue-report
$ chmod ug-wx overdue-report
```

- **A.** `-r--r--r-x`
- **B.** `-r-xr-xr-x`
- **C.** `-r--r-xr-x`
- **D.** `-rwxrwxr-x`

## Problem 3

Which permission string does `ls -l holds.csv` show after the command?

```text
$ ls -l holds.csv
-r--rw---x 1 mvale readers 3958 Jun 21 17:05 holds.csv
$ chmod g-rw holds.csv
```

- **A.** `---------x`
- **B.** `-r--rw---x`
- **C.** `----rw---x`
- **D.** `-r-------x`

## Problem 4

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
-rw-rw---- 1 mvale readers 9190 Dec 13 17:09 renew-holds
$ chmod go-rx renew-holds
```

- **A.** `--w-rw----`
- **B.** `-rw--w----`
- **C.** `-rw-rwxr-x`
- **D.** `-rw-rw----`

## Problem 5

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
-r-xrw--w- 1 mvale staff 7309 May 23 13:28 count-seats
$ chmod a-x count-seats
```

- **A.** `--w-rw-r--`
- **B.** `-r-xrw--w-`
- **C.** `-r--rw--w-`
- **D.** `-r-xrwx-wx`

## Problem 6

Which permission string does `ls -l notices.txt` show after the command?

```text
$ ls -l notices.txt
-rw--w--w- 1 mvale archivists 9412 Mar 25 20:16 notices.txt
$ chmod ug-w,u-r notices.txt
```

- **A.** `--w--w--w-`
- **B.** `--------w-`
- **C.** `-rw--w--w-`
- **D.** `-----w--w-`

## Problem 7

Which permission string does `ls -l reading-list.txt` show after the command?

```text
$ ls -l reading-list.txt
-rw-rw---- 1 mvale readers 4750 Mar  3 07:08 reading-list.txt
$ chmod g-r reading-list.txt
```

- **A.** `--w-rw----`
- **B.** `-rw-rw----`
- **C.** `-rw--w----`
- **D.** `--w--w----`

## Problem 8

Which permission string does `ls -l returns.log` show after the command?

```text
$ ls -l returns.log
--w---xr-x 1 mvale circulation 9163 Jun  5 13:24 returns.log
$ chmod o-rw returns.log
```

- **A.** `--w---xrwx`
- **B.** `--w---xr-x`
- **C.** `--w---x--x`
- **D.** `------xr-x`

## Problem 9

Which permission string does `ls -l renewals.csv` show after the command?

```text
$ ls -l renewals.csv
-rw------- 1 mvale tutors 8477 Mar 28 09:53 renewals.csv
$ chmod ug-r renewals.csv
```

- **A.** `--w-------`
- **B.** `-rw-------`
- **C.** `-rw-r-----`
- **D.** `--------w-`

## Problem 10

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
-r--r--r-- 1 mvale archivists 3374 Nov  1 17:13 renew-holds
$ chmod g+rw,a-rwx renew-holds
```

- **A.** `----rw-r--`
- **B.** `-rwxrwxrwx`
- **C.** `----------`
- **D.** `-r--r--r--`

## Problem 11

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
-rw--w--w- 1 mvale tutors 3206 Aug 25 17:44 renew-holds
$ chmod g-rwx renew-holds
```

- **A.** `-rw-rwx-w-`
- **B.** `-----w--w-`
- **C.** `-rw-----w-`
- **D.** `-rw--w--w-`

## Problem 12

Which permission string does `ls -l label-printer` show after the command?

```text
$ ls -l label-printer
-r--r--r-- 1 mvale editors 6426 Jan  6 16:54 label-printer
$ chmod ug=rwx label-printer
```

- **A.** `-r--r--r--`
- **B.** `-rwxrwxr--`
- **C.** `-rwxr--r--`
- **D.** `-r--rwxr--`
