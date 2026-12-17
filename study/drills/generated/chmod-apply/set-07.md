# Apply chmod to a listing: set 07

Kind `chmod-apply`, seed 7, 12 problems. Framework: LO-5.2.D, EK-5.2.D.4, EK-5.2.D.5, EK-5.2.D.7.

The problems are those of `apcy drills generate --kind chmod-apply --seed 7 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-07-answers.md).

Each problem shows a file's long listing and then one `chmod` command. Apply the command and choose the permission string a new listing would show. Clauses separated by commas apply left to right; `u`, `g`, `o` and `a` name owner, group, others and all three.

## Problem 1

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
--w-r-x--- 1 mvale circulation 9413 Apr 25 07:50 count-seats
$ chmod go=x,o+rwx count-seats
```

- **A.** `--w-r-xrwx`
- **B.** `---xr-xrwx`
- **C.** `--w---xrwx`
- **D.** `--w-r-x---`

## Problem 2

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-r--r--r-- 1 mvale archivists 6884 Jul  1 11:23 overdue-report
$ chmod uo+x,uo-rx overdue-report
```

- **A.** `-r-xr--r-x`
- **B.** `----r-----`
- **C.** `-r--r--r--`
- **D.** `----r-x---`

## Problem 3

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-rwx--x--- 1 mvale readers 1104 Aug  4 13:34 overdue-report
$ chmod o=x,uo-r overdue-report
```

- **A.** `---x--x---`
- **B.** `--wx--x--x`
- **C.** `-rwx--x---`
- **D.** `--wx--x---`

## Problem 4

Which permission string does `ls -l holds.csv` show after the command?

```text
$ ls -l holds.csv
-rwxr----- 1 mvale catalog 5755 Aug  3 13:29 holds.csv
$ chmod a+r holds.csv
```

- **A.** `-r--r--rwx`
- **B.** `-rwxr-----`
- **C.** `--wx------`
- **D.** `-rwxr--r--`

## Problem 5

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
-r-------- 1 mvale volunteers 1678 Dec 12 15:37 renew-holds
$ chmod g+w,u+rwx renew-holds
```

- **A.** `-rwx----w-`
- **B.** `-r--------`
- **C.** `-rwx------`
- **D.** `-rwx-w----`

## Problem 6

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
-r-xr-x--x 1 mvale readers 8785 Jul 12 09:40 renew-holds
$ chmod go-wx renew-holds
```

- **A.** `-r-xr-x--x`
- **B.** `-r-xrwx-wx`
- **C.** `-r-xr-----`
- **D.** `-r--r-x--x`

## Problem 7

Which permission string does `ls -l label-printer` show after the command?

```text
$ ls -l label-printer
-rw--w---- 1 mvale volunteers 5599 May 22 13:50 label-printer
$ chmod go+w label-printer
```

- **A.** `--w--w-rw-`
- **B.** `-rw--w----`
- **C.** `-rw--w--w-`
- **D.** `-rw-------`

## Problem 8

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
-rwx--x--- 1 mvale editors 4534 Jul 22 13:33 count-seats
$ chmod a=wx count-seats
```

- **A.** `-rwx-wx-wx`
- **B.** `--wx--x---`
- **C.** `-rwx--x---`
- **D.** `--wx-wx-wx`

## Problem 9

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
-r--r--r-- 1 mvale circulation 6716 Sep  8 16:53 renew-holds
$ chmod g=wx,u-r renew-holds
```

- **A.** `-r--r--r--`
- **B.** `----rwxr--`
- **C.** `-----wxr--`
- **D.** `--wxr--r--`

## Problem 10

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
-r-x------ 1 mvale staff 1152 Jul 28 21:27 renew-holds
$ chmod ug=rx renew-holds
```

- **A.** `-r-x------`
- **B.** `-r-x---r-x`
- **C.** `-r-xr-x---`
- **D.** `-r-xr-xr-x`

## Problem 11

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
-rw-r--r-- 1 mvale editors 2501 May  6 09:21 count-seats
$ chmod go=x,g-x count-seats
```

- **A.** `---xr--r--`
- **B.** `-rw-r--r-x`
- **C.** `-rw-r--r--`
- **D.** `-rw------x`

## Problem 12

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
-r-------- 1 mvale editors 8591 Mar 23 20:58 count-seats
$ chmod a-rx count-seats
```

- **A.** `-r-xr-xr-x`
- **B.** `---x------`
- **C.** `----------`
- **D.** `-r--------`
