# Match a request to an attack class: set 01

Kind `request-class`, seed 1, 12 problems. Framework: LO-5.6.E, EK-5.6.E.1, EK-5.6.E.2, EK-5.6.E.3, EK-5.6.E.4.

The problems are those of `apcy drills generate --kind request-class --seed 1 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-01-answers.md).

Each problem prints one request from the library site's review log. The review tool prints a submitted value only as the tokens it split it into, cuts a path off after any parent-directory steps with `[omitted]`, and gives the size of the whole request in bytes. Requests here normally stay under 2,000 bytes; 8,000 or more is oversized. Choose the attack class the indicator points to, or say there is none.

## Problem 1

Which attack class does this request point to?

```text
08:35:59 POST /catalog field=comment value=[tides, ", WHERE, OR] bytes=1648
```

- **A.** Directory traversal
- **B.** SQL injection
- **C.** No attack indicator
- **D.** Cross-site scripting (XSS)

## Problem 2

Which attack class does this request point to?

```text
13:28:25 POST /catalog field=note value=[comets, ", FROM] bytes=387
```

- **A.** Directory traversal
- **B.** SQL injection
- **C.** Buffer overflow attempt
- **D.** Cross-site scripting (XSS)

## Problem 3

Which attack class does this request point to?

```text
17:19:11 GET /catalog/../[omitted] field=author value=[rivers, tides, bridges] bytes=1902
```

- **A.** Directory traversal
- **B.** Buffer overflow attempt
- **C.** No attack indicator
- **D.** Cross-site scripting (XSS)

## Problem 4

Which attack class does this request point to?

```text
16:41:06 GET /reviews field=note value=[recipes, birds, weaving] bytes=1414
```

- **A.** SQL injection
- **B.** Directory traversal
- **C.** No attack indicator
- **D.** Buffer overflow attempt

## Problem 5

Which attack class does this request point to?

```text
12:28:14 GET /search/../[omitted] field=query value=[ferns, chess, puzzles] bytes=283
```

- **A.** Directory traversal
- **B.** Cross-site scripting (XSS)
- **C.** SQL injection
- **D.** Buffer overflow attempt

## Problem 6

Which attack class does this request point to?

```text
17:56:20 POST /covers field=title value=[", OR] bytes=1788
```

- **A.** SQL injection
- **B.** No attack indicator
- **C.** Directory traversal
- **D.** Cross-site scripting (XSS)

## Problem 7

Which attack class does this request point to?

```text
19:19:12 GET /search field=note value=[weaving, ", FROM] bytes=283
```

- **A.** Buffer overflow attempt
- **B.** SQL injection
- **C.** Cross-site scripting (XSS)
- **D.** Directory traversal

## Problem 8

Which attack class does this request point to?

```text
19:40:04 GET /reviews field=author value=[weaving] bytes=20066
```

- **A.** Cross-site scripting (XSS)
- **B.** Buffer overflow attempt
- **C.** No attack indicator
- **D.** Directory traversal

## Problem 9

Which attack class does this request point to?

```text
09:15:16 POST /notes field=subject value=[', IN, --] bytes=1726
```

- **A.** SQL injection
- **B.** Buffer overflow attempt
- **C.** Directory traversal
- **D.** Cross-site scripting (XSS)

## Problem 10

Which attack class does this request point to?

```text
19:33:06 GET /renew/../../../../[omitted] field=title value=[poetry, maps] bytes=976
```

- **A.** Cross-site scripting (XSS)
- **B.** Directory traversal
- **C.** No attack indicator
- **D.** Buffer overflow attempt

## Problem 11

Which attack class does this request point to?

```text
21:18:22 GET /catalog field=note value=[", 1=1] bytes=1753
```

- **A.** Cross-site scripting (XSS)
- **B.** No attack indicator
- **C.** SQL injection
- **D.** Directory traversal

## Problem 12

Which attack class does this request point to?

```text
19:14:12 GET /reviews field=subject value=[<script>] bytes=1928
```

- **A.** SQL injection
- **B.** No attack indicator
- **C.** Cross-site scripting (XSS)
- **D.** Buffer overflow attempt
