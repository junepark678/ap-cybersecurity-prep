# Trace a packet through a rule table: set 09

Kind `firewall-trace`, seed 9, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind firewall-trace --seed 9 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-09-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port.

## Problem 1

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 80 from 10.42.189.160.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | ALL | 10.42.189.128 - 10.42.189.191 |
| 2 | Deny | Outbound | TCP | ALL | ALL |
| 3 | Allow | Outbound | TCP | 80 | 10.42.189.160 |
| 4 | Deny | Outbound | TCP | ALL | 10.42.189.0/24 |
| 5 | Allow | Outbound | ALL | ALL | 10.42.189.0/24 |

- **A.** Allowed by rule 3
- **B.** Allowed by rule 2
- **C.** Denied by rule 2
- **D.** Allowed by rule 5

## Problem 2

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 443 from 10.42.17.18.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | TCP | 443 | 10.42.17.18 |
| 2 | Deny | Inbound | UDP | 123 | 10.42.220.128 - 10.42.220.191 |
| 3 | Allow | Inbound | TCP | ALL | 10.42.17.18 |
| 4 | Allow | Outbound | TCP | 443 | 10.42.17.18 |

- **A.** Denied by rule 2
- **B.** Allowed by rule 1
- **C.** Denied by rule 1
- **D.** Allowed by rule 4

## Problem 3

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 22 from 10.42.21.127.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | TCP | 22 | 10.42.21.64 - 10.42.21.127 |
| 20 | Deny | Inbound | ALL | 22 | 10.42.21.64 - 10.42.21.127 |
| 30 | Allow | Inbound | UDP | 443 | 10.42.63.64 - 10.42.63.127 |
| 40 | Allow | Outbound | TCP | ALL | 10.42.21.64 - 10.42.21.127 |
| 50 | Deny | Outbound | TCP | 22 | ALL |

- **A.** Denied by rule 50
- **B.** Denied by rule 10
- **C.** Denied by rule 40
- **D.** Allowed by rule 40

## Problem 4

Which rule decides this packet, and what happens to it? Packet: Outbound UDP port 123 from 10.42.179.173.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Outbound | ALL | 123 | 10.42.179.173 |
| 20 | Allow | Outbound | UDP | ALL | ALL |
| 30 | Deny | Outbound | ALL | 123 | 10.42.179.173 |
| 40 | Allow | Inbound | ALL | 123 | 10.42.179.173 |

- **A.** Denied by rule 30
- **B.** Allowed by rule 20
- **C.** Denied by rule 10
- **D.** Allowed by rule 10

## Problem 5

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 993 from 10.42.156.251.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | ALL | 993 | 10.42.216.0/24 |
| 2 | Allow | Inbound | TCP | 993 | 10.42.156.0/24 |
| 3 | Allow | Inbound | ALL | 443 | 10.42.156.0/24 |
| 4 | Allow | Inbound | TCP | 993 | 10.42.156.0/24 |
| 5 | Deny | Inbound | TCP | 993 | 10.42.156.192 - 10.42.156.255 |
| 6 | Deny | Outbound | UDP | 22 | 10.42.13.0 - 10.42.13.63 |

- **A.** Denied by rule 2
- **B.** Denied by rule 1
- **C.** Allowed by rule 2
- **D.** Denied by rule 5

## Problem 6

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 22 from 10.42.71.235.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | ALL | 22 | 10.42.71.0/24 |
| 2 | Allow | Inbound | TCP | 22 | ALL |
| 3 | Deny | Inbound | ALL | 22 | ALL |
| 4 | Deny | Inbound | TCP | ALL | 10.42.240.0/24 |
| 5 | Allow | Inbound | TCP | 25 | 10.42.71.0/24 |
| 6 | Allow | Outbound | TCP | 22 | 10.42.71.235 |

- **A.** Allowed by rule 1
- **B.** Allowed by rule 2
- **C.** Denied by rule 3
- **D.** Denied by rule 1

## Problem 7

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 22 from 10.42.221.4.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | TCP | 22 | 10.42.221.0 - 10.42.221.63 |
| 20 | Allow | Outbound | ALL | 22 | 10.42.221.0 - 10.42.221.63 |
| 30 | Allow | Inbound | ALL | 22 | ALL |
| 40 | Allow | Inbound | TCP | 993 | ALL |
| 50 | Deny | Inbound | TCP | 8080 | ALL |
| 60 | Deny | Inbound | TCP | 22 | 10.42.221.0/24 |

- **A.** Denied by rule 30
- **B.** Allowed by rule 30
- **C.** Denied by rule 10
- **D.** Denied by rule 60

## Problem 8

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 3389 from 10.42.94.217.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | TCP | 3389 | 10.42.94.192 - 10.42.94.255 |
| 20 | Allow | Outbound | ALL | 8080 | 10.42.94.0/24 |
| 30 | Deny | Outbound | TCP | 3389 | ALL |
| 40 | Allow | Outbound | TCP | 443 | ALL |
| 50 | Allow | Inbound | UDP | 993 | 10.42.171.0/24 |
| 60 | Allow | Outbound | ALL | 3389 | 10.42.94.217 |

- **A.** Allowed by rule 60
- **B.** Denied by rule 10
- **C.** Allowed by rule 20
- **D.** Allowed by rule 10

## Problem 9

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 993 from 10.42.249.227.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | TCP | ALL | ALL |
| 20 | Allow | Inbound | ALL | 993 | ALL |
| 30 | Deny | Inbound | TCP | 993 | 10.42.249.227 |
| 40 | Deny | Inbound | UDP | 993 | ALL |
| 50 | Allow | Outbound | TCP | 993 | ALL |
| 60 | Allow | Inbound | TCP | 993 | 10.42.249.227 |

- **A.** Allowed by rule 10
- **B.** Allowed by rule 60
- **C.** Denied by rule 10
- **D.** Denied by rule 30

## Problem 10

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 993 from 10.42.47.27.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | ALL | 3389 | 10.42.47.27 |
| 2 | Allow | Outbound | ALL | ALL | 10.42.47.0 - 10.42.47.63 |
| 3 | Deny | Outbound | TCP | 993 | 10.42.47.0/24 |
| 4 | Allow | Outbound | TCP | 993 | 10.42.47.0/24 |

- **A.** Allowed by rule 4
- **B.** Allowed by rule 2
- **C.** Denied by rule 3
- **D.** Denied by rule 2

## Problem 11

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 143 from 10.42.131.105.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | TCP | 143 | 10.42.131.0/24 |
| 20 | Allow | Outbound | TCP | ALL | 10.42.131.64 - 10.42.131.127 |
| 30 | Deny | Outbound | ALL | 143 | 10.42.131.105 |
| 40 | Deny | Outbound | TCP | 143 | 10.42.131.0/24 |
| 50 | Deny | Outbound | UDP | 143 | 10.42.131.105 |
| 60 | Allow | Outbound | ALL | 53 | ALL |

- **A.** Allowed by rule 20
- **B.** Allowed by rule 10
- **C.** Denied by rule 10
- **D.** Denied by rule 40

## Problem 12

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 53 from 10.42.77.169.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | UDP | 53 | 10.42.77.0/24 |
| 20 | Allow | Inbound | ALL | 53 | 10.42.77.0/24 |
| 30 | Deny | Inbound | UDP | 53 | 10.42.77.128 - 10.42.77.191 |
| 40 | Allow | Inbound | ALL | 53 | 10.42.250.47 |

- **A.** Allowed by rule 20
- **B.** Denied by rule 30
- **C.** Denied by rule 20
- **D.** Denied by rule 10
