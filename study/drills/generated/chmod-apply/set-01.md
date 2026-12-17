# Apply chmod to a listing: set 01

Kind `chmod-apply`, seed 1, 12 problems. Framework: LO-5.2.D, EK-5.2.D.4, EK-5.2.D.5, EK-5.2.D.7.

The problems are those of `apcy drills generate --kind chmod-apply --seed 1 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-01-answers.md).

Each problem shows a file's long listing and then one `chmod` command. Apply the command and choose the permission string a new listing would show. Clauses separated by commas apply left to right; `u`, `g`, `o` and `a` name owner, group, others and all three.

## Problem 1

Which permission string does `ls -l reading-list.txt` show after the command?

```text
$ ls -l reading-list.txt
-rw--w---- 1 mvale volunteers 6276 Sep 11 09:52 reading-list.txt
$ chmod a= reading-list.txt
```

- **A.** `----------`
- **B.** `-----w----`
- **C.** `-rw--w----`
- **D.** `-rw-------`

## Problem 2

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
-rwx-w--w- 1 mvale circulation 9286 Aug 27 08:56 renew-holds
$ chmod o=rx,uo=w renew-holds
```

- **A.** `--w-r-x-w-`
- **B.** `-rwx-w--w-`
- **C.** `--w--w--w-`
- **D.** `-rwx-w-rwx`

## Problem 3

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-rwxr-x--x 1 mvale staff 9313 Jun 12 11:40 overdue-report
$ chmod o-wx,o=r overdue-report
```

- **A.** `-r--r-xr--`
- **B.** `-rwxr-x--x`
- **C.** `-rwxr-xr--`
- **D.** `-rwxr--r--`

## Problem 4

Which permission string does `ls -l returns.log` show after the command?

```text
$ ls -l returns.log
-rw--w--w- 1 mvale volunteers 3293 Dec 19 11:35 returns.log
$ chmod u-r,go+r returns.log
```

- **A.** `--w-rw-rw-`
- **B.** `-rw--w--w-`
- **C.** `-rw-rw-rw-`
- **D.** `--w--w--w-`

## Problem 5

Which permission string does `ls -l label-printer` show after the command?

```text
$ ls -l label-printer
-rwx------ 1 mvale staff 5615 Jan 22 16:06 label-printer
$ chmod ug-rwx label-printer
```

- **A.** `-rwxrwx---`
- **B.** `---x------`
- **C.** `-rwx------`
- **D.** `----------`

## Problem 6

Which permission string does `ls -l reading-list.txt` show after the command?

```text
$ ls -l reading-list.txt
-rw-r----- 1 mvale volunteers 6176 May 21 07:02 reading-list.txt
$ chmod go-r reading-list.txt
```

- **A.** `-rw-r-----`
- **B.** `-rw-------`
- **C.** `-rw-r--r--`
- **D.** `--w-r-----`

## Problem 7

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
----r--r-x 1 mvale circulation 6103 Dec 26 11:18 overdue-report
$ chmod o-rx overdue-report
```

- **A.** `-------r-x`
- **B.** `----r--r-x`
- **C.** `----------`
- **D.** `----r-----`

## Problem 8

Which permission string does `ls -l renew-holds` show after the command?

```text
$ ls -l renew-holds
-r--r----- 1 mvale readers 8603 Sep  3 08:51 renew-holds
$ chmod ug+rw,go-rx renew-holds
```

- **A.** `----------`
- **B.** `-r--r-----`
- **C.** `-rw--w----`
- **D.** `-rw-------`

## Problem 9

Which permission string does `ls -l label-printer` show after the command?

```text
$ ls -l label-printer
-rw-rw---x 1 mvale catalog 868 May 12 12:51 label-printer
$ chmod g-rw label-printer
```

- **A.** `---------x`
- **B.** `----rw---x`
- **C.** `-rw------x`
- **D.** `-rw-rw---x`

## Problem 10

Which permission string does `ls -l returns.log` show after the command?

```text
$ ls -l returns.log
-rwxr-xr-x 1 mvale editors 6769 Jan 26 21:24 returns.log
$ chmod u-w,g+w returns.log
```

- **A.** `-rwxr-xr-x`
- **B.** `-r-xr-xr-x`
- **C.** `-rwxrwxr-x`
- **D.** `-r-xrwxr-x`

## Problem 11

Which permission string does `ls -l reading-list.txt` show after the command?

```text
$ ls -l reading-list.txt
-rw--w--w- 1 mvale staff 2205 May 21 16:17 reading-list.txt
$ chmod a+r reading-list.txt
```

- **A.** `-rw-rw--w-`
- **B.** `--w--w--w-`
- **C.** `-rw-rw-rw-`
- **D.** `-rw--w--w-`

## Problem 12

Which permission string does `ls -l overdue-report` show after the command?

```text
$ ls -l overdue-report
-rwxr--r-- 1 mvale staff 6854 Dec  1 16:22 overdue-report
$ chmod uo=rwx overdue-report
```

- **A.** `-rwxrwxrwx`
- **B.** `-rwxrwxr--`
- **C.** `-rwxr--rwx`
- **D.** `-rwxr--r--`
