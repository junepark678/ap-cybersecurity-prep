# Trace a packet through a rule table: set 06

Kind `firewall-trace`, seed 6, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind firewall-trace --seed 6 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-06-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port.

## Problem 1

Which rule decides this packet, and what happens to it? Packet: Outbound UDP port 53 from 10.42.101.156.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | ALL | 53 | 10.42.22.64 - 10.42.22.127 |
| 20 | Allow | Outbound | UDP | ALL | 10.42.101.156 |
| 30 | Deny | Outbound | UDP | 53 | ALL |
| 40 | Deny | Outbound | TCP | 53 | 10.42.101.128 - 10.42.101.191 |
| 50 | Deny | Outbound | TCP | 53 | ALL |
| 60 | Allow | Outbound | TCP | ALL | ALL |

- **A.** Denied by rule 10
- **B.** Allowed by rule 20
- **C.** Denied by rule 30
- **D.** Denied by rule 20

## Problem 2

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 143 from 10.42.24.99.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | TCP | 143 | 10.42.24.0/24 |
| 20 | Deny | Inbound | UDP | 143 | 10.42.24.0/24 |
| 30 | Allow | Inbound | TCP | ALL | 10.42.24.99 |
| 40 | Allow | Inbound | ALL | 143 | 10.42.24.0/24 |

- **A.** Denied by rule 10
- **B.** Allowed by rule 40
- **C.** Allowed by rule 10
- **D.** Allowed by rule 30

## Problem 3

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 8080 from 10.42.189.122.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Outbound | ALL | 8080 | 10.42.189.122 |
| 20 | Deny | Outbound | ALL | 443 | ALL |
| 30 | Allow | Outbound | TCP | ALL | 10.42.189.0/24 |
| 40 | Deny | Outbound | TCP | ALL | 10.42.189.64 - 10.42.189.127 |
| 50 | Deny | Outbound | TCP | 8080 | ALL |

- **A.** Denied by rule 50
- **B.** Denied by rule 40
- **C.** Allowed by rule 10
- **D.** Denied by rule 10

## Problem 4

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 443 from 10.42.157.184.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | 443 | 10.42.157.128 - 10.42.157.191 |
| 2 | Allow | Outbound | UDP | 993 | 10.42.123.0/24 |
| 3 | Deny | Inbound | TCP | ALL | 10.42.157.128 - 10.42.157.191 |
| 4 | Allow | Inbound | UDP | ALL | 10.42.157.128 - 10.42.157.191 |
| 5 | Allow | Inbound | TCP | 123 | 10.42.157.128 - 10.42.157.191 |
| 6 | Allow | Inbound | ALL | 443 | ALL |

- **A.** Denied by rule 3
- **B.** Denied by rule 1
- **C.** Allowed by rule 6
- **D.** Allowed by rule 1

## Problem 5

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 143 from 10.42.169.52.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | TCP | ALL | 10.42.169.0 - 10.42.169.63 |
| 20 | Deny | Inbound | TCP | 143 | 10.42.169.52 |
| 30 | Deny | Inbound | TCP | 143 | 10.42.169.0/24 |
| 40 | Allow | Inbound | TCP | 143 | 10.42.169.0/24 |
| 50 | Allow | Inbound | ALL | ALL | 10.42.169.0/24 |

- **A.** Allowed by rule 50
- **B.** Denied by rule 10
- **C.** Allowed by rule 40
- **D.** Allowed by rule 10

## Problem 6

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 993 from 10.42.133.127.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | ALL | ALL | 10.42.133.64 - 10.42.133.127 |
| 2 | Deny | Inbound | TCP | 993 | 10.42.31.0/24 |
| 3 | Allow | Inbound | TCP | ALL | ALL |
| 4 | Deny | Inbound | TCP | 993 | 10.42.240.144 |
| 5 | Deny | Outbound | ALL | ALL | 10.42.133.64 - 10.42.133.127 |

