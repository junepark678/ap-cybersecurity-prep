---
unit: 5
title: Linux permissions quick reference
topics:
  - long listing
  - permission string
  - numeric chmod
  - symbolic chmod
  - access control list marker
---

# Linux permissions quick reference [coverage: LO-5.2.D, EK-5.2.D.1]

Permissions are one form of authorization: they decide what each person may do with a file
once the system knows who they are. Keep this page open while you practise reading listings
and writing `chmod` commands.

## Reading a long listing field by field [coverage: EK-5.2.D.4]

`ls -l` prints one line per file. Here is one line from the Pinecross Library staff share:

```text
-rw-r-----+ 1 mvale staff 2048 Mar  3 09:15 holds.csv
```

| Field | In the example | What it tells you |
|---|---|---|
| Type | `-` | `-` is an ordinary file, `d` a directory |
| Permissions | `rw-r-----` | nine letters: owner, group, others |
| Access-list marker | `+` | more permissions are stored than the nine letters show |
| Link count | `1` | not needed for this course |
| Owner | `mvale` | the user who owns the file |
| Group | `staff` | the group the file belongs to |
| Size | `2048` | bytes |
| Modified | `Mar  3 09:15` | date and time of the last change |
| Name | `holds.csv` | the file |

The first ten characters are the ones questions ask about. Everything after them is context.

## The permission string [coverage: EK-5.2.D.2, EK-5.2.D.3]

After the type letter come three groups of three letters, written together with no spaces:

```text
-  rw-  r--  ---
   |    |    |
   |    |    +-- others: everyone else
   |    +------- group: members of the file's group
   +------------ owner: the user who owns the file
```

Inside each group the order never changes: `r`, then `w`, then `x`. A dash in a position
means that permission is missing.

| Letter | Name | For a file it lets you |
|---|---|---|
| `r` | read | view the contents |
| `w` | write | change the contents |
| `x` | execute | run the file as a program |

So `rw-r-----` reads: the owner may view and change, the group may only view, others get
nothing.

## Numeric values and how they sum [coverage: EK-5.2.D.5, EK-5.2.D.6]

Each permission has a value: read is 4, write is 2, execute is 1. Add the values that are
present in one group to get that group's digit. Three digits, in owner, group, others order,
describe the whole string. A 0 means no permissions at all.

To turn letters into digits, split the string into its three groups and add each one:

| Group | Letters | Sum | Digit |
|---|---|---|---|
| owner | `rwx` | 4 + 2 + 1 | 7 |
| group | `r-x` | 4 + 0 + 1 | 5 |
| others | `---` | 0 + 0 + 0 | 0 |

`rwxr-x---` is therefore `750`, and `chmod 750 test` sets exactly that. To go the other way,
break each digit into 4, 2 and 1: 6 is 4 + 2, so `rw-`.

A numeric `chmod` replaces all nine permissions at once. Whatever the file had before does
not matter.

## Conversion table for all eight digits [coverage: EK-5.2.D.6]

| Digit | Letters | Sum | Grants |
|---|---|---|---|
| 0 | `---` | 0 | nothing |
| 1 | `--x` | 1 | run only |
| 2 | `-w-` | 2 | change only |
| 3 | `-wx` | 2 + 1 | change and run |
| 4 | `r--` | 4 | view only |
| 5 | `r-x` | 4 + 1 | view and run |
| 6 | `rw-` | 4 + 2 | view and change |
| 7 | `rwx` | 4 + 2 + 1 | view, change and run |

Each digit has exactly one spelling, and no digit is larger than 7.

## Symbolic changes [coverage: EK-5.2.D.5, EK-5.2.D.7]

A symbolic `chmod` names who changes, whether to add or remove, and which permissions:

| Part | Choices |
|---|---|
| Who | `u` owner, `g` group, `o` others, `a` all three |
| Operation | `+` adds, `-` removes |
| Permissions | `r`, `w`, `x`, in any combination |

Write the parts together with no spaces: `chmod ug+rx testfile` gives the owner and the
group read and execute. Two rules to remember:

1. Only the classes you name change. `g+w` leaves the owner and others alone.
2. Only the permissions you name change. Adding `rx` keeps any `w` that was already there.

Use numeric form when you know the complete result you want. Use symbolic form when you
want to adjust one thing and keep the rest.

## Ten worked chmod examples [coverage: EK-5.2.D.5, EK-5.2.D.6, EK-5.2.D.7]

