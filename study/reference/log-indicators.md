---
unit: "1–5"
title: Reading attack indicators in logs
topics: ["1.2", "2.2", "2.4", "3.5", "4.2", "4.4", "5.6"]
---

# Reading attack indicators in logs [coverage: LO-4.4.A, EK-4.4.A.1, EK-4.4.A.2, EK-4.4.A.3, EK-3.5.A.1]

An **indicator of compromise** is a clue worth investigating. In an answer, cite the rows or
timestamps, describe what changed or repeated, name the suspected attack and say what would
confirm it. A blocked attempt and a successful compromise are different findings.

For example, “Rows 1–3 show three failures for one account from the same address in two
seconds. This suggests online guessing. Check whether the device kept retrying an old
password before treating the activity as hostile.”

These fictional excerpts are independent. Numbered event rows give the time, reporting host,
service and message. Some services summarize a time window in one row. Compare counts over
**equal intervals**. The baselines below apply only to their examples.

## Sign-ins [coverage: LO-4.4.D, EK-4.4.A.6, EK-1.2.A.2]

First count **distinct accounts** per source and time window. Then check for evidence of
credential reuse. The service can record outcomes without recording passwords.

### Online password guessing [coverage: EK-4.4.D.1]

```auth_log
1 - Apr 8 14:10:01 desk-01 login: Failed password for mvale from 10.42.8.31
2 - Apr 8 14:10:02 desk-01 login: Failed password for mvale from 10.42.8.31
3 - Apr 8 14:10:03 desk-01 login: Failed password for mvale from 10.42.8.31
```

Rows 1–3 show one account and one source failing three times in two seconds.
A saved old password can cause automatic retries. These failures reveal neither the guesses
nor whether a later attempt succeeded.

### Stolen password use [coverage: EK-4.4.D.2]

```auth_log
1 - Apr 7 13:04:19 desk-01 login: Accepted password for mvale from 10.42.1.24
2 - Apr 8 02:11:10 desk-01 login: Accepted password for mvale from 10.42.9.73
```

The owner usually works days from the address in row 1. Row 2 succeeds overnight from a
new address. Check for approved remote work or a shift change. A valid sign-in cannot
identify the person at the keyboard or how the password was obtained.

### Password spraying [coverage: EK-4.4.D.3]

```auth_log
1 - Apr 8 08:00:05 desk-01 login: source=10.42.2.50 window=5s failures=24 distinct_accounts=24
2 - Apr 8 08:00:10 desk-01 login: source=10.42.2.50 window=5s failures=31 distinct_accounts=31
```

Each window shows one failure per account across many accounts from the same address.
That breadth fits a common password tried across users. A shared connection or a broken
sign-in service can group unrelated failures. Counts alone cannot show whether the same
password was involved or distinguish spraying from reuse of stolen pairs.

### Credential stuffing [coverage: EK-4.4.D.4, EK-4.2.B.5]

```auth_log
1 - Apr 8 09:14:31 desk-01 login: source=10.42.3.15 device=10.42.4.21 factory_pair=yes denied
2 - Apr 8 09:14:32 desk-01 login: source=10.42.3.15 device=10.42.4.22 factory_pair=yes denied
3 - Apr 8 09:14:33 desk-01 login: source=10.42.3.15 device=10.42.4.23 factory_pair=yes denied
```

Here the monitor labels attempts involving known factory credentials. Rows 1–3 show that
label across devices in rapid succession from one source. The course includes both default
and stolen credential pairs under stuffing. The label is the extra clue beyond a possible
spray. Check for an authorized device setup job. No row shows access granted.

### Offline guessing leaves no sign-in trail [coverage: EK-4.4.D.5]

Offline dictionary, brute-force and rainbow-table
checks against exposed hashes never reach the login service. A quiet log cannot clear the
accounts. Reset affected credentials and see [salt and password attacks](crypto-and-hashing.md).

## Network evidence [coverage: LO-3.5.E]

A network name comes from a radio survey, a hardware address from a local network observation
and a port from a traffic record. A system log can preserve a sensor's findings only if the
sensor collected them.

### Evil twin [coverage: EK-3.5.E.1]

