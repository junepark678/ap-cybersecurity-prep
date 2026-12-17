# Count failed sign-ins and name the pattern: set 01

Kind `failed-logins`, seed 1, 12 problems. Framework: LO-4.4.D, EK-4.4.D.1, EK-4.4.D.3, EK-4.4.D.4.

The problems are those of `apcy drills generate --kind failed-logins --seed 1 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-01-answers.md).

Each problem prints rows from the library catalog's sign-in service; patrons sign in with a five-digit card number. Count only `sign-in failed` rows, only inside the stated window, grouped by the address after `from`. Then name the pattern the busiest source shows: repeated failures for one card are online guessing against one account; failures for many different cards within seconds are password spraying; a burst the service flags `(preset PIN)` (the starting PIN printed on new cards, a default credential) is credential stuffing.

## Problem 1

Which source has the most failed sign-ins from 17:06:00 to 17:15:59 inclusive, how many, and which pattern do they show?

```text
1 - Jun 20 16:54:46 desk-01 catalog-auth[7236]: sign-in failed for card 74408 from 10.42.29.108
2 - Jun 20 17:04:18 desk-01 catalog-auth[7236]: sign-in failed for card 74408 from 10.42.29.108
3 - Jun 20 17:06:35 desk-01 catalog-auth[7236]: sign-in failed for card 22474 from 10.42.29.108
4 - Jun 20 17:07:06 desk-01 catalog-auth[7236]: sign-in failed for card 35450 from 10.42.21.111
5 - Jun 20 17:07:18 desk-01 catalog-auth[7236]: sign-in failed for card 63295 from 10.42.234.33
6 - Jun 20 17:07:33 desk-01 catalog-auth[7236]: sign-in failed for card 22474 from 10.42.29.108
7 - Jun 20 17:08:11 desk-01 catalog-auth[7236]: sign-in failed for card 71459 from 10.42.21.111 (preset PIN)
8 - Jun 20 17:09:15 desk-01 catalog-auth[7236]: sign-in accepted for card 33566 from 10.42.234.33
9 - Jun 20 17:09:40 desk-01 catalog-auth[7236]: sign-in failed for card 22474 from 10.42.29.108
10 - Jun 20 17:10:25 desk-01 catalog-auth[7236]: sign-in failed for card 43662 from 10.42.21.111
11 - Jun 20 17:12:31 desk-01 catalog-auth[7236]: sign-in failed for card 22474 from 10.42.29.108
12 - Jun 20 17:13:18 desk-01 catalog-auth[7236]: sign-in failed for card 22474 from 10.42.29.108
13 - Jun 20 17:14:23 desk-01 catalog-auth[7236]: sign-in failed for card 32479 from 10.42.234.33
14 - Jun 20 17:15:02 desk-01 catalog-auth[7236]: sign-in failed for card 22474 from 10.42.29.108
15 - Jun 20 17:15:39 desk-01 catalog-auth[7236]: sign-in failed for card 71459 from 10.42.21.111
16 - Jun 20 17:23:37 desk-01 catalog-auth[7236]: sign-in failed for card 74408 from 10.42.29.108
```

- **A.** `10.42.29.108`: 9 failed sign-ins, online guessing against one account
- **B.** `10.42.29.108`: 6 failed sign-ins, password spraying
- **C.** `10.42.29.108`: 6 failed sign-ins, credential stuffing
- **D.** `10.42.29.108`: 6 failed sign-ins, online guessing against one account

## Problem 2

Which source has the most failed sign-ins from 18:26:00 to 18:30:59 inclusive, how many, and which pattern do they show?

```text
1 - Nov  9 18:15:17 desk-01 catalog-auth[8831]: sign-in failed for card 25857 from 10.42.173.129
2 - Nov  9 18:15:45 desk-01 catalog-auth[8831]: sign-in failed for card 25857 from 10.42.173.129
3 - Nov  9 18:16:02 desk-01 catalog-auth[8831]: sign-in failed for card 25857 from 10.42.173.129
4 - Nov  9 18:26:32 desk-01 catalog-auth[8831]: sign-in accepted for card 84737 from 10.42.254.219
5 - Nov  9 18:27:07 desk-01 catalog-auth[8831]: sign-in failed for card 65380 from 10.42.71.138
6 - Nov  9 18:27:28 desk-01 catalog-auth[8831]: sign-in failed for card 84737 from 10.42.254.219
7 - Nov  9 18:27:30 desk-01 catalog-auth[8831]: sign-in accepted for card 66064 from 10.42.173.129
8 - Nov  9 18:27:40 desk-01 catalog-auth[8831]: sign-in failed for card 84737 from 10.42.254.219
9 - Nov  9 18:28:01 desk-01 catalog-auth[8831]: sign-in failed for card 84737 from 10.42.254.219
10 - Nov  9 18:28:03 desk-01 catalog-auth[8831]: sign-in accepted for card 20516 from 10.42.100.187
11 - Nov  9 18:29:29 desk-01 catalog-auth[8831]: sign-in failed for card 20516 from 10.42.100.187 (preset PIN)
12 - Nov  9 18:29:52 desk-01 catalog-auth[8831]: sign-in accepted for card 17129 from 10.42.100.187
13 - Nov  9 18:30:17 desk-01 catalog-auth[8831]: sign-in failed for card 84737 from 10.42.254.219
14 - Nov  9 18:35:51 desk-01 catalog-auth[8831]: sign-in failed for card 25857 from 10.42.173.129
15 - Nov  9 18:42:30 desk-01 catalog-auth[8831]: sign-in failed for card 25857 from 10.42.173.129
```

- **A.** `10.42.254.219`: 4 failed sign-ins, password spraying
- **B.** `10.42.254.219`: 4 failed sign-ins, online guessing against one account
- **C.** `10.42.254.219`: 5 failed sign-ins, online guessing against one account
- **D.** `10.42.254.219`: 4 failed sign-ins, credential stuffing

## Problem 3

Which source has the most failed sign-ins from 19:21:00 to 19:25:59 inclusive, how many, and which pattern do they show?

```text
1 - Oct 23 19:19:57 desk-01 catalog-auth[7401]: sign-in failed for card 86265 from 10.42.233.182
2 - Oct 23 19:21:19 desk-01 catalog-auth[7401]: sign-in failed for card 57952 from 10.42.20.46
3 - Oct 23 19:21:50 desk-01 catalog-auth[7401]: sign-in failed for card 23897 from 10.42.233.182 (preset PIN)
4 - Oct 23 19:21:51 desk-01 catalog-auth[7401]: sign-in failed for card 32383 from 10.42.233.182 (preset PIN)
5 - Oct 23 19:21:55 desk-01 catalog-auth[7401]: sign-in failed for card 86265 from 10.42.233.182 (preset PIN)
6 - Oct 23 19:21:58 desk-01 catalog-auth[7401]: sign-in failed for card 62598 from 10.42.233.182 (preset PIN)
7 - Oct 23 19:22:07 desk-01 catalog-auth[7401]: sign-in failed for card 57952 from 10.42.233.182 (preset PIN)
8 - Oct 23 19:22:08 desk-01 catalog-auth[7401]: sign-in failed for card 62598 from 10.42.233.182 (preset PIN)
9 - Oct 23 19:22:13 desk-01 catalog-auth[7401]: sign-in failed for card 62906 from 10.42.69.198
10 - Oct 23 19:22:25 desk-01 catalog-auth[7401]: sign-in failed for card 32383 from 10.42.69.198
11 - Oct 23 19:23:20 desk-01 catalog-auth[7401]: sign-in failed for card 32383 from 10.42.173.100
12 - Oct 23 19:23:24 desk-01 catalog-auth[7401]: sign-in accepted for card 25666 from 10.42.69.198
13 - Oct 23 19:23:40 desk-01 catalog-auth[7401]: sign-in accepted for card 82034 from 10.42.20.46
14 - Oct 23 19:23:56 desk-01 catalog-auth[7401]: sign-in failed for card 86265 from 10.42.69.198
15 - Oct 23 19:24:13 desk-01 catalog-auth[7401]: sign-in failed for card 62906 from 10.42.20.46
16 - Oct 23 19:24:35 desk-01 catalog-auth[7401]: sign-in failed for card 82034 from 10.42.20.46
17 - Oct 23 19:24:42 desk-01 catalog-auth[7401]: sign-in failed for card 32383 from 10.42.173.100
18 - Oct 23 19:25:26 desk-01 catalog-auth[7401]: sign-in failed for card 62598 from 10.42.20.46
19 - Oct 23 19:25:29 desk-01 catalog-auth[7401]: sign-in failed for card 44322 from 10.42.173.100 (preset PIN)
20 - Oct 23 19:25:40 desk-01 catalog-auth[7401]: sign-in failed for card 36192 from 10.42.69.198
21 - Oct 23 19:36:34 desk-01 catalog-auth[7401]: sign-in failed for card 86265 from 10.42.233.182
```

- **A.** `10.42.233.182`: 8 failed sign-ins, credential stuffing
- **B.** `10.42.233.182`: 6 failed sign-ins, credential stuffing
- **C.** `10.42.233.182`: 6 failed sign-ins, online guessing against one account
- **D.** `10.42.233.182`: 6 failed sign-ins, password spraying

## Problem 4

Which source has the most failed sign-ins from 13:22:00 to 13:26:59 inclusive, how many, and which pattern do they show?

```text
1 - Nov 28 13:14:28 desk-01 catalog-auth[6638]: sign-in failed for card 74039 from 10.42.41.18
2 - Nov 28 13:19:57 desk-01 catalog-auth[6638]: sign-in failed for card 74039 from 10.42.41.18
3 - Nov 28 13:22:48 desk-01 catalog-auth[6638]: sign-in failed for card 80296 from 10.42.138.123
4 - Nov 28 13:23:25 desk-01 catalog-auth[6638]: sign-in failed for card 92929 from 10.42.242.136
5 - Nov 28 13:23:54 desk-01 catalog-auth[6638]: sign-in accepted for card 80296 from 10.42.242.136
6 - Nov 28 13:24:50 desk-01 catalog-auth[6638]: sign-in failed for card 92929 from 10.42.242.136
7 - Nov 28 13:25:11 desk-01 catalog-auth[6638]: sign-in accepted for card 23690 from 10.42.113.69
8 - Nov 28 13:25:45 desk-01 catalog-auth[6638]: sign-in failed for card 92929 from 10.42.242.136
9 - Nov 28 13:26:07 desk-01 catalog-auth[6638]: sign-in failed for card 92929 from 10.42.242.136
10 - Nov 28 13:26:52 desk-01 catalog-auth[6638]: sign-in accepted for card 62598 from 10.42.41.18
11 - Nov 28 13:26:53 desk-01 catalog-auth[6638]: sign-in accepted for card 92929 from 10.42.242.136
12 - Nov 28 13:31:35 desk-01 catalog-auth[6638]: sign-in failed for card 74039 from 10.42.41.18
13 - Nov 28 13:33:40 desk-01 catalog-auth[6638]: sign-in failed for card 74039 from 10.42.41.18
```

- **A.** `10.42.242.136`: 4 failed sign-ins, credential stuffing
- **B.** `10.42.242.136`: 4 failed sign-ins, online guessing against one account
- **C.** `10.42.242.136`: 6 failed sign-ins, online guessing against one account
- **D.** `10.42.242.136`: 4 failed sign-ins, password spraying

## Problem 5

Which source has the most failed sign-ins from 16:24:00 to 16:28:59 inclusive, how many, and which pattern do they show?

```text
1 - Dec  2 16:15:52 desk-01 catalog-auth[8243]: sign-in failed for card 88725 from 10.42.15.83
2 - Dec  2 16:17:20 desk-01 catalog-auth[8243]: sign-in failed for card 88725 from 10.42.15.83
3 - Dec  2 16:24:34 desk-01 catalog-auth[8243]: sign-in failed for card 62991 from 10.42.15.83
4 - Dec  2 16:25:25 desk-01 catalog-auth[8243]: sign-in failed for card 32610 from 10.42.193.168
5 - Dec  2 16:25:28 desk-01 catalog-auth[8243]: sign-in failed for card 62991 from 10.42.15.83
6 - Dec  2 16:25:31 desk-01 catalog-auth[8243]: sign-in failed for card 80077 from 10.42.193.168 (preset PIN)
7 - Dec  2 16:26:28 desk-01 catalog-auth[8243]: sign-in accepted for card 10485 from 10.42.255.238
8 - Dec  2 16:26:52 desk-01 catalog-auth[8243]: sign-in failed for card 62991 from 10.42.15.83
9 - Dec  2 16:27:48 desk-01 catalog-auth[8243]: sign-in failed for card 33948 from 10.42.193.168 (preset PIN)
10 - Dec  2 16:28:02 desk-01 catalog-auth[8243]: sign-in accepted for card 57592 from 10.42.15.83
11 - Dec  2 16:28:36 desk-01 catalog-auth[8243]: sign-in failed for card 62991 from 10.42.15.83
```

- **A.** `10.42.15.83`: 6 failed sign-ins, online guessing against one account
- **B.** `10.42.15.83`: 5 failed sign-ins, online guessing against one account
- **C.** `10.42.15.83`: 4 failed sign-ins, password spraying
- **D.** `10.42.15.83`: 4 failed sign-ins, online guessing against one account

## Problem 6

Which source has the most failed sign-ins from 13:49:00 to 13:58:59 inclusive, how many, and which pattern do they show?

```text
1 - Apr 10 13:41:43 desk-01 catalog-auth[7100]: sign-in failed for card 33904 from 10.42.104.24
2 - Apr 10 13:44:37 desk-01 catalog-auth[7100]: sign-in failed for card 33904 from 10.42.104.24
3 - Apr 10 13:45:41 desk-01 catalog-auth[7100]: sign-in failed for card 33904 from 10.42.104.24
4 - Apr 10 13:50:09 desk-01 catalog-auth[7100]: sign-in failed for card 59237 from 10.42.186.39
5 - Apr 10 13:50:13 desk-01 catalog-auth[7100]: sign-in failed for card 59237 from 10.42.186.39
6 - Apr 10 13:51:51 desk-01 catalog-auth[7100]: sign-in failed for card 59237 from 10.42.186.39
7 - Apr 10 13:52:18 desk-01 catalog-auth[7100]: sign-in failed for card 59237 from 10.42.186.39
8 - Apr 10 13:52:55 desk-01 catalog-auth[7100]: sign-in failed for card 10887 from 10.42.104.24
9 - Apr 10 13:54:35 desk-01 catalog-auth[7100]: sign-in accepted for card 89140 from 10.42.195.106
10 - Apr 10 13:55:01 desk-01 catalog-auth[7100]: sign-in failed for card 59237 from 10.42.104.24
11 - Apr 10 13:55:57 desk-01 catalog-auth[7100]: sign-in failed for card 29927 from 10.42.195.106
12 - Apr 10 13:56:55 desk-01 catalog-auth[7100]: sign-in failed for card 22693 from 10.42.195.106
13 - Apr 10 13:58:13 desk-01 catalog-auth[7100]: sign-in failed for card 89140 from 10.42.178.89
14 - Apr 10 13:58:48 desk-01 catalog-auth[7100]: sign-in failed for card 59237 from 10.42.195.106
15 - Apr 10 14:04:10 desk-01 catalog-auth[7100]: sign-in failed for card 33904 from 10.42.104.24
16 - Apr 10 14:05:56 desk-01 catalog-auth[7100]: sign-in failed for card 33904 from 10.42.104.24
```

- **A.** `10.42.186.39`: 4 failed sign-ins, online guessing against one account
- **B.** `10.42.104.24`: 7 failed sign-ins, online guessing against one account
- **C.** `10.42.186.39`: 4 failed sign-ins, password spraying
- **D.** `10.42.186.39`: 4 failed sign-ins, credential stuffing

## Problem 7

Which source has the most failed sign-ins from 12:33:00 to 12:42:59 inclusive, how many, and which pattern do they show?

```text
1 - Jan 10 12:21:02 desk-01 catalog-auth[3909]: sign-in failed for card 52533 from 10.42.225.191
2 - Jan 10 12:23:50 desk-01 catalog-auth[3909]: sign-in failed for card 52533 from 10.42.225.191
3 - Jan 10 12:24:21 desk-01 catalog-auth[3909]: sign-in failed for card 52533 from 10.42.225.191
4 - Jan 10 12:33:03 desk-01 catalog-auth[3909]: sign-in failed for card 28530 from 10.42.195.62
5 - Jan 10 12:33:28 desk-01 catalog-auth[3909]: sign-in failed for card 86458 from 10.42.123.186 (preset PIN)
6 - Jan 10 12:33:45 desk-01 catalog-auth[3909]: sign-in accepted for card 93349 from 10.42.225.191
7 - Jan 10 12:34:05 desk-01 catalog-auth[3909]: sign-in failed for card 28530 from 10.42.18.195
8 - Jan 10 12:34:13 desk-01 catalog-auth[3909]: sign-in failed for card 52533 from 10.42.195.62
9 - Jan 10 12:35:09 desk-01 catalog-auth[3909]: sign-in failed for card 88870 from 10.42.18.195
10 - Jan 10 12:35:24 desk-01 catalog-auth[3909]: sign-in failed for card 28002 from 10.42.123.186
11 - Jan 10 12:35:42 desk-01 catalog-auth[3909]: sign-in accepted for card 28530 from 10.42.225.191
12 - Jan 10 12:37:44 desk-01 catalog-auth[3909]: sign-in failed for card 88870 from 10.42.18.195
13 - Jan 10 12:38:44 desk-01 catalog-auth[3909]: sign-in failed for card 23860 from 10.42.195.62
14 - Jan 10 12:38:46 desk-01 catalog-auth[3909]: sign-in failed for card 93349 from 10.42.225.191
15 - Jan 10 12:38:52 desk-01 catalog-auth[3909]: sign-in failed for card 45491 from 10.42.225.191
16 - Jan 10 12:38:54 desk-01 catalog-auth[3909]: sign-in failed for card 28530 from 10.42.225.191
17 - Jan 10 12:38:56 desk-01 catalog-auth[3909]: sign-in failed for card 52533 from 10.42.225.191
18 - Jan 10 12:39:00 desk-01 catalog-auth[3909]: sign-in failed for card 28418 from 10.42.225.191
19 - Jan 10 12:39:06 desk-01 catalog-auth[3909]: sign-in failed for card 28002 from 10.42.225.191
20 - Jan 10 12:39:56 desk-01 catalog-auth[3909]: sign-in failed for card 25112 from 10.42.195.62
21 - Jan 10 12:40:22 desk-01 catalog-auth[3909]: sign-in failed for card 23860 from 10.42.18.195
22 - Jan 10 12:42:08 desk-01 catalog-auth[3909]: sign-in failed for card 93349 from 10.42.195.62 (preset PIN)
23 - Jan 10 12:47:42 desk-01 catalog-auth[3909]: sign-in failed for card 52533 from 10.42.225.191
24 - Jan 10 12:50:48 desk-01 catalog-auth[3909]: sign-in failed for card 52533 from 10.42.225.191
```

- **A.** `10.42.225.191`: 6 failed sign-ins, password spraying
- **B.** `10.42.225.191`: 11 failed sign-ins, password spraying
- **C.** `10.42.225.191`: 8 failed sign-ins, password spraying
- **D.** `10.42.225.191`: 6 failed sign-ins, online guessing against one account

## Problem 8

Which source has the most failed sign-ins from 18:11:00 to 18:20:59 inclusive, how many, and which pattern do they show?

```text
1 - Aug  7 18:02:20 desk-01 catalog-auth[4267]: sign-in failed for card 52583 from 10.42.248.7
2 - Aug  7 18:05:28 desk-01 catalog-auth[4267]: sign-in failed for card 52583 from 10.42.248.7
3 - Aug  7 18:11:51 desk-01 catalog-auth[4267]: sign-in failed for card 67873 from 10.42.160.8 (preset PIN)
4 - Aug  7 18:12:13 desk-01 catalog-auth[4267]: sign-in failed for card 69803 from 10.42.248.7
5 - Aug  7 18:12:18 desk-01 catalog-auth[4267]: sign-in failed for card 31360 from 10.42.160.8 (preset PIN)
6 - Aug  7 18:12:41 desk-01 catalog-auth[4267]: sign-in failed for card 52583 from 10.42.29.121 (preset PIN)
7 - Aug  7 18:12:48 desk-01 catalog-auth[4267]: sign-in failed for card 31360 from 10.42.29.121 (preset PIN)
8 - Aug  7 18:12:57 desk-01 catalog-auth[4267]: sign-in failed for card 95401 from 10.42.29.121 (preset PIN)
9 - Aug  7 18:12:58 desk-01 catalog-auth[4267]: sign-in failed for card 33809 from 10.42.29.121 (preset PIN)
10 - Aug  7 18:13:02 desk-01 catalog-auth[4267]: sign-in failed for card 38108 from 10.42.192.59
11 - Aug  7 18:13:03 desk-01 catalog-auth[4267]: sign-in failed for card 55664 from 10.42.29.121 (preset PIN)
12 - Aug  7 18:13:33 desk-01 catalog-auth[4267]: sign-in failed for card 67873 from 10.42.248.7
13 - Aug  7 18:14:41 desk-01 catalog-auth[4267]: sign-in failed for card 67873 from 10.42.192.59
14 - Aug  7 18:14:45 desk-01 catalog-auth[4267]: sign-in failed for card 38108 from 10.42.248.7
15 - Aug  7 18:15:07 desk-01 catalog-auth[4267]: sign-in accepted for card 31360 from 10.42.192.59
16 - Aug  7 18:18:10 desk-01 catalog-auth[4267]: sign-in failed for card 55664 from 10.42.160.8
17 - Aug  7 18:19:53 desk-01 catalog-auth[4267]: sign-in accepted for card 52583 from 10.42.248.7
18 - Aug  7 18:20:23 desk-01 catalog-auth[4267]: sign-in failed for card 55664 from 10.42.160.8
19 - Aug  7 18:20:47 desk-01 catalog-auth[4267]: sign-in failed for card 69803 from 10.42.192.59
20 - Aug  7 18:21:45 desk-01 catalog-auth[4267]: sign-in failed for card 52583 from 10.42.248.7
21 - Aug  7 18:30:49 desk-01 catalog-auth[4267]: sign-in failed for card 52583 from 10.42.248.7
22 - Aug  7 18:31:12 desk-01 catalog-auth[4267]: sign-in failed for card 52583 from 10.42.248.7
```

- **A.** `10.42.29.121`: 5 failed sign-ins, credential stuffing
- **B.** `10.42.248.7`: 8 failed sign-ins, credential stuffing
- **C.** `10.42.29.121`: 5 failed sign-ins, password spraying
- **D.** `10.42.29.121`: 5 failed sign-ins, online guessing against one account

## Problem 9

Which source has the most failed sign-ins from 18:17:00 to 18:26:59 inclusive, how many, and which pattern do they show?

```text
1 - Sep 11 18:12:49 desk-01 catalog-auth[1508]: sign-in failed for card 18396 from 10.42.192.72
2 - Sep 11 18:17:00 desk-01 catalog-auth[1508]: sign-in failed for card 70449 from 10.42.62.171
3 - Sep 11 18:17:43 desk-01 catalog-auth[1508]: sign-in failed for card 29817 from 10.42.62.171 (preset PIN)
4 - Sep 11 18:19:41 desk-01 catalog-auth[1508]: sign-in accepted for card 36057 from 10.42.179.197
5 - Sep 11 18:19:43 desk-01 catalog-auth[1508]: sign-in accepted for card 29817 from 10.42.133.39
6 - Sep 11 18:20:19 desk-01 catalog-auth[1508]: sign-in failed for card 18396 from 10.42.179.197
7 - Sep 11 18:21:14 desk-01 catalog-auth[1508]: sign-in failed for card 49812 from 10.42.192.72
8 - Sep 11 18:21:40 desk-01 catalog-auth[1508]: sign-in accepted for card 80164 from 10.42.62.171
9 - Sep 11 18:22:16 desk-01 catalog-auth[1508]: sign-in failed for card 44338 from 10.42.62.171
10 - Sep 11 18:25:20 desk-01 catalog-auth[1508]: sign-in failed for card 29817 from 10.42.133.39 (preset PIN)
11 - Sep 11 18:25:25 desk-01 catalog-auth[1508]: sign-in failed for card 36057 from 10.42.133.39 (preset PIN)
12 - Sep 11 18:25:26 desk-01 catalog-auth[1508]: sign-in failed for card 29817 from 10.42.133.39 (preset PIN)
13 - Sep 11 18:25:34 desk-01 catalog-auth[1508]: sign-in failed for card 89231 from 10.42.133.39 (preset PIN)
14 - Sep 11 18:25:40 desk-01 catalog-auth[1508]: sign-in failed for card 18396 from 10.42.133.39 (preset PIN)
15 - Sep 11 18:25:41 desk-01 catalog-auth[1508]: sign-in failed for card 11840 from 10.42.133.39 (preset PIN)
16 - Sep 11 18:25:53 desk-01 catalog-auth[1508]: sign-in failed for card 78382 from 10.42.179.197 (preset PIN)
17 - Sep 11 18:26:25 desk-01 catalog-auth[1508]: sign-in failed for card 29817 from 10.42.192.72
18 - Sep 11 18:28:03 desk-01 catalog-auth[1508]: sign-in failed for card 18396 from 10.42.192.72
19 - Sep 11 18:31:16 desk-01 catalog-auth[1508]: sign-in failed for card 18396 from 10.42.192.72
20 - Sep 11 18:32:35 desk-01 catalog-auth[1508]: sign-in failed for card 18396 from 10.42.192.72
```

- **A.** `10.42.133.39`: 7 failed sign-ins, credential stuffing
- **B.** `10.42.133.39`: 6 failed sign-ins, password spraying
- **C.** `10.42.133.39`: 6 failed sign-ins, online guessing against one account
- **D.** `10.42.133.39`: 6 failed sign-ins, credential stuffing

## Problem 10

Which source has the most failed sign-ins from 19:30:00 to 19:34:59 inclusive, how many, and which pattern do they show?

```text
1 - Jan 23 19:20:09 desk-01 catalog-auth[3952]: sign-in failed for card 59236 from 10.42.119.223
2 - Jan 23 19:22:14 desk-01 catalog-auth[3952]: sign-in failed for card 59236 from 10.42.119.223
3 - Jan 23 19:23:02 desk-01 catalog-auth[3952]: sign-in failed for card 59236 from 10.42.119.223
4 - Jan 23 19:30:01 desk-01 catalog-auth[3952]: sign-in accepted for card 11749 from 10.42.77.111
5 - Jan 23 19:30:21 desk-01 catalog-auth[3952]: sign-in failed for card 72656 from 10.42.77.111
6 - Jan 23 19:30:23 desk-01 catalog-auth[3952]: sign-in failed for card 68703 from 10.42.77.111
7 - Jan 23 19:30:28 desk-01 catalog-auth[3952]: sign-in failed for card 31066 from 10.42.77.111
8 - Jan 23 19:30:31 desk-01 catalog-auth[3952]: sign-in failed for card 43355 from 10.42.77.111
9 - Jan 23 19:30:39 desk-01 catalog-auth[3952]: sign-in failed for card 33397 from 10.42.77.111
10 - Jan 23 19:30:41 desk-01 catalog-auth[3952]: sign-in failed for card 59236 from 10.42.77.111
11 - Jan 23 19:30:48 desk-01 catalog-auth[3952]: sign-in failed for card 11749 from 10.42.77.111
12 - Jan 23 19:30:57 desk-01 catalog-auth[3952]: sign-in failed for card 31066 from 10.42.119.223
13 - Jan 23 19:31:06 desk-01 catalog-auth[3952]: sign-in failed for card 11749 from 10.42.212.225 (preset PIN)
14 - Jan 23 19:31:08 desk-01 catalog-auth[3952]: sign-in failed for card 22707 from 10.42.212.225
15 - Jan 23 19:31:35 desk-01 catalog-auth[3952]: sign-in failed for card 59236 from 10.42.212.225
16 - Jan 23 19:31:48 desk-01 catalog-auth[3952]: sign-in failed for card 82690 from 10.42.147.246
17 - Jan 23 19:32:19 desk-01 catalog-auth[3952]: sign-in failed for card 72656 from 10.42.212.225
18 - Jan 23 19:32:47 desk-01 catalog-auth[3952]: sign-in failed for card 22707 from 10.42.119.223
19 - Jan 23 19:33:10 desk-01 catalog-auth[3952]: sign-in failed for card 59236 from 10.42.119.223
20 - Jan 23 19:33:20 desk-01 catalog-auth[3952]: sign-in failed for card 63689 from 10.42.212.225
21 - Jan 23 19:33:59 desk-01 catalog-auth[3952]: sign-in failed for card 22707 from 10.42.119.223
22 - Jan 23 19:34:12 desk-01 catalog-auth[3952]: sign-in failed for card 22707 from 10.42.212.225
23 - Jan 23 19:34:41 desk-01 catalog-auth[3952]: sign-in accepted for card 31066 from 10.42.77.111
24 - Jan 23 19:37:07 desk-01 catalog-auth[3952]: sign-in failed for card 59236 from 10.42.119.223
```

- **A.** `10.42.77.111`: 7 failed sign-ins, online guessing against one account
- **B.** `10.42.77.111`: 7 failed sign-ins, password spraying
- **C.** `10.42.77.111`: 7 failed sign-ins, credential stuffing
- **D.** `10.42.77.111`: 9 failed sign-ins, password spraying

## Problem 11

Which source has the most failed sign-ins from 11:08:00 to 11:12:59 inclusive, how many, and which pattern do they show?

```text
1 - Jan  4 10:57:00 desk-01 catalog-auth[6782]: sign-in failed for card 84867 from 10.42.239.233
2 - Jan  4 10:57:33 desk-01 catalog-auth[6782]: sign-in failed for card 84867 from 10.42.239.233
3 - Jan  4 10:58:57 desk-01 catalog-auth[6782]: sign-in failed for card 84867 from 10.42.239.233
4 - Jan  4 11:01:56 desk-01 catalog-auth[6782]: sign-in failed for card 84867 from 10.42.239.233
5 - Jan  4 11:08:15 desk-01 catalog-auth[6782]: sign-in failed for card 73999 from 10.42.239.233
6 - Jan  4 11:08:54 desk-01 catalog-auth[6782]: sign-in failed for card 89307 from 10.42.190.10
7 - Jan  4 11:08:58 desk-01 catalog-auth[6782]: sign-in failed for card 88481 from 10.42.143.195
8 - Jan  4 11:09:06 desk-01 catalog-auth[6782]: sign-in failed for card 39248 from 10.42.190.10
9 - Jan  4 11:09:42 desk-01 catalog-auth[6782]: sign-in failed for card 88481 from 10.42.143.195
10 - Jan  4 11:10:16 desk-01 catalog-auth[6782]: sign-in failed for card 88481 from 10.42.143.195
11 - Jan  4 11:10:17 desk-01 catalog-auth[6782]: sign-in failed for card 88481 from 10.42.143.195
12 - Jan  4 11:10:20 desk-01 catalog-auth[6782]: sign-in failed for card 39248 from 10.42.190.10
13 - Jan  4 11:11:16 desk-01 catalog-auth[6782]: sign-in failed for card 15526 from 10.42.190.10
14 - Jan  4 11:11:24 desk-01 catalog-auth[6782]: sign-in failed for card 88481 from 10.42.143.195
15 - Jan  4 11:11:47 desk-01 catalog-auth[6782]: sign-in failed for card 87385 from 10.42.190.10
16 - Jan  4 11:12:11 desk-01 catalog-auth[6782]: sign-in accepted for card 98100 from 10.42.143.195
17 - Jan  4 11:12:28 desk-01 catalog-auth[6782]: sign-in failed for card 88481 from 10.42.143.195
18 - Jan  4 11:13:16 desk-01 catalog-auth[6782]: sign-in failed for card 84867 from 10.42.239.233
19 - Jan  4 11:24:00 desk-01 catalog-auth[6782]: sign-in failed for card 84867 from 10.42.239.233
```

- **A.** `10.42.143.195`: 6 failed sign-ins, online guessing against one account
- **B.** `10.42.143.195`: 6 failed sign-ins, credential stuffing
- **C.** `10.42.143.195`: 7 failed sign-ins, online guessing against one account
- **D.** `10.42.143.195`: 6 failed sign-ins, password spraying

## Problem 12

Which source has the most failed sign-ins from 12:25:00 to 12:29:59 inclusive, how many, and which pattern do they show?

```text
1 - Mar 27 12:19:31 desk-01 catalog-auth[351]: sign-in failed for card 15703 from 10.42.231.232
2 - Mar 27 12:21:11 desk-01 catalog-auth[351]: sign-in failed for card 15703 from 10.42.231.232
3 - Mar 27 12:21:46 desk-01 catalog-auth[351]: sign-in failed for card 15703 from 10.42.231.232
4 - Mar 27 12:25:18 desk-01 catalog-auth[351]: sign-in failed for card 48442 from 10.42.231.232
5 - Mar 27 12:25:34 desk-01 catalog-auth[351]: sign-in failed for card 83745 from 10.42.41.109
6 - Mar 27 12:25:39 desk-01 catalog-auth[351]: sign-in failed for card 83745 from 10.42.41.109
7 - Mar 27 12:26:08 desk-01 catalog-auth[351]: sign-in failed for card 83745 from 10.42.41.109
8 - Mar 27 12:26:18 desk-01 catalog-auth[351]: sign-in failed for card 83745 from 10.42.41.109
9 - Mar 27 12:26:51 desk-01 catalog-auth[351]: sign-in failed for card 83745 from 10.42.41.109
10 - Mar 27 12:27:02 desk-01 catalog-auth[351]: sign-in failed for card 96014 from 10.42.166.206
11 - Mar 27 12:27:20 desk-01 catalog-auth[351]: sign-in accepted for card 88007 from 10.42.72.154
12 - Mar 27 12:28:01 desk-01 catalog-auth[351]: sign-in failed for card 48940 from 10.42.231.232
13 - Mar 27 12:28:08 desk-01 catalog-auth[351]: sign-in failed for card 83745 from 10.42.166.206
14 - Mar 27 12:29:07 desk-01 catalog-auth[351]: sign-in failed for card 15703 from 10.42.166.206
15 - Mar 27 12:41:58 desk-01 catalog-auth[351]: sign-in failed for card 15703 from 10.42.231.232
```

- **A.** `10.42.41.109`: 5 failed sign-ins, password spraying
- **B.** `10.42.41.109`: 5 failed sign-ins, credential stuffing
- **C.** `10.42.231.232`: 6 failed sign-ins, online guessing against one account
- **D.** `10.42.41.109`: 5 failed sign-ins, online guessing against one account
