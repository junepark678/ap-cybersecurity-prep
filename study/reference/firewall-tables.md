---
unit: 3
title: Firewall rule tables quick reference
topics:
  - rule table columns
  - first match
  - wildcards ranges and prefixes
  - final deny
  - packet traces
  - firewall types
  - network and host firewalls
---

# Firewall rule tables quick reference [coverage: LO-3.4.B, EK-3.4.A.1, EK-3.4.B.1]

A firewall decides which traffic may cross a boundary, in either direction. Its decisions
come from an access control list (ACL): an ordered table of rules that administrators write.
Keep this page open while you practise tracing packets through a table.

## Columns of a rule table [coverage: EK-3.4.B.3, EK-3.4.D.2, EK-4.3.D.4]

| Column | What it holds | Example |
|---|---|---|
| Rule | the rule's place in the order; lower numbers are checked first | `10` |
| Action | what happens to a match: Allow (permit) or Deny | `Allow` |
| Direction | Inbound (arriving) or Outbound (leaving) | `Inbound` |
| Protocol | TCP, UDP, ICMP or ALL | `TCP` |
| Port | the destination port: the service the packet is trying to reach | `22` |
| Source | the address the packet comes from | `10.42.10.0/24` |
| Destination | the address the packet is going to | `10.42.1.20` |

The course also writes one rule per line. `Allow inbound TCP port 22 from ALL;` is the row
Allow, Inbound, TCP, 22, source ALL. `Deny inbound TCP port 80 from 10.42.50.0/24;` is a Deny
row whose source is a block of addresses. A table with no Destination column matches any
destination.

## First match, step by step [coverage: EK-3.4.B.2, EK-4.3.D.2]

1. Start at the rule with the lowest number.
2. Compare the packet with every column of that rule: direction, protocol, port, source and
   destination.
3. If every column matches, apply that rule's action and stop. No later rule is read for this
   packet, even one that would also match.
4. If any single column fails, the rule does not apply. Move to the next rule and go back to
   step 2.
5. If no rule matches, the default decides (see the final-deny section).

A rule is a match only when all of its columns match. One wrong column is enough to skip it.

## Wildcards, ranges and prefixes [coverage: EK-3.4.D.2]

| Written as | Means | Example |
|---|---|---|
| `ALL` | any value in that column | port `ALL` matches every port |
| `20-21` | a port range, both ends included | ports 20 and 21 |
| `10.42.10.5 - 10.42.10.9` | an address range, both ends included | five addresses |
| `10.42.50.0/24` | every address sharing the first three numbers | `10.42.50.0` to `10.42.50.255`, 256 addresses |

Compare whole numbers between the dots, never single digits: `10.42.5.7` is not inside
`10.42.50.0/24`, because its third number is 5, not 50.

## Explicit and implicit final deny [coverage: EK-3.4.D.3]

An **explicit final deny** is a last rule that matches everything, such as
`DENY inbound TCP ALL from ALL;` or a row of Deny with ALL in every other column. Any packet
that reaches it is denied, and the table says so in writing.

An **implicit deny** is what many firewalls do when no rule matches at all: they drop the
packet even though no rule says so. The course does not state what happens when nothing
matches, so a question that depends on it should tell you the default. Writing the explicit
final deny removes the doubt, which is why administrators add it.

Because it matches everything, the final deny must stay last. Any rule placed after it is
never reached.

## Worked packet traces [coverage: LO-3.4.D, EK-3.4.B.2, EK-3.4.D.1]

Pinecross Library runs a network firewall in front of its server segment. The catalogue
server is `10.42.1.20`, staff desks use `10.42.10.0/24`, the IT desks are
`10.42.10.5 - 10.42.10.9`, and public Wi-Fi uses `10.42.50.0/24`. Traces 1 to 4 use this table:

| Rule | Action | Direction | Protocol | Port | Source | Destination |
|---|---|---|---|---|---|---|
| 10 | Allow | Inbound | TCP | 443 | ALL | 10.42.1.20 |
| 20 | Allow | Inbound | TCP | 22 | 10.42.10.5 - 10.42.10.9 | 10.42.1.20 |
| 30 | Deny | Inbound | TCP | 22 | ALL | ALL |
| 40 | Allow | Inbound | UDP | 53 | 10.42.10.0/24 | ALL |
| 45 | Deny | Outbound | TCP | 20-21 | ALL | ALL |
| 50 | Deny | ALL | ALL | ALL | ALL | ALL |

### Trace 1: a patron opens the catalogue [coverage: EK-3.4.B.2]

Packet: `Inbound TCP port 443 from 10.42.50.23 to 10.42.1.20`

- Rule 10: Inbound, TCP, port 443, source ALL, destination 10.42.1.20. Every column matches.

**Result: Allow, first match rule 10.** Rules 20 to 50 are never reached, because the
firewall stops at the first match.

### Trace 2: an IT desk logs in to the server [coverage: EK-3.4.B.2, EK-3.4.D.2]

Packet: `Inbound TCP port 22 from 10.42.10.7 to 10.42.1.20`

- Rule 10: port 22 is not 443. No match.
- Rule 20: Inbound, TCP, port 22, and 10.42.10.7 lies inside 10.42.10.5 - 10.42.10.9. Match.

**Result: Allow, first match rule 20.** Rules 30 to 50 are never reached. Rule 30 would deny
this packet, but the firewall stopped at rule 20 before reading it.

