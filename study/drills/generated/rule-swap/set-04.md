# Which rule swap changes the verdict: set 04

Kind `rule-swap`, seed 4, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind rule-swap --seed 4 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-04-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port. A swap exchanges the places of two rules and leaves every other rule where it is. Choose the one swap that changes whether the packet is allowed or denied.

## Problem 1

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 25 from 10.42.32.56.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | TCP | ALL | 10.42.32.56 |
| 2 | Allow | Inbound | TCP | ALL | ALL |
| 3 | Deny | Inbound | ALL | 25 | ALL |
| 4 | Allow | Inbound | UDP | 25 | 10.42.32.0/24 |
| 5 | Deny | Outbound | ALL | 25 | 10.42.32.0/24 |

- **A.** Swap rules 3 and 5
- **B.** Swap rules 3 and 4
- **C.** Swap rules 2 and 5
- **D.** Swap rules 1 and 2

## Problem 2

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 80 from 10.42.19.78.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | TCP | 80 | 10.42.19.78 |
| 20 | Deny | Inbound | TCP | 80 | 10.42.157.128 - 10.42.157.191 |
| 30 | Allow | Inbound | ALL | ALL | 10.42.19.64 - 10.42.19.127 |
| 40 | Deny | Inbound | TCP | 80 | 10.42.19.64 - 10.42.19.127 |
| 50 | Deny | Inbound | TCP | 993 | 10.42.19.64 - 10.42.19.127 |

- **A.** Swap rules 30 and 40
- **B.** Swap rules 10 and 20
- **C.** Swap rules 10 and 50
- **D.** Swap rules 10 and 40

## Problem 3

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 993 from 10.42.16.67.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | TCP | 993 | ALL |
| 2 | Deny | Outbound | UDP | 53 | 10.42.239.0/24 |
| 3 | Allow | Inbound | ALL | 993 | 10.42.16.0/24 |
| 4 | Allow | Outbound | TCP | 993 | 10.42.16.64 - 10.42.16.127 |
| 5 | Deny | Inbound | UDP | 993 | 10.42.16.67 |

- **A.** Swap rules 2 and 3
- **B.** Swap rules 1 and 3
- **C.** Swap rules 3 and 5
- **D.** Swap rules 1 and 2

## Problem 4

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 993 from 10.42.171.179.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | ALL | 993 | 10.42.171.128 - 10.42.171.191 |
| 2 | Allow | Outbound | UDP | 53 | 10.42.93.58 |
| 3 | Deny | Inbound | TCP | 993 | 10.42.171.179 |
| 4 | Deny | Inbound | UDP | 993 | 10.42.171.128 - 10.42.171.191 |
| 5 | Allow | Inbound | ALL | 443 | ALL |

- **A.** Swap rules 1 and 2
- **B.** Swap rules 1 and 5
- **C.** Swap rules 3 and 5
- **D.** Swap rules 2 and 3

## Problem 5

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 443 from 10.42.98.40.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Outbound | TCP | ALL | ALL |
| 20 | Deny | Outbound | ALL | 53 | 10.42.98.40 |
| 30 | Deny | Outbound | TCP | 443 | ALL |
| 40 | Deny | Outbound | TCP | 25 | ALL |
| 50 | Deny | Inbound | TCP | ALL | 10.42.98.0/24 |

- **A.** Swap rules 30 and 50
- **B.** Swap rules 10 and 50
- **C.** Swap rules 10 and 20
- **D.** Swap rules 20 and 30

## Problem 6

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 22 from 10.42.197.200.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | TCP | 22 | ALL |
| 2 | Deny | Inbound | UDP | 22 | 10.42.197.192 - 10.42.197.255 |
| 3 | Deny | Inbound | TCP | 22 | ALL |
| 4 | Deny | Outbound | UDP | 143 | 10.42.242.0/24 |
| 5 | Allow | Inbound | TCP | ALL | 10.42.197.192 - 10.42.197.255 |

