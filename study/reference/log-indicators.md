---
unit: "2-5"
title: Log indicators quick reference
topics: ["2.4", "3.5", "4.4", "5.6"]
---

# Log indicators quick reference [coverage: LO-2.4.C, LO-3.5.E, LO-4.4.A, LO-4.4.D, LO-5.6.A, LO-5.6.E]

For each attack that the course says can be spotted in logs, this page gives the evidence pattern, a short annotated excerpt, what the pattern is often confused with, and what the log cannot tell you. The detection approaches and tools are compared in two tables at the end.

Every excerpt is invented for practice. All of them belong to the practice scenario of the Pinecross Library: every address is inside `10.42.0.0/16`, the only machine named is the front-desk computer `desk-01` (which also hosts the library catalogue), and the only staff account named is `mvale`. Library patrons sign in to the catalogue with numbered library cards, so card numbers stand in for patron accounts.

## How to read the excerpts [coverage: EK-3.5.A.1, EK-4.4.A.1, EK-4.4.A.3]

Each excerpt uses one of the log layouts the practice exams use. The layout name is written after the excerpt's opening fence. Rows that carry a number at the start (`3 - ...`) are cited as "row 3" in the notes.

| Layout | Source | One row holds |
|---|---|---|
| `web_log_combined` | A web server's access log | Row number, client address, two identity fields (usually `-`), time stamp, the quoted request, status code, response size in bytes, referring page, browser name |
| `system_log` | An operating system or application log | Row number, month, day, time, host, program and process number, message |
| `auth_log` | The authentication log | The same layout as `system_log`, for sign-in and permission events |
| `firewall_log` | A host firewall's log | Row number, time, host, the verdict (`BLOCK` or `ALLOW`), interfaces, source and destination address, protocol, port, and an optional flag such as `SYN` (the first packet of a new connection) |
| `arp_log` | ARP replies seen on the local network | Date, time, and an address claim: "IP address is at MAC address" |
| `digests` | A list of file digests | File name and its digest, grouped by hash function |

Log files come from firewalls, servers, switches, routers and end-user machines, and they are the raw material that automated detection tools analyze. System logs record login attempts, downloads, user activity, processes and settings, which lets an investigator reconstruct what happened before and during an incident. Authentication logs record every sign-in attempt.

## Web application attacks [coverage: LO-5.6.E, EK-5.1.B.1, EK-5.1.B.9]

A web server's access log records each request: who asked (client address), when, for what (the request line, including any query string after `?`), and how the server answered (status code and size). Most web application attacks put unexpected text into a field that should hold ordinary data, so the request line is where to look. Browsers usually percent-encode special characters, so decode before judging: `%27` is a single quote, `%22` a double quote, `%3C` and `%3E` are `<` and `>`, `%2f` is `/`, and `+` in a query string is a space.

### SQL injection [coverage: EK-5.6.E.1, EK-5.1.B.2, EK-5.1.B.3, EK-5.1.B.4, EK-5.5.B.1]

**Evidence pattern.** A field meant for data (a search term, an item number) contains SQL control characters or SQL structure: single or double quotes, an always-true test such as `OR 1=1`, the comment marker `--` that tells the database to ignore the rest of the query, or SQL keywords such as `WHERE`, `IN` and `FROM`, often in capitals. Capital letters are the course's rule of thumb for log review, not a rule of SQL: the database accepts keywords in any case.

```text log:web_log_combined
1 - 10.42.3.22 - - [04/Mar/2026:10:02:11 +0000] "GET /catalog/search?title=river+atlas HTTP/1.1" 200 4120 "-" "ShelfReader/3.1"
2 - 10.42.3.22 - - [04/Mar/2026:10:02:30 +0000] "GET /catalog/search?title=the+gardener's+year HTTP/1.1" 200 3877 "-" "ShelfReader/3.1"
3 - 10.42.200.17 - - [04/Mar/2026:10:02:40 +0000] "GET /catalog/search?title=x'+OR+1=1+-- HTTP/1.1" 200 98211 "-" "ShelfReader/3.1"
4 - 10.42.200.17 - - [04/Mar/2026:10:02:52 +0000] "GET /catalog/item?id=7+OR+1=1 HTTP/1.1" 500 312 "-" "ShelfReader/3.1"
5 - 10.42.200.17 - - [04/Mar/2026:10:03:05 +0000] "GET /catalog/search?author=%27+OR+%271%27=%271 HTTP/1.1" 200 97480 "-" "ShelfReader/3.1"
6 - 10.42.200.17 - - [04/Mar/2026:10:03:19 +0000] "GET /catalog/item?id=7+AND+card+IN+(SELECT+card+FROM+fines+WHERE+paid=0) HTTP/1.1" 500 312 "-" "ShelfReader/3.1"
```

