# Count failed sign-ins and name the pattern: set 02

Kind `failed-logins`, seed 2, 12 problems. Framework: LO-4.4.D, EK-4.4.D.1, EK-4.4.D.3, EK-4.4.D.4.

The problems are those of `apcy drills generate --kind failed-logins --seed 2 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-02-answers.md).

Each problem prints rows from the library catalog's sign-in service; patrons sign in with a five-digit card number. Count only `sign-in failed` rows, only inside the stated window, grouped by the address after `from`. Then name the pattern the busiest source shows: repeated failures for one card are online guessing against one account; failures for many different cards within seconds are password spraying; a burst the service flags `(preset PIN)` (the starting PIN printed on new cards, a default credential) is credential stuffing.

## Problem 1

Which source has the most failed sign-ins from 15:44:00 to 15:48:59 inclusive, how many, and which pattern do they show?

```text
1 - Aug 15 15:34:19 desk-01 catalog-auth[788]: sign-in failed for card 47484 from 10.42.248.210
2 - Aug 15 15:40:27 desk-01 catalog-auth[788]: sign-in failed for card 47484 from 10.42.248.210
3 - Aug 15 15:42:59 desk-01 catalog-auth[788]: sign-in failed for card 47484 from 10.42.248.210
4 - Aug 15 15:43:07 desk-01 catalog-auth[788]: sign-in failed for card 47484 from 10.42.248.210
5 - Aug 15 15:44:17 desk-01 catalog-auth[788]: sign-in failed for card 99922 from 10.42.231.219
6 - Aug 15 15:44:32 desk-01 catalog-auth[788]: sign-in failed for card 99922 from 10.42.231.219
7 - Aug 15 15:45:16 desk-01 catalog-auth[788]: sign-in failed for card 99922 from 10.42.231.219
8 - Aug 15 15:45:24 desk-01 catalog-auth[788]: sign-in accepted for card 37989 from 10.42.40.98
9 - Aug 15 15:45:35 desk-01 catalog-auth[788]: sign-in failed for card 99922 from 10.42.231.219
10 - Aug 15 15:45:57 desk-01 catalog-auth[788]: sign-in failed for card 99922 from 10.42.231.219
11 - Aug 15 15:46:06 desk-01 catalog-auth[788]: sign-in accepted for card 99922 from 10.42.231.219
12 - Aug 15 15:46:22 desk-01 catalog-auth[788]: sign-in accepted for card 99922 from 10.42.248.210
13 - Aug 15 15:46:47 desk-01 catalog-auth[788]: sign-in failed for card 99922 from 10.42.231.219
14 - Aug 15 15:48:55 desk-01 catalog-auth[788]: sign-in failed for card 99922 from 10.42.231.219
15 - Aug 15 15:49:00 desk-01 catalog-auth[788]: sign-in failed for card 47484 from 10.42.248.210
16 - Aug 15 15:50:54 desk-01 catalog-auth[788]: sign-in failed for card 47484 from 10.42.248.210
17 - Aug 15 15:59:30 desk-01 catalog-auth[788]: sign-in failed for card 47484 from 10.42.248.210
```

- **A.** `10.42.231.219`: 8 failed sign-ins, online guessing against one account
- **B.** `10.42.231.219`: 7 failed sign-ins, online guessing against one account
- **C.** `10.42.231.219`: 7 failed sign-ins, credential stuffing
- **D.** `10.42.231.219`: 7 failed sign-ins, password spraying

## Problem 2

Which source has the most failed sign-ins from 10:48:00 to 10:57:59 inclusive, how many, and which pattern do they show?

```text
1 - Apr  6 10:40:17 desk-01 catalog-auth[5509]: sign-in failed for card 52220 from 10.42.96.57
2 - Apr  6 10:44:28 desk-01 catalog-auth[5509]: sign-in failed for card 52220 from 10.42.96.57
3 - Apr  6 10:48:41 desk-01 catalog-auth[5509]: sign-in failed for card 44074 from 10.42.85.222
4 - Apr  6 10:48:50 desk-01 catalog-auth[5509]: sign-in failed for card 85981 from 10.42.96.57
5 - Apr  6 10:49:13 desk-01 catalog-auth[5509]: sign-in failed for card 23341 from 10.42.59.232
6 - Apr  6 10:49:20 desk-01 catalog-auth[5509]: sign-in failed for card 23341 from 10.42.59.232
7 - Apr  6 10:49:31 desk-01 catalog-auth[5509]: sign-in failed for card 23341 from 10.42.59.232
8 - Apr  6 10:49:40 desk-01 catalog-auth[5509]: sign-in failed for card 23341 from 10.42.59.232
9 - Apr  6 10:49:48 desk-01 catalog-auth[5509]: sign-in failed for card 23341 from 10.42.59.232
10 - Apr  6 10:50:37 desk-01 catalog-auth[5509]: sign-in accepted for card 23341 from 10.42.96.57
11 - Apr  6 10:52:45 desk-01 catalog-auth[5509]: sign-in failed for card 23341 from 10.42.59.232
12 - Apr  6 10:53:23 desk-01 catalog-auth[5509]: sign-in failed for card 69207 from 10.42.31.131
13 - Apr  6 10:53:30 desk-01 catalog-auth[5509]: sign-in accepted for card 23341 from 10.42.59.232
14 - Apr  6 10:53:39 desk-01 catalog-auth[5509]: sign-in accepted for card 64262 from 10.42.59.232
15 - Apr  6 10:53:42 desk-01 catalog-auth[5509]: sign-in failed for card 85981 from 10.42.96.57 (preset PIN)
16 - Apr  6 10:54:08 desk-01 catalog-auth[5509]: sign-in failed for card 76517 from 10.42.85.222
17 - Apr  6 10:55:09 desk-01 catalog-auth[5509]: sign-in failed for card 52220 from 10.42.96.57 (preset PIN)
18 - Apr  6 10:55:15 desk-01 catalog-auth[5509]: sign-in failed for card 85981 from 10.42.85.222
19 - Apr  6 10:56:53 desk-01 catalog-auth[5509]: sign-in failed for card 44074 from 10.42.85.222
20 - Apr  6 10:58:53 desk-01 catalog-auth[5509]: sign-in failed for card 52220 from 10.42.96.57
21 - Apr  6 11:04:29 desk-01 catalog-auth[5509]: sign-in failed for card 52220 from 10.42.96.57
22 - Apr  6 11:05:41 desk-01 catalog-auth[5509]: sign-in failed for card 52220 from 10.42.96.57
23 - Apr  6 11:06:30 desk-01 catalog-auth[5509]: sign-in failed for card 52220 from 10.42.96.57
24 - Apr  6 11:09:42 desk-01 catalog-auth[5509]: sign-in failed for card 52220 from 10.42.96.57
```

- **A.** `10.42.59.232`: 6 failed sign-ins, credential stuffing
- **B.** `10.42.59.232`: 6 failed sign-ins, online guessing against one account
- **C.** `10.42.59.232`: 8 failed sign-ins, online guessing against one account
- **D.** `10.42.59.232`: 6 failed sign-ins, password spraying

## Problem 3

Which source has the most failed sign-ins from 13:41:00 to 13:50:59 inclusive, how many, and which pattern do they show?

```text
1 - May  2 13:40:57 desk-01 catalog-auth[535]: sign-in failed for card 50204 from 10.42.38.156
2 - May  2 13:41:15 desk-01 catalog-auth[535]: sign-in failed for card 17632 from 10.42.38.156 (preset PIN)
3 - May  2 13:43:15 desk-01 catalog-auth[535]: sign-in failed for card 98129 from 10.42.11.43
4 - May  2 13:46:47 desk-01 catalog-auth[535]: sign-in failed for card 20206 from 10.42.175.98
5 - May  2 13:46:54 desk-01 catalog-auth[535]: sign-in failed for card 36865 from 10.42.175.98
6 - May  2 13:47:01 desk-01 catalog-auth[535]: sign-in failed for card 18283 from 10.42.175.98
7 - May  2 13:47:02 desk-01 catalog-auth[535]: sign-in failed for card 50204 from 10.42.175.98
8 - May  2 13:47:04 desk-01 catalog-auth[535]: sign-in failed for card 27279 from 10.42.175.98
9 - May  2 13:47:05 desk-01 catalog-auth[535]: sign-in failed for card 98129 from 10.42.38.156
10 - May  2 13:47:21 desk-01 catalog-auth[535]: sign-in failed for card 18283 from 10.42.38.156
11 - May  2 13:47:52 desk-01 catalog-auth[535]: sign-in accepted for card 50204 from 10.42.11.43
12 - May  2 13:48:01 desk-01 catalog-auth[535]: sign-in failed for card 88369 from 10.42.38.156
13 - May  2 13:49:08 desk-01 catalog-auth[535]: sign-in failed for card 58142 from 10.42.78.4
14 - May  2 13:59:55 desk-01 catalog-auth[535]: sign-in failed for card 50204 from 10.42.38.156
15 - May  2 14:00:53 desk-01 catalog-auth[535]: sign-in failed for card 50204 from 10.42.38.156
```

- **A.** `10.42.38.156`: 7 failed sign-ins, password spraying
- **B.** `10.42.175.98`: 5 failed sign-ins, credential stuffing
- **C.** `10.42.175.98`: 5 failed sign-ins, online guessing against one account
- **D.** `10.42.175.98`: 5 failed sign-ins, password spraying

## Problem 4

Which source has the most failed sign-ins from 16:18:00 to 16:27:59 inclusive, how many, and which pattern do they show?

```text
1 - Jun 13 16:08:30 desk-01 catalog-auth[1252]: sign-in failed for card 56115 from 10.42.206.219
2 - Jun 13 16:17:17 desk-01 catalog-auth[1252]: sign-in failed for card 56115 from 10.42.206.219
3 - Jun 13 16:18:28 desk-01 catalog-auth[1252]: sign-in failed for card 56115 from 10.42.206.219
4 - Jun 13 16:20:38 desk-01 catalog-auth[1252]: sign-in failed for card 56115 from 10.42.76.215
5 - Jun 13 16:20:50 desk-01 catalog-auth[1252]: sign-in failed for card 34898 from 10.42.76.215
6 - Jun 13 16:20:53 desk-01 catalog-auth[1252]: sign-in failed for card 25147 from 10.42.76.215
7 - Jun 13 16:20:57 desk-01 catalog-auth[1252]: sign-in failed for card 38988 from 10.42.76.215
8 - Jun 13 16:21:02 desk-01 catalog-auth[1252]: sign-in failed for card 18040 from 10.42.76.215
9 - Jun 13 16:21:05 desk-01 catalog-auth[1252]: sign-in failed for card 75629 from 10.42.76.215
10 - Jun 13 16:21:06 desk-01 catalog-auth[1252]: sign-in failed for card 88329 from 10.42.76.215
11 - Jun 13 16:21:49 desk-01 catalog-auth[1252]: sign-in failed for card 34898 from 10.42.11.121
12 - Jun 13 16:24:34 desk-01 catalog-auth[1252]: sign-in failed for card 25147 from 10.42.217.46
13 - Jun 13 16:24:42 desk-01 catalog-auth[1252]: sign-in failed for card 57924 from 10.42.206.219 (preset PIN)
14 - Jun 13 16:25:45 desk-01 catalog-auth[1252]: sign-in failed for card 34898 from 10.42.206.219 (preset PIN)
15 - Jun 13 16:26:11 desk-01 catalog-auth[1252]: sign-in accepted for card 88329 from 10.42.206.219
16 - Jun 13 16:26:50 desk-01 catalog-auth[1252]: sign-in failed for card 56115 from 10.42.11.121
17 - Jun 13 16:27:49 desk-01 catalog-auth[1252]: sign-in accepted for card 25147 from 10.42.76.215
18 - Jun 13 16:31:15 desk-01 catalog-auth[1252]: sign-in failed for card 56115 from 10.42.206.219
19 - Jun 13 16:31:40 desk-01 catalog-auth[1252]: sign-in failed for card 56115 from 10.42.206.219
20 - Jun 13 16:32:27 desk-01 catalog-auth[1252]: sign-in failed for card 56115 from 10.42.206.219
21 - Jun 13 16:37:38 desk-01 catalog-auth[1252]: sign-in failed for card 56115 from 10.42.206.219
22 - Jun 13 16:38:02 desk-01 catalog-auth[1252]: sign-in failed for card 56115 from 10.42.206.219
23 - Jun 13 16:39:24 desk-01 catalog-auth[1252]: sign-in failed for card 56115 from 10.42.206.219
```

- **A.** `10.42.76.215`: 7 failed sign-ins, credential stuffing
- **B.** `10.42.76.215`: 8 failed sign-ins, password spraying
- **C.** `10.42.76.215`: 7 failed sign-ins, password spraying
- **D.** `10.42.76.215`: 7 failed sign-ins, online guessing against one account

## Problem 5

Which source has the most failed sign-ins from 20:37:00 to 20:41:59 inclusive, how many, and which pattern do they show?

```text
1 - Aug 17 20:25:14 desk-01 catalog-auth[2861]: sign-in failed for card 34623 from 10.42.254.155
2 - Aug 17 20:26:06 desk-01 catalog-auth[2861]: sign-in failed for card 34623 from 10.42.254.155
3 - Aug 17 20:28:04 desk-01 catalog-auth[2861]: sign-in failed for card 34623 from 10.42.254.155
4 - Aug 17 20:37:02 desk-01 catalog-auth[2861]: sign-in accepted for card 34623 from 10.42.31.18
5 - Aug 17 20:37:14 desk-01 catalog-auth[2861]: sign-in failed for card 13775 from 10.42.98.146 (preset PIN)
6 - Aug 17 20:37:31 desk-01 catalog-auth[2861]: sign-in failed for card 93619 from 10.42.31.251
7 - Aug 17 20:37:45 desk-01 catalog-auth[2861]: sign-in failed for card 13775 from 10.42.98.146 (preset PIN)
8 - Aug 17 20:38:11 desk-01 catalog-auth[2861]: sign-in accepted for card 34623 from 10.42.31.18
9 - Aug 17 20:38:32 desk-01 catalog-auth[2861]: sign-in failed for card 59203 from 10.42.254.155
10 - Aug 17 20:38:42 desk-01 catalog-auth[2861]: sign-in failed for card 59203 from 10.42.254.155
11 - Aug 17 20:39:25 desk-01 catalog-auth[2861]: sign-in failed for card 59203 from 10.42.254.155
12 - Aug 17 20:40:43 desk-01 catalog-auth[2861]: sign-in failed for card 13775 from 10.42.31.251
13 - Aug 17 20:40:46 desk-01 catalog-auth[2861]: sign-in failed for card 59203 from 10.42.98.146
14 - Aug 17 20:40:58 desk-01 catalog-auth[2861]: sign-in failed for card 74384 from 10.42.31.251
15 - Aug 17 20:41:30 desk-01 catalog-auth[2861]: sign-in failed for card 59203 from 10.42.254.155
16 - Aug 17 20:41:48 desk-01 catalog-auth[2861]: sign-in failed for card 59203 from 10.42.254.155
17 - Aug 17 20:53:38 desk-01 catalog-auth[2861]: sign-in failed for card 34623 from 10.42.254.155
```

- **A.** `10.42.254.155`: 5 failed sign-ins, credential stuffing
- **B.** `10.42.254.155`: 9 failed sign-ins, online guessing against one account
- **C.** `10.42.254.155`: 5 failed sign-ins, password spraying
- **D.** `10.42.254.155`: 5 failed sign-ins, online guessing against one account

## Problem 6

Which source has the most failed sign-ins from 15:19:00 to 15:23:59 inclusive, how many, and which pattern do they show?

```text
1 - Sep  1 15:07:32 desk-01 catalog-auth[356]: sign-in failed for card 49957 from 10.42.92.200
2 - Sep  1 15:19:31 desk-01 catalog-auth[356]: sign-in failed for card 34591 from 10.42.172.239 (preset PIN)
3 - Sep  1 15:19:38 desk-01 catalog-auth[356]: sign-in failed for card 49957 from 10.42.172.239 (preset PIN)
4 - Sep  1 15:19:46 desk-01 catalog-auth[356]: sign-in failed for card 12011 from 10.42.172.239 (preset PIN)
5 - Sep  1 15:19:52 desk-01 catalog-auth[356]: sign-in failed for card 12011 from 10.42.172.239 (preset PIN)
6 - Sep  1 15:20:16 desk-01 catalog-auth[356]: sign-in failed for card 11204 from 10.42.92.200
7 - Sep  1 15:20:20 desk-01 catalog-auth[356]: sign-in failed for card 34591 from 10.42.245.190
8 - Sep  1 15:20:23 desk-01 catalog-auth[356]: sign-in failed for card 49957 from 10.42.120.144
9 - Sep  1 15:21:14 desk-01 catalog-auth[356]: sign-in failed for card 34850 from 10.42.92.200
10 - Sep  1 15:22:20 desk-01 catalog-auth[356]: sign-in accepted for card 46685 from 10.42.120.144
11 - Sep  1 15:32:25 desk-01 catalog-auth[356]: sign-in failed for card 49957 from 10.42.92.200
```

- **A.** `10.42.92.200`: 4 failed sign-ins, credential stuffing
- **B.** `10.42.172.239`: 4 failed sign-ins, password spraying
- **C.** `10.42.172.239`: 4 failed sign-ins, online guessing against one account
- **D.** `10.42.172.239`: 4 failed sign-ins, credential stuffing

## Problem 7

Which source has the most failed sign-ins from 19:17:00 to 19:21:59 inclusive, how many, and which pattern do they show?

```text
1 - Mar 26 19:05:30 desk-01 catalog-auth[6589]: sign-in failed for card 14582 from 10.42.80.70
2 - Mar 26 19:07:54 desk-01 catalog-auth[6589]: sign-in failed for card 14582 from 10.42.80.70
3 - Mar 26 19:17:58 desk-01 catalog-auth[6589]: sign-in failed for card 61855 from 10.42.238.178
4 - Mar 26 19:18:56 desk-01 catalog-auth[6589]: sign-in failed for card 42544 from 10.42.215.36
5 - Mar 26 19:19:11 desk-01 catalog-auth[6589]: sign-in failed for card 97715 from 10.42.238.178 (preset PIN)
6 - Mar 26 19:19:42 desk-01 catalog-auth[6589]: sign-in accepted for card 97715 from 10.42.26.69
7 - Mar 26 19:21:03 desk-01 catalog-auth[6589]: sign-in failed for card 58037 from 10.42.215.36
8 - Mar 26 19:21:26 desk-01 catalog-auth[6589]: sign-in failed for card 97715 from 10.42.80.70 (preset PIN)
9 - Mar 26 19:21:29 desk-01 catalog-auth[6589]: sign-in failed for card 81894 from 10.42.238.178 (preset PIN)
10 - Mar 26 19:21:31 desk-01 catalog-auth[6589]: sign-in failed for card 14582 from 10.42.80.70 (preset PIN)
11 - Mar 26 19:21:33 desk-01 catalog-auth[6589]: sign-in failed for card 97715 from 10.42.80.70 (preset PIN)
12 - Mar 26 19:21:46 desk-01 catalog-auth[6589]: sign-in failed for card 35542 from 10.42.80.70 (preset PIN)
13 - Mar 26 19:21:47 desk-01 catalog-auth[6589]: sign-in failed for card 51339 from 10.42.80.70 (preset PIN)
14 - Mar 26 19:33:49 desk-01 catalog-auth[6589]: sign-in failed for card 14582 from 10.42.80.70
```

- **A.** `10.42.80.70`: 5 failed sign-ins, password spraying
- **B.** `10.42.80.70`: 8 failed sign-ins, credential stuffing
- **C.** `10.42.80.70`: 5 failed sign-ins, credential stuffing
- **D.** `10.42.80.70`: 5 failed sign-ins, online guessing against one account

## Problem 8

Which source has the most failed sign-ins from 10:20:00 to 10:24:59 inclusive, how many, and which pattern do they show?

```text
1 - Mar 16 10:09:51 desk-01 catalog-auth[4374]: sign-in failed for card 49526 from 10.42.55.50
2 - Mar 16 10:11:22 desk-01 catalog-auth[4374]: sign-in failed for card 49526 from 10.42.55.50
3 - Mar 16 10:11:46 desk-01 catalog-auth[4374]: sign-in failed for card 49526 from 10.42.55.50
4 - Mar 16 10:14:36 desk-01 catalog-auth[4374]: sign-in failed for card 49526 from 10.42.55.50
5 - Mar 16 10:15:49 desk-01 catalog-auth[4374]: sign-in failed for card 49526 from 10.42.55.50
6 - Mar 16 10:18:48 desk-01 catalog-auth[4374]: sign-in failed for card 49526 from 10.42.55.50
7 - Mar 16 10:20:15 desk-01 catalog-auth[4374]: sign-in accepted for card 38821 from 10.42.253.55
8 - Mar 16 10:20:23 desk-01 catalog-auth[4374]: sign-in failed for card 39861 from 10.42.238.130 (preset PIN)
9 - Mar 16 10:20:40 desk-01 catalog-auth[4374]: sign-in failed for card 62665 from 10.42.75.117
10 - Mar 16 10:20:46 desk-01 catalog-auth[4374]: sign-in failed for card 49526 from 10.42.238.130 (preset PIN)
11 - Mar 16 10:21:06 desk-01 catalog-auth[4374]: sign-in failed for card 62665 from 10.42.75.117
12 - Mar 16 10:22:13 desk-01 catalog-auth[4374]: sign-in accepted for card 22903 from 10.42.253.55
13 - Mar 16 10:24:04 desk-01 catalog-auth[4374]: sign-in failed for card 38821 from 10.42.55.50
14 - Mar 16 10:24:07 desk-01 catalog-auth[4374]: sign-in failed for card 40658 from 10.42.55.50
15 - Mar 16 10:24:09 desk-01 catalog-auth[4374]: sign-in failed for card 49526 from 10.42.238.130 (preset PIN)
16 - Mar 16 10:24:14 desk-01 catalog-auth[4374]: sign-in failed for card 39861 from 10.42.55.50
17 - Mar 16 10:24:28 desk-01 catalog-auth[4374]: sign-in failed for card 22903 from 10.42.55.50
18 - Mar 16 10:24:33 desk-01 catalog-auth[4374]: sign-in failed for card 49526 from 10.42.55.50
```

- **A.** `10.42.55.50`: 5 failed sign-ins, credential stuffing
- **B.** `10.42.55.50`: 5 failed sign-ins, online guessing against one account
- **C.** `10.42.55.50`: 5 failed sign-ins, password spraying
- **D.** `10.42.55.50`: 11 failed sign-ins, password spraying

## Problem 9

Which source has the most failed sign-ins from 14:28:00 to 14:37:59 inclusive, how many, and which pattern do they show?

```text
1 - Jan 27 14:16:14 desk-01 catalog-auth[7681]: sign-in failed for card 72162 from 10.42.129.96
2 - Jan 27 14:16:22 desk-01 catalog-auth[7681]: sign-in failed for card 72162 from 10.42.129.96
3 - Jan 27 14:23:55 desk-01 catalog-auth[7681]: sign-in failed for card 72162 from 10.42.129.96
4 - Jan 27 14:25:08 desk-01 catalog-auth[7681]: sign-in failed for card 72162 from 10.42.129.96
5 - Jan 27 14:29:12 desk-01 catalog-auth[7681]: sign-in failed for card 62072 from 10.42.65.216
6 - Jan 27 14:29:34 desk-01 catalog-auth[7681]: sign-in accepted for card 34923 from 10.42.65.216
7 - Jan 27 14:29:47 desk-01 catalog-auth[7681]: sign-in failed for card 73057 from 10.42.65.216
8 - Jan 27 14:30:26 desk-01 catalog-auth[7681]: sign-in failed for card 25013 from 10.42.157.22
9 - Jan 27 14:30:48 desk-01 catalog-auth[7681]: sign-in failed for card 34532 from 10.42.65.216
10 - Jan 27 14:30:50 desk-01 catalog-auth[7681]: sign-in failed for card 78065 from 10.42.157.22
11 - Jan 27 14:31:07 desk-01 catalog-auth[7681]: sign-in failed for card 80212 from 10.42.157.22
12 - Jan 27 14:32:14 desk-01 catalog-auth[7681]: sign-in failed for card 34532 from 10.42.129.96
13 - Jan 27 14:33:26 desk-01 catalog-auth[7681]: sign-in failed for card 78065 from 10.42.65.216
14 - Jan 27 14:34:01 desk-01 catalog-auth[7681]: sign-in failed for card 94609 from 10.42.157.22
15 - Jan 27 14:34:07 desk-01 catalog-auth[7681]: sign-in failed for card 34532 from 10.42.129.96
16 - Jan 27 14:35:11 desk-01 catalog-auth[7681]: sign-in failed for card 25013 from 10.42.65.216
17 - Jan 27 14:35:48 desk-01 catalog-auth[7681]: sign-in failed for card 34532 from 10.42.129.96
18 - Jan 27 14:36:05 desk-01 catalog-auth[7681]: sign-in failed for card 34532 from 10.42.129.96
19 - Jan 27 14:36:48 desk-01 catalog-auth[7681]: sign-in failed for card 73057 from 10.42.37.57
20 - Jan 27 14:37:08 desk-01 catalog-auth[7681]: sign-in failed for card 34532 from 10.42.129.96
21 - Jan 27 14:37:16 desk-01 catalog-auth[7681]: sign-in failed for card 34532 from 10.42.129.96
22 - Jan 27 14:49:56 desk-01 catalog-auth[7681]: sign-in failed for card 72162 from 10.42.129.96
```

- **A.** `10.42.129.96`: 6 failed sign-ins, password spraying
- **B.** `10.42.129.96`: 6 failed sign-ins, credential stuffing
- **C.** `10.42.129.96`: 11 failed sign-ins, online guessing against one account
- **D.** `10.42.129.96`: 6 failed sign-ins, online guessing against one account

## Problem 10

Which source has the most failed sign-ins from 14:07:00 to 14:16:59 inclusive, how many, and which pattern do they show?

```text
1 - Jun  7 14:03:49 desk-01 catalog-auth[7904]: sign-in failed for card 49530 from 10.42.146.91
2 - Jun  7 14:07:11 desk-01 catalog-auth[7904]: sign-in failed for card 18588 from 10.42.146.91
3 - Jun  7 14:07:23 desk-01 catalog-auth[7904]: sign-in failed for card 13295 from 10.42.5.90
4 - Jun  7 14:08:02 desk-01 catalog-auth[7904]: sign-in failed for card 13887 from 10.42.212.23
5 - Jun  7 14:08:51 desk-01 catalog-auth[7904]: sign-in failed for card 25150 from 10.42.212.23
6 - Jun  7 14:09:48 desk-01 catalog-auth[7904]: sign-in failed for card 13295 from 10.42.5.90
7 - Jun  7 14:10:21 desk-01 catalog-auth[7904]: sign-in failed for card 13295 from 10.42.5.90
8 - Jun  7 14:10:29 desk-01 catalog-auth[7904]: sign-in accepted for card 91769 from 10.42.6.208
9 - Jun  7 14:10:30 desk-01 catalog-auth[7904]: sign-in failed for card 18588 from 10.42.6.208
10 - Jun  7 14:11:43 desk-01 catalog-auth[7904]: sign-in failed for card 21679 from 10.42.146.91
11 - Jun  7 14:11:59 desk-01 catalog-auth[7904]: sign-in failed for card 13887 from 10.42.146.91
12 - Jun  7 14:12:32 desk-01 catalog-auth[7904]: sign-in failed for card 13295 from 10.42.5.90
13 - Jun  7 14:13:03 desk-01 catalog-auth[7904]: sign-in accepted for card 13887 from 10.42.212.23
14 - Jun  7 14:14:23 desk-01 catalog-auth[7904]: sign-in accepted for card 18588 from 10.42.146.91
15 - Jun  7 14:14:33 desk-01 catalog-auth[7904]: sign-in failed for card 13295 from 10.42.5.90
16 - Jun  7 14:15:05 desk-01 catalog-auth[7904]: sign-in failed for card 49530 from 10.42.212.23
17 - Jun  7 14:15:17 desk-01 catalog-auth[7904]: sign-in failed for card 21679 from 10.42.6.208
18 - Jun  7 14:16:30 desk-01 catalog-auth[7904]: sign-in failed for card 91769 from 10.42.212.23
19 - Jun  7 14:16:44 desk-01 catalog-auth[7904]: sign-in failed for card 25150 from 10.42.146.91
20 - Jun  7 14:22:43 desk-01 catalog-auth[7904]: sign-in failed for card 49530 from 10.42.146.91
```

- **A.** `10.42.5.90`: 5 failed sign-ins, credential stuffing
- **B.** `10.42.146.91`: 6 failed sign-ins, online guessing against one account
- **C.** `10.42.5.90`: 5 failed sign-ins, online guessing against one account
- **D.** `10.42.5.90`: 5 failed sign-ins, password spraying

## Problem 11

Which source has the most failed sign-ins from 17:05:00 to 17:14:59 inclusive, how many, and which pattern do they show?

```text
1 - Jan  9 16:56:36 desk-01 catalog-auth[3744]: sign-in failed for card 23578 from 10.42.234.29
2 - Jan  9 16:59:23 desk-01 catalog-auth[3744]: sign-in failed for card 23578 from 10.42.234.29
3 - Jan  9 17:05:30 desk-01 catalog-auth[3744]: sign-in failed for card 26564 from 10.42.192.155
4 - Jan  9 17:06:01 desk-01 catalog-auth[3744]: sign-in accepted for card 26564 from 10.42.192.155
5 - Jan  9 17:06:46 desk-01 catalog-auth[3744]: sign-in failed for card 26564 from 10.42.192.155
6 - Jan  9 17:09:46 desk-01 catalog-auth[3744]: sign-in failed for card 26564 from 10.42.192.155
7 - Jan  9 17:09:51 desk-01 catalog-auth[3744]: sign-in accepted for card 94720 from 10.42.12.123
8 - Jan  9 17:11:33 desk-01 catalog-auth[3744]: sign-in accepted for card 23578 from 10.42.23.26
9 - Jan  9 17:12:15 desk-01 catalog-auth[3744]: sign-in accepted for card 94720 from 10.42.23.26
10 - Jan  9 17:12:30 desk-01 catalog-auth[3744]: sign-in failed for card 26564 from 10.42.192.155
11 - Jan  9 17:13:04 desk-01 catalog-auth[3744]: sign-in failed for card 56697 from 10.42.234.29
12 - Jan  9 17:14:00 desk-01 catalog-auth[3744]: sign-in failed for card 82866 from 10.42.234.29 (preset PIN)
13 - Jan  9 17:14:26 desk-01 catalog-auth[3744]: sign-in failed for card 71442 from 10.42.234.29
```

- **A.** `10.42.192.155`: 5 failed sign-ins, online guessing against one account
- **B.** `10.42.192.155`: 4 failed sign-ins, credential stuffing
- **C.** `10.42.192.155`: 4 failed sign-ins, password spraying
- **D.** `10.42.192.155`: 4 failed sign-ins, online guessing against one account

## Problem 12

Which source has the most failed sign-ins from 18:34:00 to 18:43:59 inclusive, how many, and which pattern do they show?

```text
1 - Feb 27 18:36:34 desk-01 catalog-auth[1693]: sign-in accepted for card 21913 from 10.42.179.140
2 - Feb 27 18:42:36 desk-01 catalog-auth[1693]: sign-in failed for card 21683 from 10.42.174.58 (preset PIN)
3 - Feb 27 18:42:46 desk-01 catalog-auth[1693]: sign-in failed for card 99040 from 10.42.174.58 (preset PIN)
4 - Feb 27 18:42:56 desk-01 catalog-auth[1693]: sign-in failed for card 18063 from 10.42.174.58 (preset PIN)
5 - Feb 27 18:43:03 desk-01 catalog-auth[1693]: sign-in failed for card 99040 from 10.42.174.58 (preset PIN)
6 - Feb 27 18:43:26 desk-01 catalog-auth[1693]: sign-in failed for card 21913 from 10.42.179.140 (preset PIN)
7 - Feb 27 18:48:34 desk-01 catalog-auth[1693]: sign-in failed for card 14100 from 10.42.174.58
8 - Feb 27 18:51:19 desk-01 catalog-auth[1693]: sign-in failed for card 14100 from 10.42.174.58
```

- **A.** `10.42.174.58`: 6 failed sign-ins, credential stuffing
- **B.** `10.42.174.58`: 4 failed sign-ins, password spraying
- **C.** `10.42.174.58`: 4 failed sign-ins, online guessing against one account
- **D.** `10.42.174.58`: 4 failed sign-ins, credential stuffing
