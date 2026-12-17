# Apply chmod to a listing: set 08

Kind `chmod-apply`, seed 8, 12 problems. Framework: LO-5.2.D, EK-5.2.D.4, EK-5.2.D.5, EK-5.2.D.7.

The problems are those of `apcy drills generate --kind chmod-apply --seed 8 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-08-answers.md).

Each problem shows a file's long listing and then one `chmod` command. Apply the command and choose the permission string a new listing would show. Clauses separated by commas apply left to right; `u`, `g`, `o` and `a` name owner, group, others and all three.

## Problem 1

Which permission string does `ls -l reading-list.txt` show after the command?

```text
$ ls -l reading-list.txt
-rw-r----- 1 mvale circulation 6150 Jun  5 12:09 reading-list.txt
$ chmod uo+w reading-list.txt
```

- **A.** `-rw-r-----`
- **B.** `-r--r-----`
- **C.** `-rw-r---w-`
- **D.** `-rw-rw----`

## Problem 2

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-rw------- 1 mvale volunteers 6759 Dec 23 15:56 overdue-report
$ chmod a-w overdue-report
```

- **A.** `-------r--`
- **B.** `-rw-------`
- **C.** `-rw--w--w-`
- **D.** `-r--------`

## Problem 3

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
-rw--w---- 1 mvale volunteers 2984 Nov 25 12:56 count-seats
$ chmod go+rwx count-seats
```

- **A.** `-rw-------`
- **B.** `-rwx-w----`
- **C.** `-rw--w----`
- **D.** `-rw-rwxrwx`

## Problem 4

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
-rw-r-xr-x 1 mvale archivists 6095 Jan 16 19:07 count-seats
$ chmod g=rwx count-seats
```

- **A.** `-rw-r-xr-x`
- **B.** `-rw-r-xrwx`
- **C.** `-rwxr-xr-x`
- **D.** `-rw-rwxr-x`

## Problem 5

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
-rw-r--r-- 1 mvale editors 724 Jun 25 10:17 renew-holds
$ chmod g+rwx,ug= renew-holds
```

- **A.** `----rwxr--`
- **B.** `-------rwx`
- **C.** `-------r--`
- **D.** `-rw-r--r--`

## Problem 6

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
-rw-r--r-- 1 mvale archivists 7374 Dec 23 10:58 count-seats
$ chmod ug+rx count-seats
```

- **A.** `--w----r--`
- **B.** `-rw-r--r--`
- **C.** `-rwxr--r--`
- **D.** `-rwxr-xr--`

## Problem 7

Which permission string does `ls -l renewals.csv` show after the command?

```text
$ ls -l renewals.csv
-rw-r----- 1 mvale archivists 216 Oct 15 20:06 renewals.csv
$ chmod a-r renewals.csv
```

- **A.** `--w-------`
- **B.** `-rw-r--r--`
- **C.** `-rw-r-----`
- **D.** `--w-r-----`

## Problem 8

Which permission string does `ls -l returns.log` show after the command?

```text
$ ls -l returns.log
--wx-----x 1 mvale archivists 1527 Mar 13 20:14 returns.log
$ chmod go+rw returns.log
```

- **A.** `-rwx-----x`
- **B.** `--wx-----x`
- **C.** `--wxrw---x`
- **D.** `--wxrw-rwx`

## Problem 9

Which permission string does `ls -l label-printer` show after the command?

```text
$ ls -l label-printer
-r-xr----- 1 mvale editors 5301 Jul 27 10:51 label-printer
$ chmod o+x label-printer
```

- **A.** `-r-xr-x--x`
- **B.** `-r-xr----x`
- **C.** `-r-xr-----`
- **D.** `-r-xr-x---`

## Problem 10

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
-r-xr----- 1 mvale circulation 6258 Jan 26 11:04 renew-holds
$ chmod go+rx,o-r renew-holds
```

- **A.** `-r-x------`
- **B.** `-r-xr-----`
- **C.** `-r-xr-x---`
- **D.** `-r-xr-x--x`

## Problem 11

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-r--r--r-- 1 mvale tutors 255 Jan 19 08:41 overdue-report
$ chmod ug+rx,g+w overdue-report
```

- **A.** `-----w-r--`
- **B.** `-r--r--r--`
- **C.** `-r-xrw-r--`
- **D.** `-r-xrwxr--`

## Problem 12

Which permission string does `ls -l shelfmark` show after the command?

```text
$ ls -l shelfmark
-rwxr--r-- 1 mvale tutors 2018 Jul  2 09:31 shelfmark
$ chmod g+w shelfmark
```

- **A.** `-rwxr--rw-`
- **B.** `-rwxr--r--`
- **C.** `-rwxrw-rw-`
- **D.** `-rwxrw-r--`
