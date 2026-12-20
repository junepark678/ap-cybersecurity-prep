---
unit: "1-5"
title: Log indicators quick reference
topics: ["1.2", "2.1", "2.2", "2.3", "2.4", "3.5", "4.2", "4.4", "5.1", "5.5", "5.6"]
---

# Log indicators quick reference [coverage: LO-2.4.C, LO-3.5.E, LO-4.4.A, LO-4.4.D, LO-5.6.A, LO-5.6.E]

**Build an answer from evidence.** Cite rows or times, describe what changed, name the suspected attack and say what could confirm it. Compare counts over **equal intervals**. A blocked attempt, an accepted request and a confirmed loss are different findings.

These independent examples use the fictional Pinecross Library, its front desk and catalogue host `desk-01`, and staff account `mvale`. Card numbers identify patron accounts. The practice range `10.42.0.0/16` covers both library devices and other networks in the exercise. Web examples omit sensitive paths and active content.

## How to read the excerpts [coverage: EK-3.5.A.1, EK-4.4.A.1, EK-4.4.A.3]

Numbering restarts in each excerpt. For unnumbered entries, cite the time or file name. Start with the source, then check what each field measures.

| Layout | Source | One row holds |
|---|---|---|
| `web_log_combined` | Web server | Client, identity fields, time, request, status, response bytes, referrer and browser identifier |
| `system_log` | Host or application | Time, host, process and event message |
| `auth_log` | Login service | Same layout as system events, with an account or sign-in outcome |
| `firewall_log` | Host firewall | Time, host, decision, interfaces, addresses, protocol, port and optional flag such as `SYN` |
| `arp_log` | Local network | Time and a claimed IP-to-MAC mapping |
| `digests` | Integrity check | File name and digest for the stated algorithm |

Automated tools analyze logs from firewalls, switches, routers, servers and user devices. System events such as downloads, process starts and setting changes help reconstruct an incident. Authentication logs record sign-in attempts. Check for missing records before relying on an apparent absence.

## Web application attacks [coverage: LO-5.6.E, EK-5.1.B.1, EK-5.1.B.9]

A web application runs on a server. A browser can request a resource with HTTP GET. Inspect the path and the query after `?`. In these query fields `+` represents a space. Encodings include `%27` for an apostrophe, `%3C` and `%3E` for angle brackets and `%2f` for a slash. The byte count after the status measures the **response**.

### SQL injection [coverage: EK-5.6.E.1, EK-5.1.B.2, EK-5.1.B.3, EK-5.1.B.4, EK-5.5.B.1]

**Evidence pattern.** SQL retrieves or changes database records. If an application treats user data as instructions, an injection can expose or alter records. Look for unexpected keywords, operators or delimiters, especially in a numeric field. Quotes can interfere with how an application surrounds text. Capitalization can draw attention, but SQL keywords can appear in other cases too.

```text log:web_log_combined
1 - 10.42.3.22 - - [04/Mar/2026:10:02:11 +0000] "GET /catalog/search?title=river+atlas HTTP/1.1" 200 4120 "-" "ShelfReader/3.1"
2 - 10.42.3.22 - - [04/Mar/2026:10:02:30 +0000] "GET /catalog/search?title=the+gardener's+year HTTP/1.1" 200 3877 "-" "ShelfReader/3.1"
3 - 10.42.200.17 - - [04/Mar/2026:10:02:40 +0000] "GET /catalog/search?title=%27+WHERE+[omitted] HTTP/1.1" 200 98211 "-" "ShelfReader/3.1"
4 - 10.42.200.17 - - [04/Mar/2026:10:02:52 +0000] "GET /catalog/item?id=7+OR+[omitted] HTTP/1.1" 500 312 "-" "ShelfReader/3.1"
5 - 10.42.200.17 - - [04/Mar/2026:10:03:05 +0000] "GET /catalog/search?author=%27+[omitted] HTTP/1.1" 200 97480 "-" "ShelfReader/3.1"
6 - 10.42.200.17 - - [04/Mar/2026:10:03:19 +0000] "GET /catalog/item?id=7+AND+[omitted]+FROM+[omitted] HTTP/1.1" 500 312 "-" "ShelfReader/3.1"
```

