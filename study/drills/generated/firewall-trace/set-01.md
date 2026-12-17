# Trace a packet through a rule table: set 01

Kind `firewall-trace`, seed 1, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind firewall-trace --seed 1 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-01-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port.

## Problem 1

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 143 from 10.42.199.230.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | TCP | 143 | 10.42.152.64 - 10.42.152.127 |
| 20 | Allow | Inbound | TCP | 143 | 10.42.199.192 - 10.42.199.255 |
| 30 | Allow | Inbound | TCP | 22 | 10.42.199.192 - 10.42.199.255 |
| 40 | Deny | Inbound | ALL | 143 | 10.42.199.192 - 10.42.199.255 |
| 50 | Allow | Inbound | UDP | 143 | 10.42.199.0/24 |
| 60 | Allow | Inbound | UDP | 143 | 10.42.199.192 - 10.42.199.255 |

- **A.** Allowed by rule 20
- **B.** Allowed by rule 10
- **C.** Denied by rule 40
- **D.** Denied by rule 20

## Problem 2

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 3389 from 10.42.64.117.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | ALL | 3389 | 10.42.208.0/24 |
| 2 | Deny | Inbound | ALL | 3389 | 10.42.64.117 |
| 3 | Allow | Inbound | ALL | 3389 | 10.42.77.0/24 |
| 4 | Allow | Inbound | ALL | ALL | ALL |
| 5 | Deny | Inbound | TCP | 3389 | 10.42.64.117 |

- **A.** Denied by rule 5
- **B.** Allowed by rule 4
- **C.** Denied by rule 2
- **D.** Allowed by rule 2

## Problem 3

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 443 from 10.42.94.145.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | 443 | 10.42.94.128 - 10.42.94.191 |
| 2 | Allow | Outbound | TCP | 443 | 10.42.220.0 - 10.42.220.63 |
| 3 | Deny | Outbound | ALL | 443 | 10.42.94.128 - 10.42.94.191 |
| 4 | Deny | Outbound | ALL | 443 | 10.42.152.0/24 |
| 5 | Allow | Outbound | TCP | ALL | 10.42.94.145 |
| 6 | Allow | Outbound | ALL | 443 | ALL |

- **A.** Allowed by rule 5
- **B.** Denied by rule 3
- **C.** Allowed by rule 6
- **D.** Allowed by rule 3

## Problem 4

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 80 from 10.42.244.230.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | TCP | ALL | ALL |
| 20 | Allow | Outbound | ALL | 80 | 10.42.244.192 - 10.42.244.255 |
| 30 | Allow | Inbound | UDP | 123 | 10.42.212.128 - 10.42.212.191 |
| 40 | Allow | Inbound | UDP | 443 | 10.42.189.192 - 10.42.189.255 |
| 50 | Allow | Outbound | ALL | ALL | 10.42.244.192 - 10.42.244.255 |

- **A.** Allowed by rule 50
- **B.** Allowed by rule 20
- **C.** Denied by rule 10
- **D.** Allowed by rule 10

## Problem 5

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 8080 from 10.42.165.35.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | ALL | 8080 | 10.42.165.0 - 10.42.165.63 |
| 2 | Deny | Outbound | TCP | 8080 | 10.42.165.0/24 |
| 3 | Allow | Inbound | ALL | ALL | 10.42.165.0/24 |
| 4 | Deny | Inbound | UDP | ALL | 10.42.165.0/24 |
| 5 | Allow | Inbound | TCP | 8080 | 10.42.165.35 |

- **A.** Allowed by rule 3
- **B.** Allowed by rule 5
- **C.** Denied by rule 1
- **D.** Allowed by rule 1

## Problem 6

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 443 from 10.42.166.118.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | UDP | 993 | 10.42.213.0/24 |
| 2 | Deny | Outbound | TCP | 443 | 10.42.166.64 - 10.42.166.127 |
| 3 | Deny | Outbound | TCP | 443 | ALL |
| 4 | Allow | Outbound | ALL | ALL | 10.42.166.64 - 10.42.166.127 |
| 5 | Deny | Outbound | UDP | 443 | 10.42.166.0/24 |

- **A.** Denied by rule 2
- **B.** Denied by rule 1
- **C.** Allowed by rule 4
- **D.** Allowed by rule 2

