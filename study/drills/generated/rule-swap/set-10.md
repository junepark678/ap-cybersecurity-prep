# Which rule swap changes the verdict: set 10

Kind `rule-swap`, seed 10, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind rule-swap --seed 10 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-10-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port. A swap exchanges the places of two rules and leaves every other rule where it is. Choose the one swap that changes whether the packet is allowed or denied.

## Problem 1

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 123 from 10.42.241.62.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | UDP | 53 | ALL |
| 2 | Allow | Inbound | ALL | ALL | 10.42.241.0/24 |
| 3 | Deny | Outbound | TCP | 143 | 10.42.96.0 - 10.42.96.63 |
| 4 | Allow | Inbound | UDP | 123 | ALL |
| 5 | Deny | Inbound | UDP | ALL | ALL |

- **A.** Swap rules 2 and 4
- **B.** Swap rules 2 and 3
- **C.** Swap rules 1 and 5
- **D.** Swap rules 4 and 5

## Problem 2

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 123 from 10.42.121.50.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | UDP | ALL | ALL |
| 2 | Deny | Inbound | ALL | ALL | 10.42.121.0/24 |
| 3 | Allow | Inbound | ALL | ALL | 10.42.121.50 |
| 4 | Allow | Inbound | ALL | 3389 | 10.42.121.50 |
| 5 | Deny | Inbound | ALL | 123 | 10.42.252.0/24 |

- **A.** Swap rules 1 and 2
- **B.** Swap rules 1 and 3
- **C.** Swap rules 2 and 4
- **D.** Swap rules 2 and 3

## Problem 3

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 993 from 10.42.14.26.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | ALL | 993 | 10.42.14.0/24 |
| 2 | Deny | Inbound | TCP | ALL | ALL |
| 3 | Deny | Inbound | TCP | 993 | ALL |
| 4 | Allow | Inbound | ALL | ALL | 10.42.181.0/24 |
| 5 | Allow | Inbound | ALL | 3389 | 10.42.14.26 |

- **A.** Swap rules 3 and 4
- **B.** Swap rules 3 and 5
- **C.** Swap rules 1 and 3
- **D.** Swap rules 2 and 3

## Problem 4

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 3389 from 10.42.166.48.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | 22 | 10.42.166.0/24 |
| 2 | Deny | Inbound | TCP | 3389 | 10.42.166.0/24 |
| 3 | Allow | Inbound | ALL | 3389 | 10.42.166.0 - 10.42.166.63 |
| 4 | Allow | Inbound | TCP | 3389 | 10.42.166.48 |
| 5 | Deny | Outbound | UDP | 443 | 10.42.153.243 |

- **A.** Swap rules 1 and 2
- **B.** Swap rules 3 and 5
- **C.** Swap rules 3 and 4
- **D.** Swap rules 2 and 5

## Problem 5

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 443 from 10.42.184.26.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | UDP | 22 | 10.42.28.64 - 10.42.28.127 |
| 2 | Allow | Inbound | TCP | 443 | 10.42.184.0/24 |
| 3 | Allow | Inbound | TCP | 443 | ALL |
| 4 | Deny | Inbound | ALL | 443 | 10.42.87.64 - 10.42.87.127 |
| 5 | Deny | Inbound | TCP | ALL | 10.42.184.0/24 |

- **A.** Swap rules 2 and 3
- **B.** Swap rules 1 and 5
- **C.** Swap rules 1 and 2
- **D.** Swap rules 2 and 4

## Problem 6

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 80 from 10.42.9.195.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | ALL | 80 | 10.42.9.0/24 |
| 2 | Allow | Outbound | TCP | 80 | 10.42.9.192 - 10.42.9.255 |
| 3 | Deny | Outbound | ALL | ALL | 10.42.9.195 |
| 4 | Deny | Outbound | TCP | 80 | 10.42.9.195 |
| 5 | Deny | Inbound | UDP | 53 | 10.42.187.234 |

