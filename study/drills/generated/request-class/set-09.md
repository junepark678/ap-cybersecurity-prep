# Match a request to an attack class: set 09

Kind `request-class`, seed 9, 12 problems. Framework: LO-5.6.E, EK-5.6.E.1, EK-5.6.E.2, EK-5.6.E.3, EK-5.6.E.4.

The problems are those of `apcy drills generate --kind request-class --seed 9 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-09-answers.md).

Each problem prints one request from the library site's review log. The review tool prints a submitted value only as the tokens it split it into, cuts a path off after any parent-directory steps with `[omitted]`, and gives the size of the whole request in bytes. Requests here normally stay under 2,000 bytes; 8,000 or more is oversized. Choose the attack class the indicator points to, or say there is none.

## Problem 1

Which attack class does this request point to?

```text
11:31:01 POST /search field=author value=[weaving, <script>, rivers] bytes=1872
```

- **A.** Directory traversal
- **B.** SQL injection
- **C.** Cross-site scripting (XSS)
- **D.** Buffer overflow attempt

## Problem 2

Which attack class does this request point to?

```text
17:38:36 POST /catalog field=title value=[<script>, orchards, bridges] bytes=202
```

- **A.** No attack indicator
- **B.** Cross-site scripting (XSS)
- **C.** SQL injection
- **D.** Buffer overflow attempt

## Problem 3

Which attack class does this request point to?

```text
08:10:18 GET /holds field=comment value=[<script>, rivers] bytes=1723
```

- **A.** No attack indicator
- **B.** Cross-site scripting (XSS)
- **C.** SQL injection
- **D.** Directory traversal

## Problem 4

Which attack class does this request point to?

```text
08:32:01 GET /covers/../[omitted] field=subject value=[knitting, maps] bytes=1838
```

- **A.** SQL injection
- **B.** Cross-site scripting (XSS)
- **C.** No attack indicator
- **D.** Directory traversal

## Problem 5

Which attack class does this request point to?

```text
19:56:34 GET /notes/../[omitted] field=author value=[birds] bytes=738
```

- **A.** Cross-site scripting (XSS)
- **B.** Directory traversal
- **C.** SQL injection
- **D.** No attack indicator

## Problem 6

Which attack class does this request point to?

```text
09:44:44 GET /notes field=comment value=[ferns, birds, knitting] bytes=18216
```

- **A.** Cross-site scripting (XSS)
- **B.** Directory traversal
- **C.** No attack indicator
- **D.** Buffer overflow attempt

## Problem 7

Which attack class does this request point to?

```text
14:14:13 POST /reviews field=query value=[<script>] bytes=704
```

- **A.** Cross-site scripting (XSS)
- **B.** Directory traversal
- **C.** Buffer overflow attempt
- **D.** No attack indicator

## Problem 8

Which attack class does this request point to?

```text
21:28:50 POST /events field=comment value=[lanterns, birds, harbor] bytes=1406
```

- **A.** Cross-site scripting (XSS)
- **B.** Buffer overflow attempt
- **C.** No attack indicator
- **D.** Directory traversal

## Problem 9

Which attack class does this request point to?

```text
16:52:01 GET /renew field=query value=[birds, ", 1=1] bytes=1719
```

- **A.** SQL injection
- **B.** Buffer overflow attempt
- **C.** Cross-site scripting (XSS)
- **D.** Directory traversal

## Problem 10

Which attack class does this request point to?

```text
12:51:04 POST /covers field=query value=[orchards] bytes=1511
```

- **A.** Buffer overflow attempt
- **B.** Cross-site scripting (XSS)
- **C.** SQL injection
- **D.** No attack indicator

## Problem 11

Which attack class does this request point to?

```text
18:44:41 GET /search field=subject value=[", WHERE] bytes=1408
```

- **A.** Cross-site scripting (XSS)
- **B.** Directory traversal
- **C.** Buffer overflow attempt
- **D.** SQL injection

## Problem 12

Which attack class does this request point to?

```text
19:06:55 GET /catalog field=note value=[ferns, harbor, chess] bytes=15130
```

- **A.** Directory traversal
- **B.** Buffer overflow attempt
- **C.** No attack indicator
- **D.** Cross-site scripting (XSS)
