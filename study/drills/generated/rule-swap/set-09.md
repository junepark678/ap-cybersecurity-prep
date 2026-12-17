# Which rule swap changes the verdict: set 09

Kind `rule-swap`, seed 9, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind rule-swap --seed 9 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-09-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port. A swap exchanges the places of two rules and leaves every other rule where it is. Choose the one swap that changes whether the packet is allowed or denied.

## Problem 1

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 53 from 10.42.201.198.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | UDP | 53 | 10.42.92.0/24 |
| 20 | Deny | Inbound | ALL | 53 | 10.42.201.192 - 10.42.201.255 |
| 30 | Deny | Inbound | ALL | 80 | 10.42.201.0/24 |
| 40 | Allow | Inbound | UDP | 53 | 10.42.201.0/24 |
| 50 | Deny | Outbound | TCP | 443 | 10.42.180.0/24 |

- **A.** Swap rules 20 and 40
- **B.** Swap rules 20 and 30
- **C.** Swap rules 30 and 40
- **D.** Swap rules 10 and 20

## Problem 2

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 443 from 10.42.184.177.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | UDP | 443 | 10.42.184.177 |
| 2 | Deny | Inbound | TCP | ALL | ALL |
| 3 | Deny | Inbound | UDP | 443 | 10.42.184.128 - 10.42.184.191 |
| 4 | Allow | Inbound | UDP | 25 | 10.42.184.128 - 10.42.184.191 |
| 5 | Allow | Inbound | UDP | ALL | 10.42.184.177 |

- **A.** Swap rules 2 and 3
- **B.** Swap rules 1 and 3
- **C.** Swap rules 1 and 5
- **D.** Swap rules 3 and 4

## Problem 3

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 22 from 10.42.191.143.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | TCP | 22 | 10.42.191.0/24 |
| 2 | Allow | Outbound | ALL | 22 | 10.42.191.128 - 10.42.191.191 |
| 3 | Allow | Outbound | ALL | 80 | 10.42.191.128 - 10.42.191.191 |
| 4 | Deny | Outbound | TCP | 22 | 10.42.191.143 |
| 5 | Deny | Outbound | TCP | 123 | ALL |

- **A.** Swap rules 1 and 4
- **B.** Swap rules 4 and 5
- **C.** Swap rules 2 and 4
- **D.** Swap rules 1 and 3

## Problem 4

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 8080 from 10.42.5.183.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | ALL | 8080 | 10.42.5.0/24 |
| 2 | Deny | Inbound | TCP | 8080 | 10.42.5.128 - 10.42.5.191 |
| 3 | Allow | Inbound | TCP | 3389 | 10.42.5.128 - 10.42.5.191 |
| 4 | Deny | Inbound | UDP | 8080 | 10.42.5.128 - 10.42.5.191 |
| 5 | Allow | Inbound | TCP | ALL | 10.42.5.183 |

- **A.** Swap rules 1 and 2
- **B.** Swap rules 1 and 5
- **C.** Swap rules 1 and 3
- **D.** Swap rules 1 and 4

## Problem 5

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 80 from 10.42.37.120.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | TCP | 80 | ALL |
| 20 | Deny | Outbound | TCP | 80 | 10.42.37.64 - 10.42.37.127 |
| 30 | Allow | Outbound | TCP | ALL | 10.42.37.64 - 10.42.37.127 |
| 40 | Allow | Outbound | TCP | 80 | ALL |
| 50 | Allow | Outbound | TCP | 80 | 10.42.37.0/24 |

- **A.** Swap rules 40 and 50
- **B.** Swap rules 10 and 50
- **C.** Swap rules 30 and 40
- **D.** Swap rules 30 and 50

## Problem 6

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound UDP port 53 from 10.42.51.237.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | UDP | 53 | 10.42.51.0/24 |
| 2 | Allow | Outbound | TCP | ALL | 10.42.51.0/24 |
| 3 | Allow | Outbound | UDP | 53 | 10.42.51.0/24 |
| 4 | Deny | Outbound | UDP | 53 | 10.42.51.237 |
| 5 | Allow | Outbound | UDP | 53 | 10.42.51.237 |

