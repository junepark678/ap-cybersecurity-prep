# Apply chmod to a listing: set 06

Kind `chmod-apply`, seed 6, 12 problems. Framework: LO-5.2.D, EK-5.2.D.4, EK-5.2.D.5, EK-5.2.D.7.

The problems are those of `apcy drills generate --kind chmod-apply --seed 6 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-06-answers.md).

Each problem shows a file's long listing and then one `chmod` command. Apply the command and choose the permission string a new listing would show. Clauses separated by commas apply left to right; `u`, `g`, `o` and `a` name owner, group, others and all three.

## Problem 1

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-rwx-wx--x 1 mvale archivists 8443 Aug  6 12:11 overdue-report
$ chmod a-rwx overdue-report
```

- **A.** `----------`
- **B.** `-rwxrwxrwx`
- **C.** `-----wx--x`
- **D.** `-rwx-wx--x`

## Problem 2

Which permission string does `ls -l shelfmark` show after the command?

```text
$ ls -l shelfmark
-rwxrw---- 1 mvale archivists 8643 Apr 16 13:12 shelfmark
$ chmod ug-rw shelfmark
```

- **A.** `---xrw----`
- **B.** `---x------`
- **C.** `-rwxrw----`
- **D.** `-rwx------`

## Problem 3

Which permission string does `ls -l label-printer` show after the command?

```text
$ ls -l label-printer
-rw-r--r-- 1 mvale volunteers 758 Apr 25 19:14 label-printer
$ chmod uo-r label-printer
```

- **A.** `-rw-r--r--`
- **B.** `--w-r-----`
- **C.** `-rw----r--`
- **D.** `--w-r--r--`

## Problem 4

Which permission string does `ls -l holds.csv` show after the command?

```text
$ ls -l holds.csv
-r-x-w-r-x 1 mvale editors 7665 Jan 22 20:10 holds.csv
$ chmod ug-r holds.csv
```

- **A.** `-r-xrw-r-x`
- **B.** `---x-w-r-x`
- **C.** `-r-x-w-r-x`
- **D.** `-r-x-w---x`

## Problem 5

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-r--r----- 1 mvale circulation 9396 Feb 12 17:55 overdue-report
$ chmod uo=x overdue-report
```

- **A.** `-r--r-----`
- **B.** `---xr-----`
- **C.** `---xr----x`
- **D.** `-r-xr----x`

## Problem 6

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-rwx--x--x 1 mvale archivists 9655 Feb 27 08:41 overdue-report
$ chmod o+rwx overdue-report
```

- **A.** `-rwx--x---`
- **B.** `-rwx--xrwx`
- **C.** `-rwx--x--x`
- **D.** `-rwxrwx--x`

## Problem 7

Which permission string does `ls -l hours.txt` show after the command?

```text
$ ls -l hours.txt
---x-w-r-x 1 mvale circulation 2625 Aug 20 12:50 hours.txt
$ chmod go-r hours.txt
```

- **A.** `-r---w-r--`
- **B.** `---x-w---x`
- **C.** `---x-w-r-x`
- **D.** `---xrw-r-x`

## Problem 8

Which permission string does `ls -l label-printer` show after the command?

```text
$ ls -l label-printer
-rw-r--r-- 1 mvale readers 7169 Jan 26 21:32 label-printer
$ chmod go+rw,a-rwx label-printer
```

- **A.** `----rw-rw-`
- **B.** `-rwxrwxrwx`
- **C.** `-rw-r--r--`
- **D.** `----------`

## Problem 9

Which permission string does `ls -l notices.txt` show after the command?

```text
$ ls -l notices.txt
-r--r----- 1 mvale archivists 6537 Jan 10 18:44 notices.txt
$ chmod o=rw notices.txt
```

- **A.** `-r--r--rw-`
- **B.** `-r--r-----`
- **C.** `-rw-r-----`
- **D.** `-r--rw----`

## Problem 10

Which permission string does `ls -l returns.log` show after the command?

```text
$ ls -l returns.log
-rw------- 1 mvale catalog 7274 Apr 17 07:35 returns.log
$ chmod a-r returns.log
```

- **A.** `--w-------`
- **B.** `--------w-`
- **C.** `-rw-r--r--`
- **D.** `-rw-------`

## Problem 11

Which permission string does `ls -l hours.txt` show after the command?

```text
$ ls -l hours.txt
-rwxr-xr-x 1 mvale tutors 2668 Dec 20 16:48 hours.txt
$ chmod a-rw,o=rw hours.txt
```

- **A.** `-rwxr-xr-x`
- **B.** `---xr-xrw-`
- **C.** `-rwxrwxrw-`
- **D.** `---x--xrw-`

## Problem 12

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
-rwxr-x--x 1 mvale archivists 4649 Nov 26 17:19 count-seats
$ chmod g-wx,a+r count-seats
```

- **A.** `-r--r-xr-x`
- **B.** `-rwxr--r-x`
- **C.** `-rwxr-x--x`
- **D.** `-rwxrwxr-x`
