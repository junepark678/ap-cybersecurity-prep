# Apply chmod to a listing: set 05

Kind `chmod-apply`, seed 5, 12 problems. Framework: LO-5.2.D, EK-5.2.D.4, EK-5.2.D.5, EK-5.2.D.7.

The problems are those of `apcy drills generate --kind chmod-apply --seed 5 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-05-answers.md).

Each problem shows a file's long listing and then one `chmod` command. Apply the command and choose the permission string a new listing would show. Clauses separated by commas apply left to right; `u`, `g`, `o` and `a` name owner, group, others and all three.

## Problem 1

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-rw-rw-rw- 1 mvale volunteers 7890 Oct 10 09:04 overdue-report
$ chmod go+rwx overdue-report
```

- **A.** `-rw-rw-rw-`
- **B.** `-rw-------`
- **C.** `-rwxrw-rw-`
- **D.** `-rw-rwxrwx`

## Problem 2

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
--wx-wxrw- 1 mvale tutors 763 Jul 16 18:47 renew-holds
$ chmod o-rx renew-holds
```

- **A.** `--wx-wxrwx`
- **B.** `--w--wxrw-`
- **C.** `--wx-wxrw-`
- **D.** `--wx-wx-w-`

## Problem 3

Which permission string does `ls -l label-printer` show after the command?

```text
$ ls -l label-printer
-rw------- 1 mvale catalog 8034 Feb  8 18:29 label-printer
$ chmod g+wx label-printer
```

- **A.** `-rw-----wx`
- **B.** `-rw--wx---`
- **C.** `-rw-------`
- **D.** `-rwx------`

## Problem 4

Which permission string does `ls -l label-printer` show after the command?

```text
$ ls -l label-printer
-rw--w--w- 1 mvale archivists 5450 Mar  8 15:33 label-printer
$ chmod ug-r,o-wx label-printer
```

- **A.** `-rw--w----`
- **B.** `-rw--w--w-`
- **C.** `-rw-rw----`
- **D.** `--w--w----`

## Problem 5

Which permission string does `ls -l label-printer` show after the command?

```text
$ ls -l label-printer
-rwxrw-r-- 1 mvale editors 8090 Jan 27 16:44 label-printer
$ chmod u-x,a-rw label-printer
```

- **A.** `---x------`
- **B.** `-rw-rw-rw-`
- **C.** `----------`
- **D.** `-rwxrw-r--`

## Problem 6

Which permission string does `ls -l reading-list.txt` show after the command?

```text
$ ls -l reading-list.txt
-rw--w--w- 1 mvale archivists 5886 Sep  2 12:00 reading-list.txt
$ chmod uo+rw reading-list.txt
```

- **A.** `-rw--w--w-`
- **B.** `-rw-rw--w-`
- **C.** `-----w----`
- **D.** `-rw--w-rw-`

## Problem 7

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
-rwx-wx--x 1 mvale circulation 7595 Apr 26 11:58 renew-holds
$ chmod o-rx renew-holds
```

- **A.** `--w--wx--x`
- **B.** `-rwx-wx---`
- **C.** `-rwx-wx--x`
- **D.** `-rwx-wxr-x`

## Problem 8

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
-r-xr--r-- 1 mvale archivists 8926 Nov  1 12:58 renew-holds
$ chmod uo=x,a=rx renew-holds
```

- **A.** `-r-xr--r--`
- **B.** `-r-xr----x`
- **C.** `-r-xr-xr-x`
- **D.** `---xr-x--x`

## Problem 9

Which permission string does `ls -l count-seats` show after the command?

```text
$ ls -l count-seats
-r-------- 1 mvale staff 6375 Mar 19 16:24 count-seats
$ chmod u+rwx,ug=x count-seats
```

- **A.** `-r--------`
- **B.** `---x--xrwx`
- **C.** `-rwx--x---`
- **D.** `---x--x---`

## Problem 10

Which permission string does `ls -l label-printer` show after the command?

```text
$ ls -l label-printer
-r-x------ 1 mvale archivists 5842 Apr 11 20:42 label-printer
$ chmod g+r,uo+rw label-printer
```

- **A.** `-rwxr--rw-`
- **B.** `---xr-----`
- **C.** `-rwx---rw-`
- **D.** `-r-x------`

## Problem 11

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-rwx-w---x 1 mvale archivists 2437 Apr 22 13:54 overdue-report
$ chmod a-wx,go+rwx overdue-report
```

- **A.** `-r--rwxrwx`
- **B.** `-rwxrwxrwx`
- **C.** `-r--------`
- **D.** `-rwx-w---x`

## Problem 12

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
--wxr---w- 1 mvale archivists 3878 May 16 15:25 renew-holds
$ chmod ug-x,a+r renew-holds
```

- **A.** `--wxr---w-`
- **B.** `-rwxr--rw-`
- **C.** `-rw-r--rw-`
- **D.** `-rwxr-xrw-`
