# Which rule swap changes the verdict: set 08

Kind `rule-swap`, seed 8, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind rule-swap --seed 8 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-08-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port. A swap exchanges the places of two rules and leaves every other rule where it is. Choose the one swap that changes whether the packet is allowed or denied.

## Problem 1

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 3389 from 10.42.194.143.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | TCP | 3389 | 10.42.194.0/24 |
| 20 | Allow | Inbound | TCP | 3389 | 10.42.167.192 - 10.42.167.255 |
| 30 | Deny | Inbound | TCP | 80 | 10.42.194.143 |
| 40 | Allow | Inbound | TCP | 3389 | 10.42.194.128 - 10.42.194.191 |
| 50 | Allow | Inbound | TCP | ALL | ALL |

- **A.** Swap rules 10 and 20
- **B.** Swap rules 40 and 50
- **C.** Swap rules 10 and 30
- **D.** Swap rules 10 and 40

## Problem 2

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound UDP port 53 from 10.42.154.62.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Outbound | ALL | 53 | ALL |
| 20 | Deny | Outbound | ALL | 53 | 10.42.154.0 - 10.42.154.63 |
| 30 | Deny | Inbound | UDP | 53 | 10.42.154.62 |
| 40 | Deny | Outbound | ALL | 53 | ALL |
| 50 | Allow | Outbound | UDP | 3389 | 10.42.154.0/24 |

- **A.** Swap rules 10 and 30
- **B.** Swap rules 20 and 40
- **C.** Swap rules 20 and 30
- **D.** Swap rules 40 and 50

## Problem 3

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 53 from 10.42.8.158.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | UDP | ALL | 10.42.74.64 - 10.42.74.127 |
| 20 | Deny | Inbound | UDP | 53 | 10.42.8.0/24 |
| 30 | Allow | Inbound | ALL | ALL | 10.42.224.192 - 10.42.224.255 |
| 40 | Allow | Inbound | UDP | 53 | 10.42.8.158 |
| 50 | Allow | Outbound | TCP | 80 | 10.42.107.0/24 |

- **A.** Swap rules 10 and 40
- **B.** Swap rules 40 and 50
- **C.** Swap rules 20 and 30
- **D.** Swap rules 10 and 20

## Problem 4

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 123 from 10.42.182.89.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | UDP | 123 | 10.42.182.89 |
| 20 | Deny | Inbound | UDP | ALL | 10.42.227.0/24 |
| 30 | Deny | Inbound | ALL | ALL | 10.42.182.0/24 |
| 40 | Deny | Inbound | UDP | 123 | 10.42.182.89 |
| 50 | Deny | Inbound | ALL | 993 | 10.42.182.0/24 |

- **A.** Swap rules 30 and 40
- **B.** Swap rules 10 and 50
- **C.** Swap rules 10 and 20
- **D.** Swap rules 20 and 40

## Problem 5

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 25 from 10.42.190.151.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | TCP | 25 | 10.42.77.0/24 |
| 2 | Deny | Inbound | UDP | 25 | 10.42.190.151 |
| 3 | Allow | Inbound | ALL | ALL | ALL |
| 4 | Allow | Inbound | TCP | 25 | 10.42.150.128 - 10.42.150.191 |
| 5 | Deny | Inbound | TCP | ALL | 10.42.190.128 - 10.42.190.191 |

- **A.** Swap rules 2 and 3
- **B.** Swap rules 1 and 3
- **C.** Swap rules 3 and 4
- **D.** Swap rules 3 and 5

## Problem 6

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 143 from 10.42.223.223.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | TCP | 143 | ALL |
| 20 | Deny | Outbound | TCP | 143 | 10.42.223.192 - 10.42.223.255 |
| 30 | Deny | Inbound | ALL | 143 | 10.42.223.192 - 10.42.223.255 |
| 40 | Allow | Inbound | TCP | 143 | 10.42.223.223 |
| 50 | Allow | Inbound | ALL | 143 | ALL |

