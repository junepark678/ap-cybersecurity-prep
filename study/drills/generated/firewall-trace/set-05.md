# Trace a packet through a rule table: set 05

Kind `firewall-trace`, seed 5, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind firewall-trace --seed 5 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-05-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port.

## Problem 1

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 8080 from 10.42.247.251.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | TCP | 53 | 10.42.247.0/24 |
| 2 | Allow | Inbound | TCP | 8080 | ALL |
| 3 | Deny | Inbound | TCP | 8080 | 10.42.132.0/24 |
| 4 | Allow | Inbound | TCP | 8080 | 10.42.146.0 - 10.42.146.63 |
| 5 | Allow | Inbound | UDP | 8080 | 10.42.247.0/24 |
| 6 | Deny | Inbound | TCP | 8080 | 10.42.247.251 |

- **A.** Allowed by rule 2
- **B.** Denied by rule 2
- **C.** Denied by rule 1
- **D.** Denied by rule 6

## Problem 2

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 3389 from 10.42.180.31.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | ALL | 3389 | 10.42.180.31 |
| 2 | Deny | Inbound | ALL | 53 | 10.42.180.0/24 |
| 3 | Deny | Inbound | ALL | 3389 | ALL |
| 4 | Allow | Inbound | TCP | 3389 | ALL |

- **A.** Allowed by rule 4
- **B.** Denied by rule 2
- **C.** Denied by rule 1
- **D.** Allowed by rule 1

## Problem 3

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 80 from 10.42.251.58.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | ALL | 80 | 10.42.251.0/24 |
| 2 | Allow | Outbound | TCP | ALL | 10.42.251.58 |
| 3 | Allow | Outbound | TCP | ALL | 10.42.173.128 - 10.42.173.191 |
| 4 | Allow | Inbound | UDP | 993 | 10.42.30.225 |

- **A.** Denied by rule 1
- **B.** Allowed by rule 1
- **C.** Allowed by rule 2
- **D.** Allowed by rule 3

## Problem 4

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 22 from 10.42.42.62.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | UDP | ALL | 10.42.42.0 - 10.42.42.63 |
| 2 | Deny | Inbound | TCP | 22 | 10.42.42.0/24 |
| 3 | Allow | Inbound | TCP | ALL | 10.42.42.0 - 10.42.42.63 |
| 4 | Allow | Inbound | UDP | ALL | ALL |
| 5 | Allow | Inbound | UDP | ALL | 10.42.42.0/24 |

- **A.** Allowed by rule 4
- **B.** Allowed by rule 5
- **C.** Denied by rule 1
- **D.** Allowed by rule 1

## Problem 5

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 8080 from 10.42.46.169.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | TCP | 8080 | 10.42.46.0/24 |
| 20 | Allow | Inbound | ALL | ALL | 10.42.46.169 |
| 30 | Allow | Outbound | UDP | 3389 | 10.42.144.0/24 |
| 40 | Deny | Inbound | TCP | 8080 | 10.42.46.128 - 10.42.46.191 |
| 50 | Allow | Inbound | TCP | 53 | 10.42.46.169 |
| 60 | Allow | Inbound | ALL | 8080 | 10.42.46.0/24 |

- **A.** Allowed by rule 20
- **B.** Allowed by rule 60
- **C.** Allowed by rule 10
- **D.** Denied by rule 10

## Problem 6

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 3389 from 10.42.199.80.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | TCP | ALL | 10.42.199.0/24 |
| 2 | Allow | Inbound | ALL | 3389 | 10.42.199.64 - 10.42.199.127 |
| 3 | Allow | Inbound | ALL | 3389 | 10.42.28.0/24 |
| 4 | Deny | Inbound | TCP | 3389 | 10.42.199.64 - 10.42.199.127 |
| 5 | Allow | Outbound | UDP | 80 | 10.42.148.128 - 10.42.148.191 |
| 6 | Deny | Outbound | TCP | 3389 | 10.42.199.64 - 10.42.199.127 |

