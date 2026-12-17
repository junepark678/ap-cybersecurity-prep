# Trace a packet through a rule table: set 04

Kind `firewall-trace`, seed 4, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind firewall-trace --seed 4 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-04-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port.

## Problem 1

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 123 from 10.42.65.109.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | UDP | 8080 | 10.42.65.0/24 |
| 2 | Deny | Inbound | UDP | 123 | ALL |
| 3 | Deny | Outbound | UDP | ALL | ALL |
| 4 | Allow | Inbound | UDP | 22 | 10.42.65.0/24 |
| 5 | Allow | Inbound | UDP | ALL | 10.42.65.0/24 |

- **A.** Allowed by rule 2
- **B.** Denied by rule 1
- **C.** Denied by rule 2
- **D.** Allowed by rule 5

## Problem 2

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 8080 from 10.42.247.19.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | 8080 | 10.42.247.19 |
| 2 | Deny | Inbound | TCP | ALL | 10.42.247.19 |
| 3 | Allow | Inbound | TCP | 8080 | 10.42.247.0 - 10.42.247.63 |
| 4 | Allow | Inbound | TCP | 8080 | ALL |
| 5 | Deny | Inbound | TCP | 143 | 10.42.247.19 |
| 6 | Deny | Inbound | ALL | 8080 | ALL |

- **A.** Allowed by rule 1
- **B.** Denied by rule 6
- **C.** Denied by rule 2
- **D.** Denied by rule 1

## Problem 3

Which rule decides this packet, and what happens to it? Packet: Outbound UDP port 143 from 10.42.60.15.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | UDP | 143 | 10.42.60.0/24 |
| 2 | Allow | Outbound | TCP | 143 | 10.42.60.15 |
| 3 | Deny | Outbound | UDP | 143 | 10.42.60.15 |
| 4 | Allow | Inbound | UDP | ALL | 10.42.60.15 |

- **A.** Denied by rule 3
- **B.** Denied by rule 1
- **C.** Allowed by rule 1
- **D.** Allowed by rule 2

## Problem 4

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 3389 from 10.42.97.127.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | ALL | 3389 | ALL |
| 2 | Allow | Inbound | ALL | 143 | 10.42.97.64 - 10.42.97.127 |
| 3 | Deny | Outbound | ALL | 3389 | 10.42.97.64 - 10.42.97.127 |
| 4 | Deny | Outbound | UDP | 143 | 10.42.53.0/24 |
| 5 | Allow | Inbound | TCP | 3389 | ALL |

- **A.** Denied by rule 1
- **B.** Allowed by rule 2
- **C.** Allowed by rule 1
- **D.** Allowed by rule 5

## Problem 5

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 143 from 10.42.74.93.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | UDP | 143 | 10.42.122.128 - 10.42.122.191 |
| 20 | Deny | Inbound | UDP | 80 | ALL |
| 30 | Deny | Outbound | TCP | 53 | 10.42.254.0/24 |
| 40 | Deny | Inbound | ALL | 143 | 10.42.74.64 - 10.42.74.127 |
| 50 | Allow | Inbound | UDP | 143 | 10.42.74.0/24 |

- **A.** Denied by rule 40
- **B.** Allowed by rule 10
- **C.** Allowed by rule 50
- **D.** Allowed by rule 40

## Problem 6

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 993 from 10.42.41.3.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | 993 | 10.42.41.3 |
| 2 | Deny | Inbound | TCP | 993 | 10.42.41.0 - 10.42.41.63 |
| 3 | Deny | Inbound | ALL | ALL | 10.42.41.0/24 |
| 4 | Allow | Outbound | UDP | 443 | 10.42.161.128 - 10.42.161.191 |
| 5 | Allow | Inbound | UDP | 993 | ALL |

- **A.** Allowed by rule 1
- **B.** Denied by rule 2
- **C.** Denied by rule 1
- **D.** Denied by rule 3

## Problem 7

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 993 from 10.42.228.157.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | ALL | ALL | 10.42.130.192 - 10.42.130.255 |
| 2 | Deny | Inbound | TCP | 993 | 10.42.228.128 - 10.42.228.191 |
| 3 | Deny | Inbound | UDP | 993 | ALL |
| 4 | Allow | Inbound | ALL | 993 | 10.42.228.0/24 |
| 5 | Deny | Inbound | ALL | 3389 | 10.42.228.0/24 |

- **A.** Allowed by rule 4
- **B.** Allowed by rule 2
- **C.** Denied by rule 2
- **D.** Denied by rule 1

## Problem 8

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 123 from 10.42.217.216.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Outbound | TCP | 22 | 10.42.109.0/24 |
| 20 | Deny | Inbound | UDP | ALL | 10.42.217.192 - 10.42.217.255 |
| 30 | Deny | Outbound | UDP | ALL | ALL |
| 40 | Deny | Inbound | TCP | 123 | 10.42.217.216 |
| 50 | Allow | Inbound | UDP | 123 | 10.42.217.192 - 10.42.217.255 |

- **A.** Denied by rule 20
- **B.** Allowed by rule 20
- **C.** Allowed by rule 10
- **D.** Allowed by rule 50

## Problem 9

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 8080 from 10.42.189.185.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | TCP | 53 | 10.42.189.0/24 |
| 2 | Deny | Outbound | TCP | ALL | 10.42.167.0/24 |
| 3 | Allow | Outbound | TCP | 8080 | ALL |
| 4 | Deny | Inbound | UDP | 3389 | 10.42.183.0/24 |
| 5 | Deny | Outbound | TCP | ALL | ALL |

- **A.** Allowed by rule 1
- **B.** Denied by rule 3
- **C.** Denied by rule 5
- **D.** Allowed by rule 3

## Problem 10

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 25 from 10.42.130.252.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | ALL | 10.42.130.252 |
| 2 | Deny | Inbound | TCP | 25 | 10.42.130.252 |
| 3 | Allow | Inbound | TCP | 143 | 10.42.130.0/24 |
| 4 | Deny | Outbound | UDP | 123 | 10.42.15.130 |

- **A.** Allowed by rule 1
- **B.** Denied by rule 2
- **C.** Allowed by rule 3
- **D.** Denied by rule 1

## Problem 11

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 53 from 10.42.7.78.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | UDP | 53 | ALL |
| 2 | Allow | Inbound | UDP | 53 | ALL |
| 3 | Allow | Outbound | TCP | 25 | 10.42.203.192 - 10.42.203.255 |
| 4 | Deny | Inbound | UDP | 53 | 10.42.7.0/24 |
| 5 | Deny | Inbound | UDP | ALL | 10.42.7.0/24 |

- **A.** Allowed by rule 1
- **B.** Denied by rule 5
- **C.** Allowed by rule 2
- **D.** Denied by rule 1

## Problem 12

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 22 from 10.42.224.243.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | ALL | 443 | 10.42.224.0/24 |
| 2 | Deny | Inbound | TCP | 22 | 10.42.224.192 - 10.42.224.255 |
| 3 | Allow | Inbound | ALL | 22 | 10.42.133.192 - 10.42.133.255 |
| 4 | Allow | Inbound | TCP | 143 | 10.42.224.243 |
| 5 | Allow | Outbound | TCP | ALL | 10.42.224.0/24 |
| 6 | Allow | Inbound | ALL | 22 | ALL |

- **A.** Denied by rule 2
- **B.** Allowed by rule 2
- **C.** Allowed by rule 6
- **D.** Denied by rule 1