- Row 1 is an ordinary title search.
- Row 2 contains a quote, but only as an apostrophe in a book title. There is no operator, comment marker or keyword, so a quote alone is not an indicator.
- Row 3: the quote closes the title field, `OR 1=1` is always true, and `--` comments out the rest of the query. The response is about 24 times larger than row 1's, which suggests many records came back.
- Row 4: a number field needs no quote; `OR 1=1` is appended directly to the item number. A `500` (server error) means the query broke, not that the site is safe.
- Row 5 is the same always-true trick, percent-encoded: decoded, it reads `' OR '1'='1`.
- Row 6 shows capitalized SQL keywords (`AND`, `IN`, `SELECT`, `FROM`, `WHERE`) inside an item number field.
- All attack rows come from one client within half a minute.

**Often confused with.** Apostrophes in names and titles (row 2); everyday words such as "from" or "in" in a search ("maps from 1890"); a search for a book about databases that contains SQL words. The test is whether the field's text would change the structure of a query: an operator, a comment marker, or a run of keywords in a field that should hold a plain value.

**What the log cannot show.** Whether the injection worked and what data left. A `200` and a large response hint at it, but the access log does not record the response content. It also cannot show input sent in the body of a `POST` request, which access logs do not record; the application's own log or the database's log is needed for that.

### Cross-site scripting (XSS) [coverage: EK-5.6.E.2, EK-5.1.B.5, EK-5.1.B.6]

**Evidence pattern.** A script tag, `<script>`, appears in logged user input: in a query string (reflected XSS, Type I, delivered by a link the victim clicks) or in content the site stores and shows to later visitors (stored XSS, Type II, such as a comment, forum post or guestbook entry).

Reflected, in the access log:

```text log:web_log_combined
1 - 10.42.200.17 - - [04/Mar/2026:11:20:03 +0000] "GET /catalog/search?title=<script>alert(1)</script> HTTP/1.1" 200 2210 "-" "ShelfReader/3.1"
2 - 10.42.3.22 - - [04/Mar/2026:11:24:47 +0000] "GET /catalog/search?title=%3Cscript%3Ealert(1)%3C/script%3E HTTP/1.1" 200 2210 "https://pinecross.test/news" "ShelfReader/3.1"
3 - 10.42.3.22 - - [04/Mar/2026:11:24:48 +0000] "GET /static/menu.js HTTP/1.1" 200 5120 "https://pinecross.test/catalog/search" "ShelfReader/3.1"
```

- Row 1: a script tag in the title field. The adversary is testing whether the search page echoes the tag back.
- Row 2: the same tag, percent-encoded, now requested by a different client (a patron) who arrived from a link on another page. This is the reflected pattern: the code travels in a link the victim follows.
- Row 3 is normal. Pages load script files all the time; a request for a `.js` file is not XSS. The indicator is a script tag inside a field meant for data.

Stored, in the guestbook application's log on `desk-01`:

```text log:system_log
1 - Mar  4 12:05:31 desk-01 guestbook[2231]: new entry from 10.42.200.17: Lovely reading room!
2 - Mar  4 12:06:02 desk-01 guestbook[2231]: new entry from 10.42.200.17: Thanks <script>alert(2)</script>
3 - Mar  4 12:40:15 desk-01 guestbook[2231]: page shown to 10.42.3.22 with 2 entries
4 - Mar  4 13:02:44 desk-01 guestbook[2231]: page shown to 10.42.3.31 with 2 entries
```

- Row 2 stores a script tag in a guestbook entry.
- Rows 3 and 4: every later visitor who views the page receives that entry, which is why stored XSS can affect many people from one submission.

**Often confused with.** Requests for ordinary script files (row 3 of the access log); harmless formatting such as `<b>` in text where the site allows it; the word "script" in a search ("film script").