- **A.** Allowed by rule 2
- **B.** Allowed by rule 1
- **C.** Denied by rule 4
- **D.** Denied by rule 1

## Problem 7

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 80 from 10.42.21.134.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | ALL | 80 | 10.42.21.0/24 |
| 2 | Deny | Inbound | UDP | 80 | 10.42.21.134 |
| 3 | Allow | Inbound | TCP | ALL | ALL |
| 4 | Allow | Outbound | UDP | 143 | 10.42.233.157 |
| 5 | Deny | Inbound | ALL | 80 | 10.42.21.0/24 |
| 6 | Allow | Inbound | TCP | ALL | 10.42.21.134 |

- **A.** Denied by rule 1
- **B.** Allowed by rule 6
- **C.** Denied by rule 5
- **D.** Allowed by rule 1

## Problem 8

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 8080 from 10.42.232.164.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | TCP | ALL | ALL |
| 2 | Allow | Inbound | ALL | ALL | 10.42.232.128 - 10.42.232.191 |
| 3 | Allow | Inbound | TCP | 8080 | 10.42.232.0/24 |
| 4 | Allow | Inbound | UDP | ALL | ALL |
| 5 | Allow | Inbound | TCP | ALL | 10.42.232.0/24 |

- **A.** Allowed by rule 2
- **B.** Allowed by rule 3
- **C.** Allowed by rule 5
- **D.** Denied by rule 1

## Problem 9

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 80 from 10.42.164.91.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | UDP | 80 | 10.42.164.64 - 10.42.164.127 |
| 2 | Deny | Outbound | TCP | 80 | 10.42.164.0/24 |
| 3 | Allow | Inbound | TCP | ALL | 10.42.164.91 |
| 4 | Allow | Inbound | UDP | 80 | 10.42.164.0/24 |
| 5 | Deny | Inbound | TCP | 80 | ALL |

- **A.** Allowed by rule 1
- **B.** Denied by rule 3
- **C.** Denied by rule 5
- **D.** Allowed by rule 3

## Problem 10

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 80 from 10.42.144.217.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | ALL | ALL | 10.42.144.192 - 10.42.144.255 |
| 20 | Allow | Inbound | TCP | ALL | ALL |
| 30 | Allow | Outbound | UDP | 22 | 10.42.165.0/24 |
| 40 | Deny | Inbound | UDP | 80 | ALL |
| 50 | Deny | Inbound | TCP | 80 | 10.42.144.0/24 |
| 60 | Allow | Outbound | ALL | ALL | 10.42.144.0/24 |

- **A.** Allowed by rule 10
- **B.** Allowed by rule 20
- **C.** Denied by rule 50
- **D.** Denied by rule 10

## Problem 11

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 3389 from 10.42.91.177.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | ALL | 123 | 10.42.91.0/24 |
| 2 | Deny | Outbound | ALL | 3389 | ALL |
| 3 | Allow | Outbound | TCP | ALL | 10.42.91.128 - 10.42.91.191 |
| 4 | Deny | Outbound | UDP | 3389 | 10.42.91.177 |
| 5 | Allow | Outbound | ALL | 3389 | 10.42.184.30 |

- **A.** Allowed by rule 1
- **B.** Allowed by rule 2
- **C.** Allowed by rule 3
- **D.** Denied by rule 2

## Problem 12

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 993 from 10.42.245.152.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | 993 | 10.42.245.0/24 |
| 2 | Deny | Inbound | TCP | 993 | 10.42.245.128 - 10.42.245.191 |
| 3 | Allow | Inbound | TCP | 22 | 10.42.245.152 |
| 4 | Allow | Inbound | ALL | 80 | 10.42.245.152 |
| 5 | Allow | Inbound | TCP | 993 | 10.42.21.195 |

- **A.** Denied by rule 2
- **B.** Allowed by rule 3
- **C.** Allowed by rule 1
- **D.** Denied by rule 1
