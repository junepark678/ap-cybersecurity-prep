# Match a request to an attack class: set 07

Kind `request-class`, seed 7, 12 problems. Framework: LO-5.6.E, EK-5.6.E.1, EK-5.6.E.2, EK-5.6.E.3, EK-5.6.E.4.

The problems are those of `apcy drills generate --kind request-class --seed 7 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-07-answers.md).

Each problem prints one request from the library site's review log. The review tool prints a submitted value only as the tokens it split it into, cuts a path off after any parent-directory steps with `[omitted]`, and gives the size of the whole request in bytes. Requests here normally stay under 2,000 bytes; 8,000 or more is oversized. Choose the attack class the indicator points to, or say there is none.

## Problem 1

Which attack class does this request point to?

```text
17:16:13 GET /search field=author value=[harbor] bytes=437
```

- **A.** Cross-site scripting (XSS)
- **B.** No attack indicator
- **C.** Buffer overflow attempt
- **D.** Directory traversal

## Problem 2

Which attack class does this request point to?

```text
20:54:34 GET /notes/../../../[omitted] field=author value=[chess] bytes=671
```

- **A.** Directory traversal
- **B.** No attack indicator
- **C.** Buffer overflow attempt
- **D.** Cross-site scripting (XSS)

## Problem 3

Which attack class does this request point to?

```text
12:04:27 GET /reviews/../../[omitted] field=comment value=[knitting, poetry, orchards] bytes=1495
```

- **A.** Directory traversal
- **B.** No attack indicator
- **C.** Buffer overflow attempt
- **D.** Cross-site scripting (XSS)

## Problem 4

Which attack class does this request point to?

```text
15:45:55 GET /search field=comment value=[<script>, recipes, tides] bytes=1391
```

- **A.** Cross-site scripting (XSS)
- **B.** SQL injection
- **C.** Buffer overflow attempt
- **D.** Directory traversal

## Problem 5

Which attack class does this request point to?

```text
16:43:29 POST /catalog field=author value=[chess, tides, puzzles] bytes=17905
```

- **A.** SQL injection
- **B.** No attack indicator
- **C.** Buffer overflow attempt
- **D.** Cross-site scripting (XSS)

## Problem 6

Which attack class does this request point to?

```text
10:58:30 POST /reviews field=comment value=[harbor, knitting] bytes=251
```

- **A.** SQL injection
- **B.** Directory traversal
- **C.** Cross-site scripting (XSS)
- **D.** No attack indicator

## Problem 7

Which attack class does this request point to?

```text
14:16:55 GET /notes field=author value=[ferns, ", IN] bytes=1713
```

- **A.** Buffer overflow attempt
- **B.** SQL injection
- **C.** Directory traversal
- **D.** No attack indicator

## Problem 8

Which attack class does this request point to?

```text
21:35:55 POST /catalog field=query value=[lanterns, bridges, maps] bytes=440
```

- **A.** No attack indicator
- **B.** SQL injection
- **C.** Buffer overflow attempt
- **D.** Cross-site scripting (XSS)

## Problem 9

Which attack class does this request point to?

```text
21:10:59 GET /renew/../../../[omitted] field=author value=[birds] bytes=818
```

- **A.** Buffer overflow attempt
- **B.** Directory traversal
- **C.** No attack indicator
- **D.** SQL injection

## Problem 10

Which attack class does this request point to?

```text
21:14:36 GET /holds field=subject value=[harbor] bytes=22126
```

- **A.** Buffer overflow attempt
- **B.** No attack indicator
- **C.** Cross-site scripting (XSS)
- **D.** SQL injection

## Problem 11

Which attack class does this request point to?

```text
19:33:09 GET /catalog field=query value=[<script>] bytes=1123
```

- **A.** Cross-site scripting (XSS)
- **B.** No attack indicator
- **C.** Directory traversal
- **D.** SQL injection

## Problem 12

Which attack class does this request point to?

```text
19:51:34 GET /reviews field=comment value=[rivers, knitting, <script>] bytes=1401
```

- **A.** Cross-site scripting (XSS)
- **B.** Buffer overflow attempt
- **C.** Directory traversal
- **D.** SQL injection