**What the log cannot show.** Whether a visitor's browser actually ran the code, or what the code took (it runs in the browser, which the server does not log). The submission of a stored entry is usually a `POST`, whose body the access log does not record, so stored XSS may only appear in the application's log.

### Buffer overflow attempt [coverage: EK-5.6.E.3, EK-5.1.B.7, EK-5.1.B.8]

**Evidence pattern.** A request far larger than normal: an overlong URL, query string, cookie or whole request, often padded with one repeated character, sometimes followed by the application crashing or restarting.

```text log:web_log_combined
1 - 10.42.3.22 - - [04/Mar/2026:14:10:09 +0000] "GET /catalog/search?title=river+atlas HTTP/1.1" 200 4120 "-" "ShelfReader/3.1"
2 - 10.42.200.17 - - [04/Mar/2026:14:10:31 +0000] "GET /catalog/search?title=AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA HTTP/1.1" 500 0 "-" "ShelfReader/3.1"
```

```text log:system_log
1 - Mar  4 14:10:31 desk-01 catalog[4120]: worker exited on signal 11 (segmentation fault)
2 - Mar  4 14:10:32 desk-01 systemd[1]: Started catalog.
```

- Access log row 2: the title field holds 240 copies of the letter `A`, against 11 characters for the ordinary search in row 1. The server answered `500` with no content.
- System log rows 1 and 2: in the same second, the catalogue program crashed with a memory error and was restarted. An oversized input followed by a crash is the classic sign that a fixed-size buffer was overrun.

**Often confused with.** Long but legitimate requests, such as searches with many filters or links that carry long tracking codes; large file uploads (which travel in the request body, not the URL); crashes from ordinary bugs. The tell is filler characters and a length far beyond anything normal, especially when a crash follows.

**What the log cannot show.** Whether the overflow ran the adversary's code or only crashed the program. A combined access log records the URL and query string but not cookies or the full request size; a server that logs those separately is needed to see an oversized cookie. Some servers also cut very long log lines short.

### Directory traversal [coverage: EK-5.6.E.4, EK-5.1.B.10, EK-5.5.B.2]

**Evidence pattern.** A literal `../` segment in a logged `GET` path. Each `../` means "one directory up", so a request that starts in the site's image folder can climb out of the website entirely.

```text log:web_log_combined
1 - 10.42.3.22 - - [04/Mar/2026:15:30:12 +0000] "GET /images/cover-0412.jpg HTTP/1.1" 200 48211 "-" "ShelfReader/3.1"
2 - 10.42.200.17 - - [04/Mar/2026:15:30:40 +0000] "GET /images/../../../etc/passwd HTTP/1.1" 200 1873 "-" "ShelfReader/3.1"
3 - 10.42.200.17 - - [04/Mar/2026:15:30:52 +0000] "GET /images/..%2f..%2f..%2fetc/shadow HTTP/1.1" 403 0 "-" "ShelfReader/3.1"
```

- Row 1 is a normal image request. On this server `/images/` is the folder `/var/www/images/`.
- Row 2: from `/var/www/images/`, three `../` steps climb to `/var/www/`, then `/var/`, then the top of the file system, so the request points at `/etc/passwd`, the file that lists the computer's accounts. The `200` and a size of a couple of kilobytes, very different from an image, suggest the file was sent.
- Row 3: the same climb with the slashes percent-encoded (`%2f`), aimed at a file of password hashes. The server refused (`403`).

**Often confused with.** Two dots that are not a whole path segment, such as an ellipsis in a search term. Normal links rarely contain `../` in a logged request, because browsers resolve relative links before sending them.

**What the log cannot show.** The content that was returned; only the status and size hint at it. A search for the literal text `../` misses encoded forms such as row 3, and traversal attempts placed in a request body or cookie do not appear in the access log at all.

## Data and file access [coverage: LO-5.6.A, LO-5.6.B, LO-5.6.C]

Accounting records who accessed which data, and when. Unusual opens, moves, deletions or copies stand out against a user's normal pattern.

### Unusual access to stored data [coverage: EK-5.6.A.1, EK-5.6.B.2, EK-5.6.B.3]

**Evidence pattern.** Access to files a user seldom touches, at unusual hours, from an unusual place or device, or actions such as bulk copies, moves or deletions.

