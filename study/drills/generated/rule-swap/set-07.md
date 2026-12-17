# Which rule swap changes the verdict: set 07

Kind `rule-swap`, seed 7, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind rule-swap --seed 7 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-07-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port. A swap exchanges the places of two rules and leaves every other rule where it is. Choose the one swap that changes whether the packet is allowed or denied.

## Problem 1

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 80 from 10.42.6.247.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | ALL | 80 | 10.42.6.247 |
| 2 | Deny | Outbound | TCP | 80 | 10.42.6.247 |
| 3 | Deny | Inbound | UDP | 53 | 10.42.201.0/24 |
| 4 | Allow | Outbound | UDP | 80 | 10.42.6.0/24 |
| 5 | Allow | Outbound | TCP | ALL | ALL |

- **A.** Swap rules 1 and 5
- **B.** Swap rules 1 and 2
- **C.** Swap rules 2 and 5
- **D.** Swap rules 1 and 3

## Problem 2

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 443 from 10.42.79.16.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | UDP | ALL | 10.42.79.0 - 10.42.79.63 |
| 20 | Allow | Outbound | ALL | 443 | 10.42.1.182 |
| 30 | Allow | Outbound | TCP | ALL | 10.42.22.0/24 |
| 40 | Deny | Outbound | ALL | ALL | 10.42.79.0/24 |
| 50 | Allow | Outbound | TCP | ALL | 10.42.79.16 |

- **A.** Swap rules 20 and 40
- **B.** Swap rules 30 and 40
- **C.** Swap rules 10 and 40
- **D.** Swap rules 20 and 50

## Problem 3

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 123 from 10.42.31.106.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | ALL | ALL | 10.42.31.106 |
| 2 | Allow | Outbound | TCP | 123 | 10.42.31.106 |
| 3 | Allow | Inbound | ALL | 123 | 10.42.31.0/24 |
| 4 | Allow | Inbound | TCP | 22 | 10.42.31.106 |
| 5 | Deny | Inbound | ALL | 123 | 10.42.31.0/24 |

- **A.** Swap rules 3 and 5
- **B.** Swap rules 1 and 2
- **C.** Swap rules 1 and 3
- **D.** Swap rules 1 and 5

## Problem 4

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound UDP port 443 from 10.42.67.60.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | TCP | ALL | 10.42.67.0 - 10.42.67.63 |
| 2 | Allow | Outbound | UDP | 3389 | ALL |
| 3 | Allow | Outbound | UDP | 443 | ALL |
| 4 | Deny | Outbound | ALL | 80 | ALL |
| 5 | Deny | Outbound | ALL | 443 | 10.42.67.60 |

- **A.** Swap rules 2 and 3
- **B.** Swap rules 1 and 3
- **C.** Swap rules 3 and 5
- **D.** Swap rules 3 and 4

## Problem 5

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 993 from 10.42.182.31.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | ALL | ALL | 10.42.242.0/24 |
| 2 | Deny | Outbound | TCP | 993 | 10.42.182.0 - 10.42.182.63 |
| 3 | Allow | Inbound | TCP | 993 | ALL |
| 4 | Allow | Outbound | TCP | 993 | 10.42.182.31 |
| 5 | Deny | Inbound | TCP | 993 | 10.42.182.0/24 |

- **A.** Swap rules 1 and 3
- **B.** Swap rules 3 and 5
- **C.** Swap rules 2 and 3
- **D.** Swap rules 3 and 4

## Problem 6

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound UDP port 123 from 10.42.148.40.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | ALL | 443 | 10.42.148.0 - 10.42.148.63 |
| 20 | Deny | Inbound | ALL | 123 | ALL |
| 30 | Deny | Inbound | TCP | 443 | 10.42.187.221 |
| 40 | Allow | Outbound | ALL | 123 | ALL |
| 50 | Deny | Outbound | ALL | 123 | 10.42.148.0 - 10.42.148.63 |

