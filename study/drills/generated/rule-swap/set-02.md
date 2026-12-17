# Which rule swap changes the verdict: set 02

Kind `rule-swap`, seed 2, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind rule-swap --seed 2 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-02-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port. A swap exchanges the places of two rules and leaves every other rule where it is. Choose the one swap that changes whether the packet is allowed or denied.

## Problem 1

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 443 from 10.42.179.98.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | 443 | 10.42.179.64 - 10.42.179.127 |
| 2 | Deny | Inbound | UDP | 443 | 10.42.179.0/24 |
| 3 | Deny | Inbound | TCP | 443 | ALL |
| 4 | Deny | Outbound | UDP | 22 | 10.42.68.77 |
| 5 | Deny | Inbound | TCP | 443 | 10.42.179.0/24 |

- **A.** Swap rules 1 and 2
- **B.** Swap rules 1 and 3
- **C.** Swap rules 3 and 5
- **D.** Swap rules 4 and 5

## Problem 2

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 443 from 10.42.120.233.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | ALL | ALL | 10.42.120.0/24 |
| 20 | Deny | Inbound | TCP | ALL | 10.42.120.192 - 10.42.120.255 |
| 30 | Deny | Inbound | TCP | 443 | 10.42.120.192 - 10.42.120.255 |
| 40 | Deny | Inbound | TCP | ALL | 10.42.120.0/24 |
| 50 | Allow | Inbound | ALL | 443 | ALL |

- **A.** Swap rules 10 and 50
- **B.** Swap rules 30 and 50
- **C.** Swap rules 20 and 30
- **D.** Swap rules 10 and 40

## Problem 3

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 443 from 10.42.21.103.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | UDP | ALL | 10.42.21.0/24 |
| 20 | Deny | Inbound | UDP | ALL | 10.42.21.64 - 10.42.21.127 |
| 30 | Allow | Inbound | UDP | 443 | 10.42.21.103 |
| 40 | Deny | Outbound | UDP | 443 | ALL |
| 50 | Allow | Inbound | UDP | 443 | 10.42.21.103 |

- **A.** Swap rules 10 and 20
- **B.** Swap rules 10 and 30
- **C.** Swap rules 30 and 50
- **D.** Swap rules 20 and 30

## Problem 4

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 443 from 10.42.141.94.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | ALL | ALL | 10.42.141.0/24 |
| 20 | Allow | Inbound | TCP | 443 | ALL |
| 30 | Deny | Outbound | TCP | ALL | ALL |
| 40 | Allow | Inbound | TCP | 443 | 10.42.141.64 - 10.42.141.127 |
| 50 | Deny | Inbound | UDP | ALL | ALL |

- **A.** Swap rules 10 and 30
- **B.** Swap rules 40 and 50
- **C.** Swap rules 20 and 40
- **D.** Swap rules 30 and 40

## Problem 5

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 143 from 10.42.83.64.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | ALL | 53 | 10.42.83.64 |
| 2 | Deny | Outbound | UDP | 8080 | 10.42.124.42 |
| 3 | Deny | Inbound | TCP | ALL | 10.42.83.64 - 10.42.83.127 |
| 4 | Deny | Inbound | TCP | 143 | 10.42.83.0/24 |
| 5 | Allow | Inbound | TCP | 143 | 10.42.83.64 |

- **A.** Swap rules 3 and 4
- **B.** Swap rules 2 and 3
- **C.** Swap rules 1 and 5
- **D.** Swap rules 1 and 3

## Problem 6

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound UDP port 123 from 10.42.84.128.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | UDP | ALL | 10.42.84.0/24 |
| 20 | Allow | Inbound | TCP | 8080 | 10.42.145.128 - 10.42.145.191 |
| 30 | Allow | Outbound | UDP | 123 | ALL |
| 40 | Allow | Outbound | TCP | 123 | 10.42.84.0/24 |
| 50 | Deny | Outbound | ALL | ALL | ALL |