- Rows 1–2 show ordinary titles. An apostrophe in a book title is weak evidence on its own.
- Rows 3–6 span **39 seconds** from one address. Row 3 combines an encoded quote with `WHERE`. Its response is about 24 times the size of row 1's (98,211 ÷ 4,120).
- Rows 4 and 6 contain words in a numeric ID. Both return server errors (`500`). Row 5 shows an encoded quote in an author field. Check the application and database records for the handling of these inputs.

**Often confused with.** Punctuation in names, or a book search that includes database terms. Field type matters. A numeric ID should pass a numeric check.

**What the log cannot show.** A `500` cannot identify which component failed. A `200` and a large response cannot establish which records, if any, were disclosed. These rows omit request bodies and returned content.

### Cross-site scripting (XSS) [coverage: EK-5.6.E.2, EK-5.1.B.5, EK-5.1.B.6]

**Evidence pattern.** HTML structures the page and JavaScript runs in the browser. Unexpected script tags in user data warrant review. In reflected XSS (Type I) a link carries input that the site returns to the visitor. In stored XSS (Type II) a saved entry can affect later visitors.

Look first at the search requests.

```text log:web_log_combined
1 - 10.42.200.17 - - [04/Mar/2026:11:20:03 +0000] "GET /catalog/search?title=<script></script> HTTP/1.1" 200 2210 "-" "ShelfReader/3.1"
2 - 10.42.3.22 - - [04/Mar/2026:11:24:47 +0000] "GET /catalog/search?title=%3Cscript%3E%3C/script%3E HTTP/1.1" 200 2210 "https://pinecross.test/news" "ShelfReader/3.1"
3 - 10.42.3.22 - - [04/Mar/2026:11:24:48 +0000] "GET /static/menu.js HTTP/1.1" 200 5120 "https://pinecross.test/catalog/search" "ShelfReader/3.1"
```

- Rows 1–2 show the same empty script tags, first literal and then encoded. The second request lists the library news page as referrer. Check the returned page for reflection. A referrer cannot identify a visitor or prove a click.
- Row 3 requests an ordinary JavaScript resource. The suspicious feature above is the tag inside a title.

Now compare the guestbook application's records.

```text log:system_log
1 - Mar  4 12:05:31 desk-01 guestbook[2231]: new entry from 10.42.200.17 text=Lovely reading room!
2 - Mar  4 12:06:02 desk-01 guestbook[2231]: new entry from 10.42.200.17 text=Thanks <script></script>
3 - Mar  4 12:40:15 desk-01 guestbook[2231]: page shown to 10.42.3.22 with 2 entries
4 - Mar  4 13:02:44 desk-01 guestbook[2231]: page shown to 10.42.3.31 with 2 entries
```

- Row 2 records tags in a new entry. Rows 3–4 record two later page views with two entries each. Check what the application saved and how it rendered the text.

**Often confused with.** An ordinary script download, an HTML lesson or a search for a film script.

**What the log cannot show.** Whether the tags appeared unescaped in a response or any code executed in a browser. The examples contain empty tags only. A submission body may appear only in an application log.

### Buffer overflow attempt [coverage: EK-5.6.E.3, EK-5.1.B.7, EK-5.1.B.8]

**Evidence pattern.** A buffer holds a limited amount of input. Excess data may overwrite adjacent memory, causing a crash or unauthorized code execution. Look for unusual lengths in the URL, query, cookie or whole request, then check for a crash or restart.

```text log:web_log_combined
1 - 10.42.3.22 - - [04/Mar/2026:14:10:09 +0000] "GET /catalog/search?title=river+atlas HTTP/1.1" 200 4120 "-" "ShelfReader/3.1"
2 - 10.42.200.17 - - [04/Mar/2026:14:10:31 +0000] "GET /catalog/search?title=AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA HTTP/1.1" 500 0 "-" "ShelfReader/3.1"
```

