# Match a request to an attack class: set 03

Kind `request-class`, seed 3, 12 problems. Framework: LO-5.6.E, EK-5.6.E.1, EK-5.6.E.2, EK-5.6.E.3, EK-5.6.E.4.

The problems are those of `apcy drills generate --kind request-class --seed 3 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-03-answers.md).

Each problem prints one request from the library site's review log. The review tool prints a submitted value only as the tokens it split it into, cuts a path off after any parent-directory steps with `[omitted]`, and gives the size of the whole request in bytes. Requests here normally stay under 2,000 bytes; 8,000 or more is oversized. Choose the attack class the indicator points to, or say there is none.

## Problem 1

Which attack class does this request point to?

```text
13:57:42 POST /holds field=query value=[bridges] bytes=925
```

- **A.** No attack indicator
- **B.** Directory traversal
- **C.** Cross-site scripting (XSS)
- **D.** SQL injection

## Problem 2

Which attack class does this request point to?

```text
09:21:53 GET /catalog/../../../[omitted] field=comment value=[birds, lanterns] bytes=607
```

- **A.** Directory traversal
- **B.** Cross-site scripting (XSS)
- **C.** Buffer overflow attempt
- **D.** No attack indicator

## Problem 3

Which attack class does this request point to?

```text
14:26:25 POST /renew field=comment value=[<script>, maps, lanterns] bytes=1824
```

- **A.** Cross-site scripting (XSS)
- **B.** SQL injection
- **C.** Directory traversal
- **D.** No attack indicator

## Problem 4

Which attack class does this request point to?

```text
13:42:11 GET /catalog field=comment value=[orchards] bytes=1508
```

- **A.** Buffer overflow attempt
- **B.** Directory traversal
- **C.** SQL injection
- **D.** No attack indicator

## Problem 5

Which attack class does this request point to?

```text
21:56:46 GET /renew field=comment value=[", FROM, WHERE] bytes=534
```

- **A.** SQL injection
- **B.** No attack indicator
- **C.** Cross-site scripting (XSS)
- **D.** Directory traversal

## Problem 6

Which attack class does this request point to?

```text
20:09:02 GET /holds field=title value=[chess, <script>] bytes=1855
```

- **A.** Directory traversal
- **B.** Cross-site scripting (XSS)
- **C.** Buffer overflow attempt
- **D.** No attack indicator

## Problem 7

Which attack class does this request point to?

```text
16:08:45 GET /renew field=title value=[orchards, <script>] bytes=1738
```

- **A.** Cross-site scripting (XSS)
- **B.** Directory traversal
- **C.** SQL injection
- **D.** Buffer overflow attempt

## Problem 8

Which attack class does this request point to?

```text
16:11:52 GET /catalog field=comment value=[", OR] bytes=1286
```

- **A.** No attack indicator
- **B.** Cross-site scripting (XSS)
- **C.** SQL injection
- **D.** Directory traversal

## Problem 9

Which attack class does this request point to?

```text
13:32:34 GET /notes field=subject value=[bridges, birds, lanterns] bytes=240
```

- **A.** Buffer overflow attempt
- **B.** Directory traversal
- **C.** SQL injection
- **D.** No attack indicator

## Problem 10

Which attack class does this request point to?

```text
16:32:52 GET /search field=comment value=[puzzles, poetry, recipes] bytes=1950
```

- **A.** Directory traversal
- **B.** No attack indicator
- **C.** SQL injection
- **D.** Buffer overflow attempt

## Problem 11

Which attack class does this request point to?

```text
20:07:08 POST /covers field=subject value=[puzzles, chess] bytes=1833
```

- **A.** SQL injection
- **B.** Buffer overflow attempt
- **C.** No attack indicator
- **D.** Cross-site scripting (XSS)

## Problem 12

Which attack class does this request point to?

```text
12:55:14 POST /reviews field=comment value=[", 1=1, --] bytes=469
```

- **A.** No attack indicator
- **B.** Directory traversal
- **C.** SQL injection
- **D.** Cross-site scripting (XSS)