Each block sets a starting mode, shows it, applies the change and shows the result.
`stat -c %A` prints the type letter and the nine permission letters, and `stat -c %a` prints
the digits.

**1. Make a file private (numeric).** Only the owner should see the patron list.

```runnable
touch patrons.csv
chmod 644 patrons.csv
stat -c %A patrons.csv
chmod 600 patrons.csv
stat -c %A patrons.csv
stat -c %a patrons.csv
```

```expected-output
-rw-r--r--
-rw-------
600
```

**2. Let the group read (numeric).** The schedule was owner-only; staff need to view it.

```runnable
touch hours.csv
chmod 600 hours.csv
stat -c %A hours.csv
chmod 640 hours.csv
stat -c %A hours.csv
stat -c %a hours.csv
```

```expected-output
-rw-------
-rw-r-----
640
```

**3. Make a program runnable by everyone (numeric).** Only the owner may still change it.

```runnable
touch shelver
chmod 644 shelver
stat -c %A shelver
chmod 755 shelver
stat -c %A shelver
stat -c %a shelver
```

```expected-output
-rw-r--r--
-rwxr-xr-x
755
```

**4. Tighten an open program (numeric).** `777` let anyone change it; others lose all access.

```runnable
touch renewals
chmod 777 renewals
stat -c %A renewals
chmod 750 renewals
stat -c %A renewals
stat -c %a renewals
```

```expected-output
-rwxrwxrwx
-rwxr-x---
750
```

**5. Every digit stands alone (numeric).** `543` is unusual, but each digit is read by itself.

```runnable
touch drill.txt
chmod 640 drill.txt
stat -c %A drill.txt
chmod 543 drill.txt
stat -c %A drill.txt
stat -c %a drill.txt
```

```expected-output
-rw-r-----
-r-xr---wx
543
```

**6. Let the group edit (symbolic).** Only the group's `w` changes.

```runnable
touch rota.txt
chmod 640 rota.txt
stat -c %A rota.txt
chmod g+w rota.txt
stat -c %A rota.txt
stat -c %a rota.txt
```

```expected-output
-rw-r-----
-rw-rw----
660
```

**7. Hide a file from others (symbolic).** Owner and group keep what they had.

```runnable
touch notes.txt
chmod 644 notes.txt
stat -c %A notes.txt
chmod o-r notes.txt
stat -c %A notes.txt
stat -c %a notes.txt
```

```expected-output
-rw-r--r--
-rw-r-----
640
```

**8. Add two permissions to two classes (symbolic).** The owner keeps `w`, because adding never
removes.

```runnable
touch scanner
chmod 600 scanner
stat -c %A scanner
chmod ug+rx scanner
stat -c %A scanner
stat -c %a scanner
```

```expected-output
-rw-------
-rwxr-x---
750
```

**9. Remove two permissions from two classes (symbolic).** Group and others lose read and
run.

```runnable
touch reports
chmod 755 reports
stat -c %A reports
chmod go-rx reports
stat -c %A reports
stat -c %a reports
```

```expected-output
-rwxr-xr-x
-rwx------
700
```

**10. Make a file read-only for everyone (symbolic).** `a` covers all three classes.

```runnable
touch policy.txt
chmod 664 policy.txt
stat -c %A policy.txt
chmod a-w policy.txt
stat -c %A policy.txt
stat -c %a policy.txt
```

```expected-output
-rw-rw-r--
-r--r--r--
444
```

## The access-list marker and viewer [coverage: EK-5.2.D.4]

A `+` straight after the nine letters, as in `-rw-r-----+`, means the file has an access
control list (ACL) with extra entries. The nine letters are then not the whole story: some
named user or group may have access they do not show. To see the full list, run:

```text
getfacl holds.csv
```

For this course, recognise the `+`, know that it points to the ACL, and know that `getfacl`
displays it. You do not need to read or edit the entries themselves.

## Not required for this course [coverage: LO-5.2.D]

These come up in real systems but the course does not ask for them. Skip them while you
practise:

- changing a file's owner or group with `chown` or `chgrp`;
- adding or editing ACL entries with `setfacl`, or reading `getfacl` output line by line;
- `umask` and the default permissions given to new files;
- the setuid, setgid and sticky bit settings, shown as `s`, `S`, `t` or `T` in an execute
  position, and four-digit modes;
- what `r`, `w` and `x` mean for a directory;
- `=` in symbolic mode, and several changes joined with commas;
- sudo policy, the link count and the size and date fields.
