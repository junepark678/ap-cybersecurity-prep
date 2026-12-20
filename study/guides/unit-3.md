---
unit: "3"
title: Securing Networks
topics: ["3.1", "3.2", "3.3", "3.4", "3.5"]
---

# Unit 3 · Securing Networks [coverage: LO-3.1.C, LO-3.4.B, LO-3.5.E]

At Pinecross Library, Mira Vale uses a desk computer to look up a book. A visitor can look up the same book on a phone. Only Mira should be able to see who has it on loan. How can the library offer both services without exposing a reader's borrowing history?

Follow a message through the network. At each step, use a different piece of evidence to make a decision.

| Topic | Evidence | Decision |
| --- | --- | --- |
| [3.1 Network attacks](#31-network-vulnerabilities-and-attacks-coverage-lo-31a-lo-31b-lo-31c) | Scanner report and site notes | Which weakness puts readers at greatest risk? |
| [3.2 Wireless security](#32-protecting-networks--managerial-controls-and-wireless-security-coverage-lo-32a-lo-32b) | Staff policy and radio settings | Which settings need to change? |
| [3.3 Segmentation](#33-protecting-networks--segmentation-coverage-lo-33a-lo-33b) | Address ranges and permitted connections | Can a lobby tablet reach private records? |
| [3.4 Firewalls](#34-protecting-networks--firewalls-coverage-lo-34a-lo-34b-lo-34c-lo-34d) | Ordered rules and a packet | Which rule decides the packet's fate? |
| [3.5 Detection](#35-detecting-network-attacks-coverage-lo-35a-lo-35b-lo-35c-lo-35d-lo-35e) | Alerts, address tables and traffic records | Which observations warrant investigation? |

Try each set of questions before reading its answers. The labels in the headings identify learning objectives (LO) and the specific ideas they cover (EK). Three working labels in this guide describe ideas in plain language. You can explain *firewall bypass*, *alert volume* and *port-application mismatch* without memorizing those phrases as course vocabulary.

## 3.1 Network Vulnerabilities and Attacks [coverage: LO-3.1.A, LO-3.1.B, LO-3.1.C]

### Who receives the message? [coverage: LO-3.1.A, EK-3.1.A.1, EK-3.1.A.2]

Mira's computer, `desk-01`, has an Internet Protocol (IP) address of `10.42.20.14`. The four numbers separated by dots are the usual way to write a version 4 (IPv4) address. A reply from another network arrives at the library's gateway. How does the gateway get that reply to the right machine on the local network?

For local delivery, the gateway looks up the IP address in its address resolution protocol (ARP) table. This gives it the media access control (MAC) address for the receiving interface. The gateway puts that destination on an Ethernet frame, a unit of local traffic. A switch looks up the destination MAC address in a different table to find the physical connection leading to the desk.

| Device | Lookup | Expected result |
| --- | --- | --- |
| Gateway | Which MAC address goes with `10.42.20.14`? | Address ending in `14` |
| Switch | Which port leads to the address ending in `14`? | Port 6 |

Suppose a false ARP message changes the gateway's entry to an intruder's address. This is **ARP poisoning**. Replies now go to the wrong device. If that device passes them along, both parties may continue their conversation while someone in between copies or changes messages. This is the course's **on-path** example. Other devices also keep ARP tables. Here, focus on the gateway's copy.

A switch can also lose track of where to send frames. In **MAC flooding**, a surge of different claimed source addresses overwhelms its address table. In the course's simplified broadcast mode, frames reach everyone on the local segment. In practice a switch may flood just the frames whose destinations it cannot locate. Either way, a bystander can receive extra traffic and copy it. The course groups this example under **eavesdropping**. Encryption can still keep the contents private.

**Common confusion.** ARP poisoning corrupts an IP-to-MAC pairing. MAC spoofing means claiming another interface's MAC address. MAC flooding involves the sheer number of addresses a switch tries to remember. Look for the table involved and what changed in it. Here MAC refers to media access control. The access model called mandatory access control belongs to a different topic.

**Key terms for local delivery**

- An **Internet Protocol (IP) address**, or **IP address**, identifies an interface on a network. A **media access control (MAC) address**, or **MAC address**, identifies an interface on a local link.
- **Address resolution protocol (ARP)** finds the local address for an IPv4 destination. A **default gateway** is the router used when no more specific route applies.
- A **switch** connects devices for local communication. An **Ethernet frame** carries a local transmission.
- **ARP poisoning** introduces a false address pairing. **MAC spoofing** impersonates an interface by using its address.
- An **on-path attack**, also called **man-in-the-middle**, puts an intruder between communicating parties. **Eavesdropping** or **sniffing** means listening to and copying traffic.
- **MAC flooding** overwhelms a switch's address memory. **Broadcast mode** describes the simplified case where a switch sends frames widely.

### A wrong destination or too many replies? [coverage: LO-3.1.A, EK-3.1.A.3, EK-3.1.A.4]

Before a browser contacts `pinecross.test`, it needs an address for that name. Someone impersonating the authoritative name server can trick another DNS server into storing a false address. The browser may then reach an imitation login page even though the visitor typed the right name. If the visitor signs in there, someone else can collect and reuse those credentials. The course uses **DNS poisoning** as its example of **credential harvesting**. The false record explains the detour. Showing that someone collected a password requires separate evidence.

Now imagine the genuine site is still at the right address, but legitimate requests time out. In a **smurf attack**, a gateway that forwards broadcasts delivers many ICMP echo requests to the local group. Each request carries the victim's address as the supposed sender. Each responding device sends its answer to that victim. The combined replies can consume the capacity people need to use the service. The course calls the disruption denial of service and uses the distributed label when many devices hit the same target together.

**Key terms for names and service loss**

- The **domain name system (DNS)** connects names to information such as IP addresses. A **DNS record** is a stored fact about a name. An **authoritative name server (NS)** supplies the official records for a set of names.
- **DNS poisoning** plants false name information. **Credential harvesting** collects other people's sign-in details by deception.
- **Internet Control Message Protocol (ICMP)** carries network status and diagnostic messages. A **broadcast address** addresses a whole local group.
- A **smurf attack** directs many ICMP replies toward a victim. **Denial of service (DoS)** deprives authorized users of service. **Distributed denial of service (DDoS)** involves many devices acting against one target.

### Where can the network let someone in? [coverage: LO-3.1.B, EK-3.1.B.1, EK-3.1.B.2, EK-3.1.B.3, EK-3.1.B.4, EK-3.1.B.5, EK-3.1.B.6, EK-3.1.B.7]

Walk from the street to the desk and look for a missing check at each step.

1. **Internet connection.** A missing or overly permissive firewall may admit disruptive traffic, attempts to discover internal systems or messages that impersonate trusted devices. A compromised machine inside can then put other machines on the same local area network (LAN) within reach.
2. **Outside wall.** Radio signals can travel beyond the building. Announcements called beacons reveal network details. Someone outside may listen to traffic or try to defeat its encryption. If encryption fails, private messages could be read or altered.
3. **Entrance to the network.** Without a check on the connecting user or device, a stranger can join more easily and reach internal services. Hearing a signal and gaining admission are distinct events.
4. **Wall socket.** A live data jack connected to an unrestricted switch port could admit an unfamiliar device. Possible consequences include spoofing, MAC flooding and service loss. An unauthorized wireless access point on that jack could even give someone outside a route onto the LAN that never crosses the internet firewall.

**Key terms for exposure**

- A **firewall** filters traffic. **Malicious traffic** serves a harmful purpose such as DoS, the disruption of service.
- **Network mapping** discovers machines and links. **Spoofing** fakes a claimed identity.
- A **local area network (LAN)** connects nearby devices. The library's LAN is the network serving its building.
- **Lateral movement** reaches other accounts or machines. Lateral movement spreads access from a **compromised device**, one under unauthorized control, to other systems.
- A wall **data port** connects to a switch port. A **switch port** is a point of attachment. **Port security** limits attachments at a switch port. It restricts which or how many device addresses the switch accepts there.
- A **wireless access point (WAP)** links wireless devices to a network. A **beacon frame** periodically announces network information.
- **Authentication** checks a claimed identity. On a device, **Join network** means to gain access to a chosen network. The device joins only if the request succeeds.
- A **rogue access point** is an unauthorized radio connection to a network. An **open network port** here means a usable, unrestricted jack. **Firewall bypass** means reaching a resource along an unchecked route around the firewall.
- **Wireless encryption** scrambles radio traffic for privacy. A **cryptographic attack** attempts to defeat encryption. To **intercept** a message is to obtain it en route.

### Worked example · Write a risk finding [coverage: LO-3.1.C, EK-3.1.C.1, EK-3.1.C.2, EK-3.1.C.3, EK-3.1.C.4, EK-3.1.C.5, EK-3.1.C.6]

Point a vulnerability scanner at a web application, a single laptop or a whole network, and it searches automatically for weaknesses that have already been documented. The severity label on each finding is where your judgment starts. To judge local risk, add who can reach the weakness, how much skill exploiting it takes and what anyone could gain or damage. Many network attacks take substantial expertise. A particular weakness may be easy to use, especially if the method is widely documented.

Name the harm precisely. Reading a private loan notice breaks confidentiality. Altering its due date in transit breaks integrity. Preventing the desk from retrieving it affects availability. If a compromise spreads, apply the same questions to each newly reachable system.

Here are three excerpts from a fictional report, followed by Mira's site notes.

| Finding | Scanner severity | Recommended change |
| --- | --- | --- |
| Unrestricted visitor jack on staff LAN | Medium | Disable unused connections |
| Device directory visible to visitors | Medium | Limit viewing to staff |
| Obsolete status display software | High | Update the software |

- **High risk at the jack.** Anyone in the busy lobby can reach it. A connected device can immediately read private loan notices sent in clear text to the whole segment. Record the easy access, likely disclosure and affected records. Disable the jack, then verify that a visitor connection can no longer receive those notices.
- **Moderate risk at the directory.** Visitors can easily list device types. The listing gives them information for further investigation, with no access to records or controls. Limit the listing and check it again as a visitor.
- **Low risk at the display.** The display is isolated in a locked workroom. Exploitation requires specialized skill and physical access. At this site the only effect would be a brief loss of a duplicate clock display. Schedule the update and confirm its installation.

**Common confusion.** Two findings have identical scanner labels and different local ratings. For this course, easy access with serious damage points to high risk, exposure mainly useful for gathering system information points to moderate risk, and difficulty paired with little damage points to low risk. Use the facts for each finding.

**Key terms for risk**

- **Confidentiality** limits access to approved people, systems and processes. **Integrity** keeps information accurate and trustworthy. **Availability** lets authorized users get information or service when needed.
- **Data in transit** travel between endpoints. To **capture traffic** is to save a copy of messages in motion.
- A **vulnerability scanner** checks for a known vulnerability. A **known vulnerability** is an already identified weakness. **Severity** measures how bad the harm would be. A **mitigation recommendation** suggests how to reduce exposure or harm.
- To **exploit** a flaw is to take advantage of it. **Technical ability** is the skill required or available. **Likelihood** estimates the chance of a compromise.
- Use **high risk** when the evidence shows serious harm is likely, taking account of the asset and its safeguards. Here it pairs easy exploitation with serious harm. Use **moderate risk** for meaningful but constrained exposure or harm. In this unit, moderate risk involves mainly **information gathering**, learning details of systems.
- Use **low risk** where little harm is likely. In this unit, low risk combines **difficult to exploit**, requiring unusual skill or access, with **minimal impact**, meaning little damage.

### Check yourself [coverage: LO-3.1.A, EK-3.1.A.1, EK-3.1.A.3, EK-3.1.A.4, LO-3.1.B, EK-3.1.B.6, LO-3.1.C, EK-3.1.C.1, EK-3.1.C.5]

1. The address for the library name is correct. A reply goes to the wrong local interface because the gateway learned a false pairing. Which attack fits, and which table would you check?
2. A false name record leads to a login imitation. What extra evidence would show that credential harvesting succeeded?
3. Many devices answer a request that appears to come from a busy server. Their replies stop ordinary users reaching it. Which security goal suffers, and why does the distributed label fit?
4. Why might tightening the internet firewall leave an unauthorized radio connection on a staff jack usable?
5. A visitor can easily see printer models but can neither use the printers nor view print jobs. What rating fits that exposure?

**Answers**

1. ARP poisoning. Check the gateway's ARP table for the incorrect IP-to-MAC pairing.
2. Evidence that the imitation actually collected a visitor's sign-in information. A redirect establishes only the change of destination.
3. Availability suffers. Multiple devices direct traffic at one victim, producing distributed denial of service.
4. The jack reaches the LAN from inside the boundary. The radio traffic can take a path that misses that firewall.
5. Moderate. The visitor learns about equipment, and the facts limit the consequence to information gathering.

## 3.2 Protecting Networks · Managerial Controls and Wireless Security [coverage: LO-3.2.A, LO-3.2.B]

### Which policy applies? [coverage: LO-3.2.A, EK-3.2.A.1, EK-3.2.A.2, EK-3.2.A.3, EK-3.2.A.4]

Mira is replacing a wireless access point. The new box can also route traffic and has several wired switch ports. Which rules should she consult? Start with what each part of the box does. More than one policy may apply.

A written policy is a **managerial control**. It sets the minimum protection the organization expects. A setting that enforces that policy is a **technical control**. For example, a sentence requiring a login tells Mira what must happen. A system that actually checks the login carries out the requirement. A review needs evidence of both.

| Policy | Decision it governs | Example of an enforceable minimum |
| --- | --- | --- |
| Router | How the device directing traffic between networks is secured | Accept configuration changes only from the staff management network, record every change in a central log and keep the firmware on a supported release. |
| Switch | Who may manage the device and connect to its ports | Shut down unused ports, assign each port to its intended segment and allow management only over encrypted sessions. |
| Virtual private network (VPN) | Who may use a protected connection into the organization from elsewhere | Admit only laptops with current updates, end idle sessions after 15 minutes and remove a person's access on their last working day. |
| Wireless | How people and devices join by radio and how data travels | Keep visitor traffic apart from staff devices, give each staff member an individual sign-in checked through EAP by the approved authentication server, and set radio power so the signal stays indoors. |

Each minimum closes a particular gap. The change log tells a reviewer who altered a router and when. A shut port stops a visitor from plugging a laptop into a spare wall jack. Ending VPN access on someone's last day, like individual wireless sign-ins, lets the library cut off one person without changing a secret that everyone else shares. Policies add other minimums of the same kind. One might forbid split tunneling on the VPN. Another might switch off a service nobody uses, such as Telnet, or send every administrator login to a central authentication server instead of local user accounts. Ask of each one which gap it closes.

For remote work, separate **permission** from **proof of identity**. A library employee can successfully prove who they are and still have a role that lacks VPN access. A policy might specify a public/private key pair for authentication, or require evidence from multiple categories, such as a password and possession of an approved device. Two passwords supply the same kind of evidence.

**Key terms for policies**

- A **router security policy** sets minimum protections for routing equipment. A **switch security policy** sets minimum protections for equipment connecting local devices.
- A **local user account** exists on one device. An **authentication server** checks identities centrally. **Telnet** provides remote terminal access without built-in encryption. A **firewall** filters traffic.
- **Port security** limits attachments at a switch port. **MAC filtering** checks a device's media access control address against a list.
- A **VPN policy** governs remote network access. An **authentication requirement** specifies what evidence a user must present.
- A **public/private key** pair connects a shareable key with a secret one so a user can demonstrate possession of the secret. **Multifactor authentication (MFA)** checks identity using at least two different kinds of evidence.
- **Split tunneling**, also called **dual tunneling** here, lets some traffic travel outside the VPN while the VPN is in use.
- A **wireless security policy** states rules for radio connections. **Extensible authentication protocol (EAP)** provides a framework for authentication, often with a central server.
- The **Advanced Encryption Standard (AES)** is a symmetric cipher with a 128-bit block size, the data width per block. AES uses a shared secret key. **Key length** counts the bits in the key.

### Worked example · Review a staff wireless installation [coverage: LO-3.2.A, EK-3.2.A.4, LO-3.2.B, EK-3.2.B.1, EK-3.2.B.2, EK-3.2.B.3, EK-3.2.B.4]

The library wants coverage across the returns counter and workroom. Staff report that the signal also reaches the bus stop. Mira compares the policy with an installation report. Each row asks a different question. Cover the last column and decide what you would change.

| Policy at Pinecross Library | Observed setting or test | Decision and reason |
| --- | --- | --- |
| Serve both work areas with minimal spill outdoors | Radio aimed at the glass doors, strong signal at bus stop | Aim inward, then reduce power in steps. Test both work areas and the bus stop after each change. |
| Switch off staff network beacons | Regular beacons advertise the network name | Disable beacons if supported. Verify over the air and flag any unmet requirement. |
| Admit approved equipment | Address list stored, filtering off | Enable the approved list and confirm an unlisted test device is refused. |
| Authenticate each staff member through EAP on the approved server | One shared staff login | Require individual logins and check that the server records the right account. |
| Require WPA3 and AES with keys of at least 128 bits | WPA3 and 128-bit AES confirmed | Keep these settings. The key meets the stated minimum exactly. |
| Disable WPS | Setup feature enabled | Turn it off and recheck the report. Strong encryption and this setup option are separate settings. |

First fix coverage. With the radio aimed inward, Mira can reduce how far useful signal travels beyond the wall while keeping service at the counter and in the workroom. Too large a reduction creates an availability problem. A useful acceptance test records **both** the farthest working staff location and how much signal remains outdoors. A wall or a power setting cannot guarantee privacy.

Then consider discovery. The course describes turning beacon broadcasts off to make a network harder to discover. On actual equipment, a setting to hide the network name may leave beacon frames on the air. If a policy literally requires silence, a hidden name alone fails to establish compliance. Check what is transmitted. Even a network that is difficult to discover still needs authentication and encryption.

Next check admission. Someone could imitate an allowed device address. An individual login supplies a separate check on the person. For instance, the record `user=mvale result=accepted` on the approved server shows a successful check of Mira's account. To verify the device rule as well, inspect the filtering result for that connection.

Finally check message privacy. Strong wireless encryption protects the contents of frames even if someone receives a copy outside. For the choices in this unit, prefer **WPA3**. The course lists WEP, original WPA and WPS as weak choices under wireless encryption. In ordinary technical usage WPS enrolls devices. A separate protocol, such as WPA3, protects ordinary traffic after enrollment. A review must check both the protection selected for traffic and the available ways to enroll.

**Common confusion.** Signal direction changes where a transmission reaches. Beacon settings change what casual listeners learn. Admission controls decide who gets on, and encryption protects what travels. A single green check beside one of those settings tells you little about the others.

**Key terms for settings**

- A **wireless access point (WAP)** links wireless devices to a network. A **beacon frame** periodically announces network information.
- **Signal strength** measures how strong a radio signal is at a location. **Broadcast direction** describes where the antenna directs its energy.
- **Authentication** checks a claimed identity. A **wireless encryption protocol** specifies how data is protected over radio.
- **WEP** is an obsolete wireless protection scheme. In this unit, **WPA** means the weak original version of Wi-Fi Protected Access. **WPA3** provides stronger wireless protection than WEP or the original WPA.
- **WPS** is Wi-Fi Protected Setup, a device enrollment feature classified as weak in this unit.

### Check yourself [coverage: LO-3.2.A, EK-3.2.A.1, EK-3.2.A.3, LO-3.2.B, EK-3.2.B.2, EK-3.2.B.3, EK-3.2.B.4]

1. The router uses central authentication but still accepts one locally stored login. Which part of the sample policy fails?
2. A staff member supplies both required factors for VPN access but works in an excluded role. Should the connection be approved? Explain.
3. Reducing transmit power stops service in the workroom. Which other coverage setting should Mira try, and where should she retest?
4. A device report shows WPA3, WPS enabled and a permitted device address. What setup change is needed, and what evidence of a user check is missing?

**Answers**

1. The local account violates the prohibition on device accounts. Central authentication must cover every administrator login under this policy.
2. No. The two factors support the person's identity. The separate role restriction still excludes that person.
3. Aim the antenna toward the staff areas and adjust power to restore service. Check the workroom, returns counter and bus stop for the desired balance.
4. Disable WPS. The address check covers equipment. Look for an individual authentication result from the approved server.

## 3.3 Protecting Networks · Segmentation [coverage: LO-3.3.A, LO-3.3.B]

### Draw boundaries around work that belongs together [coverage: LO-3.3.A, EK-3.3.A.1, EK-3.3.A.2, EK-3.3.A.3, LO-3.3.B, EK-3.3.B.1]

A child searches for a book on a lobby tablet. A librarian processes its return a few steps away. The tablet needs the public catalog. The returns computer also needs the private loan service. If a fault on the tablet gives someone control of it, which systems could that person reach?

On one undivided local network, the two machines can often exchange traffic directly. That makes physical proximity a poor basis for trust. Group devices by what they need to reach and what would happen if one were compromised. Then arrange for messages between groups to pass through a point where a rule can allow or deny the crossing.

Three ideas help build this design. They answer different questions and can work together.

| Question | Design choice | Effect at the library |
| --- | --- | --- |
| Which devices share local traffic? | Virtual LAN (VLAN) | A switch can keep the tablet and returns computer in separate logical groups even when both cables end on that switch. |
| Which addresses belong together? | Subnetting | Give each group a distinct range of IP addresses. Traffic between ranges goes through a router, where filtering can be applied. |
| Where do we put a service that outsiders need? | Screened subnet | Put the public catalog in a separate firewall zone with rules for both public and private connections. |

The course often calls an isolated portion of a network a **segment** or **subnet**. More precisely, a subnet groups IP addresses, while a VLAN creates a logical boundary on switches. In this design each VLAN has its own subnet. An address plan alone makes a poor access rule. If the router freely passes messages in both directions, the tablet can still reach the private service.

A **screened subnet** and a **demilitarized zone (DMZ)** describe the same pattern here. The public can reach selected services there. That makes the zone more exposed and less protected than the internal network. The organization still filters entry and exit. In particular, the ability to answer visitors gives the catalog no reason to open a new connection to a reader's loan history.

**Key terms for boundaries**

- **Network segmentation** divides a network into smaller parts. A **segment** is one part of the network. A **subnet** is a group with a shared IP address prefix.
- **IP addressing** assigns network addresses. **Subnetting** divides an address block into smaller ranges.
- A **switch** connects devices for local communication. A **VLAN** is a logical local network formed on switching equipment.
- A **firewall zone** groups systems subject to a common set of traffic rules. The **screened subnet**, or **demilitarized zone (DMZ)**, separates public services from private systems.
- A **public-facing resource** serves outside users. An **internal network** supports the organization's private work.

### Worked example · Can a tablet reach the loans? [coverage: LO-3.3.A, EK-3.3.A.1, EK-3.3.A.2, LO-3.3.B, EK-3.3.B.2, EK-3.3.B.3]

Mira has an inventory and a list of permitted connections. Each row below describes a separate group with a firewall at its boundary. The first and last addresses identify each block for reading the table. You can place a device by comparing the first three numbers.

| Group | Address block, first through last | What needs protection |
| --- | --- | --- |
| Staff | `10.42.20.0` through `10.42.20.255` | Workstations used for staff duties |
| Visitors | `10.42.30.0` through `10.42.30.255` | Access to public information |
| DMZ | `10.42.40.0` through `10.42.40.255` | Public catalog and a separate preview server |
| Loans | `10.42.50.0` through `10.42.50.255` | Private borrowing records |

![The internet link has an edge firewall. A router connects four separately filtered groups. Staff and visitors use different networks, the DMZ holds the catalog and preview servers, and loans has its own boundary.](../assets/unit-3-segments.svg)

Trace the tablet's route to loans with your finger. On a flat LAN the tablet could contact the server directly. Here the request encounters both the visitors and loans firewalls. The lines show possible paths. The rules decide what passes. Each `/24` in the map stands for the full range in the corresponding row above.

For this review, consider only new requests to the **catalog** and **loan service**. Everybody may request the public catalog. Only staff workstations may request the loan service, which also requires a staff login. Replies to accepted requests may return. Other new requests to these services are denied. The catalog has its own copy of the public book list.

| Request | Trace through the policy | Result |
| --- | --- | --- |
| Tablet `10.42.30.8` to catalog `10.42.40.9` | Visitors to DMZ, public catalog is open to everyone | Allow |
| Same tablet to loans `10.42.50.7` | Visitors to loans, caller is outside staff group | Deny |
| Desk `10.42.20.14` to loans `10.42.50.7` | Staff to loans, approved source group | Allow connection, then verify login |
| Catalog `10.42.40.9` to loans `10.42.50.7` | DMZ to loans, a new request from the catalog | Deny |

Read the last row carefully. A visitor's request ended at the catalog. A new request originating there has its own source, destination and purpose. Even if the catalog is compromised, the rule stops that route to the loan service. This is **breach containment**. Devices and services reachable inside the catalog's own zone may still be exposed.

Try a change on paper. Suppose a broad exception lets every device in the DMZ reach loans. The tablet's direct request still fails, so a test from the lobby alone would miss the problem. The last row now succeeds at the network boundary. The login still matters, but the library has lost one independent protection. Test from both sides of a boundary after a policy change.

The design yields several benefits. Local traffic stays with its group, which limits the spread of disruption. Rules constrain movement from one group to another. The library can also use different protections for different needs. The public catalog depends on broad availability, while the loans zone has stricter admission requirements because it holds private information.

**Key terms for results**

- **Network traffic** consists of messages moving among devices. **Isolation** keeps traffic within a group except at authorized crossings.
- **Breach containment** limits how far an intruder can reach after gaining a foothold.
- A **security policy** specifies required protections. A **higher security zone** imposes stricter controls. A **lower security zone** permits more exposure for the services it offers.

### What happens inside one segment? [coverage: LO-3.3.B, EK-3.3.B.4]

A boundary firewall may never see a frame exchanged between neighbors on a switch. To address MAC flooding at the source, the library also limits how many media access control addresses the switch may learn through a particular port.

Consider a jack serving one fixed desk computer. Its port allows one learned address. A frame from the known desk uses the existing entry. When a second source address appears, the switch's configured response refuses to learn it and drops that frame. This limits how much of the shared table one jack can consume. A count alone still lets an unfamiliar device claim the first free slot. Check how many devices legitimately share a port before choosing the limit. A one-address limit would disrupt a port that must carry several devices.

**Common confusion.** A VLAN decides which devices share a local network. Port security limits what one connection can introduce into that network. Assigning a tablet to the visitor VLAN still leaves the switch needing protection against excessive address learning.

**Key terms at the switch**

- A **switch port** is a point of attachment. **Port security** limits attachments at a switch port. It can cap the addresses learned there. **MAC flooding** overwhelms a switch's address memory. It attempts to exhaust the switch's table with excessive distinct addresses.

### Check yourself [coverage: LO-3.3.A, EK-3.3.A.1, EK-3.3.A.3, LO-3.3.B, EK-3.3.B.2, EK-3.3.B.3, EK-3.3.B.4]

1. The tablet and staff cables end on one switch. Which feature can put them in different local groups?
2. A new server at `10.42.40.25` needs to ask for a loan record. Under the original rules what happens, and which fact decides it?
3. A technician assigns separate address ranges but permits all traffic between them. What protection is missing?
4. A single desk port starts introducing hundreds of different media access control addresses. Which setting directly limits the damage, and what should determine its value?

**Answers**

1. Separate VLANs let the switch keep the devices in different logical networks.
2. The loan firewall denies the new connection. The source belongs to the DMZ, and only staff workstations may initiate those requests.
3. The design lacks enforced restrictions on crossings. The separate ranges still allow an intruder to contact systems in the other group.
4. Set a port security limit on learned addresses. Base the limit on how many legitimate interfaces normally connect through that port.

## 3.4 Protecting Networks · Firewalls [coverage: LO-3.4.A, LO-3.4.B, LO-3.4.C, LO-3.4.D]

### What can the firewall see? [coverage: LO-3.4.A, EK-3.4.A.1, EK-3.4.A.2, EK-3.4.A.3, EK-3.4.A.4]

Mira wants to preview a new reading list before it goes on the public catalog. A request leaves the desk, crosses into the DMZ and reaches a preview server. The server sends a reply. Which facts can a firewall use to decide whether each message may pass?

A network message travels in pieces called packets. Each packet carries a header with delivery information. Take a web request sent using Transmission Control Protocol (TCP). The packet headers identify the sending and receiving IP addresses, the protocol and two numbered ports. The sending program uses a source port so replies can find it. The destination port directs the request to a service on the server.

A firewall runs software that examines traffic as it enters or leaves a protected area. Some organizations use dedicated equipment. Others run the software on a router. To identify the kind of filtering required, underline the fact that makes the decision possible.

| Decision | Evidence needed | Least advanced of these types that can do it |
| --- | --- | --- |
| Permit a packet addressed to a particular server on TCP port 80 | Header fields on this packet | Stateless |
| Accept a reply only if it belongs to a connection already approved | Header plus a record of the connection | Stateful |
| Distinguish two applications that use the same port and allow only the approved one | Application identity | Next-generation |

A **stateless firewall** evaluates each packet independently. A packet can carry the same header values as an expected reply even if nobody asked for it. A **stateful firewall** can check its connection records before accepting a reply. The course calls this dynamic packet filtering. A **next-generation firewall** can add application filtering, deep packet inspection and intrusion prevention to those capabilities. For this unit, recognize those features by name.

**Common confusion.** A logical port is a number used to deliver traffic to a program. The switch port in the previous topic is a place where a device connects. Also, a familiar logical port suggests which service might be present. The application actually using that port may be different.

**Key terms for packet decisions**

- A **router** forwards packets between networks. A **firewall** filters traffic. **Allow** lets traffic pass, and **deny** stops it at the filtering point.
- A **packet header** carries control and addressing details. An **Internet Protocol (IP) address**, or **IP address**, identifies an interface on a network. A **protocol** specifies rules for communication.
- A **port** can be a physical connector on a device or a numbered logical endpoint for network traffic. In firewall rules, a **logical port** is a number used to direct traffic to a program. A **service** is a function offered over the network. An **application** is executable software for a task.
- A **stateless firewall** checks the current header alone. A **stateful firewall** uses **dynamic packet filtering**, checking **connection state**, its record of ongoing exchanges.
- A **next-generation firewall (NGFW)** adds capabilities such as **application filtering**, selecting traffic by program, **deep packet inspection**, examining more than basic headers, and **intrusion prevention**, intervening against detected attacks.

### Put the firewall on the path [coverage: LO-3.4.C, EK-3.4.C.1, EK-3.4.C.2, EK-3.4.C.3]

Draw a line from each sender to each destination. Mark every place a line enters or leaves a segment. The course calls for a dedicated firewall for each segment, configured for its own services and risks. Any link that carries the library's traffic out toward outside networks also needs a firewall on it. Trace both the request and the reply to check which rules apply in each direction.

At the library, the visitors' boundary permits access to public resources. The staff boundary controls requests leaving the desks. The DMZ boundary admits public catalog requests while restricting access to the preview server. The loans boundary accepts only the required staff connections. A packet may need permission at more than one boundary. If the staff firewall allows a preview request and the DMZ firewall denies it, the request stops at the DMZ.

**Key terms for location**

- A **segment** is one part of the network. **Firewall placement** determines which paths encounter filtering.
- **Security needs** are protections required by the services and data. **Independent configuration** lets each boundary have its own rules.
- **Ingress** means entry and **egress** means exit. The **public internet** connects outside networks worldwide. An **internal network** supports the organization's private work.

### Read a rule from one side of the boundary [coverage: LO-3.4.B, EK-3.4.B.1, EK-3.4.B.2, EK-3.4.B.3]

A firewall decides by working down a list of rules that administrators have put in order, its access control list (ACL). First name the protected area. The same request is **outbound** as it leaves staff and **inbound** as it enters the DMZ. Now read each row across. All its conditions must fit. A failed condition sends you to the next row. At the first complete match, perform the action and stop.

Here is a simplified policy for the loans zone. Each row describes new connections. Assume a final rule denies all other new connections.

| Direction relative to loans | Criterion | Action |
| --- | --- | --- |
| Inbound | Staff workstation requesting the loan service | Permit |
| Outbound | Loan server contacting the approved time service | Permit |
| Inbound | Any remaining request | Deny |

A staff request for a different service fails the first row's service test. It fails the second row's direction test. The third row denies it. An outbound request for an unapproved service falls through all three rows to the stated final denial. Use the given default when no row matches.

**Key terms for lists**

- An **access control list (ACL)** specifies which actions are permitted or denied for a resource or network connection. A firewall checks the traffic rules in order. Each **rule** in the ACL specifies conditions and a result.
- **Direction** identifies the crossing as **inbound**, entering, or **outbound**, leaving.
- A **criterion** is a test on traffic. The **action** is what the firewall does on a match. **Permit** means allow.
- **Rule order** is the sequence of tests. The **first match** is the earliest row satisfying every condition.

### Worked example · Write and trace the preview rules [coverage: LO-3.4.B, EK-3.4.B.2, LO-3.4.D, EK-3.4.D.1, EK-3.4.D.2, EK-3.4.D.3]

This ACL covers **new inbound connections to the preview server only**, at `10.42.40.8`. The preview is a plain web page of public book titles with no login or private data. The public catalog on `10.42.40.9` has its own rules.

Mira's requirements are to admit web previews from the staff range except for a loaner at `10.42.20.27`, permit secure remote administration from `10.42.20.9` alone and deny everything else. Use TCP destination port 80 for this page and TCP destination port 22 for Secure Shell (SSH) administration.

Translate each exception into a row. The staff range `10.42.20.0/24` runs from `10.42.20.0` through `10.42.20.255`. The first three numbers stay fixed. Count both endpoints to get 255 − 0 + 1 = 256 address values. This count says nothing about how many workstations can use them. The loaner is inside that range, so its specific refusal must precede the general web permission.

| Rule | Direction | Protocol | Port | Source | Action |
| --- | --- | --- | --- | --- | --- |
| 1 | Inbound | TCP | 80 | 10.42.20.27 | Deny |
| 2 | Inbound | TCP | 22 | 10.42.20.9 | Allow |
| 3 | Inbound | TCP | 80 | 10.42.20.0/24 | Allow |
| 4 | Inbound | ALL | ALL | ALL | Deny |

The table already fixes the destination server. A longer rule could name the destination explicitly. Other rules can test either endpoint, the protocol, a service or an application when the firewall supports it. In the course's shorthand, put the action first and read the port as the destination port. Here are the same four rows in order, written as study notation.

```text
Deny inbound TCP port 80 from 10.42.20.27;
Allow inbound TCP port 22 from 10.42.20.9;
Allow inbound TCP port 80 from 10.42.20.0/24;
Deny inbound ALL ALL from ALL;
```

Capitalization and row numbering help readers follow the list. The conditions and sequence determine the result. The course uses `ALL` for any port or source. This table also uses it in the protocol field. The last line therefore covers every protocol, port and source. A final denial restricted to TCP would cover only TCP.

**Trace a harmless packet.** The desk at `10.42.20.14` uses source port 51008 to request the reading list at `10.42.40.8` on TCP destination port 80. Read from the DMZ side.

| Row | Test | Next step |
| --- | --- | --- |
| 1 | Inbound TCP and port 80 fit. Source ends in 14 instead of 27. | Continue |
| 2 | Destination port is 80 rather than 22 and source differs. | Continue |
| 3 | Inbound TCP, destination port 80, source inside the supplied staff block. | Allow and stop |
| 4 | Already decided. | Skip |

**Try a swap.** Keep the original row numbers as labels. Change only the order and trace the same web requests again.

| Order | Loaner | Desk |
| --- | --- | --- |
| 1, 2, 3, 4 | Row 1 denies | Row 3 allows |
| 3, 2, 1, 4 | Row 3 allows | Row 3 allows |
| 4, 2, 3, 1 | Row 4 denies | Row 4 denies |

**Common confusion.** A specific denial has no automatic priority. Row 3 covers every request that row 1 could match, so putting 3 first makes 1 unreachable. In the original order, 1 excludes just one staff address and 3 still has work to do.

**Apply the pattern to a printer.** A separate list at the staff boundary covers only new inbound requests to the printer at `10.42.20.80`. The visitors firewall lets the tablet send print jobs. At the staff boundary, permit only that tablet to print, using TCP destination port 9100. Deny all other new inbound traffic to this printer. Connection tracking admits replies to approved requests separately.

| Rule | First match |
| --- | --- |
| `Allow inbound TCP port 9100 from 10.42.30.8;` | The tablet submits a print job. |
| `Deny inbound TCP port 9100 from ALL;` | A different source requests the same service. |
| `Deny inbound ALL ALL from ALL;` | A request uses another port or protocol. |

Removing the middle rule leaves the decisions unchanged. The last rule would deny those attempts anyway. Keeping it makes the printing restriction easy to find.

**Key terms for writing rules**

- **Firewall requirements** state which exchanges should pass. **Source** identifies the sender and **destination** the intended recipient.
- **Rule notation** is a compact way to write traffic conditions and actions. **ALL** matches any value for its field.
- A **source address range** groups sender addresses. An IPv4 **/24** fixes the first three address numbers and covers 256 values.
- **TCP** is a connection-oriented transport protocol. **SSH** provides protected remote access, normally on TCP **port 22**. TCP **port 80** commonly serves unencrypted web traffic.
- **Filtering priority** expresses which decision should win. **Precedence** expresses which rule gets to decide first. A **deny all** rule blocks everything remaining within its scope.

Use the original preview table for questions 1–3.

### Check yourself [coverage: LO-3.4.A, EK-3.4.A.3, LO-3.4.C, EK-3.4.C.3, LO-3.4.D, EK-3.4.D.1, EK-3.4.D.2, EK-3.4.D.3]

1. A new inbound TCP request from `10.42.30.14` uses source port 22 and destination port 80. Which row decides it, and why?
2. Mira proposes swapping rows 1 and 2 while leaving rows 3 and 4 in place. A colleague says this could change a decision because one row denies and the other allows. Give an example that proves the claim or use the source addresses to rule it out.
3. Write a rule allowing the desk at `10.42.20.14` to administer the preview server by SSH as well. Where could it go?
4. Which firewall feature establishes that a packet belongs to an approved exchange?
5. A staff desk requests a page from a public website. The internet firewall records one ingress event and one egress event for the exchange. Which entry describes the request and which describes the reply?

**Answers**

1. Row 4 denies it. The visitor address misses both the loaner and staff range. Row 2 requires destination port 22 and the designated administrator address.
2. A different decision would require a request that matches both rows. Row 1 applies only to the loaner at `10.42.20.27` and row 2 only to the administrator at `10.42.20.9`. One request has a single source address, so the swap cannot change a decision.
3. `Allow inbound TCP port 22 from 10.42.20.14;` can go anywhere before row 4, for example just after row 2. None of the first three rows matches that source and destination port together.
4. Stateful filtering checks connection records to recognize the exchange. A next-generation firewall with that feature can do this too.
5. The request is egress because it leaves the library for the public internet. The reply is ingress because it crosses back into the library.

## 3.5 Detecting Network Attacks [coverage: LO-3.5.A, LO-3.5.B, LO-3.5.C, LO-3.5.D, LO-3.5.E]

### Who notices, who acts and who decides? [coverage: LO-3.5.A, EK-3.5.A.1, EK-3.5.A.2, EK-3.5.A.3, EK-3.5.A.4]

The desk starts receiving fewer replies than usual. Is the network busy? Has someone changed where replies go? A single record rarely tells the whole story. A switch may record where a device appeared, a router where traffic went, a firewall which connections it refused, and an application whether a lookup succeeded. Even the desk itself can supply a time and a record of what its user tried.

Automated tools read these records and observe traffic. Distinguish them by what they can do with what they find.

| Tool | Example evidence | What happens next |
| --- | --- | --- |
| Network intrusion detection system (NIDS) | An unusual burst of local address changes | Sends an alert for review. Traffic continues. |
| Network intrusion prevention system (NIPS) | A burst matching a policy for intervention | Can report it and intervene, for example by blocking an address. |
| Security information and event management (SIEM) | The network alert, a switch event and failed catalog requests at the same time | Links the events across sources and alerts an analyst to their possible connection. |

A NIPS can close a port, block an IP or local hardware address, or reject a protocol. An intervention could interrupt legitimate work, so the action matters as much as the detection. Despite the word *prevention*, this course classifies an IPS that responds to detected activity as **corrective**. A NIDS and a SIEM serve **detective** functions.

A security analyst checks the evidence against known changes and the organization's standard operating procedure. An approved equipment replacement might explain the timing and let the analyst close the case. An unexpected change affecting private traffic may call for escalation. The SIEM helps the analyst see the relationship. The analyst decides what the evidence supports.

**Key terms for tools**

- A **log file** stores a history of events. An **automated detection tool** examines evidence for signs of trouble. An **alert** calls attention to a possible problem.
- A **switch** connects devices for local communication. A **router** forwards packets between networks. A **server** supplies a network resource. A **firewall** filters traffic. All four can produce records.
- A **network intrusion detection system (NIDS)** watches traffic and reports threats. A **network intrusion prevention system (NIPS)** monitors network traffic and can block suspected threats.
- **Close port** means stop traffic through a specified port. **Block IP address** and **block MAC address** exclude traffic by network or local interface address, respectively. **Reject protocol** refuses a kind of communication.
- **Security information and event management (SIEM)** brings records together to find related events.
- A **security analyst** investigates alerts. A **standard operating procedure** sets the response steps. To **escalate** is to refer the case for further action.

### Worked example · How many alerts will Mira see? [coverage: LO-3.5.B, EK-3.5.B.1, EK-3.5.B.2, EK-3.5.B.3, EK-3.5.B.4]

A midsize organization can generate tens of millions of records in a day. Every user action can leave a record, and sensors along the path may observe the same exchange several times. Even a team reading around the clock would struggle to review it all.

Detection teams build artificial intelligence (AI) systems to classify patterns at scale. In this unit the model estimates the chance that a pattern represents harmful activity. The organization decides how high that score must be to alert. The model labels patterns as normal or malicious. A score of 78% describes its estimate for one pattern. It says nothing about the percentage of machines affected.

Here are four past events with outcomes established by an investigation. Apply the rule **alert at or above the threshold**. Cover the last two columns and compare each score with the number at the top.

| Event | Model score | Actual outcome | At 80% | At 60% |
| --- | --- | --- | --- | --- |
| A | 91% | Harmful | Alert | Alert |
| B | 78% | Harmful | Miss | Alert |
| C | 68% | Harmless | Quiet | False alert |
| D | 60% | Harmless | Quiet | False alert |

![The scores in increasing order are D at 60%, C at 68%, B at 78% and A at 91%. Count each event on or to the right of the chosen cutoff.](../assets/unit-3-alert-threshold.svg)

At 80% the team investigates one alert and misses B. At 60% it investigates four alerts and catches both harmful events. D counts because equality qualifies. Lowering the cutoff rescued one real case at the cost of two unnecessary investigations. Another set of events could give different counts. Compare missed harm with the team's capacity to investigate before picking a threshold.

**Key terms for scoring**

- A **log** records events. A **network sensor** observes activity. One observation is a **data point**. **Volume of data** describes how much information accumulates.
- An **AI algorithm** is a procedure for processing patterns. An **AI model** uses learned patterns to produce estimates.
- **Classification** assigns a category such as malicious (harmful) or **normal** (expected). **Malicious** describes harmful intent.
- A **probabilistic** result expresses uncertainty. A **likelihood percentage** states the estimated chance out of a hundred.
- An **alert threshold** is the score cutoff for raising an alert. A **false alert** flags harmless activity. An **undetected attack** causes no warning.

### Worked example · Choose a detector for each network [coverage: LO-3.5.C, EK-3.5.C.1, EK-3.5.C.2, EK-3.5.C.3, EK-3.5.C.4, LO-3.5.D, EK-3.5.D.1, EK-3.5.D.2, EK-3.5.D.3, EK-3.5.D.4]

A tool's job and its detection method are separate choices. A NIDS could alert because traffic matches a known warning sign, because it differs sharply from the usual pattern, or for both reasons.

**Signature-based detection** compares observations with a collection of known signs of compromise. It works quickly, especially on busy links. The collection needs frequent updates. A new attack with no matching pattern can escape detection entirely.

**Anomaly-based detection** starts by measuring normal behavior on systems known to be clean. Record the kinds of data and the amounts expected over representative periods. Set a tolerance for variation. A sensor that normally sees 40 to 60 updates per hour might flag 95, or an unexpected kind of data even at 45. A baseline collected during a compromise could teach the detector to accept harmful behavior. A healthy but rapidly changing workload can also generate many warnings.

**Hybrid detection** uses both comparisons. It can catch a known pattern hidden in otherwise ordinary traffic and an unfamiliar event that departs from normal. That extra coverage consumes money and analyst time.

Use the following relative comparisons for this course. Actual results depend on equipment, configuration and traffic.

| Method | Strong fit | Speed and expense | Errors to plan for |
| --- | --- | --- | --- |
| Signature | Heavy traffic, known threats | Faster than anomaly detection at high volume, least expensive | Very few false alarms, easiest to bypass when a matching signature is absent |
| Anomaly | Predictable traffic, concern about unfamiliar threats | Slower, needs costlier hardware | More false alarms, harder to bypass than signatures alone |
| Hybrid | Sensitive data or essential services | Highest cost, no speed ranking given | More alerts and false alarms than signatures alone, harder to bypass than signatures alone |

Compare what each team can afford with the cost of a missed attack.

1. **Public catalog.** Activity varies sharply when popular books arrive. The link is busy and one analyst has little time for false alarms. Choose signatures for speed and manageable workload. Budget for updates and record the risk of missing something new.
2. **Scheduled display updates.** The traffic is regular, an unfamiliar attack is a concern and funding covers only one method. Choose anomaly detection. Establish a clean baseline and allow time to investigate departures. A cheaper signature system could miss the very behavior the library wants to find.
3. **Loan service.** Disclosure would expose private records, and an outage would halt lending. The budget covers both equipment and review staff. Choose hybrid detection for broader coverage. Plan for increased alert volume and operating costs.

Speed matters because the team cannot respond to a warning until it arrives. So does accuracy. Repeated false alarms take time away from real incidents and can lead to **alert fatigue**, when staff begin dismissing warnings without investigating. A missed attack can lead to disclosure, damage, disruption or destruction before anyone acts.

**Common confusion.** A false positive sends someone to investigate a harmless event. A false negative lets a real threat pass silently. The course ranks signatures as easiest to evade and gives no separate evasion ranking for anomaly and hybrid. That ranking alone cannot predict a count of misses. As the score example shows, moving the threshold can change the count.

**Key terms for selection**

- **Traffic volume** measures how much traffic passes. **Traffic consistency** describes how predictable network traffic is. **Sensitivity** concerns harm from exposure. **Criticality** measures dependence on an asset.
- **Signature-based detection** looks for known patterns. An **indicator of compromise (IoC)** is a clue to intrusion. A **signature database** stores known indicators for matching.
- **Anomaly-based detection** flags departures from a **baseline**, the normal pattern recorded on an **uncompromised system**, one free from unauthorized control. A **tolerance range** defines acceptable variation.
- **Hybrid detection** runs both kinds of check together, matching known signatures while also flagging departures from a baseline. A **novel attack** uses a previously unfamiliar approach.
- **Cost** includes purchase and operation. A **budget** limits available spending. **Hardware** is the physical equipment a detector needs.
- **Detection speed** describes how quickly activity is recognized. **Response time** measures the delay until action. **Investigation time** is the effort spent checking a case.
- **Alert volume** counts warnings. A **false positive** flags a benign event. **Alert fatigue** reduces attention after too many warnings.
- A **false negative** misses an actual threat. **Evasion** means escaping detection. To **bypass** a safeguard is to get past it.

### Worked example · Find the change in the logs [coverage: LO-3.5.E, EK-3.5.E.3, EK-3.5.E.4, EK-3.5.E.5, EK-3.5.E.6, EK-3.5.E.7]

Start with the desk's missing replies. The gateway's ARP history below uses only the last two pairs of each media access control address. Each shorthand represents a distinct full address. The first two rows agree with the equipment inventory.

| Time | Evidence | IP address | MAC ending |
| --- | --- | --- | --- |
| 09:00 | Gateway table | 10.42.20.14 | 20-14 |
| 09:00 | Gateway table | 10.42.20.31 | 20-31 |
| 09:06 | Observed ARP message | 10.42.20.14 | 20-31 |
| 09:07 | Gateway table | 10.42.20.14 | 20-31 |

1. Hold the desk's IP address fixed. At 09:06 a message claims a different address for it.
2. Read back up the last column. The newly claimed address already belongs to another device in the inventory.
3. Check whether the gateway accepted the claim. At 09:07 its table shows the change. This would explain misdirected replies. Suspect ARP poisoning and check for an approved equipment change before concluding that someone interfered.

![At 09:00 the gateway selects the desk’s address. After the 09:06 claim, the 09:07 table selects the other device for the desk’s IP. Onward forwarding remains unverified.](../assets/unit-3-arp-poisoning.svg)

**Which port accounts for the surge?** On a different day a switch reports that its table is full. Compare the total with the number of addresses learned on port 7, a jack intended for one computer.

| Time | Entries on port 7 | Total entries | Sample of incoming frames on port 7 |
| --- | --- | --- | --- |
| 14:00 | 1 | 31 | Ordinary volume, one source |
| 14:01 | 2,410 | 2,440 | Sudden burst, many different source addresses |
| 14:02 | 7,980 | 8,010 (full) | Burst continues, almost every source differs |

Subtract the port count from the total in each row. The other ports hold 30 entries throughout. The growth on one jack and the changing source addresses together point to **MAC flooding**. Check whether the learning limit from 3.3 is enabled there. The table alone cannot tell you which frames anyone copied.

**Where did the readers go?** These two one-hour windows come from the library's training network. Its approved record for `pinecross.test` points to the catalog at `10.42.40.9`. No change was scheduled.

| Window | Visits logged by catalog | Address returned for the name | Direct catalog health check |
| --- | --- | --- | --- |
| Monday, 09:00–10:00 | 420 | 10.42.40.9 | Passed |
| Tuesday, 09:00–10:00 | 84 | 10.42.60.21 | Passed |

Visits fell by 80% while the server still responded. **DNS poisoning** can be hard to spot because the real server may see no error at all. The unexpected answer strengthens the case for investigating the drop. Compare the stored record with the authoritative one and check for configuration mistakes. These records establish neither who changed the answer nor what happened to any passwords.

**Which device is the likely victim?** In a separate exercise, `10.42.30.255` is the visitors' broadcast address. The gateway forwards these broadcasts. Read both sides of the same second.

| Observation point | Time | Evidence |
| --- | --- | --- |
| Visitors | 11:20:03 | No ICMP echo requests to the broadcast address |
| Visitors | 11:20:04 | 4,000 ICMP echo requests to `10.42.30.255` claiming source `10.42.40.9` |
| Catalog | 11:20:04 | Many visitors' devices send echo replies to `10.42.40.9`. The catalog sent no matching requests. |

The apparent sender is the likely victim. The broadcast surge and unsolicited replies point to a **smurf attack**. Each device that answers adds traffic to the catalog's link. Check service availability to assess the damage.

**Which connections warrant review?** Read four independent extracts from the training network. A packet capture saves traffic for inspection. These summaries group packets observed on the sending side of the firewall by time and endpoints. They show what was attempted. Check the firewall log to see what passed. The exercise watchlist flags `10.42.60.18` as harmful. No network checks were authorized this morning, and the preview service uses TCP port 80.

| Time | Source | Destination | Protocol and destination port | Observation |
| --- | --- | --- | --- | --- |
| 10:02 | 10.42.20.14 | 10.42.60.18 | TCP 80 | One connection |
| 10:08 | 10.42.30.8 | 46 staff addresses | TCP, several ports | Brief probes across many devices |
| 10:16 | Visitor group | 10.42.40.9 | TCP 80 | 900 requests this minute, usually 30–50 |
| 10:21 | 10.42.20.9 | 10.42.40.8 | TCP 22 | Application record identifies a web preview request |

Read the destination against the watchlist first. Even one attempted contact in row one warrants review. Row two has the spread of a scan and lacks approval. Row three shows 18 times the usual upper limit of 50 requests per minute. Check for a popular event as well as disruption. In row four, the source and port fit the administration rule in 3.4, but the application record says web preview. The unexpected pairing is the clue a header check would miss.

**Key terms for traffic evidence**

- An **ARP message** requests or supplies a local address pairing. An **ARP table** stores pairings of IP addresses with local addresses, including on the default gateway. A **default gateway** is the router used when no more specific route applies.
- **ARP poisoning** introduces a false address pairing. A **duplicate MAC address** is the same local address appearing where distinct addresses are expected.
- A switch's **MAC address table** links addresses to ports. An **Ethernet frame** carries a local transmission. **MAC flooding** overwhelms a switch's address memory.
- **DNS poisoning** plants false name information. A **DNS record** is a stored fact about a name. A **traffic drop** is an unusual decrease in activity. A **traffic spike** is an unusual increase.
- A **smurf attack** directs many ICMP replies toward a victim. An **ICMP request** asks for a diagnostic response. A **broadcast address** addresses a whole local group.
- A **packet capture** is a saved traffic sample. A **malicious IP address** is one associated with harmful activity. A **network scan** surveys devices or services.
- A **port-application mismatch** occurs when the observed program uses a port inconsistent with the expected setup.

### Look beyond log files [coverage: LO-3.5.E, EK-3.5.E.1, EK-3.5.E.2]

Some evidence comes from the air. At scheduled intervals, compare nearby network names with the approved list. A near copy of a familiar name can signal an **evil twin**, a wireless network imitating a trusted one. Check the authorized equipment inventory. If the radio is unauthorized, trained staff can use readings from multiple locations to locate it and arrange for it to be switched off.

If every wireless device in one area loses service at once, investigate **jamming**. A frequency survey showing strong electromagnetic noise in the affected band confirms interference consistent with jamming. Check for accidental sources before assigning intent. If just one tablet fails while neighbors work, start with that device.

**Key terms for radio evidence**

- An **access point (AP)** connects wireless devices to a network. A **service set identifier (SSID)** is the exact sequence of characters that names a Wi-Fi network. An **evil twin** imitates a trusted network to attract users.
- **Signal triangulation** uses observations from several places to locate a transmitter. **Wireless range** is the area where a signal is usable.
- **Jamming** disrupts radio communication with interference. **Electromagnetic (EM) noise** is unwanted energy that can obscure a signal.

### Check yourself [coverage: LO-3.5.A, EK-3.5.A.3, EK-3.5.A.4, LO-3.5.B, EK-3.5.B.4, LO-3.5.C, EK-3.5.C.4, LO-3.5.D, EK-3.5.D.3, LO-3.5.E, EK-3.5.E.2, EK-3.5.E.3, EK-3.5.E.7]

1. One system blocks a protocol during an incident. Another links that event to failed lookups on the desk. Which of the three tools fits each job? Who decides whether to escalate?
2. Revisit the four scored events with a threshold of 70%, including equality. How many alerts, false positives and false negatives result?
3. The display network has regular traffic. Its budget covers either method alone but rules out hybrid. If attacks without a known signature are a concern, why accept extra investigation time?
4. In the 09:06 and 09:07 entries, what additional fact does the second entry establish?
5. A record shows only a connection to TCP port 22 on the preview server. What more would you need to claim an application mismatch?
6. All wireless devices fail in one room while wired machines work. What observation would support jamming, and what conclusion would still need evidence?

**Answers**

1. The NIPS can block a protocol. The SIEM connects evidence across sources. The analyst applies the response procedure to decide about escalation.
2. A and B alert. Both are harmful. C and D are harmless and quiet. There are two alerts, zero false positives and zero false negatives in this small set.
3. Anomaly detection can flag departures from a predictable baseline even without a known signature. When hybrid is unaffordable, that benefit can justify the extra false alarms.
4. The gateway actually stored the unexpected pairing. The earlier message shows only that someone advertised it.
5. Identify the application independently and compare its intended port with 22. The server also permits legitimate SSH administration on that port.
6. Strong noise on the frequencies used in the room supports interference. Establishing that someone deliberately caused it requires more evidence.

**Review · Course conventions and common usage**

| Topic | How to read the examples |
| --- | --- |
| 3.1 | Follow the gateway's ARP entry for the on-path example. Other hosts also keep ARP tables. “Broadcast mode” simplifies flooding of unknown destinations. Separate an opportunity to listen or collect credentials from evidence that anyone did. |
| 3.2 | Split and dual tunneling refer to one policy choice here. Hiding a network name can leave beacons active. Check WPS enrollment separately from the encryption protecting traffic. |
| 3.3 | This design pairs each VLAN with a subnet. The firewall enforces crossings, and the switch separately limits learned addresses. The screened subnet (DMZ) has more public exposure than the internal network. |
| 3.4 | Read dynamic filtering as stateful inspection. In the simplified rule lists, test the destination port and stop at the first match. Actual products have their own syntax. |
| 3.5 | Classify IPS intervention as corrective and IDS and SIEM alerts as detective. Detector comparisons are relative. Radio surveys also count as detection evidence. |
