---
unit: 3
title: Reading firewall tables
topics: ["3.4", "4.3"]
---

# Reading firewall tables [coverage: LO-3.4.B, LO-3.4.D]

**Stop at the first complete match.** A later, narrower rule has no power
to reverse that decision. To explain a verdict, name the first matching
rule and point out the field that ruled out each earlier one.

## Read the columns [coverage: EK-3.4.B.1, EK-3.4.B.3, EK-3.4.D.2, EK-4.3.D.4]

An access control list (ACL) is an ordered set of rules. Find the protected
network or device first so you know which way traffic is moving.

| Column | Question to ask |
| --- | --- |
| Rule | Where is this row in the order? |
| Action | If the row matches, does it allow (permit) or deny (block) the packet? |
| Direction | Is the packet entering (inbound) or leaving (outbound)? `ALL` covers both. |
| Protocol | Does the packet use the listed protocol, such as TCP or UDP? |
| Port | Which **destination** port is the packet trying to reach? |
| Source | Where did the packet come from? |
| Destination, if shown | Which address is the packet going to? |

Some tables group tests into a single **criterion** column or name a service
or application. The tables below leave the destination address unrestricted.

**Write a row as one line.** Read the columns after the rule number from
left to right. For example, rule 3 in the first table becomes
`Allow inbound TCP port 22 from 10.42.9.0/24;`. The address block after
`from` identifies the senders. The receiving service uses port 22, the
usual port for SSH.

- **Wildcard.** `ALL` accepts any value in its own column.
  `Deny inbound TCP ALL from ALL;` covers every port and source, but
  still requires inbound TCP. A universal deny has `ALL` in every
  condition column, including Direction and Protocol.
- **Range.** Include both ends. The source range `10.42.8.40 - 10.42.8.49`
  covers ten addresses. The same inclusive convention applies to a port
  range such as `8000-8002`, which includes 8000, 8001 and 8002.
- **Prefix.** `10.42.9.0/24` covers `10.42.9.0` through `10.42.9.255`.
  Compare the first three whole numbers. A source of `10.42.90.7` fails
  because its third number is 90. Only the final number may vary.

## Trace a packet [coverage: EK-3.4.B.2]

1. Write down direction, protocol, destination port and source. Include
   the destination address if the table tests it.
2. Start at the top. Compare every condition in the row with the same packet.
   One failed condition is enough to move down a row.
3. When all conditions agree, record the rule number and its action. Stop.
4. If the table ends without a match, use the stated default. An **implicit
   deny** blocks unmatched traffic without a rule number. An **explicit
   deny** appears in the table and must match like any other row. If no
   default is given, a miss alone cannot tell you the outcome.

## Before the swap [coverage: EK-3.4.D.1, EK-3.4.D.3]

A library wants only its maintenance network (`10.42.9.0/24`) to reach
SSH on the protected segment. These tables check each packet independently.
Both have a default policy of **deny** for any packet left over.
Cover the answer under each packet and predict where you will stop.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | 443 | 10.42.8.40 - 10.42.8.49 |
| 2 | Deny | Inbound | TCP | 22 | ALL |
| 3 | Allow | Inbound | TCP | 22 | 10.42.9.0/24 |
| 4 | Allow | Outbound | UDP | 123 | 10.42.6.12 |
| 5 | Deny | Inbound | ALL | ALL | ALL |

**1. Range endpoint** · `Inbound TCP port 443 from 10.42.8.49`

**Rule 1 · Allow.** The source is the last included address and all other
fields match. The first match decides, so skip rules 2–5.

**2. One address beyond** · `Inbound TCP port 443 from 10.42.8.50`

**Rule 5 · Deny.** The source misses rule 1. Rules 2 and 3 require port 22.
Rule 4 requires outbound traffic. Rule 5 is the last rule. It matches every
remaining inbound packet, so this explicit deny decides before the default.

**3. Maintenance request** · `Inbound TCP port 22 from 10.42.9.7`

**Rule 2 · Deny.** Rule 1 requires port 443. Rule 2 blocks inbound TCP
port 22 from any source, so skip rules 3–5.
This is **shadowing**. Every packet that could match rule 3 already matches
rule 2. Even a packet from the maintenance network is blocked.

**4. Outbound request** · `Outbound UDP port 123 from 10.42.6.12`

**Rule 4 · Allow.** Rules 1–3 are inbound. All four conditions in rule 4
match, so skip rule 5. Outbound traffic that misses rule 4
also misses the inbound-only final row, so it gets the implicit deny.

## After the swap [coverage: EK-3.4.D.3]

Exchange the contents of rows 2 and 3. Keep the row numbers in order.
Test the same request again, then change only its source.

| Rule | Action | Direction | Protocol | Port | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | Allow | Inbound | TCP | 443 | 10.42.8.40 - 10.42.8.49 |
| 2 | Allow | Inbound | TCP | 22 | 10.42.9.0/24 |
| 3 | Deny | Inbound | TCP | 22 | ALL |
| 4 | Allow | Outbound | UDP | 123 | 10.42.6.12 |
| 5 | Deny | Inbound | ALL | ALL | ALL |

**5. Same maintenance request** · `Inbound TCP port 22 from 10.42.9.7`

**Rule 2 · Allow.** Port 22 misses rule 1. The source is inside the permitted
prefix, so the exception wins. Skip rules 3–5, including the broad deny.

**6. Outside the prefix** · `Inbound TCP port 22 from 10.42.8.7`

**Rule 3 · Deny.** Rule 1 requires port 443. The third number of the source
is 8, so rule 2 fails. Rule 3 covers all sources for inbound TCP port 22,
so skip rules 4–5. The swap kept this block in place.

## What can the firewall see? [coverage: LO-3.4.A, EK-3.4.A.2, EK-3.4.A.3, EK-3.4.A.4]

| Type | Evidence used | What that means for a decision |
| --- | --- | --- |
| Stateless | Packet headers | Check addresses, protocol and ports afresh for each packet. |
| Stateful (dynamic packet filtering) | Headers and connection state | A reply in an allowed connection can be treated differently from an unsolicited packet. |
| Next-generation (NGFW) | Connection context plus application filtering, deep packet inspection and intrusion prevention | Two applications using the same port can receive different decisions. |

## Where does it apply? [coverage: EK-3.4.A.1, LO-3.4.C, LO-4.3.D, EK-4.3.D.1, EK-4.3.D.2]

| Firewall | Where it runs | Traffic it checks |
| --- | --- | --- |
| Network | A dedicated appliance or a router at a segment or internet boundary | Traffic crossing that boundary in either direction |
| Host | Software on one device | Traffic entering or leaving that device |

Traffic between neighbors on the same segment can reach a host firewall
without crossing the network boundary. Trace each ACL from its own first
row. If both are on the path, either can block delivery.
