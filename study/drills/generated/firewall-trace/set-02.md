# Trace a packet through a rule table: set 02

Kind `firewall-trace`, seed 2, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind firewall-trace --seed 2 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-02-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port.

## Problem 1

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 80 from 10.42.68.221.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | UDP | 22 | 10.42.55.0/24 |
| 20 | Allow | Outbound | TCP | 80 | 10.42.68.221 |
| 30 | Deny | Outbound | TCP | 80 | 10.42.68.0/24 |
| 40 | Deny | Outbound | TCP | ALL | 10.42.68.192 - 10.42.68.255 |
| 50 | Allow | Outbound | TCP | 143 | 10.42.68.221 |
| 60 | Allow | Outbound | TCP | 80 | 10.42.68.192 - 10.42.68.255 |

- **A.** Denied by rule 40
- **B.** Allowed by rule 60
- **C.** Denied by rule 30
- **D.** Allowed by rule 20

## Problem 2

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 80 from 10.42.35.204.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | 80 | 10.42.35.204 |
| 2 | Deny | Inbound | TCP | 80 | 10.42.35.204 |
| 3 | Deny | Inbound | TCP | 80 | 10.42.35.192 - 10.42.35.255 |
| 4 | Allow | Inbound | UDP | 80 | 10.42.35.0/24 |

- **A.** Allowed by rule 1
- **B.** Denied by rule 2
- **C.** Denied by rule 1
- **D.** Denied by rule 3

## Problem 3

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 443 from 10.42.231.38.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | ALL | ALL | ALL |
| 20 | Deny | Inbound | TCP | 993 | 10.42.231.0 - 10.42.231.63 |
| 30 | Allow | Inbound | ALL | 443 | 10.42.231.0 - 10.42.231.63 |
| 40 | Deny | Inbound | ALL | 443 | 10.42.231.0/24 |
| 50 | Allow | Inbound | TCP | ALL | 10.42.231.0 - 10.42.231.63 |
| 60 | Allow | Inbound | TCP | 443 | 10.42.231.38 |

- **A.** Denied by rule 10
- **B.** Allowed by rule 50
- **C.** Allowed by rule 60
- **D.** Allowed by rule 30

## Problem 4

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 53 from 10.42.207.141.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | 53 | 10.42.207.141 |
| 2 | Allow | Inbound | TCP | 53 | 10.42.207.141 |
| 3 | Deny | Inbound | ALL | ALL | ALL |
| 4 | Allow | Inbound | TCP | 53 | 10.42.207.141 |
| 5 | Allow | Inbound | UDP | 53 | 10.42.207.128 - 10.42.207.191 |

- **A.** Allowed by rule 3
- **B.** Denied by rule 3
- **C.** Allowed by rule 1
- **D.** Allowed by rule 5

## Problem 5

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 993 from 10.42.22.181.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | TCP | ALL | 10.42.22.181 |
| 2 | Allow | Outbound | TCP | ALL | 10.42.22.128 - 10.42.22.191 |
| 3 | Allow | Inbound | TCP | 993 | 10.42.22.128 - 10.42.22.191 |
| 4 | Deny | Outbound | TCP | 993 | 10.42.236.64 - 10.42.236.127 |
| 5 | Deny | Outbound | UDP | ALL | 10.42.22.0/24 |

- **A.** Allowed by rule 3
- **B.** Denied by rule 1
- **C.** Allowed by rule 1
- **D.** Allowed by rule 2

## Problem 6

Which rule decides this packet, and what happens to it? Packet: Outbound UDP port 8080 from 10.42.3.184.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | ALL | 8080 | 10.42.3.128 - 10.42.3.191 |
| 2 | Allow | Outbound | ALL | 8080 | ALL |
| 3 | Deny | Inbound | TCP | 3389 | 10.42.245.0/24 |
| 4 | Allow | Inbound | UDP | 8080 | ALL |
| 5 | Allow | Outbound | UDP | 8080 | ALL |

