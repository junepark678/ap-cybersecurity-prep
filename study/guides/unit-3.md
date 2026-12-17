---
unit: 3
title: Securing Networks
topics:
  - id: "3.1"
    title: Network Vulnerabilities and Attacks
  - id: "3.2"
    title: "Protecting Networks: Managerial Controls and Wireless Security"
  - id: "3.3"
    title: "Protecting Networks: Segmentation"
  - id: "3.4"
    title: "Protecting Networks: Firewalls"
  - id: "3.5"
    title: Detecting Network Attacks
---

# Unit 3: Securing Networks [coverage: LO-3.1.A, LO-3.1.B, LO-3.1.C, LO-3.2.A, LO-3.2.B, LO-3.3.A, LO-3.3.B, LO-3.4.A, LO-3.4.B, LO-3.4.C, LO-3.4.D, LO-3.5.A, LO-3.5.B, LO-3.5.C, LO-3.5.D, LO-3.5.E]

This unit is about the network itself: the cables, switches, routers and radio links that
carry data between devices. You will learn how adversaries abuse a network, what written
rules and settings make it harder to abuse, how splitting a network into parts limits
damage, how firewalls decide what may pass, and how defenders notice an attack that is
already happening.

Every example in this guide takes place at one invented organization, **Pinecross
Library**, a public library with a staff office, a reading room with public computers,
free patron Wi-Fi and a public online catalog. **Mira Vale** is the library's network
technician; her account name is `mvale`, and the circulation-desk computer she often
works from is `desk-01`. The library's addresses all begin with `10.42`, its own web
names end in `pinecross.test`, and addresses that begin with `203.0.113` stand for
computers out on the internet. None of these are real places, people or systems.

How each topic is laid out: first the ideas, in plain language; then a worked example
at Pinecross; then common confusions, each stated as a contrast and corrected; then
questions to check yourself, with answers in a separate subsection so you can try them
first; and finally the key terms with short definitions.