```system_log
1 - May 6 11:00:00 desk-01 survey: zone=west SSID=Pinecross status=approved
2 - May 6 11:00:01 desk-01 survey: zone=west SSID=Pinecr0ss status=unknown
```

Row 2 replaces a letter in the approved wireless name with a zero. A neighboring network
or an unrecorded rename can look similar. Repeat the survey, check the inventory and locate
the transmitter using observations from several positions. Names alone cannot show who
operates it or whether anyone joined.

### Wireless jamming [coverage: EK-3.5.E.2]

```system_log
1 - May 6 11:03:10 desk-01 radio: zone=east connected=18 total=18 noise=normal
2 - May 6 11:03:20 desk-01 radio: zone=east connected=0 total=18 noise=high
3 - May 6 11:03:20 desk-01 radio: zone=west connected=12 total=12 noise=normal
```

All east devices lose connectivity together while the west stays online. A failed access
point could explain lost connections. The frequency survey's high noise in row 2 supports
interference. The logs cannot establish whether it was intentional or accidental.

### ARP poisoning [coverage: EK-3.5.E.3]

| Inventory check | ARP reply |
| --- | --- |
| Matches first device | `2026-05-06 11:07:10 ARP Reply: 10.42.5.31 is-at 02:4e:27:13:6a:33` |
| Matches second device | `2026-05-06 11:07:11 ARP Reply: 10.42.5.47 is-at 02:4e:27:13:6a:48` |
| Conflicts with first device | `2026-05-06 11:07:12 ARP Reply: 10.42.5.31 is-at 02:4e:27:13:6a:48` |

At 11:07:12 the reply pairs the first IP with the second device's media access control
(MAC) address. Compare the default gateway's ARP table with
trusted assignments. A planned move of an IP to another device could explain this. The
replies alone cannot show that the gateway accepted the change or that traffic was intercepted.

### MAC flooding [coverage: EK-3.5.E.4]

```system_log
1 - May 6 11:12:00 desk-01 switch: port=7 window=10s new_source_macs=1 table_used=18%
2 - May 6 11:12:10 desk-01 switch: port=7 window=10s new_source_macs=920 table_used=100%
```

Row 2 shows a surge of different source hardware addresses on one port as the switch's
address table fills. Check the table and observed frames. A newly connected switch serving
many clients can also introduce many addresses. Unlike a changed ARP association, the clue
here is volume. Table pressure alone cannot establish eavesdropping.

### DNS poisoning [coverage: EK-3.5.E.5]

```system_log
1 - May 6 11:20:00 desk-01 monitor: site=pinecross.test visits=418 window=5m
2 - May 6 11:25:00 desk-01 monitor: site=pinecross.test visits=7 window=5m
3 - May 6 11:25:02 desk-01 resolver: site=pinecross.test answer=10.42.7.80 approved=10.42.7.18
```

A sudden traffic drop could reflect an outage. Row 3 adds an unexpected name-to-address
mapping. Check the DNS records against approved changes, including migrations. The visit
count cannot diagnose poisoning by itself, and the answer cannot prove anyone disclosed credentials.

### Smurf denial of service [coverage: EK-3.5.E.6]

```system_log
1 - May 6 11:30:00 desk-01 sensor: protocol=ICMP type=request dst=10.42.6.255 count=1 window=1s
2 - May 6 11:30:01 desk-01 sensor: protocol=ICMP type=request dst=10.42.6.255 count=650 window=1s
```

Here `10.42.6.255` is the network's broadcast address. Row 2 shows a sudden rush of ICMP
requests to that address. Check for a corresponding flood of replies toward one victim.
A diagnostic burst can resemble the requests. An apparent source may be forged, and the
request count cannot establish an outage.

### Unauthorized scan [coverage: EK-3.5.E.7]

```firewall_log
1 - May 6 11:42:14 desk-01 kernel: [UFW BLOCK] IN=lan OUT= SRC=10.42.5.60 DST=10.42.5.28 PROTO=TCP PORT=21
2 - May 6 11:42:14 desk-01 kernel: [UFW BLOCK] IN=lan OUT= SRC=10.42.5.60 DST=10.42.5.28 PROTO=TCP PORT=22
3 - May 6 11:42:14 desk-01 kernel: [UFW BLOCK] IN=lan OUT= SRC=10.42.5.60 DST=10.42.5.28 PROTO=TCP PORT=23
```

