# Match a request to an attack class: set 02

Kind `request-class`, seed 2, 12 problems. Framework: LO-5.6.E, EK-5.6.E.1, EK-5.6.E.2, EK-5.6.E.3, EK-5.6.E.4.

The problems are those of `apcy drills generate --kind request-class --seed 2 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-02-answers.md).

Each problem prints one request from the library site's review log. The review tool prints a submitted value only as the tokens it split it into, cuts a path off after any parent-directory steps with `[omitted]`, and gives the size of the whole request in bytes. Requests here normally stay under 2,000 bytes; 8,000 or more is oversized. Choose the attack class the indicator points to, or say there is none.

## Problem 1

Which attack class does this request point to?

```text
12:51:18 GET /search field=author value=[", --] bytes=1257
```

- **A.** Cross-site scripting (XSS)
- **B.** No attack indicator
- **C.** Directory traversal
- **D.** SQL injection

## Problem 2

Which attack class does this request point to?

```text
20:04:21 GET /search field=author value=[weaving, ferns] bytes=20431
```

- **A.** Directory traversal
- **B.** Cross-site scripting (XSS)
- **C.** SQL injection
- **D.** Buffer overflow attempt

## Problem 3

Which attack class does this request point to?

```text
11:10:02 POST /events field=query value=[comets] bytes=8010
```

- **A.** SQL injection
- **B.** Buffer overflow attempt
- **C.** Directory traversal
- **D.** Cross-site scripting (XSS)

## Problem 4

Which attack class does this request point to?

```text
10:47:38 GET /holds/../[omitted] field=subject value=[orchards, comets, ferns] bytes=950
```

- **A.** Buffer overflow attempt
- **B.** No attack indicator
- **C.** Directory traversal
- **D.** Cross-site scripting (XSS)

## Problem 5

Which attack class does this request point to?

```text
13:24:40 POST /renew field=note value=[ferns, bridges] bytes=20436
```

- **A.** Directory traversal
- **B.** No attack indicator
- **C.** Buffer overflow attempt
- **D.** Cross-site scripting (XSS)

## Problem 6

Which attack class does this request point to?

```text
17:59:00 POST /covers field=author value=[poetry, comets] bytes=21300
```

- **A.** Directory traversal
- **B.** Cross-site scripting (XSS)
- **C.** Buffer overflow attempt
- **D.** No attack indicator

## Problem 7

Which attack class does this request point to?

```text
11:17:56 POST /catalog field=title value=[ferns, comets, rivers] bytes=704
```

- **A.** Cross-site scripting (XSS)
- **B.** SQL injection
- **C.** No attack indicator
- **D.** Buffer overflow attempt

## Problem 8

Which attack class does this request point to?

```text
11:27:27 POST /notes field=title value=[chess, puzzles] bytes=13853
```

- **A.** SQL injection
- **B.** Buffer overflow attempt
- **C.** No attack indicator
- **D.** Directory traversal

## Problem 9

Which attack class does this request point to?

```text
09:58:36 POST /notes field=subject value=[lanterns, knitting] bytes=8760
```

- **A.** No attack indicator
- **B.** SQL injection
- **C.** Buffer overflow attempt
- **D.** Directory traversal

## Problem 10

Which attack class does this request point to?

```text
13:05:33 POST /holds field=author value=[weaving, <script>, puzzles, comets] bytes=1226
```

- **A.** SQL injection
- **B.** Cross-site scripting (XSS)
- **C.** Buffer overflow attempt
- **D.** No attack indicator

## Problem 11

Which attack class does this request point to?

```text
20:03:41 GET /reviews field=comment value=[<script>, chess] bytes=252
```

- **A.** Directory traversal
- **B.** Buffer overflow attempt
- **C.** SQL injection
- **D.** Cross-site scripting (XSS)

## Problem 12

Which attack class does this request point to?

```text
20:45:24 POST /renew field=comment value=[orchards, lanterns] bytes=23114
```

- **A.** No attack indicator
- **B.** Buffer overflow attempt
- **C.** Cross-site scripting (XSS)
- **D.** SQL injection
