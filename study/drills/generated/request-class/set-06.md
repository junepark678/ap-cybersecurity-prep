# Match a request to an attack class: set 06

Kind `request-class`, seed 6, 12 problems. Framework: LO-5.6.E, EK-5.6.E.1, EK-5.6.E.2, EK-5.6.E.3, EK-5.6.E.4.

The problems are those of `apcy drills generate --kind request-class --seed 6 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-06-answers.md).

Each problem prints one request from the library site's review log. The review tool prints a submitted value only as the tokens it split it into, cuts a path off after any parent-directory steps with `[omitted]`, and gives the size of the whole request in bytes. Requests here normally stay under 2,000 bytes; 8,000 or more is oversized. Choose the attack class the indicator points to, or say there is none.

## Problem 1

Which attack class does this request point to?

```text
12:56:47 POST /notes field=comment value=[birds, chess] bytes=1661
```

- **A.** No attack indicator
- **B.** Cross-site scripting (XSS)
- **C.** Directory traversal
- **D.** SQL injection

## Problem 2

Which attack class does this request point to?

```text
09:55:49 GET /catalog field=note value=[lanterns] bytes=11519
```

- **A.** SQL injection
- **B.** Cross-site scripting (XSS)
- **C.** Directory traversal
- **D.** Buffer overflow attempt

## Problem 3

Which attack class does this request point to?

```text
10:14:50 GET /covers/../../../../[omitted] field=comment value=[bridges, comets, orchards] bytes=558
```

- **A.** Buffer overflow attempt
- **B.** No attack indicator
- **C.** Cross-site scripting (XSS)
- **D.** Directory traversal

## Problem 4

Which attack class does this request point to?

```text
16:19:28 POST /events field=comment value=[weaving, comets, rivers] bytes=23648
```

- **A.** Buffer overflow attempt
- **B.** No attack indicator
- **C.** Directory traversal
- **D.** SQL injection

## Problem 5

Which attack class does this request point to?

```text
19:37:27 GET /search field=title value=[birds, tides] bytes=623
```

- **A.** Cross-site scripting (XSS)
- **B.** SQL injection
- **C.** Buffer overflow attempt
- **D.** No attack indicator

## Problem 6

Which attack class does this request point to?

```text
14:17:25 GET /covers/../../../[omitted] field=subject value=[bridges] bytes=403
```

- **A.** Buffer overflow attempt
- **B.** Cross-site scripting (XSS)
- **C.** No attack indicator
- **D.** Directory traversal

## Problem 7

Which attack class does this request point to?

```text
08:51:09 GET /events field=subject value=[<script>, maps] bytes=1569
```

- **A.** No attack indicator
- **B.** Cross-site scripting (XSS)
- **C.** SQL injection
- **D.** Buffer overflow attempt

## Problem 8

Which attack class does this request point to?

```text
09:38:22 GET /reviews/../[omitted] field=title value=[ferns, puzzles] bytes=698
```

- **A.** No attack indicator
- **B.** Directory traversal
- **C.** Cross-site scripting (XSS)
- **D.** SQL injection

## Problem 9

Which attack class does this request point to?

```text
18:50:25 GET /holds/../../[omitted] field=author value=[knitting, comets] bytes=610
```

- **A.** No attack indicator
- **B.** Directory traversal
- **C.** Cross-site scripting (XSS)
- **D.** SQL injection

## Problem 10

Which attack class does this request point to?

```text
08:26:37 POST /holds field=comment value=[tides] bytes=855
```

- **A.** Buffer overflow attempt
- **B.** No attack indicator
- **C.** Cross-site scripting (XSS)
- **D.** SQL injection

## Problem 11

Which attack class does this request point to?

```text
13:56:46 GET /search field=subject value=[', --] bytes=1302
```

- **A.** Directory traversal
- **B.** No attack indicator
- **C.** SQL injection
- **D.** Buffer overflow attempt

## Problem 12

Which attack class does this request point to?

```text
11:37:50 POST /catalog field=subject value=[comets, weaving, harbor] bytes=12558
```

- **A.** Buffer overflow attempt
- **B.** SQL injection
- **C.** No attack indicator
- **D.** Directory traversal
