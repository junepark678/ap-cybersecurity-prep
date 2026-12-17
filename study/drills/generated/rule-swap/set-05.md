# Which rule swap changes the verdict: set 05

Kind `rule-swap`, seed 5, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind rule-swap --seed 5 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-05-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port. A swap exchanges the places of two rules and leaves every other rule where it is. Choose the one swap that changes whether the packet is allowed or denied.

## Problem 1

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 53 from 10.42.34.111.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | ALL | ALL | 10.42.34.64 - 10.42.34.127 |
| 20 | Deny | Outbound | ALL | 3389 | 10.42.34.64 - 10.42.34.127 |
| 30 | Allow | Outbound | TCP | 443 | ALL |
| 40 | Allow | Outbound | UDP | ALL | 10.42.34.64 - 10.42.34.127 |
| 50 | Allow | Outbound | TCP | 53 | 10.42.34.0/24 |

- **A.** Swap rules 10 and 30
- **B.** Swap rules 10 and 40
- **C.** Swap rules 10 and 50
- **D.** Swap rules 10 and 20

## Problem 2

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 443 from 10.42.16.1.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | ALL | 443 | 10.42.16.0/24 |
| 2 | Allow | Outbound | TCP | 443 | ALL |
| 3 | Deny | Inbound | ALL | 443 | 10.42.16.0 - 10.42.16.63 |
| 4 | Deny | Outbound | TCP | 3389 | ALL |
| 5 | Allow | Outbound | ALL | 443 | ALL |

- **A.** Swap rules 2 and 3
- **B.** Swap rules 1 and 5
- **C.** Swap rules 2 and 5
- **D.** Swap rules 4 and 5

## Problem 3

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound UDP port 143 from 10.42.45.41.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | UDP | 143 | 10.42.45.0 - 10.42.45.63 |
| 2 | Deny | Outbound | UDP | 143 | ALL |
| 3 | Allow | Outbound | UDP | ALL | 10.42.45.0/24 |
| 4 | Allow | Outbound | ALL | 143 | 10.42.96.205 |
| 5 | Allow | Outbound | UDP | ALL | 10.42.45.0/24 |

- **A.** Swap rules 2 and 5
- **B.** Swap rules 1 and 3
- **C.** Swap rules 1 and 2
- **D.** Swap rules 2 and 3

## Problem 4

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 22 from 10.42.145.163.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | TCP | 22 | 10.42.145.128 - 10.42.145.191 |
| 20 | Allow | Inbound | TCP | 22 | 10.42.125.0/24 |
| 30 | Deny | Inbound | TCP | 22 | 10.42.145.128 - 10.42.145.191 |
| 40 | Allow | Inbound | UDP | 22 | 10.42.145.163 |
| 50 | Deny | Inbound | ALL | 993 | 10.42.145.163 |

- **A.** Swap rules 10 and 20
- **B.** Swap rules 30 and 50
- **C.** Swap rules 20 and 30
- **D.** Swap rules 10 and 50

## Problem 5

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 8080 from 10.42.173.108.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Outbound | TCP | 8080 | 10.42.173.0/24 |
| 20 | Deny | Outbound | TCP | 8080 | ALL |
| 30 | Allow | Outbound | TCP | 8080 | ALL |
| 40 | Allow | Outbound | TCP | ALL | 10.42.25.0/24 |
| 50 | Deny | Outbound | UDP | 8080 | 10.42.173.0/24 |

- **A.** Swap rules 20 and 50
- **B.** Swap rules 10 and 20
- **C.** Swap rules 10 and 30
- **D.** Swap rules 20 and 30

## Problem 6

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 123 from 10.42.16.19.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | UDP | 123 | 10.42.16.0 - 10.42.16.63 |
| 20 | Allow | Inbound | UDP | 123 | 10.42.16.0 - 10.42.16.63 |
| 30 | Deny | Inbound | TCP | ALL | 10.42.16.0 - 10.42.16.63 |
| 40 | Deny | Inbound | UDP | 123 | 10.42.16.0 - 10.42.16.63 |
| 50 | Deny | Inbound | ALL | 25 | 10.42.16.0/24 |

