# Trace a packet through a rule table: set 07

Kind `firewall-trace`, seed 7, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind firewall-trace --seed 7 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-07-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port.

## Problem 1

Which rule decides this packet, and what happens to it? Packet: Outbound UDP port 53 from 10.42.139.2.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | ALL | ALL | 10.42.139.2 |
| 20 | Allow | Inbound | UDP | 53 | 10.42.139.2 |
| 30 | Allow | Outbound | UDP | 123 | 10.42.139.2 |
| 40 | Deny | Outbound | ALL | 53 | ALL |
| 50 | Deny | Outbound | UDP | ALL | ALL |
| 60 | Allow | Outbound | UDP | 53 | 10.42.139.0/24 |

- **A.** Allowed by rule 40
- **B.** Allowed by rule 60
- **C.** Denied by rule 40
- **D.** Allowed by rule 10

## Problem 2

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 443 from 10.42.61.39.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | TCP | 443 | 10.42.61.0 - 10.42.61.63 |
| 2 | Deny | Outbound | UDP | 25 | 10.42.102.0/24 |
| 3 | Deny | Inbound | UDP | 443 | ALL |
| 4 | Allow | Inbound | TCP | 443 | ALL |

- **A.** Denied by rule 2
- **B.** Allowed by rule 4
- **C.** Denied by rule 1
- **D.** Allowed by rule 1

## Problem 3

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 993 from 10.42.176.103.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Outbound | ALL | 993 | 10.42.176.0/24 |
| 20 | Deny | Inbound | UDP | ALL | 10.42.176.103 |
| 30 | Deny | Inbound | ALL | ALL | ALL |
| 40 | Allow | Inbound | TCP | 993 | ALL |

- **A.** Allowed by rule 10
- **B.** Allowed by rule 40
- **C.** Allowed by rule 30
- **D.** Denied by rule 30

## Problem 4

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 8080 from 10.42.35.43.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | ALL | 8080 | ALL |
| 20 | Allow | Inbound | ALL | 8080 | 10.42.35.0 - 10.42.35.63 |
| 30 | Deny | Inbound | ALL | 8080 | 10.42.35.0 - 10.42.35.63 |
| 40 | Deny | Inbound | TCP | 443 | 10.42.35.0/24 |
| 50 | Allow | Inbound | TCP | 8080 | 10.42.60.0/24 |

- **A.** Denied by rule 10
- **B.** Allowed by rule 10
- **C.** Allowed by rule 20
- **D.** Denied by rule 30

## Problem 5

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 22 from 10.42.98.93.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | TCP | 22 | 10.42.98.64 - 10.42.98.127 |
| 2 | Deny | Outbound | TCP | 22 | 10.42.98.64 - 10.42.98.127 |
| 3 | Allow | Outbound | ALL | 25 | ALL |
| 4 | Allow | Outbound | TCP | ALL | 10.42.98.64 - 10.42.98.127 |
| 5 | Deny | Outbound | TCP | ALL | 10.42.98.64 - 10.42.98.127 |

- **A.** Allowed by rule 2
- **B.** Allowed by rule 4
- **C.** Denied by rule 2
- **D.** Denied by rule 5

## Problem 6

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 8080 from 10.42.124.206.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | 8080 | 10.42.124.0/24 |
| 2 | Allow | Outbound | UDP | 3389 | 10.42.215.246 |
| 3 | Deny | Inbound | ALL | 8080 | 10.42.124.0/24 |
| 4 | Allow | Inbound | TCP | 143 | 10.42.124.192 - 10.42.124.255 |
| 5 | Allow | Inbound | ALL | 8080 | 10.42.124.192 - 10.42.124.255 |
| 6 | Deny | Inbound | TCP | 443 | ALL |

- **A.** Denied by rule 3
- **B.** Allowed by rule 1
- **C.** Denied by rule 1
- **D.** Allowed by rule 5

## Problem 7

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 143 from 10.42.212.218.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Outbound | TCP | ALL | 10.42.212.218 |
| 20 | Deny | Outbound | ALL | 143 | ALL |
| 30 | Allow | Outbound | TCP | 25 | 10.42.212.0/24 |
| 40 | Allow | Outbound | ALL | ALL | 10.42.212.0/24 |
| 50 | Deny | Outbound | TCP | 143 | 10.42.212.192 - 10.42.212.255 |

- **A.** Allowed by rule 10
- **B.** Denied by rule 10
- **C.** Denied by rule 50
- **D.** Denied by rule 20

## Problem 8

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 993 from 10.42.128.237.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | ALL | 10.42.128.237 |
| 2 | Deny | Outbound | UDP | 25 | 10.42.188.153 |
| 3 | Deny | Inbound | TCP | 993 | 10.42.128.237 |
| 4 | Allow | Inbound | TCP | 993 | 10.42.60.0/24 |
| 5 | Deny | Outbound | UDP | 3389 | 10.42.137.129 |
| 6 | Deny | Outbound | UDP | 22 | 10.42.147.0/24 |

- **A.** Allowed by rule 1
- **B.** Denied by rule 2
- **C.** Denied by rule 1
- **D.** Denied by rule 3

## Problem 9

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 25 from 10.42.6.129.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | TCP | 25 | 10.42.6.128 - 10.42.6.191 |
| 20 | Allow | Outbound | UDP | 443 | 10.42.180.0/24 |
| 30 | Allow | Outbound | ALL | 25 | ALL |
| 40 | Allow | Inbound | TCP | ALL | 10.42.6.129 |
| 50 | Allow | Inbound | ALL | 25 | ALL |

- **A.** Allowed by rule 40
- **B.** Denied by rule 10
- **C.** Allowed by rule 50
- **D.** Allowed by rule 10

## Problem 10

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 143 from 10.42.53.17.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | TCP | 143 | 10.42.53.17 |
| 2 | Deny | Outbound | ALL | 143 | 10.42.53.17 |
| 3 | Deny | Outbound | ALL | 3389 | 10.42.53.0/24 |
| 4 | Allow | Outbound | TCP | 143 | 10.42.53.17 |
| 5 | Deny | Outbound | TCP | ALL | ALL |

- **A.** Denied by rule 2
- **B.** Denied by rule 1
- **C.** Denied by rule 5
- **D.** Allowed by rule 1

## Problem 11

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 22 from 10.42.130.159.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | ALL | ALL | 10.42.130.0/24 |
| 2 | Deny | Outbound | ALL | 22 | 10.42.130.159 |
| 3 | Deny | Outbound | ALL | 22 | 10.42.149.128 - 10.42.149.191 |
| 4 | Allow | Outbound | ALL | 22 | 10.42.130.159 |
| 5 | Allow | Inbound | TCP | ALL | 10.42.130.159 |

- **A.** Allowed by rule 4
- **B.** Denied by rule 2
- **C.** Allowed by rule 1
- **D.** Denied by rule 1

## Problem 12

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 443 from 10.42.247.234.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | ALL | ALL | 10.42.247.234 |
| 2 | Allow | Inbound | ALL | 443 | 10.42.247.192 - 10.42.247.255 |
| 3 | Deny | Inbound | ALL | 443 | 10.42.247.234 |
| 4 | Allow | Inbound | UDP | 443 | 10.42.247.192 - 10.42.247.255 |
| 5 | Deny | Inbound | TCP | 443 | 10.42.12.95 |

- **A.** Denied by rule 3
- **B.** Denied by rule 1
- **C.** Allowed by rule 2
- **D.** Allowed by rule 1