```text log:system_log
1 - Mar  4 14:10:31 desk-01 catalog[4120]: worker exited on signal 11 (segmentation fault)
2 - Mar  4 14:10:32 desk-01 systemd[1]: Started catalog.
```

- Access row 2 contains 240 copies of `A` in the title, compared with 11 characters in “river atlas.” The zero after `500` measures the empty response.
- Assume both clocks are synchronized and both logs use UTC on March 4, 2026. The system log omits the year and time zone. Under those assumptions, the worker crashed in the same second as the long request. The restart appears one second later.

**Often confused with.** A legitimate search with many filters, a long tracking link or an unrelated application bug.

**What the log cannot show.** The timing alone cannot establish causation, a memory overwrite or code execution. Check crash diagnostics and request identifiers. These rows omit cookies and total request size.

### Directory traversal [coverage: EK-5.6.E.4, EK-5.1.B.10, EK-5.5.B.2]

**Evidence pattern.** Look for `../` in a logged `GET` path. Each parent segment means one directory up. A vulnerable application may allow access beyond its intended folder.

```text log:web_log_combined
1 - 10.42.3.22 - - [04/Mar/2026:15:30:12 +0000] "GET /images/cover-0412.jpg HTTP/1.1" 200 48211 "-" "ShelfReader/3.1"
2 - 10.42.200.17 - - [04/Mar/2026:15:30:40 +0000] "GET /images/../[omitted] HTTP/1.1" 200 1873 "-" "ShelfReader/3.1"
3 - 10.42.200.17 - - [04/Mar/2026:15:30:52 +0000] "GET /images/..%2f[omitted] HTTP/1.1" 403 0 "-" "ShelfReader/3.1"
```

- Row 1 requests a cover image. Row 2 includes a parent segment and receives `200`. Row 3 encodes the slash and receives `403` (refused).
- Check the application's resolved path. Sanitizing cleans a value before use. Rejecting refuses it and requires new input. Either way, verify the result fits the field and cannot change the intended operation.

**Often confused with.** An ordinary relative link or two dots inside a name. Check whether the dots form a complete path segment.

**What the log cannot show.** A status and size cannot establish that a file outside the permitted directory was read or returned. The access log may omit attempts in cookies or request bodies.

## Data and file access [coverage: LO-5.6.A, LO-5.6.B, LO-5.6.C]

Accounting records which account accessed which data and when. Compare the activity with that account's usual work.

### Unusual access to stored data [coverage: EK-5.6.A.1, EK-5.6.B.2, EK-5.6.B.3]

Sensitive data warrants closer monitoring. Monitoring requirements can differ for private, educational, healthcare and financial records. In this exercise the account normally handles circulation files during opening hours.

**Evidence pattern.** Access to files a user seldom touches, at unusual hours, from an unusual place or device, or actions such as bulk copies, moves or deletions.

```text log:system_log
1 - Mar  5 09:31:07 desk-01 file-audit[901]: user=mvale action=open path=/srv/share/circulation/holds.csv
2 - Mar  5 09:44:52 desk-01 file-audit[901]: user=mvale action=open path=/srv/share/circulation/returns.csv
3 - Mar  6 02:14:20 desk-01 file-audit[901]: user=mvale action=open path=/srv/share/staff/payroll-2026.csv
4 - Mar  6 02:14:58 desk-01 file-audit[901]: user=mvale action=copy path=/srv/share/staff/payroll-2026.csv dest=/media/usb0/payroll-2026.csv
5 - Mar  6 02:15:30 desk-01 file-audit[901]: user=mvale action=delete path=/srv/share/staff/payroll-2026.csv
```

- Rows 1–2 fit the stated duties. Rows 3–5 record an overnight payroll open, a copy to removable storage and deletion of the original. Check the duty roster and backup schedule.

**Often confused with.** Scheduled archives or an employee covering for a colleague.

**What the log cannot show.** Who controlled the account, whether anyone read the displayed contents or where the copy went afterward. Check gaps against an independent log copy.