Rows 1–3 keep source, destination and protocol fixed while the port changes within one
second. A scheduled inventory scan can look identical. Check authorization before reporting
an unauthorized scan. The three blocks show no successful connection or open port.

### Other suspicious traffic [coverage: EK-3.5.E.7]

```system_log
1 - May 6 11:45:00 desk-01 sensor: dst=10.42.3.33 reputation=flagged app=mail port=8100 expected=25
2 - May 6 11:46:00 desk-01 sensor: dst=10.42.3.33 window=1m sources=214 requests=7200 baseline=180
```

Row 1 combines a destination on the exercise's watchlist with a port outside local policy.
Check for a stale listing or an approved service change. Row 2's many sources and fortyfold
traffic spike suggest possible distributed denial of service (DDoS). A popular release can
also draw a crowd. Confirm service degradation and examine the traffic before attributing
an attack. A volume change alone cannot identify its cause.

## Host and data access [coverage: LO-5.6.A, EK-4.4.A.6]

### Suspicious software or settings [coverage: EK-4.4.A.4, EK-4.4.A.5]

```system_log
1 - Jun 3 17:31:42 desk-01 audit: new service installed outside maintenance window
2 - Jun 3 17:31:45 desk-01 monitor: service executable digest matches known malware
3 - Jun 3 17:31:46 desk-01 audit: protection setting changed without approval
```

A new process, unusual file path or unexpected update might come from routine maintenance.
Row 2's digest match and row 3's unapproved change strengthen the malware concern.
Check the change record and actual running processes. An installation record alone cannot
show what ran or what data left.

### Privilege escalation and unauthorized file activity [coverage: EK-4.4.A.6, EK-5.6.A.1, EK-5.6.A.2]

```system_log
1 - Jun 3 02:08:00 desk-01 audit: user=mvale elevated access denied
2 - Jun 3 02:08:12 desk-01 audit: user=mvale opened decoy payroll file
3 - Jun 3 02:08:18 desk-01 audit: user=mvale copied restricted records to staging
```

Row 1 shows a failed attempt to gain rights. Rows 2–3 show unusual overnight access and
copying despite that denial. Check for an approved backup job, which might also touch
a decoy. Look for unexpected moves or deletions in the same interval. The copy does not
prove external transfer or successful elevation. A digest check can miss a read-only theft.

## Web applications [coverage: LO-5.6.E]

Read the quoted request separately from the response. After the closing quote come
the status and **response bytes**. A successful HTTP response cannot establish that an
attack worked. These synthetic records omit active content and sensitive targets.

### SQL injection [coverage: EK-5.6.E.1]

```web_log_compact
[12/Jul/2026:09:11:40] "GET /loans?count=2 HTTP/2" 200 560
[12/Jul/2026:09:11:42] "GET /loans?count=WHERE HTTP/2" 400 92
```

At 09:11:42 a database keyword appears where the application expects a number. Other
clues include unexpected quotes, operators and delimiters. Capitalization is a hint only.
A word in a free-text search or a quote in a surname can be ordinary. Check application
and database records before inferring that a query changed or records leaked.

### Cross-site scripting (XSS) [coverage: EK-5.6.E.2]

```system_log
1 - Jul 12 09:15:16 desk-01 web: field=nickname expected=letters observed=script-tag body=omitted
2 - Jul 12 09:15:16 desk-01 web: nickname update rejected
```

Row 1 records a script tag where plain letters belong. A user pasting a programming example
can trigger the same alert. Row 2 records rejection. These rows cannot show execution in a
browser or distinguish a reflected script from one stored for future visitors.

### Buffer overflow attempt [coverage: EK-5.6.E.3]

```web_log_combined
1 - 10.42.8.23 - - [12/Jul/2026:09:17:00 +0000] "GET /bin?id=12 HTTP/2" 200 9800 "-" "Reader/3"
2 - 10.42.8.23 - - [12/Jul/2026:09:17:01 +0000] "GET /bin?id=1234567890123456789012345678901234567890 HTTP/2" 400 64 "-" "Reader/3"
```

