# Gate #65 — Fable blind answers (sealed before any key, answers file or item YAML was opened)

Reviewed commit: 6c353d403c98f8375ba8ba01e853d89cb01d2e6c
Inputs read before sealing: the 24 topic worksheet.md student sheets and ten generated student sheets (chmod 08, keyspace 08, login-window 08, packet-trace 08, request-class 08, rule-swap 08, file-access 14, key-exchange 32, numeric-to-string 18, string-to-numeric 55). Where a kind has no Set 08, the eighth set in the study index listing order was used.

## Topic drills (85 items)
1.1 Q1 B | Q2 A | Q3 D
1.2 Q1 C | Q2 B | Q3 D
1.3 Q1 A | Q2 C | Q3 B
1.4 Q1 C | Q2 A | Q3 D
1.5 Q1 B | Q2 A | Q3 C
2.1 Q1 D | Q2 A | Q3 B | Q4 C
2.2 Q1 D | Q2 B | Q3 C
2.3 Q1 B | Q2 A | Q3 D
2.4 Q1 A | Q2 D | Q3 C
3.1 Q1 C | Q2 B | Q3 D
3.2 Q1 C | Q2 A | Q3 B
3.3 Q1 D | Q2 C | Q3 A
3.4 Q1 B | Q2 C | Q3 A | Q4 D
3.5 Q1 A | Q2 B | Q3 D | Q4 C
4.1 Q1 B | Q2 D | Q3 B | Q4 A
4.2 Q1 C | Q2 B | Q3 D | Q4 C
4.3 Q1 A | Q2 C | Q3 A | Q4 D
4.4 Q1 D | Q2 B | Q3 C | Q4 A
5.1 Q1 C | Q2 A | Q3 D | Q4 B
5.2 Q1 B | Q2 D | Q3 A | Q4 A
5.3 Q1 D | Q2 C | Q3 B | Q4 C
5.4 Q1 A | Q2 B | Q3 C | Q4 D
5.5 Q1 B | Q2 A | Q3 D | Q4 B
5.6 Q1 C | Q2 D | Q3 C | Q4 A

## chmod set 08
1 -r-xr--r-- ; owner, group, other
2 -rw------x ; owner, group, other
3 -r-x-wxr-x ; owner, group, other
4 -r-x---r-- ; group, other
5 -rw------- ; group
6 -rwxrwxrw- ; owner, group
7 -rw--wxrw- ; group, other
8 --wx--x--- ; owner, group
9 -r-x------ ; owner, group, other
10 -rw-rw---- ; group, other
11 --w------- ; owner, group, other
12 --w-r-xr-x ; owner, group
## keyspace set 08
1 add 3 bits ; new length 57
2 2^179
3 B larger ; factor 32
4 2^219
5 add 1 bit ; new length 114
6 add 11 bits ; new length 161
7 2^38
8 2^157
9 2^207
10 add 15 bits ; new length 198
11 2^221
12 A larger ; factor 1024
## numeric-to-string set 18
1 -wxrw--wx
2 -wxr-xr-x
3 rw--w-r-x
4 -w---xr-x
5 ---rwx-w-
6 r-----rw-
7 rw-r-xr-x
8 r-x-wxrw-
9 -w----r--
10 --x---rw-
11 rw-r-----
12 -wx---rwx
## string-to-numeric set 55
1 351
2 551
3 302
4 030
5 252
6 320
7 522
8 513
9 345
10 175
11 207
12 050
## file-access set 14
1 group ; read
2 group ; write
3 owner, other
4 owner, group
5 owner ; read, write
6 owner ; write
7 owner ; read, write
8 group, other
9 group ; write, execute
10 other
11 owner ; read
12 other ; read, write
## key-exchange set 32  (line 1 enc/dec ; line 2 enc/dec)
1 shared / shared ; F public / F private
2 shared / shared ; E public / E private
3 K public / K private ; shared / shared
4 shared / shared ; D public / D private
5 H public / H private ; A public / A private
6 H public / H private ; shared / shared
7 D public / D private ; shared / shared
8 shared / shared ; G public / G private
9 shared / shared ; L public / L private
10 shared / shared ; C public / C private
11 D public / D private ; I public / I private
12 H public / H private ; shared / shared
## request-class set 08
1 SQL injection
2 buffer overflow
3 directory traversal
4 SQL injection   (blind note: keyword IN plus a double-quote token; answered on the reading that any quote token beside a keyword counts)
5 buffer overflow
6 SQL injection
7 buffer overflow
8 SQL injection
9 no indicator
10 buffer overflow
11 directory traversal
12 SQL injection
## packet-trace set 08
1 rule 3 ; Deny
2 rule 3 ; Allow
3 rule 3 ; Deny
4 rule 30 ; Allow
5 rule 20 ; Allow
6 rule 20 ; Allow
7 rule 4 ; Allow
8 rule 30 ; Deny
9 rule 3 ; Allow
10 rule 3 ; Allow
11 rule 20 ; Allow
12 rule 40 ; Deny
## rule-swap set 08
1 20 <-> 50 ; Deny
2 10 <-> 50 ; Allow
3 20 <-> 40 ; Deny
4 1 <-> 5 ; Allow
5 1 <-> 4 ; Allow
6 3 <-> 5 ; Allow
7 1 <-> 4 ; Deny
8 1 <-> 3 ; Deny
9 1 <-> 4 ; Deny
10 10 <-> 30 ; Allow
11 2 <-> 4 ; Deny
12 10 <-> 50 ; Allow
## login-window set 08  (counts in order of first counted failure ; busiest ; pattern)
1 172.25.8.177=6, 172.25.8.111=7 ; busiest 172.25.8.111 ; password spraying
2 10.42.6.83=7, 10.42.6.11=6 ; busiest 10.42.6.83 ; online guessing
3 172.25.231.27=6, 172.25.231.30=4 ; busiest 172.25.231.27 ; online guessing
4 172.25.135.151=6, 172.25.135.73=5 ; busiest 172.25.135.151 ; online guessing
5 10.42.204.213=6, 10.42.204.158=4 ; busiest 10.42.204.213 ; credential stuffing
6 10.42.94.131=6, 10.42.94.7=4 ; busiest 10.42.94.131 ; online guessing
7 10.42.141.113=7, 10.42.141.36=5 ; busiest 10.42.141.113 ; online guessing
8 10.42.72.10=6, 10.42.72.85=4 ; busiest 10.42.72.10 ; password spraying
9 172.25.170.147=7, 172.25.170.13=6 ; busiest 172.25.170.147 ; password spraying
10 172.25.193.86=5, 172.25.193.113=4 ; busiest 172.25.193.86 ; insufficient evidence
11 172.25.168.170=5, 172.25.168.109=6 ; busiest 172.25.168.109 ; password spraying
12 10.42.19.92=6, 10.42.19.231=5 ; busiest 10.42.19.92 ; insufficient evidence