## Problem 7

Which rule decides this packet, and what happens to it? Packet: Outbound TCP port 993 from 10.42.111.63.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | ALL | 993 | ALL |
| 2 | Allow | Inbound | TCP | 993 | 10.42.111.0 - 10.42.111.63 |
| 3 | Allow | Outbound | TCP | 993 | ALL |
| 4 | Allow | Outbound | ALL | ALL | 10.42.111.0/24 |
| 5 | Deny | Outbound | TCP | 993 | 10.42.199.133 |

- **A.** Allowed by rule 3
- **B.** Allowed by rule 4
- **C.** Denied by rule 1
- **D.** Allowed by rule 1

## Problem 8

Which rule decides this packet, and what happens to it? Packet: Outbound UDP port 53 from 10.42.35.102.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | UDP | ALL | 10.42.35.64 - 10.42.35.127 |
| 20 | Allow | Outbound | ALL | 53 | 10.42.35.102 |
| 30 | Allow | Inbound | TCP | 8080 | 10.42.160.0/24 |
| 40 | Deny | Outbound | UDP | ALL | 10.42.35.64 - 10.42.35.127 |
| 50 | Allow | Outbound | ALL | 53 | 10.42.35.0/24 |
| 60 | Deny | Inbound | UDP | 53 | 10.42.35.64 - 10.42.35.127 |

- **A.** Allowed by rule 20
- **B.** Denied by rule 10
- **C.** Allowed by rule 50
- **D.** Allowed by rule 10

## Problem 9

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 80 from 10.42.119.100.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | TCP | ALL | 10.42.119.100 |
| 2 | Deny | Outbound | TCP | ALL | ALL |
| 3 | Allow | Inbound | TCP | 80 | 10.42.119.64 - 10.42.119.127 |
| 4 | Allow | Inbound | TCP | 80 | 10.42.185.64 - 10.42.185.127 |

- **A.** Denied by rule 2
- **B.** Allowed by rule 1
- **C.** Allowed by rule 3
- **D.** Denied by rule 1

## Problem 10

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 993 from 10.42.250.214.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | ALL | 993 | 10.42.250.192 - 10.42.250.255 |
| 20 | Deny | Inbound | ALL | 993 | 10.42.250.214 |
| 30 | Allow | Inbound | UDP | 993 | 10.42.250.0/24 |
| 40 | Allow | Inbound | UDP | 993 | 10.42.250.0/24 |
| 50 | Allow | Inbound | ALL | 993 | 10.42.144.22 |

- **A.** Denied by rule 20
- **B.** Allowed by rule 10
- **C.** Denied by rule 10
- **D.** Allowed by rule 40

## Problem 11

Which rule decides this packet, and what happens to it? Packet: Inbound TCP port 143 from 10.42.230.22.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | UDP | 22 | 10.42.254.0/24 |
| 20 | Deny | Inbound | ALL | ALL | 10.42.157.128 - 10.42.157.191 |
| 30 | Deny | Inbound | TCP | ALL | ALL |
| 40 | Allow | Inbound | TCP | 143 | 10.42.230.22 |
| 50 | Allow | Inbound | ALL | 143 | 10.42.230.0 - 10.42.230.63 |
| 60 | Deny | Inbound | ALL | ALL | ALL |

- **A.** Allowed by rule 40
- **B.** Denied by rule 30
- **C.** Allowed by rule 50
- **D.** Denied by rule 60

## Problem 12

Which rule decides this packet, and what happens to it? Packet: Inbound UDP port 123 from 10.42.223.182.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | ALL | 123 | 10.42.223.182 |
| 20 | Allow | Inbound | TCP | 123 | 10.42.223.128 - 10.42.223.191 |
| 30 | Allow | Inbound | UDP | 123 | 10.42.223.0/24 |
| 40 | Allow | Inbound | UDP | ALL | 10.42.223.182 |
| 50 | Deny | Outbound | UDP | 123 | 10.42.223.182 |
| 60 | Allow | Outbound | UDP | 123 | 10.42.223.128 - 10.42.223.191 |

- **A.** Denied by rule 10
- **B.** Allowed by rule 10
- **C.** Allowed by rule 30
- **D.** Allowed by rule 40
