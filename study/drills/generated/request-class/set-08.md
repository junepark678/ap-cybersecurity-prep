# Match a request to an attack class: set 08

Kind `request-class`, seed 8, 12 problems. Framework: LO-5.6.E, EK-5.6.E.1, EK-5.6.E.2, EK-5.6.E.3, EK-5.6.E.4.

The problems are those of `apcy drills generate --kind request-class --seed 8 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-08-answers.md).

Each problem prints one request from the library site's review log. The review tool prints a submitted value only as the tokens it split it into, cuts a path off after any parent-directory steps with `[omitted]`, and gives the size of the whole request in bytes. Requests here normally stay under 2,000 bytes; 8,000 or more is oversized. Choose the attack class the indicator points to, or say there is none.

## Problem 1

Which attack class does this request point to?

```text
11:23:44 GET /search field=comment value=[tides] bytes=12126
```

- **A.** No attack indicator
- **B.** Cross-site scripting (XSS)
- **C.** SQL injection
- **D.** Buffer overflow attempt

## Problem 2

Which attack class does this request point to?

```text
12:33:48 POST /holds field=author value=[<script>] bytes=1469
```

- **A.** Buffer overflow attempt
- **B.** No attack indicator
- **C.** Directory traversal
- **D.** Cross-site scripting (XSS)

## Problem 3

Which attack class does this request point to?

```text
09:58:39 POST /reviews field=subject value=[knitting, puzzles] bytes=424
```

- **A.** Directory traversal
- **B.** SQL injection
- **C.** No attack indicator
- **D.** Buffer overflow attempt

## Problem 4

Which attack class does this request point to?

```text
15:49:30 POST /notes field=query value=[birds, <script>] bytes=583
```

- **A.** Directory traversal
- **B.** SQL injection
- **C.** Cross-site scripting (XSS)
- **D.** Buffer overflow attempt

## Problem 5

Which attack class does this request point to?

```text
10:26:32 POST /search field=note value=[<script>] bytes=1998
```

- **A.** Cross-site scripting (XSS)
- **B.** No attack indicator
- **C.** Directory traversal
- **D.** Buffer overflow attempt

## Problem 6

Which attack class does this request point to?

```text
18:31:50 GET /reviews field=comment value=[<script>, harbor, ferns] bytes=1079
```

- **A.** Cross-site scripting (XSS)
- **B.** SQL injection
- **C.** No attack indicator
- **D.** Buffer overflow attempt

## Problem 7

Which attack class does this request point to?

```text
12:02:42 GET /events/../../../../[omitted] field=note value=[maps] bytes=1059
```

- **A.** Buffer overflow attempt
- **B.** No attack indicator
- **C.** Cross-site scripting (XSS)
- **D.** Directory traversal

## Problem 8

Which attack class does this request point to?

```text
17:12:54 POST /events field=note value=[maps, harbor, weaving] bytes=18404
```

- **A.** Cross-site scripting (XSS)
- **B.** SQL injection
- **C.** Directory traversal
- **D.** Buffer overflow attempt

## Problem 9

Which attack class does this request point to?

```text
15:09:15 GET /renew field=author value=[weaving] bytes=8886
```

- **A.** SQL injection
- **B.** Buffer overflow attempt
- **C.** Cross-site scripting (XSS)
- **D.** No attack indicator

## Problem 10

Which attack class does this request point to?

```text
18:20:44 GET /covers/../../[omitted] field=author value=[ferns, puzzles] bytes=307
```

- **A.** No attack indicator
- **B.** Directory traversal
- **C.** Buffer overflow attempt
- **D.** SQL injection

## Problem 11

Which attack class does this request point to?

```text
20:07:52 POST /covers field=title value=[ferns, poetry] bytes=12162
```

- **A.** Cross-site scripting (XSS)
- **B.** SQL injection
- **C.** Buffer overflow attempt
- **D.** No attack indicator

## Problem 12

Which attack class does this request point to?

```text
19:42:17 GET /reviews field=title value=[knitting, rivers] bytes=9348
```

- **A.** Cross-site scripting (XSS)
- **B.** SQL injection
- **C.** Buffer overflow attempt
- **D.** Directory traversal