```text log:system_log
1 - Mar  5 09:31:07 desk-01 file-audit[901]: user=mvale action=open path=/srv/share/circulation/holds.csv
2 - Mar  5 09:44:52 desk-01 file-audit[901]: user=mvale action=open path=/srv/share/circulation/returns.csv
3 - Mar  6 02:14:20 desk-01 file-audit[901]: user=mvale action=open path=/srv/share/staff/payroll-2026.csv
4 - Mar  6 02:14:58 desk-01 file-audit[901]: user=mvale action=copy path=/srv/share/staff/payroll-2026.csv dest=/media/usb0/payroll-2026.csv
5 - Mar  6 02:15:30 desk-01 file-audit[901]: user=mvale action=delete path=/srv/share/staff/payroll-2026.csv
```

- Rows 1 and 2 are this account's normal work: circulation files during opening hours.
- Rows 3 to 5: at 2 a.m. the same account opens a payroll file it does not normally use, copies it to a removable drive, then deletes the original. Unusual time, unusual file and unusual actions together.

**Often confused with.** Legitimate late work; scheduled backup or archive jobs that copy many files at night (they repeat on a schedule under a service account); a manager covering for a colleague.

**What the log cannot show.** Whether the person at the keyboard was really the account holder (a stolen password looks the same); what happened to the copy afterwards; data read on screen by someone already allowed to open it. Records an adversary deletes or edits to hide their tracks are also gone from the log, which is why missing time ranges are themselves worth noticing.

### Decoy file opened [coverage: EK-5.6.A.2, EK-5.6.C.1, EK-5.6.C.2, EK-5.6.C.3]

**Evidence pattern.** Any interaction with a decoy file (a file made to look valuable, such as card details, personal information or passwords, that no routine work needs). It can raise an alert almost immediately.

```text log:system_log
1 - Mar  6 02:16:44 desk-01 file-audit[901]: ALERT decoy file opened user=mvale path=/srv/share/finance/card-numbers-backup.csv
```

- Row 1: no job needs this file, so opening it at all is the indicator, and the alert arrives while the activity is still going on.

**Often confused with.** Automated tools that touch every file, such as an indexer or a malware scanner, which can trip the alert without any intent.

**What the log cannot show.** Anything an adversary does without touching the decoy. A decoy catches only activity that reaches it.

### Changed file digest [coverage: EK-5.6.A.3, EK-5.6.D.3]

**Evidence pattern.** A digest that differs from the recorded baseline. These rows use the same two files as the hashing examples in the cryptography reference, so the values can be reproduced.

Baseline, SHA-256:

```text log:digests
testfile - f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867
empty - e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
```

Current, SHA-256:

```text log:digests
testfile - 924066d62f3a26724f315b2130b8b1eaace9492e2ee455346a46e290559cb1c6
empty - e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
```

- `testfile` changed between the two measurements; `empty` did not.

**Often confused with.** Approved edits and software updates, which change digests too; digests made with a different hash function, which never match and cannot be compared.

**What the log cannot show.** Who changed the file, when, or whether the change was malicious. A matching digest does not show that nobody read or copied the file, because disclosure changes nothing in it. A digest check finds changes only when it is run, after the event.

## Authentication attacks [coverage: LO-4.4.A, LO-4.4.D, EK-4.4.A.2]

Authentication and access logs show repeated failures, sign-ins at unusual times or places, attempts to reach sensitive data without approval, and efforts to gain higher privileges. Each pattern below is an indicator of compromise: an observation that suggests an intrusion.

### Repeated guessing at one account [coverage: EK-4.4.D.1, EK-4.4.A.6, EK-4.2.B.2]

**Evidence pattern.** Many failed sign-ins for one account in a short time, often followed by a success.

```text log:auth_log
1 - Mar  4 21:40:01 desk-01 sshd[7310]: Failed password for mvale from 10.42.200.17 port 50112 ssh2
2 - Mar  4 21:40:02 desk-01 sshd[7310]: Failed password for mvale from 10.42.200.17 port 50112 ssh2
3 - Mar  4 21:40:03 desk-01 sshd[7310]: Failed password for mvale from 10.42.200.17 port 50112 ssh2
4 - Mar  4 21:40:05 desk-01 sshd[7312]: Failed password for mvale from 10.42.200.17 port 50126 ssh2
5 - Mar  4 21:40:06 desk-01 sshd[7312]: Failed password for mvale from 10.42.200.17 port 50126 ssh2
6 - Mar  4 21:40:07 desk-01 sshd[7314]: Accepted password for mvale from 10.42.200.17 port 50140 ssh2
```