- **A.** Swap rules 10 and 20
- **B.** Swap rules 20 and 40
- **C.** Swap rules 10 and 40
- **D.** Swap rules 10 and 50

## Problem 7

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 22 from 10.42.196.231.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | ALL | 10.42.196.0/24 |
| 2 | Allow | Inbound | TCP | 22 | 10.42.196.231 |
| 3 | Deny | Inbound | TCP | 22 | 10.42.196.192 - 10.42.196.255 |
| 4 | Deny | Inbound | ALL | 22 | 10.42.196.231 |
| 5 | Allow | Outbound | ALL | 22 | 10.42.196.192 - 10.42.196.255 |

- **A.** Swap rules 1 and 2
- **B.** Swap rules 3 and 4
- **C.** Swap rules 1 and 4
- **D.** Swap rules 1 and 5

## Problem 8

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 123 from 10.42.128.185.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | ALL | 123 | 10.42.128.185 |
| 2 | Deny | Outbound | TCP | 80 | 10.42.182.0/24 |
| 3 | Allow | Inbound | UDP | ALL | 10.42.128.0/24 |
| 4 | Deny | Outbound | UDP | 123 | 10.42.128.185 |
| 5 | Allow | Inbound | UDP | 53 | 10.42.128.185 |

- **A.** Swap rules 1 and 2
- **B.** Swap rules 3 and 4
- **C.** Swap rules 1 and 3
- **D.** Swap rules 3 and 5

## Problem 9

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 8080 from 10.42.116.135.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | ALL | ALL | 10.42.116.128 - 10.42.116.191 |
| 2 | Deny | Outbound | UDP | 123 | 10.42.41.0/24 |
| 3 | Deny | Inbound | ALL | 22 | 10.42.116.0/24 |
| 4 | Deny | Inbound | TCP | ALL | 10.42.139.0/24 |
| 5 | Allow | Inbound | TCP | 8080 | 10.42.116.0/24 |

- **A.** Swap rules 1 and 3
- **B.** Swap rules 1 and 2
- **C.** Swap rules 1 and 4
- **D.** Swap rules 1 and 5

## Problem 10

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 143 from 10.42.37.70.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | TCP | 143 | 10.42.37.64 - 10.42.37.127 |
| 20 | Deny | Outbound | TCP | 143 | 10.42.37.0/24 |
| 30 | Deny | Inbound | UDP | 143 | ALL |
| 40 | Allow | Inbound | ALL | 143 | 10.42.37.64 - 10.42.37.127 |
| 50 | Allow | Inbound | ALL | 143 | 10.42.172.0/24 |

- **A.** Swap rules 20 and 40
- **B.** Swap rules 10 and 20
- **C.** Swap rules 10 and 30
- **D.** Swap rules 10 and 40

## Problem 11

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 443 from 10.42.73.57.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | ALL | 443 | ALL |
| 2 | Deny | Inbound | TCP | 443 | ALL |
| 3 | Allow | Inbound | UDP | ALL | 10.42.73.0/24 |
| 4 | Deny | Outbound | UDP | 53 | 10.42.174.154 |
| 5 | Allow | Inbound | TCP | ALL | 10.42.73.0/24 |

- **A.** Swap rules 1 and 3
- **B.** Swap rules 1 and 2
- **C.** Swap rules 1 and 4
- **D.** Swap rules 1 and 5

## Problem 12

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 25 from 10.42.100.128.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | ALL | ALL | ALL |
| 20 | Allow | Outbound | UDP | 25 | 10.42.100.128 - 10.42.100.191 |
| 30 | Allow | Inbound | UDP | ALL | 10.42.100.128 |
| 40 | Allow | Inbound | UDP | 80 | 10.42.100.128 - 10.42.100.191 |
| 50 | Deny | Outbound | TCP | 8080 | 10.42.7.0/24 |

- **A.** Swap rules 30 and 50
- **B.** Swap rules 30 and 40
- **C.** Swap rules 10 and 30
- **D.** Swap rules 10 and 20