- **A.** Swap rules 30 and 50
- **B.** Swap rules 10 and 50
- **C.** Swap rules 10 and 30
- **D.** Swap rules 10 and 20

## Problem 7

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound UDP port 443 from 10.42.170.17.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | UDP | ALL | 10.42.170.0 - 10.42.170.63 |
| 2 | Deny | Outbound | UDP | 443 | 10.42.170.17 |
| 3 | Allow | Outbound | UDP | 80 | 10.42.170.0 - 10.42.170.63 |
| 4 | Deny | Outbound | UDP | 443 | 10.42.64.0/24 |
| 5 | Allow | Outbound | ALL | ALL | 10.42.170.17 |

- **A.** Swap rules 2 and 5
- **B.** Swap rules 1 and 5
- **C.** Swap rules 1 and 3
- **D.** Swap rules 2 and 3

## Problem 8

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 3389 from 10.42.230.165.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | UDP | 3389 | 10.42.230.128 - 10.42.230.191 |
| 20 | Allow | Inbound | TCP | 3389 | 10.42.230.128 - 10.42.230.191 |
| 30 | Deny | Inbound | TCP | 3389 | 10.42.230.165 |
| 40 | Allow | Inbound | TCP | 3389 | 10.42.230.128 - 10.42.230.191 |
| 50 | Deny | Outbound | TCP | 3389 | ALL |

- **A.** Swap rules 30 and 40
- **B.** Swap rules 20 and 40
- **C.** Swap rules 20 and 30
- **D.** Swap rules 10 and 20

## Problem 9

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 22 from 10.42.73.65.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | TCP | ALL | ALL |
| 20 | Allow | Inbound | TCP | 22 | ALL |
| 30 | Deny | Inbound | TCP | ALL | 10.42.73.0/24 |
| 40 | Deny | Outbound | UDP | 53 | 10.42.192.0/24 |
| 50 | Allow | Inbound | TCP | 22 | 10.42.73.0/24 |

- **A.** Swap rules 20 and 50
- **B.** Swap rules 10 and 30
- **C.** Swap rules 30 and 50
- **D.** Swap rules 10 and 40

## Problem 10

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 143 from 10.42.114.242.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | TCP | 143 | 10.42.114.242 |
| 2 | Deny | Outbound | ALL | ALL | 10.42.114.242 |
| 3 | Allow | Outbound | TCP | 143 | 10.42.114.242 |
| 4 | Deny | Outbound | ALL | 143 | 10.42.114.192 - 10.42.114.255 |
| 5 | Deny | Outbound | UDP | ALL | 10.42.114.192 - 10.42.114.255 |

- **A.** Swap rules 1 and 5
- **B.** Swap rules 1 and 3
- **C.** Swap rules 2 and 3
- **D.** Swap rules 2 and 4

## Problem 11

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 53 from 10.42.112.71.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | UDP | 53 | 10.42.112.71 |
| 2 | Deny | Inbound | ALL | ALL | 10.42.112.64 - 10.42.112.127 |
| 3 | Deny | Inbound | UDP | 53 | 10.42.112.64 - 10.42.112.127 |
| 4 | Allow | Outbound | TCP | 25 | 10.42.232.0/24 |
| 5 | Deny | Inbound | ALL | 53 | 10.42.112.64 - 10.42.112.127 |

- **A.** Swap rules 2 and 3
- **B.** Swap rules 2 and 5
- **C.** Swap rules 1 and 2
- **D.** Swap rules 3 and 5

## Problem 12

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 123 from 10.42.186.79.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | UDP | 123 | 10.42.186.0/24 |
| 2 | Allow | Inbound | UDP | 123 | 10.42.186.0/24 |
| 3 | Allow | Inbound | ALL | 123 | ALL |
| 4 | Deny | Inbound | ALL | 123 | 10.42.161.102 |
| 5 | Allow | Inbound | UDP | ALL | 10.42.186.64 - 10.42.186.127 |

- **A.** Swap rules 2 and 5
- **B.** Swap rules 3 and 5
- **C.** Swap rules 2 and 3
- **D.** Swap rules 1 and 3