A few places in this unit follow the course framework's own way of classifying or naming
things, which is not always how the same words are used elsewhere. Each one is marked
with **Framework rule** where it comes up, and all of them are gathered in the last
section, [Where the framework differs from common usage](#where-the-framework-differs-from-common-usage-coverage-ek-31a1-ek-31a2-ek-31a3-ek-31a4-ek-31c3-ek-32a3-ek-32a4-ek-32b3-ek-33a1-ek-33a3-ek-33b4-ek-34a3-ek-34a4-ek-34d2-ek-35a3-ek-35d3-ek-35e1).

## 3.1 Network Vulnerabilities and Attacks [coverage: LO-3.1.A, LO-3.1.B, LO-3.1.C]

Topic 3.1 has three jobs: recognize four named attacks and what each one leads to,
explain how a badly designed or badly configured network lets adversaries in, and rate
how risky a network weakness is.

Before the attacks make sense you need three pieces of vocabulary.

- An **IP address** is the logical address a device uses on a network, such as
  `10.42.1.21`. It can change when a device moves to a different network.
- A **MAC address** (media access control address) is the hardware address built into a
  network interface, written as six pairs of hexadecimal digits such as
  `02:4c:00:00:01:15`. Devices on the same local network deliver frames to each other by
  MAC address.
- The **default gateway** is the router a device sends traffic to when the destination
  is not on its own local network. In this course the gateway keeps an **ARP table**
  (address resolution protocol table): a list that pairs each local IP address with the
  MAC address that currently owns it.

In this unit "MAC" always means media access control, the hardware address. Unit 5 uses
the same three letters for an access-control model; when you write about either, spell
out which one you mean.

### On-path attacks and ARP poisoning [coverage: LO-3.1.A, EK-3.1.A.1]

In an **on-path attack**, also called a **man-in-the-middle** attack, the adversary
places themselves inside the stream of data between two parties. Each party believes it
is talking straight to the other, but every message passes through the adversary, who
can read it, keep a copy of it, or change it before passing it on.

The course's named example is **ARP poisoning**. The default gateway uses its ARP table
to decide which MAC address should receive traffic for each IP address. The adversary
sends forged ARP messages that claim "the IP address of the target belongs to my MAC
address." If the gateway accepts them, its table now lists the adversary's MAC address
next to the target's IP address, and traffic meant for the target is delivered to the
adversary's device instead. The adversary can then forward it on, so the target notices
nothing.

Claiming a MAC address that belongs to someone else is **MAC spoofing**. ARP poisoning
attaches the attacker's MAC to someone else's IP address; MAC spoofing is pretending to
have someone else's MAC address in the first place.

![Before and after ARP poisoning: the gateway's ARP table entry for desk-01 is changed to the adversary's MAC address, so traffic for desk-01 detours through the adversary's laptop.](../assets/unit-3-arp-poisoning.svg)

> **Framework rule.** The course describes ARP poisoning as an attack on the default
> gateway's ARP table. In wider practice every device keeps its own ARP cache, and an
> attacker usually poisons several of them at once. Answer course questions with the
> gateway version.

### Eavesdropping and MAC flooding [coverage: LO-3.1.A, EK-3.1.A.2]

**Eavesdropping**, also called **sniffing**, is capturing data while it travels and
recording or copying it. Unlike an on-path attack, the eavesdropper does not need to
change anything; they only listen.

The course's named example is **MAC flooding**. A **switch** normally learns which MAC
address sits behind each of its ports and sends each **Ethernet frame** (the unit of
data on a wired local network) only out of the port where its destination lives. In MAC
flooding the adversary sends the switch a flood of frames, each claiming to come from a
different made-up MAC address. The switch's memory for addresses fills up, and it falls
back to **broadcast mode**: it sends every frame out of every port. Now the adversary's
device receives a copy of everyone's traffic and can collect whatever passes, possibly
including sensitive information.

> **Framework rule.** The course files MAC flooding under eavesdropping, because the
> point of the attack is to see traffic. It also calls the switch's fallback behaviour
> "broadcast mode." You may see other names for that fallback elsewhere; use the
> course's term.

### Credential harvesting and DNS poisoning [coverage: LO-3.1.A, EK-3.1.A.3]

**Credential harvesting** means collecting other people's login details. The usual
method is a counterfeit login page that looks like a real one; users type their genuine
user names and passwords, and the adversary keeps and reuses them.

The **domain name system (DNS)** turns names such as `catalog.pinecross.test` into IP
addresses. A **DNS record** is one entry in that system, for example "this name is at
this address." An **authoritative name server (NS)** is the server that holds the
official records for a domain.

The course's named example of credential harvesting is **DNS poisoning**. The adversary
pretends to be the authoritative name server and slips a bogus record into a DNS server.
When browsers ask that server where a site lives, they are sent to the adversary's
malicious copy, which is built to capture credentials.

> **Framework rule.** DNS poisoning is filed under credential harvesting. Elsewhere you
> may see DNS poisoning treated as its own category of attack, with stealing logins as
> just one possible goal. On this exam, if the question asks which kind of attack DNS
> poisoning is an example of, the answer is credential harvesting.

### Denial of service and the smurf attack [coverage: LO-3.1.A, EK-3.1.A.4]

A **denial of service (DoS)** attack makes a resource unavailable to the people who are
allowed to use it. When many devices attack one target at the same time, it is a
**distributed denial of service (DDoS)** attack.

The course's named example is the **smurf attack**, which uses **Internet Control
Message Protocol (ICMP)** traffic. ICMP carries small control messages between devices,
including the request-and-reply messages used to check whether a device is reachable.
Every local network has a **broadcast address**: a message sent there is delivered to
every device on that network. In a smurf attack the adversary sends many ICMP requests
to the broadcast address and forges the victim's address as the sender. The gateway
passes each request to every device, every device dutifully replies to the victim, and
the victim is buried under replies, so legitimate messages cannot get through.

> **Framework rule.** The course classes a smurf attack as a denial of service attack,
> and uses DDoS when many devices strike one target together. Many other sources call
> every smurf attack a DDoS because many devices end up replying. On this exam, call a
> smurf attack a DoS, and use DDoS when a scenario says many devices are attacking one
> target at once.

### How weak network design lets adversaries in [coverage: LO-3.1.B, EK-3.1.B.1, EK-3.1.B.2, EK-3.1.B.3, EK-3.1.B.4, EK-3.1.B.5, EK-3.1.B.6, EK-3.1.B.7]

The four attacks above are easier when a network has been built or set up carelessly.
The course names seven such weaknesses. Each line below gives the weakness, then what it
lets an adversary do.

1. **No firewall, or a badly configured one.** Malicious traffic can reach the network
   freely: traffic meant to overwhelm it (a DoS), traffic that maps its internal layout
   (**network mapping**), or traffic that pretends to come from a legitimate device
   (**spoofing**).
2. **One compromised device on the LAN.** A **local area network (LAN)** is the network
   inside one site. Once an adversary controls one device there, they often use it as a
   stepping stone to other devices on the same LAN. Moving from device to device like
   this is **lateral movement**.
3. **No port security on switch ports.** A wall **data port** is wired to a **switch
   port**. If **port security** is off, anyone who plugs a device into the wall reaches
   the LAN through that switch port and can try DoS attacks, MAC flooding or MAC
   spoofing.
4. **Wireless signal that leaks outside the building.** If a **wireless access point**
   sends its signal past the secured area, people outside can pick up its signals and its
   **beacon frames** (the regular announcements that advertise the network), learn about
   the network, and try eavesdropping or **cryptographic attacks** (attempts to defeat
   its encryption).
5. **No check on who joins.** Simply being on a network gives an adversary a base for
   attacks from the inside. A network that never checks who or what is connecting
   (**authentication**) is easier to join.
6. **Open network ports that allow a rogue access point.** If a wall port is left live
   and unwatched, an adversary can plug in a wireless access point of their own, a
   **rogue access point**. Its radio link lands right on the internal LAN, bypassing the
   firewall, and the adversary may not even have to be inside the building to use it.
7. **Weak wireless encryption.** If an adversary can defeat a wireless network's
   encryption, they can **intercept**, steal or change the data it carries.

### Rating network risk [coverage: LO-3.1.C, EK-3.1.C.1, EK-3.1.C.2, EK-3.1.C.3, EK-3.1.C.4, EK-3.1.C.5, EK-3.1.C.6]

Network weaknesses threaten all three parts of the security triad:

- **confidentiality**, when data in transit is intercepted;
- **integrity**, when data in transit is altered;
- **availability**, when a DoS attack takes services away;

and all three at once when an adversary uses lateral movement to reach systems that are
more critical or hold more sensitive data.

Defenders find many of these weaknesses with a **vulnerability scanner**: an automated
tool that inspects networks, devices and applications for weaknesses that are already
known. A typical scanner report lists each vulnerability found, how severe it is, and
what to do about it (the **mitigation recommendation**).

To rate a weakness, weigh two questions: how easy is it to exploit, and how much damage
would it do? The course uses three levels.

| Rating | What it looks like on a network |
|---|---|
| High | Easy to exploit, and the damage is significant: the adversary can capture traffic, spoof a legitimate device or launch a DoS. |
| Moderate | The main thing an adversary gains is information about the systems or devices on the network. |
| Low | Hard to exploit, and the likely damage is minimal. |

One more fact feeds the likelihood half: exploiting a network flaw usually takes
advanced technical skill, which lowers the chance that just anyone will do it. Judge that
skill for each weakness separately. A wall port with port security switched off takes no
skill at all to plug into, so its likelihood is high even though network attacks in
general are skilled work.

### Worked example: reading a scanner report at Pinecross [coverage: LO-3.1.C, EK-3.1.C.2, EK-3.1.C.4, EK-3.1.C.5, EK-3.1.C.6, EK-3.1.B.3, EK-3.1.B.4, EK-3.1.B.6]

Mira runs the library's vulnerability scanner after a weekend of building work. The
report has three entries. The scanner's own severity column is shown, but Mira must
still decide what each means for Pinecross and record her own rating.

| # | Finding | Scanner severity | Recommended mitigation |
|---|---|---|---|
| 1 | Wall ports in the community meeting room are live and their switch ports have port security disabled. | Serious | Enable port security; disable unused ports. |
| 2 | The patron Wi-Fi access points send beacon frames that name the network and its security type. | Informational | Review whether beacons are needed. |
| 3 | The lobby display's settings page has a known flaw that can be reached only by opening the sealed case and attaching a cable to its circuit board; the display holds no data. | Minor | Apply the vendor update when convenient. |

**Entry 1.** Anyone attending a public event can plug a laptop into the wall. No skill
or password is needed, so exploitation is easy. Through that port the visitor reaches
the LAN and can try MAC flooding (eavesdropping on everyone), MAC spoofing (posing as a
staff device), a DoS, or even plug in a rogue access point and leave. Easy and
significant: **high**.

**Entry 2.** Beacon frames tell anyone nearby that a network exists and what kind of
security it uses. That helps an adversary plan, but on its own it does not capture
traffic or knock anything over. The main payoff is information about the network:
**moderate**.

**Entry 3.** Exploiting it needs physical access to the inside of a sealed device plus
specialist skill, and the display stores nothing of value. Hard and minimal: **low**.

Mira's record for entry 1 reads: "High. Live, unprotected wall ports in a public room let
any visitor join the staff LAN and capture or disrupt traffic. Mitigation: enable port
security on these switch ports today and disable ports not in use." Notice that her
rating comes from the facts about exposure and impact, not from the scanner's label.

### Common confusions in 3.1 [coverage: LO-3.1.A, LO-3.1.C, EK-3.1.A.1, EK-3.1.A.2, EK-3.1.A.3, EK-3.1.A.4, EK-3.1.C.5]

- **On-path versus eavesdropping.** An on-path attacker sits between two parties and can
  alter what passes; an eavesdropper only copies. ARP poisoning is on-path; MAC flooding
  is eavesdropping.
- **ARP poisoning versus MAC spoofing versus MAC flooding.** ARP poisoning changes which
  MAC address the gateway pairs with an IP address. MAC spoofing is pretending to own
  another device's MAC address. MAC flooding overwhelms a switch with many fake MAC
  addresses so it broadcasts everything. Three different tricks, all using MAC
  addresses.
- **DNS poisoning versus credential harvesting.** Credential harvesting is the goal and
  the category; DNS poisoning is one technique that achieves it, by steering browsers to
  a fake login page.
- **DoS versus DDoS.** The difference is not how much damage is done but how many
  devices are attacking: one source is DoS, many attacking together is DDoS.
- **Moderate versus low risk.** "Moderate" is not "a bit less than high." It describes a
  weakness whose main use is learning about the network. A weakness that is hard to
  exploit and does little harm is low.
- **Scanner severity versus your rating.** The scanner reports a severity; your job is to
  judge risk in context, using how easy the weakness is to exploit at your site and what
  it would cost.

### Check yourself: 3.1 [coverage: LO-3.1.A, LO-3.1.B, LO-3.1.C]

1. A device keeps sending forged messages so that the gateway pairs the printer's IP
   address with the device's own MAC address. Name the attack and the broader category
   the course puts it in.
2. At a bus station, a fake sign-in page for the city's library card system collects
   card numbers after travelers' browsers are steered there by a planted DNS record.
   Which category of attack is this, and which named technique steered the browsers?
3. Why does sending ICMP requests to a broadcast address, rather than to the victim
   directly, make a smurf attack stronger?
4. A school leaves the network jack in an empty classroom live, without port security.
   Give two attacks a visitor could try through it.
5. A scan finds that a guest network reveals the model number of every printer attached
   to it. Using the course's three levels, rate this risk and justify the rating.
6. Explain how a rogue access point lets an adversary bypass a firewall.

### Answers: 3.1 [coverage: LO-3.1.A, LO-3.1.B, LO-3.1.C]

1. ARP poisoning. The course classes it as an on-path (man-in-the-middle) attack.
2. Credential harvesting; the steering was done by DNS poisoning.
3. Every device on the network receives the broadcast request and replies to the forged
   sender, the victim, so one request turns into many replies aimed at the victim.
4. Any two of: MAC flooding, MAC spoofing, a DoS attack, or connecting a rogue access
   point to reach the LAN by radio.
5. Moderate. The main gain is information about devices on the network, not captured
   traffic or an outage.
6. The rogue access point is plugged into an open port inside the network, so its
   wireless link lands straight on the internal LAN behind the firewall; traffic over it
   never crosses the firewall at all.

### Key terms: 3.1 [coverage: LO-3.1.A, LO-3.1.B, LO-3.1.C]

- **address resolution protocol (ARP)**: the method a local network uses to match IP
  addresses with MAC addresses.
- **ARP poisoning**: forging ARP messages so a gateway's ARP table pairs a target's IP
  address with the adversary's MAC address.
- **default gateway**: the router a device sends traffic to when the destination is
  outside its own local network.
- **IP address**: the logical address of a device on a network.
- **media access control (MAC) address** / **MAC address**: the hardware address of a
  network interface, used to deliver frames on a local network.
- **MAC spoofing**: claiming to have another device's MAC address.
- **on-path attack** / **man-in-the-middle**: an attack in which the adversary sits
  between two parties and can capture, copy or alter what they exchange.
- **MAC flooding**: sending a switch frames with many different fake MAC addresses until
  it broadcasts every frame.
- **switch**: a device that connects devices on a wired LAN and forwards frames by MAC
  address.
- **Ethernet frame**: one unit of data on a wired local network.
- **broadcast mode**: the course's name for a switch sending every frame out of every
  port.
- **eavesdropping** / **sniffing**: capturing data in transit and recording or copying
  it.
- **domain name system (DNS)**: the system that turns names into IP addresses.
- **DNS poisoning**: planting a bogus record in a DNS server, by posing as the
  authoritative name server, so browsers are sent to a malicious site.
- **authoritative name server (NS)**: the server that holds the official DNS records for
  a domain.
- **DNS record**: one entry in DNS, such as which address a name points to.
- **credential harvesting**: collecting genuine login details, usually through a fake
  login page.
- **smurf attack**: a DoS in which ICMP requests carrying the victim's forged address are
  sent to a broadcast address, so every device replies to the victim.
- **Internet Control Message Protocol (ICMP)**: the protocol for small control messages
  between devices, such as reachability checks.
- **broadcast address**: an address that delivers a message to every device on a local
  network.
- **denial of service (DoS)** / **DoS**: an attack that makes a resource unavailable to
  authorized users.
- **distributed denial of service (DDoS)**: a DoS carried out by many devices against one
  target at the same time.
- **malicious traffic**: network traffic sent to cause harm, such as flooding, mapping or
  spoofing traffic.
- **network mapping**: working out a network's internal layout and devices.
- **spoofing**: pretending to be a legitimate device or sender.
- **firewall**: software or a device that decides which traffic may cross a network
  boundary.
- **compromised device**: a device an adversary has taken control of.
- **local area network (LAN)** / **LAN**: the network that connects devices within one
  site.
- **lateral movement**: using one compromised device to reach other devices on the same
  network.
- **data port**: a wall socket that connects a device to the wired network.
- **switch port**: the port on a switch that a data port is wired to.
- **port security**: a switch setting that limits how many addresses one switch port may
  be assigned, so random devices and floods are stopped.
- **beacon frame**: a regular wireless announcement that advertises a network and its
  basic settings.
- **wireless access point**: a device that connects wireless devices to a network.
- **cryptographic attack**: an attempt to defeat the encryption protecting data.
- **authentication**: checking who or what is connecting before letting it in.
- **join network**: connecting a device to a network so it can send and receive traffic
  there.
- **rogue access point**: a wireless access point an adversary connects to an open port
  without permission.
- **open network port**: a live wall or switch port that nobody is controlling.
- **firewall bypass**: our working label (not course vocabulary) for traffic that reaches
  the internal network without ever crossing the firewall.
- **wireless encryption**: scrambling wireless traffic so that intercepted frames cannot
  be read.
- **intercept**: to catch data on its way between two parties.
- **confidentiality**: keeping data from people who should not see it.
- **integrity**: keeping data from being changed without authorization.
- **availability**: keeping systems and data usable by the people who need them.
- **data in transit**: data moving across a network.
- **vulnerability scanner**: an automated tool that checks networks, devices and
  applications for known weaknesses.
- **known vulnerability**: a weakness that has already been found and documented.
- **severity**: how serious a scanner judges a vulnerability to be.
- **mitigation recommendation**: the fix a scanner report suggests for a vulnerability.
- **exploit**: to take advantage of a vulnerability; also the method used to do so.
- **technical ability**: the skill an adversary needs to carry out an exploit.
- **likelihood**: how probable it is that a weakness will be exploited.
- **high risk**: easy to exploit with significant impact.
- **capture traffic**: to record network data as it passes.
- **moderate risk**: a weakness whose main payoff is information about the network's
  systems.
- **information gathering**: collecting facts about a target to plan later attacks.
- **low risk**: hard to exploit, with minimal impact.
- **difficult to exploit**: needing rare access or skill before an exploit can work.
- **minimal impact**: little damage even if the weakness is exploited.

## 3.2 Protecting Networks: Managerial Controls and Wireless Security [coverage: LO-3.2.A, LO-3.2.B]

Topic 3.2 covers two kinds of protection. **Managerial controls** are written policies
that state what the network must be like. **Wireless settings** are the switches and
options on access points that actually make the wireless network safer. A policy says
what must be true; a setting makes it true.

### Network security policies [coverage: LO-3.2.A, EK-3.2.A.1, EK-3.2.A.2, EK-3.2.A.3, EK-3.2.A.4]

A security policy sets the minimum standard a type of equipment or connection must meet.
The course describes four. Each lists requirements it **may** contain; a real
organization picks the ones that fit.

**Router security policy.** The minimum configuration for routers. It may:

- forbid **local user accounts** on the router, so that every login is checked by an
  approved **authentication server** instead of by passwords stored on the router itself;
- switch off services that are not needed. **Telnet**, an old remote-login service, is
  the course's example;
- require a **firewall**, which may be a separate device rather than part of the router.

**Switch security policy.** The baseline every switch must meet. It may:

- forbid local user accounts, sending logins to an approved authentication server;
- require **port security**;
- require **MAC filtering**, which lets only listed devices connect.

**VPN policy.** A **virtual private network (VPN)** lets an employee reach the internal
network from outside over a protected connection. A **VPN policy** sets the minimum
security for doing so. It may:

- say which roles in the organization may use the VPN;
- set the **authentication requirement**, for example a **public/private key** pair or
  **multifactor authentication (MFA)**;
- forbid **split tunneling**, which is also called **dual tunneling**.

**Wireless security policy.** Rules for all of the organization's wireless networks. It
may require:

- users to authenticate with the **extensible authentication protocol (EAP)**, linked to
  an approved authentication server;
- all wireless traffic to be encrypted with **AES**, using at least a stated **key
  length**;
- **beacon frames** to be switched off on the access points.

> **Recognition only.** The course names split tunneling and EAP but does not explain how
> they work, so you are expected to recognize them in a policy, not describe their
> internals. For background only: split tunneling usually means a connected device sends
> some of its traffic through the VPN and the rest straight to the internet at the same
> time; EAP is a framework for passing a user's login to an authentication server.

### Wireless security settings [coverage: LO-3.2.B, EK-3.2.B.1, EK-3.2.B.2, EK-3.2.B.3, EK-3.2.B.4]

The course lists four groups of settings for a **wireless access point (WAP)**.

1. **Turn off beacon frames.** Without beacon broadcasts, adversaries have a harder time
   finding the network and learning its basic characteristics.
2. **Set signal strength and broadcast direction.** Lower the power and aim the antennas
   so the coverage stays inside the area that needs it, rather than spilling into the
   street or car park.
3. **Use strong encryption.** Encryption makes intercepted frames unreadable. Among the
   **wireless encryption protocols** the course lists, **WEP**, the original **WPA** and
   **WPS** have documented weaknesses and count as insecure. **WPA3** is the strongest
   at present.
4. **Control who joins.** **MAC filtering** blocks devices whose MAC addresses are not
   on the allowed list, and requiring users to log in (**authentication**) adds a check
   on the person as well as the device.

| Protocol | Course classification |
|---|---|
| WEP | Insecure |
| WPA (original) | Insecure |
| WPS | Insecure |
| WPA3 | Strongest available |

> **Framework rule.** The course lists WPS alongside WEP and WPA as a wireless
> encryption protocol. In common usage WPS is a quick device-pairing feature rather than
> an encryption scheme. For this course, treat WPS as a weak choice to avoid, and do not
> argue about what kind of thing it is.

### Worked example: bringing Pinecross Wi-Fi in line with policy [coverage: LO-3.2.A, LO-3.2.B, EK-3.2.A.4, EK-3.2.B.1, EK-3.2.B.2, EK-3.2.B.3, EK-3.2.B.4, EK-3.1.B.4]

Pinecross has two wireless networks: a staff network and a patron network. The library
board adopts this wireless security policy:

> Staff wireless users authenticate with EAP against the library's approved
> authentication server. All wireless traffic is encrypted with AES with a key length of
> at least 128 bits. Access points on the staff network do not send beacon frames.

Mira compares the staff access point's current settings with the policy. She also walks
around the building with a laptop and finds the staff network is usable from the bus
stop across the street.

| Setting | Current value | Required by | Change |
|---|---|---|---|
| Encryption | WPA (original), with WPS pairing on | Policy: AES, 128-bit minimum; course: WPA3 strongest | Switch to WPA3 and turn WPS off |
| Login | One shared password for everyone | Policy: EAP with authentication server | Each staff member signs in through the server |
| Beacon frames | On | Policy: off on staff access points | Turn beacons off |
| Signal | Full power, antenna aimed at the front windows | Setting 2: keep coverage inside | Reduce power and aim toward the staff office |
| Allowed devices | Any | Optional extra control | Add MAC filtering for library-owned laptops |

Why each change helps:

- **WPA3 instead of WPA and WPS** removes protocols with documented weaknesses, so frames
  intercepted from outside stay unreadable (this answers weakness 7 from topic 3.1).
- **EAP sign-in** means each person is checked by the authentication server, so a leaked
  shared password no longer lets strangers join (weakness 5).
- **Beacons off and a weaker, aimed signal** make the network harder to find and harder
  to reach from the bus stop (weakness 4).
- **MAC filtering** stops unlisted devices joining, adding a device check to the person
  check.

The policy is the managerial control; Mira's changes are technical settings that put it
into effect. Notice that the patron network stays advertised, because members of the
public need to find it; the policy deliberately covers beacons on the staff network only.

### Common confusions in 3.2 [coverage: LO-3.2.A, LO-3.2.B, EK-3.2.A.1, EK-3.2.A.2, EK-3.2.A.3, EK-3.2.B.3, EK-3.2.B.4]

- **Policy versus setting.** A policy is a written requirement (managerial). A setting
  on a device is how the requirement is met (technical). "All wireless traffic must use
  AES" is policy; choosing WPA3 on the access point is a setting.
- **Router policy versus switch policy.** Both may forbid local accounts. Disabling
  Telnet and requiring a firewall are the course's router examples; port security and
  MAC filtering are the switch examples.
- **WPA versus WPA3.** They differ by one digit but sit at opposite ends: the original
  WPA is insecure, WPA3 is the strongest.
- **MAC filtering versus MAC flooding versus MAC spoofing.** MAC filtering is a defence
  that admits only listed devices. MAC flooding is an attack on a switch. MAC spoofing is
  an attack that fakes a MAC address, which is also why MAC filtering works best
  together with user login rather than on its own.
- **Split tunneling versus dual tunneling.** These are not opposites; they are two names
  for the same thing, which a VPN policy may forbid.
- **Hiding a network versus encrypting it.** Turning off beacons makes the network harder
  to find; encryption makes its traffic unreadable. One does not replace the other.

### Check yourself: 3.2 [coverage: LO-3.2.A, LO-3.2.B]

1. A policy says "routers must not store any user accounts of their own." What must
   happen instead when an administrator logs in to a router?
2. A community center's access point offers a choice of WEP, WPA, WPS pairing and WPA3.
   Which should be chosen, and why are the other three rejected?
3. The fitness center next door can connect to a clinic's staff Wi-Fi. Name two wireless
   settings that address this.
4. Which kind of policy is most likely to say which job roles may connect from home and
   whether MFA is required?
5. A switch policy requires MAC filtering. Give one reason it should not be the only
   control on who may join.
6. True or false: split tunneling and dual tunneling are the two options a VPN policy
   chooses between.

### Answers: 3.2 [coverage: LO-3.2.A, LO-3.2.B]

1. The login is checked by an approved authentication server rather than by an account
   stored on the router.
2. WPA3, because it is the strongest; the course treats WEP, the original WPA and WPS as
   insecure because they have documented weaknesses.
3. Lower the signal strength and adjust the broadcast direction so coverage stays inside
   the clinic. (Turning off beacon frames also makes the network harder to find.)
4. A VPN policy.
5. MAC addresses can be faked (MAC spoofing), so it should be combined with user
   authentication.
6. False. They are two names for the same practice, which a VPN policy may forbid.

### Key terms: 3.2 [coverage: LO-3.2.A, LO-3.2.B]

- **router security policy**: the written minimum configuration standard for routers.
- **local user account**: a login stored on the device itself instead of on a central
  server.
- **authentication server**: an approved central server that checks logins.
- **Telnet**: an old remote-login service; the course's example of an unneeded service to
  switch off.
- **firewall**: software or a device that controls which traffic may cross a boundary; a
  router policy may require one.
- **switch security policy**: the written baseline every switch must meet.
- **port security**: a switch setting that caps how many addresses a switch port may be
  assigned.
- **MAC filtering**: allowing only devices whose MAC addresses are on an approved list.
- **VPN policy**: the minimum security requirements for reaching the internal network
  over a virtual private network.
- **authentication requirement**: the part of a policy that says how users must prove who
  they are.
- **public/private key**: a matched pair of keys, one shared and one kept secret, that can
  prove identity.
- **multifactor authentication (MFA)**: login that requires two or more different kinds
  of proof.
- **split tunneling** / **dual tunneling**: two names for one VPN practice that a VPN
  policy may forbid; recognize it, no internals needed.
- **wireless security policy**: the written rules for an organization's wireless
  networks.
- **extensible authentication protocol (EAP)**: a named method for wireless users to
  authenticate through an authentication server; recognize it, no internals needed.
- **AES**: the encryption algorithm a wireless policy may require for all wireless
  traffic.
- **key length**: the size of an encryption key; a policy may set a minimum.
- **beacon frame**: a wireless announcement advertising a network; a policy may require
  it switched off.
- **wireless access point (WAP)** / **WAP**: the device that provides a wireless network.
- **signal strength**: how powerful a WAP's transmission is, which sets how far it
  reaches.
- **broadcast direction**: which way a WAP's signal is aimed.
- **WEP**: an early wireless encryption protocol; insecure.
- **WPS**: a wireless setup option the course lists as insecure.
- **WPA**: the original Wi-Fi protected access protocol; insecure.
- **WPA3**: the strongest wireless encryption protocol the course lists.
- **wireless encryption protocol**: a method for encrypting wireless traffic.
- **authentication**: proving identity before being allowed on the network.

## 3.3 Protecting Networks: Segmentation [coverage: LO-3.3.A, LO-3.3.B]

Topic 3.3 asks two things: recognize three ways a network can be divided, and explain why
dividing it makes it safer.

### What a segment is [coverage: LO-3.3.B, EK-3.3.B.1]

A **segment**, also called a **subnet**, is a small, isolated part of a larger network.
**Network segmentation** is the act of dividing the whole network into such segments.
Think of a building divided into rooms with locked doors between them, instead of one
open hall.

### Three ways to divide a network [coverage: LO-3.3.A, EK-3.3.A.1, EK-3.3.A.2, EK-3.3.A.3]

**1. A screened subnet, also called a DMZ.** The **screened subnet**, or
**demilitarized zone (DMZ)**, is a segment built with **firewall zones** and rules that
sits between public networks, such as the internet, and the private **internal
network**. It normally holds the organization's **public-facing resources** (a public
website, for instance) so that they are kept apart from internal systems. It generally
has *weaker* protection than the internal network, because the public must be able to
reach what is inside it.

**2. Subnetting.** **Subnetting** divides the organization's **IP addressing** into
distinct subnets. If one device is compromised, the breach is contained to its subnet and
fewer devices are exposed. At Pinecross, staff computers use addresses that begin
`10.42.1.`, the screened subnet uses `10.42.5.`, patron Wi-Fi uses `10.42.8.` and the
reading-room computers use `10.42.9.`.

**3. VLANs.** A **VLAN** (virtual LAN) is built on **switches** and separates devices
*logically* even though they are physically plugged into the same central switches. The
course only names VLANs, so recognizing that a VLAN is a switch-based logical division is
enough.

![Pinecross segments: the edge firewall connects the internet, the screened subnet and the core router; the staff LAN, patron Wi-Fi and reading room each sit behind their own firewall.](../assets/unit-3-segments.svg)

> **Framework rule.** Screened subnet and DMZ are two names for one thing, and the
> course ranks it *below* the internal network in protection. In the figure above, the
> edge firewall has three connections (internet, screened subnet, rest of the library),
> so every path to the catalog server crosses its rules for that zone. That is our
> drawing. Another common layout places the screened subnet between two firewalls, an
> outer one and a stricter inner one. The course's statements require only that the
> zone sits between the public network and the internal network and is less protected
> than the internal network.

### Why segmentation makes a network safer [coverage: LO-3.3.B, EK-3.3.B.2, EK-3.3.B.3, EK-3.3.B.4]

1. **Isolation.** Traffic stays inside its own subnet, so an attack on one subnet does not
   spread to devices in the others.
2. **Different rules for different zones.** Each segment can have its own **security
   policy** and controls, which creates **higher security zones** and **lower security
   zones**. The staff segment, which holds patron records, can be strict; the patron
   Wi-Fi can be looser.
3. **Smaller blast radius.** Because each breach is contained, fewer devices are exposed
   when one is compromised (this is the subnetting benefit above).
4. **Port security stops MAC flooding.** On a switch, port security caps how many
   addresses one **switch port** may be assigned. A flood of fake MAC addresses through
   one port hits that cap and is stopped, so the switch never falls back to broadcast
   mode.

> **Framework rule.** The course says port security caps how many addresses a port "may be
> assigned." The more usual description is that it limits how many MAC addresses the
> switch will learn on a port. They mean the same thing here.

### Worked example: one infected laptop, two network designs [coverage: LO-3.3.B, EK-3.3.B.2, EK-3.3.B.3, EK-3.3.A.2, EK-3.1.B.2]

A patron's laptop on the library Wi-Fi is infected and starts probing every address it
can reach. Compare what happens in a flat network (one big segment) with the segmented
Pinecross design.

| Device the laptop tries to reach | Flat network | Segmented Pinecross |
|---|---|---|
| Other patron laptops on Wi-Fi (`10.42.8.`) | Reachable | Reachable: same segment |
| Reading-room computers (`10.42.9.`) | Reachable | Blocked by the Wi-Fi segment's firewall |
| Catalog web server in the screened subnet (`10.42.5.10`) | Reachable on every port | Only the public web port, same as any internet visitor |
| `desk-01` and staff file storage (`10.42.1.`) | Reachable | Blocked; the staff firewall admits nothing from patron Wi-Fi |

In the flat design, the infected laptop is one step of lateral movement away from patron
records. In the segmented design, the damage is contained to the patron Wi-Fi segment,
the strict rules of the staff zone keep it out, and the public catalog is exposed only in
the way it is already exposed to the world. Segmentation did not stop the laptop being
infected; it limited what the infection could reach.

### Common confusions in 3.3 [coverage: LO-3.3.A, LO-3.3.B, EK-3.3.A.1, EK-3.3.A.3, EK-3.3.B.4]

- **DMZ is not the safest zone.** "Demilitarized zone" can sound protected, but it is
  *less* protected than the internal network because the public reaches into it.
- **Screened subnet versus DMZ.** Not two different designs; two names for the same
  segment.
- **VLAN versus physical separation.** VLAN devices may share the very same switches; the
  separation is logical. Separate physical networks use separate equipment.
- **Containment versus prevention.** Segmentation limits how far an attack spreads; it
  does not stop the first device being compromised.
- **Port security versus MAC filtering.** Port security caps how many addresses a port
  accepts (stopping MAC floods); MAC filtering admits only listed devices. A switch
  policy may require both.

### Check yourself: 3.3 [coverage: LO-3.3.A, LO-3.3.B]

1. A museum wants its public ticketing website reachable from the internet but kept away
   from its collection database. Which segment should host the website?
2. Rank from most protected to least: the internal network, the DMZ.
3. Two departments share the same central switches but must not see each other's
   traffic. Which of the three division methods fits?
4. Give two reasons segmentation improves security.
5. How does port security stop a MAC flooding attack?

### Answers: 3.3 [coverage: LO-3.3.A, LO-3.3.B]

1. The screened subnet (DMZ), which holds public-facing resources apart from internal
   systems.
2. The internal network is more protected; the DMZ is less protected.
3. A VLAN, which separates devices logically even though they use the same switches.
4. Any two of: traffic is isolated within each subnet so an attack in one does not reach
   the others; each segment can have its own policies, giving higher and lower security
   zones; a breach exposes fewer devices; port security on switch ports blocks MAC
   flooding.
5. It caps how many addresses one switch port may be assigned, so the flood of fake MAC
   addresses from that port is cut off.

### Key terms: 3.3 [coverage: LO-3.3.A, LO-3.3.B]

- **screened subnet** / **demilitarized zone (DMZ)**: a segment between public networks
  and the internal network that hosts public-facing resources and is less protected than
  the internal network.
- **firewall zone**: an area of the network whose traffic is governed by a set of firewall
  rules.
- **public-facing resource**: a service meant to be reached by the public, such as a
  website.
- **internal network**: the private part of an organization's network.
- **subnetting**: dividing IP addressing into separate subnets.
- **subnet**: a small isolated portion of a larger network; same as a segment.
- **IP addressing**: the plan of which addresses are used where on a network.
- **breach containment**: keeping a compromise from spreading beyond where it started.
- **VLAN**: a virtual LAN; a switch-based logical division of devices that share physical
  switches.
- **switch**: the device that connects wired devices and on which VLANs are built.
- **network segmentation**: dividing a network into segments.
- **segment**: a small isolated portion of a larger network.
- **isolation**: keeping traffic inside its own segment.
- **network traffic**: the data moving across a network.
- **security policy**: the rules and controls applied to a segment.
- **higher security zone**: a segment given stricter policies and controls.
- **lower security zone**: a segment given looser policies and controls.
- **port security**: a switch setting that caps how many addresses a port may be
  assigned.
- **switch port**: a single port on a switch.
- **MAC flooding**: an attack that floods a switch with fake MAC addresses; blocked by
  port security.

## 3.4 Protecting Networks: Firewalls [coverage: LO-3.4.A, LO-3.4.B, LO-3.4.C, LO-3.4.D]

Topic 3.4 is the most hands-on topic in the unit. You need to tell firewall types apart,
read an ordered rule list and predict what it does, decide where firewalls go, and write
and order rules yourself.

### What a firewall does, and its three types [coverage: LO-3.4.A, EK-3.4.A.1, EK-3.4.A.2, EK-3.4.A.3, EK-3.4.A.4]

A **firewall** is software that decides what traffic may cross a network boundary, in
either direction. Each decision is to **allow** the traffic or **deny** it. The software
can run on a device of its own or be built into another network device, such as a
**router**.

The course describes three types, each building on the one before.

| Type | What it looks at | Example of a decision it can make |
|---|---|---|
| **Stateless firewall** | Only the **packet header** of each packet on its own: **IP address**, **port**, **protocol** | "Deny any packet to port 23." |
| **Stateful firewall** (also called **dynamic packet filtering**) | Everything a stateless firewall checks, plus the **connection state**: which conversations are already under way | "Let a reply in only if it belongs to a conversation that a staff computer started." |
| **Next-generation firewall (NGFW)** | Everything above, plus **application filtering**, **deep packet inspection** and **intrusion prevention** | "Block file-sharing applications whatever port they use." |

A stateless firewall judges each packet as if it had never seen any other. A stateful
firewall remembers conversations, so its rules can depend on context and give tighter
control. An NGFW adds the ability to tell which application is producing the traffic
and to stop recognized attacks.

> **Recognition only.** Deep packet inspection is named as an NGFW feature and not
> explained further, so recognizing it as one of the NGFW's added abilities is enough.

### How a rule list decides [coverage: LO-3.4.B, EK-3.4.B.1, EK-3.4.B.2, EK-3.4.B.3]

A firewall's decisions come from an **access control list (ACL)**: the ordered list of
**rules** that network administrators write. Each rule has three parts.

- **Action**: **permit** (allow) or deny.
- **Direction**: **inbound** (coming into the segment the firewall protects) or
  **outbound** (leaving it).
- **Criterion**: what the traffic must match, such as an IP address, a **logical port**,
  a **service** or an **application**.

The most important rule of all: **the first match wins.** The firewall reads the list
from the top. At the first rule whose direction and criterion fit the traffic, it applies
that rule's action and stops reading. Rules further down are never consulted for that
traffic, even if one of them would fit better.

> **Framework rule.** "ACL" here means a firewall's rule list. Unit 5 discusses access
> control *models*, which are a different idea.

### Rule notation [coverage: LO-3.4.D, EK-3.4.D.1, EK-3.4.D.2]

The course writes each rule as one line in this order: the action, the direction, the
protocol, the port, and then the source. **ALL** stands for "any," and a slash suffix on
an address marks a block of consecutive addresses. Here are three rules in that
notation, all invented for Pinecross:

```text
ALLOW inbound TCP port 443 from ALL;
DENY inbound TCP port 3389 from 10.42.8.0/24;
DENY outbound TCP port 23 from ALL;
```

How to read them:

- **TCP** is the protocol most web and remote-login traffic uses.
- The **port** in a rule is matched against the traffic's **destination** port: the
  service it is trying to reach. Port 443 is secure web traffic; port 22 is **SSH**
  (secure remote login); port 80 is plain web traffic; port 23 is Telnet; port 3389 is
  remote desktop.
- **from ALL** means from any **source** address.
- **10.42.8.0/24** is a **source address range**. A **/24** block covers the 256 addresses
  that share the first three numbers, here `10.42.8.0` up to `10.42.8.255`. That is the
  whole Pinecross patron Wi-Fi segment.

So the second rule reads: "Deny traffic coming in over TCP to port 3389 when it comes from
any address that begins `10.42.8.`"

> **Framework rule.** The course's notation is loose: capitals vary, rules end in a
> semicolon, ALL can stand for any source or any port, and examples are sometimes
> numbered. Read it as one flexible notation, not a strict grammar. In this guide we
> number rules in a separate column so the rule text itself stays in the course's
> order.

### Worked trace: following packets to the first matching rule [coverage: LO-3.4.B, LO-3.4.D, EK-3.4.B.2, EK-3.4.B.3, EK-3.4.D.2]

This is the ACL the Pinecross edge firewall applies to traffic entering the screened
subnet, which holds the catalog web server `catalog.pinecross.test` at `10.42.5.10`.
Traffic from the internet and traffic from the staff LAN both pass through it.

| # | Rule |
|---|---|
| 1 | `ALLOW inbound TCP port 443 from ALL;` |
| 2 | `ALLOW inbound TCP port 22 from 10.42.1.0/24;` |
| 3 | `DENY inbound TCP port 22 from ALL;` |
| 4 | `DENY inbound TCP ALL from ALL;` |

**Packet A.** A patron at home, at `203.0.113.140`, opens the library catalog. Her browser
sends an inbound TCP packet to `10.42.5.10`, destination port 443. This is ordinary,
harmless traffic.

| Rule | Direction fits? | Protocol and port fit? | Source fits? | Result |
|---|---|---|---|---|
| 1 | Inbound: yes | TCP 443: yes | ALL: yes | **Match. ALLOW. Stop reading.** |
| 2 | (not read) | | | |
| 3 | (not read) | | | |
| 4 | (not read) | | | |

Packet A is allowed by rule 1. Rules 2 to 4 are never consulted, even though rule 4 would
also match.

**Packet B.** Mira at `desk-01`, `10.42.1.21`, connects to the server's SSH port, 22, to
update it.

| Rule | Check | Result |
|---|---|---|
| 1 | Port 22 is not 443 | No match, read on |
| 2 | Inbound, TCP 22, and `10.42.1.21` is inside `10.42.1.0/24` | **Match. ALLOW.** |

**Packet C.** The same SSH request arrives from `203.0.113.140`.

| Rule | Check | Result |
|---|---|---|
| 1 | Port 22 is not 443 | No match |
| 2 | `203.0.113.140` is not inside `10.42.1.0/24` | No match |
| 3 | Inbound, TCP 22, from ALL | **Match. DENY.** |

**Packet D.** Something from the internet tries TCP port 8080. Rules 1 to 3 do not match
(wrong port), and rule 4 matches every inbound TCP packet: **DENY**. A last rule like
rule 4, **deny all**, catches whatever the earlier rules did not explicitly allow.

### Rule order and precedence [coverage: LO-3.4.D, EK-3.4.D.3, EK-3.4.B.2]

Because rules apply in order, moving a rule can change what happens to the same traffic.
Order must reflect which **filtering priority** should win, which is what **precedence**
means here. The classic mistake is putting a broad rule above a specific one that
overlaps it.

Suppose someone tidies the list above and moves rule 3 above rule 2:

| # | Rule |
|---|---|
| 1 | `ALLOW inbound TCP port 443 from ALL;` |
| 2 | `DENY inbound TCP port 22 from ALL;` |
| 3 | `ALLOW inbound TCP port 22 from 10.42.1.0/24;` |
| 4 | `DENY inbound TCP ALL from ALL;` |

Trace packet B again. Rule 1: no. Rule 2: inbound, TCP 22, from ALL, which includes
`10.42.1.21`, so **match, DENY.** Mira is locked out, and rule 3 can never take effect
for anyone, because every packet it could match has already been denied by rule 2. A
specific rule placed after a broader one that overlaps it is dead.

The worst version is a deny-all at the top. If `DENY inbound TCP ALL from ALL;` were rule
1, every inbound TCP packet, including every patron's catalog request, would be denied,
and nothing below it would matter.

**Rule of thumb for ordering:** specific exceptions first, broader rules after them, and
a deny-all last.

### Writing rules from requirements [coverage: LO-3.4.D, EK-3.4.D.1, EK-3.4.D.2, EK-3.4.D.3]

**Firewall requirements** say which traffic, between which parties, is to be allowed or
blocked. A rule can match on address, port, service, protocol or application, at the
source or the **destination** end. To turn a requirement into rules:

1. Find the direction (into or out of the segment).
2. Find the protocol and destination port of the service.
3. Find the source: one address, a range, or ALL.
4. Choose permit or deny.
5. Place the rule so that nothing broader above it captures the traffic first.

**Requirement:** "The reading-room computers (`10.42.9.0/24`) may use the staff printer
service on TCP port 9100 in the staff segment. No other segment may reach the printer
port. Everything else coming into the staff segment is blocked."

On the staff segment's firewall:

| # | Rule |
|---|---|
| 1 | `ALLOW inbound TCP port 9100 from 10.42.9.0/24;` |
| 2 | `DENY inbound TCP port 9100 from ALL;` |
| 3 | `DENY inbound TCP ALL from ALL;` |

Check: a reading-room computer at `10.42.9.15` printing matches rule 1 and is allowed. A
patron laptop at `10.42.8.40` trying port 9100 skips rule 1 (wrong source) and is denied
by rule 2. Rule 2 is strictly redundant with rule 3, but writing it makes the requirement
visible to the next person who edits the list.

### Where firewalls go [coverage: LO-3.4.C, EK-3.4.C.1, EK-3.4.C.2, EK-3.4.C.3]

Three placement principles:

1. **Every segment gets its own firewall** controlling what enters and leaves it.
2. **Each segment's firewall is set to that segment's needs.** The data and services
   inside decide how strict it must be, so each firewall is configured independently.
   Pinecross's staff firewall is strict; the patron Wi-Fi firewall is looser but still
   blocks the reading room and staff LAN.
3. **A firewall at every point where traffic enters (ingress) or leaves (egress) the
   internal network to or from the public internet.** If Pinecross added a second
   internet connection as a backup, it would need a firewall too, or it would become a
   way around the first.

Look back at the segments figure in topic 3.3: the edge firewall stands at the only
internet connection and also carries the screened subnet's rules, and each of the other
segments has its own firewall.

### Common confusions in 3.4 [coverage: LO-3.4.A, LO-3.4.B, LO-3.4.D, EK-3.4.A.2, EK-3.4.A.3, EK-3.4.B.2, EK-3.4.D.2, EK-3.4.D.3]

- **First match versus best match.** The firewall does not look for the most specific or
  most suitable rule; it stops at the first rule that fits.
- **Stateless versus stateful.** Stateless judges each packet's header alone; stateful
  also knows which conversations are under way. "Dynamic packet filtering" is another
  name for stateful, not a fourth type.
- **NGFW versus stateful.** An NGFW still does stateless and stateful filtering; it adds
  application awareness, deep packet inspection and intrusion prevention.
- **Source versus port.** In `ALLOW inbound TCP port 22 from 10.42.1.0/24;` the address
  range is where the traffic comes *from*; port 22 is the service it is going *to*.
- **ALL as source versus ALL as port.** "from ALL" means any sender; "TCP ALL" means any
  port. Read which position the word is in.
- **Inbound versus outbound.** Direction is judged from the segment the firewall guards.
  Traffic from the staff LAN into the screened subnet is outbound for the staff firewall
  and inbound for the screened subnet's rules on the edge firewall.

### Check yourself: 3.4 [coverage: LO-3.4.A, LO-3.4.B, LO-3.4.C, LO-3.4.D]

1. A firewall blocks a reply that arrived without any matching request ever being sent
   from inside. Which firewall type is needed to make that decision, and why can the
   other basic type not make it?
2. Using this ACL, decide what happens to an inbound TCP packet to port 22 from
   `10.42.9.15`, and name the rule that decides it.

   | # | Rule |
   |---|---|
   | 1 | `DENY inbound TCP port 22 from 10.42.9.0/24;` |
   | 2 | `ALLOW inbound TCP port 22 from ALL;` |
   | 3 | `DENY inbound TCP ALL from ALL;` |

3. In the ACL from question 2, swap rules 1 and 2. Now what happens to the same packet?
4. Write one rule, in the course notation, that blocks all outbound Telnet (TCP port 23)
   from any source.
5. A town hall has a public website segment, an internal staff segment and one internet
   connection. Where should firewalls be placed?
6. How many addresses does `10.42.9.0/24` cover, and what are the first and last?

### Answers: 3.4 [coverage: LO-3.4.A, LO-3.4.B, LO-3.4.C, LO-3.4.D]

1. A stateful firewall (an NGFW can too, because it includes stateful filtering), since
   it tracks connection state. A stateless firewall sees only each packet's header and
   has no memory of earlier requests.
2. Denied, by rule 1: it is the first rule that fits, since the source is inside
   `10.42.9.0/24`.
3. Allowed, by the new rule 1 (`ALLOW inbound TCP port 22 from ALL;`), which now fits
   first. The deny for `10.42.9.0/24` can never apply.
4. `DENY outbound TCP port 23 from ALL;`
5. One at the internet connection (where traffic enters and leaves the internal network),
   and one for each segment, with the website segment's and the staff segment's firewalls
   each configured to their own needs.
6. 256 addresses, from `10.42.9.0` to `10.42.9.255`.

### Key terms: 3.4 [coverage: LO-3.4.A, LO-3.4.B, LO-3.4.C, LO-3.4.D]

- **firewall**: software, on its own device or inside another, that decides which traffic
  may cross a boundary.
- **allow** / **permit**: the action that lets matching traffic through.
- **deny**: the action that blocks matching traffic.
- **router**: a device that moves traffic between networks; it can host firewall
  software.
- **stateless firewall**: a firewall that decides on each packet's header alone.
- **packet header**: the addressing part of a packet: addresses, ports and protocol.
- **IP address**: the logical address of a device, used as a rule criterion.
- **port**: a number identifying the service traffic is going to.
- **protocol**: the set of rules a type of traffic follows, such as TCP.
- **stateful firewall** / **dynamic packet filtering**: a firewall that also tracks
  connection state.
- **connection state**: whether traffic belongs to a conversation already under way.
- **next-generation firewall (NGFW)**: a firewall that adds application filtering, deep
  packet inspection and intrusion prevention to stateless and stateful filtering.
- **intrusion prevention**: stopping recognized attacks as they happen.
- **deep packet inspection**: an NGFW ability to look into traffic contents; recognize
  it, no internals needed.
- **application filtering**: allowing or blocking traffic by which application produces
  it.
- **access control list (ACL)** / **ACL**: the ordered list of rules a firewall applies.
- **rule**: one line of an ACL: action, direction and criterion.
- **inbound**: traffic entering the segment a firewall guards.
- **outbound**: traffic leaving it.
- **rule order**: the sequence of rules in an ACL, which decides the outcome.
- **first match**: the principle that the first fitting rule decides and later rules are
  ignored.
- **direction**: whether a rule applies to inbound or outbound traffic.
- **criterion**: what traffic must match for a rule to apply.
- **logical port**: a port number identifying a service, as opposed to a physical socket.
- **service**: a network function offered on a port, such as web or remote login.
- **application**: the program producing traffic; an NGFW can filter by it.
- **action**: what a rule does with matching traffic: permit or deny.
- **segment**: a part of a network that gets its own firewall.
- **firewall placement**: deciding where firewalls go: each segment and every internet
  entry and exit point.
- **security needs**: how much protection a segment requires, set by its data and
  services.
- **independent configuration**: setting each segment's firewall on its own terms.
- **ingress**: traffic entering the internal network.
- **egress**: traffic leaving the internal network.
- **public internet**: the network outside the organization.
- **internal network**: the organization's private network.
- **firewall requirements**: plain statements of what traffic, between whom, to allow or
  block.
- **source**: where traffic comes from.
- **destination**: where traffic is going.
- **rule notation**: the course's one-line rule format: action, direction, protocol,
  port, source.
- **ALL**: in a rule, any source (or, in the port position, any port).
- **/24**: a suffix marking the block of 256 addresses sharing the first three numbers.
- **source address range**: a block of sender addresses written with a slash suffix.
- **TCP**: the protocol used by most web and remote-login traffic.
- **port 22**: the standard port for SSH.
- **port 80**: the standard port for plain web traffic.
- **SSH**: secure remote login to a computer.
- **precedence**: which rule wins when several could apply; here, the earlier one.
- **filtering priority**: which filtering goal should win, which the order must reflect.
- **deny all**: a final rule that blocks everything not allowed above it.

## 3.5 Detecting Network Attacks [coverage: LO-3.5.A, LO-3.5.B, LO-3.5.C, LO-3.5.D, LO-3.5.E]

Topic 3.5 is the largest in the unit. Prevention sometimes fails, so defenders also need
to notice attacks. You will learn the automated tools that watch a network, how AI helps
sort huge amounts of data, how to choose a detection method and what that choice costs,
and how to read the evidence each named network attack leaves.

### Automated detection tools [coverage: LO-3.5.A, EK-3.5.A.1, EK-3.5.A.2, EK-3.5.A.3, EK-3.5.A.4]

**Where the data comes from.** **Automated detection tools** mostly analyze **log
files**: records written by network equipment and devices such as **firewalls**,
**servers**, **switches**, **routers** and end-user computers.

**Network intrusion detection system (NIDS).** A NIDS analyzes network data
automatically. When it concludes that malicious activity is under way, it raises an
**alert**. That is all it does: it does not act against the attack.

**Network intrusion prevention system (NIPS).** A NIPS performs the same analysis but can
also act to stop or reduce an attack. It can **close a port**, **block an IP address**,
**block a MAC address** or **reject a protocol**.

**Security information and event management (SIEM).** A SIEM pulls together records from
device logs, application logs, firewalls and NIDS or NIPS output, and searches across all
of them for combinations of events that could signal an intrusion. When it finds one it
raises an alert. The SIEM does not decide the outcome: a **security analyst** looks into
the alert, decides whether a real threat is behind it, and, following the organization's
**standard operating procedures**, either closes the case or **escalates** it.

| Tool | Analyzes | Raises alerts | Acts against the attack | Who decides it is real |
|---|---|---|---|---|
| NIDS | Network data | Yes | No | People reviewing the alert |
| NIPS | Network data | Yes | Yes: close ports, block addresses, reject protocols | The NIPS acts on its own conclusion |
| SIEM | Many sources combined | Yes | No | A security analyst, following procedures |

> **Framework rule.** Unit 2 files an intrusion prevention system as a *corrective*
> control and IDS and SIEM as *detective* controls. Many other sources call IPS
> preventive, because of its name. For this course, IPS is corrective.

### How AI helps detection [coverage: LO-3.5.B, EK-3.5.B.1, EK-3.5.B.2, EK-3.5.B.3, EK-3.5.B.4]

**Why AI is needed.** A mid-sized organization's network can write tens of millions of
**log** entries a day. They come from user computers logging each action and from
**network sensors** such as firewalls, IDS and IPS logging traffic at different points.
That **volume of data** is far beyond what even a large team of people could read; each
entry is a **data point** someone would have to look at.

**What the AI does.** Threat-detection teams build **AI algorithms** that review huge
amounts of data and label each pattern as **malicious** or **normal**. This labelling is
a **classification** task.

**What it outputs.** Because the models work with probabilities, an **AI model** gives a
**likelihood percentage**: how likely something is to be malicious, not a yes or no.

**Thresholds.** Each organization chooses an **alert threshold**: the percentage above
which an alert fires. A high threshold lets real attacks slip past unnoticed
(**undetected attacks**). A low threshold floods the team with **false alerts**.

![A number line from 0 to 100 percent with five scored events. A threshold at 90 percent misses two real attacks; a threshold at 30 percent alerts on two harmless events as well as all real attacks.](../assets/unit-3-alert-threshold.svg)

### Worked example: choosing an alert threshold [coverage: LO-3.5.B, EK-3.5.B.3, EK-3.5.B.4]

Pinecross tries an AI tool on one morning's logs. Afterwards Mira finds out which events
were genuine attacks.

| Event | AI likelihood of malicious | Really an attack? |
|---|---|---|
| Burst of ARP replies for `10.42.1.21` | 96% | Yes |
| Login to `mvale` from a reading-room computer | 81% | Yes (a patron guessed the password) |
| Sudden rise in ICMP requests on the patron Wi-Fi | 63% | Yes |
| Staff laptop uploading a large file at 7:55 | 38% | No (nightly catalog backup ran late) |
| New device joining patron Wi-Fi | 34% | No |

| Threshold | Alerts raised | Attacks missed | False alerts |
|---|---|---|---|
| 90% | 1 | 2 | 0 |
| 60% | 3 | 0 | 0 |
| 30% | 5 | 0 | 2 |

At 90% the tool is quiet but misses two real attacks. At 30% it catches everything but
two of its five alerts are false. On this sample 60% is the best fit; on a real network
Mira would keep checking, because the right threshold depends on the organization's
traffic and how many alerts its staff can handle.

### Choosing a detection method [coverage: LO-3.5.C, EK-3.5.C.1, EK-3.5.C.2, EK-3.5.C.3, EK-3.5.C.4]

The course describes three methods.

- **Signature-based detection** compares what it sees with a **signature database**: a
  stored collection of signatures, each a known **indicator of compromise (IoC)**. It is
  faster than anomaly-based detection, so it suits networks with high **traffic
  volume**. Its database must be kept up to date with the newest attacks, and it cannot
  flag an attack that has no signature yet.
- **Anomaly-based detection** compares what it sees with a **baseline**: a record of
  normal activity. The baseline must be recorded while the systems are known to be an
  **uncompromised system**, so the expected kinds and amounts of data are right. When
  readings fall outside a chosen **tolerance range**, it alerts or acts. It depends on
  steady patterns, so it works best where **traffic consistency** is high.
- **Hybrid detection** combines both. It is the likely choice where a network's
  **sensitivity** or **criticality** is high, meaning its data or services matter more.
  Its downsides are cost (more than either method alone) and more alerts (**alert
  volume**, our working label).

When a **novel attack** (one never seen before) is likely, signature-based detection
falls short, since there is no signature to match. If hybrid **cost** is too high,
anomaly-based detection is the better choice.

| Situation | Method that fits |
|---|---|
| Very high traffic volume | Signature-based |
| Consistent, predictable traffic | Anomaly-based |
| Highly sensitive or critical data or services | Hybrid |
| Novel attacks likely, hybrid unaffordable | Anomaly-based |

### Evaluating the consequences of a method [coverage: LO-3.5.D, EK-3.5.D.1, EK-3.5.D.2, EK-3.5.D.3, EK-3.5.D.4]

Every choice brings trade-offs. The course compares the methods on four measures.

| Measure | Signature-based | Anomaly-based | Hybrid |
|---|---|---|---|
| **Detection speed** (and so **response time**) | Fastest, most noticeably on high-volume networks | Slower | Not ranked by the course |
| **Cost** (upfront and running) | Cheapest | More: needs costlier **hardware** | Most: runs both |
| **False positives** (alarms with no attack) | Almost none | Noticeably more | Noticeably more |
| **False negatives** (attacks missed) | Easiest to evade | Harder to evade | Harder to evade |

- **Speed** matters because a response can only start once the attack is detected.
- **Cost** must fit the **budget**, counting both buying and running the system.
- **False positives** each cost **investigation time**. A steady stream of them causes
  **alert fatigue**: responders become desensitized and start dismissing new alerts as
  probably false without checking.
- **False negatives** come from **evasion**: an adversary gets past (**bypasses**) the
  detection. Each miss can let the adversary cause loss, harm, disruption or destruction
  of data and systems.

> **Framework rule.** The course says signature-based detection almost never raises a
> false alarm. In practice signature rules can misfire too; for this course, signature
> has the fewest false positives. The course also groups anomaly-based and hybrid
> together as harder to evade, with no ranking between them.

### Worked example: justifying a detection choice by its trade-offs [coverage: LO-3.5.C, LO-3.5.D, EK-3.5.C.1, EK-3.5.C.2, EK-3.5.C.3, EK-3.5.C.4, EK-3.5.D.1, EK-3.5.D.2, EK-3.5.D.3, EK-3.5.D.4]

Pinecross must pick detection for two segments, with a small budget.

**Segment 1: patron Wi-Fi.** Hundreds of visitors a day, traffic volume high and its
pattern different every hour. Nothing sensitive is stored there.

**Segment 2: staff LAN.** Twelve staff computers and the system holding patron records.
Traffic follows the same daily pattern. Patron records are sensitive, and Mira has read
that new attacks aimed at library record systems are appearing. A hybrid system for this
segment costs more than the board will approve.

| Factor | Patron Wi-Fi | Staff LAN |
|---|---|---|
| Traffic volume | High, so speed matters | Low |
| Traffic consistency | Poor: no stable baseline | High: a clean baseline is possible |
| Sensitivity | Low | High |
| Novel attacks likely | Not especially | Yes |
| Hybrid affordable | Not needed | No |
| **Choice** | **Signature-based** | **Anomaly-based** |

**Patron Wi-Fi: signature-based.** It is the fastest method on high-volume traffic and the
cheapest, and it almost never raises false alarms, so the small staff is not buried in
alerts from a noisy network. Anomaly-based detection would struggle because there is no
steady pattern to form a baseline. Accepted downside: it is the easiest method to evade
and misses attacks with no signature, so Mira must keep the signature database current.

**Staff LAN: anomaly-based.** The segment is sensitive, which on its own points to
hybrid, but hybrid is over budget. Novel attacks are likely, which rules out relying on
signatures alone. Its steady traffic suits a baseline, which Mira will record only after
confirming the computers are clean, so that an existing infection is not learned as
"normal." Accepted downsides: it costs more than signature-based (more capable hardware),
raises more false positives, so staff need a plan to avoid alert fatigue, and it is
slower than signature-based, which matters little on a low-volume network.

### Reading the evidence of network attacks [coverage: LO-3.5.E, EK-3.5.E.1, EK-3.5.E.2, EK-3.5.E.3, EK-3.5.E.4, EK-3.5.E.5, EK-3.5.E.6, EK-3.5.E.7]

Each named attack leaves its own trace. Some show up in logs and packet captures; two
wireless attacks are found by surveying the airwaves instead.

| Attack | Where to look | What gives it away |
|---|---|---|
| Evil twin | Network names (**SSIDs**) broadcast around the site | A name that resembles one of yours, or just looks wrong; check regularly, then use **signal triangulation** to find the rogue **access point** and switch it off |
| **Jamming** | Device connection status; a scan of the wireless frequencies | Every wireless device in one physical area fails to connect; the scan finds **electromagnetic (EM) noise** within the **wireless range** |
| ARP poisoning | Live traffic; the default gateway's ARP table | An **ARP message** advertising a MAC address already used elsewhere (a **duplicate MAC address**); tampered entries in the **ARP table** |
| MAC flooding | The switch's **MAC address table**; live traffic | A sudden surge of Ethernet frames whose MAC addresses vary wildly |
| DNS poisoning | The organization's DNS records | Website traffic drops suddenly for no clear reason (a **traffic drop**); otherwise hard to detect |
| Smurf attack | Traffic to the network's broadcast address | A sudden surge of **ICMP requests** sent to the broadcast address |

An **evil twin** is a rogue wireless access point set up to look like a legitimate one.

> **Framework rule.** The objective for this section speaks of analyzing log files, but
> the evil-twin and jamming checks are radio surveys, not log reading. Treat "detection
> techniques" as wider than logs.

**Network-based indicators of compromise.** Analyzing network traffic, often from
**packet capture** files, reveals IoCs in the source and destination addresses, the
ports and the protocols. The course's four typical kinds are:

1. contact with a **malicious IP address** (one already known to be hostile);
2. a **network scan** nobody approved;
3. a sudden **traffic spike** or drop;
4. an application using a port that does not match it (our working label:
   **port-application mismatch**).

### Log walkthrough 1: ARP poisoning at the gateway [coverage: LO-3.5.E, EK-3.5.E.3, EK-3.1.A.1]

Mira's NIDS alerts on unusual ARP traffic. She reads the gateway's ARP messages for the
staff segment (MAC addresses are invented).

```text
09:41:07  ARP reply  10.42.1.30 is-at 02:4c:00:00:01:1e
09:58:02  ARP reply  10.42.1.44 is-at 02:4c:00:00:01:2c
10:03:15  ARP reply  10.42.1.21 is-at 02:4c:00:00:01:2c
10:03:17  ARP reply  10.42.1.21 is-at 02:4c:00:00:01:2c
10:03:19  ARP reply  10.42.1.21 is-at 02:4c:00:00:01:2c
```

Then she compares the gateway's ARP table with a copy saved last week.

| IP address | Last week | Now |
|---|---|---|
| `10.42.1.21` (`desk-01`) | `02:4c:00:00:01:15` | `02:4c:00:00:01:2c` |
| `10.42.1.30` (printer) | `02:4c:00:00:01:1e` | `02:4c:00:00:01:1e` |
| `10.42.1.44` (unknown laptop) | (absent) | `02:4c:00:00:01:2c` |

Reading the evidence:

1. At 09:58 a new device, `10.42.1.44`, announces MAC `...:2c`. Nothing unusual yet.
2. From 10:03, ARP replies claim that `desk-01`'s address, `10.42.1.21`, is at
   `...:2c`, a MAC address already in use by `10.42.1.44`. That is a duplicate MAC
   address, and the replies repeat every two seconds.
3. The gateway's table now lists `...:2c` for both `10.42.1.21` and `10.42.1.44`. The
   entry for `desk-01` has been tampered with.

Conclusion: ARP poisoning against `desk-01`. Traffic meant for `desk-01` now goes to the
unknown laptop, an on-path position. Next steps under Pinecross procedure: find the
laptop's switch port, disconnect it, correct the gateway entry, and escalate.

### Log walkthrough 2: MAC flooding and a smurf attack [coverage: LO-3.5.E, EK-3.5.E.4, EK-3.5.E.6, EK-3.1.A.2, EK-3.1.A.4]

**The switch's MAC address table.** The staff-office switch normally holds about 30
entries. Mira's monitoring shows this.

| Time | Port | Addresses learned on that port | Total entries |
|---|---|---|---|
| 14:00 | 7 | 1 | 31 |
| 14:01 | 7 | 2,410 | 2,440 |
| 14:02 | 7 | 7,980 | 8,010 (table full) |

A sample of frames arriving on port 7 shows a different source MAC address on almost
every frame. A sudden surge of frames with wildly varying MAC addresses, all through one
port, is MAC flooding. With the table full, the switch is about to broadcast every frame,
which would let the device on port 7 eavesdrop on the whole office. Port security on port
7 would have capped the addresses that port could take.

**ICMP to the broadcast address.** On another day the patron Wi-Fi monitoring shows the
following, sampled over one second.

```text
11:20:04.001  ICMP request  src 10.42.5.10  dst 10.42.8.255
11:20:04.002  ICMP request  src 10.42.5.10  dst 10.42.8.255
11:20:04.002  ICMP request  src 10.42.5.10  dst 10.42.8.255
11:20:04.003  ICMP request  src 10.42.5.10  dst 10.42.8.255
(the same line repeats about 4,000 times in this second)
```

`10.42.8.255` is the broadcast address of the patron segment. The requests claim to come
from the catalog server, `10.42.5.10`, but the catalog server sends no such requests: its
address has been forged. Every patron device that receives them will reply to the catalog
server. A sudden surge of ICMP requests to the broadcast address is the sign of a smurf
attack, and the catalog server is the victim.

### Log walkthrough 3: network indicators of compromise [coverage: LO-3.5.E, EK-3.5.E.5, EK-3.5.E.7]

Mira reviews a connection summary from the staff segment, produced from a packet capture.
The address `203.0.113.200` is on the library's list of known malicious addresses.

```text
time      proto  source        destination       dport  application
08:12:40  TCP    10.42.1.21    10.42.5.10        443    web
08:15:03  TCP    10.42.1.30    203.0.113.200     443    web
08:15:09  TCP    10.42.1.30    203.0.113.200     443    web
08:31:00  TCP    10.42.1.52    10.42.1.21        21     none
08:31:00  TCP    10.42.1.52    10.42.1.21        22     none
08:31:01  TCP    10.42.1.52    10.42.1.21        23     none
08:31:01  TCP    10.42.1.52    10.42.1.21        25     none
08:31:01  TCP    10.42.1.52    10.42.1.30        21     none
08:44:27  TCP    10.42.1.21    203.0.113.150     53     remote-desktop
```

| Row(s) | Indicator | Why |
|---|---|---|
| 08:12:40 | None | `desk-01` visiting the library's own catalog on the web port is normal. |
| 08:15:03, 08:15:09 | Contact with a malicious IP address | The printer, which should never browse, is talking to a known malicious address. |
| 08:31:00 to 08:31:01 | Unapproved network scan | One device tries port after port across several hosts within a second. No scan was scheduled. |
| 08:44:27 | Port does not match application | Port 53 is normally used for DNS lookups, but the traffic is a remote-desktop session. |

The fourth kind, a sudden traffic spike or drop, does not show in nine rows; it shows in
totals over time. That same week, visits to `www.pinecross.test` fell by more than half
overnight, with no holiday or outage to explain it. Following the course's advice, Mira
checks the library's DNS records and finds that the record for `www.pinecross.test` no
longer points to `10.42.5.10` but to `203.0.113.210`, an address the library does not own.
Visitors are being sent to someone else's server: a sign of DNS poisoning.

### Common confusions in 3.5 [coverage: LO-3.5.A, LO-3.5.B, LO-3.5.C, LO-3.5.D, EK-3.5.A.2, EK-3.5.A.3, EK-3.5.A.4, EK-3.5.B.4, EK-3.5.C.2, EK-3.5.D.3, EK-3.5.D.4]

- **NIDS versus NIPS.** A NIDS only reports; a NIPS can also act (close ports, block
  addresses, reject protocols). If the tool did something to the traffic, it was a NIPS.
- **SIEM versus analyst.** The SIEM correlates and alerts; a person decides whether the
  alert is real and whether to close or escalate it.
- **False positive versus false negative.** A false positive is an alarm with no attack
  (wasted time, alert fatigue). A false negative is an attack with no alarm (real
  damage). Signature-based has the fewest false positives but the most false negatives.
- **High threshold versus low threshold.** High misses attacks; low floods the team. "A
  higher threshold is safer" is wrong; it is quieter, not safer.
- **Baseline from any time versus baseline from a clean system.** A baseline recorded
  while an attack is already running teaches the tool that the attack is normal. It must
  be recorded while systems are known to be uncompromised.
- **Faster versus more thorough.** Signature-based is faster and cheaper; that does not
  make it better at catching new attacks, which it cannot recognize.

### Check yourself: 3.5 [coverage: LO-3.5.A, LO-3.5.B, LO-3.5.C, LO-3.5.D, LO-3.5.E]

1. A tool notices a scan, raises an alert and then blocks the scanning device's IP
   address. Is it a NIDS or a NIPS? How do you know?
2. A hospital's AI tool scores events from 0 to 100% likely malicious. The team keeps
   missing real attacks that score around 70%. Should the threshold go up or down, and
   what new problem should they expect?
3. A regional news site carries enormous, bursty traffic and needs fast detection on a
   tight budget. Which method fits, and what is the main weakness they accept?
4. Why must an anomaly-based baseline be recorded when the systems are known to be clean?
5. Every laptop and tablet in a school's science wing loses Wi-Fi at once, while the rest
   of the building is fine. Which attack should be suspected, and what check confirms it?
6. A connection log shows a file-transfer program on a staff computer sending its traffic
   over port 80, the standard web port. Which kind of indicator of compromise is this?
7. Name the method with the fewest false positives and the method type(s) that are hardest
   to evade.

### Answers: 3.5 [coverage: LO-3.5.A, LO-3.5.B, LO-3.5.C, LO-3.5.D, LO-3.5.E]

1. A NIPS, because it acted against the activity (blocked an IP address); a NIDS only
   alerts.
2. Down, so that events around 70% trigger alerts. Expect more false alerts.
3. Signature-based, which is fastest and cheapest. They accept that it is the easiest to
   evade and cannot detect attacks with no known signature.
4. Otherwise any compromise already present is recorded as normal and will never stand
   out against the baseline.
5. Jamming. A scan of the wireless frequencies that finds electromagnetic noise confirms
   it.
6. An application using a port that does not match it.
7. Signature-based has the fewest false positives; anomaly-based and hybrid are harder to
   evade (the course does not rank those two against each other).

### Key terms: 3.5 [coverage: LO-3.5.A, LO-3.5.B, LO-3.5.C, LO-3.5.D, LO-3.5.E]

- **automated detection tool**: software that analyzes data, usually log files, for signs
  of attack.
- **log file**: a record of events written by a device or program.
- **switch**, **router**, **server**, **firewall**: network equipment and devices whose
  logs feed detection tools.
- **network intrusion detection system (NIDS)**: a tool that analyzes network data and
  alerts on malicious activity without acting against it.
- **alert**: a notice that possible malicious activity was found.
- **network intrusion prevention system (NIPS)**: a tool that analyzes network data and
  can act to stop or reduce an attack.
- **close port**: a NIPS action that shuts a port an attack is using.
- **block IP address**: a NIPS action that refuses traffic from a given IP address.
- **block MAC address**: a NIPS action that refuses traffic from a given MAC address.
- **reject protocol**: a NIPS action that refuses a given protocol.
- **security information and event management (SIEM)**: a tool that correlates many log
  sources and alerts on suspicious combinations of events.
- **security analyst**: the person who investigates an alert and decides whether it is a
  real threat.
- **standard operating procedure**: the organization's written steps for handling an
  alert.
- **escalate**: to pass a confirmed or serious case up for further response.
- **log**: one record, or the set of records, of what happened on a device or network.
- **network sensor**: a device such as a firewall, IDS or IPS that logs traffic at a
  point in the network.
- **data point**: one recorded fact, such as one log entry.
- **volume of data**: the amount of log data produced, too large for people alone.
- **AI algorithm**: a procedure built to review data and label patterns.
- **classification**: labelling each pattern as malicious or normal.
- **malicious**: intended to cause harm.
- **normal**: expected, harmless activity.
- **probabilistic**: working with probabilities rather than certainties.
- **likelihood percentage**: the model's estimate of how likely something is malicious.
- **AI model**: the trained system that produces the likelihood percentage.
- **alert threshold**: the percentage above which an alert fires.
- **false alert**: an alert raised when there is no attack.
- **undetected attack**: a real attack that raises no alert.
- **traffic volume**: how much traffic a network carries.
- **signature-based detection**: matching observed data against known signatures.
- **indicator of compromise (IoC)**: evidence that suggests a system or network has been
  attacked.
- **signature database**: the stored collection of known signatures, which must stay up
  to date.
- **traffic consistency**: how steady and predictable a network's traffic is.
- **anomaly-based detection**: comparing observed activity with a baseline of normal
  activity.
- **baseline**: a record of normal activity, captured while systems are clean.
- **tolerance range**: how far readings may stray from the baseline before an alert.
- **uncompromised system**: a system known not to be under an adversary's control.
- **sensitivity**: how much harm exposure of a network's data would cause.
- **criticality**: how much the organization depends on a network's services.
- **hybrid detection**: combining signature-based and anomaly-based detection.
- **alert volume**: our working label (not course vocabulary) for how many alerts a method
  produces.
- **novel attack**: an attack not seen before, with no signature yet.
- **cost**: the price of buying and running a detection system.
- **detection speed**: how quickly a method notices an attack.
- **response time**: how quickly defenders can act, which depends on detection speed.
- **budget**: the money available for detection.
- **hardware**: the physical equipment a method needs.
- **false positive**: an alert with no real attack behind it.
- **alert fatigue**: desensitization from too many false alerts, leading responders to
  dismiss alerts unchecked.
- **investigation time**: the effort spent checking each alert.
- **false negative**: a real attack that the system misses.
- **evasion**: getting past detection.
- **bypass**: to get around a control or detection system.
- **evil twin**: a rogue access point that imitates a legitimate network.
- **SSID**: the broadcast name of a wireless network.
- **signal triangulation**: locating a transmitter by measuring its signal from several
  places.
- **access point**: a device that provides a wireless network.
- **jamming**: overwhelming wireless frequencies with noise so devices cannot connect.
- **electromagnetic (EM) noise**: radio interference on the wireless frequencies.
- **wireless range**: the frequencies and area a wireless network uses.
- **ARP poisoning**: forged ARP messages that change a gateway's IP-to-MAC pairings.
- **ARP message**: a message announcing which MAC address owns an IP address.
- **duplicate MAC address**: one MAC address claimed for two different IP addresses or
  devices.
- **ARP table**: the gateway's list pairing IP addresses with MAC addresses.
- **default gateway**: the router whose ARP table ARP poisoning targets in this course.
- **MAC flooding**: flooding a switch with frames carrying many fake MAC addresses.
- **Ethernet frame**: one unit of data on a wired local network.
- **MAC address table**: a switch's list of which MAC addresses sit behind which ports.
- **DNS poisoning**: planting a bogus DNS record to send visitors to a malicious site.
- **DNS record**: one DNS entry, such as which address a name points to.
- **traffic drop**: a sudden fall in traffic, such as visits to a website.
- **smurf attack**: a DoS using ICMP requests to a broadcast address with the victim's
  forged address.
- **ICMP request**: an ICMP message asking a device to reply.
- **broadcast address**: the address that reaches every device on a local network.
- **packet capture**: a recording of network packets for later analysis.
- **malicious IP address**: an address known to be used for attacks.
- **network scan**: probing many addresses or ports to see what responds.
- **traffic spike**: a sudden rise in traffic.
- **port-application mismatch**: our working label (not course vocabulary) for an
  application using a port that does not match it.

## Where the framework differs from common usage [coverage: EK-3.1.A.1, EK-3.1.A.2, EK-3.1.A.3, EK-3.1.A.4, EK-3.1.C.3, EK-3.2.A.3, EK-3.2.A.4, EK-3.2.B.3, EK-3.3.A.1, EK-3.3.A.3, EK-3.3.B.4, EK-3.4.A.3, EK-3.4.A.4, EK-3.4.D.2, EK-3.5.A.3, EK-3.5.D.3, EK-3.5.E.1]

On the exam, follow the course's classification in every case below.

| Topic | The course says | You may see elsewhere |
|---|---|---|
| 3.1 | ARP poisoning changes the default gateway's ARP table; it is an on-path attack. | Poisoning the ARP caches of ordinary hosts, often several at once. |
| 3.1 | MAC flooding is a kind of eavesdropping; the switch falls into "broadcast mode." | Other names for the switch's fallback behaviour; MAC flooding filed as a switch attack in its own right. |
| 3.1 | DNS poisoning is a kind of credential harvesting. | DNS poisoning as its own category of attack, with stealing logins as one possible goal. |
| 3.1 | A smurf attack is a DoS; it is a DDoS when many devices attack together. | Every smurf attack called a DDoS because many devices reply. |
| 3.1 | Exploiting network flaws usually takes advanced skill. | Unit 2 says documented exploits take less skill; judge skill per weakness. |
| 3.2 | WPS is listed with WEP and WPA as an insecure wireless encryption protocol. | WPS described as a pairing feature, not encryption. |
| 3.2 | Split tunneling, EAP: named only. | Detailed explanations of each. |
| 3.3 | Screened subnet and DMZ are one thing, less protected than the internal network. | Different designs named separately. |
| 3.3 | VLAN: named only, as a switch-based logical division. | Detailed VLAN configuration. |
| 3.3 | Port security caps how many addresses a port may be assigned. | Limiting how many MAC addresses a switch learns on a port. |
| 3.4 | Stateful firewall and dynamic packet filtering are the same type. | The two terms used for slightly different things. |
| 3.4 | Deep packet inspection: named only, as an NGFW feature. | Detailed explanations. |
| 3.4 | Rule notation is loose; the port is the destination port. | Strict, vendor-specific rule syntax. |
| 3.5 | IPS is a corrective control (Unit 2). | IPS called preventive. |
| 3.5 | Signature-based detection almost never raises false positives. | Signature rules producing false positives too. |
| 3.5 | Evil-twin and jamming checks count as detection techniques alongside log analysis. | Detection meaning log analysis only. |

Three terms in the framework's lists are working labels rather than course vocabulary:
*firewall bypass*, *alert volume* and *port-application mismatch*. This guide defines them
so you understand the idea, but describes each in plain words rather than treating the
label as a term you will see on the exam.