### Decoy file opened [coverage: EK-5.6.A.2, EK-5.6.C.1, EK-5.6.C.2, EK-5.6.C.3]

**Evidence pattern.** Any interaction with a decoy file (a file made to look valuable, such as card details, personal information or passwords, that no routine work needs). It can raise an alert almost immediately.

```text log:system_log
1 - Mar  6 02:16:44 desk-01 file-audit[901]: ALERT decoy file opened user=mvale path=/srv/share/finance/card-numbers-backup.csv
```

- Row 1 links the alert to an open by `mvale`. Check which process touched the file.

**Often confused with.** Automated tools that touch every file, such as an indexer or a malware scanner, which can trip the alert without any intent.

**What the log cannot show.** Anything an adversary does without touching the decoy. A decoy catches only activity that reaches it.

### Changed file digest [coverage: EK-5.6.A.3, EK-5.6.D.3]

**Evidence pattern.** A digest that differs from the recorded baseline. These rows use the same two files as the hashing examples in the [cryptography reference](crypto-and-hashing.md), so the values can be reproduced.

Baseline, SHA-256:

```text log:digests
soundclip - f4ae84cd28dc4cd787d782195f4ce745c24eb333baf4e022315affbace92d867
empty - e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
```

Current, SHA-256:

```text log:digests
soundclip - 924066d62f3a26724f315b2130b8b1eaace9492e2ee455346a46e290559cb1c6
empty - e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
```

- The two `soundclip` digests differ. The measured contents changed. For `empty`, SHA-256 detected no difference between the two snapshots.

**Often confused with.** Approved edits or software updates. Before comparing values, verify the file identity, algorithm and trustworthiness of the baseline.

**What the log cannot show.** Who changed the file, exactly when or why. Matching digests cannot reveal reads, copies or changes reversed before the second check.

## Authentication attacks [coverage: LO-4.4.A, LO-4.4.D, EK-4.4.A.2]

An indicator of compromise is a clue that suggests an intrusion. Count distinct accounts per source and time window. Then check outcomes and any evidence of credential reuse.

### Repeated guessing at one account [coverage: EK-1.2.A.2, EK-4.4.D.1, EK-4.4.A.6, EK-4.2.B.2]

**Evidence pattern.** Many failed sign-ins for one account in a short time, often followed by a success.

```text log:auth_log
1 - Mar  4 21:40:01 desk-01 sshd[7310]: Failed password for mvale from 10.42.200.17 port 50112 ssh2
2 - Mar  4 21:40:02 desk-01 sshd[7310]: Failed password for mvale from 10.42.200.17 port 50112 ssh2
3 - Mar  4 21:40:03 desk-01 sshd[7310]: Failed password for mvale from 10.42.200.17 port 50112 ssh2
4 - Mar  4 21:40:05 desk-01 sshd[7312]: Failed password for mvale from 10.42.200.17 port 50126 ssh2
5 - Mar  4 21:40:06 desk-01 sshd[7312]: Failed password for mvale from 10.42.200.17 port 50126 ssh2
6 - Mar  4 21:40:07 desk-01 sshd[7314]: Accepted password for mvale from 10.42.200.17 port 50140 ssh2
```

- Rows 1–5 show five failures for one account from one address over **5 seconds**. Row 6 records acceptance one second later. Investigate the session and ask the owner about unusual hours or unfamiliar devices.

**Often confused with.** A device retrying a saved old password, or a user mistyping a password.

**What the log cannot show.** The passwords tried, whether they differed or who signed in. Acceptance alone cannot establish account theft.

### Sign-in with a stolen password [coverage: EK-4.4.D.2]

**Evidence pattern.** An unusual time, location or address can flag possible misuse of a stolen password, even without a burst of failures.

```text log:auth_log
1 - Mar  2 09:05:12 desk-01 sshd[6120]: Accepted password for mvale from 10.42.3.15 port 51004 ssh2
2 - Mar  3 09:11:40 desk-01 sshd[6544]: Accepted password for mvale from 10.42.3.15 port 51230 ssh2
3 - Mar  5 03:12:09 desk-01 sshd[8022]: Accepted password for mvale from 10.42.250.9 port 40022 ssh2
```

