# Trace a packet through a rule table: set 10

Kind `firewall-trace`, seed 10, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind firewall-trace --seed 10 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-10-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port.

## Problem 1

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 143 from 10.42.35.155.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | UDP | 143 | ALL |
| 2 | Deny | Outbound | ALL | ALL | 10.42.35.128 - 10.42.35.191 |
| 3 | Allow | Outbound | TCP | 143 | ALL |
| 4 | Deny | Outbound | TCP | 143 | ALL |
| 5 | Allow | Inbound | UDP | 123 | 10.42.110.0/24 |
| 6 | Allow | Outbound | TCP | 143 | 10.42.83.0/24 |

- **A.** Allowed by rule 3
- **B.** Denied by rule 2
- **C.** Allowed by rule 2
- **D.** Denied by rule 4

## Problem 2

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 22 from 10.42.9.212.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | TCP | 22 | 10.42.229.128 - 10.42.229.191 |
| 2 | Deny | Inbound | TCP | 22 | ALL |
| 3 | Allow | Inbound | TCP | 22 | 10.42.9.0/24 |
| 4 | Allow | Inbound | ALL | 22 | 10.42.9.212 |
| 5 | Allow | Inbound | ALL | 22 | ALL |

- **A.** Denied by rule 2
- **B.** Allowed by rule 3
- **C.** Allowed by rule 5
- **D.** Allowed by rule 4

## Problem 3

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 25 from 10.42.20.154.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | TCP | 53 | ALL |
| 2 | Allow | Outbound | ALL | 25 | 10.42.176.201 |
| 3 | Deny | Outbound | TCP | ALL | 10.42.20.154 |
| 4 | Allow | Outbound | ALL | 25 | 10.42.20.154 |
| 5 | Allow | Outbound | ALL | 25 | 10.42.61.0/24 |

- **A.** Allowed by rule 1
- **B.** Denied by rule 3
- **C.** Allowed by rule 4
- **D.** Allowed by rule 3

## Problem 4

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 443 from 10.42.121.158.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | TCP | 443 | 10.42.121.0/24 |
| 20 | Deny | Inbound | TCP | ALL | ALL |
| 30 | Deny | Inbound | UDP | 443 | 10.42.121.128 - 10.42.121.191 |
| 40 | Allow | Outbound | UDP | 80 | 10.42.31.128 - 10.42.31.191 |

- **A.** Allowed by rule 10
- **B.** Denied by rule 20
- **C.** Denied by rule 10
- **D.** Denied by rule 30

## Problem 5

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 443 from 10.42.234.52.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | ALL | 443 | 10.42.234.0 - 10.42.234.63 |
| 20 | Allow | Outbound | ALL | 443 | 10.42.234.0/24 |
| 30 | Deny | Outbound | TCP | 443 | 10.42.234.52 |
| 40 | Deny | Outbound | TCP | 443 | 10.42.234.52 |
| 50 | Deny | Outbound | ALL | 443 | 10.42.234.0/24 |

- **A.** Denied by rule 50
- **B.** Allowed by rule 20
- **C.** Allowed by rule 10
- **D.** Denied by rule 10

## Problem 6

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 80 from 10.42.103.140.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | TCP | 80 | ALL |
| 2 | Allow | Inbound | TCP | ALL | ALL |
| 3 | Allow | Outbound | TCP | 80 | 10.42.103.140 |
| 4 | Deny | Outbound | ALL | 80 | 10.42.103.140 |
| 5 | Deny | Inbound | TCP | ALL | 10.42.236.0/24 |

- **A.** Allowed by rule 2
- **B.** Denied by rule 1
- **C.** Allowed by rule 3
- **D.** Allowed by rule 1

## Problem 7

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 8080 from 10.42.210.239.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | UDP | 3389 | 10.42.16.128 - 10.42.16.191 |
| 2 | Deny | Outbound | ALL | ALL | ALL |
| 3 | Allow | Outbound | ALL | ALL | 10.42.210.239 |
| 4 | Deny | Outbound | TCP | ALL | 10.42.210.0/24 |
| 5 | Allow | Outbound | TCP | 8080 | 10.42.188.0/24 |

- **A.** Denied by rule 2
- **B.** Allowed by rule 2
- **C.** Denied by rule 4
- **D.** Allowed by rule 3

## Problem 8

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 53 from 10.42.7.42.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | UDP | ALL | 10.42.7.0 - 10.42.7.63 |
| 2 | Allow | Inbound | UDP | 53 | ALL |
| 3 | Allow | Inbound | TCP | 53 | 10.42.7.0 - 10.42.7.63 |
| 4 | Allow | Inbound | UDP | 80 | 10.42.7.42 |

- **A.** Allowed by rule 2
- **B.** Denied by rule 1
- **C.** Allowed by rule 1
- **D.** Allowed by rule 3

## Problem 9

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 8080 from 10.42.21.21.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | 143 | 10.42.21.21 |
| 2 | Deny | Inbound | UDP | 8080 | 10.42.21.0 - 10.42.21.63 |
| 3 | Deny | Outbound | UDP | 25 | 10.42.91.192 - 10.42.91.255 |
| 4 | Allow | Inbound | TCP | 8080 | 10.42.21.21 |
| 5 | Deny | Inbound | TCP | 8080 | 10.42.21.0/24 |
| 6 | Allow | Inbound | ALL | ALL | ALL |

- **A.** Denied by rule 4
- **B.** Allowed by rule 6
- **C.** Allowed by rule 4
- **D.** Denied by rule 5

## Problem 10

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 443 from 10.42.46.69.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | TCP | 443 | ALL |
| 20 | Deny | Outbound | UDP | 993 | 10.42.15.0 - 10.42.15.63 |
| 30 | Allow | Inbound | TCP | 443 | 10.42.46.69 |
| 40 | Deny | Inbound | TCP | 443 | ALL |
| 50 | Deny | Outbound | ALL | ALL | 10.42.46.0/24 |
| 60 | Deny | Inbound | TCP | 443 | 10.42.46.0/24 |

- **A.** Denied by rule 60
- **B.** Allowed by rule 10
- **C.** Denied by rule 10
- **D.** Allowed by rule 30

## Problem 11

Which rule decides this packet, and what happens to it? Packet: Outbound UDP port 123 from 10.42.113.22.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | ALL | 123 | 10.42.113.0 - 10.42.113.63 |
| 2 | Allow | Outbound | UDP | ALL | ALL |
| 3 | Deny | Outbound | UDP | 123 | 10.42.113.0 - 10.42.113.63 |
| 4 | Allow | Inbound | UDP | 123 | ALL |
| 5 | Allow | Outbound | ALL | 123 | 10.42.113.0 - 10.42.113.63 |

- **A.** Allowed by rule 5
- **B.** Denied by rule 1
- **C.** Allowed by rule 1
- **D.** Denied by rule 3

## Problem 12

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 3389 from 10.42.52.196.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | TCP | 3389 | 10.42.52.196 |
| 20 | Deny | Inbound | UDP | 3389 | 10.42.52.0/24 |
| 30 | Deny | Inbound | ALL | 3389 | 10.42.52.192 - 10.42.52.255 |
| 40 | Allow | Inbound | UDP | 3389 | 10.42.52.196 |
| 50 | Allow | Inbound | ALL | 3389 | 10.42.52.196 |

- **A.** Denied by rule 10
- **B.** Denied by rule 30
- **C.** Allowed by rule 10
- **D.** Allowed by rule 50