- Rows 1 to 5: five failures for one account from one address in six seconds, faster than a person types.
- Row 6: a success from the same address straight afterwards. Treat the account as compromised.

**Often confused with.** A user who has forgotten or mistyped a password: a few failures spread over minutes, from the user's usual computer, then a success.

**What the log cannot show.** Guesses made offline against stolen password digests; those never reach the service. If a database of password digests is stolen, every password in it must be treated as exposed and every affected account reset.

### Sign-in with a stolen password [coverage: EK-4.4.D.2]

**Evidence pattern.** A successful sign-in from an unexpected address or place, or at an unusual time, with no failures before it: the adversary already has the password.

```text log:auth_log
1 - Mar  2 09:05:12 desk-01 sshd[6120]: Accepted password for mvale from 10.42.3.15 port 51004 ssh2
2 - Mar  3 09:11:40 desk-01 sshd[6544]: Accepted password for mvale from 10.42.3.15 port 51230 ssh2
3 - Mar  5 03:12:09 desk-01 sshd[8022]: Accepted password for mvale from 10.42.250.9 port 40022 ssh2
```

- Rows 1 and 2: the account's normal pattern, a little after 9 a.m. from the same computer.
- Row 3: a first-try success at 3 a.m. from an address this account has never used.

**Often confused with.** A user on a new device, on another network, or working late.

**What the log cannot show.** Who was really typing. The log records the account and the address, not the person.

### Password spraying [coverage: EK-4.4.D.3, EK-4.2.B.4]

**Evidence pattern.** Sign-in attempts against many different accounts within seconds, usually one or two each, from one shared address or from unusual addresses. One common password is being tried everywhere.

```text log:auth_log
1 - Mar  6 22:15:01 desk-01 catalog-auth[2210]: sign-in failed for card 20417 from 10.42.200.17
2 - Mar  6 22:15:01 desk-01 catalog-auth[2210]: sign-in failed for card 20418 from 10.42.200.17
3 - Mar  6 22:15:02 desk-01 catalog-auth[2210]: sign-in failed for card 20433 from 10.42.200.17
4 - Mar  6 22:15:02 desk-01 catalog-auth[2210]: sign-in failed for card 20502 from 10.42.200.17
5 - Mar  6 22:15:03 desk-01 catalog-auth[2210]: sign-in failed for card 20519 from 10.42.200.17
6 - Mar  6 22:15:03 desk-01 catalog-auth[2210]: sign-in succeeded for card 20520 from 10.42.200.17
```

- Rows 1 to 6: six different card accounts, one attempt each, in three seconds, all from one address.
- Row 6: one patron used the common password, and that account is now compromised.

**Often confused with.** A shared public computer where many patrons sign in from the same address. Those sign-ins are spread over hours and mostly succeed. Also not the same as repeated guessing, which hits one account many times.

**What the log cannot show.** The password that was tried, since logs do not record passwords. A slow spray spread across many addresses can look like scattered typing mistakes.

### Credential stuffing [coverage: EK-4.4.D.4, EK-4.2.B.5, EK-4.2.B.3]

**Evidence pattern.** A burst of sign-in attempts using default credentials (the factory login a device ships with) or stolen ones, often from one address. The course files default-credential attempts as credential stuffing.

```text log:auth_log
1 - Mar  7 01:02:10 desk-01 badge-console[733]: login failed (factory default credentials) from 10.42.200.17
2 - Mar  7 01:02:10 desk-01 badge-console[733]: login failed (factory default credentials) from 10.42.200.17
3 - Mar  7 01:02:11 desk-01 badge-console[733]: login failed (factory default credentials) from 10.42.200.17
4 - Mar  7 01:02:11 desk-01 badge-console[733]: login succeeded (factory default credentials) from 10.42.200.17
5 - Mar  7 01:02:12 desk-01 badge-console[733]: WARNING factory default password still in use
```

- Rows 1 to 4: the management console for the door badge system, which runs on `desk-01`, gets four attempts in two seconds from one address, each with a published factory login. The fourth works.
- Row 5: the console itself reports that the default password was never changed.