- Rows 1–2 show morning successes from the same address. Row 3 shows a 03:12 success from a different address. Compare with a longer history and check with the owner.

**Often confused with.** Remote work, a new device or a legitimate late shift.

**What the log cannot show.** The person behind the account, whether that address was ever used before or whether the password worked on the first try.

### Password spraying [coverage: EK-4.4.D.3, EK-4.2.B.4]

**Evidence pattern.** Sign-in attempts against many different accounts within seconds, usually one or two each, from one shared address or from unusual addresses. Spraying uses one common password across accounts.

```text log:auth_log
1 - Mar  6 22:15:01 desk-01 catalog-auth[2210]: sign-in failed for card 20417 from 10.42.200.17
2 - Mar  6 22:15:01 desk-01 catalog-auth[2210]: sign-in failed for card 20418 from 10.42.200.17
3 - Mar  6 22:15:02 desk-01 catalog-auth[2210]: sign-in failed for card 20433 from 10.42.200.17
4 - Mar  6 22:15:02 desk-01 catalog-auth[2210]: sign-in failed for card 20502 from 10.42.200.17
5 - Mar  6 22:15:03 desk-01 catalog-auth[2210]: sign-in failed for card 20519 from 10.42.200.17
6 - Mar  6 22:15:03 desk-01 catalog-auth[2210]: sign-in succeeded for card 20520 from 10.42.200.17
```

- Rows 1–6 span **2 seconds**. Six cards each have one attempt from the same source. Row 6 records a success. Review the resulting session.

**Often confused with.** Shared terminals or many users behind one address. Compare the usual timing and failure rate. Repeated guessing concentrates on one account.

**What the log cannot show.** Whether the attempts used the same password or the success was unauthorized. A slow spray can blend into isolated mistakes.

### Credential stuffing [coverage: EK-4.4.D.4, EK-4.2.B.5, EK-4.2.B.3]

**Evidence pattern.** A burst of sign-in attempts using default credentials (the factory login a device ships with) or stolen ones, often from one address. The course files default-credential attempts as credential stuffing.

```text log:auth_log
1 - Mar  7 01:02:10 desk-01 badge-console[733]: login failed (factory default credentials) from 10.42.200.17
2 - Mar  7 01:02:10 desk-01 badge-console[733]: login failed (factory default credentials) from 10.42.200.17
3 - Mar  7 01:02:11 desk-01 badge-console[733]: login failed (factory default credentials) from 10.42.200.17
4 - Mar  7 01:02:11 desk-01 badge-console[733]: login succeeded (factory default credentials) from 10.42.200.17
5 - Mar  7 01:02:12 desk-01 badge-console[733]: WARNING factory default password still in use
```

- Rows 1–4 span **1 second**. The console flags factory credentials from one address and accepts the fourth attempt. Row 5 confirms a default is in use. Check setup records and secure the account.

**Often confused with.** Authorized setup of a new device. Without the default warning, reuse of leaked pairs can also resemble spraying.

**What the log cannot show.** Who signed in, where credentials came from or whether a default had previously been changed and restored.

### Host, file and behavior indicators [coverage: EK-4.4.A.4, EK-4.4.A.5, EK-4.4.A.6, EK-4.4.C.2]

**Evidence pattern.** Watch for unusual behavior such as elevation requests or attempts to access restricted data. Unexpected installs, processes, services or settings are host clues. A suspicious executable name, path or known malware digest is a file clue.

```text log:system_log
1 - Mar  8 23:47:30 desk-01 account-svc[812]: elevation request by user=mvale to join group administrators: denied
2 - Mar  8 23:47:41 desk-01 account-svc[812]: elevation request by user=mvale to join group administrators: denied
3 - Mar  8 23:49:02 desk-01 installer[3301]: package remote-helper installed by user=mvale
4 - Mar  8 23:49:05 desk-01 systemd[1]: Started remote-helper.
5 - Mar  8 23:52:18 desk-01 config-watch[640]: setting changed: firewall disabled by user=mvale
6 - Mar  8 23:52:20 desk-01 file-monitor[720]: remote-helper executable SHA-256 matches known malware
```

