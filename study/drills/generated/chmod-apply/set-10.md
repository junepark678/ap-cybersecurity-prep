# Apply chmod to a listing: set 10

Kind `chmod-apply`, seed 10, 12 problems. Framework: LO-5.2.D, EK-5.2.D.4, EK-5.2.D.5, EK-5.2.D.7.

The problems are those of `apcy drills generate --kind chmod-apply --seed 10 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-10-answers.md).

Each problem shows a file's long listing and then one `chmod` command. Apply the command and choose the permission string a new listing would show. Clauses separated by commas apply left to right; `u`, `g`, `o` and `a` name owner, group, others and all three.

## Problem 1

Which permission string does `ls -l label-printer` show after the command?

```text
$ ls -l label-printer
-r---wxr-- 1 mvale archivists 3287 Feb 13 08:13 label-printer
$ chmod u-rw label-printer
```

- **A.** `-rw--wxr--`
- **B.** `-r---wxr--`
- **C.** `-r----xr--`
- **D.** `-----wxr--`

## Problem 2

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-rw--w---- 1 mvale staff 7412 Jul 24 10:32 overdue-report
$ chmod a+x overdue-report
```

- **A.** `-rwx-w----`
- **B.** `-rw--w----`
- **C.** `-rwx-wx--x`
- **D.** `-rw--wx---`

## Problem 3

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
-rw------- 1 mvale readers 2299 Feb  6 15:44 renew-holds
$ chmod ug-rx,go+rwx renew-holds
```

- **A.** `--w-rwxrwx`
- **B.** `-rwxrwxrwx`
- **C.** `-rw-------`
- **D.** `-rw-rwxrwx`

## Problem 4

Which permission string does `ls -l cuecard` show after the command?

```text
$ ls -l cuecard
-rw-r----- 1 mvale editors 1889 Apr 21 10:24 cuecard
$ chmod go+w,g=r cuecard
```

- **A.** `-rw-rw--w-`
- **B.** `-r--rw--w-`
- **C.** `-rw-r---w-`
- **D.** `-rw-r-----`

## Problem 5

Which permission string does `ls -l label-printer` show after the command?

```text
$ ls -l label-printer
-r--r-xrw- 1 mvale tutors 7999 Sep 10 13:56 label-printer
$ chmod go+x label-printer
```

- **A.** `-r--r-xrw-`
- **B.** `-r-xr-xrw-`
- **C.** `-r--r--rw-`
- **D.** `-r--r-xrwx`

## Problem 6

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-rw-r----- 1 mvale readers 2889 Oct  2 08:04 overdue-report
$ chmod ug-wx overdue-report
```

- **A.** `-rwxrwx---`
- **B.** `-rw-r-----`
- **C.** `-r--r-----`
- **D.** `----r--r--`

## Problem 7

Which permission string does `ls -l holds.csv` show after the command?

```text
$ ls -l holds.csv
-rwxr--r-- 1 mvale staff 7164 Apr  1 08:33 holds.csv
$ chmod a=r holds.csv
```

- **A.** `-r--r--r--`
- **B.** `---x--x--x`
- **C.** `-r-xr--r--`
- **D.** `-rwxr--r--`

## Problem 8

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-r-xrwx--x 1 mvale readers 851 May 11 08:13 overdue-report
$ chmod o+rw overdue-report
```

- **A.** `-r-xrwx--x`
- **B.** `-rwxrwxrwx`
- **C.** `-rwxrwx--x`
- **D.** `-r-xrwxrwx`

## Problem 9

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
-rw------- 1 mvale archivists 9601 Dec 13 12:50 count-seats
$ chmod go=rw,go=rx count-seats
```

- **A.** `-rw-r-xr-x`
- **B.** `-rw-------`
- **C.** `-rw-rwxrwx`
- **D.** `-r-xrw-rw-`

## Problem 10

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-rw-rw--w- 1 mvale tutors 8179 Sep 11 21:56 overdue-report
$ chmod go+rx,u=rwx overdue-report
```

- **A.** `-rw-rw--w-`
- **B.** `-rwxrwxrwx`
- **C.** `-rwxrw--w-`
- **D.** `-rwx-w--w-`

## Problem 11

Which permission string does `ls -l fines.csv` show after the command?

```text
$ ls -l fines.csv
-rw------- 1 mvale volunteers 2998 Sep  7 13:05 fines.csv
$ chmod go+r fines.csv
```

- **A.** `-rw-r-----`
- **B.** `-rw-r--r--`
- **C.** `-rw----r--`
- **D.** `-rw-------`

## Problem 12

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-rw------- 1 mvale readers 5642 Sep 21 08:13 overdue-report
$ chmod u-rwx overdue-report
```

- **A.** `---x------`
- **B.** `----------`
- **C.** `-rwx------`
- **D.** `-rw-------`
