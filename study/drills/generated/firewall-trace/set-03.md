# Trace a packet through a rule table: set 03

Kind `firewall-trace`, seed 3, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind firewall-trace --seed 3 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-03-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port.

## Problem 1

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 143 from 10.42.214.95.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | UDP | 143 | 10.42.142.0/24 |
| 2 | Allow | Inbound | UDP | 143 | 10.42.214.64 - 10.42.214.127 |
| 3 | Deny | Inbound | UDP | 143 | 10.42.214.95 |
| 4 | Deny | Inbound | ALL | 143 | 10.42.214.64 - 10.42.214.127 |
| 5 | Deny | Outbound | TCP | 443 | 10.42.68.123 |
| 6 | Allow | Inbound | TCP | 143 | 10.42.214.95 |

- **A.** Denied by rule 2
- **B.** Denied by rule 4
- **C.** Allowed by rule 2
- **D.** Denied by rule 3

## Problem 2

Which rule decides this packet, and what happens to it? Packet: Outbound UDP port 123 from 10.42.136.151.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | ALL | ALL | ALL |
| 2 | Allow | Outbound | UDP | 123 | 10.42.136.151 |
| 3 | Allow | Inbound | UDP | 123 | 10.42.136.151 |
| 4 | Allow | Outbound | ALL | ALL | 10.42.136.128 - 10.42.136.191 |
| 5 | Deny | Outbound | UDP | ALL | 10.42.136.151 |

- **A.** Allowed by rule 1
- **B.** Denied by rule 1
- **C.** Allowed by rule 2
- **D.** Denied by rule 5

## Problem 3

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 8080 from 10.42.112.49.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | ALL | ALL | ALL |
| 20 | Allow | Inbound | UDP | ALL | 10.42.112.0/24 |
| 30 | Allow | Inbound | TCP | 8080 | 10.42.112.0/24 |
| 40 | Deny | Inbound | TCP | 8080 | 10.42.112.0 - 10.42.112.63 |

- **A.** Allowed by rule 10
- **B.** Denied by rule 40
- **C.** Denied by rule 10
- **D.** Allowed by rule 30

## Problem 4

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 80 from 10.42.104.81.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | TCP | ALL | 10.42.104.64 - 10.42.104.127 |
| 2 | Deny | Inbound | TCP | 80 | 10.42.104.64 - 10.42.104.127 |
| 3 | Allow | Inbound | TCP | ALL | 10.42.104.0/24 |
| 4 | Allow | Inbound | UDP | 80 | 10.42.104.64 - 10.42.104.127 |
| 5 | Deny | Inbound | UDP | ALL | ALL |

- **A.** Denied by rule 2
- **B.** Denied by rule 1
- **C.** Allowed by rule 3
- **D.** Allowed by rule 1

## Problem 5

Which rule decides this packet, and what happens to it? Packet: Outbound UDP port 123 from 10.42.39.94.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Outbound | ALL | ALL | ALL |
| 20 | Deny | Outbound | UDP | 123 | 10.42.39.0/24 |
| 30 | Allow | Outbound | TCP | 123 | 10.42.39.0/24 |
| 40 | Allow | Outbound | UDP | 993 | 10.42.39.64 - 10.42.39.127 |
| 50 | Deny | Outbound | UDP | ALL | 10.42.39.0/24 |
| 60 | Allow | Inbound | TCP | 143 | 10.42.203.0/24 |

- **A.** Denied by rule 20
- **B.** Denied by rule 10
- **C.** Allowed by rule 10
- **D.** Denied by rule 50

## Problem 6

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 53 from 10.42.227.217.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | UDP | 53 | 10.42.227.0/24 |
| 2 | Allow | Inbound | ALL | ALL | ALL |
| 3 | Allow | Inbound | UDP | ALL | 10.42.227.192 - 10.42.227.255 |
| 4 | Allow | Inbound | UDP | 53 | 10.42.227.217 |
| 5 | Deny | Inbound | ALL | 53 | 10.42.227.217 |

