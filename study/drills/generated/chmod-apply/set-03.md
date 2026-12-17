# Apply chmod to a listing: set 03

Kind `chmod-apply`, seed 3, 12 problems. Framework: LO-5.2.D, EK-5.2.D.4, EK-5.2.D.5, EK-5.2.D.7.

The problems are those of `apcy drills generate --kind chmod-apply --seed 3 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-03-answers.md).

Each problem shows a file's long listing and then one `chmod` command. Apply the command and choose the permission string a new listing would show. Clauses separated by commas apply left to right; `u`, `g`, `o` and `a` name owner, group, others and all three.

## Problem 1

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
-rwx-wx--x 1 mvale archivists 4149 Jul 13 13:29 renew-holds
$ chmod o-rx,u-rx renew-holds
```

- **A.** `--w--wx--x`
- **B.** `--w--wxr-x`
- **C.** `-rwx-wx--x`
- **D.** `--w--wx---`

## Problem 2

Which permission string does `ls -l shelfmark` show after the command?

```text
$ ls -l shelfmark
-rwx-w--w- 1 mvale catalog 1879 Jan 10 09:22 shelfmark
$ chmod o+rw,a-w shelfmark
```

- **A.** `-r-x------`
- **B.** `-rwx-w--w-`
- **C.** `-r-x---r--`
- **D.** `-r-xr-----`

## Problem 3

Which permission string does `ls -l returns.log` show after the command?

```text
$ ls -l returns.log
-r--rw-r-x 1 mvale circulation 6983 Oct 26 19:47 returns.log
$ chmod uo+w,ug-w returns.log
```

- **A.** `-r--rw-r-x`
- **B.** `-r--r--r-x`
- **C.** `-rw-rw-rwx`
- **D.** `-r--r--rwx`

## Problem 4

Which permission string does `ls -l fines.csv` show after the command?

```text
$ ls -l fines.csv
-r-xr----- 1 mvale catalog 7495 Dec  1 12:01 fines.csv
$ chmod u=w fines.csv
```

- **A.** `-rwxr-----`
- **B.** `-r-x-w----`
- **C.** `-r-xr-----`
- **D.** `--w-r-----`

## Problem 5

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
-rwxr-xr-- 1 mvale archivists 2064 Sep 16 17:37 count-seats
$ chmod go-x,o-rx count-seats
```

- **A.** `-rw-r-x---`
- **B.** `-rwxr-x---`
- **C.** `-rwxr-----`
- **D.** `-rwxr-xr--`

## Problem 6

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-rwxr-x--x 1 mvale readers 2615 Sep 20 21:59 overdue-report
$ chmod ug-x overdue-report
```

- **A.** `-rwxr----x`
- **B.** `-rwxr-x--x`
- **C.** `-rw-r-x--x`
- **D.** `-rw-r----x`

## Problem 7

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-rwx------ 1 mvale staff 1632 Oct 22 21:20 overdue-report
$ chmod u-r,ug+x overdue-report
```

- **A.** `--wx--x---`
- **B.** `-rwx------`
- **C.** `-rwx--x---`
- **D.** `--w-------`

## Problem 8

Which permission string does `ls -l label-printer` show after the command?

```text
$ ls -l label-printer
-r----x-w- 1 mvale editors 4193 Apr  8 07:23 label-printer
$ chmod uo+x label-printer
```

- **A.** `-r-x--x-w-`
- **B.** `-r----x-w-`
- **C.** `-r----x-wx`
- **D.** `-r-x--x-wx`

## Problem 9

Which permission string does `ls -l returns.log` show after the command?

```text
$ ls -l returns.log
-rwxr----- 1 mvale catalog 6849 Apr 12 09:22 returns.log
$ chmod g-rw,ug-rw returns.log
```

- **A.** `-rwxr-----`
- **B.** `-rwx------`
- **C.** `-rwxrw----`
- **D.** `---x------`

## Problem 10

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-rw------- 1 mvale tutors 125 Dec 12 09:04 overdue-report
$ chmod g+rx,ug+wx overdue-report
```

- **A.** `-rwxrwx---`
- **B.** `-rwx-wxr-x`
- **C.** `-rwx-wx---`
- **D.** `-rw-------`

## Problem 11

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
-rwxr-x--- 1 mvale volunteers 3612 Nov 25 15:06 count-seats
$ chmod go+rwx count-seats
```

- **A.** `-rwxrwxrwx`
- **B.** `-rwxrwx---`
- **C.** `-rwx------`
- **D.** `-rwxr-x---`

## Problem 12

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
-rw--w--w- 1 mvale volunteers 5040 Oct 12 17:42 renew-holds
$ chmod uo+wx renew-holds
```

- **A.** `-rwx-w--w-`
- **B.** `-rw--w--w-`
- **C.** `-rwx-w--wx`
- **D.** `-r---w----`
