# Which rule swap changes the verdict: set 01

Kind `rule-swap`, seed 1, 12 problems. Framework: LO-3.4.B, EK-3.4.B.2.

The problems are those of `apcy drills generate --kind rule-swap --seed 1 --count 12`. Generated; do not edit by hand. Answers are on the [separate answer page](set-01-answers.md).

Each problem prints a rule table and one packet. Work down the table in printed order: the first rule whose direction, protocol, port and source all match the packet decides it, and later rules are never read. `ALL` matches any value, a prefix such as `/24` or a range `low - high` matches every address inside it, and the port is the destination port. A swap exchanges the places of two rules and leaves every other rule where it is. Choose the one swap that changes whether the packet is allowed or denied.

## Problem 1

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 8080 from 10.42.14.10.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | TCP | 8080 | 10.42.14.10 |
| 20 | Deny | Inbound | ALL | ALL | ALL |
| 30 | Deny | Inbound | UDP | 8080 | 10.42.14.0/24 |
| 40 | Allow | Inbound | ALL | 8080 | 10.42.14.10 |
| 50 | Deny | Inbound | TCP | 8080 | 10.42.14.0 - 10.42.14.63 |

- **A.** Swap rules 10 and 40
- **B.** Swap rules 40 and 50
- **C.** Swap rules 20 and 50
- **D.** Swap rules 10 and 20

## Problem 2

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 53 from 10.42.74.191.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | UDP | 123 | 10.42.231.0/24 |
| 2 | Allow | Inbound | ALL | 53 | 10.42.74.0/24 |
| 3 | Deny | Inbound | TCP | 53 | 10.42.74.128 - 10.42.74.191 |
| 4 | Allow | Inbound | TCP | 25 | 10.42.74.0/24 |
| 5 | Allow | Inbound | TCP | 53 | ALL |

- **A.** Swap rules 3 and 5
- **B.** Swap rules 1 and 3
- **C.** Swap rules 1 and 2
- **D.** Swap rules 2 and 5

## Problem 3

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 80 from 10.42.239.91.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | UDP | 993 | 10.42.64.0 - 10.42.64.63 |
| 2 | Allow | Outbound | TCP | 8080 | 10.42.239.91 |
| 3 | Allow | Outbound | TCP | 80 | 10.42.239.0/24 |
| 4 | Deny | Outbound | TCP | ALL | 10.42.239.64 - 10.42.239.127 |
| 5 | Deny | Outbound | TCP | ALL | 10.42.106.64 - 10.42.106.127 |

- **A.** Swap rules 4 and 5
- **B.** Swap rules 3 and 4
- **C.** Swap rules 1 and 3
- **D.** Swap rules 2 and 3

## Problem 4

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 143 from 10.42.17.222.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Outbound | TCP | 143 | ALL |
| 20 | Deny | Outbound | TCP | 143 | 10.42.17.222 |
| 30 | Allow | Inbound | ALL | 143 | 10.42.17.222 |
| 40 | Allow | Inbound | TCP | 143 | 10.42.17.222 |
| 50 | Deny | Inbound | ALL | 143 | 10.42.17.192 - 10.42.17.255 |

- **A.** Swap rules 10 and 50
- **B.** Swap rules 10 and 30
- **C.** Swap rules 40 and 50
- **D.** Swap rules 30 and 40

## Problem 5

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 80 from 10.42.122.114.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | ALL | 123 | 10.42.122.64 - 10.42.122.127 |
| 2 | Deny | Outbound | ALL | 8080 | ALL |
| 3 | Deny | Outbound | TCP | 80 | 10.42.122.0/24 |
| 4 | Deny | Inbound | UDP | 143 | 10.42.222.128 - 10.42.222.191 |
| 5 | Allow | Outbound | ALL | 80 | 10.42.122.64 - 10.42.122.127 |

- **A.** Swap rules 2 and 3
- **B.** Swap rules 1 and 3
- **C.** Swap rules 3 and 4
- **D.** Swap rules 1 and 5

## Problem 6

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 3389 from 10.42.161.82.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | TCP | 3389 | 10.42.161.82 |
| 2 | Deny | Inbound | ALL | 3389 | 10.42.161.82 |
| 3 | Allow | Outbound | TCP | 993 | 10.42.161.0/24 |
| 4 | Deny | Outbound | ALL | ALL | 10.42.161.64 - 10.42.161.127 |
| 5 | Deny | Outbound | ALL | ALL | 10.42.8.192 - 10.42.8.255 |

