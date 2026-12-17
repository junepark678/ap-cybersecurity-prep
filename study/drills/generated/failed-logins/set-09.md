# Count failed sign-ins and name the pattern: set 09

Kind `failed-logins`, seed 9, 12 problems. Framework: LO-4.4.D, EK-4.4.D.1, EK-4.4.D.3, EK-4.4.D.4.

The problems are those of `apcy drills generate --kind failed-logins --seed 9 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-09-answers.md).

Each problem prints rows from the library catalog's sign-in service; patrons sign in with a five-digit card number. Count only `sign-in failed` rows, only inside the stated window, grouped by the address after `from`. Then name the pattern the busiest source shows: repeated failures for one card are online guessing against one account; failures for many different cards within seconds are password spraying; a burst the service flags `(preset PIN)` (the starting PIN printed on new cards, a default credential) is credential stuffing.

## Problem 1

Which source has the most failed sign-ins from 11:23:00 to 11:32:59 inclusive, how many, and which pattern do they show?

```text
1 - Nov 23 11:18:39 desk-01 catalog-auth[3579]: sign-in failed for card 35003 from 10.42.91.53
2 - Nov 23 11:23:07 desk-01 catalog-auth[3579]: sign-in failed for card 34652 from 10.42.91.53
3 - Nov 23 11:23:12 desk-01 catalog-auth[3579]: sign-in failed for card 41152 from 10.42.91.53
4 - Nov 23 11:23:15 desk-01 catalog-auth[3579]: sign-in failed for card 65291 from 10.42.91.53
5 - Nov 23 11:23:39 desk-01 catalog-auth[3579]: sign-in failed for card 34652 from 10.42.63.231
6 - Nov 23 11:23:51 desk-01 catalog-auth[3579]: sign-in failed for card 28287 from 10.42.63.231
7 - Nov 23 11:23:52 desk-01 catalog-auth[3579]: sign-in failed for card 23349 from 10.42.91.53 (preset PIN)
8 - Nov 23 11:24:06 desk-01 catalog-auth[3579]: sign-in failed for card 82898 from 10.42.98.71
9 - Nov 23 11:25:01 desk-01 catalog-auth[3579]: sign-in failed for card 65291 from 10.42.63.231
10 - Nov 23 11:25:57 desk-01 catalog-auth[3579]: sign-in failed for card 82898 from 10.42.98.71
11 - Nov 23 11:26:30 desk-01 catalog-auth[3579]: sign-in failed for card 82898 from 10.42.98.71
12 - Nov 23 11:26:56 desk-01 catalog-auth[3579]: sign-in failed for card 35003 from 10.42.63.231 (preset PIN)
13 - Nov 23 11:28:27 desk-01 catalog-auth[3579]: sign-in failed for card 96556 from 10.42.63.231
14 - Nov 23 11:28:31 desk-01 catalog-auth[3579]: sign-in failed for card 82898 from 10.42.98.71
15 - Nov 23 11:29:03 desk-01 catalog-auth[3579]: sign-in failed for card 82898 from 10.42.98.71
16 - Nov 23 11:29:36 desk-01 catalog-auth[3579]: sign-in accepted for card 28287 from 10.42.98.71
17 - Nov 23 11:31:14 desk-01 catalog-auth[3579]: sign-in failed for card 82898 from 10.42.98.71
18 - Nov 23 11:31:23 desk-01 catalog-auth[3579]: sign-in accepted for card 68763 from 10.42.63.231
19 - Nov 23 11:35:37 desk-01 catalog-auth[3579]: sign-in failed for card 35003 from 10.42.91.53
20 - Nov 23 11:37:05 desk-01 catalog-auth[3579]: sign-in failed for card 35003 from 10.42.91.53
21 - Nov 23 11:40:52 desk-01 catalog-auth[3579]: sign-in failed for card 35003 from 10.42.91.53
```

- **A.** `10.42.98.71`: 6 failed sign-ins, credential stuffing
- **B.** `10.42.98.71`: 6 failed sign-ins, online guessing against one account
- **C.** `10.42.98.71`: 7 failed sign-ins, online guessing against one account
- **D.** `10.42.98.71`: 6 failed sign-ins, password spraying

## Problem 2

Which source has the most failed sign-ins from 17:03:00 to 17:07:59 inclusive, how many, and which pattern do they show?

```text
1 - Aug 11 16:59:38 desk-01 catalog-auth[4471]: sign-in failed for card 99472 from 10.42.56.115
2 - Aug 11 17:03:16 desk-01 catalog-auth[4471]: sign-in failed for card 45537 from 10.42.82.216
3 - Aug 11 17:04:31 desk-01 catalog-auth[4471]: sign-in failed for card 43724 from 10.42.56.115
4 - Aug 11 17:04:39 desk-01 catalog-auth[4471]: sign-in failed for card 46169 from 10.42.82.216
5 - Aug 11 17:04:46 desk-01 catalog-auth[4471]: sign-in failed for card 72178 from 10.42.82.216
6 - Aug 11 17:05:26 desk-01 catalog-auth[4471]: sign-in failed for card 72178 from 10.42.197.111
7 - Aug 11 17:05:28 desk-01 catalog-auth[4471]: sign-in accepted for card 43724 from 10.42.197.111
8 - Aug 11 17:05:45 desk-01 catalog-auth[4471]: sign-in accepted for card 35368 from 10.42.105.27
9 - Aug 11 17:06:10 desk-01 catalog-auth[4471]: sign-in failed for card 72178 from 10.42.82.216
10 - Aug 11 17:06:26 desk-01 catalog-auth[4471]: sign-in accepted for card 43724 from 10.42.105.27
11 - Aug 11 17:06:34 desk-01 catalog-auth[4471]: sign-in failed for card 99472 from 10.42.105.27
12 - Aug 11 17:06:35 desk-01 catalog-auth[4471]: sign-in failed for card 35368 from 10.42.105.27
13 - Aug 11 17:06:36 desk-01 catalog-auth[4471]: sign-in failed for card 45537 from 10.42.105.27
14 - Aug 11 17:06:39 desk-01 catalog-auth[4471]: sign-in failed for card 43724 from 10.42.105.27
15 - Aug 11 17:06:43 desk-01 catalog-auth[4471]: sign-in failed for card 72178 from 10.42.197.111
16 - Aug 11 17:06:48 desk-01 catalog-auth[4471]: sign-in failed for card 89638 from 10.42.105.27
17 - Aug 11 17:07:07 desk-01 catalog-auth[4471]: sign-in failed for card 46169 from 10.42.197.111
18 - Aug 11 17:07:12 desk-01 catalog-auth[4471]: sign-in failed for card 72178 from 10.42.197.111
19 - Aug 11 17:08:52 desk-01 catalog-auth[4471]: sign-in failed for card 99472 from 10.42.56.115
20 - Aug 11 17:13:22 desk-01 catalog-auth[4471]: sign-in failed for card 99472 from 10.42.56.115
21 - Aug 11 17:19:51 desk-01 catalog-auth[4471]: sign-in failed for card 99472 from 10.42.56.115
```

- **A.** `10.42.105.27`: 7 failed sign-ins, password spraying
- **B.** `10.42.105.27`: 5 failed sign-ins, password spraying
- **C.** `10.42.105.27`: 5 failed sign-ins, online guessing against one account
- **D.** `10.42.105.27`: 5 failed sign-ins, credential stuffing

## Problem 3

Which source has the most failed sign-ins from 16:04:00 to 16:13:59 inclusive, how many, and which pattern do they show?

```text
1 - Aug 18 15:53:16 desk-01 catalog-auth[1421]: sign-in failed for card 93950 from 10.42.127.53
2 - Aug 18 15:57:01 desk-01 catalog-auth[1421]: sign-in failed for card 93950 from 10.42.127.53
3 - Aug 18 16:01:07 desk-01 catalog-auth[1421]: sign-in failed for card 93950 from 10.42.127.53
4 - Aug 18 16:03:36 desk-01 catalog-auth[1421]: sign-in failed for card 93950 from 10.42.127.53
5 - Aug 18 16:06:36 desk-01 catalog-auth[1421]: sign-in accepted for card 43816 from 10.42.134.14
6 - Aug 18 16:07:50 desk-01 catalog-auth[1421]: sign-in failed for card 96182 from 10.42.97.209 (preset PIN)
7 - Aug 18 16:07:51 desk-01 catalog-auth[1421]: sign-in failed for card 20247 from 10.42.141.242 (preset PIN)
8 - Aug 18 16:07:52 desk-01 catalog-auth[1421]: sign-in failed for card 75981 from 10.42.97.209 (preset PIN)
9 - Aug 18 16:07:55 desk-01 catalog-auth[1421]: sign-in failed for card 93950 from 10.42.97.209 (preset PIN)
10 - Aug 18 16:07:56 desk-01 catalog-auth[1421]: sign-in failed for card 15100 from 10.42.97.209 (preset PIN)
11 - Aug 18 16:08:04 desk-01 catalog-auth[1421]: sign-in failed for card 78982 from 10.42.97.209 (preset PIN)
12 - Aug 18 16:08:06 desk-01 catalog-auth[1421]: sign-in failed for card 86318 from 10.42.97.209 (preset PIN)
13 - Aug 18 16:08:10 desk-01 catalog-auth[1421]: sign-in failed for card 78982 from 10.42.97.209 (preset PIN)
14 - Aug 18 16:08:18 desk-01 catalog-auth[1421]: sign-in accepted for card 20247 from 10.42.97.209
15 - Aug 18 16:11:22 desk-01 catalog-auth[1421]: sign-in accepted for card 58482 from 10.42.141.242
16 - Aug 18 16:11:25 desk-01 catalog-auth[1421]: sign-in failed for card 78982 from 10.42.141.242
17 - Aug 18 16:11:46 desk-01 catalog-auth[1421]: sign-in failed for card 96182 from 10.42.141.242
18 - Aug 18 16:12:33 desk-01 catalog-auth[1421]: sign-in failed for card 82128 from 10.42.141.242
19 - Aug 18 16:17:43 desk-01 catalog-auth[1421]: sign-in failed for card 93950 from 10.42.127.53
20 - Aug 18 16:23:54 desk-01 catalog-auth[1421]: sign-in failed for card 93950 from 10.42.127.53
21 - Aug 18 16:24:50 desk-01 catalog-auth[1421]: sign-in failed for card 93950 from 10.42.127.53
```

- **A.** `10.42.97.209`: 8 failed sign-ins, credential stuffing
- **B.** `10.42.97.209`: 7 failed sign-ins, online guessing against one account
- **C.** `10.42.97.209`: 7 failed sign-ins, password spraying
- **D.** `10.42.97.209`: 7 failed sign-ins, credential stuffing

## Problem 4

Which source has the most failed sign-ins from 08:47:00 to 08:56:59 inclusive, how many, and which pattern do they show?

```text
1 - May 17 08:36:02 desk-01 catalog-auth[4637]: sign-in failed for card 23371 from 10.42.176.226
2 - May 17 08:36:33 desk-01 catalog-auth[4637]: sign-in failed for card 23371 from 10.42.176.226
3 - May 17 08:40:11 desk-01 catalog-auth[4637]: sign-in failed for card 23371 from 10.42.176.226
4 - May 17 08:47:04 desk-01 catalog-auth[4637]: sign-in failed for card 21934 from 10.42.59.221
5 - May 17 08:48:18 desk-01 catalog-auth[4637]: sign-in accepted for card 95056 from 10.42.148.10
6 - May 17 08:48:27 desk-01 catalog-auth[4637]: sign-in failed for card 94798 from 10.42.148.10
7 - May 17 08:48:46 desk-01 catalog-auth[4637]: sign-in failed for card 13466 from 10.42.59.221 (preset PIN)
8 - May 17 08:48:56 desk-01 catalog-auth[4637]: sign-in failed for card 21934 from 10.42.148.10
9 - May 17 08:49:49 desk-01 catalog-auth[4637]: sign-in accepted for card 23371 from 10.42.59.221
10 - May 17 08:50:04 desk-01 catalog-auth[4637]: sign-in failed for card 21934 from 10.42.176.226
11 - May 17 08:52:09 desk-01 catalog-auth[4637]: sign-in failed for card 58647 from 10.42.176.226
12 - May 17 08:52:18 desk-01 catalog-auth[4637]: sign-in failed for card 13466 from 10.42.59.221
13 - May 17 08:54:29 desk-01 catalog-auth[4637]: sign-in failed for card 63455 from 10.42.148.10
14 - May 17 08:55:27 desk-01 catalog-auth[4637]: sign-in failed for card 94798 from 10.42.148.10
15 - May 17 08:55:51 desk-01 catalog-auth[4637]: sign-in failed for card 94798 from 10.42.175.122
16 - May 17 08:55:52 desk-01 catalog-auth[4637]: sign-in failed for card 23371 from 10.42.175.122
17 - May 17 08:56:05 desk-01 catalog-auth[4637]: sign-in failed for card 95056 from 10.42.175.122
18 - May 17 08:56:07 desk-01 catalog-auth[4637]: sign-in failed for card 49298 from 10.42.175.122
19 - May 17 08:56:17 desk-01 catalog-auth[4637]: sign-in failed for card 13466 from 10.42.175.122
20 - May 17 08:58:25 desk-01 catalog-auth[4637]: sign-in failed for card 23371 from 10.42.176.226
21 - May 17 08:59:41 desk-01 catalog-auth[4637]: sign-in failed for card 23371 from 10.42.176.226
22 - May 17 09:07:17 desk-01 catalog-auth[4637]: sign-in failed for card 23371 from 10.42.176.226
```

- **A.** `10.42.175.122`: 5 failed sign-ins, password spraying
- **B.** `10.42.176.226`: 8 failed sign-ins, password spraying
- **C.** `10.42.175.122`: 5 failed sign-ins, credential stuffing
- **D.** `10.42.175.122`: 5 failed sign-ins, online guessing against one account

## Problem 5

Which source has the most failed sign-ins from 09:24:00 to 09:28:59 inclusive, how many, and which pattern do they show?

```text
1 - Aug 28 09:19:13 desk-01 catalog-auth[2349]: sign-in failed for card 71219 from 10.42.44.42
2 - Aug 28 09:22:11 desk-01 catalog-auth[2349]: sign-in failed for card 71219 from 10.42.44.42
3 - Aug 28 09:24:06 desk-01 catalog-auth[2349]: sign-in failed for card 24027 from 10.42.147.75
4 - Aug 28 09:25:05 desk-01 catalog-auth[2349]: sign-in failed for card 24027 from 10.42.155.90
5 - Aug 28 09:25:09 desk-01 catalog-auth[2349]: sign-in failed for card 31759 from 10.42.155.90
6 - Aug 28 09:25:17 desk-01 catalog-auth[2349]: sign-in failed for card 99313 from 10.42.155.90
7 - Aug 28 09:25:41 desk-01 catalog-auth[2349]: sign-in accepted for card 96139 from 10.42.44.42
8 - Aug 28 09:25:46 desk-01 catalog-auth[2349]: sign-in failed for card 24027 from 10.42.147.75
9 - Aug 28 09:27:32 desk-01 catalog-auth[2349]: sign-in failed for card 24027 from 10.42.147.75
10 - Aug 28 09:27:35 desk-01 catalog-auth[2349]: sign-in accepted for card 14127 from 10.42.117.188
11 - Aug 28 09:27:47 desk-01 catalog-auth[2349]: sign-in accepted for card 69930 from 10.42.147.75
12 - Aug 28 09:28:03 desk-01 catalog-auth[2349]: sign-in failed for card 77676 from 10.42.44.42
13 - Aug 28 09:28:34 desk-01 catalog-auth[2349]: sign-in failed for card 24027 from 10.42.147.75
14 - Aug 28 09:34:18 desk-01 catalog-auth[2349]: sign-in failed for card 71219 from 10.42.44.42
```

- **A.** `10.42.147.75`: 4 failed sign-ins, password spraying
- **B.** `10.42.147.75`: 4 failed sign-ins, credential stuffing
- **C.** `10.42.147.75`: 4 failed sign-ins, online guessing against one account
- **D.** `10.42.147.75`: 5 failed sign-ins, online guessing against one account

## Problem 6

Which source has the most failed sign-ins from 16:36:00 to 16:45:59 inclusive, how many, and which pattern do they show?

```text
1 - Mar 15 16:32:26 desk-01 catalog-auth[6019]: sign-in failed for card 52786 from 10.42.242.244
2 - Mar 15 16:41:23 desk-01 catalog-auth[6019]: sign-in failed for card 52786 from 10.42.242.244
3 - Mar 15 16:41:56 desk-01 catalog-auth[6019]: sign-in accepted for card 19939 from 10.42.15.21
4 - Mar 15 16:42:48 desk-01 catalog-auth[6019]: sign-in failed for card 51037 from 10.42.242.244
5 - Mar 15 16:42:57 desk-01 catalog-auth[6019]: sign-in accepted for card 53171 from 10.42.242.244
6 - Mar 15 16:43:09 desk-01 catalog-auth[6019]: sign-in accepted for card 19939 from 10.42.106.172
7 - Mar 15 16:43:10 desk-01 catalog-auth[6019]: sign-in failed for card 53171 from 10.42.242.244
8 - Mar 15 16:43:54 desk-01 catalog-auth[6019]: sign-in failed for card 51037 from 10.42.15.21 (preset PIN)
9 - Mar 15 16:43:58 desk-01 catalog-auth[6019]: sign-in failed for card 13932 from 10.42.141.140 (preset PIN)
10 - Mar 15 16:44:01 desk-01 catalog-auth[6019]: sign-in failed for card 51037 from 10.42.15.21 (preset PIN)
11 - Mar 15 16:44:02 desk-01 catalog-auth[6019]: sign-in failed for card 54470 from 10.42.15.21 (preset PIN)
12 - Mar 15 16:44:06 desk-01 catalog-auth[6019]: sign-in failed for card 72034 from 10.42.15.21 (preset PIN)
13 - Mar 15 16:48:11 desk-01 catalog-auth[6019]: sign-in failed for card 52786 from 10.42.242.244
14 - Mar 15 16:50:21 desk-01 catalog-auth[6019]: sign-in failed for card 52786 from 10.42.242.244
15 - Mar 15 16:50:52 desk-01 catalog-auth[6019]: sign-in failed for card 52786 from 10.42.242.244
16 - Mar 15 16:53:51 desk-01 catalog-auth[6019]: sign-in failed for card 52786 from 10.42.242.244
```

- **A.** `10.42.15.21`: 5 failed sign-ins, credential stuffing
- **B.** `10.42.15.21`: 4 failed sign-ins, online guessing against one account
- **C.** `10.42.15.21`: 4 failed sign-ins, password spraying
- **D.** `10.42.15.21`: 4 failed sign-ins, credential stuffing

## Problem 7

Which source has the most failed sign-ins from 09:16:00 to 09:25:59 inclusive, how many, and which pattern do they show?

```text
1 - Jul 24 09:04:10 desk-01 catalog-auth[5152]: sign-in failed for card 94296 from 10.42.50.30
2 - Jul 24 09:05:16 desk-01 catalog-auth[5152]: sign-in failed for card 94296 from 10.42.50.30
3 - Jul 24 09:12:09 desk-01 catalog-auth[5152]: sign-in failed for card 94296 from 10.42.50.30
4 - Jul 24 09:15:48 desk-01 catalog-auth[5152]: sign-in failed for card 94296 from 10.42.50.30
5 - Jul 24 09:16:13 desk-01 catalog-auth[5152]: sign-in accepted for card 87456 from 10.42.77.97
6 - Jul 24 09:16:18 desk-01 catalog-auth[5152]: sign-in failed for card 68083 from 10.42.102.234
7 - Jul 24 09:16:27 desk-01 catalog-auth[5152]: sign-in failed for card 30046 from 10.42.77.97 (preset PIN)
8 - Jul 24 09:17:16 desk-01 catalog-auth[5152]: sign-in failed for card 30046 from 10.42.102.234 (preset PIN)
9 - Jul 24 09:18:02 desk-01 catalog-auth[5152]: sign-in failed for card 37515 from 10.42.50.30 (preset PIN)
10 - Jul 24 09:18:04 desk-01 catalog-auth[5152]: sign-in failed for card 37515 from 10.42.50.30 (preset PIN)
11 - Jul 24 09:18:05 desk-01 catalog-auth[5152]: sign-in failed for card 66196 from 10.42.50.30 (preset PIN)
12 - Jul 24 09:18:09 desk-01 catalog-auth[5152]: sign-in failed for card 68083 from 10.42.50.30 (preset PIN)
13 - Jul 24 09:18:16 desk-01 catalog-auth[5152]: sign-in failed for card 37515 from 10.42.50.30 (preset PIN)
14 - Jul 24 09:18:25 desk-01 catalog-auth[5152]: sign-in failed for card 97873 from 10.42.50.30 (preset PIN)
15 - Jul 24 09:20:13 desk-01 catalog-auth[5152]: sign-in failed for card 97873 from 10.42.102.234
16 - Jul 24 09:20:40 desk-01 catalog-auth[5152]: sign-in accepted for card 76741 from 10.42.165.163
17 - Jul 24 09:22:31 desk-01 catalog-auth[5152]: sign-in accepted for card 76741 from 10.42.102.234
18 - Jul 24 09:24:17 desk-01 catalog-auth[5152]: sign-in failed for card 66196 from 10.42.102.234
19 - Jul 24 09:24:23 desk-01 catalog-auth[5152]: sign-in failed for card 12111 from 10.42.102.234
20 - Jul 24 09:24:29 desk-01 catalog-auth[5152]: sign-in failed for card 68083 from 10.42.165.163
21 - Jul 24 09:28:04 desk-01 catalog-auth[5152]: sign-in failed for card 94296 from 10.42.50.30
22 - Jul 24 09:37:34 desk-01 catalog-auth[5152]: sign-in failed for card 94296 from 10.42.50.30
```

- **A.** `10.42.50.30`: 6 failed sign-ins, online guessing against one account
- **B.** `10.42.50.30`: 6 failed sign-ins, credential stuffing
- **C.** `10.42.50.30`: 12 failed sign-ins, credential stuffing
- **D.** `10.42.50.30`: 6 failed sign-ins, password spraying

## Problem 8

Which source has the most failed sign-ins from 09:11:00 to 09:15:59 inclusive, how many, and which pattern do they show?

```text
1 - Oct 20 08:59:45 desk-01 catalog-auth[5379]: sign-in failed for card 19441 from 10.42.171.118
2 - Oct 20 09:11:09 desk-01 catalog-auth[5379]: sign-in accepted for card 13497 from 10.42.76.172
3 - Oct 20 09:11:10 desk-01 catalog-auth[5379]: sign-in failed for card 25996 from 10.42.50.59
4 - Oct 20 09:11:17 desk-01 catalog-auth[5379]: sign-in failed for card 25996 from 10.42.50.59
5 - Oct 20 09:11:45 desk-01 catalog-auth[5379]: sign-in failed for card 25996 from 10.42.50.59
6 - Oct 20 09:11:48 desk-01 catalog-auth[5379]: sign-in accepted for card 25996 from 10.42.50.59
7 - Oct 20 09:12:09 desk-01 catalog-auth[5379]: sign-in failed for card 25996 from 10.42.50.59
8 - Oct 20 09:12:42 desk-01 catalog-auth[5379]: sign-in failed for card 50896 from 10.42.171.118
9 - Oct 20 09:12:57 desk-01 catalog-auth[5379]: sign-in failed for card 28982 from 10.42.171.118 (preset PIN)
10 - Oct 20 09:13:44 desk-01 catalog-auth[5379]: sign-in accepted for card 83910 from 10.42.193.81
11 - Oct 20 09:15:29 desk-01 catalog-auth[5379]: sign-in accepted for card 13497 from 10.42.76.172
12 - Oct 20 09:17:20 desk-01 catalog-auth[5379]: sign-in failed for card 19441 from 10.42.171.118
```

- **A.** `10.42.50.59`: 4 failed sign-ins, credential stuffing
- **B.** `10.42.50.59`: 5 failed sign-ins, online guessing against one account
- **C.** `10.42.50.59`: 4 failed sign-ins, online guessing against one account
- **D.** `10.42.50.59`: 4 failed sign-ins, password spraying

## Problem 9

Which source has the most failed sign-ins from 11:12:00 to 11:16:59 inclusive, how many, and which pattern do they show?

```text
1 - Dec 21 11:02:54 desk-01 catalog-auth[6208]: sign-in failed for card 48003 from 10.42.5.145
2 - Dec 21 11:11:58 desk-01 catalog-auth[6208]: sign-in failed for card 48003 from 10.42.5.145
3 - Dec 21 11:12:14 desk-01 catalog-auth[6208]: sign-in failed for card 57090 from 10.42.5.145
4 - Dec 21 11:13:04 desk-01 catalog-auth[6208]: sign-in accepted for card 92076 from 10.42.9.82
5 - Dec 21 11:14:10 desk-01 catalog-auth[6208]: sign-in failed for card 87736 from 10.42.5.145
6 - Dec 21 11:14:25 desk-01 catalog-auth[6208]: sign-in accepted for card 40445 from 10.42.5.145
7 - Dec 21 11:14:33 desk-01 catalog-auth[6208]: sign-in failed for card 36682 from 10.42.193.67
8 - Dec 21 11:15:00 desk-01 catalog-auth[6208]: sign-in failed for card 48003 from 10.42.5.145
9 - Dec 21 11:15:30 desk-01 catalog-auth[6208]: sign-in failed for card 87736 from 10.42.217.75
10 - Dec 21 11:15:32 desk-01 catalog-auth[6208]: sign-in failed for card 48003 from 10.42.217.75
11 - Dec 21 11:15:35 desk-01 catalog-auth[6208]: sign-in failed for card 81389 from 10.42.217.75
12 - Dec 21 11:15:41 desk-01 catalog-auth[6208]: sign-in failed for card 36682 from 10.42.193.67
13 - Dec 21 11:15:49 desk-01 catalog-auth[6208]: sign-in failed for card 92741 from 10.42.217.75
14 - Dec 21 11:16:08 desk-01 catalog-auth[6208]: sign-in failed for card 73210 from 10.42.9.82
15 - Dec 21 11:17:31 desk-01 catalog-auth[6208]: sign-in failed for card 48003 from 10.42.5.145
16 - Dec 21 11:27:43 desk-01 catalog-auth[6208]: sign-in failed for card 48003 from 10.42.5.145
17 - Dec 21 11:28:20 desk-01 catalog-auth[6208]: sign-in failed for card 48003 from 10.42.5.145
```

- **A.** `10.42.217.75`: 4 failed sign-ins, online guessing against one account
- **B.** `10.42.217.75`: 4 failed sign-ins, credential stuffing
- **C.** `10.42.217.75`: 4 failed sign-ins, password spraying
- **D.** `10.42.5.145`: 8 failed sign-ins, password spraying

## Problem 10

Which source has the most failed sign-ins from 19:47:00 to 19:56:59 inclusive, how many, and which pattern do they show?

```text
1 - Apr  3 19:40:44 desk-01 catalog-auth[1442]: sign-in failed for card 11915 from 10.42.20.143
2 - Apr  3 19:48:26 desk-01 catalog-auth[1442]: sign-in accepted for card 38251 from 10.42.201.45
3 - Apr  3 19:50:18 desk-01 catalog-auth[1442]: sign-in accepted for card 88054 from 10.42.20.143
4 - Apr  3 19:51:06 desk-01 catalog-auth[1442]: sign-in failed for card 38251 from 10.42.20.143
5 - Apr  3 19:51:15 desk-01 catalog-auth[1442]: sign-in failed for card 17204 from 10.42.20.143
6 - Apr  3 19:51:22 desk-01 catalog-auth[1442]: sign-in failed for card 11915 from 10.42.20.143
7 - Apr  3 19:51:29 desk-01 catalog-auth[1442]: sign-in failed for card 88054 from 10.42.20.143
8 - Apr  3 19:51:59 desk-01 catalog-auth[1442]: sign-in failed for card 65218 from 10.42.37.80
9 - Apr  3 19:52:47 desk-01 catalog-auth[1442]: sign-in failed for card 88054 from 10.42.236.70
10 - Apr  3 19:53:56 desk-01 catalog-auth[1442]: sign-in failed for card 33745 from 10.42.201.45
11 - Apr  3 19:54:22 desk-01 catalog-auth[1442]: sign-in failed for card 97419 from 10.42.201.45
12 - Apr  3 19:58:10 desk-01 catalog-auth[1442]: sign-in failed for card 11915 from 10.42.20.143
13 - Apr  3 20:00:33 desk-01 catalog-auth[1442]: sign-in failed for card 11915 from 10.42.20.143
14 - Apr  3 20:04:56 desk-01 catalog-auth[1442]: sign-in failed for card 11915 from 10.42.20.143
```

- **A.** `10.42.20.143`: 4 failed sign-ins, online guessing against one account
- **B.** `10.42.20.143`: 5 failed sign-ins, password spraying
- **C.** `10.42.20.143`: 8 failed sign-ins, password spraying
- **D.** `10.42.20.143`: 4 failed sign-ins, password spraying

## Problem 11

Which source has the most failed sign-ins from 13:26:00 to 13:30:59 inclusive, how many, and which pattern do they show?

```text
1 - Oct  5 13:22:59 desk-01 catalog-auth[989]: sign-in failed for card 55749 from 10.42.97.55
2 - Oct  5 13:26:55 desk-01 catalog-auth[989]: sign-in failed for card 55749 from 10.42.251.17 (preset PIN)
3 - Oct  5 13:27:04 desk-01 catalog-auth[989]: sign-in failed for card 31616 from 10.42.251.17 (preset PIN)
4 - Oct  5 13:27:06 desk-01 catalog-auth[989]: sign-in accepted for card 55749 from 10.42.155.58
5 - Oct  5 13:27:11 desk-01 catalog-auth[989]: sign-in failed for card 14432 from 10.42.251.17 (preset PIN)
6 - Oct  5 13:27:19 desk-01 catalog-auth[989]: sign-in failed for card 31616 from 10.42.251.17 (preset PIN)
7 - Oct  5 13:27:20 desk-01 catalog-auth[989]: sign-in failed for card 31616 from 10.42.251.17 (preset PIN)
8 - Oct  5 13:27:39 desk-01 catalog-auth[989]: sign-in failed for card 61957 from 10.42.97.55
9 - Oct  5 13:28:02 desk-01 catalog-auth[989]: sign-in accepted for card 31616 from 10.42.251.17
10 - Oct  5 13:28:13 desk-01 catalog-auth[989]: sign-in accepted for card 14432 from 10.42.209.150
11 - Oct  5 13:28:32 desk-01 catalog-auth[989]: sign-in failed for card 18889 from 10.42.97.55 (preset PIN)
12 - Oct  5 13:29:40 desk-01 catalog-auth[989]: sign-in failed for card 18889 from 10.42.97.55
13 - Oct  5 13:30:51 desk-01 catalog-auth[989]: sign-in failed for card 97248 from 10.42.209.150
14 - Oct  5 13:30:55 desk-01 catalog-auth[989]: sign-in failed for card 14432 from 10.42.97.55
15 - Oct  5 13:32:42 desk-01 catalog-auth[989]: sign-in failed for card 55749 from 10.42.97.55
16 - Oct  5 13:40:45 desk-01 catalog-auth[989]: sign-in failed for card 55749 from 10.42.97.55
```

- **A.** `10.42.251.17`: 5 failed sign-ins, credential stuffing
- **B.** `10.42.251.17`: 5 failed sign-ins, online guessing against one account
- **C.** `10.42.251.17`: 6 failed sign-ins, credential stuffing
- **D.** `10.42.251.17`: 5 failed sign-ins, password spraying

## Problem 12

Which source has the most failed sign-ins from 20:10:00 to 20:19:59 inclusive, how many, and which pattern do they show?

```text
1 - Feb 13 20:00:33 desk-01 catalog-auth[3211]: sign-in failed for card 73928 from 10.42.31.132
2 - Feb 13 20:02:41 desk-01 catalog-auth[3211]: sign-in failed for card 73928 from 10.42.31.132
3 - Feb 13 20:07:43 desk-01 catalog-auth[3211]: sign-in failed for card 73928 from 10.42.31.132
4 - Feb 13 20:08:09 desk-01 catalog-auth[3211]: sign-in failed for card 73928 from 10.42.31.132
5 - Feb 13 20:10:31 desk-01 catalog-auth[3211]: sign-in accepted for card 29836 from 10.42.162.205
6 - Feb 13 20:10:36 desk-01 catalog-auth[3211]: sign-in accepted for card 69369 from 10.42.31.132
7 - Feb 13 20:10:49 desk-01 catalog-auth[3211]: sign-in failed for card 57372 from 10.42.140.140
8 - Feb 13 20:11:01 desk-01 catalog-auth[3211]: sign-in failed for card 24366 from 10.42.162.205
9 - Feb 13 20:12:19 desk-01 catalog-auth[3211]: sign-in failed for card 96069 from 10.42.230.98
10 - Feb 13 20:13:09 desk-01 catalog-auth[3211]: sign-in failed for card 96069 from 10.42.230.98
11 - Feb 13 20:14:14 desk-01 catalog-auth[3211]: sign-in accepted for card 94818 from 10.42.162.205
12 - Feb 13 20:15:13 desk-01 catalog-auth[3211]: sign-in failed for card 73928 from 10.42.140.140
13 - Feb 13 20:16:57 desk-01 catalog-auth[3211]: sign-in failed for card 96069 from 10.42.230.98
14 - Feb 13 20:17:22 desk-01 catalog-auth[3211]: sign-in failed for card 96069 from 10.42.230.98
15 - Feb 13 20:17:23 desk-01 catalog-auth[3211]: sign-in failed for card 96069 from 10.42.230.98
16 - Feb 13 20:17:33 desk-01 catalog-auth[3211]: sign-in failed for card 79541 from 10.42.140.140
17 - Feb 13 20:18:49 desk-01 catalog-auth[3211]: sign-in failed for card 96069 from 10.42.230.98
18 - Feb 13 20:18:51 desk-01 catalog-auth[3211]: sign-in failed for card 96069 from 10.42.140.140
19 - Feb 13 20:19:21 desk-01 catalog-auth[3211]: sign-in failed for card 96069 from 10.42.31.132 (preset PIN)
20 - Feb 13 20:19:54 desk-01 catalog-auth[3211]: sign-in failed for card 79541 from 10.42.162.205
21 - Feb 13 20:27:32 desk-01 catalog-auth[3211]: sign-in failed for card 73928 from 10.42.31.132
22 - Feb 13 20:27:52 desk-01 catalog-auth[3211]: sign-in failed for card 73928 from 10.42.31.132
23 - Feb 13 20:30:14 desk-01 catalog-auth[3211]: sign-in failed for card 73928 from 10.42.31.132
```

- **A.** `10.42.230.98`: 6 failed sign-ins, online guessing against one account
- **B.** `10.42.31.132`: 8 failed sign-ins, online guessing against one account
- **C.** `10.42.230.98`: 6 failed sign-ins, password spraying
- **D.** `10.42.230.98`: 6 failed sign-ins, credential stuffing
