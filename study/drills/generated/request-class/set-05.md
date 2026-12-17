# Match a request to an attack class: set 05

Kind `request-class`, seed 5, 12 problems. Framework: LO-5.6.E, EK-5.6.E.1, EK-5.6.E.2, EK-5.6.E.3, EK-5.6.E.4.

The problems are those of `apcy drills generate --kind request-class --seed 5 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-05-answers.md).

Each problem prints one request from the library site's review log. The review tool prints a submitted value only as the tokens it split it into, cuts a path off after any parent-directory steps with `[omitted]`, and gives the size of the whole request in bytes. Requests here normally stay under 2,000 bytes; 8,000 or more is oversized. Choose the attack class the indicator points to, or say there is none.

## Problem 1

Which attack class does this request point to?

```text
13:36:44 POST /renew field=comment value=[', WHERE, --, IN] bytes=753
```

- **A.** Buffer overflow attempt
- **B.** SQL injection
- **C.** No attack indicator
- **D.** Cross-site scripting (XSS)

## Problem 2

Which attack class does this request point to?

```text
08:09:06 POST /search field=subject value=[", 1=1] bytes=1239
```

- **A.** SQL injection
- **B.** Buffer overflow attempt
- **C.** Directory traversal
- **D.** No attack indicator

## Problem 3

Which attack class does this request point to?

```text
21:42:22 GET /notes field=comment value=[recipes] bytes=686
```

- **A.** Buffer overflow attempt
- **B.** SQL injection
- **C.** Cross-site scripting (XSS)
- **D.** No attack indicator

## Problem 4

Which attack class does this request point to?

```text
21:57:47 GET /renew/../../../[omitted] field=author value=[birds, ferns, tides] bytes=1078
```

- **A.** Directory traversal
- **B.** Buffer overflow attempt
- **C.** No attack indicator
- **D.** Cross-site scripting (XSS)

## Problem 5

Which attack class does this request point to?

```text
15:14:03 GET /reviews field=query value=[ferns, <script>, rivers] bytes=1111
```

- **A.** Directory traversal
- **B.** Cross-site scripting (XSS)
- **C.** Buffer overflow attempt
- **D.** No attack indicator

## Problem 6

Which attack class does this request point to?

```text
13:26:17 POST /events field=subject value=[tides, puzzles] bytes=516
```

- **A.** Buffer overflow attempt
- **B.** No attack indicator
- **C.** Directory traversal
- **D.** Cross-site scripting (XSS)

## Problem 7

Which attack class does this request point to?

```text
17:44:33 GET /holds/../../../../[omitted] field=comment value=[recipes] bytes=241
```

- **A.** Buffer overflow attempt
- **B.** No attack indicator
- **C.** Directory traversal
- **D.** SQL injection

## Problem 8

Which attack class does this request point to?

```text
13:37:53 POST /notes field=note value=[comets, <script>, poetry] bytes=547
```

- **A.** Cross-site scripting (XSS)
- **B.** No attack indicator
- **C.** Directory traversal
- **D.** Buffer overflow attempt

## Problem 9

Which attack class does this request point to?

```text
20:19:58 GET /catalog field=author value=[bridges, knitting, birds] bytes=19539
```

- **A.** SQL injection
- **B.** Buffer overflow attempt
- **C.** Directory traversal
- **D.** No attack indicator

## Problem 10

Which attack class does this request point to?

```text
14:06:47 GET /notes field=title value=[lanterns] bytes=11301
```

- **A.** Buffer overflow attempt
- **B.** SQL injection
- **C.** Cross-site scripting (XSS)
- **D.** No attack indicator

## Problem 11

Which attack class does this request point to?

```text
21:06:41 POST /renew field=query value=[weaving] bytes=1865
```

- **A.** Cross-site scripting (XSS)
- **B.** Directory traversal
- **C.** SQL injection
- **D.** No attack indicator

## Problem 12

Which attack class does this request point to?

```text
11:47:44 GET /events/../../[omitted] field=query value=[comets, maps] bytes=883
```

- **A.** Cross-site scripting (XSS)
- **B.** Buffer overflow attempt
- **C.** No attack indicator
- **D.** Directory traversal
