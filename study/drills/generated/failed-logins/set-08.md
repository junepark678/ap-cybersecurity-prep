# Count failed sign-ins and name the pattern: set 08

Kind `failed-logins`, seed 8, 12 problems. Framework: LO-4.4.D, EK-4.4.D.1, EK-4.4.D.3, EK-4.4.D.4.

The problems are those of `apcy drills generate --kind failed-logins --seed 8 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-08-answers.md).

Each problem prints rows from the library catalog's sign-in service; patrons sign in with a five-digit card number. Count only `sign-in failed` rows, only inside the stated window, grouped by the address after `from`. Then name the pattern the busiest source shows: repeated failures for one card are online guessing against one account; failures for many different cards within seconds are password spraying; a burst the service flags `(preset PIN)` (the starting PIN printed on new cards, a default credential) is credential stuffing.

## Problem 1

Which source has the most failed sign-ins from 11:33:00 to 11:37:59 inclusive, how many, and which pattern do they show?

```text
1 - Mar  6 11:21:46 desk-01 catalog-auth[8663]: sign-in failed for card 41387 from 10.42.1.46
2 - Mar  6 11:25:42 desk-01 catalog-auth[8663]: sign-in failed for card 41387 from 10.42.1.46
3 - Mar  6 11:33:18 desk-01 catalog-auth[8663]: sign-in failed for card 25679 from 10.42.220.54
4 - Mar  6 11:33:23 desk-01 catalog-auth[8663]: sign-in failed for card 25679 from 10.42.217.161
5 - Mar  6 11:33:43 desk-01 catalog-auth[8663]: sign-in failed for card 25679 from 10.42.220.54
6 - Mar  6 11:33:50 desk-01 catalog-auth[8663]: sign-in failed for card 62546 from 10.42.217.161
7 - Mar  6 11:34:12 desk-01 catalog-auth[8663]: sign-in failed for card 25679 from 10.42.220.54
8 - Mar  6 11:34:18 desk-01 catalog-auth[8663]: sign-in accepted for card 15583 from 10.42.1.46
9 - Mar  6 11:34:50 desk-01 catalog-auth[8663]: sign-in failed for card 25679 from 10.42.220.54
10 - Mar  6 11:35:50 desk-01 catalog-auth[8663]: sign-in failed for card 81884 from 10.42.1.46
11 - Mar  6 11:35:57 desk-01 catalog-auth[8663]: sign-in failed for card 16939 from 10.42.1.46
12 - Mar  6 11:36:06 desk-01 catalog-auth[8663]: sign-in failed for card 62546 from 10.42.1.46
13 - Mar  6 11:36:26 desk-01 catalog-auth[8663]: sign-in accepted for card 25679 from 10.42.220.54
14 - Mar  6 11:36:41 desk-01 catalog-auth[8663]: sign-in failed for card 25679 from 10.42.220.54
15 - Mar  6 11:36:50 desk-01 catalog-auth[8663]: sign-in failed for card 25679 from 10.42.220.54
16 - Mar  6 11:37:48 desk-01 catalog-auth[8663]: sign-in failed for card 98335 from 10.42.217.161
17 - Mar  6 11:38:13 desk-01 catalog-auth[8663]: sign-in failed for card 41387 from 10.42.1.46
18 - Mar  6 11:40:26 desk-01 catalog-auth[8663]: sign-in failed for card 41387 from 10.42.1.46
19 - Mar  6 11:41:00 desk-01 catalog-auth[8663]: sign-in failed for card 41387 from 10.42.1.46
20 - Mar  6 11:46:15 desk-01 catalog-auth[8663]: sign-in failed for card 41387 from 10.42.1.46
21 - Mar  6 11:49:59 desk-01 catalog-auth[8663]: sign-in failed for card 41387 from 10.42.1.46
```

- **A.** `10.42.220.54`: 6 failed sign-ins, password spraying
- **B.** `10.42.220.54`: 6 failed sign-ins, online guessing against one account
- **C.** `10.42.220.54`: 6 failed sign-ins, credential stuffing
- **D.** `10.42.220.54`: 7 failed sign-ins, online guessing against one account

## Problem 2

Which source has the most failed sign-ins from 13:06:00 to 13:10:59 inclusive, how many, and which pattern do they show?

```text
1 - Jun  7 13:00:22 desk-01 catalog-auth[5894]: sign-in failed for card 34352 from 10.42.206.121
2 - Jun  7 13:06:25 desk-01 catalog-auth[5894]: sign-in failed for card 24107 from 10.42.203.38 (preset PIN)
3 - Jun  7 13:06:27 desk-01 catalog-auth[5894]: sign-in failed for card 55863 from 10.42.206.121
4 - Jun  7 13:06:30 desk-01 catalog-auth[5894]: sign-in failed for card 52123 from 10.42.203.38 (preset PIN)
5 - Jun  7 13:06:31 desk-01 catalog-auth[5894]: sign-in failed for card 44913 from 10.42.203.38 (preset PIN)
6 - Jun  7 13:06:46 desk-01 catalog-auth[5894]: sign-in failed for card 44913 from 10.42.203.38 (preset PIN)
7 - Jun  7 13:06:53 desk-01 catalog-auth[5894]: sign-in failed for card 55863 from 10.42.203.38 (preset PIN)
8 - Jun  7 13:07:19 desk-01 catalog-auth[5894]: sign-in failed for card 24107 from 10.42.206.121 (preset PIN)
9 - Jun  7 13:08:36 desk-01 catalog-auth[5894]: sign-in failed for card 55863 from 10.42.138.65
10 - Jun  7 13:08:58 desk-01 catalog-auth[5894]: sign-in failed for card 52246 from 10.42.138.65
11 - Jun  7 13:09:02 desk-01 catalog-auth[5894]: sign-in failed for card 34352 from 10.42.138.65
12 - Jun  7 13:09:07 desk-01 catalog-auth[5894]: sign-in failed for card 55863 from 10.42.206.121
13 - Jun  7 13:09:13 desk-01 catalog-auth[5894]: sign-in failed for card 24183 from 10.42.138.65
14 - Jun  7 13:09:23 desk-01 catalog-auth[5894]: sign-in failed for card 57931 from 10.42.206.121
15 - Jun  7 13:10:45 desk-01 catalog-auth[5894]: sign-in accepted for card 57931 from 10.42.206.121
16 - Jun  7 13:19:19 desk-01 catalog-auth[5894]: sign-in failed for card 34352 from 10.42.206.121
```

- **A.** `10.42.203.38`: 5 failed sign-ins, credential stuffing
- **B.** `10.42.203.38`: 5 failed sign-ins, online guessing against one account
- **C.** `10.42.203.38`: 5 failed sign-ins, password spraying
- **D.** `10.42.206.121`: 6 failed sign-ins, credential stuffing

## Problem 3

Which source has the most failed sign-ins from 12:09:00 to 12:18:59 inclusive, how many, and which pattern do they show?

```text
1 - Feb 10 11:57:31 desk-01 catalog-auth[7382]: sign-in failed for card 41415 from 10.42.218.192
2 - Feb 10 12:09:41 desk-01 catalog-auth[7382]: sign-in failed for card 62778 from 10.42.52.89
3 - Feb 10 12:10:12 desk-01 catalog-auth[7382]: sign-in accepted for card 35840 from 10.42.52.89
4 - Feb 10 12:10:34 desk-01 catalog-auth[7382]: sign-in failed for card 30554 from 10.42.61.240
5 - Feb 10 12:10:40 desk-01 catalog-auth[7382]: sign-in accepted for card 30554 from 10.42.61.240
6 - Feb 10 12:12:39 desk-01 catalog-auth[7382]: sign-in failed for card 30554 from 10.42.61.240
7 - Feb 10 12:12:56 desk-01 catalog-auth[7382]: sign-in failed for card 35840 from 10.42.52.89
8 - Feb 10 12:13:16 desk-01 catalog-auth[7382]: sign-in failed for card 94115 from 10.42.254.73
9 - Feb 10 12:13:18 desk-01 catalog-auth[7382]: sign-in accepted for card 36713 from 10.42.61.240
10 - Feb 10 12:14:29 desk-01 catalog-auth[7382]: sign-in failed for card 41415 from 10.42.254.73
11 - Feb 10 12:15:08 desk-01 catalog-auth[7382]: sign-in accepted for card 62778 from 10.42.254.73
12 - Feb 10 12:15:36 desk-01 catalog-auth[7382]: sign-in failed for card 66177 from 10.42.254.73
13 - Feb 10 12:16:24 desk-01 catalog-auth[7382]: sign-in failed for card 30554 from 10.42.61.240
14 - Feb 10 12:16:25 desk-01 catalog-auth[7382]: sign-in failed for card 85634 from 10.42.218.192
15 - Feb 10 12:16:31 desk-01 catalog-auth[7382]: sign-in failed for card 30554 from 10.42.61.240
16 - Feb 10 12:17:22 desk-01 catalog-auth[7382]: sign-in failed for card 30554 from 10.42.61.240
17 - Feb 10 12:18:28 desk-01 catalog-auth[7382]: sign-in failed for card 35840 from 10.42.218.192 (preset PIN)
18 - Feb 10 12:20:16 desk-01 catalog-auth[7382]: sign-in failed for card 41415 from 10.42.218.192
19 - Feb 10 12:21:36 desk-01 catalog-auth[7382]: sign-in failed for card 41415 from 10.42.218.192
```

- **A.** `10.42.61.240`: 7 failed sign-ins, online guessing against one account
- **B.** `10.42.61.240`: 5 failed sign-ins, credential stuffing
- **C.** `10.42.61.240`: 5 failed sign-ins, online guessing against one account
- **D.** `10.42.61.240`: 5 failed sign-ins, password spraying

## Problem 4

Which source has the most failed sign-ins from 11:10:00 to 11:14:59 inclusive, how many, and which pattern do they show?

```text
1 - Aug 18 10:59:26 desk-01 catalog-auth[2015]: sign-in failed for card 47880 from 10.42.73.219
2 - Aug 18 11:04:02 desk-01 catalog-auth[2015]: sign-in failed for card 47880 from 10.42.73.219
3 - Aug 18 11:07:26 desk-01 catalog-auth[2015]: sign-in failed for card 47880 from 10.42.73.219
4 - Aug 18 11:09:31 desk-01 catalog-auth[2015]: sign-in failed for card 47880 from 10.42.73.219
5 - Aug 18 11:11:20 desk-01 catalog-auth[2015]: sign-in accepted for card 13835 from 10.42.64.210
6 - Aug 18 11:11:31 desk-01 catalog-auth[2015]: sign-in accepted for card 80016 from 10.42.64.100
7 - Aug 18 11:11:45 desk-01 catalog-auth[2015]: sign-in failed for card 47873 from 10.42.73.219
8 - Aug 18 11:12:18 desk-01 catalog-auth[2015]: sign-in accepted for card 83422 from 10.42.64.210
9 - Aug 18 11:12:41 desk-01 catalog-auth[2015]: sign-in accepted for card 83422 from 10.42.64.210
10 - Aug 18 11:12:43 desk-01 catalog-auth[2015]: sign-in failed for card 77561 from 10.42.64.210 (preset PIN)
11 - Aug 18 11:12:47 desk-01 catalog-auth[2015]: sign-in failed for card 83422 from 10.42.64.210 (preset PIN)
12 - Aug 18 11:12:49 desk-01 catalog-auth[2015]: sign-in failed for card 23310 from 10.42.64.210 (preset PIN)
13 - Aug 18 11:12:53 desk-01 catalog-auth[2015]: sign-in failed for card 80016 from 10.42.64.210 (preset PIN)
14 - Aug 18 11:12:59 desk-01 catalog-auth[2015]: sign-in failed for card 47880 from 10.42.64.210 (preset PIN)
15 - Aug 18 11:13:11 desk-01 catalog-auth[2015]: sign-in failed for card 71434 from 10.42.64.210 (preset PIN)
16 - Aug 18 11:17:20 desk-01 catalog-auth[2015]: sign-in failed for card 47880 from 10.42.73.219
17 - Aug 18 11:21:28 desk-01 catalog-auth[2015]: sign-in failed for card 47880 from 10.42.73.219
```

- **A.** `10.42.64.210`: 6 failed sign-ins, online guessing against one account
- **B.** `10.42.64.210`: 6 failed sign-ins, credential stuffing
- **C.** `10.42.64.210`: 6 failed sign-ins, password spraying
- **D.** `10.42.64.210`: 9 failed sign-ins, credential stuffing

## Problem 5

Which source has the most failed sign-ins from 20:05:00 to 20:14:59 inclusive, how many, and which pattern do they show?

```text
1 - Nov  2 20:03:01 desk-01 catalog-auth[7009]: sign-in failed for card 67564 from 10.42.236.244
2 - Nov  2 20:05:15 desk-01 catalog-auth[7009]: sign-in failed for card 55736 from 10.42.53.253
3 - Nov  2 20:05:28 desk-01 catalog-auth[7009]: sign-in failed for card 61497 from 10.42.135.35
4 - Nov  2 20:05:32 desk-01 catalog-auth[7009]: sign-in accepted for card 96066 from 10.42.67.44
5 - Nov  2 20:05:36 desk-01 catalog-auth[7009]: sign-in failed for card 96066 from 10.42.53.253
6 - Nov  2 20:06:07 desk-01 catalog-auth[7009]: sign-in failed for card 61497 from 10.42.67.44 (preset PIN)
7 - Nov  2 20:08:08 desk-01 catalog-auth[7009]: sign-in failed for card 61497 from 10.42.135.35
8 - Nov  2 20:08:37 desk-01 catalog-auth[7009]: sign-in failed for card 61497 from 10.42.53.253
9 - Nov  2 20:08:38 desk-01 catalog-auth[7009]: sign-in failed for card 55736 from 10.42.236.244 (preset PIN)
10 - Nov  2 20:08:44 desk-01 catalog-auth[7009]: sign-in failed for card 61497 from 10.42.135.35
11 - Nov  2 20:09:12 desk-01 catalog-auth[7009]: sign-in failed for card 54718 from 10.42.236.244
12 - Nov  2 20:10:57 desk-01 catalog-auth[7009]: sign-in failed for card 55657 from 10.42.53.253 (preset PIN)
13 - Nov  2 20:11:00 desk-01 catalog-auth[7009]: sign-in accepted for card 61497 from 10.42.135.35
14 - Nov  2 20:11:36 desk-01 catalog-auth[7009]: sign-in failed for card 61497 from 10.42.135.35
15 - Nov  2 20:12:15 desk-01 catalog-auth[7009]: sign-in failed for card 61497 from 10.42.135.35
16 - Nov  2 20:13:54 desk-01 catalog-auth[7009]: sign-in failed for card 61497 from 10.42.135.35
17 - Nov  2 20:14:23 desk-01 catalog-auth[7009]: sign-in failed for card 61497 from 10.42.135.35
18 - Nov  2 20:15:12 desk-01 catalog-auth[7009]: sign-in failed for card 67564 from 10.42.236.244
19 - Nov  2 20:18:07 desk-01 catalog-auth[7009]: sign-in failed for card 67564 from 10.42.236.244
20 - Nov  2 20:18:48 desk-01 catalog-auth[7009]: sign-in failed for card 67564 from 10.42.236.244
21 - Nov  2 20:22:41 desk-01 catalog-auth[7009]: sign-in failed for card 67564 from 10.42.236.244
22 - Nov  2 20:23:57 desk-01 catalog-auth[7009]: sign-in failed for card 67564 from 10.42.236.244
23 - Nov  2 20:26:58 desk-01 catalog-auth[7009]: sign-in failed for card 67564 from 10.42.236.244
```

- **A.** `10.42.135.35`: 8 failed sign-ins, online guessing against one account
- **B.** `10.42.135.35`: 7 failed sign-ins, online guessing against one account
- **C.** `10.42.135.35`: 7 failed sign-ins, credential stuffing
- **D.** `10.42.135.35`: 7 failed sign-ins, password spraying

## Problem 6

Which source has the most failed sign-ins from 14:17:00 to 14:26:59 inclusive, how many, and which pattern do they show?

```text
1 - Aug 13 14:06:02 desk-01 catalog-auth[3801]: sign-in failed for card 59853 from 10.42.199.86
2 - Aug 13 14:08:13 desk-01 catalog-auth[3801]: sign-in failed for card 59853 from 10.42.199.86
3 - Aug 13 14:08:37 desk-01 catalog-auth[3801]: sign-in failed for card 59853 from 10.42.199.86
4 - Aug 13 14:13:52 desk-01 catalog-auth[3801]: sign-in failed for card 59853 from 10.42.199.86
5 - Aug 13 14:18:15 desk-01 catalog-auth[3801]: sign-in failed for card 74253 from 10.42.219.174
6 - Aug 13 14:18:56 desk-01 catalog-auth[3801]: sign-in failed for card 30681 from 10.42.199.86
7 - Aug 13 14:19:04 desk-01 catalog-auth[3801]: sign-in failed for card 81611 from 10.42.248.95
8 - Aug 13 14:19:33 desk-01 catalog-auth[3801]: sign-in accepted for card 59853 from 10.42.161.181
9 - Aug 13 14:20:48 desk-01 catalog-auth[3801]: sign-in failed for card 30681 from 10.42.199.86
10 - Aug 13 14:20:55 desk-01 catalog-auth[3801]: sign-in failed for card 81611 from 10.42.161.181
11 - Aug 13 14:21:12 desk-01 catalog-auth[3801]: sign-in failed for card 65884 from 10.42.161.181
12 - Aug 13 14:21:34 desk-01 catalog-auth[3801]: sign-in failed for card 25184 from 10.42.161.181
13 - Aug 13 14:21:44 desk-01 catalog-auth[3801]: sign-in failed for card 30681 from 10.42.199.86
14 - Aug 13 14:24:40 desk-01 catalog-auth[3801]: sign-in failed for card 65884 from 10.42.248.95
15 - Aug 13 14:24:56 desk-01 catalog-auth[3801]: sign-in failed for card 30681 from 10.42.199.86
16 - Aug 13 14:26:19 desk-01 catalog-auth[3801]: sign-in failed for card 74253 from 10.42.248.95
17 - Aug 13 14:35:05 desk-01 catalog-auth[3801]: sign-in failed for card 59853 from 10.42.199.86
```

- **A.** `10.42.199.86`: 4 failed sign-ins, password spraying
- **B.** `10.42.199.86`: 4 failed sign-ins, online guessing against one account
- **C.** `10.42.199.86`: 4 failed sign-ins, credential stuffing
- **D.** `10.42.199.86`: 9 failed sign-ins, online guessing against one account

## Problem 7

Which source has the most failed sign-ins from 20:48:00 to 20:57:59 inclusive, how many, and which pattern do they show?

```text
1 - Apr 24 20:37:17 desk-01 catalog-auth[7715]: sign-in failed for card 98295 from 10.42.15.57
2 - Apr 24 20:47:14 desk-01 catalog-auth[7715]: sign-in failed for card 98295 from 10.42.15.57
3 - Apr 24 20:49:09 desk-01 catalog-auth[7715]: sign-in failed for card 94155 from 10.42.15.57
4 - Apr 24 20:49:23 desk-01 catalog-auth[7715]: sign-in failed for card 94155 from 10.42.15.57
5 - Apr 24 20:50:39 desk-01 catalog-auth[7715]: sign-in failed for card 94155 from 10.42.15.57
6 - Apr 24 20:51:31 desk-01 catalog-auth[7715]: sign-in failed for card 94155 from 10.42.15.57
7 - Apr 24 20:51:58 desk-01 catalog-auth[7715]: sign-in accepted for card 50676 from 10.42.30.2
8 - Apr 24 20:52:35 desk-01 catalog-auth[7715]: sign-in failed for card 34251 from 10.42.216.148
9 - Apr 24 20:53:11 desk-01 catalog-auth[7715]: sign-in failed for card 94155 from 10.42.15.57
10 - Apr 24 20:53:37 desk-01 catalog-auth[7715]: sign-in failed for card 16942 from 10.42.216.148
11 - Apr 24 20:53:54 desk-01 catalog-auth[7715]: sign-in accepted for card 50676 from 10.42.244.124
12 - Apr 24 20:53:59 desk-01 catalog-auth[7715]: sign-in failed for card 67313 from 10.42.216.148
13 - Apr 24 20:54:34 desk-01 catalog-auth[7715]: sign-in failed for card 67313 from 10.42.216.148
14 - Apr 24 20:56:08 desk-01 catalog-auth[7715]: sign-in failed for card 16942 from 10.42.244.124
15 - Apr 24 20:56:26 desk-01 catalog-auth[7715]: sign-in failed for card 94155 from 10.42.15.57
16 - Apr 24 20:57:30 desk-01 catalog-auth[7715]: sign-in failed for card 98295 from 10.42.244.124
17 - Apr 24 20:57:58 desk-01 catalog-auth[7715]: sign-in accepted for card 55460 from 10.42.216.148
18 - Apr 24 21:06:13 desk-01 catalog-auth[7715]: sign-in failed for card 98295 from 10.42.15.57
```

- **A.** `10.42.15.57`: 6 failed sign-ins, online guessing against one account
- **B.** `10.42.15.57`: 9 failed sign-ins, online guessing against one account
- **C.** `10.42.15.57`: 6 failed sign-ins, credential stuffing
- **D.** `10.42.15.57`: 6 failed sign-ins, password spraying

## Problem 8

Which source has the most failed sign-ins from 08:40:00 to 08:44:59 inclusive, how many, and which pattern do they show?

```text
1 - Nov 11 08:35:35 desk-01 catalog-auth[3784]: sign-in failed for card 65160 from 10.42.177.228
2 - Nov 11 08:38:43 desk-01 catalog-auth[3784]: sign-in failed for card 65160 from 10.42.177.228
3 - Nov 11 08:38:53 desk-01 catalog-auth[3784]: sign-in failed for card 65160 from 10.42.177.228
4 - Nov 11 08:40:04 desk-01 catalog-auth[3784]: sign-in failed for card 20620 from 10.42.62.43
5 - Nov 11 08:40:39 desk-01 catalog-auth[3784]: sign-in failed for card 51586 from 10.42.62.43
6 - Nov 11 08:40:47 desk-01 catalog-auth[3784]: sign-in failed for card 65160 from 10.42.177.228 (preset PIN)
7 - Nov 11 08:40:50 desk-01 catalog-auth[3784]: sign-in failed for card 13134 from 10.42.177.228 (preset PIN)
8 - Nov 11 08:40:51 desk-01 catalog-auth[3784]: sign-in failed for card 33646 from 10.42.177.228 (preset PIN)
9 - Nov 11 08:40:58 desk-01 catalog-auth[3784]: sign-in failed for card 92656 from 10.42.109.7
10 - Nov 11 08:41:02 desk-01 catalog-auth[3784]: sign-in failed for card 42346 from 10.42.177.228 (preset PIN)
11 - Nov 11 08:41:10 desk-01 catalog-auth[3784]: sign-in failed for card 42346 from 10.42.177.228 (preset PIN)
12 - Nov 11 08:41:35 desk-01 catalog-auth[3784]: sign-in accepted for card 33646 from 10.42.177.228
13 - Nov 11 08:41:59 desk-01 catalog-auth[3784]: sign-in accepted for card 42346 from 10.42.177.228
14 - Nov 11 08:42:22 desk-01 catalog-auth[3784]: sign-in accepted for card 33646 from 10.42.177.228
15 - Nov 11 08:42:58 desk-01 catalog-auth[3784]: sign-in accepted for card 20620 from 10.42.177.228
16 - Nov 11 08:44:03 desk-01 catalog-auth[3784]: sign-in failed for card 83572 from 10.42.109.7 (preset PIN)
17 - Nov 11 08:44:16 desk-01 catalog-auth[3784]: sign-in failed for card 13134 from 10.42.62.43
18 - Nov 11 08:45:43 desk-01 catalog-auth[3784]: sign-in failed for card 65160 from 10.42.177.228
19 - Nov 11 08:56:53 desk-01 catalog-auth[3784]: sign-in failed for card 65160 from 10.42.177.228
```

- **A.** `10.42.177.228`: 5 failed sign-ins, online guessing against one account
- **B.** `10.42.177.228`: 5 failed sign-ins, credential stuffing
- **C.** `10.42.177.228`: 9 failed sign-ins, credential stuffing
- **D.** `10.42.177.228`: 10 failed sign-ins, credential stuffing

## Problem 9

Which source has the most failed sign-ins from 11:27:00 to 11:36:59 inclusive, how many, and which pattern do they show?

```text
1 - May  2 11:22:58 desk-01 catalog-auth[4434]: sign-in failed for card 55769 from 10.42.127.74
2 - May  2 11:23:19 desk-01 catalog-auth[4434]: sign-in failed for card 55769 from 10.42.127.74
3 - May  2 11:24:57 desk-01 catalog-auth[4434]: sign-in failed for card 55769 from 10.42.127.74
4 - May  2 11:27:27 desk-01 catalog-auth[4434]: sign-in failed for card 57992 from 10.42.127.74
5 - May  2 11:27:43 desk-01 catalog-auth[4434]: sign-in failed for card 11244 from 10.42.183.33
6 - May  2 11:28:33 desk-01 catalog-auth[4434]: sign-in failed for card 57992 from 10.42.127.74
7 - May  2 11:28:35 desk-01 catalog-auth[4434]: sign-in accepted for card 64225 from 10.42.28.17
8 - May  2 11:28:45 desk-01 catalog-auth[4434]: sign-in failed for card 55769 from 10.42.28.17
9 - May  2 11:28:48 desk-01 catalog-auth[4434]: sign-in failed for card 11244 from 10.42.28.17
10 - May  2 11:29:12 desk-01 catalog-auth[4434]: sign-in failed for card 57992 from 10.42.127.74
11 - May  2 11:29:36 desk-01 catalog-auth[4434]: sign-in accepted for card 57992 from 10.42.28.17
12 - May  2 11:30:12 desk-01 catalog-auth[4434]: sign-in failed for card 11244 from 10.42.183.33 (preset PIN)
13 - May  2 11:30:48 desk-01 catalog-auth[4434]: sign-in failed for card 11244 from 10.42.183.33
14 - May  2 11:30:51 desk-01 catalog-auth[4434]: sign-in accepted for card 11244 from 10.42.27.247
15 - May  2 11:31:26 desk-01 catalog-auth[4434]: sign-in failed for card 57992 from 10.42.127.74
16 - May  2 11:31:43 desk-01 catalog-auth[4434]: sign-in failed for card 57992 from 10.42.28.17 (preset PIN)
17 - May  2 11:32:19 desk-01 catalog-auth[4434]: sign-in failed for card 55769 from 10.42.183.33
18 - May  2 11:32:20 desk-01 catalog-auth[4434]: sign-in failed for card 92120 from 10.42.28.17
19 - May  2 11:32:59 desk-01 catalog-auth[4434]: sign-in failed for card 57992 from 10.42.127.74
20 - May  2 11:33:52 desk-01 catalog-auth[4434]: sign-in failed for card 10164 from 10.42.183.33
21 - May  2 11:34:55 desk-01 catalog-auth[4434]: sign-in failed for card 57992 from 10.42.127.74
22 - May  2 11:35:03 desk-01 catalog-auth[4434]: sign-in failed for card 57992 from 10.42.127.74
23 - May  2 11:35:17 desk-01 catalog-auth[4434]: sign-in failed for card 88654 from 10.42.28.17
24 - May  2 11:35:29 desk-01 catalog-auth[4434]: sign-in failed for card 93184 from 10.42.28.17
25 - May  2 11:37:29 desk-01 catalog-auth[4434]: sign-in failed for card 55769 from 10.42.127.74
26 - May  2 11:37:38 desk-01 catalog-auth[4434]: sign-in failed for card 55769 from 10.42.127.74
27 - May  2 11:41:35 desk-01 catalog-auth[4434]: sign-in failed for card 55769 from 10.42.127.74
28 - May  2 11:48:13 desk-01 catalog-auth[4434]: sign-in failed for card 55769 from 10.42.127.74
29 - May  2 11:48:55 desk-01 catalog-auth[4434]: sign-in failed for card 55769 from 10.42.127.74
```

- **A.** `10.42.127.74`: 7 failed sign-ins, online guessing against one account
- **B.** `10.42.127.74`: 15 failed sign-ins, online guessing against one account
- **C.** `10.42.127.74`: 7 failed sign-ins, credential stuffing
- **D.** `10.42.127.74`: 7 failed sign-ins, password spraying

## Problem 10

Which source has the most failed sign-ins from 19:27:00 to 19:31:59 inclusive, how many, and which pattern do they show?

```text
1 - Jan 13 19:22:41 desk-01 catalog-auth[660]: sign-in failed for card 81458 from 10.42.225.86
2 - Jan 13 19:24:20 desk-01 catalog-auth[660]: sign-in failed for card 81458 from 10.42.225.86
3 - Jan 13 19:27:37 desk-01 catalog-auth[660]: sign-in failed for card 66838 from 10.42.225.86
4 - Jan 13 19:27:44 desk-01 catalog-auth[660]: sign-in failed for card 14561 from 10.42.225.86
5 - Jan 13 19:28:01 desk-01 catalog-auth[660]: sign-in failed for card 70888 from 10.42.225.86
6 - Jan 13 19:28:07 desk-01 catalog-auth[660]: sign-in failed for card 70888 from 10.42.254.246 (preset PIN)
7 - Jan 13 19:28:56 desk-01 catalog-auth[660]: sign-in failed for card 66838 from 10.42.178.207 (preset PIN)
8 - Jan 13 19:29:00 desk-01 catalog-auth[660]: sign-in failed for card 81458 from 10.42.178.207 (preset PIN)
9 - Jan 13 19:29:06 desk-01 catalog-auth[660]: sign-in failed for card 57575 from 10.42.178.207 (preset PIN)
10 - Jan 13 19:29:17 desk-01 catalog-auth[660]: sign-in failed for card 18438 from 10.42.178.207 (preset PIN)
11 - Jan 13 19:29:38 desk-01 catalog-auth[660]: sign-in failed for card 57575 from 10.42.110.155 (preset PIN)
12 - Jan 13 19:29:54 desk-01 catalog-auth[660]: sign-in failed for card 66838 from 10.42.110.155
13 - Jan 13 19:30:12 desk-01 catalog-auth[660]: sign-in failed for card 14561 from 10.42.254.246 (preset PIN)
14 - Jan 13 19:30:27 desk-01 catalog-auth[660]: sign-in accepted for card 57575 from 10.42.178.207
15 - Jan 13 19:31:13 desk-01 catalog-auth[660]: sign-in accepted for card 18438 from 10.42.110.155
16 - Jan 13 19:34:55 desk-01 catalog-auth[660]: sign-in failed for card 81458 from 10.42.225.86
17 - Jan 13 19:38:05 desk-01 catalog-auth[660]: sign-in failed for card 81458 from 10.42.225.86
18 - Jan 13 19:39:03 desk-01 catalog-auth[660]: sign-in failed for card 81458 from 10.42.225.86
```

- **A.** `10.42.178.207`: 4 failed sign-ins, credential stuffing
- **B.** `10.42.178.207`: 5 failed sign-ins, credential stuffing
- **C.** `10.42.178.207`: 4 failed sign-ins, online guessing against one account
- **D.** `10.42.178.207`: 4 failed sign-ins, password spraying

## Problem 11

Which source has the most failed sign-ins from 18:28:00 to 18:32:59 inclusive, how many, and which pattern do they show?

```text
1 - Feb  9 18:18:44 desk-01 catalog-auth[3243]: sign-in failed for card 41611 from 10.42.83.242
2 - Feb  9 18:28:02 desk-01 catalog-auth[3243]: sign-in failed for card 86783 from 10.42.83.242
3 - Feb  9 18:28:04 desk-01 catalog-auth[3243]: sign-in failed for card 41611 from 10.42.184.212
4 - Feb  9 18:28:05 desk-01 catalog-auth[3243]: sign-in failed for card 13798 from 10.42.14.250
5 - Feb  9 18:29:07 desk-01 catalog-auth[3243]: sign-in failed for card 71210 from 10.42.184.212
6 - Feb  9 18:29:15 desk-01 catalog-auth[3243]: sign-in failed for card 71210 from 10.42.184.212
7 - Feb  9 18:29:31 desk-01 catalog-auth[3243]: sign-in accepted for card 86783 from 10.42.83.242
8 - Feb  9 18:29:50 desk-01 catalog-auth[3243]: sign-in accepted for card 13798 from 10.42.14.250
9 - Feb  9 18:30:42 desk-01 catalog-auth[3243]: sign-in accepted for card 82361 from 10.42.83.242
10 - Feb  9 18:31:30 desk-01 catalog-auth[3243]: sign-in failed for card 86783 from 10.42.83.242
11 - Feb  9 18:32:12 desk-01 catalog-auth[3243]: sign-in failed for card 86783 from 10.42.83.242
12 - Feb  9 18:32:30 desk-01 catalog-auth[3243]: sign-in failed for card 86783 from 10.42.83.242
13 - Feb  9 18:32:58 desk-01 catalog-auth[3243]: sign-in failed for card 76581 from 10.42.252.254
14 - Feb  9 18:41:32 desk-01 catalog-auth[3243]: sign-in failed for card 41611 from 10.42.83.242
15 - Feb  9 18:43:41 desk-01 catalog-auth[3243]: sign-in failed for card 41611 from 10.42.83.242
```

- **A.** `10.42.83.242`: 4 failed sign-ins, online guessing against one account
- **B.** `10.42.83.242`: 6 failed sign-ins, online guessing against one account
- **C.** `10.42.83.242`: 7 failed sign-ins, online guessing against one account
- **D.** `10.42.83.242`: 4 failed sign-ins, password spraying

## Problem 12

Which source has the most failed sign-ins from 09:05:00 to 09:09:59 inclusive, how many, and which pattern do they show?

```text
1 - Dec  3 08:55:27 desk-01 catalog-auth[3395]: sign-in failed for card 55408 from 10.42.154.87
2 - Dec  3 08:56:40 desk-01 catalog-auth[3395]: sign-in failed for card 55408 from 10.42.154.87
3 - Dec  3 09:00:16 desk-01 catalog-auth[3395]: sign-in failed for card 55408 from 10.42.154.87
4 - Dec  3 09:03:37 desk-01 catalog-auth[3395]: sign-in failed for card 55408 from 10.42.154.87
5 - Dec  3 09:05:16 desk-01 catalog-auth[3395]: sign-in failed for card 71442 from 10.42.154.87 (preset PIN)
6 - Dec  3 09:05:43 desk-01 catalog-auth[3395]: sign-in accepted for card 40476 from 10.42.154.87
7 - Dec  3 09:05:50 desk-01 catalog-auth[3395]: sign-in failed for card 71442 from 10.42.56.225 (preset PIN)
8 - Dec  3 09:05:57 desk-01 catalog-auth[3395]: sign-in failed for card 71025 from 10.42.234.87
9 - Dec  3 09:06:07 desk-01 catalog-auth[3395]: sign-in failed for card 14310 from 10.42.234.87
10 - Dec  3 09:06:27 desk-01 catalog-auth[3395]: sign-in accepted for card 46050 from 10.42.184.26
11 - Dec  3 09:06:31 desk-01 catalog-auth[3395]: sign-in failed for card 46050 from 10.42.154.87
12 - Dec  3 09:07:49 desk-01 catalog-auth[3395]: sign-in failed for card 46050 from 10.42.234.87
13 - Dec  3 09:08:48 desk-01 catalog-auth[3395]: sign-in accepted for card 40476 from 10.42.234.87
14 - Dec  3 09:09:20 desk-01 catalog-auth[3395]: sign-in failed for card 86710 from 10.42.154.87
15 - Dec  3 09:09:25 desk-01 catalog-auth[3395]: sign-in failed for card 55408 from 10.42.184.26
16 - Dec  3 09:09:27 desk-01 catalog-auth[3395]: sign-in failed for card 55408 from 10.42.154.87
17 - Dec  3 09:09:32 desk-01 catalog-auth[3395]: sign-in failed for card 10966 from 10.42.184.26
18 - Dec  3 09:09:33 desk-01 catalog-auth[3395]: sign-in failed for card 82096 from 10.42.184.26
19 - Dec  3 09:09:34 desk-01 catalog-auth[3395]: sign-in failed for card 71442 from 10.42.184.26
20 - Dec  3 09:09:38 desk-01 catalog-auth[3395]: sign-in failed for card 46050 from 10.42.184.26
21 - Dec  3 09:09:40 desk-01 catalog-auth[3395]: sign-in failed for card 71025 from 10.42.234.87
22 - Dec  3 09:09:41 desk-01 catalog-auth[3395]: sign-in failed for card 86710 from 10.42.184.26
23 - Dec  3 09:09:45 desk-01 catalog-auth[3395]: sign-in failed for card 14310 from 10.42.184.26
24 - Dec  3 09:13:45 desk-01 catalog-auth[3395]: sign-in failed for card 55408 from 10.42.154.87
25 - Dec  3 09:15:49 desk-01 catalog-auth[3395]: sign-in failed for card 55408 from 10.42.154.87
26 - Dec  3 09:19:29 desk-01 catalog-auth[3395]: sign-in failed for card 55408 from 10.42.154.87
```

- **A.** `10.42.184.26`: 7 failed sign-ins, online guessing against one account
- **B.** `10.42.184.26`: 7 failed sign-ins, password spraying
- **C.** `10.42.184.26`: 7 failed sign-ins, credential stuffing
- **D.** `10.42.184.26`: 8 failed sign-ins, password spraying
