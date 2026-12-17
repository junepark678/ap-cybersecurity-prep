# Match a request to an attack class: set 10

Kind `request-class`, seed 10, 12 problems. Framework: LO-5.6.E, EK-5.6.E.1, EK-5.6.E.2, EK-5.6.E.3, EK-5.6.E.4.

The problems are those of `apcy drills generate --kind request-class --seed 10 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-10-answers.md).

Each problem prints one request from the library site's review log. The review tool prints a submitted value only as the tokens it split it into, cuts a path off after any parent-directory steps with `[omitted]`, and gives the size of the whole request in bytes. Requests here normally stay under 2,000 bytes; 8,000 or more is oversized. Choose the attack class the indicator points to, or say there is none.

## Problem 1

Which attack class does this request point to?

```text
18:34:11 POST /catalog field=author value=[comets] bytes=1894
```

- **A.** Directory traversal
- **B.** SQL injection
- **C.** No attack indicator
- **D.** Cross-site scripting (XSS)

## Problem 2

Which attack class does this request point to?

```text
08:21:21 GET /events field=query value=[lanterns, ferns, bridges] bytes=23137
```

- **A.** Cross-site scripting (XSS)
- **B.** No attack indicator
- **C.** Buffer overflow attempt
- **D.** Directory traversal

## Problem 3

Which attack class does this request point to?

```text
17:24:30 POST /events field=subject value=[ferns, ", 1=1, WHERE] bytes=322
```

- **A.** SQL injection
- **B.** Directory traversal
- **C.** Buffer overflow attempt
- **D.** Cross-site scripting (XSS)

## Problem 4

Which attack class does this request point to?

```text
17:08:24 GET /catalog field=comment value=[birds, ", --, 1=1] bytes=1063
```

- **A.** Buffer overflow attempt
- **B.** Directory traversal
- **C.** Cross-site scripting (XSS)
- **D.** SQL injection

## Problem 5

Which attack class does this request point to?

```text
13:09:57 POST /notes field=title value=[<script>, orchards, weaving, harbor] bytes=761
```

- **A.** Cross-site scripting (XSS)
- **B.** No attack indicator
- **C.** Directory traversal
- **D.** Buffer overflow attempt

## Problem 6

Which attack class does this request point to?

```text
21:07:03 GET /renew/../../[omitted] field=query value=[orchards] bytes=1104
```

- **A.** Directory traversal
- **B.** SQL injection
- **C.** Cross-site scripting (XSS)
- **D.** Buffer overflow attempt

## Problem 7

Which attack class does this request point to?

```text
10:55:36 GET /notes field=author value=[bridges, ', --, OR, WHERE] bytes=795
```

- **A.** No attack indicator
- **B.** Cross-site scripting (XSS)
- **C.** Buffer overflow attempt
- **D.** SQL injection

## Problem 8

Which attack class does this request point to?

```text
18:51:54 GET /catalog field=note value=[puzzles, <script>, harbor] bytes=1257
```

- **A.** Directory traversal
- **B.** SQL injection
- **C.** Cross-site scripting (XSS)
- **D.** No attack indicator

## Problem 9

Which attack class does this request point to?

```text
18:57:24 GET /renew/../../../[omitted] field=note value=[tides, comets] bytes=697
```

- **A.** Buffer overflow attempt
- **B.** Directory traversal
- **C.** Cross-site scripting (XSS)
- **D.** SQL injection

## Problem 10

Which attack class does this request point to?

```text
13:16:28 POST /events field=comment value=[<script>] bytes=1266
```

- **A.** Directory traversal
- **B.** No attack indicator
- **C.** Cross-site scripting (XSS)
- **D.** SQL injection

## Problem 11

Which attack class does this request point to?

```text
20:23:07 GET /notes field=subject value=[", WHERE] bytes=1837
```

- **A.** SQL injection
- **B.** Buffer overflow attempt
- **C.** No attack indicator
- **D.** Directory traversal

## Problem 12

Which attack class does this request point to?

```text
11:10:44 POST /renew field=subject value=[<script>] bytes=1602
```

- **A.** No attack indicator
- **B.** Buffer overflow attempt
- **C.** Cross-site scripting (XSS)
- **D.** SQL injection
