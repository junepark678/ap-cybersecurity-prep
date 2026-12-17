# Which rule swap changes the verdict: set 03

Kind `rule-swap`, seed 3, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind rule-swap --seed 3 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-03-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port. A swap exchanges the places of two rules and leaves every other rule where it is. Choose the one swap that changes whether the packet is allowed or denied.

## Problem 1

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 22 from 10.42.174.94.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | ALL | ALL |
| 2 | Deny | Inbound | ALL | 3389 | ALL |
| 3 | Deny | Inbound | ALL | ALL | ALL |
| 4 | Deny | Outbound | TCP | ALL | 10.42.174.94 |
| 5 | Deny | Inbound | UDP | 22 | 10.42.174.0/24 |

- **A.** Swap rules 3 and 4
- **B.** Swap rules 1 and 2
- **C.** Swap rules 1 and 5
- **D.** Swap rules 2 and 3

## Problem 2

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 22 from 10.42.197.43.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | TCP | ALL | 10.42.197.43 |
| 20 | Deny | Inbound | UDP | 22 | 10.42.197.0/24 |
| 30 | Allow | Inbound | ALL | ALL | 10.42.197.0/24 |
| 40 | Allow | Inbound | ALL | 22 | 10.42.197.0 - 10.42.197.63 |
| 50 | Allow | Inbound | TCP | 53 | 10.42.197.0 - 10.42.197.63 |

- **A.** Swap rules 40 and 50
- **B.** Swap rules 10 and 30
- **C.** Swap rules 10 and 20
- **D.** Swap rules 30 and 40

## Problem 3

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 993 from 10.42.150.248.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | ALL | 993 | 10.42.150.0/24 |
| 2 | Deny | Inbound | TCP | 993 | ALL |
| 3 | Allow | Inbound | TCP | 993 | 10.42.150.192 - 10.42.150.255 |
| 4 | Deny | Inbound | ALL | 993 | 10.42.150.0/24 |
| 5 | Deny | Inbound | TCP | ALL | 10.42.231.238 |

- **A.** Swap rules 1 and 4
- **B.** Swap rules 1 and 2
- **C.** Swap rules 2 and 4
- **D.** Swap rules 1 and 3

## Problem 4

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 443 from 10.42.113.36.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | TCP | 443 | ALL |
| 2 | Allow | Outbound | UDP | ALL | 10.42.113.36 |
| 3 | Allow | Outbound | TCP | 443 | 10.42.118.0/24 |
| 4 | Deny | Inbound | TCP | 443 | 10.42.113.36 |
| 5 | Allow | Outbound | TCP | 443 | ALL |

- **A.** Swap rules 1 and 5
- **B.** Swap rules 1 and 2
- **C.** Swap rules 1 and 3
- **D.** Swap rules 1 and 4

## Problem 5

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 53 from 10.42.58.213.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | 53 | ALL |
| 2 | Allow | Inbound | ALL | 22 | 10.42.58.213 |
| 3 | Deny | Inbound | UDP | 53 | 10.42.58.213 |
| 4 | Deny | Inbound | UDP | 123 | ALL |
| 5 | Allow | Inbound | UDP | ALL | 10.42.58.0/24 |

- **A.** Swap rules 1 and 5
- **B.** Swap rules 2 and 3
- **C.** Swap rules 3 and 4
- **D.** Swap rules 1 and 3

## Problem 6

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 8080 from 10.42.219.192.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | ALL | ALL | 10.42.184.77 |
| 2 | Allow | Inbound | TCP | 8080 | 10.42.219.192 - 10.42.219.255 |
| 3 | Deny | Inbound | TCP | 8080 | 10.42.219.0/24 |
| 4 | Allow | Inbound | TCP | 8080 | 10.42.219.0/24 |
| 5 | Deny | Inbound | TCP | 8080 | ALL |

- **A.** Swap rules 4 and 5
- **B.** Swap rules 3 and 4
- **C.** Swap rules 2 and 5
- **D.** Swap rules 2 and 4

## Problem 7

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 8080 from 10.42.224.202.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | ALL | 8080 | ALL |
| 2 | Deny | Inbound | TCP | 8080 | 10.42.224.202 |
| 3 | Deny | Inbound | UDP | ALL | 10.42.224.202 |
| 4 | Allow | Inbound | ALL | ALL | ALL |
| 5 | Allow | Inbound | TCP | 8080 | 10.42.224.202 |

- **A.** Swap rules 2 and 4
- **B.** Swap rules 2 and 3
- **C.** Swap rules 4 and 5
- **D.** Swap rules 1 and 2

## Problem 8

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound UDP port 143 from 10.42.219.182.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | TCP | 143 | 10.42.219.128 - 10.42.219.191 |
| 2 | Deny | Inbound | UDP | 143 | ALL |
| 3 | Deny | Outbound | UDP | 143 | 10.42.219.182 |
| 4 | Allow | Outbound | UDP | 143 | 10.42.219.128 - 10.42.219.191 |
| 5 | Deny | Outbound | UDP | 25 | 10.42.219.0/24 |

- **A.** Swap rules 2 and 3
- **B.** Swap rules 1 and 4
- **C.** Swap rules 1 and 3
- **D.** Swap rules 4 and 5

## Problem 9

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 443 from 10.42.227.94.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | TCP | 143 | 10.42.172.74 |
| 20 | Allow | Inbound | UDP | 22 | 10.42.227.94 |
| 30 | Allow | Inbound | ALL | ALL | ALL |
| 40 | Allow | Outbound | UDP | ALL | ALL |
| 50 | Deny | Inbound | ALL | ALL | 10.42.227.0/24 |

- **A.** Swap rules 10 and 30
- **B.** Swap rules 20 and 30
- **C.** Swap rules 30 and 50
- **D.** Swap rules 30 and 40

## Problem 10

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 443 from 10.42.108.13.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | UDP | 443 | 10.42.108.13 |
| 2 | Allow | Outbound | TCP | 443 | ALL |
| 3 | Deny | Outbound | TCP | 443 | 10.42.108.13 |
| 4 | Deny | Outbound | UDP | ALL | 10.42.108.0/24 |
| 5 | Allow | Outbound | TCP | 443 | 10.42.108.0/24 |

- **A.** Swap rules 2 and 5
- **B.** Swap rules 3 and 5
- **C.** Swap rules 1 and 2
- **D.** Swap rules 2 and 3

## Problem 11

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound UDP port 3389 from 10.42.156.81.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | UDP | 3389 | 10.42.156.81 |
| 2 | Allow | Outbound | ALL | 3389 | 10.42.156.0/24 |
| 3 | Deny | Outbound | UDP | ALL | 10.42.156.64 - 10.42.156.127 |
| 4 | Deny | Inbound | ALL | ALL | 10.42.156.0/24 |
| 5 | Deny | Outbound | UDP | ALL | 10.42.156.64 - 10.42.156.127 |

- **A.** Swap rules 3 and 5
- **B.** Swap rules 1 and 2
- **C.** Swap rules 4 and 5
- **D.** Swap rules 1 and 3

## Problem 12

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 25 from 10.42.149.67.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | 25 | ALL |
| 2 | Deny | Inbound | TCP | 25 | 10.42.149.64 - 10.42.149.127 |
| 3 | Deny | Outbound | TCP | 25 | ALL |
| 4 | Deny | Inbound | TCP | 123 | 10.42.149.0/24 |
| 5 | Deny | Outbound | ALL | 25 | ALL |

- **A.** Swap rules 1 and 5
- **B.** Swap rules 2 and 5
- **C.** Swap rules 2 and 3
- **D.** Swap rules 2 and 4
