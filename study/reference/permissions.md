---
unit: 5
title: Linux file permissions
topics: ["5.2"]
---

# Linux file permissions [coverage: LO-5.2.D]

**Who can change the file?** Find the owner's name and the group name, then
look for `w` in the triplet that applies to the person. Authorization is the
decision about what that person may do.

## Read a long listing [coverage: EK-5.2.D.1, EK-5.2.D.2, EK-5.2.D.3, EK-5.2.D.4]

A line from `ls -l` might look like this.

```text
-rw-r-----  1  mvale  editors  864  Oct 12 14:20  draft
```

| Field | How to read it |
| --- | --- |
| `-` | The first character identifies a regular file here. |
| `rw-` | The owner, `mvale`, can read and edit the contents. |
| `r--` | Other members of `editors` can read only. |
| `---` | Everyone else has no access through these permissions. |
| `1` | Link count. Some practice listings omit this field. |
| `mvale` and `editors` | Owner and group, in that order. |
| `864` | Size in bytes. |
| `Oct 12 14:20` | Last modification date and time. A year can replace the time. |
| `draft` | File name. |

Split the first field into four parts. The spaces below show the boundaries.

```text
-     rw-    r--    ---
type  owner  group  others
```

For standard file permissions, use one triplet. Check owner first, then group
membership, then others. Even if the owner belongs to `editors`, the owner
uses `rw-` here.

A trailing plus, as in `-rw-r-----+`, signals an additional access control list
(ACL). Use `getfacl draft` to view it. Check the list
before deciding who has access. The plus contributes nothing to the digits.
For practice, just recognize the marker and the viewer.

## Convert one triplet at a time [coverage: EK-5.2.D.6]

Each position has a fixed value. Read (`r`) lets you view contents, write
(`w`) lets you change them, and execute (`x`) lets you run a binary.
A dash in a permission position contributes zero.

| Digit | Triplet | Read (4) | Write (2) | Execute (1) |
| --- | --- | --- | --- | --- |
| 0 | `---` | 0 | 0 | 0 |
| 1 | `--x` | 0 | 0 | 1 |
| 2 | `-w-` | 0 | 2 | 0 |
| 3 | `-wx` | 0 | 2 | 1 |
| 4 | `r--` | 4 | 0 | 0 |
| 5 | `r-x` | 4 | 0 | 1 |
| 6 | `rw-` | 4 | 2 | 0 |
| 7 | `rwx` | 4 | 2 | 1 |

For `draft`, skip the type character. Add within each triplet and keep the
three answers side by side. The owner gets `4 + 2 = 6`, the group gets
`4 + 0 + 0 = 4` and others get `0 + 0 + 0 = 0`. The octal mode is **640**.
To go back, find each digit in the first column and copy its triplet.

## Choose a change [coverage: EK-5.2.D.5, EK-5.2.D.7]

- **Set the whole mode** with `chmod 640 draft`. Each digit replaces one
  triplet, including any permissions you want to keep.
- **Change selected bits** with `chmod g+w draft`. Choose who (`u` owner,
  `g` group, `o` others, `a` all), then `+` to add or `-` to remove, then
  the letters. Write the parts together without spaces. Read `o` as **others**.

Two checks keep a symbolic change narrow.

1. Only the named classes change. In `g+w`, the group moves from `r--` to
   `rw-` on the draft. The owner and others keep their triplets.
2. Only the named permissions change. In `go+x`, the group and others each
   gain execute. Each keeps its existing read and write settings.

## Ten before-and-after checks [coverage: LO-5.2.D]

Examples 1–4 set numeric modes. Examples 5–10 make symbolic changes.
Use a fresh, empty, private practice directory for each block. `touch` creates a
stand-in file and the first `chmod` sets the starting mode. On Linux,
`stat -c %A` prints the type and permissions **before** and **after** the
change. The final `stat -c %a` prints the result in digits. Cover the last
two output lines and predict both from the second `chmod`. No file is run.

**1. Keep a draft private.** Give only the owner read and write access.

```sh runnable
touch draft
chmod 640 draft
stat -c %A draft
chmod 600 draft
stat -c %A draft
stat -c %a draft
```
```text expected-output
-rw-r-----
-rw-------
600
```

**2. Check an unusual mode.** The middle digit, 1, grants the group execute
alone, while the last digit, 5, gives others read (4) and execute (1), more
than the group gets. Use this mode only as a conversion exercise on the
empty file.

```sh runnable
touch sample
chmod 640 sample
stat -c %A sample
chmod 615 sample
stat -c %A sample
stat -c %a sample
```
```text expected-output
-rw-r-----
-rw---xr-x
615
```

**3. Close editing on a shared proof.** Both owner and group keep read access.

```sh runnable
touch proof
chmod 660 proof
stat -c %A proof
chmod 440 proof
stat -c %A proof
stat -c %a proof
```
```text expected-output
-rw-rw----
-r--r-----
440
```

**4. Restrict a tool.** Keep full owner access. The group can read and run
the binary. Remove all access for others.

```sh runnable
touch binder
chmod 755 binder
stat -c %A binder
chmod 750 binder
stat -c %A binder
stat -c %a binder
```
```text expected-output
-rwxr-xr-x
-rwxr-x---
750
```

**5. Reopen a proof for the owner.** Only the first triplet gains `w`.

```sh runnable
touch proof
chmod 440 proof
stat -c %A proof
chmod u+w proof
stat -c %A proof
stat -c %a proof
```
```text expected-output
-r--r-----
-rw-r-----
640
```

**6. Let the group help edit.** Its existing read permission stays in place.

```sh runnable
touch draft
chmod 640 draft
stat -c %A draft
chmod g+w draft
stat -c %A draft
stat -c %a draft
```
```text expected-output
-rw-r-----
-rw-rw----
660
```

**7. Remove read access for others.** The last triplet loses its only permission.

```sh runnable
touch notices
chmod 644 notices
stat -c %A notices
chmod o-r notices
stat -c %A notices
stat -c %a notices
```
```text expected-output
-rw-r--r--
-rw-r-----
640
```

**8. Make the roster private.** Remove read and write from both nonowner
classes. Others already lack write access.

```sh runnable
touch roster
chmod 664 roster
stat -c %A roster
chmod go-rw roster
stat -c %A roster
stat -c %a roster
```
```text expected-output
-rw-rw-r--
-rw-------
600
```

**9. Let two more classes run a reviewed binary.** The group and others can
already read it. Each gains execute and keeps its read bit, and the owner's
triplet stays as it is.

```sh runnable
touch binder
chmod 744 binder
stat -c %A binder
chmod go+x binder
stat -c %A binder
stat -c %a binder
```
```text expected-output
-rwxr--r--
-rwxr-xr-x
755
```

**10. Clear stray execute bits on a data file.** Check all three classes.
The last triplet already lacks `x` and stays unchanged.

```sh runnable
touch catalog
chmod 754 catalog
stat -c %A catalog
chmod a-x catalog
stat -c %A catalog
stat -c %a catalog
```
```text expected-output
-rwxr-xr--
-rw-r--r--
644
```

## Not required [coverage: LO-5.2.D]

- Changing ownership or group with `chown` or `chgrp`
- Editing ACLs with `setfacl` or calculating `umask`
- Special bits (setuid, setgid and sticky bit), directory permission semantics
  or `sudo` policy
- Memorizing the practice setup and display commands (`touch` and `stat`)
