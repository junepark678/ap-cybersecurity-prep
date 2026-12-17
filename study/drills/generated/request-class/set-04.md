# Match a request to an attack class: set 04

Kind `request-class`, seed 4, 12 problems. Framework: LO-5.6.E, EK-5.6.E.1, EK-5.6.E.2, EK-5.6.E.3, EK-5.6.E.4.

The problems are those of `apcy drills generate --kind request-class --seed 4 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-04-answers.md).

Each problem prints one request from the library site's review log. The review tool prints a submitted value only as the tokens it split it into, cuts a path off after any parent-directory steps with `[omitted]`, and gives the size of the whole request in bytes. Requests here normally stay under 2,000 bytes; 8,000 or more is oversized. Choose the attack class the indicator points to, or say there is none.

## Problem 1

Which attack class does this request point to?

```text
19:22:30 GET /holds field=subject value=[lanterns, orchards, ferns] bytes=8458
```

- **A.** Buffer overflow attempt
- **B.** Cross-site scripting (XSS)
- **C.** SQL injection
- **D.** No attack indicator

## Problem 2

Which attack class does this request point to?

```text
14:27:45 GET /events field=subject value=[knitting] bytes=12634
```

- **A.** Cross-site scripting (XSS)
- **B.** Buffer overflow attempt
- **C.** SQL injection
- **D.** Directory traversal

## Problem 3

Which attack class does this request point to?

```text
14:11:41 GET /notes/../../[omitted] field=note value=[comets] bytes=732
```

- **A.** Directory traversal
- **B.** No attack indicator
- **C.** SQL injection
- **D.** Buffer overflow attempt

## Problem 4

Which attack class does this request point to?

```text
19:32:37 GET /notes field=note value=[maps, ", OR, WHERE] bytes=1619
```

- **A.** No attack indicator
- **B.** Directory traversal
- **C.** SQL injection
- **D.** Cross-site scripting (XSS)

## Problem 5

Which attack class does this request point to?

```text
08:53:47 POST /covers field=query value=[poetry, recipes] bytes=19617
```

- **A.** SQL injection
- **B.** Cross-site scripting (XSS)
- **C.** Buffer overflow attempt
- **D.** No attack indicator

## Problem 6

Which attack class does this request point to?

```text
09:11:36 GET /search field=author value=[comets, orchards, lanterns] bytes=898
```

- **A.** Directory traversal
- **B.** Cross-site scripting (XSS)
- **C.** No attack indicator
- **D.** SQL injection

## Problem 7

Which attack class does this request point to?

```text
16:02:01 GET /covers/../[omitted] field=subject value=[bridges, weaving, puzzles] bytes=1565
```

- **A.** Buffer overflow attempt
- **B.** No attack indicator
- **C.** Directory traversal
- **D.** Cross-site scripting (XSS)

## Problem 8

Which attack class does this request point to?

```text
10:54:47 GET /events/../../[omitted] field=comment value=[puzzles, poetry] bytes=470
```

- **A.** Buffer overflow attempt
- **B.** Directory traversal
- **C.** No attack indicator
- **D.** Cross-site scripting (XSS)

## Problem 9

Which attack class does this request point to?

```text
20:19:49 GET /holds/../../../../[omitted] field=title value=[weaving, harbor, comets] bytes=330
```

- **A.** Buffer overflow attempt
- **B.** Cross-site scripting (XSS)
- **C.** SQL injection
- **D.** Directory traversal

## Problem 10

Which attack class does this request point to?

```text
12:24:01 POST /events field=subject value=[<script>, weaving] bytes=369
```

- **A.** Cross-site scripting (XSS)
- **B.** SQL injection
- **C.** No attack indicator
- **D.** Directory traversal

## Problem 11

Which attack class does this request point to?

```text
21:29:10 POST /search field=subject value=[tides, orchards] bytes=1701
```

- **A.** Directory traversal
- **B.** No attack indicator
- **C.** SQL injection
- **D.** Cross-site scripting (XSS)

## Problem 12

Which attack class does this request point to?

```text
10:38:17 GET /events field=comment value=[bridges, <script>, rivers] bytes=1852
```

- **A.** Cross-site scripting (XSS)
- **B.** Buffer overflow attempt
- **C.** No attack indicator
- **D.** Directory traversal
