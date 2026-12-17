# Count failed sign-ins and name the pattern: set 07

Kind `failed-logins`, seed 7, 12 problems. Framework: LO-4.4.D, EK-4.4.D.1, EK-4.4.D.3, EK-4.4.D.4.

The problems are those of `apcy drills generate --kind failed-logins --seed 7 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-07-answers.md).

Each problem prints rows from the library catalog's sign-in service; patrons sign in with a five-digit card number. Count only `sign-in failed` rows, only inside the stated window, grouped by the address after `from`. Then name the pattern the busiest source shows: repeated failures for one card are online guessing against one account; failures for many different cards within seconds are password spraying; a burst the service flags `(preset PIN)` (the starting PIN printed on new cards, a default credential) is credential stuffing.

## Problem 1

Which source has the most failed sign-ins from 10:25:00 to 10:29:59 inclusive, how many, and which pattern do they show?

```text
1 - Jul 24 10:19:46 desk-01 catalog-auth[6653]: sign-in failed for card 83467 from 10.42.157.110
2 - Jul 24 10:19:54 desk-01 catalog-auth[6653]: sign-in failed for card 83467 from 10.42.157.110
3 - Jul 24 10:22:49 desk-01 catalog-auth[6653]: sign-in failed for card 83467 from 10.42.157.110
4 - Jul 24 10:23:31 desk-01 catalog-auth[6653]: sign-in failed for card 83467 from 10.42.157.110
5 - Jul 24 10:25:03 desk-01 catalog-auth[6653]: sign-in failed for card 84292 from 10.42.29.253
6 - Jul 24 10:25:09 desk-01 catalog-auth[6653]: sign-in accepted for card 66763 from 10.42.143.235
7 - Jul 24 10:25:21 desk-01 catalog-auth[6653]: sign-in failed for card 49106 from 10.42.217.230
8 - Jul 24 10:26:04 desk-01 catalog-auth[6653]: sign-in failed for card 62392 from 10.42.143.235
9 - Jul 24 10:26:15 desk-01 catalog-auth[6653]: sign-in failed for card 49106 from 10.42.217.230
10 - Jul 24 10:27:04 desk-01 catalog-auth[6653]: sign-in failed for card 49106 from 10.42.217.230
11 - Jul 24 10:27:52 desk-01 catalog-auth[6653]: sign-in failed for card 98020 from 10.42.29.253
12 - Jul 24 10:28:01 desk-01 catalog-auth[6653]: sign-in failed for card 49106 from 10.42.217.230
13 - Jul 24 10:28:09 desk-01 catalog-auth[6653]: sign-in failed for card 84292 from 10.42.29.253
14 - Jul 24 10:28:51 desk-01 catalog-auth[6653]: sign-in failed for card 75178 from 10.42.143.235
15 - Jul 24 10:29:13 desk-01 catalog-auth[6653]: sign-in accepted for card 62913 from 10.42.217.230
16 - Jul 24 10:29:38 desk-01 catalog-auth[6653]: sign-in failed for card 49106 from 10.42.217.230
17 - Jul 24 10:29:47 desk-01 catalog-auth[6653]: sign-in failed for card 75178 from 10.42.157.110
18 - Jul 24 10:29:52 desk-01 catalog-auth[6653]: sign-in failed for card 49106 from 10.42.217.230
19 - Jul 24 10:29:53 desk-01 catalog-auth[6653]: sign-in accepted for card 66763 from 10.42.217.230
20 - Jul 24 10:31:24 desk-01 catalog-auth[6653]: sign-in failed for card 83467 from 10.42.157.110
21 - Jul 24 10:41:11 desk-01 catalog-auth[6653]: sign-in failed for card 83467 from 10.42.157.110
22 - Jul 24 10:41:18 desk-01 catalog-auth[6653]: sign-in failed for card 83467 from 10.42.157.110
```

- **A.** `10.42.217.230`: 6 failed sign-ins, password spraying
- **B.** `10.42.217.230`: 8 failed sign-ins, online guessing against one account
- **C.** `10.42.217.230`: 6 failed sign-ins, credential stuffing
- **D.** `10.42.217.230`: 6 failed sign-ins, online guessing against one account

## Problem 2

Which source has the most failed sign-ins from 09:03:00 to 09:07:59 inclusive, how many, and which pattern do they show?

```text
1 - Nov  3 09:00:28 desk-01 catalog-auth[2915]: sign-in failed for card 37694 from 10.42.215.7
2 - Nov  3 09:01:58 desk-01 catalog-auth[2915]: sign-in failed for card 37694 from 10.42.215.7
3 - Nov  3 09:03:04 desk-01 catalog-auth[2915]: sign-in failed for card 78201 from 10.42.109.172
4 - Nov  3 09:03:06 desk-01 catalog-auth[2915]: sign-in failed for card 37694 from 10.42.109.172
5 - Nov  3 09:03:15 desk-01 catalog-auth[2915]: sign-in failed for card 37694 from 10.42.109.172
6 - Nov  3 09:04:02 desk-01 catalog-auth[2915]: sign-in failed for card 91898 from 10.42.78.191
7 - Nov  3 09:04:08 desk-01 catalog-auth[2915]: sign-in failed for card 91898 from 10.42.78.191
8 - Nov  3 09:04:26 desk-01 catalog-auth[2915]: sign-in failed for card 91898 from 10.42.78.191
9 - Nov  3 09:05:10 desk-01 catalog-auth[2915]: sign-in failed for card 91898 from 10.42.78.191
10 - Nov  3 09:05:19 desk-01 catalog-auth[2915]: sign-in failed for card 91898 from 10.42.78.191
11 - Nov  3 09:07:08 desk-01 catalog-auth[2915]: sign-in accepted for card 98390 from 10.42.78.191
12 - Nov  3 09:07:10 desk-01 catalog-auth[2915]: sign-in accepted for card 91898 from 10.42.78.191
13 - Nov  3 09:07:19 desk-01 catalog-auth[2915]: sign-in failed for card 17342 from 10.42.125.226
14 - Nov  3 09:07:21 desk-01 catalog-auth[2915]: sign-in failed for card 32554 from 10.42.215.7
15 - Nov  3 09:07:57 desk-01 catalog-auth[2915]: sign-in accepted for card 33400 from 10.42.215.7
16 - Nov  3 09:09:23 desk-01 catalog-auth[2915]: sign-in failed for card 37694 from 10.42.215.7
17 - Nov  3 09:13:22 desk-01 catalog-auth[2915]: sign-in failed for card 37694 from 10.42.215.7
```

- **A.** `10.42.78.191`: 7 failed sign-ins, online guessing against one account
- **B.** `10.42.78.191`: 5 failed sign-ins, online guessing against one account
- **C.** `10.42.78.191`: 5 failed sign-ins, credential stuffing
- **D.** `10.42.78.191`: 5 failed sign-ins, password spraying

## Problem 3

Which source has the most failed sign-ins from 18:26:00 to 18:35:59 inclusive, how many, and which pattern do they show?

```text
1 - Sep  6 18:17:02 desk-01 catalog-auth[428]: sign-in failed for card 18526 from 10.42.190.74
2 - Sep  6 18:22:37 desk-01 catalog-auth[428]: sign-in failed for card 18526 from 10.42.190.74
3 - Sep  6 18:23:21 desk-01 catalog-auth[428]: sign-in failed for card 18526 from 10.42.190.74
4 - Sep  6 18:28:02 desk-01 catalog-auth[428]: sign-in failed for card 18526 from 10.42.184.53
5 - Sep  6 18:28:15 desk-01 catalog-auth[428]: sign-in failed for card 78458 from 10.42.184.53
6 - Sep  6 18:28:23 desk-01 catalog-auth[428]: sign-in failed for card 19030 from 10.42.184.53
7 - Sep  6 18:28:24 desk-01 catalog-auth[428]: sign-in failed for card 62854 from 10.42.184.53
8 - Sep  6 18:29:44 desk-01 catalog-auth[428]: sign-in failed for card 84641 from 10.42.91.160 (preset PIN)
9 - Sep  6 18:30:07 desk-01 catalog-auth[428]: sign-in failed for card 62854 from 10.42.205.198
10 - Sep  6 18:30:11 desk-01 catalog-auth[428]: sign-in failed for card 84066 from 10.42.91.160 (preset PIN)
11 - Sep  6 18:30:41 desk-01 catalog-auth[428]: sign-in accepted for card 13006 from 10.42.205.198
12 - Sep  6 18:31:17 desk-01 catalog-auth[428]: sign-in accepted for card 19030 from 10.42.184.53
13 - Sep  6 18:32:05 desk-01 catalog-auth[428]: sign-in accepted for card 84641 from 10.42.184.53
14 - Sep  6 18:32:24 desk-01 catalog-auth[428]: sign-in failed for card 84066 from 10.42.190.74 (preset PIN)
15 - Sep  6 18:33:46 desk-01 catalog-auth[428]: sign-in failed for card 84641 from 10.42.190.74 (preset PIN)
16 - Sep  6 18:35:15 desk-01 catalog-auth[428]: sign-in failed for card 84066 from 10.42.190.74
17 - Sep  6 18:35:40 desk-01 catalog-auth[428]: sign-in accepted for card 13006 from 10.42.184.53
18 - Sep  6 18:41:59 desk-01 catalog-auth[428]: sign-in failed for card 18526 from 10.42.190.74
19 - Sep  6 18:47:30 desk-01 catalog-auth[428]: sign-in failed for card 18526 from 10.42.190.74
```

- **A.** `10.42.184.53`: 7 failed sign-ins, password spraying
- **B.** `10.42.184.53`: 4 failed sign-ins, credential stuffing
- **C.** `10.42.184.53`: 4 failed sign-ins, password spraying
- **D.** `10.42.184.53`: 4 failed sign-ins, online guessing against one account

## Problem 4

Which source has the most failed sign-ins from 19:07:00 to 19:11:59 inclusive, how many, and which pattern do they show?

```text
1 - Jul  1 18:58:49 desk-01 catalog-auth[5998]: sign-in failed for card 47494 from 10.42.120.39
2 - Jul  1 18:59:34 desk-01 catalog-auth[5998]: sign-in failed for card 47494 from 10.42.120.39
3 - Jul  1 19:01:09 desk-01 catalog-auth[5998]: sign-in failed for card 47494 from 10.42.120.39
4 - Jul  1 19:02:18 desk-01 catalog-auth[5998]: sign-in failed for card 47494 from 10.42.120.39
5 - Jul  1 19:07:17 desk-01 catalog-auth[5998]: sign-in failed for card 72163 from 10.42.223.146
6 - Jul  1 19:07:49 desk-01 catalog-auth[5998]: sign-in failed for card 72163 from 10.42.223.146
7 - Jul  1 19:08:27 desk-01 catalog-auth[5998]: sign-in failed for card 72163 from 10.42.223.146
8 - Jul  1 19:08:40 desk-01 catalog-auth[5998]: sign-in failed for card 33407 from 10.42.241.3
9 - Jul  1 19:08:43 desk-01 catalog-auth[5998]: sign-in accepted for card 25262 from 10.42.241.3
10 - Jul  1 19:08:45 desk-01 catalog-auth[5998]: sign-in accepted for card 72163 from 10.42.223.146
11 - Jul  1 19:08:49 desk-01 catalog-auth[5998]: sign-in accepted for card 68208 from 10.42.127.23
12 - Jul  1 19:09:20 desk-01 catalog-auth[5998]: sign-in failed for card 83329 from 10.42.127.23
13 - Jul  1 19:11:55 desk-01 catalog-auth[5998]: sign-in failed for card 72163 from 10.42.223.146
14 - Jul  1 19:11:58 desk-01 catalog-auth[5998]: sign-in accepted for card 13075 from 10.42.241.3
```

- **A.** `10.42.223.146`: 4 failed sign-ins, online guessing against one account
- **B.** `10.42.223.146`: 4 failed sign-ins, credential stuffing
- **C.** `10.42.223.146`: 4 failed sign-ins, password spraying
- **D.** `10.42.223.146`: 5 failed sign-ins, online guessing against one account

## Problem 5

Which source has the most failed sign-ins from 10:07:00 to 10:16:59 inclusive, how many, and which pattern do they show?

```text
1 - May  3 09:55:54 desk-01 catalog-auth[2303]: sign-in failed for card 77021 from 10.42.113.139
2 - May  3 09:57:51 desk-01 catalog-auth[2303]: sign-in failed for card 77021 from 10.42.113.139
3 - May  3 09:59:12 desk-01 catalog-auth[2303]: sign-in failed for card 77021 from 10.42.113.139
4 - May  3 10:08:42 desk-01 catalog-auth[2303]: sign-in failed for card 33771 from 10.42.37.93 (preset PIN)
5 - May  3 10:08:51 desk-01 catalog-auth[2303]: sign-in failed for card 30218 from 10.42.37.93 (preset PIN)
6 - May  3 10:09:01 desk-01 catalog-auth[2303]: sign-in failed for card 56457 from 10.42.37.93 (preset PIN)
7 - May  3 10:09:03 desk-01 catalog-auth[2303]: sign-in failed for card 74619 from 10.42.37.93 (preset PIN)
8 - May  3 10:09:10 desk-01 catalog-auth[2303]: sign-in failed for card 77021 from 10.42.37.93 (preset PIN)
9 - May  3 10:10:22 desk-01 catalog-auth[2303]: sign-in failed for card 56457 from 10.42.247.57
10 - May  3 10:10:51 desk-01 catalog-auth[2303]: sign-in failed for card 28682 from 10.42.247.57
11 - May  3 10:11:09 desk-01 catalog-auth[2303]: sign-in failed for card 56457 from 10.42.224.160
12 - May  3 10:11:44 desk-01 catalog-auth[2303]: sign-in accepted for card 33771 from 10.42.113.139
13 - May  3 10:12:04 desk-01 catalog-auth[2303]: sign-in failed for card 74619 from 10.42.247.57 (preset PIN)
14 - May  3 10:12:11 desk-01 catalog-auth[2303]: sign-in accepted for card 28682 from 10.42.247.57
15 - May  3 10:12:23 desk-01 catalog-auth[2303]: sign-in failed for card 28682 from 10.42.224.160
16 - May  3 10:16:59 desk-01 catalog-auth[2303]: sign-in failed for card 35980 from 10.42.247.57 (preset PIN)
17 - May  3 10:18:41 desk-01 catalog-auth[2303]: sign-in failed for card 77021 from 10.42.113.139
18 - May  3 10:21:33 desk-01 catalog-auth[2303]: sign-in failed for card 77021 from 10.42.113.139
19 - May  3 10:27:43 desk-01 catalog-auth[2303]: sign-in failed for card 77021 from 10.42.113.139
```

- **A.** `10.42.37.93`: 5 failed sign-ins, online guessing against one account
- **B.** `10.42.37.93`: 5 failed sign-ins, credential stuffing
- **C.** `10.42.37.93`: 5 failed sign-ins, password spraying
- **D.** `10.42.113.139`: 6 failed sign-ins, credential stuffing

## Problem 6

Which source has the most failed sign-ins from 11:31:00 to 11:40:59 inclusive, how many, and which pattern do they show?

```text
1 - Oct 10 11:23:10 desk-01 catalog-auth[9536]: sign-in failed for card 66027 from 10.42.78.152
2 - Oct 10 11:24:20 desk-01 catalog-auth[9536]: sign-in failed for card 66027 from 10.42.78.152
3 - Oct 10 11:25:32 desk-01 catalog-auth[9536]: sign-in failed for card 66027 from 10.42.78.152
4 - Oct 10 11:31:28 desk-01 catalog-auth[9536]: sign-in failed for card 46116 from 10.42.40.251 (preset PIN)
5 - Oct 10 11:34:47 desk-01 catalog-auth[9536]: sign-in accepted for card 66027 from 10.42.40.251
6 - Oct 10 11:36:43 desk-01 catalog-auth[9536]: sign-in failed for card 66027 from 10.42.40.251
7 - Oct 10 11:37:03 desk-01 catalog-auth[9536]: sign-in failed for card 74397 from 10.42.40.251
8 - Oct 10 11:38:18 desk-01 catalog-auth[9536]: sign-in failed for card 66027 from 10.42.78.152 (preset PIN)
9 - Oct 10 11:39:02 desk-01 catalog-auth[9536]: sign-in failed for card 54702 from 10.42.205.59 (preset PIN)
10 - Oct 10 11:39:04 desk-01 catalog-auth[9536]: sign-in failed for card 54702 from 10.42.205.59 (preset PIN)
11 - Oct 10 11:39:08 desk-01 catalog-auth[9536]: sign-in failed for card 54702 from 10.42.205.59 (preset PIN)
12 - Oct 10 11:39:14 desk-01 catalog-auth[9536]: sign-in failed for card 66027 from 10.42.205.59 (preset PIN)
```

- **A.** `10.42.205.59`: 4 failed sign-ins, password spraying
- **B.** `10.42.78.152`: 4 failed sign-ins, credential stuffing
- **C.** `10.42.205.59`: 4 failed sign-ins, credential stuffing
- **D.** `10.42.205.59`: 4 failed sign-ins, online guessing against one account

## Problem 7

Which source has the most failed sign-ins from 18:04:00 to 18:08:59 inclusive, how many, and which pattern do they show?

```text
1 - Jun 22 17:58:55 desk-01 catalog-auth[7139]: sign-in failed for card 79208 from 10.42.78.31
2 - Jun 22 17:59:22 desk-01 catalog-auth[7139]: sign-in failed for card 79208 from 10.42.78.31
3 - Jun 22 18:04:14 desk-01 catalog-auth[7139]: sign-in failed for card 19639 from 10.42.78.31
4 - Jun 22 18:04:38 desk-01 catalog-auth[7139]: sign-in failed for card 19639 from 10.42.78.31
5 - Jun 22 18:04:41 desk-01 catalog-auth[7139]: sign-in failed for card 22350 from 10.42.134.100
6 - Jun 22 18:05:01 desk-01 catalog-auth[7139]: sign-in failed for card 19639 from 10.42.91.63 (preset PIN)
7 - Jun 22 18:05:02 desk-01 catalog-auth[7139]: sign-in failed for card 79208 from 10.42.91.63
8 - Jun 22 18:06:06 desk-01 catalog-auth[7139]: sign-in failed for card 11164 from 10.42.134.100
9 - Jun 22 18:06:13 desk-01 catalog-auth[7139]: sign-in failed for card 19639 from 10.42.78.31
10 - Jun 22 18:06:25 desk-01 catalog-auth[7139]: sign-in failed for card 19639 from 10.42.78.31
11 - Jun 22 18:06:37 desk-01 catalog-auth[7139]: sign-in failed for card 19639 from 10.42.78.31
12 - Jun 22 18:06:45 desk-01 catalog-auth[7139]: sign-in failed for card 19639 from 10.42.78.31
13 - Jun 22 18:06:57 desk-01 catalog-auth[7139]: sign-in failed for card 20381 from 10.42.134.100
14 - Jun 22 18:07:28 desk-01 catalog-auth[7139]: sign-in accepted for card 19639 from 10.42.91.63
15 - Jun 22 18:07:40 desk-01 catalog-auth[7139]: sign-in failed for card 35210 from 10.42.91.63
16 - Jun 22 18:07:41 desk-01 catalog-auth[7139]: sign-in failed for card 82807 from 10.42.91.63
17 - Jun 22 18:08:15 desk-01 catalog-auth[7139]: sign-in failed for card 19639 from 10.42.91.63
18 - Jun 22 18:10:59 desk-01 catalog-auth[7139]: sign-in failed for card 79208 from 10.42.78.31
19 - Jun 22 18:11:43 desk-01 catalog-auth[7139]: sign-in failed for card 79208 from 10.42.78.31
```

- **A.** `10.42.78.31`: 6 failed sign-ins, credential stuffing
- **B.** `10.42.78.31`: 6 failed sign-ins, password spraying
- **C.** `10.42.78.31`: 6 failed sign-ins, online guessing against one account
- **D.** `10.42.78.31`: 10 failed sign-ins, online guessing against one account

## Problem 8

Which source has the most failed sign-ins from 11:34:00 to 11:38:59 inclusive, how many, and which pattern do they show?

```text
1 - Dec  5 11:30:29 desk-01 catalog-auth[6759]: sign-in failed for card 73703 from 10.42.4.52
2 - Dec  5 11:34:04 desk-01 catalog-auth[6759]: sign-in failed for card 29247 from 10.42.111.167
3 - Dec  5 11:34:24 desk-01 catalog-auth[6759]: sign-in failed for card 43254 from 10.42.111.167
4 - Dec  5 11:34:34 desk-01 catalog-auth[6759]: sign-in failed for card 73703 from 10.42.4.52
5 - Dec  5 11:35:18 desk-01 catalog-auth[6759]: sign-in failed for card 73703 from 10.42.111.167
6 - Dec  5 11:35:21 desk-01 catalog-auth[6759]: sign-in failed for card 73703 from 10.42.4.52
7 - Dec  5 11:35:28 desk-01 catalog-auth[6759]: sign-in failed for card 43019 from 10.42.111.167
8 - Dec  5 11:35:41 desk-01 catalog-auth[6759]: sign-in failed for card 81189 from 10.42.1.200
9 - Dec  5 11:36:01 desk-01 catalog-auth[6759]: sign-in failed for card 80269 from 10.42.1.200 (preset PIN)
10 - Dec  5 11:36:10 desk-01 catalog-auth[6759]: sign-in failed for card 81189 from 10.42.4.52
11 - Dec  5 11:36:12 desk-01 catalog-auth[6759]: sign-in failed for card 14250 from 10.42.111.167
12 - Dec  5 11:36:25 desk-01 catalog-auth[6759]: sign-in failed for card 14250 from 10.42.223.94
13 - Dec  5 11:36:29 desk-01 catalog-auth[6759]: sign-in failed for card 93695 from 10.42.223.94
14 - Dec  5 11:36:31 desk-01 catalog-auth[6759]: sign-in failed for card 43254 from 10.42.223.94
15 - Dec  5 11:36:34 desk-01 catalog-auth[6759]: sign-in failed for card 29247 from 10.42.1.200
16 - Dec  5 11:36:36 desk-01 catalog-auth[6759]: sign-in failed for card 43019 from 10.42.223.94
17 - Dec  5 11:36:42 desk-01 catalog-auth[6759]: sign-in failed for card 73703 from 10.42.223.94
18 - Dec  5 11:36:44 desk-01 catalog-auth[6759]: sign-in failed for card 29247 from 10.42.223.94
19 - Dec  5 11:36:48 desk-01 catalog-auth[6759]: sign-in failed for card 81189 from 10.42.223.94
20 - Dec  5 11:36:49 desk-01 catalog-auth[6759]: sign-in failed for card 14250 from 10.42.4.52 (preset PIN)
21 - Dec  5 11:36:52 desk-01 catalog-auth[6759]: sign-in failed for card 10198 from 10.42.1.200
22 - Dec  5 11:37:18 desk-01 catalog-auth[6759]: sign-in accepted for card 42362 from 10.42.111.167
23 - Dec  5 11:38:20 desk-01 catalog-auth[6759]: sign-in failed for card 14250 from 10.42.111.167
24 - Dec  5 11:38:49 desk-01 catalog-auth[6759]: sign-in failed for card 43019 from 10.42.4.52
25 - Dec  5 11:49:18 desk-01 catalog-auth[6759]: sign-in failed for card 73703 from 10.42.4.52
```

- **A.** `10.42.4.52`: 7 failed sign-ins, password spraying
- **B.** `10.42.223.94`: 7 failed sign-ins, credential stuffing
- **C.** `10.42.223.94`: 7 failed sign-ins, password spraying
- **D.** `10.42.223.94`: 7 failed sign-ins, online guessing against one account

## Problem 9

Which source has the most failed sign-ins from 18:25:00 to 18:34:59 inclusive, how many, and which pattern do they show?

```text
1 - Jun 23 18:16:04 desk-01 catalog-auth[477]: sign-in failed for card 51537 from 10.42.109.134
2 - Jun 23 18:16:51 desk-01 catalog-auth[477]: sign-in failed for card 51537 from 10.42.109.134
3 - Jun 23 18:26:14 desk-01 catalog-auth[477]: sign-in accepted for card 14407 from 10.42.134.77
4 - Jun 23 18:26:33 desk-01 catalog-auth[477]: sign-in accepted for card 85540 from 10.42.182.80
5 - Jun 23 18:26:47 desk-01 catalog-auth[477]: sign-in failed for card 11219 from 10.42.109.134
6 - Jun 23 18:27:47 desk-01 catalog-auth[477]: sign-in failed for card 11219 from 10.42.134.77
7 - Jun 23 18:28:35 desk-01 catalog-auth[477]: sign-in failed for card 10531 from 10.42.134.77
8 - Jun 23 18:28:47 desk-01 catalog-auth[477]: sign-in failed for card 10531 from 10.42.136.251 (preset PIN)
9 - Jun 23 18:29:33 desk-01 catalog-auth[477]: sign-in failed for card 81202 from 10.42.109.134
10 - Jun 23 18:31:48 desk-01 catalog-auth[477]: sign-in failed for card 67306 from 10.42.109.134 (preset PIN)
11 - Jun 23 18:34:29 desk-01 catalog-auth[477]: sign-in failed for card 51537 from 10.42.182.80 (preset PIN)
12 - Jun 23 18:34:32 desk-01 catalog-auth[477]: sign-in failed for card 87035 from 10.42.182.80 (preset PIN)
13 - Jun 23 18:34:35 desk-01 catalog-auth[477]: sign-in failed for card 97022 from 10.42.182.80 (preset PIN)
14 - Jun 23 18:34:37 desk-01 catalog-auth[477]: sign-in failed for card 87035 from 10.42.182.80 (preset PIN)
15 - Jun 23 18:42:45 desk-01 catalog-auth[477]: sign-in failed for card 51537 from 10.42.109.134
16 - Jun 23 18:44:03 desk-01 catalog-auth[477]: sign-in failed for card 51537 from 10.42.109.134
```

- **A.** `10.42.182.80`: 4 failed sign-ins, credential stuffing
- **B.** `10.42.182.80`: 5 failed sign-ins, credential stuffing
- **C.** `10.42.182.80`: 4 failed sign-ins, online guessing against one account
- **D.** `10.42.182.80`: 4 failed sign-ins, password spraying

## Problem 10

Which source has the most failed sign-ins from 15:25:00 to 15:34:59 inclusive, how many, and which pattern do they show?

```text
1 - Jan  1 15:14:21 desk-01 catalog-auth[4731]: sign-in failed for card 38320 from 10.42.212.240
2 - Jan  1 15:16:08 desk-01 catalog-auth[4731]: sign-in failed for card 38320 from 10.42.212.240
3 - Jan  1 15:22:34 desk-01 catalog-auth[4731]: sign-in failed for card 38320 from 10.42.212.240
4 - Jan  1 15:25:00 desk-01 catalog-auth[4731]: sign-in failed for card 68444 from 10.42.212.240
5 - Jan  1 15:25:02 desk-01 catalog-auth[4731]: sign-in failed for card 11703 from 10.42.212.240
6 - Jan  1 15:25:36 desk-01 catalog-auth[4731]: sign-in failed for card 60540 from 10.42.143.79
7 - Jan  1 15:27:38 desk-01 catalog-auth[4731]: sign-in failed for card 60540 from 10.42.143.79
8 - Jan  1 15:28:21 desk-01 catalog-auth[4731]: sign-in failed for card 60540 from 10.42.143.79
9 - Jan  1 15:28:29 desk-01 catalog-auth[4731]: sign-in failed for card 38320 from 10.42.162.248
10 - Jan  1 15:28:48 desk-01 catalog-auth[4731]: sign-in failed for card 39659 from 10.42.212.240
11 - Jan  1 15:28:50 desk-01 catalog-auth[4731]: sign-in failed for card 60540 from 10.42.143.79
12 - Jan  1 15:29:39 desk-01 catalog-auth[4731]: sign-in accepted for card 38320 from 10.42.143.79
13 - Jan  1 15:30:00 desk-01 catalog-auth[4731]: sign-in failed for card 60540 from 10.42.143.79
14 - Jan  1 15:31:04 desk-01 catalog-auth[4731]: sign-in failed for card 10721 from 10.42.162.248
15 - Jan  1 15:31:53 desk-01 catalog-auth[4731]: sign-in failed for card 60540 from 10.42.143.79
16 - Jan  1 15:32:00 desk-01 catalog-auth[4731]: sign-in accepted for card 51062 from 10.42.212.240
17 - Jan  1 15:33:51 desk-01 catalog-auth[4731]: sign-in accepted for card 60540 from 10.42.143.79
18 - Jan  1 15:33:52 desk-01 catalog-auth[4731]: sign-in failed for card 10721 from 10.42.84.83
19 - Jan  1 15:34:27 desk-01 catalog-auth[4731]: sign-in failed for card 38320 from 10.42.162.248
20 - Jan  1 15:34:55 desk-01 catalog-auth[4731]: sign-in failed for card 81939 from 10.42.212.240
21 - Jan  1 15:40:18 desk-01 catalog-auth[4731]: sign-in failed for card 38320 from 10.42.212.240
22 - Jan  1 15:46:42 desk-01 catalog-auth[4731]: sign-in failed for card 38320 from 10.42.212.240
```

- **A.** `10.42.143.79`: 6 failed sign-ins, online guessing against one account
- **B.** `10.42.143.79`: 8 failed sign-ins, online guessing against one account
- **C.** `10.42.143.79`: 6 failed sign-ins, credential stuffing
- **D.** `10.42.143.79`: 6 failed sign-ins, password spraying

## Problem 11

Which source has the most failed sign-ins from 14:45:00 to 14:49:59 inclusive, how many, and which pattern do they show?

```text
1 - Dec 15 14:40:22 desk-01 catalog-auth[8140]: sign-in failed for card 72472 from 10.42.121.115
2 - Dec 15 14:43:00 desk-01 catalog-auth[8140]: sign-in failed for card 72472 from 10.42.121.115
3 - Dec 15 14:45:06 desk-01 catalog-auth[8140]: sign-in failed for card 93410 from 10.42.125.153
4 - Dec 15 14:45:57 desk-01 catalog-auth[8140]: sign-in failed for card 69805 from 10.42.121.115
5 - Dec 15 14:46:10 desk-01 catalog-auth[8140]: sign-in failed for card 99018 from 10.42.121.115
6 - Dec 15 14:46:11 desk-01 catalog-auth[8140]: sign-in failed for card 27481 from 10.42.121.115
7 - Dec 15 14:46:19 desk-01 catalog-auth[8140]: sign-in failed for card 21758 from 10.42.121.115
8 - Dec 15 14:46:21 desk-01 catalog-auth[8140]: sign-in failed for card 31961 from 10.42.241.116
9 - Dec 15 14:46:22 desk-01 catalog-auth[8140]: sign-in failed for card 38277 from 10.42.121.115
10 - Dec 15 14:46:24 desk-01 catalog-auth[8140]: sign-in failed for card 72472 from 10.42.121.115
11 - Dec 15 14:46:57 desk-01 catalog-auth[8140]: sign-in failed for card 99018 from 10.42.125.153
12 - Dec 15 14:47:17 desk-01 catalog-auth[8140]: sign-in failed for card 27481 from 10.42.125.153
13 - Dec 15 14:47:20 desk-01 catalog-auth[8140]: sign-in failed for card 72472 from 10.42.241.116
14 - Dec 15 14:48:25 desk-01 catalog-auth[8140]: sign-in accepted for card 99650 from 10.42.125.153
15 - Dec 15 14:52:48 desk-01 catalog-auth[8140]: sign-in failed for card 72472 from 10.42.121.115
```

- **A.** `10.42.121.115`: 9 failed sign-ins, password spraying
- **B.** `10.42.121.115`: 6 failed sign-ins, credential stuffing
- **C.** `10.42.121.115`: 6 failed sign-ins, password spraying
- **D.** `10.42.121.115`: 6 failed sign-ins, online guessing against one account

## Problem 12

Which source has the most failed sign-ins from 15:21:00 to 15:25:59 inclusive, how many, and which pattern do they show?

```text
1 - Nov 17 15:14:19 desk-01 catalog-auth[6160]: sign-in failed for card 58348 from 10.42.24.123
2 - Nov 17 15:21:16 desk-01 catalog-auth[6160]: sign-in failed for card 66298 from 10.42.69.71
3 - Nov 17 15:21:51 desk-01 catalog-auth[6160]: sign-in failed for card 98604 from 10.42.150.96
4 - Nov 17 15:22:47 desk-01 catalog-auth[6160]: sign-in accepted for card 66298 from 10.42.183.186
5 - Nov 17 15:23:48 desk-01 catalog-auth[6160]: sign-in failed for card 66298 from 10.42.183.186
6 - Nov 17 15:23:50 desk-01 catalog-auth[6160]: sign-in failed for card 79899 from 10.42.183.186
7 - Nov 17 15:23:51 desk-01 catalog-auth[6160]: sign-in failed for card 96233 from 10.42.183.186
8 - Nov 17 15:23:56 desk-01 catalog-auth[6160]: sign-in failed for card 66126 from 10.42.183.186
9 - Nov 17 15:23:57 desk-01 catalog-auth[6160]: sign-in failed for card 58348 from 10.42.183.186
10 - Nov 17 15:24:07 desk-01 catalog-auth[6160]: sign-in accepted for card 58318 from 10.42.69.71
11 - Nov 17 15:24:08 desk-01 catalog-auth[6160]: sign-in accepted for card 58348 from 10.42.183.186
12 - Nov 17 15:24:35 desk-01 catalog-auth[6160]: sign-in failed for card 58348 from 10.42.24.123 (preset PIN)
13 - Nov 17 15:25:43 desk-01 catalog-auth[6160]: sign-in failed for card 72569 from 10.42.69.71
14 - Nov 17 15:25:47 desk-01 catalog-auth[6160]: sign-in failed for card 96233 from 10.42.24.123
15 - Nov 17 15:30:48 desk-01 catalog-auth[6160]: sign-in failed for card 58348 from 10.42.24.123
16 - Nov 17 15:33:28 desk-01 catalog-auth[6160]: sign-in failed for card 58348 from 10.42.24.123
```

- **A.** `10.42.183.186`: 5 failed sign-ins, online guessing against one account
- **B.** `10.42.183.186`: 5 failed sign-ins, password spraying
- **C.** `10.42.183.186`: 5 failed sign-ins, credential stuffing
- **D.** `10.42.183.186`: 7 failed sign-ins, password spraying