**Often confused with.** Password spraying. Stuffing with stolen username and password pairs also looks like many accounts with a few attempts each; the difference is what was tried, which the log usually does not show. An administrator setting up new hardware may also use the default login once, from the usual workstation, during working hours.

**What the log cannot show.** Where stolen credentials came from, or which other services the same leaked passwords will be tried on.

### Host-based and behavior-based indicators [coverage: EK-4.4.A.4, EK-4.4.A.5, EK-4.4.A.6, EK-4.4.C.2]

**Evidence pattern.** Behavior: attempts to gain elevated privileges or to reach sensitive data without approval. Host: unexpected installs, services, processes or configuration changes. File: a file whose digest, name or path is known to be linked to malware.

```text log:system_log
1 - Mar  8 23:47:30 desk-01 account-svc[812]: elevation request by user=mvale to join group administrators: denied
2 - Mar  8 23:47:41 desk-01 account-svc[812]: elevation request by user=mvale to join group administrators: denied
3 - Mar  8 23:49:02 desk-01 installer[3301]: package remote-helper installed by user=mvale
4 - Mar  8 23:49:05 desk-01 systemd[1]: Started remote-helper.
5 - Mar  8 23:52:18 desk-01 config-watch[640]: setting changed: firewall disabled by user=mvale
```

- Rows 1 and 2: a standard account repeatedly asks for administrator rights late at night (behavior-based).
- Rows 3 and 4: software nobody approved is installed and immediately runs as a new service (host-based).
- Row 5: a protective setting is switched off (host-based: unauthorized configuration change).

**Often confused with.** Approved maintenance: an IT technician installing updates or changing settings during a planned change window.

Host evidence like this often appears only after physical or network controls have already been bypassed. Stopping the attack on the device can still protect sensitive information and critical services.

**What the log cannot show.** Whether the account holder or an intruder made the requests. Authentication logs feed both host-based and behavior-based indicators, so say which category you mean.

## Physical access [coverage: LO-2.4.C, EK-2.3.B.4]

### Piggybacking or tailgating [coverage: EK-2.4.C.3]

**Evidence pattern.** In a door's entry log, a badge opens the door but the door stays open much longer than usual, so more than one person may have walked through. Each badge swipe is recorded (which badge, which door, what time) and a door sensor records how long the door stayed open.

```text log:system_log
1 - Mar  9 08:01:14 desk-01 door-ctl[415]: door=staff-entrance badge=3381 granted open=4s
2 - Mar  9 08:15:40 desk-01 door-ctl[415]: door=staff-entrance badge=3407 granted open=5s
3 - Mar  9 08:31:02 desk-01 door-ctl[415]: door=staff-entrance badge=3381 granted open=37s
4 - Mar  9 08:44:19 desk-01 door-ctl[415]: door=staff-entrance badge=3412 granted open=4s
5 - Mar  9 08:52:06 desk-01 door-ctl[415]: door=staff-entrance badge=9001 denied open=0s
```

- Rows 1, 2 and 4: normal entries, open for 4 to 5 seconds.
- Row 3: one badge, but the door stayed open 37 seconds, long enough for others to follow.
- Row 5: a badge that is not authorized is turned away; the door never opened.

**Often confused with.** Deliveries, a door held open for a cart or for someone who needs more time, or a faulty door sensor.

**What the log cannot show.** Who came through, or how many people, and so it cannot tell piggybacking (an authorized person is talked into letting someone in) from tailgating (someone follows without being noticed). Camera footage is needed to confirm.

## Network attacks [coverage: LO-3.5.E]

### ARP poisoning [coverage: EK-3.5.E.3]

**Evidence pattern.** An ARP message announces a MAC address that is already in use by another device, or an IP address suddenly maps to a different MAC address. The default gateway's ARP table can also be inspected for tampered entries.

```text log:arp_log
2026-03-10 14:00:02 ARP Reply: 10.42.0.1 is-at 02:5a:10:00:00:01
2026-03-10 14:05:02 ARP Reply: 10.42.200.17 is-at 02:5a:10:00:c8:11
2026-03-10 14:07:45 ARP Reply: 10.42.0.1 is-at 02:5a:10:00:c8:11
2026-03-10 14:07:55 ARP Reply: 10.42.0.1 is-at 02:5a:10:00:c8:11
```

