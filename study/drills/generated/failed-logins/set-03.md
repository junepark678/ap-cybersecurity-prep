# Count failed sign-ins and name the pattern: set 03

Kind `failed-logins`, seed 3, 12 problems. Framework: LO-4.4.D, EK-4.4.D.1, EK-4.4.D.3, EK-4.4.D.4.

The problems are those of `apcy drills generate --kind failed-logins --seed 3 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-03-answers.md).

Each problem prints rows from the library catalog's sign-in service; patrons sign in with a five-digit card number. Count only `sign-in failed` rows, only inside the stated window, grouped by the address after `from`. Then name the pattern the busiest source shows: repeated failures for one card are online guessing against one account; failures for many different cards within seconds are password spraying; a burst the service flags `(preset PIN)` (the starting PIN printed on new cards, a default credential) is credential stuffing.

## Problem 1

Which source has the most failed sign-ins from 17:45:00 to 17:54:59 inclusive, how many, and which pattern do they show?

```text
1 - Nov 14 17:45:17 desk-01 catalog-auth[6582]: sign-in failed for card 46123 from 10.42.48.145 (preset PIN)
2 - Nov 14 17:47:59 desk-01 catalog-auth[6582]: sign-in accepted for card 78332 from 10.42.48.145
3 - Nov 14 17:48:07 desk-01 catalog-auth[6582]: sign-in accepted for card 55725 from 10.42.93.185
4 - Nov 14 17:48:54 desk-01 catalog-auth[6582]: sign-in failed for card 26868 from 10.42.48.145
5 - Nov 14 17:50:07 desk-01 catalog-auth[6582]: sign-in failed for card 58897 from 10.42.69.63 (preset PIN)
6 - Nov 14 17:51:22 desk-01 catalog-auth[6582]: sign-in failed for card 44970 from 10.42.48.145
7 - Nov 14 17:51:31 desk-01 catalog-auth[6582]: sign-in failed for card 58897 from 10.42.69.63
8 - Nov 14 17:52:38 desk-01 catalog-auth[6582]: sign-in accepted for card 58897 from 10.42.158.239
9 - Nov 14 17:52:44 desk-01 catalog-auth[6582]: sign-in failed for card 78332 from 10.42.158.239
10 - Nov 14 17:52:46 desk-01 catalog-auth[6582]: sign-in failed for card 51973 from 10.42.158.239
11 - Nov 14 17:52:48 desk-01 catalog-auth[6582]: sign-in failed for card 61077 from 10.42.158.239
12 - Nov 14 17:52:57 desk-01 catalog-auth[6582]: sign-in failed for card 58897 from 10.42.158.239
13 - Nov 14 17:53:16 desk-01 catalog-auth[6582]: sign-in failed for card 27574 from 10.42.93.185
14 - Nov 14 17:56:36 desk-01 catalog-auth[6582]: sign-in failed for card 51973 from 10.42.48.145
15 - Nov 14 18:03:08 desk-01 catalog-auth[6582]: sign-in failed for card 51973 from 10.42.48.145
```

- **A.** `10.42.158.239`: 4 failed sign-ins, online guessing against one account
- **B.** `10.42.158.239`: 5 failed sign-ins, password spraying
- **C.** `10.42.158.239`: 4 failed sign-ins, credential stuffing
- **D.** `10.42.158.239`: 4 failed sign-ins, password spraying

## Problem 2

Which source has the most failed sign-ins from 11:24:00 to 11:28:59 inclusive, how many, and which pattern do they show?

```text
1 - Jun 23 11:13:51 desk-01 catalog-auth[4883]: sign-in failed for card 69194 from 10.42.241.78
2 - Jun 23 11:16:50 desk-01 catalog-auth[4883]: sign-in failed for card 69194 from 10.42.241.78
3 - Jun 23 11:16:57 desk-01 catalog-auth[4883]: sign-in failed for card 69194 from 10.42.241.78
4 - Jun 23 11:24:12 desk-01 catalog-auth[4883]: sign-in failed for card 28544 from 10.42.57.111
5 - Jun 23 11:24:36 desk-01 catalog-auth[4883]: sign-in failed for card 66219 from 10.42.57.111 (preset PIN)
6 - Jun 23 11:24:54 desk-01 catalog-auth[4883]: sign-in failed for card 28544 from 10.42.251.139
7 - Jun 23 11:25:15 desk-01 catalog-auth[4883]: sign-in failed for card 69194 from 10.42.241.78
8 - Jun 23 11:25:19 desk-01 catalog-auth[4883]: sign-in failed for card 14048 from 10.42.241.78
9 - Jun 23 11:25:21 desk-01 catalog-auth[4883]: sign-in failed for card 50974 from 10.42.241.78
10 - Jun 23 11:25:22 desk-01 catalog-auth[4883]: sign-in failed for card 28544 from 10.42.241.78
11 - Jun 23 11:25:24 desk-01 catalog-auth[4883]: sign-in failed for card 66219 from 10.42.241.78
12 - Jun 23 11:25:33 desk-01 catalog-auth[4883]: sign-in failed for card 65379 from 10.42.241.78
13 - Jun 23 11:26:03 desk-01 catalog-auth[4883]: sign-in failed for card 14048 from 10.42.251.139
14 - Jun 23 11:26:48 desk-01 catalog-auth[4883]: sign-in failed for card 66219 from 10.42.251.139
15 - Jun 23 11:27:45 desk-01 catalog-auth[4883]: sign-in failed for card 71725 from 10.42.57.111
16 - Jun 23 11:28:08 desk-01 catalog-auth[4883]: sign-in failed for card 71725 from 10.42.57.111
17 - Jun 23 11:28:09 desk-01 catalog-auth[4883]: sign-in accepted for card 66219 from 10.42.57.111
18 - Jun 23 11:33:41 desk-01 catalog-auth[4883]: sign-in failed for card 69194 from 10.42.241.78
19 - Jun 23 11:38:58 desk-01 catalog-auth[4883]: sign-in failed for card 69194 from 10.42.241.78
```

- **A.** `10.42.241.78`: 11 failed sign-ins, password spraying
- **B.** `10.42.241.78`: 6 failed sign-ins, password spraying
- **C.** `10.42.241.78`: 6 failed sign-ins, credential stuffing
- **D.** `10.42.241.78`: 6 failed sign-ins, online guessing against one account

## Problem 3

Which source has the most failed sign-ins from 08:29:00 to 08:38:59 inclusive, how many, and which pattern do they show?

```text
1 - Jan 17 08:17:05 desk-01 catalog-auth[2387]: sign-in failed for card 38871 from 10.42.159.132
2 - Jan 17 08:22:12 desk-01 catalog-auth[2387]: sign-in failed for card 38871 from 10.42.159.132
3 - Jan 17 08:26:06 desk-01 catalog-auth[2387]: sign-in failed for card 38871 from 10.42.159.132
4 - Jan 17 08:31:02 desk-01 catalog-auth[2387]: sign-in failed for card 34244 from 10.42.10.112
5 - Jan 17 08:31:08 desk-01 catalog-auth[2387]: sign-in accepted for card 94118 from 10.42.10.112
6 - Jan 17 08:31:46 desk-01 catalog-auth[2387]: sign-in accepted for card 38871 from 10.42.87.48
7 - Jan 17 08:34:00 desk-01 catalog-auth[2387]: sign-in failed for card 81877 from 10.42.10.112 (preset PIN)
8 - Jan 17 08:34:27 desk-01 catalog-auth[2387]: sign-in accepted for card 60556 from 10.42.159.132
9 - Jan 17 08:34:30 desk-01 catalog-auth[2387]: sign-in failed for card 38871 from 10.42.159.132
10 - Jan 17 08:35:55 desk-01 catalog-auth[2387]: sign-in failed for card 38871 from 10.42.53.252
11 - Jan 17 08:36:05 desk-01 catalog-auth[2387]: sign-in failed for card 66583 from 10.42.53.252
12 - Jan 17 08:36:06 desk-01 catalog-auth[2387]: sign-in failed for card 34244 from 10.42.53.252
13 - Jan 17 08:36:09 desk-01 catalog-auth[2387]: sign-in failed for card 75100 from 10.42.53.252
14 - Jan 17 08:36:29 desk-01 catalog-auth[2387]: sign-in failed for card 34244 from 10.42.159.132
15 - Jan 17 08:37:18 desk-01 catalog-auth[2387]: sign-in failed for card 60556 from 10.42.159.132
```

- **A.** `10.42.159.132`: 6 failed sign-ins, password spraying
- **B.** `10.42.53.252`: 4 failed sign-ins, credential stuffing
- **C.** `10.42.53.252`: 4 failed sign-ins, password spraying
- **D.** `10.42.53.252`: 4 failed sign-ins, online guessing against one account

## Problem 4

Which source has the most failed sign-ins from 09:31:00 to 09:40:59 inclusive, how many, and which pattern do they show?

```text
1 - Nov 16 09:22:10 desk-01 catalog-auth[4357]: sign-in failed for card 90854 from 10.42.99.248
2 - Nov 16 09:31:14 desk-01 catalog-auth[4357]: sign-in failed for card 66021 from 10.42.32.123
3 - Nov 16 09:31:39 desk-01 catalog-auth[4357]: sign-in failed for card 37136 from 10.42.92.242 (preset PIN)
4 - Nov 16 09:31:40 desk-01 catalog-auth[4357]: sign-in failed for card 37136 from 10.42.92.242 (preset PIN)
5 - Nov 16 09:31:42 desk-01 catalog-auth[4357]: sign-in failed for card 37136 from 10.42.92.242 (preset PIN)
6 - Nov 16 09:31:44 desk-01 catalog-auth[4357]: sign-in failed for card 28013 from 10.42.92.242 (preset PIN)
7 - Nov 16 09:31:47 desk-01 catalog-auth[4357]: sign-in accepted for card 25061 from 10.42.92.242
8 - Nov 16 09:31:55 desk-01 catalog-auth[4357]: sign-in failed for card 37136 from 10.42.92.242 (preset PIN)
9 - Nov 16 09:31:57 desk-01 catalog-auth[4357]: sign-in failed for card 82212 from 10.42.92.242 (preset PIN)
10 - Nov 16 09:32:02 desk-01 catalog-auth[4357]: sign-in failed for card 90854 from 10.42.92.242 (preset PIN)
11 - Nov 16 09:32:08 desk-01 catalog-auth[4357]: sign-in failed for card 54283 from 10.42.32.123
12 - Nov 16 09:33:00 desk-01 catalog-auth[4357]: sign-in failed for card 66021 from 10.42.99.248 (preset PIN)
13 - Nov 16 09:33:45 desk-01 catalog-auth[4357]: sign-in failed for card 61494 from 10.42.99.248
14 - Nov 16 09:33:51 desk-01 catalog-auth[4357]: sign-in failed for card 66021 from 10.42.32.123
15 - Nov 16 09:34:01 desk-01 catalog-auth[4357]: sign-in failed for card 82212 from 10.42.32.123
16 - Nov 16 09:34:04 desk-01 catalog-auth[4357]: sign-in failed for card 66021 from 10.42.155.112
17 - Nov 16 09:34:56 desk-01 catalog-auth[4357]: sign-in failed for card 62253 from 10.42.32.123
18 - Nov 16 09:34:57 desk-01 catalog-auth[4357]: sign-in accepted for card 90854 from 10.42.155.112
19 - Nov 16 09:37:05 desk-01 catalog-auth[4357]: sign-in failed for card 25061 from 10.42.99.248
20 - Nov 16 09:39:05 desk-01 catalog-auth[4357]: sign-in failed for card 66021 from 10.42.99.248
21 - Nov 16 09:40:08 desk-01 catalog-auth[4357]: sign-in failed for card 37136 from 10.42.32.123 (preset PIN)
22 - Nov 16 09:40:53 desk-01 catalog-auth[4357]: sign-in failed for card 68875 from 10.42.99.248
23 - Nov 16 09:47:23 desk-01 catalog-auth[4357]: sign-in failed for card 90854 from 10.42.99.248
24 - Nov 16 09:47:35 desk-01 catalog-auth[4357]: sign-in failed for card 90854 from 10.42.99.248
25 - Nov 16 09:51:00 desk-01 catalog-auth[4357]: sign-in failed for card 90854 from 10.42.99.248
```

- **A.** `10.42.92.242`: 7 failed sign-ins, credential stuffing
- **B.** `10.42.92.242`: 8 failed sign-ins, credential stuffing
- **C.** `10.42.92.242`: 7 failed sign-ins, password spraying
- **D.** `10.42.92.242`: 7 failed sign-ins, online guessing against one account

## Problem 5

Which source has the most failed sign-ins from 19:32:00 to 19:36:59 inclusive, how many, and which pattern do they show?

```text
1 - Jan 28 19:25:16 desk-01 catalog-auth[6432]: sign-in failed for card 27314 from 10.42.211.112
2 - Jan 28 19:32:04 desk-01 catalog-auth[6432]: sign-in failed for card 87796 from 10.42.236.102
3 - Jan 28 19:32:13 desk-01 catalog-auth[6432]: sign-in failed for card 87796 from 10.42.236.102
4 - Jan 28 19:32:15 desk-01 catalog-auth[6432]: sign-in failed for card 73207 from 10.42.141.4
5 - Jan 28 19:32:19 desk-01 catalog-auth[6432]: sign-in failed for card 85549 from 10.42.211.112
6 - Jan 28 19:32:20 desk-01 catalog-auth[6432]: sign-in failed for card 12786 from 10.42.141.4
7 - Jan 28 19:32:26 desk-01 catalog-auth[6432]: sign-in accepted for card 77742 from 10.42.211.112
8 - Jan 28 19:32:29 desk-01 catalog-auth[6432]: sign-in failed for card 87796 from 10.42.141.4
9 - Jan 28 19:32:33 desk-01 catalog-auth[6432]: sign-in failed for card 87796 from 10.42.236.102
10 - Jan 28 19:32:50 desk-01 catalog-auth[6432]: sign-in failed for card 87796 from 10.42.236.102
11 - Jan 28 19:32:55 desk-01 catalog-auth[6432]: sign-in failed for card 12786 from 10.42.211.112
12 - Jan 28 19:33:11 desk-01 catalog-auth[6432]: sign-in failed for card 12786 from 10.42.51.211
13 - Jan 28 19:33:16 desk-01 catalog-auth[6432]: sign-in failed for card 84938 from 10.42.141.4
14 - Jan 28 19:34:08 desk-01 catalog-auth[6432]: sign-in failed for card 87796 from 10.42.236.102
15 - Jan 28 19:34:20 desk-01 catalog-auth[6432]: sign-in accepted for card 77742 from 10.42.236.102
16 - Jan 28 19:34:40 desk-01 catalog-auth[6432]: sign-in failed for card 77742 from 10.42.51.211
17 - Jan 28 19:34:57 desk-01 catalog-auth[6432]: sign-in failed for card 77742 from 10.42.51.211
18 - Jan 28 19:35:04 desk-01 catalog-auth[6432]: sign-in failed for card 10233 from 10.42.141.4 (preset PIN)
19 - Jan 28 19:36:44 desk-01 catalog-auth[6432]: sign-in failed for card 73207 from 10.42.211.112
20 - Jan 28 19:36:50 desk-01 catalog-auth[6432]: sign-in failed for card 87796 from 10.42.236.102
21 - Jan 28 19:36:54 desk-01 catalog-auth[6432]: sign-in failed for card 87796 from 10.42.236.102
22 - Jan 28 19:37:32 desk-01 catalog-auth[6432]: sign-in failed for card 27314 from 10.42.211.112
23 - Jan 28 19:37:38 desk-01 catalog-auth[6432]: sign-in failed for card 27314 from 10.42.211.112
24 - Jan 28 19:41:45 desk-01 catalog-auth[6432]: sign-in failed for card 27314 from 10.42.211.112
25 - Jan 28 19:43:12 desk-01 catalog-auth[6432]: sign-in failed for card 27314 from 10.42.211.112
26 - Jan 28 19:45:42 desk-01 catalog-auth[6432]: sign-in failed for card 27314 from 10.42.211.112
```

- **A.** `10.42.236.102`: 7 failed sign-ins, password spraying
- **B.** `10.42.236.102`: 8 failed sign-ins, online guessing against one account
- **C.** `10.42.236.102`: 7 failed sign-ins, online guessing against one account
- **D.** `10.42.236.102`: 7 failed sign-ins, credential stuffing

## Problem 6

Which source has the most failed sign-ins from 09:44:00 to 09:53:59 inclusive, how many, and which pattern do they show?

```text
1 - Dec 14 09:32:25 desk-01 catalog-auth[539]: sign-in failed for card 37620 from 10.42.233.102
2 - Dec 14 09:42:46 desk-01 catalog-auth[539]: sign-in failed for card 37620 from 10.42.233.102
3 - Dec 14 09:45:02 desk-01 catalog-auth[539]: sign-in failed for card 92500 from 10.42.20.249
4 - Dec 14 09:45:48 desk-01 catalog-auth[539]: sign-in failed for card 26336 from 10.42.20.249
5 - Dec 14 09:45:55 desk-01 catalog-auth[539]: sign-in failed for card 98279 from 10.42.26.37 (preset PIN)
6 - Dec 14 09:46:04 desk-01 catalog-auth[539]: sign-in failed for card 33114 from 10.42.26.37 (preset PIN)
7 - Dec 14 09:46:23 desk-01 catalog-auth[539]: sign-in failed for card 37620 from 10.42.186.62
8 - Dec 14 09:46:26 desk-01 catalog-auth[539]: sign-in failed for card 27457 from 10.42.186.62
9 - Dec 14 09:46:35 desk-01 catalog-auth[539]: sign-in failed for card 57694 from 10.42.186.62
10 - Dec 14 09:46:37 desk-01 catalog-auth[539]: sign-in failed for card 71688 from 10.42.186.62
11 - Dec 14 09:47:12 desk-01 catalog-auth[539]: sign-in failed for card 26336 from 10.42.26.37 (preset PIN)
12 - Dec 14 09:50:13 desk-01 catalog-auth[539]: sign-in accepted for card 98279 from 10.42.26.37
13 - Dec 14 09:52:11 desk-01 catalog-auth[539]: sign-in accepted for card 71688 from 10.42.186.62
14 - Dec 14 09:53:58 desk-01 catalog-auth[539]: sign-in failed for card 57653 from 10.42.20.249
15 - Dec 14 09:57:26 desk-01 catalog-auth[539]: sign-in failed for card 37620 from 10.42.233.102
16 - Dec 14 10:04:58 desk-01 catalog-auth[539]: sign-in failed for card 37620 from 10.42.233.102
```

- **A.** `10.42.186.62`: 4 failed sign-ins, password spraying
- **B.** `10.42.186.62`: 4 failed sign-ins, online guessing against one account
- **C.** `10.42.186.62`: 4 failed sign-ins, credential stuffing
- **D.** `10.42.186.62`: 5 failed sign-ins, password spraying

## Problem 7

Which source has the most failed sign-ins from 11:10:00 to 11:19:59 inclusive, how many, and which pattern do they show?

```text
1 - Nov 26 10:59:03 desk-01 catalog-auth[9431]: sign-in failed for card 93873 from 10.42.220.231
2 - Nov 26 11:10:37 desk-01 catalog-auth[9431]: sign-in failed for card 65683 from 10.42.189.93
3 - Nov 26 11:11:52 desk-01 catalog-auth[9431]: sign-in failed for card 64987 from 10.42.189.93
4 - Nov 26 11:12:30 desk-01 catalog-auth[9431]: sign-in accepted for card 91896 from 10.42.71.69
5 - Nov 26 11:14:18 desk-01 catalog-auth[9431]: sign-in failed for card 23001 from 10.42.71.69 (preset PIN)
6 - Nov 26 11:14:48 desk-01 catalog-auth[9431]: sign-in failed for card 65683 from 10.42.181.253 (preset PIN)
7 - Nov 26 11:14:50 desk-01 catalog-auth[9431]: sign-in accepted for card 93873 from 10.42.71.69
8 - Nov 26 11:15:05 desk-01 catalog-auth[9431]: sign-in failed for card 26162 from 10.42.181.253 (preset PIN)
9 - Nov 26 11:15:10 desk-01 catalog-auth[9431]: sign-in failed for card 93873 from 10.42.181.253 (preset PIN)
10 - Nov 26 11:15:18 desk-01 catalog-auth[9431]: sign-in failed for card 65683 from 10.42.181.253 (preset PIN)
11 - Nov 26 11:17:12 desk-01 catalog-auth[9431]: sign-in failed for card 64987 from 10.42.220.231
12 - Nov 26 11:18:13 desk-01 catalog-auth[9431]: sign-in failed for card 64987 from 10.42.189.93
13 - Nov 26 11:18:49 desk-01 catalog-auth[9431]: sign-in accepted for card 90652 from 10.42.71.69
14 - Nov 26 11:19:36 desk-01 catalog-auth[9431]: sign-in failed for card 91896 from 10.42.220.231
15 - Nov 26 11:22:11 desk-01 catalog-auth[9431]: sign-in failed for card 93873 from 10.42.220.231
16 - Nov 26 11:25:25 desk-01 catalog-auth[9431]: sign-in failed for card 93873 from 10.42.220.231
```

- **A.** `10.42.181.253`: 4 failed sign-ins, online guessing against one account
- **B.** `10.42.181.253`: 4 failed sign-ins, password spraying
- **C.** `10.42.181.253`: 4 failed sign-ins, credential stuffing
- **D.** `10.42.220.231`: 5 failed sign-ins, credential stuffing

## Problem 8

Which source has the most failed sign-ins from 17:24:00 to 17:33:59 inclusive, how many, and which pattern do they show?

```text
1 - Apr 15 17:13:01 desk-01 catalog-auth[6530]: sign-in failed for card 72414 from 10.42.150.43
2 - Apr 15 17:16:04 desk-01 catalog-auth[6530]: sign-in failed for card 72414 from 10.42.150.43
3 - Apr 15 17:20:46 desk-01 catalog-auth[6530]: sign-in failed for card 72414 from 10.42.150.43
4 - Apr 15 17:25:57 desk-01 catalog-auth[6530]: sign-in accepted for card 29886 from 10.42.150.43
5 - Apr 15 17:26:11 desk-01 catalog-auth[6530]: sign-in failed for card 31005 from 10.42.18.44 (preset PIN)
6 - Apr 15 17:26:58 desk-01 catalog-auth[6530]: sign-in failed for card 74923 from 10.42.12.148 (preset PIN)
7 - Apr 15 17:27:02 desk-01 catalog-auth[6530]: sign-in failed for card 72414 from 10.42.12.148 (preset PIN)
8 - Apr 15 17:27:04 desk-01 catalog-auth[6530]: sign-in failed for card 18739 from 10.42.12.148 (preset PIN)
9 - Apr 15 17:27:08 desk-01 catalog-auth[6530]: sign-in failed for card 94215 from 10.42.12.148 (preset PIN)
10 - Apr 15 17:27:09 desk-01 catalog-auth[6530]: sign-in failed for card 31005 from 10.42.12.148 (preset PIN)
11 - Apr 15 17:27:19 desk-01 catalog-auth[6530]: sign-in failed for card 13955 from 10.42.12.148 (preset PIN)
12 - Apr 15 17:27:52 desk-01 catalog-auth[6530]: sign-in accepted for card 55126 from 10.42.226.184
13 - Apr 15 17:27:56 desk-01 catalog-auth[6530]: sign-in accepted for card 74923 from 10.42.12.148
14 - Apr 15 17:29:48 desk-01 catalog-auth[6530]: sign-in accepted for card 72414 from 10.42.226.184
15 - Apr 15 17:33:16 desk-01 catalog-auth[6530]: sign-in failed for card 29886 from 10.42.18.44
16 - Apr 15 17:33:58 desk-01 catalog-auth[6530]: sign-in failed for card 29886 from 10.42.226.184
17 - Apr 15 17:40:56 desk-01 catalog-auth[6530]: sign-in failed for card 72414 from 10.42.150.43
18 - Apr 15 17:45:07 desk-01 catalog-auth[6530]: sign-in failed for card 72414 from 10.42.150.43
19 - Apr 15 17:45:45 desk-01 catalog-auth[6530]: sign-in failed for card 72414 from 10.42.150.43
```

- **A.** `10.42.12.148`: 6 failed sign-ins, password spraying
- **B.** `10.42.12.148`: 6 failed sign-ins, credential stuffing
- **C.** `10.42.12.148`: 7 failed sign-ins, credential stuffing
- **D.** `10.42.12.148`: 6 failed sign-ins, online guessing against one account

## Problem 9

Which source has the most failed sign-ins from 19:43:00 to 19:52:59 inclusive, how many, and which pattern do they show?

```text
1 - Oct  5 19:33:38 desk-01 catalog-auth[5997]: sign-in failed for card 43903 from 10.42.145.203
2 - Oct  5 19:37:19 desk-01 catalog-auth[5997]: sign-in failed for card 43903 from 10.42.145.203
3 - Oct  5 19:37:48 desk-01 catalog-auth[5997]: sign-in failed for card 43903 from 10.42.145.203
4 - Oct  5 19:44:08 desk-01 catalog-auth[5997]: sign-in accepted for card 59890 from 10.42.140.174
5 - Oct  5 19:44:21 desk-01 catalog-auth[5997]: sign-in accepted for card 49853 from 10.42.9.241
6 - Oct  5 19:46:30 desk-01 catalog-auth[5997]: sign-in failed for card 43101 from 10.42.40.143 (preset PIN)
7 - Oct  5 19:47:27 desk-01 catalog-auth[5997]: sign-in failed for card 11369 from 10.42.40.143
8 - Oct  5 19:48:05 desk-01 catalog-auth[5997]: sign-in failed for card 59890 from 10.42.140.174
9 - Oct  5 19:48:27 desk-01 catalog-auth[5997]: sign-in failed for card 59890 from 10.42.140.174
10 - Oct  5 19:48:37 desk-01 catalog-auth[5997]: sign-in accepted for card 60207 from 10.42.40.143
11 - Oct  5 19:48:58 desk-01 catalog-auth[5997]: sign-in failed for card 59890 from 10.42.140.174
12 - Oct  5 19:49:03 desk-01 catalog-auth[5997]: sign-in accepted for card 59890 from 10.42.145.203
13 - Oct  5 19:49:15 desk-01 catalog-auth[5997]: sign-in failed for card 59890 from 10.42.140.174
14 - Oct  5 19:49:22 desk-01 catalog-auth[5997]: sign-in failed for card 88773 from 10.42.145.203
15 - Oct  5 19:50:19 desk-01 catalog-auth[5997]: sign-in failed for card 43101 from 10.42.145.203
16 - Oct  5 19:51:22 desk-01 catalog-auth[5997]: sign-in failed for card 37114 from 10.42.9.241
17 - Oct  5 19:52:33 desk-01 catalog-auth[5997]: sign-in failed for card 59773 from 10.42.40.143
18 - Oct  5 19:55:04 desk-01 catalog-auth[5997]: sign-in failed for card 43903 from 10.42.145.203
19 - Oct  5 19:59:45 desk-01 catalog-auth[5997]: sign-in failed for card 43903 from 10.42.145.203
```

- **A.** `10.42.140.174`: 4 failed sign-ins, password spraying
- **B.** `10.42.140.174`: 5 failed sign-ins, online guessing against one account
- **C.** `10.42.140.174`: 4 failed sign-ins, credential stuffing
- **D.** `10.42.140.174`: 4 failed sign-ins, online guessing against one account

## Problem 10

Which source has the most failed sign-ins from 17:40:00 to 17:49:59 inclusive, how many, and which pattern do they show?

```text
1 - Nov  7 17:30:45 desk-01 catalog-auth[6673]: sign-in failed for card 88435 from 10.42.56.189
2 - Nov  7 17:33:45 desk-01 catalog-auth[6673]: sign-in failed for card 88435 from 10.42.56.189
3 - Nov  7 17:38:54 desk-01 catalog-auth[6673]: sign-in failed for card 88435 from 10.42.56.189
4 - Nov  7 17:39:53 desk-01 catalog-auth[6673]: sign-in failed for card 88435 from 10.42.56.189
5 - Nov  7 17:42:21 desk-01 catalog-auth[6673]: sign-in failed for card 57583 from 10.42.17.27
6 - Nov  7 17:42:24 desk-01 catalog-auth[6673]: sign-in failed for card 24260 from 10.42.17.27
7 - Nov  7 17:42:28 desk-01 catalog-auth[6673]: sign-in failed for card 65919 from 10.42.17.27
8 - Nov  7 17:42:34 desk-01 catalog-auth[6673]: sign-in failed for card 63080 from 10.42.17.27
9 - Nov  7 17:42:41 desk-01 catalog-auth[6673]: sign-in failed for card 88435 from 10.42.17.27
10 - Nov  7 17:43:23 desk-01 catalog-auth[6673]: sign-in failed for card 88435 from 10.42.81.81
11 - Nov  7 17:45:17 desk-01 catalog-auth[6673]: sign-in accepted for card 50936 from 10.42.17.27
12 - Nov  7 17:45:20 desk-01 catalog-auth[6673]: sign-in accepted for card 50936 from 10.42.101.146
13 - Nov  7 17:45:52 desk-01 catalog-auth[6673]: sign-in failed for card 11445 from 10.42.81.81 (preset PIN)
14 - Nov  7 17:47:44 desk-01 catalog-auth[6673]: sign-in failed for card 63080 from 10.42.81.81
15 - Nov  7 17:57:20 desk-01 catalog-auth[6673]: sign-in failed for card 88435 from 10.42.56.189
16 - Nov  7 17:59:01 desk-01 catalog-auth[6673]: sign-in failed for card 88435 from 10.42.56.189
```

- **A.** `10.42.17.27`: 5 failed sign-ins, password spraying
- **B.** `10.42.17.27`: 5 failed sign-ins, credential stuffing
- **C.** `10.42.17.27`: 6 failed sign-ins, password spraying
- **D.** `10.42.17.27`: 5 failed sign-ins, online guessing against one account

## Problem 11

Which source has the most failed sign-ins from 16:46:00 to 16:55:59 inclusive, how many, and which pattern do they show?

```text
1 - Nov 27 16:40:12 desk-01 catalog-auth[7948]: sign-in failed for card 54304 from 10.42.195.40
2 - Nov 27 16:43:53 desk-01 catalog-auth[7948]: sign-in failed for card 54304 from 10.42.195.40
3 - Nov 27 16:44:36 desk-01 catalog-auth[7948]: sign-in failed for card 54304 from 10.42.195.40
4 - Nov 27 16:46:58 desk-01 catalog-auth[7948]: sign-in accepted for card 45440 from 10.42.189.226
5 - Nov 27 16:49:16 desk-01 catalog-auth[7948]: sign-in failed for card 56316 from 10.42.189.226 (preset PIN)
6 - Nov 27 16:49:20 desk-01 catalog-auth[7948]: sign-in failed for card 45440 from 10.42.189.226 (preset PIN)
7 - Nov 27 16:49:23 desk-01 catalog-auth[7948]: sign-in failed for card 46765 from 10.42.189.226 (preset PIN)
8 - Nov 27 16:49:29 desk-01 catalog-auth[7948]: sign-in failed for card 45440 from 10.42.189.226 (preset PIN)
9 - Nov 27 16:49:30 desk-01 catalog-auth[7948]: sign-in failed for card 63093 from 10.42.189.226 (preset PIN)
10 - Nov 27 16:50:44 desk-01 catalog-auth[7948]: sign-in accepted for card 54304 from 10.42.119.9
11 - Nov 27 16:50:50 desk-01 catalog-auth[7948]: sign-in failed for card 45440 from 10.42.93.62
12 - Nov 27 16:51:35 desk-01 catalog-auth[7948]: sign-in failed for card 93136 from 10.42.93.62
13 - Nov 27 16:52:14 desk-01 catalog-auth[7948]: sign-in accepted for card 56316 from 10.42.119.9
14 - Nov 27 16:53:24 desk-01 catalog-auth[7948]: sign-in failed for card 95417 from 10.42.195.40
15 - Nov 27 16:56:23 desk-01 catalog-auth[7948]: sign-in failed for card 54304 from 10.42.195.40
16 - Nov 27 17:00:32 desk-01 catalog-auth[7948]: sign-in failed for card 54304 from 10.42.195.40
17 - Nov 27 17:04:38 desk-01 catalog-auth[7948]: sign-in failed for card 54304 from 10.42.195.40
```

- **A.** `10.42.189.226`: 5 failed sign-ins, credential stuffing
- **B.** `10.42.189.226`: 6 failed sign-ins, credential stuffing
- **C.** `10.42.189.226`: 5 failed sign-ins, password spraying
- **D.** `10.42.189.226`: 5 failed sign-ins, online guessing against one account

## Problem 12

Which source has the most failed sign-ins from 11:15:00 to 11:24:59 inclusive, how many, and which pattern do they show?

```text
1 - Jun 10 11:09:39 desk-01 catalog-auth[1502]: sign-in failed for card 56113 from 10.42.205.31
2 - Jun 10 11:15:03 desk-01 catalog-auth[1502]: sign-in accepted for card 30050 from 10.42.164.98
3 - Jun 10 11:15:08 desk-01 catalog-auth[1502]: sign-in failed for card 52080 from 10.42.205.31
4 - Jun 10 11:16:10 desk-01 catalog-auth[1502]: sign-in failed for card 52080 from 10.42.205.31
5 - Jun 10 11:16:54 desk-01 catalog-auth[1502]: sign-in failed for card 52080 from 10.42.205.31
6 - Jun 10 11:17:22 desk-01 catalog-auth[1502]: sign-in failed for card 63661 from 10.42.49.164
7 - Jun 10 11:17:31 desk-01 catalog-auth[1502]: sign-in failed for card 52080 from 10.42.205.31
8 - Jun 10 11:18:52 desk-01 catalog-auth[1502]: sign-in failed for card 53212 from 10.42.164.98
9 - Jun 10 11:19:16 desk-01 catalog-auth[1502]: sign-in failed for card 78878 from 10.42.244.193
10 - Jun 10 11:19:35 desk-01 catalog-auth[1502]: sign-in failed for card 52080 from 10.42.205.31
11 - Jun 10 11:19:57 desk-01 catalog-auth[1502]: sign-in failed for card 52080 from 10.42.205.31
12 - Jun 10 11:22:11 desk-01 catalog-auth[1502]: sign-in failed for card 56113 from 10.42.164.98 (preset PIN)
13 - Jun 10 11:22:29 desk-01 catalog-auth[1502]: sign-in failed for card 52080 from 10.42.205.31
14 - Jun 10 11:23:55 desk-01 catalog-auth[1502]: sign-in accepted for card 60165 from 10.42.205.31
15 - Jun 10 11:29:00 desk-01 catalog-auth[1502]: sign-in failed for card 56113 from 10.42.205.31
16 - Jun 10 11:33:59 desk-01 catalog-auth[1502]: sign-in failed for card 56113 from 10.42.205.31
```

- **A.** `10.42.205.31`: 7 failed sign-ins, password spraying
- **B.** `10.42.205.31`: 10 failed sign-ins, online guessing against one account
- **C.** `10.42.205.31`: 8 failed sign-ins, online guessing against one account
- **D.** `10.42.205.31`: 7 failed sign-ins, online guessing against one account