- Rows 1–2 show two denied elevation requests. Rows 3–5 record installation, service startup and a disabled firewall. Check the change record and process history.
- Row 6 reports a known malware digest match for the executable. Verify the digest against the trusted list. This strengthens the malware concern beyond the timing of the installation.

**Often confused with.** Planned maintenance can explain new services or settings. It does not resolve the digest alert.

**What the log cannot show.** The denials do not establish later elevation. Approval, operator identity and data loss require separate evidence. Even if earlier controls failed, responding at the host can still protect data and services.

## Physical access [coverage: LO-2.4.C, EK-2.3.B.4]

### Piggybacking or tailgating [coverage: EK-2.4.C.3, EK-2.2.A.2, EK-2.2.A.3]

**Evidence pattern.** In a door's entry log, a badge opens the door but the door stays open much longer than usual, so more than one person may have walked through. Each badge swipe is recorded (which badge, which door, what time) and a door sensor records how long the door stayed open.

```text log:system_log
1 - Mar  9 08:01:14 desk-01 door-ctl[415]: door=staff-entrance badge=3381 granted open=4s
2 - Mar  9 08:15:40 desk-01 door-ctl[415]: door=staff-entrance badge=3407 granted open=5s
3 - Mar  9 08:31:02 desk-01 door-ctl[415]: door=staff-entrance badge=3381 granted open=37s
4 - Mar  9 08:44:19 desk-01 door-ctl[415]: door=staff-entrance badge=3412 granted open=4s
5 - Mar  9 08:52:06 desk-01 door-ctl[415]: door=staff-entrance badge=9001 denied open=0s
```

- Rows 1, 2 and 4 show 4–5 seconds open. Row 3 shows 37 seconds after one grant. Row 5 shows a denial with zero seconds open.

**Often confused with.** Deliveries, a cart held in the doorway, accessibility needs or a faulty sensor.

**What the log cannot show.** The number of entrants or the badge holder's awareness. In piggybacking someone deceives the holder into admitting them. In tailgating they follow unnoticed. Check video, counts and witness accounts.

## Network attacks [coverage: LO-3.5.E]

### ARP poisoning [coverage: EK-3.5.E.3]

**Evidence pattern.** An ARP message announces a MAC address that is already in use by another device, or an IP address suddenly maps to a different MAC address. The default gateway's ARP table can also be inspected for tampered entries.

```text log:arp_log
2026-03-10 14:00:02 ARP Reply: 10.42.0.1 is-at 02:5a:10:00:00:01
2026-03-10 14:05:02 ARP Reply: 10.42.200.17 is-at 02:5a:10:00:c8:11
2026-03-10 14:07:45 ARP Reply: 10.42.0.1 is-at 02:5a:10:00:c8:11
2026-03-10 14:07:55 ARP Reply: 10.42.0.1 is-at 02:5a:10:00:c8:11
```

- At 14:00:02 the gateway IP `10.42.0.1` is paired with the MAC ending `00:01`. At 14:05:02 the IP `10.42.200.17` is paired with `c8:11`.
- At 14:07:45 and 14:07:55 replies claim the gateway IP at that same `c8:11` address. Compare the claims with device inventory and accepted ARP table entries.

**Often confused with.** A planned gateway failover, an interface replacement or one interface serving multiple addresses.

**What the log cannot show.** Whether anyone accepted the mapping or traffic was redirected, read or altered. Check actual traffic before concluding redirection.

### Network indicators of compromise [coverage: EK-3.5.E.7, EK-3.5.A.1]

**Evidence pattern.** Check traffic and connection records for contact with an address known to be malicious, a scan nobody approved, a sudden spike or drop in traffic, or an application using a port that does not match it.

