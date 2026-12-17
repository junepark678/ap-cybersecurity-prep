# Count failed sign-ins and name the pattern: set 10

Kind `failed-logins`, seed 10, 12 problems. Framework: LO-4.4.D, EK-4.4.D.1, EK-4.4.D.3, EK-4.4.D.4.

The problems are those of `apcy drills generate --kind failed-logins --seed 10 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-10-answers.md).

Each problem prints rows from the library catalog's sign-in service; patrons sign in with a five-digit card number. Count only `sign-in failed` rows, only inside the stated window, grouped by the address after `from`. Then name the pattern the busiest source shows: repeated failures for one card are online guessing against one account; failures for many different cards within seconds are password spraying; a burst the service flags `(preset PIN)` (the starting PIN printed on new cards, a default credential) is credential stuffing.

## Problem 1

Which source has the most failed sign-ins from 19:16:00 to 19:20:59 inclusive, how many, and which pattern do they show?

```text
1 - May 11 19:05:35 desk-01 catalog-auth[6904]: sign-in failed for card 10905 from 10.42.130.129
2 - May 11 19:12:05 desk-01 catalog-auth[6904]: sign-in failed for card 10905 from 10.42.130.129
3 - May 11 19:12:37 desk-01 catalog-auth[6904]: sign-in failed for card 10905 from 10.42.130.129
4 - May 11 19:16:35 desk-01 catalog-auth[6904]: sign-in failed for card 80666 from 10.42.130.129
5 - May 11 19:16:45 desk-01 catalog-auth[6904]: sign-in accepted for card 51458 from 10.42.214.233
6 - May 11 19:17:07 desk-01 catalog-auth[6904]: sign-in failed for card 80666 from 10.42.10.98 (preset PIN)
7 - May 11 19:17:37 desk-01 catalog-auth[6904]: sign-in failed for card 51458 from 10.42.214.233 (preset PIN)
8 - May 11 19:17:39 desk-01 catalog-auth[6904]: sign-in failed for card 80666 from 10.42.130.129
9 - May 11 19:17:53 desk-01 catalog-auth[6904]: sign-in failed for card 80666 from 10.42.130.129
10 - May 11 19:17:59 desk-01 catalog-auth[6904]: sign-in accepted for card 46790 from 10.42.141.127
11 - May 11 19:18:19 desk-01 catalog-auth[6904]: sign-in failed for card 76715 from 10.42.10.98
12 - May 11 19:18:20 desk-01 catalog-auth[6904]: sign-in failed for card 46129 from 10.42.141.127
13 - May 11 19:18:21 desk-01 catalog-auth[6904]: sign-in failed for card 80666 from 10.42.130.129
14 - May 11 19:18:22 desk-01 catalog-auth[6904]: sign-in accepted for card 60897 from 10.42.214.233
15 - May 11 19:18:38 desk-01 catalog-auth[6904]: sign-in failed for card 24379 from 10.42.141.127
16 - May 11 19:19:01 desk-01 catalog-auth[6904]: sign-in failed for card 57864 from 10.42.10.98
17 - May 11 19:19:20 desk-01 catalog-auth[6904]: sign-in failed for card 38525 from 10.42.10.98
18 - May 11 19:19:25 desk-01 catalog-auth[6904]: sign-in failed for card 80666 from 10.42.130.129
19 - May 11 19:19:26 desk-01 catalog-auth[6904]: sign-in failed for card 80666 from 10.42.130.129
20 - May 11 19:19:31 desk-01 catalog-auth[6904]: sign-in failed for card 10905 from 10.42.141.127
21 - May 11 19:20:05 desk-01 catalog-auth[6904]: sign-in failed for card 87379 from 10.42.214.233
22 - May 11 19:20:08 desk-01 catalog-auth[6904]: sign-in failed for card 80666 from 10.42.130.129
```

- **A.** `10.42.130.129`: 7 failed sign-ins, password spraying
- **B.** `10.42.130.129`: 10 failed sign-ins, online guessing against one account
- **C.** `10.42.130.129`: 7 failed sign-ins, online guessing against one account
- **D.** `10.42.130.129`: 7 failed sign-ins, credential stuffing

## Problem 2

Which source has the most failed sign-ins from 16:31:00 to 16:35:59 inclusive, how many, and which pattern do they show?

```text
1 - Jun  9 16:21:54 desk-01 catalog-auth[3936]: sign-in failed for card 69544 from 10.42.4.44
2 - Jun  9 16:25:46 desk-01 catalog-auth[3936]: sign-in failed for card 69544 from 10.42.4.44
3 - Jun  9 16:31:15 desk-01 catalog-auth[3936]: sign-in accepted for card 42384 from 10.42.37.250
4 - Jun  9 16:31:59 desk-01 catalog-auth[3936]: sign-in failed for card 57453 from 10.42.4.44
5 - Jun  9 16:32:50 desk-01 catalog-auth[3936]: sign-in failed for card 53301 from 10.42.235.68
6 - Jun  9 16:33:17 desk-01 catalog-auth[3936]: sign-in accepted for card 72216 from 10.42.4.44
7 - Jun  9 16:33:34 desk-01 catalog-auth[3936]: sign-in accepted for card 88242 from 10.42.4.44
8 - Jun  9 16:34:51 desk-01 catalog-auth[3936]: sign-in failed for card 53301 from 10.42.4.44
9 - Jun  9 16:34:55 desk-01 catalog-auth[3936]: sign-in failed for card 99334 from 10.42.37.250
10 - Jun  9 16:35:01 desk-01 catalog-auth[3936]: sign-in failed for card 47764 from 10.42.37.250
11 - Jun  9 16:35:05 desk-01 catalog-auth[3936]: sign-in failed for card 42384 from 10.42.37.250
12 - Jun  9 16:35:16 desk-01 catalog-auth[3936]: sign-in failed for card 69544 from 10.42.37.250
13 - Jun  9 16:35:36 desk-01 catalog-auth[3936]: sign-in failed for card 57504 from 10.42.4.44
14 - Jun  9 16:35:52 desk-01 catalog-auth[3936]: sign-in failed for card 69544 from 10.42.235.68
15 - Jun  9 16:45:44 desk-01 catalog-auth[3936]: sign-in failed for card 69544 from 10.42.4.44
```

- **A.** `10.42.37.250`: 5 failed sign-ins, password spraying
- **B.** `10.42.37.250`: 4 failed sign-ins, online guessing against one account
- **C.** `10.42.37.250`: 4 failed sign-ins, credential stuffing
- **D.** `10.42.37.250`: 4 failed sign-ins, password spraying

## Problem 3

Which source has the most failed sign-ins from 19:25:00 to 19:29:59 inclusive, how many, and which pattern do they show?

```text
1 - Apr 22 19:15:56 desk-01 catalog-auth[3106]: sign-in failed for card 81227 from 10.42.64.214
2 - Apr 22 19:24:03 desk-01 catalog-auth[3106]: sign-in failed for card 81227 from 10.42.64.214
3 - Apr 22 19:26:50 desk-01 catalog-auth[3106]: sign-in accepted for card 85898 from 10.42.28.72
4 - Apr 22 19:27:06 desk-01 catalog-auth[3106]: sign-in accepted for card 85898 from 10.42.28.72
5 - Apr 22 19:27:14 desk-01 catalog-auth[3106]: sign-in failed for card 81227 from 10.42.28.72 (preset PIN)
6 - Apr 22 19:27:21 desk-01 catalog-auth[3106]: sign-in accepted for card 16164 from 10.42.64.214
7 - Apr 22 19:27:22 desk-01 catalog-auth[3106]: sign-in failed for card 39108 from 10.42.28.72 (preset PIN)
8 - Apr 22 19:27:27 desk-01 catalog-auth[3106]: sign-in failed for card 85898 from 10.42.28.72 (preset PIN)
9 - Apr 22 19:27:30 desk-01 catalog-auth[3106]: sign-in failed for card 87335 from 10.42.28.72 (preset PIN)
10 - Apr 22 19:27:32 desk-01 catalog-auth[3106]: sign-in failed for card 81227 from 10.42.64.214
11 - Apr 22 19:27:35 desk-01 catalog-auth[3106]: sign-in failed for card 10535 from 10.42.28.72 (preset PIN)
12 - Apr 22 19:27:48 desk-01 catalog-auth[3106]: sign-in failed for card 92995 from 10.42.100.54
13 - Apr 22 19:27:59 desk-01 catalog-auth[3106]: sign-in accepted for card 20308 from 10.42.64.214
14 - Apr 22 19:28:14 desk-01 catalog-auth[3106]: sign-in failed for card 87335 from 10.42.100.54
15 - Apr 22 19:29:42 desk-01 catalog-auth[3106]: sign-in failed for card 92995 from 10.42.163.169
16 - Apr 22 19:29:49 desk-01 catalog-auth[3106]: sign-in failed for card 85898 from 10.42.64.214
17 - Apr 22 19:29:50 desk-01 catalog-auth[3106]: sign-in failed for card 39108 from 10.42.163.169
18 - Apr 22 19:35:26 desk-01 catalog-auth[3106]: sign-in failed for card 81227 from 10.42.64.214
19 - Apr 22 19:35:48 desk-01 catalog-auth[3106]: sign-in failed for card 81227 from 10.42.64.214
20 - Apr 22 19:36:57 desk-01 catalog-auth[3106]: sign-in failed for card 81227 from 10.42.64.214
21 - Apr 22 19:40:27 desk-01 catalog-auth[3106]: sign-in failed for card 81227 from 10.42.64.214
```

- **A.** `10.42.28.72`: 7 failed sign-ins, credential stuffing
- **B.** `10.42.28.72`: 5 failed sign-ins, online guessing against one account
- **C.** `10.42.28.72`: 5 failed sign-ins, credential stuffing
- **D.** `10.42.28.72`: 5 failed sign-ins, password spraying

## Problem 4

Which source has the most failed sign-ins from 08:39:00 to 08:48:59 inclusive, how many, and which pattern do they show?

```text
1 - Jun  6 08:36:07 desk-01 catalog-auth[7155]: sign-in failed for card 59047 from 10.42.254.249
2 - Jun  6 08:39:12 desk-01 catalog-auth[7155]: sign-in accepted for card 63647 from 10.42.163.197
3 - Jun  6 08:40:24 desk-01 catalog-auth[7155]: sign-in failed for card 63647 from 10.42.254.249
4 - Jun  6 08:41:46 desk-01 catalog-auth[7155]: sign-in failed for card 63647 from 10.42.254.249
5 - Jun  6 08:41:55 desk-01 catalog-auth[7155]: sign-in failed for card 63647 from 10.42.254.249
6 - Jun  6 08:44:37 desk-01 catalog-auth[7155]: sign-in failed for card 63647 from 10.42.254.249
7 - Jun  6 08:44:48 desk-01 catalog-auth[7155]: sign-in failed for card 63647 from 10.42.254.249
8 - Jun  6 08:46:21 desk-01 catalog-auth[7155]: sign-in failed for card 63647 from 10.42.254.249
9 - Jun  6 08:47:10 desk-01 catalog-auth[7155]: sign-in accepted for card 46336 from 10.42.192.196
10 - Jun  6 08:53:15 desk-01 catalog-auth[7155]: sign-in failed for card 59047 from 10.42.254.249
11 - Jun  6 09:00:28 desk-01 catalog-auth[7155]: sign-in failed for card 59047 from 10.42.254.249
```

- **A.** `10.42.254.249`: 6 failed sign-ins, password spraying
- **B.** `10.42.254.249`: 6 failed sign-ins, credential stuffing
- **C.** `10.42.254.249`: 9 failed sign-ins, online guessing against one account
- **D.** `10.42.254.249`: 6 failed sign-ins, online guessing against one account

## Problem 5

Which source has the most failed sign-ins from 15:31:00 to 15:35:59 inclusive, how many, and which pattern do they show?

```text
1 - Jan 15 15:27:40 desk-01 catalog-auth[1682]: sign-in failed for card 94065 from 10.42.5.66
2 - Jan 15 15:29:28 desk-01 catalog-auth[1682]: sign-in failed for card 94065 from 10.42.5.66
3 - Jan 15 15:32:05 desk-01 catalog-auth[1682]: sign-in accepted for card 81752 from 10.42.121.95
4 - Jan 15 15:32:10 desk-01 catalog-auth[1682]: sign-in failed for card 28640 from 10.42.121.95
5 - Jan 15 15:32:41 desk-01 catalog-auth[1682]: sign-in failed for card 95872 from 10.42.5.66
6 - Jan 15 15:33:07 desk-01 catalog-auth[1682]: sign-in accepted for card 83077 from 10.42.121.95
7 - Jan 15 15:33:11 desk-01 catalog-auth[1682]: sign-in accepted for card 83077 from 10.42.196.120
8 - Jan 15 15:33:24 desk-01 catalog-auth[1682]: sign-in failed for card 23258 from 10.42.196.120
9 - Jan 15 15:34:42 desk-01 catalog-auth[1682]: sign-in failed for card 23258 from 10.42.196.120
10 - Jan 15 15:35:14 desk-01 catalog-auth[1682]: sign-in failed for card 23258 from 10.42.196.120
11 - Jan 15 15:35:16 desk-01 catalog-auth[1682]: sign-in failed for card 65311 from 10.42.5.66
12 - Jan 15 15:35:51 desk-01 catalog-auth[1682]: sign-in failed for card 23258 from 10.42.196.120
13 - Jan 15 15:40:08 desk-01 catalog-auth[1682]: sign-in failed for card 94065 from 10.42.5.66
14 - Jan 15 15:45:15 desk-01 catalog-auth[1682]: sign-in failed for card 94065 from 10.42.5.66
```

- **A.** `10.42.196.120`: 5 failed sign-ins, online guessing against one account
- **B.** `10.42.196.120`: 4 failed sign-ins, online guessing against one account
- **C.** `10.42.196.120`: 4 failed sign-ins, credential stuffing
- **D.** `10.42.196.120`: 4 failed sign-ins, password spraying

## Problem 6

Which source has the most failed sign-ins from 12:04:00 to 12:08:59 inclusive, how many, and which pattern do they show?

```text
1 - Jun 12 11:57:34 desk-01 catalog-auth[5478]: sign-in failed for card 32237 from 10.42.57.6
2 - Jun 12 12:03:04 desk-01 catalog-auth[5478]: sign-in failed for card 32237 from 10.42.57.6
3 - Jun 12 12:04:12 desk-01 catalog-auth[5478]: sign-in failed for card 18782 from 10.42.57.6 (preset PIN)
4 - Jun 12 12:04:32 desk-01 catalog-auth[5478]: sign-in failed for card 83963 from 10.42.173.160
5 - Jun 12 12:05:05 desk-01 catalog-auth[5478]: sign-in failed for card 60538 from 10.42.173.160
6 - Jun 12 12:05:16 desk-01 catalog-auth[5478]: sign-in accepted for card 33902 from 10.42.57.6
7 - Jun 12 12:06:19 desk-01 catalog-auth[5478]: sign-in failed for card 32237 from 10.42.203.154
8 - Jun 12 12:06:37 desk-01 catalog-auth[5478]: sign-in failed for card 71202 from 10.42.207.132 (preset PIN)
9 - Jun 12 12:06:38 desk-01 catalog-auth[5478]: sign-in failed for card 33902 from 10.42.207.132 (preset PIN)
10 - Jun 12 12:06:41 desk-01 catalog-auth[5478]: sign-in failed for card 32237 from 10.42.207.132 (preset PIN)
11 - Jun 12 12:06:51 desk-01 catalog-auth[5478]: sign-in failed for card 71202 from 10.42.207.132 (preset PIN)
12 - Jun 12 12:07:28 desk-01 catalog-auth[5478]: sign-in failed for card 60538 from 10.42.173.160
13 - Jun 12 12:12:57 desk-01 catalog-auth[5478]: sign-in failed for card 32237 from 10.42.57.6
14 - Jun 12 12:20:21 desk-01 catalog-auth[5478]: sign-in failed for card 32237 from 10.42.57.6
```

- **A.** `10.42.207.132`: 4 failed sign-ins, password spraying
- **B.** `10.42.207.132`: 4 failed sign-ins, credential stuffing
- **C.** `10.42.57.6`: 5 failed sign-ins, credential stuffing
- **D.** `10.42.207.132`: 4 failed sign-ins, online guessing against one account

## Problem 7

Which source has the most failed sign-ins from 08:17:00 to 08:26:59 inclusive, how many, and which pattern do they show?

```text
1 - May 21 08:05:35 desk-01 catalog-auth[4268]: sign-in failed for card 13704 from 10.42.199.53
2 - May 21 08:05:49 desk-01 catalog-auth[4268]: sign-in failed for card 13704 from 10.42.199.53
3 - May 21 08:14:54 desk-01 catalog-auth[4268]: sign-in failed for card 13704 from 10.42.199.53
4 - May 21 08:16:45 desk-01 catalog-auth[4268]: sign-in failed for card 13704 from 10.42.199.53
5 - May 21 08:17:38 desk-01 catalog-auth[4268]: sign-in failed for card 30820 from 10.42.16.119 (preset PIN)
6 - May 21 08:17:59 desk-01 catalog-auth[4268]: sign-in failed for card 79269 from 10.42.140.75
7 - May 21 08:18:47 desk-01 catalog-auth[4268]: sign-in failed for card 13864 from 10.42.189.137
8 - May 21 08:19:11 desk-01 catalog-auth[4268]: sign-in failed for card 17053 from 10.42.199.53
9 - May 21 08:19:48 desk-01 catalog-auth[4268]: sign-in failed for card 17053 from 10.42.199.53
10 - May 21 08:20:46 desk-01 catalog-auth[4268]: sign-in failed for card 17053 from 10.42.199.53
11 - May 21 08:21:01 desk-01 catalog-auth[4268]: sign-in failed for card 82472 from 10.42.16.119
12 - May 21 08:21:10 desk-01 catalog-auth[4268]: sign-in failed for card 17053 from 10.42.199.53
13 - May 21 08:21:14 desk-01 catalog-auth[4268]: sign-in failed for card 82472 from 10.42.189.137 (preset PIN)
14 - May 21 08:21:22 desk-01 catalog-auth[4268]: sign-in accepted for card 30820 from 10.42.16.119
15 - May 21 08:21:35 desk-01 catalog-auth[4268]: sign-in failed for card 17053 from 10.42.199.53
16 - May 21 08:22:46 desk-01 catalog-auth[4268]: sign-in failed for card 83935 from 10.42.189.137
17 - May 21 08:23:18 desk-01 catalog-auth[4268]: sign-in failed for card 75169 from 10.42.16.119
18 - May 21 08:23:23 desk-01 catalog-auth[4268]: sign-in failed for card 74431 from 10.42.189.137
19 - May 21 08:30:44 desk-01 catalog-auth[4268]: sign-in failed for card 13704 from 10.42.199.53
20 - May 21 08:35:52 desk-01 catalog-auth[4268]: sign-in failed for card 13704 from 10.42.199.53
```

- **A.** `10.42.199.53`: 5 failed sign-ins, password spraying
- **B.** `10.42.199.53`: 11 failed sign-ins, online guessing against one account
- **C.** `10.42.199.53`: 5 failed sign-ins, credential stuffing
- **D.** `10.42.199.53`: 5 failed sign-ins, online guessing against one account

## Problem 8

Which source has the most failed sign-ins from 15:47:00 to 15:56:59 inclusive, how many, and which pattern do they show?

```text
1 - May 10 15:35:42 desk-01 catalog-auth[7847]: sign-in failed for card 35830 from 10.42.22.2
2 - May 10 15:36:03 desk-01 catalog-auth[7847]: sign-in failed for card 35830 from 10.42.22.2
3 - May 10 15:38:35 desk-01 catalog-auth[7847]: sign-in failed for card 35830 from 10.42.22.2
4 - May 10 15:39:47 desk-01 catalog-auth[7847]: sign-in failed for card 35830 from 10.42.22.2
5 - May 10 15:43:34 desk-01 catalog-auth[7847]: sign-in failed for card 35830 from 10.42.22.2
6 - May 10 15:47:14 desk-01 catalog-auth[7847]: sign-in accepted for card 64976 from 10.42.196.58
7 - May 10 15:47:50 desk-01 catalog-auth[7847]: sign-in failed for card 89614 from 10.42.191.90 (preset PIN)
8 - May 10 15:48:10 desk-01 catalog-auth[7847]: sign-in failed for card 20166 from 10.42.196.184
9 - May 10 15:48:27 desk-01 catalog-auth[7847]: sign-in accepted for card 89773 from 10.42.196.184
10 - May 10 15:48:32 desk-01 catalog-auth[7847]: sign-in failed for card 64976 from 10.42.196.58
11 - May 10 15:48:58 desk-01 catalog-auth[7847]: sign-in failed for card 64976 from 10.42.196.58
12 - May 10 15:49:47 desk-01 catalog-auth[7847]: sign-in failed for card 36338 from 10.42.196.184
13 - May 10 15:49:56 desk-01 catalog-auth[7847]: sign-in failed for card 93091 from 10.42.191.90
14 - May 10 15:50:01 desk-01 catalog-auth[7847]: sign-in failed for card 64976 from 10.42.196.58
15 - May 10 15:50:18 desk-01 catalog-auth[7847]: sign-in failed for card 28875 from 10.42.196.184
16 - May 10 15:50:40 desk-01 catalog-auth[7847]: sign-in failed for card 20166 from 10.42.196.184
17 - May 10 15:51:03 desk-01 catalog-auth[7847]: sign-in failed for card 54545 from 10.42.22.2
18 - May 10 15:51:13 desk-01 catalog-auth[7847]: sign-in failed for card 23489 from 10.42.191.90
19 - May 10 15:52:35 desk-01 catalog-auth[7847]: sign-in failed for card 64976 from 10.42.196.58
20 - May 10 15:53:12 desk-01 catalog-auth[7847]: sign-in failed for card 64976 from 10.42.196.58
21 - May 10 15:53:53 desk-01 catalog-auth[7847]: sign-in failed for card 22117 from 10.42.196.184
22 - May 10 15:54:04 desk-01 catalog-auth[7847]: sign-in failed for card 89773 from 10.42.196.184
23 - May 10 15:54:24 desk-01 catalog-auth[7847]: sign-in accepted for card 35830 from 10.42.196.58
24 - May 10 15:54:54 desk-01 catalog-auth[7847]: sign-in failed for card 64976 from 10.42.196.58
25 - May 10 15:56:35 desk-01 catalog-auth[7847]: sign-in failed for card 64976 from 10.42.196.58
26 - May 10 15:59:14 desk-01 catalog-auth[7847]: sign-in failed for card 35830 from 10.42.22.2
27 - May 10 16:05:39 desk-01 catalog-auth[7847]: sign-in failed for card 35830 from 10.42.22.2
28 - May 10 16:05:47 desk-01 catalog-auth[7847]: sign-in failed for card 35830 from 10.42.22.2
```

- **A.** `10.42.196.58`: 7 failed sign-ins, password spraying
- **B.** `10.42.196.58`: 9 failed sign-ins, online guessing against one account
- **C.** `10.42.196.58`: 7 failed sign-ins, online guessing against one account
- **D.** `10.42.196.58`: 7 failed sign-ins, credential stuffing

## Problem 9

Which source has the most failed sign-ins from 13:21:00 to 13:25:59 inclusive, how many, and which pattern do they show?

```text
1 - Aug 17 13:09:30 desk-01 catalog-auth[4941]: sign-in failed for card 70628 from 10.42.53.61
2 - Aug 17 13:12:37 desk-01 catalog-auth[4941]: sign-in failed for card 70628 from 10.42.53.61
3 - Aug 17 13:17:58 desk-01 catalog-auth[4941]: sign-in failed for card 70628 from 10.42.53.61
4 - Aug 17 13:21:46 desk-01 catalog-auth[4941]: sign-in failed for card 77385 from 10.42.53.61
5 - Aug 17 13:22:12 desk-01 catalog-auth[4941]: sign-in accepted for card 34706 from 10.42.82.163
6 - Aug 17 13:22:47 desk-01 catalog-auth[4941]: sign-in failed for card 70628 from 10.42.53.61 (preset PIN)
7 - Aug 17 13:23:37 desk-01 catalog-auth[4941]: sign-in failed for card 23673 from 10.42.82.163
8 - Aug 17 13:23:46 desk-01 catalog-auth[4941]: sign-in failed for card 61568 from 10.42.82.163
9 - Aug 17 13:23:49 desk-01 catalog-auth[4941]: sign-in failed for card 52073 from 10.42.82.163
10 - Aug 17 13:23:51 desk-01 catalog-auth[4941]: sign-in failed for card 70628 from 10.42.82.163
11 - Aug 17 13:24:10 desk-01 catalog-auth[4941]: sign-in accepted for card 65351 from 10.42.179.153
12 - Aug 17 13:24:12 desk-01 catalog-auth[4941]: sign-in failed for card 34706 from 10.42.53.61
13 - Aug 17 13:24:17 desk-01 catalog-auth[4941]: sign-in accepted for card 52073 from 10.42.82.163
14 - Aug 17 13:25:10 desk-01 catalog-auth[4941]: sign-in accepted for card 77385 from 10.42.53.61
15 - Aug 17 13:25:18 desk-01 catalog-auth[4941]: sign-in failed for card 52073 from 10.42.179.153
16 - Aug 17 13:36:02 desk-01 catalog-auth[4941]: sign-in failed for card 70628 from 10.42.53.61
```

- **A.** `10.42.82.163`: 6 failed sign-ins, password spraying
- **B.** `10.42.82.163`: 4 failed sign-ins, password spraying
- **C.** `10.42.82.163`: 4 failed sign-ins, online guessing against one account
- **D.** `10.42.82.163`: 4 failed sign-ins, credential stuffing

## Problem 10

Which source has the most failed sign-ins from 08:00:00 to 08:09:59 inclusive, how many, and which pattern do they show?

```text
1 - Nov 20 08:00:19 desk-01 catalog-auth[6750]: sign-in accepted for card 22645 from 10.42.39.50
2 - Nov 20 08:00:32 desk-01 catalog-auth[6750]: sign-in failed for card 74552 from 10.42.13.219
3 - Nov 20 08:00:37 desk-01 catalog-auth[6750]: sign-in failed for card 22393 from 10.42.172.234
4 - Nov 20 08:01:33 desk-01 catalog-auth[6750]: sign-in failed for card 81984 from 10.42.12.116
5 - Nov 20 08:01:55 desk-01 catalog-auth[6750]: sign-in failed for card 22645 from 10.42.39.50
6 - Nov 20 08:02:20 desk-01 catalog-auth[6750]: sign-in failed for card 91398 from 10.42.13.219
7 - Nov 20 08:04:52 desk-01 catalog-auth[6750]: sign-in failed for card 49433 from 10.42.13.219
8 - Nov 20 08:05:16 desk-01 catalog-auth[6750]: sign-in failed for card 55312 from 10.42.12.116
9 - Nov 20 08:07:01 desk-01 catalog-auth[6750]: sign-in accepted for card 81984 from 10.42.172.234
10 - Nov 20 08:07:10 desk-01 catalog-auth[6750]: sign-in failed for card 22393 from 10.42.172.234
11 - Nov 20 08:07:27 desk-01 catalog-auth[6750]: sign-in failed for card 63146 from 10.42.12.116
12 - Nov 20 08:08:32 desk-01 catalog-auth[6750]: sign-in failed for card 91398 from 10.42.39.50 (preset PIN)
13 - Nov 20 08:09:06 desk-01 catalog-auth[6750]: sign-in failed for card 22393 from 10.42.172.234
14 - Nov 20 08:09:32 desk-01 catalog-auth[6750]: sign-in failed for card 22393 from 10.42.172.234
15 - Nov 20 08:11:13 desk-01 catalog-auth[6750]: sign-in failed for card 76513 from 10.42.39.50
16 - Nov 20 08:15:48 desk-01 catalog-auth[6750]: sign-in failed for card 76513 from 10.42.39.50
```

- **A.** `10.42.172.234`: 4 failed sign-ins, online guessing against one account
- **B.** `10.42.172.234`: 5 failed sign-ins, online guessing against one account
- **C.** `10.42.172.234`: 4 failed sign-ins, credential stuffing
- **D.** `10.42.172.234`: 4 failed sign-ins, password spraying

## Problem 11

Which source has the most failed sign-ins from 17:08:00 to 17:17:59 inclusive, how many, and which pattern do they show?

```text
1 - Jul 26 17:07:35 desk-01 catalog-auth[3886]: sign-in failed for card 49830 from 10.42.45.190
2 - Jul 26 17:08:29 desk-01 catalog-auth[3886]: sign-in failed for card 49258 from 10.42.210.14 (preset PIN)
3 - Jul 26 17:08:34 desk-01 catalog-auth[3886]: sign-in failed for card 41243 from 10.42.210.14 (preset PIN)
4 - Jul 26 17:08:46 desk-01 catalog-auth[3886]: sign-in failed for card 90172 from 10.42.210.14 (preset PIN)
5 - Jul 26 17:08:49 desk-01 catalog-auth[3886]: sign-in failed for card 41243 from 10.42.210.14 (preset PIN)
6 - Jul 26 17:08:59 desk-01 catalog-auth[3886]: sign-in failed for card 92591 from 10.42.210.14 (preset PIN)
7 - Jul 26 17:11:16 desk-01 catalog-auth[3886]: sign-in failed for card 49258 from 10.42.221.171
8 - Jul 26 17:12:59 desk-01 catalog-auth[3886]: sign-in accepted for card 18997 from 10.42.221.171
9 - Jul 26 17:14:13 desk-01 catalog-auth[3886]: sign-in failed for card 92591 from 10.42.75.110
10 - Jul 26 17:15:29 desk-01 catalog-auth[3886]: sign-in failed for card 49258 from 10.42.45.190 (preset PIN)
11 - Jul 26 17:16:32 desk-01 catalog-auth[3886]: sign-in failed for card 70771 from 10.42.221.171 (preset PIN)
12 - Jul 26 17:16:39 desk-01 catalog-auth[3886]: sign-in accepted for card 41243 from 10.42.210.14
13 - Jul 26 17:22:23 desk-01 catalog-auth[3886]: sign-in failed for card 49830 from 10.42.45.190
14 - Jul 26 17:25:06 desk-01 catalog-auth[3886]: sign-in failed for card 49830 from 10.42.45.190
15 - Jul 26 17:25:22 desk-01 catalog-auth[3886]: sign-in failed for card 49830 from 10.42.45.190
```

- **A.** `10.42.210.14`: 5 failed sign-ins, credential stuffing
- **B.** `10.42.210.14`: 6 failed sign-ins, credential stuffing
- **C.** `10.42.210.14`: 5 failed sign-ins, password spraying
- **D.** `10.42.210.14`: 5 failed sign-ins, online guessing against one account

## Problem 12

Which source has the most failed sign-ins from 10:13:00 to 10:22:59 inclusive, how many, and which pattern do they show?

```text
1 - Apr 24 10:10:37 desk-01 catalog-auth[5070]: sign-in failed for card 12525 from 10.42.73.41
2 - Apr 24 10:12:25 desk-01 catalog-auth[5070]: sign-in failed for card 12525 from 10.42.73.41
3 - Apr 24 10:14:44 desk-01 catalog-auth[5070]: sign-in failed for card 17693 from 10.42.149.186
4 - Apr 24 10:14:50 desk-01 catalog-auth[5070]: sign-in failed for card 27196 from 10.42.149.186
5 - Apr 24 10:14:51 desk-01 catalog-auth[5070]: sign-in failed for card 19892 from 10.42.149.186
6 - Apr 24 10:15:02 desk-01 catalog-auth[5070]: sign-in failed for card 12525 from 10.42.149.186
7 - Apr 24 10:16:07 desk-01 catalog-auth[5070]: sign-in failed for card 81623 from 10.42.178.220
8 - Apr 24 10:17:21 desk-01 catalog-auth[5070]: sign-in accepted for card 17693 from 10.42.149.186
9 - Apr 24 10:18:46 desk-01 catalog-auth[5070]: sign-in accepted for card 19892 from 10.42.183.90
10 - Apr 24 10:19:14 desk-01 catalog-auth[5070]: sign-in failed for card 81623 from 10.42.178.220 (preset PIN)
11 - Apr 24 10:22:16 desk-01 catalog-auth[5070]: sign-in failed for card 17693 from 10.42.73.41
12 - Apr 24 10:22:26 desk-01 catalog-auth[5070]: sign-in failed for card 33670 from 10.42.73.41 (preset PIN)
13 - Apr 24 10:22:54 desk-01 catalog-auth[5070]: sign-in failed for card 19605 from 10.42.73.41
14 - Apr 24 10:23:49 desk-01 catalog-auth[5070]: sign-in failed for card 12525 from 10.42.73.41
15 - Apr 24 10:30:39 desk-01 catalog-auth[5070]: sign-in failed for card 12525 from 10.42.73.41
16 - Apr 24 10:33:10 desk-01 catalog-auth[5070]: sign-in failed for card 12525 from 10.42.73.41
```

- **A.** `10.42.149.186`: 4 failed sign-ins, online guessing against one account
- **B.** `10.42.149.186`: 5 failed sign-ins, password spraying
- **C.** `10.42.149.186`: 4 failed sign-ins, password spraying
- **D.** `10.42.149.186`: 4 failed sign-ins, credential stuffing