- 14:00:02: the default gateway, `10.42.0.1`, is at its usual MAC address ending `00:01`.
- 14:05:02: the device at `10.42.200.17` announces the MAC address ending `c8:11`.
- 14:07:45 and 14:07:55: the gateway's address is now claimed by that same MAC ending `c8:11`. One MAC answering for two IP addresses, one of them the gateway, is the sign that traffic meant for the gateway is being redirected through `10.42.200.17`.

**Often confused with.** A gateway whose network card was replaced, or a planned switch to a standby gateway. In those cases the new MAC is not already claimed by another device, and the change happens once.

**What the log cannot show.** What traffic was read or altered while the mapping was wrong.

### Network indicators of compromise [coverage: EK-3.5.E.7, EK-3.5.A.1]

**Evidence pattern.** In traffic or connection records: contact with an address known to be malicious, a scan nobody approved, a sudden spike or drop in traffic, or an application using a port that does not match it.

```text log:firewall_log
1 - Mar 11 02:10:01 desk-01 kernel: [UFW BLOCK] IN=eth0 OUT= SRC=10.42.200.17 DST=10.42.3.15 PROTO=TCP PORT=21 SYN
2 - Mar 11 02:10:01 desk-01 kernel: [UFW BLOCK] IN=eth0 OUT= SRC=10.42.200.17 DST=10.42.3.15 PROTO=TCP PORT=23 SYN
3 - Mar 11 02:10:01 desk-01 kernel: [UFW BLOCK] IN=eth0 OUT= SRC=10.42.200.17 DST=10.42.3.15 PROTO=TCP PORT=25 SYN
4 - Mar 11 02:10:02 desk-01 kernel: [UFW BLOCK] IN=eth0 OUT= SRC=10.42.200.17 DST=10.42.3.15 PROTO=TCP PORT=139 SYN
5 - Mar 11 02:10:02 desk-01 kernel: [UFW BLOCK] IN=eth0 OUT= SRC=10.42.200.17 DST=10.42.3.15 PROTO=TCP PORT=445 SYN
6 - Mar 11 02:10:02 desk-01 kernel: [UFW BLOCK] IN=eth0 OUT= SRC=10.42.200.17 DST=10.42.3.15 PROTO=TCP PORT=3389 SYN
7 - Mar 11 02:14:30 desk-01 kernel: [UFW ALLOW] IN= OUT=eth0 SRC=10.42.3.15 DST=10.42.250.66 PROTO=TCP PORT=443 SYN
```

- Rows 1 to 6: one source tries six different ports on one machine within two seconds, at 2 a.m. That is a port scan; check whether anyone scheduled one.
- Row 7: a machine inside the library opens a connection to `10.42.250.66`. In this scenario the library's list of known-bad addresses includes it. Port 443 is an ordinary web port; the destination, not the port, is the indicator.

**Often confused with.** An approved vulnerability scan, which has a known source and schedule; a busy but legitimate service receiving many connections.

**What the log cannot show.** Which application sent the traffic, or what it contained. A firewall row shows the port, not the program, so a port-application mismatch needs a packet capture. A spike or drop shows up only when rows are counted over time against a normal baseline.

### Network attacks found without reading log rows [coverage: EK-3.5.E.1, EK-3.5.E.2, EK-3.5.E.4, EK-3.5.E.5, EK-3.5.E.6]

The course lists these under the same detection objective, but their evidence comes from traffic, device tables or radio scans, not from the log layouts above, so there is no excerpt for them.

| Attack | Evidence | Where to look |
|---|---|---|
| MAC flooding | Ethernet frames from widely varying MAC addresses arriving in a sudden surge | The switch's MAC address table; network traffic |
| Smurf attack | A sudden surge of ICMP requests sent to the network's broadcast address | Network traffic |
| DNS poisoning | Website traffic drops suddenly for no clear reason; otherwise hard to detect | The DNS records |
| Evil twin | A broadcast network name (SSID) that looks like the organization's own, or just seems off | Repeated scans of the network names broadcast around the premises; triangulate the signal to find the rogue access point |
| Jamming | Every wireless device in one area fails to connect | A scan of the wireless frequencies for electromagnetic noise |

## What logs cannot show [coverage: EK-4.4.D.5, EK-5.6.C.3, EK-2.1.C.7]