- **A.** Swap rules 2 and 4
- **B.** Swap rules 4 and 5
- **C.** Swap rules 2 and 3
- **D.** Swap rules 3 and 5

## Problem 7

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 993 from 10.42.178.149.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | TCP | ALL | 10.42.178.149 |
| 2 | Allow | Outbound | ALL | 25 | 10.42.178.149 |
| 3 | Allow | Inbound | ALL | ALL | 10.42.178.149 |
| 4 | Allow | Outbound | TCP | ALL | 10.42.178.149 |
| 5 | Deny | Outbound | TCP | ALL | 10.42.178.0/24 |

- **A.** Swap rules 1 and 5
- **B.** Swap rules 1 and 4
- **C.** Swap rules 4 and 5
- **D.** Swap rules 1 and 3

## Problem 8

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 143 from 10.42.110.138.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | 143 | 10.42.179.0/24 |
| 2 | Allow | Inbound | TCP | 143 | 10.42.110.138 |
| 3 | Deny | Inbound | ALL | 143 | 10.42.110.0/24 |
| 4 | Deny | Inbound | TCP | ALL | ALL |
| 5 | Deny | Inbound | ALL | 25 | 10.42.110.138 |

- **A.** Swap rules 2 and 5
- **B.** Swap rules 3 and 5
- **C.** Swap rules 1 and 2
- **D.** Swap rules 3 and 4

## Problem 9

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 143 from 10.42.199.16.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | TCP | 143 | ALL |
| 20 | Allow | Outbound | TCP | 143 | 10.42.199.16 |
| 30 | Deny | Inbound | TCP | 143 | 10.42.228.192 - 10.42.228.255 |
| 40 | Allow | Inbound | TCP | 143 | ALL |
| 50 | Deny | Inbound | TCP | ALL | ALL |

- **A.** Swap rules 10 and 40
- **B.** Swap rules 40 and 50
- **C.** Swap rules 10 and 30
- **D.** Swap rules 10 and 50

## Problem 10

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 22 from 10.42.150.92.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | TCP | 22 | ALL |
| 20 | Allow | Inbound | ALL | 22 | 10.42.150.0/24 |
| 30 | Deny | Inbound | TCP | 25 | 10.42.150.0/24 |
| 40 | Deny | Outbound | TCP | 22 | ALL |
| 50 | Deny | Inbound | ALL | 22 | 10.42.150.92 |

- **A.** Swap rules 40 and 50
- **B.** Swap rules 10 and 30
- **C.** Swap rules 20 and 50
- **D.** Swap rules 10 and 50

## Problem 11

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound UDP port 53 from 10.42.11.144.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | UDP | 53 | 10.42.217.25 |
| 20 | Allow | Outbound | UDP | 53 | 10.42.11.0/24 |
| 30 | Deny | Outbound | UDP | 53 | 10.42.11.128 - 10.42.11.191 |
| 40 | Allow | Inbound | UDP | 53 | 10.42.11.128 - 10.42.11.191 |
| 50 | Allow | Outbound | UDP | 53 | 10.42.149.0/24 |

- **A.** Swap rules 20 and 30
- **B.** Swap rules 30 and 50
- **C.** Swap rules 10 and 20
- **D.** Swap rules 30 and 40

## Problem 12

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 123 from 10.42.79.96.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | UDP | 22 | 10.42.40.208 |
| 2 | Deny | Inbound | TCP | ALL | 10.42.79.96 |
| 3 | Allow | Inbound | ALL | 123 | ALL |
| 4 | Deny | Inbound | TCP | 123 | 10.42.191.0/24 |
| 5 | Deny | Inbound | UDP | 123 | 10.42.79.64 - 10.42.79.127 |

- **A.** Swap rules 3 and 4
- **B.** Swap rules 1 and 2
- **C.** Swap rules 2 and 4
- **D.** Swap rules 3 and 5