### Trace 3: a Wi-Fi device tries to log in [coverage: EK-3.4.B.2, EK-3.4.D.2]

Packet: `Inbound TCP port 22 from 10.42.50.23 to 10.42.1.20`

- Rule 10: port 22 is not 443. No match.
- Rule 20: 10.42.50.23 is outside the IT desk range. No match.
- Rule 30: Inbound, TCP, port 22, source ALL, destination ALL. Match.

**Result: Deny, first match rule 30.** Rules 40 to 50 are never reached, because rule 30
already decided.

### Trace 4: a packet no specific rule covers [coverage: EK-3.4.D.3]

Packet: `Inbound UDP port 161 from 10.42.10.8 to 10.42.1.20`

- Rules 10, 20 and 30: the protocol is UDP, not TCP. No match.
- Rule 40: UDP from a staff desk, but port 161 is not 53. No match.
- Rule 45: the direction is Outbound, not Inbound. No match.
- Rule 50: ALL in every column. Match.

**Result: Deny, first match rule 50.** Rule 50 is the last rule, so no later rule exists to
reach. Delete it and nothing matches; the outcome then depends on the default, usually an
implicit deny.

### Trace 5: rule shadowing [coverage: EK-3.4.D.3]

The library wants Wi-Fi devices to reach the catalogue on port 443 and nothing else. Its first
attempt:

| Rule | Action | Direction | Protocol | Port | Source | Destination |
|---|---|---|---|---|---|---|
| 10 | Deny | Inbound | TCP | ALL | 10.42.50.0/24 | ALL |
| 20 | Allow | Inbound | TCP | 443 | 10.42.50.0/24 | 10.42.1.20 |
| 30 | Allow | Inbound | TCP | 443 | 10.42.10.0/24 | 10.42.1.20 |
| 40 | Deny | ALL | ALL | ALL | ALL | ALL |

Packet: `Inbound TCP port 443 from 10.42.50.61 to 10.42.1.20`

- Rule 10: Inbound, TCP, port ALL, and 10.42.50.61 is inside 10.42.50.0/24. Match.

**Result: Deny, first match rule 10.** Rules 20 to 40 are never reached. Rule 20 is
**shadowed**: every packet it could match is matched first by the broader rule 10, so rule 20
can never apply to anything.

### Trace 6: swapping the order fixes it [coverage: EK-3.4.D.3]

Swap rules 10 and 20, so the specific allow comes before the broad deny:

| Rule | Action | Direction | Protocol | Port | Source | Destination |
|---|---|---|---|---|---|---|
| 10 | Allow | Inbound | TCP | 443 | 10.42.50.0/24 | 10.42.1.20 |
| 20 | Deny | Inbound | TCP | ALL | 10.42.50.0/24 | ALL |
| 30 | Allow | Inbound | TCP | 443 | 10.42.10.0/24 | 10.42.1.20 |
| 40 | Deny | ALL | ALL | ALL | ALL | ALL |

Packet: `Inbound TCP port 443 from 10.42.50.61 to 10.42.1.20`

- Rule 10: Inbound, TCP, port 443, source inside 10.42.50.0/24, destination 10.42.1.20. Match.

**Result: Allow, first match rule 10.** Rules 20 to 40 are never reached. The same rules in a
new order give the opposite result. Wi-Fi TCP traffic to any other port still fails rule 10
and is denied by rule 20, and anything else from Wi-Fi falls to rule 40.

## Stateless, stateful and next-generation [coverage: LO-3.4.A, EK-3.4.A.2, EK-3.4.A.3, EK-3.4.A.4]

| | Stateless | Stateful | Next-generation (NGFW) |
|---|---|---|---|
| Also called | stateless filtering | dynamic packet filtering | NGFW |
| Decides using | each packet's header on its own: addresses, ports, protocol | the header plus the state of the connection the packet belongs to | everything a stateful firewall uses, plus the application and the packet's contents |
| Knows if a packet answers a request it allowed | no | yes | yes |
| Adds | nothing beyond header checks | rules based on connection context | application filtering, deep packet inspection, intrusion prevention |
| In one line | checks each packet alone | remembers conversations | understands applications |

All three still use an ordered rule table and first match. They differ in what a rule can
look at.

## Network and host firewalls [coverage: LO-3.4.C, EK-3.4.C.1, EK-3.4.C.3, LO-4.3.D, EK-4.3.D.1, EK-4.3.D.3]

| | Network firewall | Host firewall |
|---|---|---|
| Runs on | a dedicated appliance, or built into a router or other network device | one computer, as software |
| Protects | every device behind it | only that computer |
| Placed | at each segment boundary and wherever the internal network meets the internet | on each device that needs it |
| Still protects when | the threat is outside the boundary | the local network itself is compromised |

Each segment's firewall can be as strict as that segment's data requires. Outbound rules
matter on both kinds: blocking unneeded ports and services, such as rule 45 above stopping
file transfers on TCP 20-21, limits data loss. Using both kinds gives layered protection.

## Not required for this course [coverage: LO-3.4.D]

- the command syntax of any particular firewall product;
- address blocks other than `/24`, and general subnet arithmetic;
- how a stateful firewall tracks connections, such as TCP handshake details;
- how deep packet inspection works: recognise it as an NGFW feature only;
- reading firewall logs, which another reference covers.