- **A.** Denied by rule 2
- **B.** Allowed by rule 1
- **C.** Allowed by rule 3
- **D.** Denied by rule 1

## Problem 7

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 22 from 10.42.35.159.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | ALL | ALL | 10.42.35.0/24 |
| 20 | Allow | Outbound | ALL | 22 | 10.42.35.159 |
| 30 | Deny | Outbound | TCP | 22 | ALL |
| 40 | Allow | Outbound | TCP | ALL | 10.42.35.159 |
| 50 | Deny | Outbound | TCP | 22 | 10.42.35.0/24 |

- **A.** Denied by rule 50
- **B.** Denied by rule 20
- **C.** Denied by rule 30
- **D.** Allowed by rule 20

## Problem 8

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 8080 from 10.42.52.162.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | TCP | ALL | ALL |
| 20 | Allow | Inbound | TCP | 8080 | 10.42.10.192 - 10.42.10.255 |
| 30 | Allow | Outbound | ALL | ALL | 10.42.52.0/24 |
| 40 | Deny | Inbound | TCP | ALL | 10.42.52.0/24 |
| 50 | Deny | Inbound | ALL | ALL | 10.42.52.162 |

- **A.** Allowed by rule 10
- **B.** Denied by rule 40
- **C.** Denied by rule 50
- **D.** Denied by rule 10

## Problem 9

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 53 from 10.42.48.135.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | ALL | ALL | 10.42.48.0/24 |
| 2 | Deny | Inbound | ALL | ALL | ALL |
| 3 | Deny | Outbound | TCP | 80 | 10.42.147.59 |
| 4 | Allow | Inbound | TCP | ALL | 10.42.48.135 |
| 5 | Allow | Inbound | UDP | ALL | 10.42.48.135 |
| 6 | Deny | Inbound | UDP | 53 | 10.42.48.0/24 |

- **A.** Denied by rule 6
- **B.** Denied by rule 1
- **C.** Denied by rule 2
- **D.** Allowed by rule 1

## Problem 10

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 22 from 10.42.56.228.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | ALL | 22 | 10.42.56.192 - 10.42.56.255 |
| 2 | Allow | Inbound | TCP | 22 | 10.42.56.0/24 |
| 3 | Allow | Inbound | TCP | ALL | ALL |
| 4 | Allow | Inbound | TCP | 22 | 10.42.20.104 |
| 5 | Deny | Inbound | UDP | ALL | ALL |

- **A.** Allowed by rule 1
- **B.** Allowed by rule 2
- **C.** Allowed by rule 3
- **D.** Denied by rule 1

## Problem 11

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 53 from 10.42.2.163.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | ALL | 53 | 10.42.2.163 |
| 2 | Allow | Inbound | ALL | 53 | 10.42.2.128 - 10.42.2.191 |
| 3 | Deny | Inbound | UDP | 53 | 10.42.2.128 - 10.42.2.191 |
| 4 | Allow | Outbound | UDP | ALL | 10.42.2.163 |
| 5 | Allow | Inbound | TCP | ALL | 10.42.2.128 - 10.42.2.191 |
| 6 | Allow | Outbound | ALL | 53 | 10.42.2.128 - 10.42.2.191 |

- **A.** Allowed by rule 1
- **B.** Allowed by rule 2
- **C.** Denied by rule 3
- **D.** Denied by rule 1

## Problem 12

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 993 from 10.42.196.12.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | ALL | 993 | 10.42.196.12 |
| 2 | Deny | Inbound | TCP | 993 | ALL |
| 3 | Allow | Inbound | TCP | 993 | 10.42.209.0 - 10.42.209.63 |
| 4 | Allow | Outbound | UDP | 8080 | 10.42.213.128 - 10.42.213.191 |
| 5 | Allow | Inbound | TCP | 993 | 10.42.55.0/24 |

- **A.** Allowed by rule 1
- **B.** Denied by rule 2
- **C.** Denied by rule 1
- **D.** Allowed by rule 3