```text log:firewall_log
1 - Mar 11 02:10:01 desk-01 kernel: [UFW BLOCK] IN=eth0 OUT= SRC=10.42.200.17 DST=10.42.3.15 PROTO=TCP PORT=21 SYN
2 - Mar 11 02:10:01 desk-01 kernel: [UFW BLOCK] IN=eth0 OUT= SRC=10.42.200.17 DST=10.42.3.15 PROTO=TCP PORT=23 SYN
3 - Mar 11 02:10:01 desk-01 kernel: [UFW BLOCK] IN=eth0 OUT= SRC=10.42.200.17 DST=10.42.3.15 PROTO=TCP PORT=25 SYN
4 - Mar 11 02:10:02 desk-01 kernel: [UFW BLOCK] IN=eth0 OUT= SRC=10.42.200.17 DST=10.42.3.15 PROTO=TCP PORT=139 SYN
5 - Mar 11 02:10:02 desk-01 kernel: [UFW BLOCK] IN=eth0 OUT= SRC=10.42.200.17 DST=10.42.3.15 PROTO=TCP PORT=445 SYN
6 - Mar 11 02:10:02 desk-01 kernel: [UFW BLOCK] IN=eth0 OUT= SRC=10.42.200.17 DST=10.42.3.15 PROTO=TCP PORT=3389 SYN
7 - Mar 11 02:14:30 desk-01 kernel: [UFW ALLOW] IN= OUT=eth0 SRC=10.42.3.15 DST=10.42.250.66 PROTO=TCP PORT=443 SYN
```

- Rows 1–6 span **1 second**. The firewall blocks six different destination ports from one source to one host. This resembles a port scan. Check authorization and scheduled inventory work.
- Row 7 allows an initial outbound packet toward `10.42.250.66`, a destination on the exercise watchlist. The firewall decision alone cannot establish a completed connection.

A traffic sensor adds two measurements the firewall rows lack.

```text log:system_log
1 - Mar 11 02:15:00 desk-01 sensor: dst=10.42.3.33 app=mail port=8100 expected=25
2 - Mar 11 02:16:00 desk-01 sensor: dst=10.42.3.33 window=1m sources=214 requests=7200 baseline=180
```

- Sensor row 1 flags a mail port outside local policy. Row 2 shows 40 times the usual requests for one minute (7,200 ÷ 180). Many sources and a spike warrant checking for distributed denial of service.

**Often confused with.** Approved scans, changes to service ports or unusually high demand after a release.

**What the log cannot show.** A port alone cannot identify an application. A spike cannot establish a service outage or its cause. Check packet captures, configuration records and service availability.

### Other network evidence [coverage: EK-3.5.E.1, EK-3.5.E.2, EK-3.5.E.4, EK-3.5.E.5, EK-3.5.E.6]

These checks use traffic, device tables or radio surveys. A sensor may record its measurements. Ordinary sign-in logs alone cannot settle them.

| Attack | Evidence | Where to look |
|---|---|---|
| MAC flooding | Ethernet frames from widely varying MAC addresses arriving in a sudden surge | Compare switch table entries and traffic with the usual device count |
| Smurf attack | A burst of ICMP echo requests addressed to the broadcast address, each forged to carry one victim's address as its source | Check for a corresponding flood of replies toward one victim |
| DNS poisoning | Website traffic drops suddenly for no clear reason. Otherwise hard to detect | Compare DNS records with approved changes |
| Evil twin | A broadcast network name (SSID) that looks like the organization's own, or just seems off | Repeated scans of the network names broadcast around the premises. Triangulate the signal to find the rogue access point |
| Jamming | Every wireless device in one area fails to connect | Scan for electromagnetic noise. Interference alone cannot establish intent |

## What logs cannot show [coverage: EK-4.4.D.5, EK-5.6.C.3, EK-2.1.C.7]