- **A.** Swap rules 3 and 4
- **B.** Swap rules 1 and 5
- **C.** Swap rules 1 and 3
- **D.** Swap rules 2 and 3

## Problem 7

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 143 from 10.42.27.91.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | ALL | 143 | 10.42.27.0/24 |
| 20 | Allow | Inbound | TCP | 143 | 10.42.27.91 |
| 30 | Deny | Inbound | ALL | 143 | ALL |
| 40 | Allow | Inbound | ALL | 143 | 10.42.27.91 |
| 50 | Deny | Inbound | TCP | ALL | 10.42.27.0/24 |

- **A.** Swap rules 10 and 40
- **B.** Swap rules 10 and 20
- **C.** Swap rules 10 and 50
- **D.** Swap rules 40 and 50

## Problem 8

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 8080 from 10.42.60.60.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | UDP | ALL | 10.42.60.0 - 10.42.60.63 |
| 2 | Deny | Inbound | ALL | 8080 | 10.42.165.0/24 |
| 3 | Deny | Outbound | TCP | ALL | ALL |
| 4 | Deny | Inbound | TCP | ALL | ALL |
| 5 | Allow | Inbound | TCP | 8080 | 10.42.60.0/24 |

- **A.** Swap rules 3 and 4
- **B.** Swap rules 2 and 4
- **C.** Swap rules 1 and 5
- **D.** Swap rules 1 and 4

## Problem 9

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 123 from 10.42.94.62.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | UDP | 25 | 10.42.94.0/24 |
| 2 | Allow | Inbound | UDP | 123 | 10.42.94.0 - 10.42.94.63 |
| 3 | Deny | Inbound | UDP | ALL | 10.42.94.0/24 |
| 4 | Allow | Outbound | ALL | ALL | 10.42.94.62 |
| 5 | Deny | Outbound | UDP | 123 | 10.42.94.0 - 10.42.94.63 |

- **A.** Swap rules 1 and 2
- **B.** Swap rules 3 and 5
- **C.** Swap rules 3 and 4
- **D.** Swap rules 2 and 5

## Problem 10

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 143 from 10.42.83.24.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | ALL | 143 | 10.42.83.24 |
| 20 | Allow | Outbound | TCP | 143 | 10.42.83.24 |
| 30 | Deny | Outbound | UDP | ALL | 10.42.83.0/24 |
| 40 | Deny | Inbound | UDP | 123 | 10.42.171.64 - 10.42.171.127 |
| 50 | Deny | Outbound | UDP | 143 | 10.42.83.0/24 |

- **A.** Swap rules 20 and 40
- **B.** Swap rules 20 and 50
- **C.** Swap rules 20 and 30
- **D.** Swap rules 10 and 50

## Problem 11

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 443 from 10.42.144.195.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | TCP | 443 | 10.42.144.195 |
| 20 | Allow | Inbound | TCP | 443 | 10.42.144.0/24 |
| 30 | Deny | Inbound | TCP | 443 | 10.42.144.0/24 |
| 40 | Deny | Inbound | TCP | 443 | 10.42.144.195 |
| 50 | Allow | Inbound | UDP | 443 | 10.42.144.0/24 |

- **A.** Swap rules 10 and 50
- **B.** Swap rules 10 and 40
- **C.** Swap rules 20 and 40
- **D.** Swap rules 10 and 30

## Problem 12

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound UDP port 123 from 10.42.70.105.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | TCP | 123 | 10.42.70.0/24 |
| 2 | Allow | Inbound | TCP | 3389 | 10.42.230.0 - 10.42.230.63 |
| 3 | Allow | Outbound | UDP | 993 | 10.42.70.64 - 10.42.70.127 |
| 4 | Deny | Outbound | UDP | ALL | 10.42.70.105 |
| 5 | Allow | Outbound | ALL | ALL | ALL |

- **A.** Swap rules 2 and 4
- **B.** Swap rules 2 and 5
- **C.** Swap rules 1 and 4
- **D.** Swap rules 3 and 4
