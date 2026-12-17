# Count failed sign-ins and name the pattern: set 06

Kind `failed-logins`, seed 6, 12 problems. Framework: LO-4.4.D, EK-4.4.D.1, EK-4.4.D.3, EK-4.4.D.4.

The problems are those of `apcy drills generate --kind failed-logins --seed 6 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-06-answers.md).

Each problem prints rows from the library catalog's sign-in service; patrons sign in with a five-digit card number. Count only `sign-in failed` rows, only inside the stated window, grouped by the address after `from`. Then name the pattern the busiest source shows: repeated failures for one card are online guessing against one account; failures for many different cards within seconds are password spraying; a burst the service flags `(preset PIN)` (the starting PIN printed on new cards, a default credential) is credential stuffing.

## Problem 1

Which source has the most failed sign-ins from 12:39:00 to 12:48:59 inclusive, how many, and which pattern do they show?

```text
1 - Sep 20 12:28:50 desk-01 catalog-auth[7407]: sign-in failed for card 85168 from 10.42.39.217
2 - Sep 20 12:34:44 desk-01 catalog-auth[7407]: sign-in failed for card 85168 from 10.42.39.217
3 - Sep 20 12:34:57 desk-01 catalog-auth[7407]: sign-in failed for card 85168 from 10.42.39.217
4 - Sep 20 12:41:09 desk-01 catalog-auth[7407]: sign-in failed for card 51185 from 10.42.188.157
5 - Sep 20 12:41:20 desk-01 catalog-auth[7407]: sign-in failed for card 85168 from 10.42.188.157
6 - Sep 20 12:41:31 desk-01 catalog-auth[7407]: sign-in failed for card 86430 from 10.42.87.85
7 - Sep 20 12:42:37 desk-01 catalog-auth[7407]: sign-in failed for card 86430 from 10.42.188.157
8 - Sep 20 12:43:00 desk-01 catalog-auth[7407]: sign-in accepted for card 82855 from 10.42.104.154
9 - Sep 20 12:43:32 desk-01 catalog-auth[7407]: sign-in failed for card 70946 from 10.42.39.217
10 - Sep 20 12:43:35 desk-01 catalog-auth[7407]: sign-in failed for card 54657 from 10.42.39.217
11 - Sep 20 12:43:36 desk-01 catalog-auth[7407]: sign-in accepted for card 42010 from 10.42.39.217
12 - Sep 20 12:43:44 desk-01 catalog-auth[7407]: sign-in failed for card 85168 from 10.42.87.85
13 - Sep 20 12:43:45 desk-01 catalog-auth[7407]: sign-in failed for card 56376 from 10.42.39.217
14 - Sep 20 12:43:46 desk-01 catalog-auth[7407]: sign-in failed for card 51185 from 10.42.39.217
15 - Sep 20 12:43:47 desk-01 catalog-auth[7407]: sign-in failed for card 86430 from 10.42.39.217
16 - Sep 20 12:43:54 desk-01 catalog-auth[7407]: sign-in failed for card 82855 from 10.42.39.217
17 - Sep 20 12:43:56 desk-01 catalog-auth[7407]: sign-in failed for card 85168 from 10.42.39.217
18 - Sep 20 12:45:46 desk-01 catalog-auth[7407]: sign-in failed for card 86430 from 10.42.188.157
19 - Sep 20 12:45:47 desk-01 catalog-auth[7407]: sign-in failed for card 54657 from 10.42.87.85
20 - Sep 20 12:46:15 desk-01 catalog-auth[7407]: sign-in accepted for card 70946 from 10.42.87.85
21 - Sep 20 12:47:05 desk-01 catalog-auth[7407]: sign-in failed for card 81574 from 10.42.87.85
22 - Sep 20 12:47:46 desk-01 catalog-auth[7407]: sign-in failed for card 70946 from 10.42.87.85
23 - Sep 20 12:48:08 desk-01 catalog-auth[7407]: sign-in accepted for card 54657 from 10.42.39.217
24 - Sep 20 12:48:38 desk-01 catalog-auth[7407]: sign-in failed for card 56376 from 10.42.188.157
25 - Sep 20 12:49:01 desk-01 catalog-auth[7407]: sign-in failed for card 85168 from 10.42.39.217
26 - Sep 20 12:52:35 desk-01 catalog-auth[7407]: sign-in failed for card 85168 from 10.42.39.217
27 - Sep 20 12:53:01 desk-01 catalog-auth[7407]: sign-in failed for card 85168 from 10.42.39.217
28 - Sep 20 12:58:20 desk-01 catalog-auth[7407]: sign-in failed for card 85168 from 10.42.39.217
```

- **A.** `10.42.39.217`: 9 failed sign-ins, password spraying
- **B.** `10.42.39.217`: 14 failed sign-ins, password spraying
- **C.** `10.42.39.217`: 7 failed sign-ins, password spraying
- **D.** `10.42.39.217`: 7 failed sign-ins, online guessing against one account

## Problem 2

Which source has the most failed sign-ins from 15:49:00 to 15:53:59 inclusive, how many, and which pattern do they show?

```text
1 - Mar 15 15:37:07 desk-01 catalog-auth[6924]: sign-in failed for card 47266 from 10.42.135.110
2 - Mar 15 15:37:37 desk-01 catalog-auth[6924]: sign-in failed for card 47266 from 10.42.135.110
3 - Mar 15 15:44:16 desk-01 catalog-auth[6924]: sign-in failed for card 47266 from 10.42.135.110
4 - Mar 15 15:46:03 desk-01 catalog-auth[6924]: sign-in failed for card 47266 from 10.42.135.110
5 - Mar 15 15:48:41 desk-01 catalog-auth[6924]: sign-in failed for card 47266 from 10.42.135.110
6 - Mar 15 15:49:13 desk-01 catalog-auth[6924]: sign-in failed for card 32751 from 10.42.127.41
7 - Mar 15 15:49:14 desk-01 catalog-auth[6924]: sign-in accepted for card 94312 from 10.42.39.142
8 - Mar 15 15:49:24 desk-01 catalog-auth[6924]: sign-in failed for card 47266 from 10.42.127.41
9 - Mar 15 15:49:47 desk-01 catalog-auth[6924]: sign-in failed for card 94312 from 10.42.39.142
10 - Mar 15 15:49:54 desk-01 catalog-auth[6924]: sign-in failed for card 94312 from 10.42.39.142
11 - Mar 15 15:49:56 desk-01 catalog-auth[6924]: sign-in failed for card 76656 from 10.42.127.41 (preset PIN)
12 - Mar 15 15:50:08 desk-01 catalog-auth[6924]: sign-in failed for card 94312 from 10.42.39.142
13 - Mar 15 15:50:24 desk-01 catalog-auth[6924]: sign-in failed for card 94312 from 10.42.39.142
14 - Mar 15 15:50:42 desk-01 catalog-auth[6924]: sign-in failed for card 94312 from 10.42.39.142
15 - Mar 15 15:50:53 desk-01 catalog-auth[6924]: sign-in failed for card 94312 from 10.42.39.142
16 - Mar 15 15:51:10 desk-01 catalog-auth[6924]: sign-in failed for card 31556 from 10.42.127.41 (preset PIN)
17 - Mar 15 15:51:34 desk-01 catalog-auth[6924]: sign-in failed for card 53039 from 10.42.127.41
18 - Mar 15 15:51:51 desk-01 catalog-auth[6924]: sign-in failed for card 53039 from 10.42.127.41
19 - Mar 15 15:52:09 desk-01 catalog-auth[6924]: sign-in accepted for card 94312 from 10.42.47.44
20 - Mar 15 15:53:32 desk-01 catalog-auth[6924]: sign-in accepted for card 34286 from 10.42.47.44
21 - Mar 15 15:53:46 desk-01 catalog-auth[6924]: sign-in failed for card 94312 from 10.42.39.142
22 - Mar 15 15:58:31 desk-01 catalog-auth[6924]: sign-in failed for card 47266 from 10.42.135.110
23 - Mar 15 16:04:30 desk-01 catalog-auth[6924]: sign-in failed for card 47266 from 10.42.135.110
```

- **A.** `10.42.39.142`: 8 failed sign-ins, online guessing against one account
- **B.** `10.42.39.142`: 7 failed sign-ins, online guessing against one account
- **C.** `10.42.39.142`: 7 failed sign-ins, credential stuffing
- **D.** `10.42.39.142`: 7 failed sign-ins, password spraying

## Problem 3

Which source has the most failed sign-ins from 12:02:00 to 12:11:59 inclusive, how many, and which pattern do they show?

```text
1 - Sep 28 11:52:59 desk-01 catalog-auth[6707]: sign-in failed for card 91704 from 10.42.147.207
2 - Sep 28 11:53:32 desk-01 catalog-auth[6707]: sign-in failed for card 91704 from 10.42.147.207
3 - Sep 28 11:56:57 desk-01 catalog-auth[6707]: sign-in failed for card 91704 from 10.42.147.207
4 - Sep 28 12:01:29 desk-01 catalog-auth[6707]: sign-in failed for card 91704 from 10.42.147.207
5 - Sep 28 12:02:34 desk-01 catalog-auth[6707]: sign-in failed for card 84893 from 10.42.147.207
6 - Sep 28 12:02:43 desk-01 catalog-auth[6707]: sign-in failed for card 84893 from 10.42.147.207
7 - Sep 28 12:03:04 desk-01 catalog-auth[6707]: sign-in failed for card 97436 from 10.42.149.33
8 - Sep 28 12:03:24 desk-01 catalog-auth[6707]: sign-in failed for card 84893 from 10.42.147.207
9 - Sep 28 12:04:29 desk-01 catalog-auth[6707]: sign-in failed for card 84893 from 10.42.158.90 (preset PIN)
10 - Sep 28 12:04:34 desk-01 catalog-auth[6707]: sign-in failed for card 91704 from 10.42.92.93
11 - Sep 28 12:05:51 desk-01 catalog-auth[6707]: sign-in failed for card 20578 from 10.42.92.93
12 - Sep 28 12:06:01 desk-01 catalog-auth[6707]: sign-in failed for card 84893 from 10.42.147.207
13 - Sep 28 12:06:12 desk-01 catalog-auth[6707]: sign-in failed for card 32533 from 10.42.158.90
14 - Sep 28 12:06:31 desk-01 catalog-auth[6707]: sign-in failed for card 84893 from 10.42.147.207
15 - Sep 28 12:06:39 desk-01 catalog-auth[6707]: sign-in accepted for card 98054 from 10.42.149.33
16 - Sep 28 12:07:07 desk-01 catalog-auth[6707]: sign-in failed for card 25572 from 10.42.92.93
17 - Sep 28 12:07:15 desk-01 catalog-auth[6707]: sign-in failed for card 25572 from 10.42.92.93
18 - Sep 28 12:07:33 desk-01 catalog-auth[6707]: sign-in failed for card 98054 from 10.42.149.33
19 - Sep 28 12:07:48 desk-01 catalog-auth[6707]: sign-in failed for card 91704 from 10.42.92.93
20 - Sep 28 12:08:37 desk-01 catalog-auth[6707]: sign-in accepted for card 97436 from 10.42.147.207
21 - Sep 28 12:09:35 desk-01 catalog-auth[6707]: sign-in failed for card 32533 from 10.42.149.33
22 - Sep 28 12:10:54 desk-01 catalog-auth[6707]: sign-in accepted for card 84893 from 10.42.147.207
23 - Sep 28 12:11:03 desk-01 catalog-auth[6707]: sign-in failed for card 84893 from 10.42.147.207
24 - Sep 28 12:11:34 desk-01 catalog-auth[6707]: sign-in failed for card 25572 from 10.42.149.33
25 - Sep 28 12:11:36 desk-01 catalog-auth[6707]: sign-in failed for card 98054 from 10.42.149.33
26 - Sep 28 12:11:51 desk-01 catalog-auth[6707]: sign-in failed for card 84893 from 10.42.147.207
27 - Sep 28 12:19:34 desk-01 catalog-auth[6707]: sign-in failed for card 91704 from 10.42.147.207
```

- **A.** `10.42.147.207`: 9 failed sign-ins, online guessing against one account
- **B.** `10.42.147.207`: 7 failed sign-ins, password spraying
- **C.** `10.42.147.207`: 12 failed sign-ins, online guessing against one account
- **D.** `10.42.147.207`: 7 failed sign-ins, online guessing against one account

## Problem 4

Which source has the most failed sign-ins from 18:33:00 to 18:37:59 inclusive, how many, and which pattern do they show?

```text
1 - Jan  1 18:33:08 desk-01 catalog-auth[8042]: sign-in failed for card 42501 from 10.42.62.125
2 - Jan  1 18:33:13 desk-01 catalog-auth[8042]: sign-in failed for card 89647 from 10.42.7.245
3 - Jan  1 18:33:57 desk-01 catalog-auth[8042]: sign-in accepted for card 45385 from 10.42.238.131
4 - Jan  1 18:34:25 desk-01 catalog-auth[8042]: sign-in failed for card 50894 from 10.42.62.125
5 - Jan  1 18:35:03 desk-01 catalog-auth[8042]: sign-in failed for card 29664 from 10.42.62.125 (preset PIN)
6 - Jan  1 18:35:10 desk-01 catalog-auth[8042]: sign-in failed for card 45385 from 10.42.238.131 (preset PIN)
7 - Jan  1 18:35:11 desk-01 catalog-auth[8042]: sign-in failed for card 45385 from 10.42.238.131 (preset PIN)
8 - Jan  1 18:35:23 desk-01 catalog-auth[8042]: sign-in accepted for card 42501 from 10.42.211.50
9 - Jan  1 18:35:33 desk-01 catalog-auth[8042]: sign-in failed for card 50894 from 10.42.238.131 (preset PIN)
10 - Jan  1 18:35:37 desk-01 catalog-auth[8042]: sign-in failed for card 89647 from 10.42.238.131 (preset PIN)
11 - Jan  1 18:35:48 desk-01 catalog-auth[8042]: sign-in failed for card 82980 from 10.42.211.50
12 - Jan  1 18:36:48 desk-01 catalog-auth[8042]: sign-in failed for card 88313 from 10.42.7.245
13 - Jan  1 18:37:05 desk-01 catalog-auth[8042]: sign-in accepted for card 82980 from 10.42.62.125
14 - Jan  1 18:37:10 desk-01 catalog-auth[8042]: sign-in failed for card 45385 from 10.42.7.245
15 - Jan  1 18:43:12 desk-01 catalog-auth[8042]: sign-in failed for card 89647 from 10.42.238.131
16 - Jan  1 18:49:45 desk-01 catalog-auth[8042]: sign-in failed for card 89647 from 10.42.238.131
```

- **A.** `10.42.238.131`: 4 failed sign-ins, online guessing against one account
- **B.** `10.42.238.131`: 4 failed sign-ins, credential stuffing
- **C.** `10.42.238.131`: 5 failed sign-ins, credential stuffing
- **D.** `10.42.238.131`: 6 failed sign-ins, credential stuffing

## Problem 5

Which source has the most failed sign-ins from 15:26:00 to 15:35:59 inclusive, how many, and which pattern do they show?

```text
1 - May 12 15:15:19 desk-01 catalog-auth[9333]: sign-in failed for card 62291 from 10.42.162.234
2 - May 12 15:15:49 desk-01 catalog-auth[9333]: sign-in failed for card 62291 from 10.42.162.234
3 - May 12 15:21:44 desk-01 catalog-auth[9333]: sign-in failed for card 62291 from 10.42.162.234
4 - May 12 15:26:13 desk-01 catalog-auth[9333]: sign-in failed for card 57331 from 10.42.232.16
5 - May 12 15:26:31 desk-01 catalog-auth[9333]: sign-in failed for card 97396 from 10.42.232.16
6 - May 12 15:26:32 desk-01 catalog-auth[9333]: sign-in failed for card 93822 from 10.42.232.16
7 - May 12 15:26:33 desk-01 catalog-auth[9333]: sign-in failed for card 62291 from 10.42.232.16
8 - May 12 15:26:40 desk-01 catalog-auth[9333]: sign-in failed for card 25371 from 10.42.239.58
9 - May 12 15:27:23 desk-01 catalog-auth[9333]: sign-in accepted for card 57331 from 10.42.232.16
10 - May 12 15:27:46 desk-01 catalog-auth[9333]: sign-in failed for card 62291 from 10.42.162.234
11 - May 12 15:27:52 desk-01 catalog-auth[9333]: sign-in failed for card 96700 from 10.42.162.234 (preset PIN)
12 - May 12 15:28:55 desk-01 catalog-auth[9333]: sign-in accepted for card 86699 from 10.42.232.16
13 - May 12 15:28:58 desk-01 catalog-auth[9333]: sign-in failed for card 35352 from 10.42.239.58
14 - May 12 15:32:35 desk-01 catalog-auth[9333]: sign-in accepted for card 35352 from 10.42.239.58
15 - May 12 15:34:39 desk-01 catalog-auth[9333]: sign-in failed for card 93822 from 10.42.59.156
16 - May 12 15:35:07 desk-01 catalog-auth[9333]: sign-in failed for card 53523 from 10.42.59.156 (preset PIN)
17 - May 12 15:35:59 desk-01 catalog-auth[9333]: sign-in failed for card 93822 from 10.42.162.234
18 - May 12 15:40:55 desk-01 catalog-auth[9333]: sign-in failed for card 62291 from 10.42.162.234
19 - May 12 15:43:08 desk-01 catalog-auth[9333]: sign-in failed for card 62291 from 10.42.162.234
```

- **A.** `10.42.232.16`: 4 failed sign-ins, credential stuffing
- **B.** `10.42.232.16`: 4 failed sign-ins, password spraying
- **C.** `10.42.232.16`: 4 failed sign-ins, online guessing against one account
- **D.** `10.42.232.16`: 6 failed sign-ins, password spraying

## Problem 6

Which source has the most failed sign-ins from 13:26:00 to 13:35:59 inclusive, how many, and which pattern do they show?

```text
1 - Feb 18 13:14:08 desk-01 catalog-auth[5593]: sign-in failed for card 30895 from 10.42.195.22
2 - Feb 18 13:23:04 desk-01 catalog-auth[5593]: sign-in failed for card 30895 from 10.42.195.22
3 - Feb 18 13:29:27 desk-01 catalog-auth[5593]: sign-in failed for card 72886 from 10.42.195.22
4 - Feb 18 13:29:55 desk-01 catalog-auth[5593]: sign-in failed for card 36232 from 10.42.198.241 (preset PIN)
5 - Feb 18 13:32:04 desk-01 catalog-auth[5593]: sign-in failed for card 90539 from 10.42.198.241
6 - Feb 18 13:33:21 desk-01 catalog-auth[5593]: sign-in accepted for card 10773 from 10.42.195.22
7 - Feb 18 13:33:41 desk-01 catalog-auth[5593]: sign-in failed for card 94236 from 10.42.249.180 (preset PIN)
8 - Feb 18 13:33:42 desk-01 catalog-auth[5593]: sign-in failed for card 86985 from 10.42.249.180 (preset PIN)
9 - Feb 18 13:33:51 desk-01 catalog-auth[5593]: sign-in failed for card 94977 from 10.42.249.180 (preset PIN)
10 - Feb 18 13:34:02 desk-01 catalog-auth[5593]: sign-in failed for card 30895 from 10.42.249.180 (preset PIN)
11 - Feb 18 13:40:14 desk-01 catalog-auth[5593]: sign-in failed for card 30895 from 10.42.195.22
12 - Feb 18 13:46:30 desk-01 catalog-auth[5593]: sign-in failed for card 30895 from 10.42.195.22
```

- **A.** `10.42.249.180`: 4 failed sign-ins, password spraying
- **B.** `10.42.249.180`: 4 failed sign-ins, online guessing against one account
- **C.** `10.42.249.180`: 4 failed sign-ins, credential stuffing
- **D.** `10.42.195.22`: 5 failed sign-ins, credential stuffing

## Problem 7

Which source has the most failed sign-ins from 19:00:00 to 19:04:59 inclusive, how many, and which pattern do they show?

```text
1 - Mar 15 18:55:27 desk-01 catalog-auth[8963]: sign-in failed for card 31507 from 10.42.109.219
2 - Mar 15 18:56:02 desk-01 catalog-auth[8963]: sign-in failed for card 31507 from 10.42.109.219
3 - Mar 15 19:00:38 desk-01 catalog-auth[8963]: sign-in failed for card 59106 from 10.42.109.219
4 - Mar 15 19:01:35 desk-01 catalog-auth[8963]: sign-in accepted for card 24874 from 10.42.81.10
5 - Mar 15 19:01:50 desk-01 catalog-auth[8963]: sign-in failed for card 59106 from 10.42.249.81
6 - Mar 15 19:02:05 desk-01 catalog-auth[8963]: sign-in failed for card 98537 from 10.42.81.10
7 - Mar 15 19:02:11 desk-01 catalog-auth[8963]: sign-in failed for card 98537 from 10.42.81.10
8 - Mar 15 19:02:25 desk-01 catalog-auth[8963]: sign-in failed for card 98537 from 10.42.81.10
9 - Mar 15 19:02:37 desk-01 catalog-auth[8963]: sign-in failed for card 62380 from 10.42.109.219 (preset PIN)
10 - Mar 15 19:03:19 desk-01 catalog-auth[8963]: sign-in failed for card 98537 from 10.42.81.10
11 - Mar 15 19:04:28 desk-01 catalog-auth[8963]: sign-in failed for card 59106 from 10.42.109.219
12 - Mar 15 19:04:30 desk-01 catalog-auth[8963]: sign-in failed for card 61336 from 10.42.249.81 (preset PIN)
13 - Mar 15 19:04:31 desk-01 catalog-auth[8963]: sign-in failed for card 98537 from 10.42.81.10
14 - Mar 15 19:10:23 desk-01 catalog-auth[8963]: sign-in failed for card 31507 from 10.42.109.219
15 - Mar 15 19:12:53 desk-01 catalog-auth[8963]: sign-in failed for card 31507 from 10.42.109.219
```

- **A.** `10.42.81.10`: 5 failed sign-ins, online guessing against one account
- **B.** `10.42.81.10`: 5 failed sign-ins, password spraying
- **C.** `10.42.81.10`: 6 failed sign-ins, online guessing against one account
- **D.** `10.42.81.10`: 5 failed sign-ins, credential stuffing

## Problem 8

Which source has the most failed sign-ins from 16:05:00 to 16:14:59 inclusive, how many, and which pattern do they show?

```text
1 - Aug 27 15:53:18 desk-01 catalog-auth[9655]: sign-in failed for card 42604 from 10.42.8.143
2 - Aug 27 15:56:52 desk-01 catalog-auth[9655]: sign-in failed for card 42604 from 10.42.8.143
3 - Aug 27 16:04:19 desk-01 catalog-auth[9655]: sign-in failed for card 42604 from 10.42.8.143
4 - Aug 27 16:05:04 desk-01 catalog-auth[9655]: sign-in accepted for card 28719 from 10.42.235.211
5 - Aug 27 16:06:07 desk-01 catalog-auth[9655]: sign-in failed for card 76131 from 10.42.235.211
6 - Aug 27 16:06:45 desk-01 catalog-auth[9655]: sign-in failed for card 64853 from 10.42.254.128
7 - Aug 27 16:06:49 desk-01 catalog-auth[9655]: sign-in failed for card 82536 from 10.42.8.143 (preset PIN)
8 - Aug 27 16:07:22 desk-01 catalog-auth[9655]: sign-in failed for card 43278 from 10.42.8.143
9 - Aug 27 16:07:37 desk-01 catalog-auth[9655]: sign-in failed for card 38803 from 10.42.254.128
10 - Aug 27 16:08:29 desk-01 catalog-auth[9655]: sign-in failed for card 58359 from 10.42.254.128
11 - Aug 27 16:09:04 desk-01 catalog-auth[9655]: sign-in failed for card 43278 from 10.42.254.128 (preset PIN)
12 - Aug 27 16:10:15 desk-01 catalog-auth[9655]: sign-in failed for card 57811 from 10.42.8.143 (preset PIN)
13 - Aug 27 16:11:58 desk-01 catalog-auth[9655]: sign-in accepted for card 64853 from 10.42.100.192
14 - Aug 27 16:12:28 desk-01 catalog-auth[9655]: sign-in failed for card 43278 from 10.42.254.128
15 - Aug 27 16:12:52 desk-01 catalog-auth[9655]: sign-in failed for card 64853 from 10.42.8.143 (preset PIN)
16 - Aug 27 16:13:36 desk-01 catalog-auth[9655]: sign-in failed for card 38803 from 10.42.100.192 (preset PIN)
17 - Aug 27 16:13:45 desk-01 catalog-auth[9655]: sign-in failed for card 64853 from 10.42.100.192 (preset PIN)
18 - Aug 27 16:13:46 desk-01 catalog-auth[9655]: sign-in failed for card 42604 from 10.42.100.192 (preset PIN)
19 - Aug 27 16:13:51 desk-01 catalog-auth[9655]: sign-in failed for card 76131 from 10.42.100.192 (preset PIN)
20 - Aug 27 16:13:54 desk-01 catalog-auth[9655]: sign-in failed for card 40548 from 10.42.100.192 (preset PIN)
21 - Aug 27 16:13:56 desk-01 catalog-auth[9655]: sign-in failed for card 46871 from 10.42.100.192 (preset PIN)
22 - Aug 27 16:14:14 desk-01 catalog-auth[9655]: sign-in failed for card 48382 from 10.42.235.211
23 - Aug 27 16:14:24 desk-01 catalog-auth[9655]: sign-in accepted for card 28719 from 10.42.8.143
24 - Aug 27 16:15:20 desk-01 catalog-auth[9655]: sign-in failed for card 42604 from 10.42.8.143
25 - Aug 27 16:19:38 desk-01 catalog-auth[9655]: sign-in failed for card 42604 from 10.42.8.143
26 - Aug 27 16:21:11 desk-01 catalog-auth[9655]: sign-in failed for card 42604 from 10.42.8.143
```

- **A.** `10.42.100.192`: 6 failed sign-ins, credential stuffing
- **B.** `10.42.100.192`: 7 failed sign-ins, credential stuffing
- **C.** `10.42.100.192`: 6 failed sign-ins, password spraying
- **D.** `10.42.100.192`: 6 failed sign-ins, online guessing against one account

## Problem 9

Which source has the most failed sign-ins from 19:03:00 to 19:12:59 inclusive, how many, and which pattern do they show?

```text
1 - Sep  6 18:59:38 desk-01 catalog-auth[6445]: sign-in failed for card 80015 from 10.42.204.116
2 - Sep  6 19:04:11 desk-01 catalog-auth[6445]: sign-in failed for card 34811 from 10.42.204.116
3 - Sep  6 19:05:30 desk-01 catalog-auth[6445]: sign-in failed for card 67477 from 10.42.150.56 (preset PIN)
4 - Sep  6 19:06:37 desk-01 catalog-auth[6445]: sign-in accepted for card 39641 from 10.42.150.56
5 - Sep  6 19:07:15 desk-01 catalog-auth[6445]: sign-in failed for card 34811 from 10.42.204.116
6 - Sep  6 19:08:30 desk-01 catalog-auth[6445]: sign-in failed for card 70541 from 10.42.150.56
7 - Sep  6 19:08:36 desk-01 catalog-auth[6445]: sign-in failed for card 67477 from 10.42.27.58
8 - Sep  6 19:08:59 desk-01 catalog-auth[6445]: sign-in failed for card 69542 from 10.42.150.56
9 - Sep  6 19:09:40 desk-01 catalog-auth[6445]: sign-in failed for card 34811 from 10.42.204.116
10 - Sep  6 19:10:57 desk-01 catalog-auth[6445]: sign-in failed for card 34811 from 10.42.204.116
11 - Sep  6 19:11:00 desk-01 catalog-auth[6445]: sign-in failed for card 34811 from 10.42.204.116
12 - Sep  6 19:11:32 desk-01 catalog-auth[6445]: sign-in failed for card 28326 from 10.42.150.56
13 - Sep  6 19:11:36 desk-01 catalog-auth[6445]: sign-in failed for card 34811 from 10.42.204.116
14 - Sep  6 19:11:49 desk-01 catalog-auth[6445]: sign-in failed for card 34811 from 10.42.204.116
15 - Sep  6 19:12:13 desk-01 catalog-auth[6445]: sign-in failed for card 70541 from 10.42.150.56
16 - Sep  6 19:18:18 desk-01 catalog-auth[6445]: sign-in failed for card 80015 from 10.42.204.116
17 - Sep  6 19:19:48 desk-01 catalog-auth[6445]: sign-in failed for card 80015 from 10.42.204.116
18 - Sep  6 19:20:15 desk-01 catalog-auth[6445]: sign-in failed for card 80015 from 10.42.204.116
```

- **A.** `10.42.204.116`: 11 failed sign-ins, online guessing against one account
- **B.** `10.42.204.116`: 7 failed sign-ins, password spraying
- **C.** `10.42.204.116`: 7 failed sign-ins, online guessing against one account
- **D.** `10.42.204.116`: 7 failed sign-ins, credential stuffing

## Problem 10

Which source has the most failed sign-ins from 11:01:00 to 11:05:59 inclusive, how many, and which pattern do they show?

```text
1 - May 10 10:50:00 desk-01 catalog-auth[7981]: sign-in failed for card 60375 from 10.42.33.201
2 - May 10 10:51:01 desk-01 catalog-auth[7981]: sign-in failed for card 60375 from 10.42.33.201
3 - May 10 10:56:13 desk-01 catalog-auth[7981]: sign-in failed for card 60375 from 10.42.33.201
4 - May 10 10:56:23 desk-01 catalog-auth[7981]: sign-in failed for card 60375 from 10.42.33.201
5 - May 10 11:01:14 desk-01 catalog-auth[7981]: sign-in failed for card 21730 from 10.42.33.201
6 - May 10 11:01:44 desk-01 catalog-auth[7981]: sign-in failed for card 51609 from 10.42.240.66
7 - May 10 11:01:45 desk-01 catalog-auth[7981]: sign-in accepted for card 45309 from 10.42.33.201
8 - May 10 11:02:00 desk-01 catalog-auth[7981]: sign-in failed for card 89016 from 10.42.17.1
9 - May 10 11:02:01 desk-01 catalog-auth[7981]: sign-in failed for card 21730 from 10.42.33.201 (preset PIN)
10 - May 10 11:02:04 desk-01 catalog-auth[7981]: sign-in accepted for card 21730 from 10.42.98.18
11 - May 10 11:02:11 desk-01 catalog-auth[7981]: sign-in failed for card 21730 from 10.42.33.201 (preset PIN)
12 - May 10 11:02:20 desk-01 catalog-auth[7981]: sign-in failed for card 75079 from 10.42.33.201
13 - May 10 11:02:32 desk-01 catalog-auth[7981]: sign-in failed for card 51609 from 10.42.240.66
14 - May 10 11:02:36 desk-01 catalog-auth[7981]: sign-in failed for card 51609 from 10.42.240.66
15 - May 10 11:02:38 desk-01 catalog-auth[7981]: sign-in failed for card 51609 from 10.42.17.1
16 - May 10 11:02:53 desk-01 catalog-auth[7981]: sign-in failed for card 60375 from 10.42.17.1
17 - May 10 11:03:40 desk-01 catalog-auth[7981]: sign-in failed for card 27209 from 10.42.33.201 (preset PIN)
18 - May 10 11:03:58 desk-01 catalog-auth[7981]: sign-in accepted for card 89016 from 10.42.98.18
19 - May 10 11:04:08 desk-01 catalog-auth[7981]: sign-in failed for card 51609 from 10.42.240.66
20 - May 10 11:04:34 desk-01 catalog-auth[7981]: sign-in failed for card 27209 from 10.42.33.201
21 - May 10 11:04:42 desk-01 catalog-auth[7981]: sign-in failed for card 51609 from 10.42.240.66
22 - May 10 11:04:51 desk-01 catalog-auth[7981]: sign-in failed for card 51609 from 10.42.240.66
23 - May 10 11:05:38 desk-01 catalog-auth[7981]: sign-in failed for card 51609 from 10.42.240.66
24 - May 10 11:07:30 desk-01 catalog-auth[7981]: sign-in failed for card 60375 from 10.42.33.201
25 - May 10 11:12:57 desk-01 catalog-auth[7981]: sign-in failed for card 60375 from 10.42.33.201
26 - May 10 11:17:06 desk-01 catalog-auth[7981]: sign-in failed for card 60375 from 10.42.33.201
27 - May 10 11:17:26 desk-01 catalog-auth[7981]: sign-in failed for card 60375 from 10.42.33.201
```

- **A.** `10.42.33.201`: 14 failed sign-ins, online guessing against one account
- **B.** `10.42.240.66`: 7 failed sign-ins, credential stuffing
- **C.** `10.42.240.66`: 7 failed sign-ins, password spraying
- **D.** `10.42.240.66`: 7 failed sign-ins, online guessing against one account

## Problem 11

Which source has the most failed sign-ins from 16:17:00 to 16:21:59 inclusive, how many, and which pattern do they show?

```text
1 - Dec  7 16:06:48 desk-01 catalog-auth[2709]: sign-in failed for card 11899 from 10.42.114.78
2 - Dec  7 16:06:56 desk-01 catalog-auth[2709]: sign-in failed for card 11899 from 10.42.114.78
3 - Dec  7 16:11:32 desk-01 catalog-auth[2709]: sign-in failed for card 11899 from 10.42.114.78
4 - Dec  7 16:11:37 desk-01 catalog-auth[2709]: sign-in failed for card 11899 from 10.42.114.78
5 - Dec  7 16:17:02 desk-01 catalog-auth[2709]: sign-in accepted for card 58074 from 10.42.60.125
6 - Dec  7 16:17:07 desk-01 catalog-auth[2709]: sign-in failed for card 11061 from 10.42.114.78
7 - Dec  7 16:17:20 desk-01 catalog-auth[2709]: sign-in accepted for card 57495 from 10.42.190.214
8 - Dec  7 16:17:41 desk-01 catalog-auth[2709]: sign-in failed for card 85057 from 10.42.190.214
9 - Dec  7 16:17:46 desk-01 catalog-auth[2709]: sign-in failed for card 11061 from 10.42.60.125
10 - Dec  7 16:17:54 desk-01 catalog-auth[2709]: sign-in failed for card 89769 from 10.42.77.56
11 - Dec  7 16:18:03 desk-01 catalog-auth[2709]: sign-in failed for card 11899 from 10.42.114.78
12 - Dec  7 16:18:19 desk-01 catalog-auth[2709]: sign-in failed for card 85057 from 10.42.190.214
13 - Dec  7 16:18:26 desk-01 catalog-auth[2709]: sign-in failed for card 85057 from 10.42.190.214
14 - Dec  7 16:19:31 desk-01 catalog-auth[2709]: sign-in accepted for card 57495 from 10.42.77.56
15 - Dec  7 16:19:32 desk-01 catalog-auth[2709]: sign-in failed for card 85057 from 10.42.190.214
16 - Dec  7 16:20:00 desk-01 catalog-auth[2709]: sign-in failed for card 80519 from 10.42.77.56
17 - Dec  7 16:20:16 desk-01 catalog-auth[2709]: sign-in failed for card 11899 from 10.42.114.78 (preset PIN)
18 - Dec  7 16:20:37 desk-01 catalog-auth[2709]: sign-in failed for card 85057 from 10.42.190.214
19 - Dec  7 16:20:38 desk-01 catalog-auth[2709]: sign-in failed for card 85057 from 10.42.190.214
20 - Dec  7 16:20:57 desk-01 catalog-auth[2709]: sign-in failed for card 80519 from 10.42.60.125
21 - Dec  7 16:21:01 desk-01 catalog-auth[2709]: sign-in failed for card 85057 from 10.42.190.214
22 - Dec  7 16:21:37 desk-01 catalog-auth[2709]: sign-in failed for card 80519 from 10.42.77.56 (preset PIN)
23 - Dec  7 16:25:03 desk-01 catalog-auth[2709]: sign-in failed for card 11899 from 10.42.114.78
24 - Dec  7 16:32:34 desk-01 catalog-auth[2709]: sign-in failed for card 11899 from 10.42.114.78
25 - Dec  7 16:33:30 desk-01 catalog-auth[2709]: sign-in failed for card 11899 from 10.42.114.78
```

- **A.** `10.42.190.214`: 7 failed sign-ins, credential stuffing
- **B.** `10.42.190.214`: 8 failed sign-ins, online guessing against one account
- **C.** `10.42.190.214`: 7 failed sign-ins, password spraying
- **D.** `10.42.190.214`: 7 failed sign-ins, online guessing against one account

## Problem 12

Which source has the most failed sign-ins from 16:15:00 to 16:19:59 inclusive, how many, and which pattern do they show?

```text
1 - Jul 28 16:06:26 desk-01 catalog-auth[6450]: sign-in failed for card 31764 from 10.42.10.27
2 - Jul 28 16:07:42 desk-01 catalog-auth[6450]: sign-in failed for card 31764 from 10.42.10.27
3 - Jul 28 16:08:34 desk-01 catalog-auth[6450]: sign-in failed for card 31764 from 10.42.10.27
4 - Jul 28 16:15:27 desk-01 catalog-auth[6450]: sign-in failed for card 31764 from 10.42.10.27 (preset PIN)
5 - Jul 28 16:15:42 desk-01 catalog-auth[6450]: sign-in failed for card 17702 from 10.42.222.229
6 - Jul 28 16:15:43 desk-01 catalog-auth[6450]: sign-in failed for card 31764 from 10.42.8.97 (preset PIN)
7 - Jul 28 16:15:44 desk-01 catalog-auth[6450]: sign-in failed for card 92461 from 10.42.8.97 (preset PIN)
8 - Jul 28 16:15:45 desk-01 catalog-auth[6450]: sign-in failed for card 10495 from 10.42.8.97 (preset PIN)
9 - Jul 28 16:15:53 desk-01 catalog-auth[6450]: sign-in failed for card 17702 from 10.42.8.97 (preset PIN)
10 - Jul 28 16:16:41 desk-01 catalog-auth[6450]: sign-in accepted for card 17702 from 10.42.8.97
11 - Jul 28 16:16:44 desk-01 catalog-auth[6450]: sign-in accepted for card 29729 from 10.42.111.235
12 - Jul 28 16:16:59 desk-01 catalog-auth[6450]: sign-in failed for card 10495 from 10.42.111.235
13 - Jul 28 16:17:18 desk-01 catalog-auth[6450]: sign-in failed for card 30361 from 10.42.111.235
14 - Jul 28 16:17:35 desk-01 catalog-auth[6450]: sign-in accepted for card 30361 from 10.42.8.97
15 - Jul 28 16:17:36 desk-01 catalog-auth[6450]: sign-in failed for card 31764 from 10.42.10.27
16 - Jul 28 16:18:13 desk-01 catalog-auth[6450]: sign-in failed for card 92461 from 10.42.10.27
17 - Jul 28 16:18:20 desk-01 catalog-auth[6450]: sign-in accepted for card 29729 from 10.42.8.97
18 - Jul 28 16:19:15 desk-01 catalog-auth[6450]: sign-in failed for card 89716 from 10.42.111.235
19 - Jul 28 16:23:56 desk-01 catalog-auth[6450]: sign-in failed for card 31764 from 10.42.10.27
```

- **A.** `10.42.8.97`: 4 failed sign-ins, online guessing against one account
- **B.** `10.42.8.97`: 4 failed sign-ins, credential stuffing
- **C.** `10.42.8.97`: 7 failed sign-ins, credential stuffing
- **D.** `10.42.8.97`: 4 failed sign-ins, password spraying