| Blind spot | Why | What helps instead |
|---|---|---|
| Offline password attacks | Guesses run on the adversary's copy of stolen digests and never reach the service | A quiet log cannot clear the accounts. Reset every affected password after a digest database leak |
| Data read or copied without changes | A digest check sees only changes to content | Access logs, decoy files, data loss prevention |
| Activity that never touches a decoy | A decoy alerts only when it is used | Other monitoring of the real data |
| Records the adversary deleted or edited | Hiding tracks is often the last step of an attack | Independent copies and gaps in the record |
| Request bodies, cookies and responses | These rows include the request line, status and size but omit message bodies and cookies | Application and database logs |
| Impact of a request | A recorded decision may leave the final effect unknown | Responses, file digests, follow-up records |
| Who was really at the keyboard | An account or address cannot identify its operator | Multifactor authentication, cameras for physical access |

## Signature, anomaly and hybrid detection [coverage: LO-3.5.C, LO-3.5.D, EK-3.5.C.1, EK-3.5.C.2, EK-3.5.C.3, EK-3.5.C.4, EK-3.5.D.1, EK-3.5.D.2, EK-3.5.D.3, EK-3.5.D.4, EK-4.4.B.1, EK-4.4.B.3, EK-4.4.C.1, EK-4.4.C.3]

| | Signature-based | Anomaly-based | Hybrid |
|---|---|---|---|
| Compares activity with | An up-to-date collection of known indicators of compromise | A clean baseline of normal activity, with alerts outside a chosen tolerance range | Both |
| Best fit | Heavy traffic or weak hardware | Steady traffic with novel threats on a limited budget | Sensitive or critical networks and devices, when budget and resources allow |
| Speed | Fastest, most noticeably on busy networks and low-power devices | Slower | Not ranked separately by the course |
| Cost | Lowest | Higher (costlier hardware) | Highest |
| Resource use on a device | Lower | Higher, potentially slowing the host | Needs resources for both methods |
| False positives (false alarms) | Rarely | More | More, and more alerts overall |
| False negatives (missed attacks) | Easiest to evade when no signature matches | Harder to evade | Harder to evade |

An AI detector scoring an event at 82% would alert above an 80% threshold but stay quiet at 90%. Raising the threshold tends to reduce false alarms and increase misses.

Too many false alarms waste investigators' time and lead to alert fatigue, where responders start dismissing alerts without checking. A missed attack (false negative) can let the adversary cause loss, harm, disruption or destruction.

## Detection tools [coverage: LO-3.5.A, LO-3.5.B, EK-3.5.A.2, EK-3.5.A.3, EK-3.5.A.4, EK-3.5.B.1, EK-3.5.B.2, EK-3.5.B.3, EK-3.5.B.4, EK-4.4.B.2, EK-5.6.B.1, EK-5.6.C.1, EK-5.6.C.2, EK-2.1.F.3]

| Tool | What it watches | What it does when it finds something | When it reports |
|---|---|---|---|
| Network intrusion detection system (NIDS) | Network data, analyzed automatically | Alerts without intervening | During the attack |
| Network intrusion prevention system (NIPS) | The same analysis as an IDS | Can close ports, block IP or MAC addresses and reject protocols. The course files intrusion prevention as a **corrective** control | During the attack |
| Security information and event management (SIEM) | Device logs, application logs, firewalls and NIDS/NIPS output together | Correlates events across sources and alerts on suspicious combinations. An analyst investigates and follows procedures to close or escalate the case | During or after |
| AI threat detection | Very large volumes of log and sensor data, beyond what analysts can read | Labels patterns malicious or normal and gives a likelihood percentage. An alert fires above the organization's threshold | During the attack |
| Endpoint detection and response (EDR) service | Devices across the whole fleet | Centralizes detection and alerting at a premium over per-device tools | During the attack |
| Data loss prevention (DLP) | Access to, use of and transfers of data across the organization | Alerts on misuse, sometimes in real time. A third-party service costs more than a decoy or digest check | During or after |
| Decoy file (honeypot) | One file no routine work needs | Alerts almost immediately when it is touched | During the attack |
| File digest check | Files with a recorded baseline digest | Reports a changed digest | After the event |
| Automated log analysis | Log files | Flags suspicious entries quickly | During the attack |
| Manual log review | Log files, read by a person | Finds evidence after the fact | After the event |