| Blind spot | Why | What helps instead |
|---|---|---|
| Offline password attacks | Guesses run on the adversary's copy of stolen digests and never reach the service | Assume every password in a stolen digest database is exposed and reset the accounts |
| Data read or copied without changes | A digest check sees only changes to content | Access logs, decoy files, data loss prevention |
| Activity that never touches a decoy | A decoy alerts only when it is used | Other monitoring of the real data |
| Records the adversary deleted or edited | Hiding tracks is often the last step of an attack | Copies of logs kept elsewhere; gaps in the record |
| Request bodies, cookies and responses | A combined access log records the request line, status and size only | Application and database logs |
| Whether an attempt succeeded | A log records that a request arrived, not its full effect | Responses, file digests, follow-up records |
| Who was really at the keyboard | Logs record accounts and addresses, not people | Multifactor authentication, cameras for physical access |

## Signature, anomaly and hybrid detection [coverage: LO-3.5.C, LO-3.5.D, EK-3.5.C.1, EK-3.5.C.2, EK-3.5.C.3, EK-3.5.C.4, EK-3.5.D.1, EK-3.5.D.2, EK-3.5.D.3, EK-3.5.D.4, EK-4.4.B.1, EK-4.4.B.3, EK-4.4.C.1, EK-4.4.C.3]

| | Signature-based | Anomaly-based | Hybrid |
|---|---|---|---|
| Compares activity with | A database of signatures, each a known indicator of compromise; must be kept up to date with new attacks | A baseline of normal activity recorded while the system was known to be clean; alerts outside a chosen tolerance range | Both |
| Best fit | High traffic volume; weak hardware | Consistent traffic; novel attacks likely and hybrid too expensive | Sensitive or critical networks and devices, when budget and resources allow |
| Speed | Fastest, most noticeably on busy networks and low-power devices | Slower | Not ranked separately by the course |
| Cost | Lowest | Higher (costlier hardware) | Highest |
| Resource use on a device | Lower; suits weak hardware | Higher; a heavy detector can slow its host | Needs the resources for both; use it when they are available |
| False positives (false alarms) | Rarely | More | More, and more alerts overall |
| False negatives (missed attacks) | Easiest to evade; cannot flag an attack with no signature | Harder to evade | Harder to evade |

Too many false alarms waste investigators' time and lead to alert fatigue, where responders start dismissing alerts without checking. A missed attack (false negative) can let the adversary cause loss, harm, disruption or destruction.

## Detection tools [coverage: LO-3.5.A, LO-3.5.B, EK-3.5.A.2, EK-3.5.A.3, EK-3.5.A.4, EK-3.5.B.1, EK-3.5.B.2, EK-3.5.B.3, EK-3.5.B.4, EK-4.4.B.2, EK-5.6.B.1, EK-5.6.C.1, EK-5.6.C.2, EK-2.1.F.3]

| Tool | What it watches | What it does when it finds something | When it reports |
|---|---|---|---|
| Network intrusion detection system (NIDS) | Network data, analyzed automatically | Alerts only; takes no action against the attack | During the attack |
| Network intrusion prevention system (NIPS) | The same analysis as an IDS | Can act: close ports, block IP or MAC addresses, reject protocols. The course files intrusion prevention as a **corrective** control | During the attack |
| Security information and event management (SIEM) | Device logs, application logs, firewalls and NIDS/NIPS output together | Correlates events across sources and alerts on suspicious combinations; a security analyst investigates and, following standard operating procedures, closes or escalates | During or after |
| AI threat detection | Very large volumes of log and sensor data, beyond what analysts can read | Labels patterns malicious or normal and gives a likelihood percentage; an alert fires above the organization's threshold (set too high, attacks are missed; too low, the team is flooded with false alerts) | During the attack |
| Endpoint detection and response (EDR) service | Devices across the whole fleet | Centralizes detection and alerting; costs more than per-device software | During the attack |
| Data loss prevention (DLP) | Access to, use of and transfers of data across the organization | Alerts on misuse; some tools alert in real time. A third-party service costs more than a decoy or digest check | During or after |
| Decoy file (honeypot) | One file no routine work needs | Alerts almost immediately when it is touched | During the attack |
| File digest check | Files with a recorded baseline digest | Reports a changed digest | After the event |
| Automated log analysis | Log files | Flags suspicious entries quickly | During the attack |
| Manual log review | Log files, read by a person | Finds evidence after the fact | After the event |
