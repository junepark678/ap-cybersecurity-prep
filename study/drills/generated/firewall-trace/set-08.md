# Trace a packet through a rule table: set 08

Kind `firewall-trace`, seed 8, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind firewall-trace --seed 8 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-08-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port.

## Problem 1

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 53 from 10.42.231.108.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | UDP | ALL | 10.42.231.0/24 |
| 2 | Deny | Inbound | ALL | 53 | 10.42.231.64 - 10.42.231.127 |
| 3 | Allow | Outbound | UDP | 53 | ALL |
| 4 | Deny | Inbound | ALL | 53 | 10.42.231.0/24 |
| 5 | Allow | Inbound | TCP | 53 | ALL |

- **A.** Allowed by rule 1
- **B.** Denied by rule 4
- **C.** Denied by rule 1
- **D.** Denied by rule 2

## Problem 2

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 25 from 10.42.20.112.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | TCP | 25 | 10.42.20.0/24 |
| 2 | Deny | Inbound | ALL | ALL | ALL |
| 3 | Allow | Outbound | ALL | 25 | 10.42.20.0/24 |
| 4 | Deny | Outbound | TCP | 25 | 10.42.20.0/24 |
| 5 | Deny | Outbound | ALL | 25 | 10.42.20.112 |
| 6 | Deny | Outbound | TCP | 25 | 10.42.69.128 - 10.42.69.191 |

- **A.** Denied by rule 5
- **B.** Allowed by rule 1
- **C.** Allowed by rule 3
- **D.** Denied by rule 1

## Problem 3

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 143 from 10.42.207.117.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | ALL | 143 | 10.42.207.0/24 |
| 2 | Deny | Inbound | ALL | ALL | 10.42.207.64 - 10.42.207.127 |
| 3 | Allow | Inbound | TCP | ALL | 10.42.254.115 |
| 4 | Deny | Inbound | ALL | ALL | ALL |
| 5 | Allow | Outbound | TCP | 143 | 10.42.207.0/24 |

- **A.** Denied by rule 2
- **B.** Denied by rule 1
- **C.** Allowed by rule 1
- **D.** Denied by rule 4

## Problem 4

Which rule decides this packet, and what happens to it? Packet: Outbound UDP port 143 from 10.42.90.50.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | UDP | 143 | 10.42.90.0/24 |
| 2 | Deny | Outbound | UDP | 80 | 10.42.90.0/24 |
| 3 | Deny | Inbound | UDP | 143 | ALL |
| 4 | Deny | Outbound | UDP | 143 | 10.42.26.92 |
| 5 | Deny | Outbound | UDP | ALL | 10.42.90.0/24 |
| 6 | Deny | Outbound | ALL | 8080 | ALL |

- **A.** Denied by rule 2
- **B.** Denied by rule 1
- **C.** Allowed by rule 1
- **D.** Denied by rule 5

## Problem 5

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 143 from 10.42.158.145.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | TCP | ALL | 10.42.133.0/24 |
| 2 | Deny | Inbound | ALL | 143 | 10.42.158.145 |
| 3 | Allow | Inbound | TCP | 143 | 10.42.158.145 |
| 4 | Deny | Inbound | ALL | 25 | ALL |
| 5 | Deny | Inbound | ALL | 143 | 10.42.158.145 |

- **A.** Denied by rule 2
- **B.** Allowed by rule 2
- **C.** Allowed by rule 3
- **D.** Denied by rule 5

## Problem 6

Which rule decides this packet, and what happens to it? Packet: Outbound UDP port 123 from 10.42.188.65.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Outbound | UDP | 80 | 10.42.188.64 - 10.42.188.127 |
| 20 | Deny | Outbound | UDP | 123 | 10.42.115.0/24 |
| 30 | Allow | Outbound | ALL | ALL | ALL |
| 40 | Deny | Outbound | UDP | ALL | 10.42.188.64 - 10.42.188.127 |
| 50 | Deny | Inbound | UDP | 123 | 10.42.188.0/24 |