- **A.** Denied by rule 1
- **B.** Denied by rule 5
- **C.** Allowed by rule 2
- **D.** Allowed by rule 1

## Problem 7

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 80 from 10.42.59.123.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | TCP | ALL | 10.42.70.159 |
| 2 | Allow | Outbound | TCP | 22 | 10.42.59.123 |
| 3 | Deny | Outbound | ALL | 80 | 10.42.60.33 |
| 4 | Deny | Outbound | UDP | ALL | ALL |
| 5 | Deny | Outbound | TCP | 80 | ALL |
| 6 | Allow | Outbound | TCP | ALL | 10.42.59.123 |

- **A.** Allowed by rule 6
- **B.** Allowed by rule 5
- **C.** Denied by rule 1
- **D.** Denied by rule 5

## Problem 8

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 22 from 10.42.43.35.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | TCP | 123 | 10.42.43.35 |
| 2 | Deny | Inbound | ALL | ALL | 10.42.191.0/24 |
| 3 | Allow | Inbound | TCP | 22 | 10.42.43.0/24 |
| 4 | Deny | Inbound | ALL | 22 | ALL |
| 5 | Deny | Inbound | ALL | 53 | ALL |

- **A.** Denied by rule 1
- **B.** Allowed by rule 3
- **C.** Denied by rule 3
- **D.** Denied by rule 4

## Problem 9

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 993 from 10.42.238.218.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | UDP | 993 | ALL |
| 20 | Deny | Outbound | TCP | 25 | 10.42.189.0 - 10.42.189.63 |
| 30 | Deny | Inbound | UDP | 993 | 10.42.238.0/24 |
| 40 | Allow | Inbound | ALL | 993 | 10.42.102.0/24 |
| 50 | Allow | Inbound | UDP | 993 | 10.42.238.218 |

- **A.** Denied by rule 10
- **B.** Allowed by rule 50
- **C.** Allowed by rule 10
- **D.** Denied by rule 30

## Problem 10

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 993 from 10.42.230.63.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | TCP | ALL | ALL |
| 2 | Deny | Inbound | ALL | 993 | 10.42.230.0/24 |
| 3 | Deny | Inbound | ALL | 993 | ALL |
| 4 | Deny | Inbound | TCP | 993 | 10.42.230.0/24 |
| 5 | Allow | Inbound | ALL | 993 | 10.42.230.63 |
| 6 | Allow | Inbound | ALL | 993 | 10.42.230.0 - 10.42.230.63 |

- **A.** Denied by rule 2
- **B.** Allowed by rule 2
- **C.** Allowed by rule 6
- **D.** Allowed by rule 5

## Problem 11

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 80 from 10.42.173.108.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | TCP | 80 | ALL |
| 2 | Allow | Inbound | TCP | 80 | 10.42.173.108 |
| 3 | Deny | Outbound | ALL | 80 | 10.42.173.108 |
| 4 | Deny | Inbound | TCP | 80 | 10.42.173.0/24 |
| 5 | Deny | Outbound | UDP | ALL | 10.42.173.108 |

- **A.** Allowed by rule 1
- **B.** Denied by rule 3
- **C.** Allowed by rule 2
- **D.** Denied by rule 1

## Problem 12

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 25 from 10.42.207.131.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | ALL | 25 | 10.42.207.128 - 10.42.207.191 |
| 2 | Deny | Inbound | ALL | ALL | 10.42.207.131 |
| 3 | Allow | Inbound | UDP | ALL | ALL |
| 4 | Deny | Inbound | ALL | ALL | ALL |
| 5 | Deny | Inbound | UDP | ALL | 10.42.207.128 - 10.42.207.191 |

- **A.** Denied by rule 5
- **B.** Denied by rule 2
- **C.** Allowed by rule 2
- **D.** Allowed by rule 3
