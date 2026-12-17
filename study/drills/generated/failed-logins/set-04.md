# Count failed sign-ins and name the pattern: set 04

Kind `failed-logins`, seed 4, 12 problems. Framework: LO-4.4.D, EK-4.4.D.1, EK-4.4.D.3, EK-4.4.D.4.

The problems are those of `apcy drills generate --kind failed-logins --seed 4 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-04-answers.md).

Each problem prints rows from the library catalog's sign-in service; patrons sign in with a five-digit card number. Count only `sign-in failed` rows, only inside the stated window, grouped by the address after `from`. Then name the pattern the busiest source shows: repeated failures for one card are online guessing against one account; failures for many different cards within seconds are password spraying; a burst the service flags `(preset PIN)` (the starting PIN printed on new cards, a default credential) is credential stuffing.

## Problem 1

Which source has the most failed sign-ins from 16:06:00 to 16:15:59 inclusive, how many, and which pattern do they show?

```text
1 - Jan  9 15:55:28 desk-01 catalog-auth[5107]: sign-in failed for card 72781 from 10.42.90.247
2 - Jan  9 15:57:56 desk-01 catalog-auth[5107]: sign-in failed for card 72781 from 10.42.90.247
3 - Jan  9 15:59:30 desk-01 catalog-auth[5107]: sign-in failed for card 72781 from 10.42.90.247
4 - Jan  9 16:06:30 desk-01 catalog-auth[5107]: sign-in failed for card 79451 from 10.42.90.247
5 - Jan  9 16:06:32 desk-01 catalog-auth[5107]: sign-in failed for card 79451 from 10.42.90.247
6 - Jan  9 16:07:07 desk-01 catalog-auth[5107]: sign-in failed for card 79174 from 10.42.236.92
7 - Jan  9 16:07:12 desk-01 catalog-auth[5107]: sign-in failed for card 79451 from 10.42.236.92
8 - Jan  9 16:08:00 desk-01 catalog-auth[5107]: sign-in failed for card 71516 from 10.42.206.46
9 - Jan  9 16:09:46 desk-01 catalog-auth[5107]: sign-in failed for card 79451 from 10.42.90.247
10 - Jan  9 16:09:48 desk-01 catalog-auth[5107]: sign-in failed for card 71516 from 10.42.187.228
11 - Jan  9 16:09:50 desk-01 catalog-auth[5107]: sign-in failed for card 13058 from 10.42.206.46
12 - Jan  9 16:10:16 desk-01 catalog-auth[5107]: sign-in failed for card 79451 from 10.42.90.247
13 - Jan  9 16:10:46 desk-01 catalog-auth[5107]: sign-in failed for card 13058 from 10.42.236.92
14 - Jan  9 16:10:57 desk-01 catalog-auth[5107]: sign-in failed for card 13058 from 10.42.187.228
15 - Jan  9 16:11:01 desk-01 catalog-auth[5107]: sign-in failed for card 79451 from 10.42.90.247
16 - Jan  9 16:12:56 desk-01 catalog-auth[5107]: sign-in failed for card 53367 from 10.42.187.228
17 - Jan  9 16:14:24 desk-01 catalog-auth[5107]: sign-in failed for card 54772 from 10.42.187.228
18 - Jan  9 16:14:46 desk-01 catalog-auth[5107]: sign-in failed for card 54772 from 10.42.206.46
19 - Jan  9 16:14:51 desk-01 catalog-auth[5107]: sign-in accepted for card 53367 from 10.42.206.46
20 - Jan  9 16:15:02 desk-01 catalog-auth[5107]: sign-in failed for card 79451 from 10.42.90.247
21 - Jan  9 16:15:37 desk-01 catalog-auth[5107]: sign-in failed for card 79451 from 10.42.90.247
22 - Jan  9 16:16:17 desk-01 catalog-auth[5107]: sign-in failed for card 72781 from 10.42.90.247
23 - Jan  9 16:17:12 desk-01 catalog-auth[5107]: sign-in failed for card 72781 from 10.42.90.247
24 - Jan  9 16:17:25 desk-01 catalog-auth[5107]: sign-in failed for card 72781 from 10.42.90.247
25 - Jan  9 16:18:34 desk-01 catalog-auth[5107]: sign-in failed for card 72781 from 10.42.90.247
26 - Jan  9 16:23:40 desk-01 catalog-auth[5107]: sign-in failed for card 72781 from 10.42.90.247
```

- **A.** `10.42.90.247`: 7 failed sign-ins, password spraying
- **B.** `10.42.90.247`: 7 failed sign-ins, online guessing against one account
- **C.** `10.42.90.247`: 15 failed sign-ins, online guessing against one account
- **D.** `10.42.90.247`: 7 failed sign-ins, credential stuffing

## Problem 2

Which source has the most failed sign-ins from 12:38:00 to 12:47:59 inclusive, how many, and which pattern do they show?

```text
1 - Jun 22 12:27:10 desk-01 catalog-auth[3680]: sign-in failed for card 16798 from 10.42.12.97
2 - Jun 22 12:35:32 desk-01 catalog-auth[3680]: sign-in failed for card 16798 from 10.42.12.97
3 - Jun 22 12:37:30 desk-01 catalog-auth[3680]: sign-in failed for card 16798 from 10.42.12.97
4 - Jun 22 12:38:39 desk-01 catalog-auth[3680]: sign-in accepted for card 37077 from 10.42.76.111
5 - Jun 22 12:41:48 desk-01 catalog-auth[3680]: sign-in failed for card 37077 from 10.42.76.111
6 - Jun 22 12:41:52 desk-01 catalog-auth[3680]: sign-in failed for card 31621 from 10.42.76.111
7 - Jun 22 12:41:54 desk-01 catalog-auth[3680]: sign-in failed for card 64680 from 10.42.76.111
8 - Jun 22 12:42:09 desk-01 catalog-auth[3680]: sign-in failed for card 16798 from 10.42.76.111
9 - Jun 22 12:45:59 desk-01 catalog-auth[3680]: sign-in failed for card 95342 from 10.42.12.97
10 - Jun 22 12:46:29 desk-01 catalog-auth[3680]: sign-in failed for card 64680 from 10.42.8.77
11 - Jun 22 12:47:54 desk-01 catalog-auth[3680]: sign-in accepted for card 30066 from 10.42.76.111
12 - Jun 22 12:54:08 desk-01 catalog-auth[3680]: sign-in failed for card 16798 from 10.42.12.97
13 - Jun 22 12:57:14 desk-01 catalog-auth[3680]: sign-in failed for card 16798 from 10.42.12.97
```

- **A.** `10.42.76.111`: 4 failed sign-ins, credential stuffing
- **B.** `10.42.76.111`: 4 failed sign-ins, password spraying
- **C.** `10.42.76.111`: 4 failed sign-ins, online guessing against one account
- **D.** `10.42.76.111`: 6 failed sign-ins, password spraying

## Problem 3

Which source has the most failed sign-ins from 18:42:00 to 18:51:59 inclusive, how many, and which pattern do they show?

```text
1 - Jun  6 18:31:27 desk-01 catalog-auth[1942]: sign-in failed for card 75905 from 10.42.150.14
2 - Jun  6 18:33:47 desk-01 catalog-auth[1942]: sign-in failed for card 75905 from 10.42.150.14
3 - Jun  6 18:34:21 desk-01 catalog-auth[1942]: sign-in failed for card 75905 from 10.42.150.14
4 - Jun  6 18:42:07 desk-01 catalog-auth[1942]: sign-in failed for card 62659 from 10.42.150.14
5 - Jun  6 18:43:22 desk-01 catalog-auth[1942]: sign-in failed for card 18176 from 10.42.184.117
6 - Jun  6 18:43:32 desk-01 catalog-auth[1942]: sign-in failed for card 32357 from 10.42.184.117
7 - Jun  6 18:44:13 desk-01 catalog-auth[1942]: sign-in accepted for card 29086 from 10.42.37.140
8 - Jun  6 18:45:09 desk-01 catalog-auth[1942]: sign-in failed for card 29086 from 10.42.37.140
9 - Jun  6 18:45:10 desk-01 catalog-auth[1942]: sign-in accepted for card 18176 from 10.42.150.14
10 - Jun  6 18:45:29 desk-01 catalog-auth[1942]: sign-in failed for card 99264 from 10.42.184.117
11 - Jun  6 18:45:54 desk-01 catalog-auth[1942]: sign-in failed for card 29086 from 10.42.37.140
12 - Jun  6 18:47:06 desk-01 catalog-auth[1942]: sign-in failed for card 29086 from 10.42.37.140
13 - Jun  6 18:47:48 desk-01 catalog-auth[1942]: sign-in failed for card 56040 from 10.42.184.117 (preset PIN)
14 - Jun  6 18:47:53 desk-01 catalog-auth[1942]: sign-in accepted for card 32357 from 10.42.184.117
15 - Jun  6 18:49:18 desk-01 catalog-auth[1942]: sign-in failed for card 15689 from 10.42.184.117
16 - Jun  6 18:50:12 desk-01 catalog-auth[1942]: sign-in failed for card 29086 from 10.42.37.140
17 - Jun  6 18:50:44 desk-01 catalog-auth[1942]: sign-in failed for card 29086 from 10.42.37.140
18 - Jun  6 18:51:35 desk-01 catalog-auth[1942]: sign-in failed for card 29086 from 10.42.37.140
19 - Jun  6 19:00:34 desk-01 catalog-auth[1942]: sign-in failed for card 75905 from 10.42.150.14
20 - Jun  6 19:02:24 desk-01 catalog-auth[1942]: sign-in failed for card 75905 from 10.42.150.14
21 - Jun  6 19:03:52 desk-01 catalog-auth[1942]: sign-in failed for card 75905 from 10.42.150.14
```

- **A.** `10.42.37.140`: 7 failed sign-ins, online guessing against one account
- **B.** `10.42.37.140`: 6 failed sign-ins, credential stuffing
- **C.** `10.42.37.140`: 6 failed sign-ins, online guessing against one account
- **D.** `10.42.37.140`: 6 failed sign-ins, password spraying

## Problem 4

Which source has the most failed sign-ins from 16:22:00 to 16:31:59 inclusive, how many, and which pattern do they show?

```text
1 - Nov 14 16:13:43 desk-01 catalog-auth[4712]: sign-in failed for card 70518 from 10.42.92.107
2 - Nov 14 16:17:53 desk-01 catalog-auth[4712]: sign-in failed for card 70518 from 10.42.92.107
3 - Nov 14 16:22:24 desk-01 catalog-auth[4712]: sign-in accepted for card 16168 from 10.42.136.202
4 - Nov 14 16:24:45 desk-01 catalog-auth[4712]: sign-in failed for card 62907 from 10.42.92.107
5 - Nov 14 16:24:48 desk-01 catalog-auth[4712]: sign-in failed for card 35262 from 10.42.153.231
6 - Nov 14 16:25:06 desk-01 catalog-auth[4712]: sign-in failed for card 35262 from 10.42.153.231
7 - Nov 14 16:25:35 desk-01 catalog-auth[4712]: sign-in failed for card 39739 from 10.42.34.229
8 - Nov 14 16:26:56 desk-01 catalog-auth[4712]: sign-in accepted for card 16168 from 10.42.92.107
9 - Nov 14 16:27:23 desk-01 catalog-auth[4712]: sign-in accepted for card 35262 from 10.42.153.231
10 - Nov 14 16:28:07 desk-01 catalog-auth[4712]: sign-in failed for card 70518 from 10.42.136.202 (preset PIN)
11 - Nov 14 16:28:16 desk-01 catalog-auth[4712]: sign-in failed for card 35262 from 10.42.153.231
12 - Nov 14 16:28:52 desk-01 catalog-auth[4712]: sign-in failed for card 75460 from 10.42.92.107
13 - Nov 14 16:29:53 desk-01 catalog-auth[4712]: sign-in failed for card 35262 from 10.42.153.231
14 - Nov 14 16:30:04 desk-01 catalog-auth[4712]: sign-in accepted for card 35262 from 10.42.153.231
15 - Nov 14 16:30:08 desk-01 catalog-auth[4712]: sign-in failed for card 62907 from 10.42.136.202
16 - Nov 14 16:35:03 desk-01 catalog-auth[4712]: sign-in failed for card 70518 from 10.42.92.107
17 - Nov 14 16:38:27 desk-01 catalog-auth[4712]: sign-in failed for card 70518 from 10.42.92.107
18 - Nov 14 16:38:56 desk-01 catalog-auth[4712]: sign-in failed for card 70518 from 10.42.92.107
```

- **A.** `10.42.153.231`: 6 failed sign-ins, online guessing against one account
- **B.** `10.42.153.231`: 4 failed sign-ins, online guessing against one account
- **C.** `10.42.153.231`: 4 failed sign-ins, password spraying
- **D.** `10.42.153.231`: 4 failed sign-ins, credential stuffing

## Problem 5

Which source has the most failed sign-ins from 08:37:00 to 08:41:59 inclusive, how many, and which pattern do they show?

```text
1 - Feb 27 08:26:27 desk-01 catalog-auth[4026]: sign-in failed for card 85799 from 10.42.171.129
2 - Feb 27 08:38:09 desk-01 catalog-auth[4026]: sign-in accepted for card 52417 from 10.42.171.129
3 - Feb 27 08:38:14 desk-01 catalog-auth[4026]: sign-in failed for card 52417 from 10.42.36.211
4 - Feb 27 08:38:19 desk-01 catalog-auth[4026]: sign-in failed for card 90578 from 10.42.23.153
5 - Feb 27 08:38:43 desk-01 catalog-auth[4026]: sign-in failed for card 25812 from 10.42.99.249
6 - Feb 27 08:38:44 desk-01 catalog-auth[4026]: sign-in accepted for card 29434 from 10.42.171.129
7 - Feb 27 08:38:56 desk-01 catalog-auth[4026]: sign-in failed for card 25812 from 10.42.99.249
8 - Feb 27 08:39:12 desk-01 catalog-auth[4026]: sign-in failed for card 29434 from 10.42.171.129
9 - Feb 27 08:39:19 desk-01 catalog-auth[4026]: sign-in failed for card 52417 from 10.42.36.211
10 - Feb 27 08:39:43 desk-01 catalog-auth[4026]: sign-in failed for card 61135 from 10.42.171.129
11 - Feb 27 08:40:14 desk-01 catalog-auth[4026]: sign-in failed for card 90578 from 10.42.171.129 (preset PIN)
12 - Feb 27 08:40:29 desk-01 catalog-auth[4026]: sign-in failed for card 25812 from 10.42.99.249
13 - Feb 27 08:41:24 desk-01 catalog-auth[4026]: sign-in failed for card 61102 from 10.42.36.211
14 - Feb 27 08:41:25 desk-01 catalog-auth[4026]: sign-in failed for card 25812 from 10.42.99.249
15 - Feb 27 08:41:28 desk-01 catalog-auth[4026]: sign-in failed for card 25812 from 10.42.99.249
16 - Feb 27 08:41:58 desk-01 catalog-auth[4026]: sign-in failed for card 85799 from 10.42.23.153
17 - Feb 27 08:53:35 desk-01 catalog-auth[4026]: sign-in failed for card 85799 from 10.42.171.129
```

- **A.** `10.42.99.249`: 5 failed sign-ins, online guessing against one account
- **B.** `10.42.99.249`: 5 failed sign-ins, credential stuffing
- **C.** `10.42.171.129`: 5 failed sign-ins, online guessing against one account
- **D.** `10.42.99.249`: 5 failed sign-ins, password spraying

## Problem 6

Which source has the most failed sign-ins from 16:47:00 to 16:51:59 inclusive, how many, and which pattern do they show?

```text
1 - Feb  9 16:42:58 desk-01 catalog-auth[2726]: sign-in failed for card 47389 from 10.42.206.94
2 - Feb  9 16:44:56 desk-01 catalog-auth[2726]: sign-in failed for card 47389 from 10.42.206.94
3 - Feb  9 16:47:19 desk-01 catalog-auth[2726]: sign-in accepted for card 23620 from 10.42.114.32
4 - Feb  9 16:47:26 desk-01 catalog-auth[2726]: sign-in failed for card 25875 from 10.42.46.80
5 - Feb  9 16:47:39 desk-01 catalog-auth[2726]: sign-in failed for card 37385 from 10.42.126.5
6 - Feb  9 16:47:49 desk-01 catalog-auth[2726]: sign-in accepted for card 75107 from 10.42.206.94
7 - Feb  9 16:49:25 desk-01 catalog-auth[2726]: sign-in accepted for card 18951 from 10.42.206.94
8 - Feb  9 16:50:16 desk-01 catalog-auth[2726]: sign-in failed for card 75107 from 10.42.206.94
9 - Feb  9 16:50:19 desk-01 catalog-auth[2726]: sign-in failed for card 88362 from 10.42.206.94
10 - Feb  9 16:50:20 desk-01 catalog-auth[2726]: sign-in failed for card 23620 from 10.42.206.94
11 - Feb  9 16:50:21 desk-01 catalog-auth[2726]: sign-in failed for card 47389 from 10.42.206.94
12 - Feb  9 16:50:28 desk-01 catalog-auth[2726]: sign-in failed for card 37385 from 10.42.206.94
13 - Feb  9 16:50:33 desk-01 catalog-auth[2726]: sign-in failed for card 69328 from 10.42.206.94
14 - Feb  9 16:50:46 desk-01 catalog-auth[2726]: sign-in failed for card 75107 from 10.42.126.5
15 - Feb  9 16:51:24 desk-01 catalog-auth[2726]: sign-in failed for card 78862 from 10.42.46.80
16 - Feb  9 16:51:29 desk-01 catalog-auth[2726]: sign-in failed for card 79655 from 10.42.126.5
17 - Feb  9 16:51:32 desk-01 catalog-auth[2726]: sign-in failed for card 90799 from 10.42.126.5
18 - Feb  9 16:52:39 desk-01 catalog-auth[2726]: sign-in failed for card 47389 from 10.42.206.94
```

- **A.** `10.42.206.94`: 9 failed sign-ins, password spraying
- **B.** `10.42.206.94`: 6 failed sign-ins, password spraying
- **C.** `10.42.206.94`: 6 failed sign-ins, online guessing against one account
- **D.** `10.42.206.94`: 8 failed sign-ins, password spraying

## Problem 7

Which source has the most failed sign-ins from 19:17:00 to 19:26:59 inclusive, how many, and which pattern do they show?

```text
1 - Apr 19 19:07:06 desk-01 catalog-auth[7039]: sign-in failed for card 40283 from 10.42.176.175
2 - Apr 19 19:18:32 desk-01 catalog-auth[7039]: sign-in accepted for card 61829 from 10.42.103.140
3 - Apr 19 19:19:09 desk-01 catalog-auth[7039]: sign-in failed for card 55495 from 10.42.103.140
4 - Apr 19 19:19:38 desk-01 catalog-auth[7039]: sign-in accepted for card 55495 from 10.42.148.168
5 - Apr 19 19:19:55 desk-01 catalog-auth[7039]: sign-in failed for card 53911 from 10.42.103.140
6 - Apr 19 19:20:24 desk-01 catalog-auth[7039]: sign-in failed for card 69068 from 10.42.57.75
7 - Apr 19 19:22:37 desk-01 catalog-auth[7039]: sign-in failed for card 54972 from 10.42.103.140 (preset PIN)
8 - Apr 19 19:23:54 desk-01 catalog-auth[7039]: sign-in accepted for card 61829 from 10.42.176.175
9 - Apr 19 19:24:49 desk-01 catalog-auth[7039]: sign-in accepted for card 54972 from 10.42.176.175
10 - Apr 19 19:24:59 desk-01 catalog-auth[7039]: sign-in failed for card 86098 from 10.42.57.75 (preset PIN)
11 - Apr 19 19:26:02 desk-01 catalog-auth[7039]: sign-in failed for card 61829 from 10.42.176.175 (preset PIN)
12 - Apr 19 19:26:05 desk-01 catalog-auth[7039]: sign-in failed for card 40283 from 10.42.176.175 (preset PIN)
13 - Apr 19 19:26:09 desk-01 catalog-auth[7039]: sign-in failed for card 54972 from 10.42.176.175 (preset PIN)
14 - Apr 19 19:26:15 desk-01 catalog-auth[7039]: sign-in failed for card 21413 from 10.42.176.175 (preset PIN)
15 - Apr 19 19:32:02 desk-01 catalog-auth[7039]: sign-in failed for card 40283 from 10.42.176.175
16 - Apr 19 19:32:42 desk-01 catalog-auth[7039]: sign-in failed for card 40283 from 10.42.176.175
```

- **A.** `10.42.176.175`: 6 failed sign-ins, credential stuffing
- **B.** `10.42.176.175`: 4 failed sign-ins, credential stuffing
- **C.** `10.42.176.175`: 4 failed sign-ins, online guessing against one account
- **D.** `10.42.176.175`: 7 failed sign-ins, credential stuffing

## Problem 8

Which source has the most failed sign-ins from 15:15:00 to 15:24:59 inclusive, how many, and which pattern do they show?

```text
1 - Jan 19 15:09:13 desk-01 catalog-auth[6202]: sign-in failed for card 28346 from 10.42.146.243
2 - Jan 19 15:16:08 desk-01 catalog-auth[6202]: sign-in failed for card 74265 from 10.42.243.94
3 - Jan 19 15:16:35 desk-01 catalog-auth[6202]: sign-in failed for card 53298 from 10.42.146.243
4 - Jan 19 15:18:36 desk-01 catalog-auth[6202]: sign-in failed for card 74265 from 10.42.146.243
5 - Jan 19 15:18:41 desk-01 catalog-auth[6202]: sign-in failed for card 53298 from 10.42.146.243
6 - Jan 19 15:20:18 desk-01 catalog-auth[6202]: sign-in failed for card 74265 from 10.42.62.193
7 - Jan 19 15:20:31 desk-01 catalog-auth[6202]: sign-in failed for card 30246 from 10.42.62.193
8 - Jan 19 15:20:33 desk-01 catalog-auth[6202]: sign-in failed for card 28346 from 10.42.62.193
9 - Jan 19 15:20:42 desk-01 catalog-auth[6202]: sign-in failed for card 15315 from 10.42.62.193
10 - Jan 19 15:21:17 desk-01 catalog-auth[6202]: sign-in failed for card 46879 from 10.42.243.94
11 - Jan 19 15:23:29 desk-01 catalog-auth[6202]: sign-in failed for card 28346 from 10.42.243.94
12 - Jan 19 15:24:32 desk-01 catalog-auth[6202]: sign-in accepted for card 46879 from 10.42.62.193
13 - Jan 19 15:30:02 desk-01 catalog-auth[6202]: sign-in failed for card 28346 from 10.42.146.243
```

- **A.** `10.42.62.193`: 5 failed sign-ins, password spraying
- **B.** `10.42.62.193`: 4 failed sign-ins, password spraying
- **C.** `10.42.62.193`: 4 failed sign-ins, online guessing against one account
- **D.** `10.42.62.193`: 4 failed sign-ins, credential stuffing

## Problem 9

Which source has the most failed sign-ins from 15:08:00 to 15:12:59 inclusive, how many, and which pattern do they show?

```text
1 - Aug  9 14:58:38 desk-01 catalog-auth[3221]: sign-in failed for card 27230 from 10.42.111.140
2 - Aug  9 15:03:06 desk-01 catalog-auth[3221]: sign-in failed for card 27230 from 10.42.111.140
3 - Aug  9 15:04:42 desk-01 catalog-auth[3221]: sign-in failed for card 27230 from 10.42.111.140
4 - Aug  9 15:07:52 desk-01 catalog-auth[3221]: sign-in failed for card 27230 from 10.42.111.140
5 - Aug  9 15:08:02 desk-01 catalog-auth[3221]: sign-in failed for card 40369 from 10.42.157.79
6 - Aug  9 15:08:23 desk-01 catalog-auth[3221]: sign-in failed for card 23224 from 10.42.157.79
7 - Aug  9 15:08:59 desk-01 catalog-auth[3221]: sign-in failed for card 85428 from 10.42.90.240
8 - Aug  9 15:09:15 desk-01 catalog-auth[3221]: sign-in failed for card 85428 from 10.42.90.240
9 - Aug  9 15:09:19 desk-01 catalog-auth[3221]: sign-in failed for card 85428 from 10.42.90.240
10 - Aug  9 15:09:27 desk-01 catalog-auth[3221]: sign-in accepted for card 85428 from 10.42.90.240
11 - Aug  9 15:09:35 desk-01 catalog-auth[3221]: sign-in failed for card 85428 from 10.42.90.240
12 - Aug  9 15:09:42 desk-01 catalog-auth[3221]: sign-in accepted for card 16501 from 10.42.90.240
13 - Aug  9 15:10:45 desk-01 catalog-auth[3221]: sign-in failed for card 27230 from 10.42.157.79
14 - Aug  9 15:11:03 desk-01 catalog-auth[3221]: sign-in failed for card 76670 from 10.42.20.80
15 - Aug  9 15:11:09 desk-01 catalog-auth[3221]: sign-in failed for card 15373 from 10.42.157.79
16 - Aug  9 15:11:22 desk-01 catalog-auth[3221]: sign-in failed for card 20878 from 10.42.157.79
17 - Aug  9 15:11:26 desk-01 catalog-auth[3221]: sign-in failed for card 85428 from 10.42.90.240
18 - Aug  9 15:11:39 desk-01 catalog-auth[3221]: sign-in failed for card 85428 from 10.42.90.240
19 - Aug  9 15:11:41 desk-01 catalog-auth[3221]: sign-in failed for card 85428 from 10.42.90.240
20 - Aug  9 15:12:57 desk-01 catalog-auth[3221]: sign-in failed for card 20878 from 10.42.157.79 (preset PIN)
21 - Aug  9 15:12:59 desk-01 catalog-auth[3221]: sign-in failed for card 27230 from 10.42.20.80
22 - Aug  9 15:13:19 desk-01 catalog-auth[3221]: sign-in failed for card 27230 from 10.42.111.140
23 - Aug  9 15:15:24 desk-01 catalog-auth[3221]: sign-in failed for card 27230 from 10.42.111.140
24 - Aug  9 15:17:47 desk-01 catalog-auth[3221]: sign-in failed for card 27230 from 10.42.111.140
25 - Aug  9 15:23:12 desk-01 catalog-auth[3221]: sign-in failed for card 27230 from 10.42.111.140
```

- **A.** `10.42.90.240`: 9 failed sign-ins, online guessing against one account
- **B.** `10.42.90.240`: 7 failed sign-ins, credential stuffing
- **C.** `10.42.90.240`: 7 failed sign-ins, online guessing against one account
- **D.** `10.42.90.240`: 7 failed sign-ins, password spraying

## Problem 10

Which source has the most failed sign-ins from 19:05:00 to 19:14:59 inclusive, how many, and which pattern do they show?

```text
1 - Mar 15 18:54:15 desk-01 catalog-auth[9489]: sign-in failed for card 33022 from 10.42.219.209
2 - Mar 15 18:56:13 desk-01 catalog-auth[9489]: sign-in failed for card 33022 from 10.42.219.209
3 - Mar 15 19:03:22 desk-01 catalog-auth[9489]: sign-in failed for card 33022 from 10.42.219.209
4 - Mar 15 19:05:03 desk-01 catalog-auth[9489]: sign-in failed for card 33022 from 10.42.131.162
5 - Mar 15 19:05:08 desk-01 catalog-auth[9489]: sign-in failed for card 55983 from 10.42.131.162
6 - Mar 15 19:05:15 desk-01 catalog-auth[9489]: sign-in failed for card 69970 from 10.42.131.162
7 - Mar 15 19:05:17 desk-01 catalog-auth[9489]: sign-in failed for card 57915 from 10.42.219.209
8 - Mar 15 19:05:28 desk-01 catalog-auth[9489]: sign-in failed for card 66803 from 10.42.131.162
9 - Mar 15 19:06:04 desk-01 catalog-auth[9489]: sign-in accepted for card 17934 from 10.42.140.208
10 - Mar 15 19:06:22 desk-01 catalog-auth[9489]: sign-in failed for card 33022 from 10.42.102.250
11 - Mar 15 19:07:51 desk-01 catalog-auth[9489]: sign-in accepted for card 33022 from 10.42.219.209
12 - Mar 15 19:08:07 desk-01 catalog-auth[9489]: sign-in accepted for card 69970 from 10.42.219.209
13 - Mar 15 19:10:11 desk-01 catalog-auth[9489]: sign-in failed for card 70171 from 10.42.102.250
14 - Mar 15 19:14:20 desk-01 catalog-auth[9489]: sign-in failed for card 75125 from 10.42.102.250
15 - Mar 15 19:26:03 desk-01 catalog-auth[9489]: sign-in failed for card 33022 from 10.42.219.209
```

- **A.** `10.42.219.209`: 5 failed sign-ins, password spraying
- **B.** `10.42.131.162`: 4 failed sign-ins, credential stuffing
- **C.** `10.42.131.162`: 4 failed sign-ins, password spraying
- **D.** `10.42.131.162`: 4 failed sign-ins, online guessing against one account

## Problem 11

Which source has the most failed sign-ins from 20:02:00 to 20:06:59 inclusive, how many, and which pattern do they show?

```text
1 - Nov  5 19:57:38 desk-01 catalog-auth[3313]: sign-in failed for card 10054 from 10.42.82.134
2 - Nov  5 20:00:09 desk-01 catalog-auth[3313]: sign-in failed for card 10054 from 10.42.82.134
3 - Nov  5 20:03:13 desk-01 catalog-auth[3313]: sign-in failed for card 51049 from 10.42.57.56
4 - Nov  5 20:03:16 desk-01 catalog-auth[3313]: sign-in failed for card 58969 from 10.42.82.134
5 - Nov  5 20:03:31 desk-01 catalog-auth[3313]: sign-in accepted for card 65499 from 10.42.82.134
6 - Nov  5 20:03:39 desk-01 catalog-auth[3313]: sign-in accepted for card 58969 from 10.42.82.134
7 - Nov  5 20:04:04 desk-01 catalog-auth[3313]: sign-in failed for card 71321 from 10.42.213.239 (preset PIN)
8 - Nov  5 20:05:34 desk-01 catalog-auth[3313]: sign-in failed for card 58969 from 10.42.82.134
9 - Nov  5 20:05:41 desk-01 catalog-auth[3313]: sign-in accepted for card 10054 from 10.42.82.134
10 - Nov  5 20:05:54 desk-01 catalog-auth[3313]: sign-in accepted for card 65499 from 10.42.213.239
11 - Nov  5 20:05:55 desk-01 catalog-auth[3313]: sign-in failed for card 58969 from 10.42.82.134
12 - Nov  5 20:06:18 desk-01 catalog-auth[3313]: sign-in failed for card 58969 from 10.42.82.134
13 - Nov  5 20:06:22 desk-01 catalog-auth[3313]: sign-in failed for card 58969 from 10.42.82.134
14 - Nov  5 20:06:26 desk-01 catalog-auth[3313]: sign-in failed for card 58969 from 10.42.82.134
15 - Nov  5 20:06:59 desk-01 catalog-auth[3313]: sign-in failed for card 58969 from 10.42.82.134
```

- **A.** `10.42.82.134`: 10 failed sign-ins, online guessing against one account
- **B.** `10.42.82.134`: 7 failed sign-ins, online guessing against one account
- **C.** `10.42.82.134`: 7 failed sign-ins, password spraying
- **D.** `10.42.82.134`: 9 failed sign-ins, online guessing against one account

## Problem 12

Which source has the most failed sign-ins from 17:36:00 to 17:45:59 inclusive, how many, and which pattern do they show?

```text
1 - May 28 17:29:29 desk-01 catalog-auth[2764]: sign-in failed for card 24331 from 10.42.184.112
2 - May 28 17:32:16 desk-01 catalog-auth[2764]: sign-in failed for card 24331 from 10.42.184.112
3 - May 28 17:36:14 desk-01 catalog-auth[2764]: sign-in accepted for card 21859 from 10.42.184.112
4 - May 28 17:37:30 desk-01 catalog-auth[2764]: sign-in failed for card 18593 from 10.42.184.112
5 - May 28 17:37:39 desk-01 catalog-auth[2764]: sign-in failed for card 53978 from 10.42.112.189
6 - May 28 17:37:47 desk-01 catalog-auth[2764]: sign-in failed for card 79532 from 10.42.184.112 (preset PIN)
7 - May 28 17:41:08 desk-01 catalog-auth[2764]: sign-in failed for card 18951 from 10.42.112.189
8 - May 28 17:42:56 desk-01 catalog-auth[2764]: sign-in failed for card 53978 from 10.42.184.112
9 - May 28 17:42:59 desk-01 catalog-auth[2764]: sign-in accepted for card 58355 from 10.42.112.45
10 - May 28 17:44:14 desk-01 catalog-auth[2764]: sign-in failed for card 58355 from 10.42.112.45 (preset PIN)
11 - May 28 17:44:21 desk-01 catalog-auth[2764]: sign-in failed for card 24331 from 10.42.112.45 (preset PIN)
12 - May 28 17:44:23 desk-01 catalog-auth[2764]: sign-in failed for card 21859 from 10.42.112.45 (preset PIN)
13 - May 28 17:44:29 desk-01 catalog-auth[2764]: sign-in failed for card 18951 from 10.42.112.45 (preset PIN)
14 - May 28 17:44:33 desk-01 catalog-auth[2764]: sign-in failed for card 58355 from 10.42.82.75
15 - May 28 17:46:40 desk-01 catalog-auth[2764]: sign-in failed for card 24331 from 10.42.184.112
16 - May 28 17:50:23 desk-01 catalog-auth[2764]: sign-in failed for card 24331 from 10.42.184.112
17 - May 28 17:55:55 desk-01 catalog-auth[2764]: sign-in failed for card 24331 from 10.42.184.112
```

- **A.** `10.42.112.45`: 5 failed sign-ins, credential stuffing
- **B.** `10.42.112.45`: 4 failed sign-ins, password spraying
- **C.** `10.42.112.45`: 4 failed sign-ins, online guessing against one account
- **D.** `10.42.112.45`: 4 failed sign-ins, credential stuffing