- **A.** Swap rules 10 and 50
- **B.** Swap rules 10 and 30
- **C.** Swap rules 30 and 50
- **D.** Swap rules 10 and 40

## Problem 7

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 53 from 10.42.112.193.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | TCP | 22 | 10.42.175.0/24 |
| 2 | Allow | Inbound | UDP | 53 | 10.42.112.0/24 |
| 3 | Deny | Inbound | UDP | ALL | 10.42.112.0/24 |
| 4 | Allow | Inbound | TCP | ALL | ALL |
| 5 | Allow | Inbound | ALL | ALL | 10.42.112.193 |

- **A.** Swap rules 2 and 3
- **B.** Swap rules 3 and 5
- **C.** Swap rules 2 and 5
- **D.** Swap rules 1 and 2

## Problem 8

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 8080 from 10.42.67.129.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | TCP | 8080 | 10.42.67.129 |
| 2 | Deny | Outbound | TCP | ALL | 10.42.67.128 - 10.42.67.191 |
| 3 | Allow | Outbound | ALL | 143 | 10.42.67.128 - 10.42.67.191 |
| 4 | Allow | Outbound | TCP | ALL | ALL |
| 5 | Allow | Outbound | UDP | ALL | 10.42.67.0/24 |

- **A.** Swap rules 3 and 4
- **B.** Swap rules 2 and 4
- **C.** Swap rules 1 and 2
- **D.** Swap rules 2 and 3

## Problem 9

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 993 from 10.42.143.60.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | ALL | 10.42.143.0/24 |
| 2 | Allow | Outbound | UDP | 22 | 10.42.124.128 - 10.42.124.191 |
| 3 | Deny | Inbound | TCP | 993 | 10.42.143.60 |
| 4 | Allow | Inbound | ALL | 123 | ALL |
| 5 | Deny | Inbound | ALL | 993 | 10.42.143.0 - 10.42.143.63 |

- **A.** Swap rules 2 and 5
- **B.** Swap rules 1 and 2
- **C.** Swap rules 1 and 4
- **D.** Swap rules 3 and 5

## Problem 10

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 8080 from 10.42.116.1.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Outbound | TCP | 8080 | 10.42.82.0 - 10.42.82.63 |
| 20 | Deny | Outbound | ALL | ALL | 10.42.195.71 |
| 30 | Deny | Outbound | TCP | 8080 | 10.42.116.0/24 |
| 40 | Allow | Outbound | TCP | 8080 | ALL |
| 50 | Allow | Outbound | TCP | 25 | 10.42.116.1 |

- **A.** Swap rules 40 and 50
- **B.** Swap rules 20 and 30
- **C.** Swap rules 10 and 30
- **D.** Swap rules 30 and 40

## Problem 11

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 3389 from 10.42.173.4.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | UDP | 22 | 10.42.240.0/24 |
| 2 | Deny | Outbound | UDP | 53 | 10.42.60.0/24 |
| 3 | Allow | Inbound | TCP | ALL | 10.42.173.4 |
| 4 | Deny | Inbound | ALL | 3389 | 10.42.173.4 |
| 5 | Deny | Inbound | UDP | 3389 | 10.42.173.4 |

- **A.** Swap rules 4 and 5
- **B.** Swap rules 1 and 3
- **C.** Swap rules 2 and 3
- **D.** Swap rules 1 and 4

## Problem 12

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 80 from 10.42.93.24.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | TCP | 80 | ALL |
| 20 | Allow | Inbound | ALL | 80 | 10.42.93.24 |
| 30 | Allow | Inbound | ALL | 80 | 10.42.93.0/24 |
| 40 | Allow | Outbound | ALL | 80 | ALL |
| 50 | Deny | Inbound | TCP | ALL | 10.42.93.0/24 |

- **A.** Swap rules 10 and 50
- **B.** Swap rules 10 and 30
- **C.** Swap rules 20 and 30
- **D.** Swap rules 20 and 50
