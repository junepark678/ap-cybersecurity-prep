# Which rule swap changes the verdict: set 06

Kind `rule-swap`, seed 6, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind rule-swap --seed 6 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-06-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port. A swap exchanges the places of two rules and leaves every other rule where it is. Choose the one swap that changes whether the packet is allowed or denied.

## Problem 1

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 123 from 10.42.78.94.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | UDP | ALL | 10.42.78.94 |
| 20 | Deny | Inbound | UDP | 123 | 10.42.79.210 |
| 30 | Deny | Inbound | TCP | 123 | 10.42.78.64 - 10.42.78.127 |
| 40 | Deny | Inbound | ALL | 53 | 10.42.78.0/24 |
| 50 | Deny | Inbound | ALL | 123 | 10.42.78.0/24 |

- **A.** Swap rules 10 and 40
- **B.** Swap rules 10 and 20
- **C.** Swap rules 10 and 50
- **D.** Swap rules 10 and 30

## Problem 2

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 22 from 10.42.176.152.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | TCP | 22 | 10.42.45.0 - 10.42.45.63 |
| 2 | Deny | Outbound | TCP | ALL | 10.42.176.128 - 10.42.176.191 |
| 3 | Deny | Outbound | ALL | 22 | 10.42.176.128 - 10.42.176.191 |
| 4 | Allow | Outbound | ALL | ALL | 10.42.11.252 |
| 5 | Allow | Outbound | ALL | 22 | 10.42.176.152 |

- **A.** Swap rules 1 and 2
- **B.** Swap rules 2 and 3
- **C.** Swap rules 1 and 5
- **D.** Swap rules 2 and 4

## Problem 3

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 3389 from 10.42.145.152.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | ALL | 143 | 10.42.145.152 |
| 2 | Deny | Outbound | ALL | 53 | 10.42.145.152 |
| 3 | Deny | Outbound | TCP | ALL | 10.42.145.0/24 |
| 4 | Deny | Outbound | TCP | 3389 | ALL |
| 5 | Allow | Outbound | ALL | ALL | 10.42.145.0/24 |

- **A.** Swap rules 3 and 5
- **B.** Swap rules 3 and 4
- **C.** Swap rules 1 and 3
- **D.** Swap rules 4 and 5

## Problem 4

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound UDP port 443 from 10.42.118.175.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | UDP | ALL | ALL |
| 20 | Allow | Outbound | ALL | 443 | 10.42.45.25 |
| 30 | Deny | Outbound | UDP | ALL | 10.42.118.0/24 |
| 40 | Allow | Outbound | ALL | 443 | 10.42.118.128 - 10.42.118.191 |
| 50 | Allow | Outbound | UDP | 443 | 10.42.118.175 |

- **A.** Swap rules 10 and 20
- **B.** Swap rules 10 and 40
- **C.** Swap rules 10 and 30
- **D.** Swap rules 30 and 40

## Problem 5

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 993 from 10.42.212.254.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | ALL | 993 | 10.42.212.0/24 |
| 2 | Deny | Inbound | TCP | ALL | 10.42.212.254 |
| 3 | Allow | Inbound | UDP | 8080 | ALL |
| 4 | Deny | Inbound | UDP | ALL | 10.42.147.10 |
| 5 | Deny | Inbound | UDP | 993 | 10.42.212.254 |

- **A.** Swap rules 1 and 4
- **B.** Swap rules 1 and 2
- **C.** Swap rules 1 and 3
- **D.** Swap rules 1 and 5

## Problem 6

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 22 from 10.42.153.68.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | ALL | ALL | 10.42.153.68 |
| 20 | Allow | Inbound | ALL | ALL | ALL |
| 30 | Allow | Inbound | TCP | 22 | 10.42.153.68 |
| 40 | Allow | Inbound | UDP | 22 | 10.42.153.64 - 10.42.153.127 |
| 50 | Deny | Outbound | ALL | ALL | 10.42.153.0/24 |