The identifier allows two digits. Row 2 supplies forty, even though **row 1** has the
larger response. Check for oversized URLs, query strings, cookies or whole requests.
A faulty client may send the wrong field. Length alone cannot show a memory overwrite,
a crash or code execution.

### Directory traversal [coverage: EK-5.6.E.4]

```web_log_compact
[12/Jul/2026:09:21:13] "GET /covers/blue HTTP/2" 200 340
[12/Jul/2026:09:21:16] "GET /covers/../omitted HTTP/2" 403 75
```

At 09:21:16 the GET path contains a parent-directory segment (`../`) where a cover name
belongs. A broken relative link can do this too. The denial gives no evidence of file
disclosure. Check access records for the resolved file and outcome.

## Physical entry [coverage: LO-2.4.C, EK-2.4.C.3]

### Piggybacking [coverage: EK-2.2.A.2, EK-2.4.C.3]

```system_log
1 - Aug 4 12:17:00 desk-01 door: west badge_grants=1 open_seconds=19 usual_seconds=4
```

One grant with a long opening warrants review. If an authorized person was persuaded to
admit someone, that is piggybacking. A delivery cart could also delay closure. The sensor
cannot establish awareness or count entrants. Check footage and speak with the badge holder.

### Tailgating [coverage: EK-2.2.A.3, EK-2.4.C.3]

```system_log
1 - Aug 4 12:50:00 desk-01 door: east badge_grants=1 open_seconds=15 usual_seconds=3
2 - Aug 4 12:50:15 desk-01 counter: east entries=2 during last opening
```

Row 2 adds a second entry. Following the badge holder **unnoticed** would be tailgating.
Deliberate admission or a counting error remains possible. Neither duration nor count
settles awareness. A close follower might even pass within the usual opening time.

## Choose a detection method [coverage: LO-3.5.C, LO-3.5.D, EK-3.5.C.1, EK-3.5.C.2, EK-3.5.C.3, EK-3.5.C.4, EK-3.5.D.1, EK-3.5.D.2, EK-3.5.D.3, EK-3.5.D.4]

| Method | Evidence and best fit | Cost and blind spots |
| --- | --- | --- |
| Signature | Match known indicators. Fast on busy networks or limited hardware. | Lowest cost and few false alarms. Needs updates and can miss new patterns. |
| Anomaly | Compare with a clean baseline and tolerance. Useful for novel activity on a predictable network. | More processing and false alarms. Routine changes can look hostile. Activity inside tolerance may escape notice. |
| Hybrid | Use both checks for critical assets where a miss is costly. | Highest cost and more alerts to investigate. Broader coverage still leaves possible misses. |

A **false positive** flags harmless activity. Too many can lead to alert fatigue.
A **false negative** misses an attack. Raising the alert threshold on a risk score
usually reduces false alarms and increases misses. Lowering it reverses that trade-off.

## Choose a tool [coverage: LO-3.5.A, EK-3.5.A.2, EK-3.5.A.3, EK-3.5.A.4, EK-3.5.B.4, EK-4.4.B.2, EK-5.6.B.1, LO-5.6.C, EK-5.6.C.1, EK-5.6.C.2, EK-5.6.C.3]

| Tool | What it does | Limit or decision |
| --- | --- | --- |
| Network intrusion detection system (NIDS) | Watches network activity and alerts. | A defender still needs to act. |
| Network intrusion prevention system (NIPS) | Detects and can block traffic during an attack. | A false alarm can interrupt legitimate traffic. |
| Security information and event management (SIEM) | Correlates events across devices, applications and network sensors. | An analyst checks the alert and closes or escalates it. |
| Endpoint detection and response (EDR) | Centralizes monitoring and alerts from individual devices. | Consider device resources, coverage and license cost. |
| Data loss prevention (DLP) | Monitors sensitive data use and transfer, sometimes in real time. | Choose coverage based on data value and monitoring cost. |
| Honeypot or decoy file | Alerts when something touches a resource with no ordinary use. | Can alert immediately but misses activity elsewhere. |
| File integrity monitor | Compares current digests with trusted baselines. | Finds changes after the fact and misses copying alone. |
| Automated log analysis | Checks incoming events against rules and can alert during an incident. | Later manual review helps reconstruct events. Neither method can recover events never recorded. |