- **A.** Swap rules 1 and 5
- **B.** Swap rules 1 and 3
- **C.** Swap rules 2 and 3
- **D.** Swap rules 1 and 2

## Problem 7

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound UDP port 53 from 10.42.52.69.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | UDP | 53 | 10.42.52.69 |
| 2 | Deny | Outbound | UDP | 53 | 10.42.52.69 |
| 3 | Allow | Outbound | UDP | 53 | 10.42.95.0/24 |
| 4 | Allow | Outbound | ALL | 53 | 10.42.52.0/24 |
| 5 | Deny | Inbound | ALL | 53 | ALL |

- **A.** Swap rules 2 and 3
- **B.** Swap rules 3 and 4
- **C.** Swap rules 2 and 5
- **D.** Swap rules 1 and 2

## Problem 8

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 25 from 10.42.22.164.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Outbound | ALL | 25 | 10.42.22.0/24 |
| 20 | Deny | Outbound | TCP | 25 | 10.42.22.164 |
| 30 | Allow | Outbound | TCP | ALL | 10.42.22.128 - 10.42.22.191 |
| 40 | Allow | Outbound | TCP | 25 | 10.42.22.0/24 |
| 50 | Deny | Outbound | UDP | 25 | 10.42.22.0/24 |

- **A.** Swap rules 20 and 40
- **B.** Swap rules 10 and 30
- **C.** Swap rules 10 and 50
- **D.** Swap rules 10 and 40

## Problem 9

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 443 from 10.42.167.140.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | TCP | ALL | 10.42.167.128 - 10.42.167.191 |
| 2 | Deny | Outbound | TCP | 443 | 10.42.167.128 - 10.42.167.191 |
| 3 | Allow | Inbound | TCP | 443 | ALL |
| 4 | Deny | Inbound | ALL | 443 | 10.42.244.0/24 |
| 5 | Deny | Inbound | TCP | 443 | 10.42.167.140 |

- **A.** Swap rules 2 and 3
- **B.** Swap rules 3 and 4
- **C.** Swap rules 1 and 3
- **D.** Swap rules 2 and 5

## Problem 10

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 143 from 10.42.175.182.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | 143 | 10.42.175.182 |
| 2 | Allow | Inbound | TCP | 143 | ALL |
| 3 | Allow | Inbound | TCP | 143 | 10.42.16.213 |
| 4 | Allow | Inbound | UDP | ALL | 10.42.175.182 |
| 5 | Deny | Inbound | TCP | 143 | 10.42.175.182 |

- **A.** Swap rules 1 and 5
- **B.** Swap rules 1 and 4
- **C.** Swap rules 2 and 5
- **D.** Swap rules 1 and 2

## Problem 11

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 3389 from 10.42.214.9.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | UDP | 8080 | 10.42.30.0/24 |
| 20 | Deny | Inbound | ALL | 22 | 10.42.214.0 - 10.42.214.63 |
| 30 | Allow | Inbound | TCP | ALL | 10.42.214.0 - 10.42.214.63 |
| 40 | Deny | Inbound | ALL | ALL | 10.42.214.0 - 10.42.214.63 |
| 50 | Allow | Outbound | UDP | 80 | 10.42.241.0 - 10.42.241.63 |

- **A.** Swap rules 10 and 30
- **B.** Swap rules 20 and 30
- **C.** Swap rules 40 and 50
- **D.** Swap rules 20 and 40

## Problem 12

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 80 from 10.42.254.136.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | UDP | ALL | ALL |
| 2 | Deny | Inbound | TCP | 53 | 10.42.254.136 |
| 3 | Allow | Inbound | TCP | 80 | 10.42.254.136 |
| 4 | Deny | Inbound | TCP | 80 | 10.42.254.128 - 10.42.254.191 |
| 5 | Allow | Inbound | TCP | 80 | 10.42.254.136 |

- **A.** Swap rules 1 and 3
- **B.** Swap rules 3 and 4
- **C.** Swap rules 3 and 5
- **D.** Swap rules 4 and 5