- **A.** Swap rules 20 and 50
- **B.** Swap rules 20 and 30
- **C.** Swap rules 10 and 30
- **D.** Swap rules 20 and 40

## Problem 7

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 25 from 10.42.218.81.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | TCP | 25 | 10.42.185.0/24 |
| 20 | Deny | Inbound | TCP | ALL | 10.42.218.81 |
| 30 | Allow | Inbound | ALL | 25 | 10.42.218.64 - 10.42.218.127 |
| 40 | Deny | Inbound | TCP | 25 | 10.42.218.0/24 |
| 50 | Deny | Inbound | TCP | ALL | ALL |

- **A.** Swap rules 10 and 30
- **B.** Swap rules 20 and 40
- **C.** Swap rules 20 and 50
- **D.** Swap rules 30 and 50

## Problem 8

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 8080 from 10.42.236.176.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | UDP | 8080 | ALL |
| 20 | Allow | Inbound | TCP | 8080 | 10.42.236.0/24 |
| 30 | Deny | Outbound | UDP | 80 | 10.42.20.0/24 |
| 40 | Allow | Outbound | UDP | 22 | 10.42.105.64 - 10.42.105.127 |
| 50 | Deny | Inbound | TCP | ALL | 10.42.236.176 |

- **A.** Swap rules 20 and 40
- **B.** Swap rules 20 and 30
- **C.** Swap rules 10 and 20
- **D.** Swap rules 10 and 50

## Problem 9

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 8080 from 10.42.81.112.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | UDP | 123 | 10.42.139.0/24 |
| 2 | Allow | Outbound | TCP | 8080 | 10.42.81.0/24 |
| 3 | Allow | Inbound | TCP | 8080 | 10.42.81.0/24 |
| 4 | Allow | Inbound | UDP | 22 | 10.42.61.192 - 10.42.61.255 |
| 5 | Deny | Outbound | TCP | 8080 | 10.42.81.64 - 10.42.81.127 |

- **A.** Swap rules 2 and 3
- **B.** Swap rules 1 and 5
- **C.** Swap rules 1 and 2
- **D.** Swap rules 2 and 4

## Problem 10

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 53 from 10.42.51.117.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | TCP | 53 | 10.42.51.117 |
| 2 | Deny | Outbound | UDP | 123 | 10.42.198.68 |
| 3 | Allow | Inbound | TCP | ALL | 10.42.51.0/24 |
| 4 | Allow | Inbound | TCP | 53 | 10.42.51.0/24 |
| 5 | Deny | Inbound | TCP | 53 | ALL |

- **A.** Swap rules 1 and 4
- **B.** Swap rules 1 and 5
- **C.** Swap rules 1 and 2
- **D.** Swap rules 4 and 5

## Problem 11

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 8080 from 10.42.247.136.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | TCP | ALL | ALL |
| 2 | Allow | Outbound | ALL | 8080 | 10.42.247.128 - 10.42.247.191 |
| 3 | Allow | Outbound | TCP | ALL | ALL |
| 4 | Deny | Outbound | ALL | 123 | 10.42.247.128 - 10.42.247.191 |
| 5 | Deny | Inbound | TCP | 8080 | 10.42.247.136 |

- **A.** Swap rules 2 and 3
- **B.** Swap rules 2 and 4
- **C.** Swap rules 3 and 4
- **D.** Swap rules 1 and 3

## Problem 12

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 53 from 10.42.249.4.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | ALL | 53 | 10.42.249.4 |
| 2 | Allow | Inbound | TCP | 53 | 10.42.249.0 - 10.42.249.63 |
| 3 | Deny | Inbound | TCP | 53 | 10.42.249.4 |
| 4 | Deny | Inbound | UDP | 53 | 10.42.249.4 |
| 5 | Allow | Inbound | TCP | 53 | ALL |

- **A.** Swap rules 1 and 5
- **B.** Swap rules 1 and 3
- **C.** Swap rules 1 and 4
- **D.** Swap rules 1 and 2