- **A.** Allowed by rule 30
- **B.** Denied by rule 40
- **C.** Denied by rule 30
- **D.** Allowed by rule 10

## Problem 7

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 80 from 10.42.228.62.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | ALL | 80 | 10.42.228.62 |
| 2 | Deny | Inbound | TCP | 80 | 10.42.228.62 |
| 3 | Allow | Inbound | ALL | 80 | 10.42.228.62 |
| 4 | Allow | Inbound | TCP | 80 | 10.42.228.0 - 10.42.228.63 |
| 5 | Deny | Inbound | TCP | 80 | 10.42.228.0 - 10.42.228.63 |
| 6 | Allow | Inbound | ALL | ALL | ALL |

- **A.** Allowed by rule 4
- **B.** Allowed by rule 3
- **C.** Allowed by rule 6
- **D.** Denied by rule 2

## Problem 8

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 123 from 10.42.10.171.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | UDP | 3389 | 10.42.10.128 - 10.42.10.191 |
| 20 | Allow | Inbound | ALL | ALL | 10.42.10.0/24 |
| 30 | Allow | Inbound | UDP | 123 | ALL |
| 40 | Deny | Outbound | TCP | 8080 | 10.42.8.64 - 10.42.8.127 |
| 50 | Deny | Inbound | UDP | 123 | ALL |

- **A.** Denied by rule 20
- **B.** Allowed by rule 20
- **C.** Allowed by rule 10
- **D.** Denied by rule 50

## Problem 9

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 53 from 10.42.236.187.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | UDP | 53 | 10.42.236.187 |
| 2 | Deny | Inbound | ALL | ALL | 10.42.236.128 - 10.42.236.191 |
| 3 | Allow | Inbound | UDP | 53 | 10.42.236.0/24 |
| 4 | Allow | Inbound | UDP | 53 | ALL |

- **A.** Denied by rule 1
- **B.** Allowed by rule 4
- **C.** Denied by rule 2
- **D.** Allowed by rule 1

## Problem 10

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 123 from 10.42.222.111.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | ALL | ALL | ALL |
| 20 | Allow | Inbound | UDP | 123 | ALL |
| 30 | Deny | Inbound | UDP | 123 | 10.42.222.0/24 |
| 40 | Allow | Outbound | TCP | 993 | 10.42.161.192 - 10.42.161.255 |
| 50 | Deny | Inbound | TCP | ALL | ALL |

- **A.** Allowed by rule 20
- **B.** Allowed by rule 10
- **C.** Denied by rule 30
- **D.** Denied by rule 10

## Problem 11

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 443 from 10.42.157.135.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | TCP | ALL | 10.42.157.128 - 10.42.157.191 |
| 2 | Allow | Inbound | TCP | 53 | 10.42.157.135 |
| 3 | Allow | Inbound | ALL | ALL | 10.42.157.135 |
| 4 | Allow | Inbound | TCP | 443 | 10.42.157.0/24 |
| 5 | Deny | Inbound | TCP | 443 | 10.42.157.0/24 |
| 6 | Allow | Inbound | TCP | 53 | 10.42.157.135 |

- **A.** Denied by rule 1
- **B.** Denied by rule 5
- **C.** Denied by rule 3
- **D.** Allowed by rule 3

## Problem 12

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 25 from 10.42.79.163.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Outbound | TCP | ALL | ALL |
| 20 | Deny | Outbound | TCP | ALL | 10.42.79.128 - 10.42.79.191 |
| 30 | Allow | Outbound | UDP | 25 | ALL |
| 40 | Allow | Inbound | UDP | 80 | 10.42.115.55 |
| 50 | Allow | Inbound | ALL | 25 | 10.42.79.0/24 |
| 60 | Deny | Outbound | TCP | 25 | 10.42.79.128 - 10.42.79.191 |

- **A.** Denied by rule 20
- **B.** Allowed by rule 10
- **C.** Denied by rule 10
- **D.** Denied by rule 60