- **A.** Swap rules 30 and 50
- **B.** Swap rules 20 and 40
- **C.** Swap rules 30 and 40
- **D.** Swap rules 10 and 40

## Problem 7

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 443 from 10.42.171.190.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | ALL | 443 | 10.42.171.190 |
| 2 | Deny | Inbound | TCP | ALL | 10.42.171.190 |
| 3 | Deny | Inbound | ALL | ALL | ALL |
| 4 | Allow | Outbound | ALL | ALL | 10.42.171.128 - 10.42.171.191 |
| 5 | Deny | Inbound | ALL | 443 | ALL |

- **A.** Swap rules 1 and 5
- **B.** Swap rules 1 and 3
- **C.** Swap rules 2 and 4
- **D.** Swap rules 1 and 2

## Problem 8

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 123 from 10.42.148.177.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | ALL | ALL | 10.42.148.128 - 10.42.148.191 |
| 20 | Allow | Inbound | UDP | ALL | ALL |
| 30 | Deny | Inbound | UDP | 123 | 10.42.148.128 - 10.42.148.191 |
| 40 | Allow | Inbound | UDP | ALL | 10.42.148.128 - 10.42.148.191 |
| 50 | Deny | Inbound | ALL | ALL | 10.42.148.128 - 10.42.148.191 |

- **A.** Swap rules 30 and 50
- **B.** Swap rules 10 and 30
- **C.** Swap rules 10 and 40
- **D.** Swap rules 10 and 20

## Problem 9

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 123 from 10.42.208.65.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | UDP | 123 | 10.42.208.64 - 10.42.208.127 |
| 2 | Deny | Inbound | TCP | 123 | ALL |
| 3 | Allow | Inbound | UDP | 123 | 10.42.208.0/24 |
| 4 | Allow | Inbound | TCP | 123 | 10.42.208.64 - 10.42.208.127 |
| 5 | Deny | Inbound | UDP | 123 | 10.42.208.64 - 10.42.208.127 |

- **A.** Swap rules 1 and 4
- **B.** Swap rules 1 and 5
- **C.** Swap rules 1 and 2
- **D.** Swap rules 1 and 3

## Problem 10

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound UDP port 123 from 10.42.61.25.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | TCP | 123 | 10.42.61.0 - 10.42.61.63 |
| 2 | Allow | Outbound | UDP | 123 | ALL |
| 3 | Deny | Outbound | UDP | 123 | 10.42.61.25 |
| 4 | Deny | Outbound | UDP | 123 | 10.42.61.0 - 10.42.61.63 |
| 5 | Allow | Inbound | UDP | 123 | ALL |

- **A.** Swap rules 1 and 2
- **B.** Swap rules 3 and 4
- **C.** Swap rules 3 and 5
- **D.** Swap rules 2 and 5

## Problem 11

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 3389 from 10.42.136.138.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | TCP | ALL | 10.42.136.138 |
| 20 | Deny | Outbound | ALL | 3389 | ALL |
| 30 | Deny | Inbound | TCP | ALL | 10.42.136.128 - 10.42.136.191 |
| 40 | Deny | Inbound | UDP | 3389 | 10.42.136.128 - 10.42.136.191 |
| 50 | Allow | Inbound | TCP | 123 | 10.42.136.0/24 |

- **A.** Swap rules 10 and 20
- **B.** Swap rules 30 and 40
- **C.** Swap rules 20 and 30
- **D.** Swap rules 10 and 30

## Problem 12

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound UDP port 25 from 10.42.42.90.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | UDP | ALL | 10.42.42.90 |
| 2 | Allow | Outbound | UDP | 25 | 10.42.185.0 - 10.42.185.63 |
| 3 | Allow | Outbound | UDP | ALL | ALL |
| 4 | Deny | Outbound | UDP | 25 | 10.42.42.0/24 |
| 5 | Deny | Outbound | ALL | ALL | 10.42.42.90 |

- **A.** Swap rules 1 and 2
- **B.** Swap rules 4 and 5
- **C.** Swap rules 1 and 3
- **D.** Swap rules 1 and 4
