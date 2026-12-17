# Count failed sign-ins and name the pattern: set 05

Kind `failed-logins`, seed 5, 12 problems. Framework: LO-4.4.D, EK-4.4.D.1, EK-4.4.D.3, EK-4.4.D.4.

The problems are those of `apcy drills generate --kind failed-logins --seed 5 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-05-answers.md).

Each problem prints rows from the library catalog's sign-in service; patrons sign in with a five-digit card number. Count only `sign-in failed` rows, only inside the stated window, grouped by the address after `from`. Then name the pattern the busiest source shows: repeated failures for one card are online guessing against one account; failures for many different cards within seconds are password spraying; a burst the service flags `(preset PIN)` (the starting PIN printed on new cards, a default credential) is credential stuffing.

## Problem 1

Which source has the most failed sign-ins from 16:36:00 to 16:45:59 inclusive, how many, and which pattern do they show?

```text
1 - Nov  5 16:31:31 desk-01 catalog-auth[8991]: sign-in failed for card 43888 from 10.42.123.50
2 - Nov  5 16:36:24 desk-01 catalog-auth[8991]: sign-in failed for card 44390 from 10.42.158.213 (preset PIN)
3 - Nov  5 16:39:14 desk-01 catalog-auth[8991]: sign-in failed for card 19474 from 10.42.4.127
4 - Nov  5 16:39:50 desk-01 catalog-auth[8991]: sign-in accepted for card 41108 from 10.42.4.127
5 - Nov  5 16:40:27 desk-01 catalog-auth[8991]: sign-in failed for card 40392 from 10.42.4.127 (preset PIN)
6 - Nov  5 16:40:52 desk-01 catalog-auth[8991]: sign-in failed for card 29681 from 10.42.158.213
7 - Nov  5 16:41:18 desk-01 catalog-auth[8991]: sign-in failed for card 41108 from 10.42.9.50
8 - Nov  5 16:41:20 desk-01 catalog-auth[8991]: sign-in failed for card 29681 from 10.42.9.50
9 - Nov  5 16:42:35 desk-01 catalog-auth[8991]: sign-in failed for card 42240 from 10.42.123.50
10 - Nov  5 16:42:39 desk-01 catalog-auth[8991]: sign-in failed for card 10308 from 10.42.158.213
11 - Nov  5 16:42:43 desk-01 catalog-auth[8991]: sign-in failed for card 43888 from 10.42.123.50
12 - Nov  5 16:42:50 desk-01 catalog-auth[8991]: sign-in failed for card 98676 from 10.42.123.50
13 - Nov  5 16:42:55 desk-01 catalog-auth[8991]: sign-in failed for card 51617 from 10.42.123.50
14 - Nov  5 16:43:49 desk-01 catalog-auth[8991]: sign-in accepted for card 31693 from 10.42.158.213
15 - Nov  5 16:44:24 desk-01 catalog-auth[8991]: sign-in failed for card 51617 from 10.42.4.127
16 - Nov  5 16:54:05 desk-01 catalog-auth[8991]: sign-in failed for card 43888 from 10.42.123.50
```

- **A.** `10.42.123.50`: 6 failed sign-ins, password spraying
- **B.** `10.42.123.50`: 4 failed sign-ins, password spraying
- **C.** `10.42.123.50`: 4 failed sign-ins, online guessing against one account
- **D.** `10.42.123.50`: 4 failed sign-ins, credential stuffing

## Problem 2

Which source has the most failed sign-ins from 16:18:00 to 16:22:59 inclusive, how many, and which pattern do they show?

```text
1 - Apr  4 16:09:06 desk-01 catalog-auth[8255]: sign-in failed for card 85891 from 10.42.220.166
2 - Apr  4 16:10:47 desk-01 catalog-auth[8255]: sign-in failed for card 85891 from 10.42.220.166
3 - Apr  4 16:11:55 desk-01 catalog-auth[8255]: sign-in failed for card 85891 from 10.42.220.166
4 - Apr  4 16:15:14 desk-01 catalog-auth[8255]: sign-in failed for card 85891 from 10.42.220.166
5 - Apr  4 16:19:50 desk-01 catalog-auth[8255]: sign-in failed for card 40109 from 10.42.220.166
6 - Apr  4 16:20:02 desk-01 catalog-auth[8255]: sign-in accepted for card 67743 from 10.42.73.10
7 - Apr  4 16:20:30 desk-01 catalog-auth[8255]: sign-in failed for card 85891 from 10.42.249.253
8 - Apr  4 16:20:53 desk-01 catalog-auth[8255]: sign-in failed for card 81160 from 10.42.73.10 (preset PIN)
9 - Apr  4 16:20:58 desk-01 catalog-auth[8255]: sign-in failed for card 40109 from 10.42.73.10 (preset PIN)
10 - Apr  4 16:21:03 desk-01 catalog-auth[8255]: sign-in failed for card 28605 from 10.42.73.10 (preset PIN)
11 - Apr  4 16:21:07 desk-01 catalog-auth[8255]: sign-in failed for card 85891 from 10.42.73.10 (preset PIN)
12 - Apr  4 16:21:22 desk-01 catalog-auth[8255]: sign-in failed for card 37146 from 10.42.73.10 (preset PIN)
13 - Apr  4 16:29:15 desk-01 catalog-auth[8255]: sign-in failed for card 85891 from 10.42.220.166
14 - Apr  4 16:30:27 desk-01 catalog-auth[8255]: sign-in failed for card 85891 from 10.42.220.166
```

- **A.** `10.42.73.10`: 5 failed sign-ins, credential stuffing
- **B.** `10.42.73.10`: 5 failed sign-ins, password spraying
- **C.** `10.42.73.10`: 5 failed sign-ins, online guessing against one account
- **D.** `10.42.73.10`: 6 failed sign-ins, credential stuffing

## Problem 3

Which source has the most failed sign-ins from 20:18:00 to 20:22:59 inclusive, how many, and which pattern do they show?

```text
1 - Jan 27 20:11:02 desk-01 catalog-auth[3281]: sign-in failed for card 26450 from 10.42.14.28
2 - Jan 27 20:11:19 desk-01 catalog-auth[3281]: sign-in failed for card 26450 from 10.42.14.28
3 - Jan 27 20:18:22 desk-01 catalog-auth[3281]: sign-in failed for card 83493 from 10.42.14.28
4 - Jan 27 20:18:27 desk-01 catalog-auth[3281]: sign-in failed for card 80561 from 10.42.14.28
5 - Jan 27 20:18:32 desk-01 catalog-auth[3281]: sign-in failed for card 31396 from 10.42.14.28
6 - Jan 27 20:18:34 desk-01 catalog-auth[3281]: sign-in failed for card 45189 from 10.42.14.28
7 - Jan 27 20:18:35 desk-01 catalog-auth[3281]: sign-in failed for card 26450 from 10.42.14.28
8 - Jan 27 20:18:44 desk-01 catalog-auth[3281]: sign-in failed for card 16581 from 10.42.14.28
9 - Jan 27 20:20:01 desk-01 catalog-auth[3281]: sign-in failed for card 16581 from 10.42.128.198
10 - Jan 27 20:20:03 desk-01 catalog-auth[3281]: sign-in failed for card 45189 from 10.42.128.198 (preset PIN)
11 - Jan 27 20:20:31 desk-01 catalog-auth[3281]: sign-in accepted for card 31396 from 10.42.14.28
12 - Jan 27 20:20:47 desk-01 catalog-auth[3281]: sign-in failed for card 83493 from 10.42.36.61 (preset PIN)
13 - Jan 27 20:20:50 desk-01 catalog-auth[3281]: sign-in failed for card 45189 from 10.42.13.31
14 - Jan 27 20:21:12 desk-01 catalog-auth[3281]: sign-in failed for card 10574 from 10.42.36.61 (preset PIN)
15 - Jan 27 20:21:44 desk-01 catalog-auth[3281]: sign-in failed for card 80561 from 10.42.13.31 (preset PIN)
16 - Jan 27 20:22:15 desk-01 catalog-auth[3281]: sign-in failed for card 16581 from 10.42.13.31
```

- **A.** `10.42.14.28`: 7 failed sign-ins, password spraying
- **B.** `10.42.14.28`: 6 failed sign-ins, online guessing against one account
- **C.** `10.42.14.28`: 8 failed sign-ins, password spraying
- **D.** `10.42.14.28`: 6 failed sign-ins, password spraying

## Problem 4

Which source has the most failed sign-ins from 13:15:00 to 13:24:59 inclusive, how many, and which pattern do they show?

```text
1 - Feb  8 13:05:40 desk-01 catalog-auth[9744]: sign-in failed for card 94648 from 10.42.145.24
2 - Feb  8 13:15:54 desk-01 catalog-auth[9744]: sign-in accepted for card 12598 from 10.42.145.24
3 - Feb  8 13:17:12 desk-01 catalog-auth[9744]: sign-in failed for card 35208 from 10.42.145.24
4 - Feb  8 13:17:41 desk-01 catalog-auth[9744]: sign-in failed for card 35208 from 10.42.145.24
5 - Feb  8 13:18:16 desk-01 catalog-auth[9744]: sign-in failed for card 73877 from 10.42.203.35
6 - Feb  8 13:19:14 desk-01 catalog-auth[9744]: sign-in failed for card 35208 from 10.42.145.24
7 - Feb  8 13:19:37 desk-01 catalog-auth[9744]: sign-in failed for card 15527 from 10.42.243.63
8 - Feb  8 13:21:07 desk-01 catalog-auth[9744]: sign-in failed for card 35208 from 10.42.145.24
9 - Feb  8 13:21:46 desk-01 catalog-auth[9744]: sign-in accepted for card 15527 from 10.42.116.29
10 - Feb  8 13:22:25 desk-01 catalog-auth[9744]: sign-in failed for card 35208 from 10.42.203.35 (preset PIN)
11 - Feb  8 13:25:35 desk-01 catalog-auth[9744]: sign-in failed for card 94648 from 10.42.145.24
```

- **A.** `10.42.145.24`: 6 failed sign-ins, online guessing against one account
- **B.** `10.42.145.24`: 4 failed sign-ins, online guessing against one account
- **C.** `10.42.145.24`: 4 failed sign-ins, password spraying
- **D.** `10.42.145.24`: 5 failed sign-ins, online guessing against one account

## Problem 5

Which source has the most failed sign-ins from 19:12:00 to 19:21:59 inclusive, how many, and which pattern do they show?

```text
1 - Jan 15 19:03:27 desk-01 catalog-auth[8851]: sign-in failed for card 75476 from 10.42.92.69
2 - Jan 15 19:06:26 desk-01 catalog-auth[8851]: sign-in failed for card 75476 from 10.42.92.69
3 - Jan 15 19:12:28 desk-01 catalog-auth[8851]: sign-in failed for card 69021 from 10.42.92.69 (preset PIN)
4 - Jan 15 19:12:29 desk-01 catalog-auth[8851]: sign-in accepted for card 68302 from 10.42.212.251
5 - Jan 15 19:12:38 desk-01 catalog-auth[8851]: sign-in failed for card 43261 from 10.42.141.136
6 - Jan 15 19:14:21 desk-01 catalog-auth[8851]: sign-in failed for card 75946 from 10.42.212.251
7 - Jan 15 19:14:33 desk-01 catalog-auth[8851]: sign-in failed for card 43261 from 10.42.141.136
8 - Jan 15 19:14:52 desk-01 catalog-auth[8851]: sign-in failed for card 43261 from 10.42.92.69
9 - Jan 15 19:15:02 desk-01 catalog-auth[8851]: sign-in failed for card 77300 from 10.42.212.251
10 - Jan 15 19:15:38 desk-01 catalog-auth[8851]: sign-in failed for card 68302 from 10.42.92.69
11 - Jan 15 19:15:45 desk-01 catalog-auth[8851]: sign-in failed for card 43261 from 10.42.141.136
12 - Jan 15 19:17:12 desk-01 catalog-auth[8851]: sign-in failed for card 43261 from 10.42.141.136
13 - Jan 15 19:17:22 desk-01 catalog-auth[8851]: sign-in accepted for card 43261 from 10.42.141.136
14 - Jan 15 19:17:34 desk-01 catalog-auth[8851]: sign-in failed for card 43261 from 10.42.141.136
15 - Jan 15 19:18:56 desk-01 catalog-auth[8851]: sign-in failed for card 13922 from 10.42.115.161 (preset PIN)
16 - Jan 15 19:20:06 desk-01 catalog-auth[8851]: sign-in failed for card 43261 from 10.42.141.136
17 - Jan 15 19:20:58 desk-01 catalog-auth[8851]: sign-in failed for card 75476 from 10.42.115.161 (preset PIN)
18 - Jan 15 19:21:01 desk-01 catalog-auth[8851]: sign-in failed for card 43261 from 10.42.92.69
19 - Jan 15 19:21:15 desk-01 catalog-auth[8851]: sign-in failed for card 75946 from 10.42.212.251
20 - Jan 15 19:21:48 desk-01 catalog-auth[8851]: sign-in failed for card 68302 from 10.42.92.69
21 - Jan 15 19:26:42 desk-01 catalog-auth[8851]: sign-in failed for card 75476 from 10.42.92.69
22 - Jan 15 19:30:19 desk-01 catalog-auth[8851]: sign-in failed for card 75476 from 10.42.92.69
23 - Jan 15 19:30:37 desk-01 catalog-auth[8851]: sign-in failed for card 75476 from 10.42.92.69
```

- **A.** `10.42.141.136`: 7 failed sign-ins, online guessing against one account
- **B.** `10.42.141.136`: 6 failed sign-ins, password spraying
- **C.** `10.42.141.136`: 6 failed sign-ins, credential stuffing
- **D.** `10.42.141.136`: 6 failed sign-ins, online guessing against one account

## Problem 6

Which source has the most failed sign-ins from 18:00:00 to 18:09:59 inclusive, how many, and which pattern do they show?

```text
1 - Nov 28 17:59:34 desk-01 catalog-auth[8012]: sign-in failed for card 98397 from 10.42.120.144
2 - Nov 28 18:00:02 desk-01 catalog-auth[8012]: sign-in failed for card 49047 from 10.42.247.208
3 - Nov 28 18:00:16 desk-01 catalog-auth[8012]: sign-in accepted for card 71531 from 10.42.247.208
4 - Nov 28 18:02:05 desk-01 catalog-auth[8012]: sign-in accepted for card 49047 from 10.42.247.208
5 - Nov 28 18:02:17 desk-01 catalog-auth[8012]: sign-in failed for card 98397 from 10.42.163.147
6 - Nov 28 18:02:19 desk-01 catalog-auth[8012]: sign-in failed for card 72989 from 10.42.163.147
7 - Nov 28 18:02:26 desk-01 catalog-auth[8012]: sign-in failed for card 44301 from 10.42.163.147
8 - Nov 28 18:02:31 desk-01 catalog-auth[8012]: sign-in failed for card 99555 from 10.42.163.147
9 - Nov 28 18:02:37 desk-01 catalog-auth[8012]: sign-in failed for card 49047 from 10.42.163.147
10 - Nov 28 18:06:08 desk-01 catalog-auth[8012]: sign-in failed for card 72989 from 10.42.120.144
11 - Nov 28 18:06:16 desk-01 catalog-auth[8012]: sign-in failed for card 72989 from 10.42.247.208 (preset PIN)
12 - Nov 28 18:06:50 desk-01 catalog-auth[8012]: sign-in failed for card 24755 from 10.42.247.208 (preset PIN)
13 - Nov 28 18:06:51 desk-01 catalog-auth[8012]: sign-in failed for card 72989 from 10.42.26.73
14 - Nov 28 18:07:21 desk-01 catalog-auth[8012]: sign-in failed for card 20852 from 10.42.247.208
15 - Nov 28 18:07:27 desk-01 catalog-auth[8012]: sign-in accepted for card 49047 from 10.42.247.208
16 - Nov 28 18:08:22 desk-01 catalog-auth[8012]: sign-in failed for card 86913 from 10.42.120.144
17 - Nov 28 18:08:28 desk-01 catalog-auth[8012]: sign-in failed for card 86913 from 10.42.26.73
18 - Nov 28 18:10:25 desk-01 catalog-auth[8012]: sign-in failed for card 98397 from 10.42.120.144
19 - Nov 28 18:14:52 desk-01 catalog-auth[8012]: sign-in failed for card 98397 from 10.42.120.144
```

- **A.** `10.42.120.144`: 5 failed sign-ins, password spraying
- **B.** `10.42.163.147`: 5 failed sign-ins, password spraying
- **C.** `10.42.163.147`: 5 failed sign-ins, online guessing against one account
- **D.** `10.42.163.147`: 5 failed sign-ins, credential stuffing

## Problem 7

Which source has the most failed sign-ins from 18:35:00 to 18:44:59 inclusive, how many, and which pattern do they show?

```text
1 - Apr 15 18:29:40 desk-01 catalog-auth[3010]: sign-in failed for card 81380 from 10.42.230.41
2 - Apr 15 18:31:21 desk-01 catalog-auth[3010]: sign-in failed for card 81380 from 10.42.230.41
3 - Apr 15 18:32:39 desk-01 catalog-auth[3010]: sign-in failed for card 81380 from 10.42.230.41
4 - Apr 15 18:35:24 desk-01 catalog-auth[3010]: sign-in failed for card 46986 from 10.42.180.18
5 - Apr 15 18:36:09 desk-01 catalog-auth[3010]: sign-in accepted for card 51370 from 10.42.180.18
6 - Apr 15 18:36:42 desk-01 catalog-auth[3010]: sign-in accepted for card 22339 from 10.42.180.18
7 - Apr 15 18:37:03 desk-01 catalog-auth[3010]: sign-in failed for card 56656 from 10.42.180.18 (preset PIN)
8 - Apr 15 18:37:17 desk-01 catalog-auth[3010]: sign-in failed for card 30553 from 10.42.145.147
9 - Apr 15 18:37:22 desk-01 catalog-auth[3010]: sign-in accepted for card 46986 from 10.42.135.37
10 - Apr 15 18:38:23 desk-01 catalog-auth[3010]: sign-in failed for card 30495 from 10.42.135.37 (preset PIN)
11 - Apr 15 18:38:34 desk-01 catalog-auth[3010]: sign-in failed for card 46986 from 10.42.135.37 (preset PIN)
12 - Apr 15 18:38:36 desk-01 catalog-auth[3010]: sign-in failed for card 39432 from 10.42.135.37 (preset PIN)
13 - Apr 15 18:38:37 desk-01 catalog-auth[3010]: sign-in failed for card 81380 from 10.42.135.37 (preset PIN)
14 - Apr 15 18:38:46 desk-01 catalog-auth[3010]: sign-in failed for card 46986 from 10.42.135.37 (preset PIN)
15 - Apr 15 18:38:49 desk-01 catalog-auth[3010]: sign-in failed for card 51370 from 10.42.135.37 (preset PIN)
16 - Apr 15 18:39:40 desk-01 catalog-auth[3010]: sign-in failed for card 27811 from 10.42.180.18
17 - Apr 15 18:40:10 desk-01 catalog-auth[3010]: sign-in failed for card 78361 from 10.42.145.147 (preset PIN)
18 - Apr 15 18:41:36 desk-01 catalog-auth[3010]: sign-in failed for card 30553 from 10.42.145.147 (preset PIN)
19 - Apr 15 18:41:52 desk-01 catalog-auth[3010]: sign-in failed for card 51370 from 10.42.180.18
20 - Apr 15 18:43:24 desk-01 catalog-auth[3010]: sign-in failed for card 81380 from 10.42.145.147
21 - Apr 15 18:43:46 desk-01 catalog-auth[3010]: sign-in failed for card 30553 from 10.42.230.41
22 - Apr 15 18:43:52 desk-01 catalog-auth[3010]: sign-in accepted for card 39432 from 10.42.135.37
23 - Apr 15 18:44:16 desk-01 catalog-auth[3010]: sign-in failed for card 51370 from 10.42.180.18
24 - Apr 15 18:45:11 desk-01 catalog-auth[3010]: sign-in failed for card 81380 from 10.42.230.41
25 - Apr 15 18:45:58 desk-01 catalog-auth[3010]: sign-in failed for card 81380 from 10.42.230.41
26 - Apr 15 18:51:38 desk-01 catalog-auth[3010]: sign-in failed for card 81380 from 10.42.230.41
27 - Apr 15 18:55:07 desk-01 catalog-auth[3010]: sign-in failed for card 81380 from 10.42.230.41
```

- **A.** `10.42.135.37`: 8 failed sign-ins, credential stuffing
- **B.** `10.42.135.37`: 6 failed sign-ins, credential stuffing
- **C.** `10.42.135.37`: 6 failed sign-ins, online guessing against one account
- **D.** `10.42.135.37`: 6 failed sign-ins, password spraying

## Problem 8

Which source has the most failed sign-ins from 11:10:00 to 11:19:59 inclusive, how many, and which pattern do they show?

```text
1 - Mar 11 10:59:27 desk-01 catalog-auth[4544]: sign-in failed for card 90853 from 10.42.224.94
2 - Mar 11 11:00:05 desk-01 catalog-auth[4544]: sign-in failed for card 90853 from 10.42.224.94
3 - Mar 11 11:00:06 desk-01 catalog-auth[4544]: sign-in failed for card 90853 from 10.42.224.94
4 - Mar 11 11:08:28 desk-01 catalog-auth[4544]: sign-in failed for card 90853 from 10.42.224.94
5 - Mar 11 11:10:16 desk-01 catalog-auth[4544]: sign-in failed for card 28175 from 10.42.224.94 (preset PIN)
6 - Mar 11 11:10:34 desk-01 catalog-auth[4544]: sign-in failed for card 47526 from 10.42.224.94 (preset PIN)
7 - Mar 11 11:10:37 desk-01 catalog-auth[4544]: sign-in failed for card 82204 from 10.42.224.94 (preset PIN)
8 - Mar 11 11:10:39 desk-01 catalog-auth[4544]: sign-in failed for card 34556 from 10.42.224.94 (preset PIN)
9 - Mar 11 11:10:41 desk-01 catalog-auth[4544]: sign-in failed for card 90853 from 10.42.224.94 (preset PIN)
10 - Mar 11 11:12:24 desk-01 catalog-auth[4544]: sign-in accepted for card 82204 from 10.42.224.94
11 - Mar 11 11:13:26 desk-01 catalog-auth[4544]: sign-in failed for card 34598 from 10.42.29.2
12 - Mar 11 11:13:49 desk-01 catalog-auth[4544]: sign-in failed for card 82204 from 10.42.58.181
13 - Mar 11 11:14:16 desk-01 catalog-auth[4544]: sign-in failed for card 62279 from 10.42.33.131
14 - Mar 11 11:14:45 desk-01 catalog-auth[4544]: sign-in failed for card 23867 from 10.42.33.131 (preset PIN)
15 - Mar 11 11:14:59 desk-01 catalog-auth[4544]: sign-in failed for card 82204 from 10.42.58.181
16 - Mar 11 11:17:02 desk-01 catalog-auth[4544]: sign-in failed for card 62279 from 10.42.58.181
17 - Mar 11 11:17:05 desk-01 catalog-auth[4544]: sign-in accepted for card 19679 from 10.42.224.94
18 - Mar 11 11:24:27 desk-01 catalog-auth[4544]: sign-in failed for card 90853 from 10.42.224.94
19 - Mar 11 11:30:59 desk-01 catalog-auth[4544]: sign-in failed for card 90853 from 10.42.224.94
```

- **A.** `10.42.224.94`: 5 failed sign-ins, credential stuffing
- **B.** `10.42.224.94`: 11 failed sign-ins, credential stuffing
- **C.** `10.42.224.94`: 5 failed sign-ins, online guessing against one account
- **D.** `10.42.224.94`: 7 failed sign-ins, credential stuffing

## Problem 9

Which source has the most failed sign-ins from 20:29:00 to 20:33:59 inclusive, how many, and which pattern do they show?

```text
1 - Jun 12 20:24:21 desk-01 catalog-auth[5382]: sign-in failed for card 55702 from 10.42.115.15
2 - Jun 12 20:28:57 desk-01 catalog-auth[5382]: sign-in failed for card 55702 from 10.42.115.15
3 - Jun 12 20:29:41 desk-01 catalog-auth[5382]: sign-in failed for card 26935 from 10.42.115.15
4 - Jun 12 20:29:43 desk-01 catalog-auth[5382]: sign-in failed for card 52517 from 10.42.16.88
5 - Jun 12 20:29:52 desk-01 catalog-auth[5382]: sign-in failed for card 70028 from 10.42.16.88
6 - Jun 12 20:29:53 desk-01 catalog-auth[5382]: sign-in failed for card 55702 from 10.42.16.88
7 - Jun 12 20:29:56 desk-01 catalog-auth[5382]: sign-in failed for card 26935 from 10.42.16.88
8 - Jun 12 20:30:02 desk-01 catalog-auth[5382]: sign-in failed for card 11825 from 10.42.115.15
9 - Jun 12 20:30:28 desk-01 catalog-auth[5382]: sign-in failed for card 82177 from 10.42.115.15
10 - Jun 12 20:30:35 desk-01 catalog-auth[5382]: sign-in accepted for card 37296 from 10.42.171.166
11 - Jun 12 20:31:40 desk-01 catalog-auth[5382]: sign-in accepted for card 37296 from 10.42.171.166
12 - Jun 12 20:31:52 desk-01 catalog-auth[5382]: sign-in accepted for card 54814 from 10.42.16.88
13 - Jun 12 20:32:21 desk-01 catalog-auth[5382]: sign-in failed for card 82177 from 10.42.171.166 (preset PIN)
14 - Jun 12 20:32:41 desk-01 catalog-auth[5382]: sign-in failed for card 11825 from 10.42.171.166
```

- **A.** `10.42.16.88`: 4 failed sign-ins, online guessing against one account
- **B.** `10.42.16.88`: 4 failed sign-ins, credential stuffing
- **C.** `10.42.16.88`: 4 failed sign-ins, password spraying
- **D.** `10.42.16.88`: 5 failed sign-ins, password spraying

## Problem 10

Which source has the most failed sign-ins from 20:15:00 to 20:24:59 inclusive, how many, and which pattern do they show?

```text
1 - Apr  7 20:05:29 desk-01 catalog-auth[8924]: sign-in failed for card 24772 from 10.42.209.124
2 - Apr  7 20:14:38 desk-01 catalog-auth[8924]: sign-in failed for card 24772 from 10.42.209.124
3 - Apr  7 20:15:31 desk-01 catalog-auth[8924]: sign-in accepted for card 14338 from 10.42.64.32
4 - Apr  7 20:16:47 desk-01 catalog-auth[8924]: sign-in failed for card 96168 from 10.42.104.51
5 - Apr  7 20:17:27 desk-01 catalog-auth[8924]: sign-in failed for card 24772 from 10.42.209.124
6 - Apr  7 20:17:40 desk-01 catalog-auth[8924]: sign-in failed for card 79868 from 10.42.182.249
7 - Apr  7 20:18:18 desk-01 catalog-auth[8924]: sign-in failed for card 92246 from 10.42.104.51
8 - Apr  7 20:18:43 desk-01 catalog-auth[8924]: sign-in failed for card 79868 from 10.42.182.249
9 - Apr  7 20:19:57 desk-01 catalog-auth[8924]: sign-in failed for card 14338 from 10.42.64.32
10 - Apr  7 20:20:02 desk-01 catalog-auth[8924]: sign-in failed for card 79868 from 10.42.182.249
11 - Apr  7 20:21:46 desk-01 catalog-auth[8924]: sign-in failed for card 79868 from 10.42.182.249
12 - Apr  7 20:21:54 desk-01 catalog-auth[8924]: sign-in failed for card 79868 from 10.42.182.249
13 - Apr  7 20:22:20 desk-01 catalog-auth[8924]: sign-in failed for card 54407 from 10.42.64.32
14 - Apr  7 20:24:45 desk-01 catalog-auth[8924]: sign-in failed for card 40428 from 10.42.64.32
15 - Apr  7 20:24:59 desk-01 catalog-auth[8924]: sign-in failed for card 92246 from 10.42.64.32
16 - Apr  7 20:31:28 desk-01 catalog-auth[8924]: sign-in failed for card 24772 from 10.42.209.124
17 - Apr  7 20:34:32 desk-01 catalog-auth[8924]: sign-in failed for card 24772 from 10.42.209.124
18 - Apr  7 20:35:18 desk-01 catalog-auth[8924]: sign-in failed for card 24772 from 10.42.209.124
19 - Apr  7 20:36:14 desk-01 catalog-auth[8924]: sign-in failed for card 24772 from 10.42.209.124
```

- **A.** `10.42.182.249`: 5 failed sign-ins, password spraying
- **B.** `10.42.182.249`: 5 failed sign-ins, online guessing against one account
- **C.** `10.42.209.124`: 7 failed sign-ins, online guessing against one account
- **D.** `10.42.182.249`: 5 failed sign-ins, credential stuffing

## Problem 11

Which source has the most failed sign-ins from 10:30:00 to 10:34:59 inclusive, how many, and which pattern do they show?

```text
1 - Jun  6 10:20:34 desk-01 catalog-auth[1537]: sign-in failed for card 82717 from 10.42.114.38
2 - Jun  6 10:31:06 desk-01 catalog-auth[1537]: sign-in failed for card 40701 from 10.42.139.2
3 - Jun  6 10:31:09 desk-01 catalog-auth[1537]: sign-in failed for card 82717 from 10.42.139.2
4 - Jun  6 10:31:16 desk-01 catalog-auth[1537]: sign-in failed for card 80410 from 10.42.139.2
5 - Jun  6 10:31:23 desk-01 catalog-auth[1537]: sign-in failed for card 94117 from 10.42.139.2
6 - Jun  6 10:31:53 desk-01 catalog-auth[1537]: sign-in failed for card 16165 from 10.42.114.38
7 - Jun  6 10:31:56 desk-01 catalog-auth[1537]: sign-in accepted for card 69328 from 10.42.139.2
8 - Jun  6 10:32:08 desk-01 catalog-auth[1537]: sign-in failed for card 16165 from 10.42.11.251
9 - Jun  6 10:33:01 desk-01 catalog-auth[1537]: sign-in accepted for card 40701 from 10.42.11.251
10 - Jun  6 10:34:43 desk-01 catalog-auth[1537]: sign-in accepted for card 94117 from 10.42.114.38
11 - Jun  6 10:39:54 desk-01 catalog-auth[1537]: sign-in failed for card 82717 from 10.42.114.38
12 - Jun  6 10:40:07 desk-01 catalog-auth[1537]: sign-in failed for card 82717 from 10.42.114.38
13 - Jun  6 10:43:13 desk-01 catalog-auth[1537]: sign-in failed for card 82717 from 10.42.114.38
14 - Jun  6 10:44:25 desk-01 catalog-auth[1537]: sign-in failed for card 82717 from 10.42.114.38
```

- **A.** `10.42.139.2`: 4 failed sign-ins, credential stuffing
- **B.** `10.42.139.2`: 5 failed sign-ins, password spraying
- **C.** `10.42.139.2`: 4 failed sign-ins, online guessing against one account
- **D.** `10.42.139.2`: 4 failed sign-ins, password spraying

## Problem 12

Which source has the most failed sign-ins from 10:14:00 to 10:23:59 inclusive, how many, and which pattern do they show?

```text
1 - Dec 18 10:05:00 desk-01 catalog-auth[4744]: sign-in failed for card 93367 from 10.42.114.175
2 - Dec 18 10:08:50 desk-01 catalog-auth[4744]: sign-in failed for card 93367 from 10.42.114.175
3 - Dec 18 10:11:27 desk-01 catalog-auth[4744]: sign-in failed for card 93367 from 10.42.114.175
4 - Dec 18 10:15:31 desk-01 catalog-auth[4744]: sign-in accepted for card 39486 from 10.42.243.189
5 - Dec 18 10:15:41 desk-01 catalog-auth[4744]: sign-in failed for card 47909 from 10.42.243.189
6 - Dec 18 10:15:46 desk-01 catalog-auth[4744]: sign-in failed for card 70263 from 10.42.243.189
7 - Dec 18 10:16:10 desk-01 catalog-auth[4744]: sign-in failed for card 68665 from 10.42.165.166
8 - Dec 18 10:16:11 desk-01 catalog-auth[4744]: sign-in accepted for card 93367 from 10.42.114.175
9 - Dec 18 10:16:44 desk-01 catalog-auth[4744]: sign-in failed for card 28543 from 10.42.181.159
10 - Dec 18 10:18:00 desk-01 catalog-auth[4744]: sign-in failed for card 28543 from 10.42.181.159
11 - Dec 18 10:18:54 desk-01 catalog-auth[4744]: sign-in failed for card 47909 from 10.42.165.166
12 - Dec 18 10:19:12 desk-01 catalog-auth[4744]: sign-in failed for card 28543 from 10.42.181.159
13 - Dec 18 10:20:28 desk-01 catalog-auth[4744]: sign-in failed for card 60023 from 10.42.243.189 (preset PIN)
14 - Dec 18 10:21:31 desk-01 catalog-auth[4744]: sign-in failed for card 39486 from 10.42.243.189
15 - Dec 18 10:21:47 desk-01 catalog-auth[4744]: sign-in failed for card 28543 from 10.42.181.159
16 - Dec 18 10:22:11 desk-01 catalog-auth[4744]: sign-in failed for card 70263 from 10.42.114.175
17 - Dec 18 10:22:53 desk-01 catalog-auth[4744]: sign-in failed for card 28543 from 10.42.181.159
18 - Dec 18 10:22:58 desk-01 catalog-auth[4744]: sign-in accepted for card 28543 from 10.42.165.166
19 - Dec 18 10:23:22 desk-01 catalog-auth[4744]: sign-in failed for card 92323 from 10.42.165.166
20 - Dec 18 10:23:25 desk-01 catalog-auth[4744]: sign-in failed for card 97213 from 10.42.165.166
21 - Dec 18 10:29:43 desk-01 catalog-auth[4744]: sign-in failed for card 93367 from 10.42.114.175
22 - Dec 18 10:31:34 desk-01 catalog-auth[4744]: sign-in failed for card 93367 from 10.42.114.175
23 - Dec 18 10:31:43 desk-01 catalog-auth[4744]: sign-in failed for card 93367 from 10.42.114.175
```

- **A.** `10.42.181.159`: 5 failed sign-ins, credential stuffing
- **B.** `10.42.181.159`: 5 failed sign-ins, online guessing against one account
- **C.** `10.42.114.175`: 7 failed sign-ins, online guessing against one account
- **D.** `10.42.181.159`: 5 failed sign-ins, password spraying