- **A.** Allowed by rule 5
- **B.** Allowed by rule 2
- **C.** Allowed by rule 1
- **D.** Denied by rule 1

## Problem 7

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 3389 from 10.42.3.213.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | 25 | 10.42.3.192 - 10.42.3.255 |
| 2 | Allow | Inbound | TCP | 3389 | 10.42.3.192 - 10.42.3.255 |
| 3 | Deny | Inbound | TCP | 993 | 10.42.3.0/24 |
| 4 | Deny | Inbound | TCP | 3389 | ALL |

- **A.** Denied by rule 2
- **B.** Denied by rule 4
- **C.** Allowed by rule 1
- **D.** Allowed by rule 2

## Problem 8

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 3389 from 10.42.237.26.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | TCP | 3389 | 10.42.237.0/24 |
| 2 | Deny | Outbound | UDP | 3389 | 10.42.237.0/24 |
| 3 | Allow | Outbound | UDP | 3389 | 10.42.237.0 - 10.42.237.63 |
| 4 | Allow | Outbound | ALL | ALL | ALL |
| 5 | Allow | Inbound | TCP | 3389 | 10.42.237.0 - 10.42.237.63 |
| 6 | Allow | Outbound | TCP | 25 | ALL |

- **A.** Allowed by rule 4
- **B.** Denied by rule 2
- **C.** Allowed by rule 1
- **D.** Denied by rule 1

## Problem 9

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 443 from 10.42.43.2.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | UDP | 443 | ALL |
| 2 | Deny | Outbound | TCP | ALL | 10.42.43.2 |
| 3 | Allow | Outbound | TCP | 443 | 10.42.43.0 - 10.42.43.63 |
| 4 | Allow | Outbound | TCP | ALL | ALL |
| 5 | Allow | Outbound | ALL | 443 | 10.42.43.2 |
| 6 | Allow | Outbound | TCP | 443 | 10.42.43.2 |

- **A.** Denied by rule 2
- **B.** Allowed by rule 6
- **C.** Allowed by rule 4
- **D.** Allowed by rule 3

## Problem 10

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 3389 from 10.42.139.202.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | UDP | 3389 | 10.42.139.192 - 10.42.139.255 |
| 2 | Deny | Inbound | UDP | 3389 | 10.42.139.202 |
| 3 | Allow | Inbound | ALL | 3389 | 10.42.139.192 - 10.42.139.255 |
| 4 | Allow | Inbound | UDP | 143 | ALL |

- **A.** Allowed by rule 2
- **B.** Allowed by rule 1
- **C.** Allowed by rule 3
- **D.** Denied by rule 2

## Problem 11

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 993 from 10.42.248.159.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | TCP | ALL | 10.42.248.0/24 |
| 2 | Allow | Inbound | TCP | 443 | ALL |
| 3 | Deny | Outbound | TCP | 993 | ALL |
| 4 | Allow | Outbound | UDP | 25 | 10.42.54.0/24 |
| 5 | Allow | Inbound | TCP | ALL | 10.42.248.128 - 10.42.248.191 |
| 6 | Allow | Inbound | UDP | 993 | 10.42.248.159 |

- **A.** Allowed by rule 2
- **B.** Allowed by rule 1
- **C.** Denied by rule 1
- **D.** Allowed by rule 5

## Problem 12

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 53 from 10.42.72.23.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | UDP | 53 | 10.42.72.0/24 |
| 2 | Allow | Inbound | TCP | ALL | 10.42.72.23 |
| 3 | Allow | Inbound | UDP | 53 | 10.42.72.23 |
| 4 | Allow | Inbound | UDP | ALL | 10.42.72.0 - 10.42.72.63 |
| 5 | Deny | Inbound | UDP | 53 | 10.42.72.0 - 10.42.72.63 |

- **A.** Denied by rule 1
- **B.** Allowed by rule 4
- **C.** Denied by rule 5
- **D.** Allowed by rule 3
