# Apply chmod to a listing: set 04

Kind `chmod-apply`, seed 4, 12 problems. Framework: LO-5.2.D, EK-5.2.D.4, EK-5.2.D.5, EK-5.2.D.7.

The problems are those of `apcy drills generate --kind chmod-apply --seed 4 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-04-answers.md).

Each problem shows a file's long listing and then one `chmod` command. Apply the command and choose the permission string a new listing would show. Clauses separated by commas apply left to right; `u`, `g`, `o` and `a` name owner, group, others and all three.

## Problem 1

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
----rwxrw- 1 mvale tutors 1512 Dec  6 17:28 renew-holds
$ chmod uo-rx,u=w renew-holds
```

- **A.** `--w-rwxrw-`
- **B.** `----rwxrw-`
- **C.** `--w-rwxrwx`
- **D.** `--w-rwx-w-`

## Problem 2

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
--w-----w- 1 mvale circulation 6709 Jul 13 14:23 overdue-report
$ chmod u+rx overdue-report
```

- **A.** `-rwx----w-`
- **B.** `--w-----w-`
- **C.** `--w-r-x-w-`
- **D.** `--w----rwx`

## Problem 3

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
-r-x------ 1 mvale readers 3771 Nov 19 09:48 count-seats
$ chmod go=x count-seats
```

- **A.** `---x------`
- **B.** `-r-x--x--x`
- **C.** `-r-x------`
- **D.** `-r-x--x---`

## Problem 4

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
-rw------- 1 mvale tutors 8184 Apr 18 15:15 count-seats
$ chmod o+rwx count-seats
```

- **A.** `-rwx------`
- **B.** `-rw-rwx---`
- **C.** `-rw----rwx`
- **D.** `-rw-------`

## Problem 5

Which permission string does `ls -l label-printer` show after the command?

```text
$ ls -l label-printer
-rwx--x--x 1 mvale editors 1910 Oct 11 13:41 label-printer
$ chmod a-wx,ug+rw label-printer
```

- **A.** `-rw-rwx--x`
- **B.** `-rwx--x--x`
- **C.** `-rw-rw----`
- **D.** `-rwxrwx-wx`

## Problem 6

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
-r-------- 1 mvale circulation 4321 Feb 28 11:20 count-seats
$ chmod o+x count-seats
```

- **A.** `-r-------x`
- **B.** `-r----x---`
- **C.** `-r--------`
- **D.** `-r-x------`

## Problem 7

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-rw--w--w- 1 mvale readers 1858 Feb 26 10:42 overdue-report
$ chmod uo+wx overdue-report
```

- **A.** `-r---w----`
- **B.** `-rwx-w--wx`
- **C.** `-rwx-w--w-`
- **D.** `-rw--w--w-`

## Problem 8

Which permission string does `ls -l renewals.csv` show after the command?

```text
$ ls -l renewals.csv
-rwxrwx--x 1 mvale circulation 2236 Aug 10 11:47 renewals.csv
$ chmod go+rw renewals.csv
```

- **A.** `-rwxrwx--x`
- **B.** `-rwxrwxrwx`
- **C.** `-rwx--x--x`
- **D.** `-rw-rwxrwx`

## Problem 9

Which permission string does `ls -l label-printer` show after the command?

```text
$ ls -l label-printer
-rwxrw-rw- 1 mvale readers 5609 Aug  2 07:43 label-printer
$ chmod ug-rw label-printer
```

- **A.** `---xrw-rw-`
- **B.** `---x---rw-`
- **C.** `-rwx---rw-`
- **D.** `-rwxrw-rw-`

## Problem 10

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
-rwxrwxrwx 1 mvale tutors 7990 Feb 20 16:58 count-seats
$ chmod u-w,go=wx count-seats
```

- **A.** `-rwxrwxrwx`
- **B.** `-r-x-wx-wx`
- **C.** `-r-xrwxrwx`
- **D.** `-rwx-wx-wx`

## Problem 11

Which permission string does `ls -l label-printer` show after the command?

```text
$ ls -l label-printer
-r-------- 1 mvale staff 2329 Aug 17 11:19 label-printer
$ chmod go+wx,uo-x label-printer
```

- **A.** `-r--------`
- **B.** `-r---wx-w-`
- **C.** `-r---wx---`
- **D.** `-rw-------`

## Problem 12

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
---x-wx--- 1 mvale catalog 7397 Mar  2 07:32 renew-holds
$ chmod u+rwx renew-holds
```

- **A.** `---x-wx---`
- **B.** `-rwx-wx---`
- **C.** `-----wx---`
- **D.** `---xrwx---`