- **A.** Swap rules 2 and 4
- **B.** Swap rules 1 and 3
- **C.** Swap rules 1 and 4
- **D.** Swap rules 1 and 2

## Problem 7

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 8080 from 10.42.26.171.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | TCP | 8080 | 10.42.94.0/24 |
| 2 | Deny | Inbound | TCP | 8080 | 10.42.26.128 - 10.42.26.191 |
| 3 | Deny | Inbound | UDP | 8080 | 10.42.26.128 - 10.42.26.191 |
| 4 | Allow | Inbound | UDP | ALL | ALL |
| 5 | Allow | Inbound | ALL | 8080 | 10.42.26.0/24 |

- **A.** Swap rules 2 and 5
- **B.** Swap rules 2 and 4
- **C.** Swap rules 2 and 3
- **D.** Swap rules 1 and 2

## Problem 8

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 8080 from 10.42.65.110.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Deny | Inbound | UDP | 8080 | 10.42.120.0/24 |
| 20 | Deny | Inbound | ALL | ALL | 10.42.65.64 - 10.42.65.127 |
| 30 | Allow | Inbound | ALL | 443 | 10.42.65.64 - 10.42.65.127 |
| 40 | Allow | Inbound | TCP | 8080 | 10.42.65.64 - 10.42.65.127 |
| 50 | Allow | Inbound | ALL | 8080 | 10.42.65.0/24 |

- **A.** Swap rules 20 and 30
- **B.** Swap rules 10 and 50
- **C.** Swap rules 20 and 40
- **D.** Swap rules 10 and 20

## Problem 9

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound UDP port 53 from 10.42.147.97.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Inbound | UDP | 53 | 10.42.147.0/24 |
| 2 | Deny | Inbound | UDP | ALL | 10.42.147.64 - 10.42.147.127 |
| 3 | Deny | Inbound | ALL | ALL | 10.42.147.64 - 10.42.147.127 |
| 4 | Allow | Inbound | ALL | 53 | 10.42.147.64 - 10.42.147.127 |
| 5 | Allow | Inbound | TCP | ALL | 10.42.147.97 |

- **A.** Swap rules 1 and 5
- **B.** Swap rules 1 and 2
- **C.** Swap rules 1 and 4
- **D.** Swap rules 1 and 3

## Problem 10

Which one of these swaps changes whether this packet is allowed or denied? Packet: Outbound TCP port 53 from 10.42.167.177.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Outbound | ALL | 53 | 10.42.167.0/24 |
| 2 | Deny | Outbound | ALL | 53 | ALL |
| 3 | Deny | Inbound | UDP | 25 | 10.42.39.0/24 |
| 4 | Allow | Outbound | TCP | 53 | 10.42.167.177 |
| 5 | Allow | Inbound | TCP | ALL | 10.42.167.128 - 10.42.167.191 |

- **A.** Swap rules 1 and 4
- **B.** Swap rules 4 and 5
- **C.** Swap rules 1 and 3
- **D.** Swap rules 2 and 4

## Problem 11

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 80 from 10.42.255.189.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 10 | Allow | Inbound | TCP | 25 | 10.42.255.189 |
| 20 | Allow | Inbound | TCP | 80 | 10.42.255.128 - 10.42.255.191 |
| 30 | Deny | Inbound | ALL | ALL | 10.42.180.29 |
| 40 | Deny | Inbound | ALL | ALL | 10.42.255.0/24 |
| 50 | Deny | Inbound | TCP | 80 | 10.42.52.0 - 10.42.52.63 |

- **A.** Swap rules 30 and 40
- **B.** Swap rules 20 and 50
- **C.** Swap rules 10 and 20
- **D.** Swap rules 20 and 30

## Problem 12

Which one of these swaps changes whether this packet is allowed or denied? Packet: Inbound TCP port 80 from 10.42.229.63.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Deny | Outbound | TCP | 80 | 10.42.229.0 - 10.42.229.63 |
| 2 | Allow | Inbound | TCP | 80 | ALL |
| 3 | Deny | Inbound | UDP | 80 | 10.42.229.0/24 |
| 4 | Deny | Inbound | ALL | 80 | 10.42.229.0 - 10.42.229.63 |
| 5 | Allow | Inbound | TCP | 80 | 10.42.229.0/24 |

- **A.** Swap rules 2 and 5
- **B.** Swap rules 2 and 4
- **C.** Swap rules 2 and 3
- **D.** Swap rules 4 and 5
