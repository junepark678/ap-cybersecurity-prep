---
unit: 4
title: "Unit 4: Securing Devices"
topics: ["4.1", "4.2", "4.3", "4.4"]
---

# Unit 4: Securing Devices [coverage: LO-4.1.A, LO-4.1.B, LO-4.1.C, LO-4.1.D, LO-4.2.A, LO-4.2.B, LO-4.2.C, LO-4.2.D, LO-4.3.A, LO-4.3.B, LO-4.3.C, LO-4.3.D, LO-4.4.A, LO-4.4.B, LO-4.4.C, LO-4.4.D]

Units 1 to 3 looked at people, physical spaces and networks. This unit zooms in on the single device: the desktop on a desk, the server in a closet, the phone in a pocket and the small controller inside a machine. You will learn to say what kind of device you are looking at and what can go wrong with it (4.1), how devices check who is signing in and how attackers try to get around that check (4.2), which rules and tools protect a device (4.3), and how to read the evidence a device leaves behind when something goes wrong (4.4).

**How to use this guide.** Each topic opens with plain explanations, then works one example from start to finish, then lists the mix-ups students make most often. A key-terms list and a practice block close every topic. Try each **Check yourself** question before you read the **Answers and feedback** under it. Each heading names the learning objectives (LO) and essential knowledge statements (EK) it teaches, so you can find the part you need again.

**The running example.** Every example in this guide is invented. Pinecross Library is a small public library system. Mira Vale works at the main branch's circulation desk on a staff desktop called `desk-01`. The library's internal network uses addresses in `10.42.0.0/16`:

| Network | Addresses | What is on it |
|---|---|---|
| Staff desks, main branch | `10.42.10.0/24` | `desk-01` is `10.42.10.21` |
| Servers | `10.42.20.0/24` | catalog and circulation server `10.42.20.5`, IT management computer `10.42.20.9` |
| Patron Wi-Fi | `10.42.50.0/24` | visitors' phones and laptops |
| Guest devices and outside services | `10.42.60.0/24` | stands in for "somewhere outside the library" in this guide |

The staff web portal is `portal.pinecross.test`. Staff accounts on the portal are identified by four-digit staff numbers such as 4101.

## 4.1 Device Vulnerabilities and Attacks [coverage: LO-4.1.A, LO-4.1.B, LO-4.1.C, LO-4.1.D]

Before you can protect a device you need to know what it is, what could attack it, which of its weaknesses an attacker would use, and how much it would hurt if that happened. This topic builds those four steps in order.

### Kinds of computing devices [coverage: LO-4.1.A, EK-4.1.A.1, EK-4.1.A.2, EK-4.1.A.3, EK-4.1.A.4, EK-4.1.A.5]

Devices are sorted here by two things: what job the device does (its function) and what shape and power source it has (its form).

**Servers.** "Server" describes a role, not a box. Any computer that provides a service to other computers over a network is acting as a server. A laptop that shares a folder is serving files. In an organization, though, the word usually means a dedicated machine with far more processing power, memory and storage than a desktop, because it answers requests from many users at once. Three services you will meet often:

- DNS turns names such as `portal.pinecross.test` into the numeric addresses computers use.
- DHCP hands out addresses and network settings automatically when a device joins a network.
- FTP moves files between computers.

**Personal computers.** A personal computer serves one person at a time for everyday work and leisure: writing documents, designing graphics, browsing the web, making or watching media. Desktops, laptops and notebooks all belong here. Mira's `desk-01` is a personal computer even though several staff members take turns at it, because it serves one person at a time and is not providing services to the network.

**Handheld and mobile devices.** Phones, tablets and wearables such as smartwatches are smaller than personal computers and run on batteries. They go wherever their owner goes, which matters for security: they get lost, they join unfamiliar networks, and they are easy to pick up.

**Embedded computers.** An embedded computer is built into a larger machine to control it: the board inside a book-return sorter, the controller in a heating system, the chip in a microwave. It uses specialized instructions to talk to the parts it controls. Compared with the other categories it is usually slower, cheaper and has very little storage. That last point comes back in 4.4: many embedded devices have no room to run protective software at all.

**The Internet of Things (IoT).** When everyday equipment with an embedded controller is connected to a network, it is usually counted as part of the Internet of Things. The range is wide: vehicles, trains and aircraft systems; power substation breakers and water pumps; medical devices such as infusion pumps, insulin pumps, pacemakers and MRI scanners; and household items such as washing machines, coffee makers and thermostats. Connecting a device lets people manage it remotely, and it also lets attackers reach it remotely.

### Malware by behavior [coverage: LO-4.1.B, EK-4.1.B.1, EK-4.1.B.2, EK-4.1.B.3]

Malware is any software written to cause harm: to disrupt a system, or to give someone access they should not have. You recognize the type by what it does and how it spreads, not by its file name.

| Type | How it spreads or runs | What it does |
|---|---|---|
| Virus | Attached to a host file; it runs only when a person opens or runs that file | Whatever its author wrote; the defining feature is that it needs a human action to start |
| Worm | Copies itself from device to device on its own | Spreads without anyone opening anything |
| Trojan | Looks like useful or harmless software | Hides a harmful function inside the program the user chose to install |
| Remote access trojan (RAT) | Arrives like a trojan | Gives a remote attacker control of the device |
| Ransomware | Any of the above routes | Encrypts files and demands payment, usually promising a decryption key if the victim pays before a deadline |
| Spyware | Usually bundled or hidden | Watches what the user does and reports it |
| Keylogger | Software, or a small hardware device between keyboard and computer | Records keystrokes, which often include passwords |
| Logic bomb | Planted and left waiting | Does nothing until a condition is met, such as a date, a particular operating system version or a particular character set |
| Rootkit | Installed after an attacker gains deep access | Takes control of much of the operating system while hiding its own presence |

**Fileless malware** works without leaving a normal program file on the disk. It runs in memory (RAM) and borrows tools the operating system already has. Because there is no unusual file to find, a scan of files on the disk may miss it.

A single sample can fit more than one row. A trojan can deliver a keylogger, and ransomware can spread like a worm. When a question asks for a category, look for the behavior the question describes: "spread to every desk on the floor overnight with nobody clicking anything" points to a worm; "only ran after someone double-clicked the attachment" points to a virus.

### Weaknesses that open a device to attack [coverage: LO-4.1.C, EK-4.1.C.1, EK-4.1.C.2, EK-4.1.C.3, EK-4.1.C.4, EK-4.1.C.5, EK-4.1.C.6, EK-4.1.C.7]

A vulnerability is a weakness an attacker can use. These are the device weaknesses this unit covers, each with what an attacker gains.

- **Missing patches.** Once a flaw in an application or operating system is publicly known and fixed, every device that has not installed the fix is exposed to it. Depending on the flaw, an attacker may crash the device, watch what it does, change its services or hardware settings, or take it over and steal or destroy its data.
- **Weak sign-in requirements.** If the authentication rules allow short or common passwords, attackers can guess them. Weak rules also make social engineering easier, because a user who is talked into revealing a password gives away the only thing protecting the account.
- **Unprotected firmware settings.** The BIOS, or its modern replacement UEFI, is the firmware that starts the computer before the operating system loads. Its settings include privileged startup choices such as recovery mode and booting from an external drive. If anyone at the keyboard can change them, they can start the computer from their own drive and get around the protections on local accounts and passwords.
- **Autorun.** If the device automatically runs software from a USB drive or disc as soon as it is inserted, a malicious drive can infect it without the user choosing to run anything.
- **Open ports.** Every service listening for connections is a door. A service nobody needs is a door nobody watches.
- **Missing or wrong firewall rules.** A firewall that is turned off, or that has rules allowing too much, lets harmful traffic reach the device.
- **No anti-malware.** Without anti-malware software, malicious programs can run on the device without being detected or contained there.

### Rating device risk [coverage: LO-4.1.D, EK-4.1.D.1, EK-4.1.D.2, EK-4.1.D.3, EK-4.1.D.4]

Device risk combines two questions: how likely is the weakness to be exploited, and how bad would it be? The harm from a compromised device can include an attacker impersonating its user, controlling it remotely, encrypting its drive for ransom or wiping it so its data is lost. How severe that is depends on how important the device, its services and its data are.

This framework uses three tiers. Apply them from stated facts about exposure, likelihood and consequences.

| Tier | When it applies |
|---|---|
| High | Exploiting the weakness could expose sensitive information or disrupt operations the organization depends on. A server that holds sensitive data and is missing a fix for a known critical flaw is a typical case. |
| Moderate | Authentication is weak (for example a password alone, with no second factor), or the vulnerability is less likely to be exploited. |
| Low | Even if the weakness were exploited, little harm would follow. |

Write the rating down with its reason. A rating without a reason cannot be checked or revisited later.

### Worked example: rating three findings at Pinecross [coverage: LO-4.1.A, LO-4.1.C, LO-4.1.D, EK-4.1.A.1, EK-4.1.A.4, EK-4.1.A.5, EK-4.1.C.1, EK-4.1.C.2, EK-4.1.C.5, EK-4.1.D.1, EK-4.1.D.2, EK-4.1.D.3, EK-4.1.D.4]

The library's IT volunteer ran a review and found three weaknesses. For each one, first classify the device, then name the weakness, then rate it.

| Finding | Device and category | Weakness |
|---|---|---|
| F1 | Catalog and circulation server, `10.42.20.5` (server: it serves the catalog and patron records to every desk) | A security update fixing a known, critical flaw in its database software was released three weeks ago and is not installed |
| F2 | Book-return sorter controller (embedded computer, part of the IoT because staff manage it over the network) | Its remote management page asks only for a username and password; no second factor |
| F3 | A spare laptop that shows the events calendar on a lobby screen (personal computer) | A file-sharing service nobody uses is listening on an open port; the laptop holds no staff or patron data and is wiped and reloaded weekly |

**Reasoning.**

- **F1 is high.** The server holds patron names, addresses and borrowing history (sensitive data), and every branch depends on it to check books in and out (critical operations). The flaw is already known and publicly fixed, which makes it an easy target.
- **F2 is moderate.** The weakness is weak authentication: a stolen or guessed password is enough. An attacker who got in could jam or misroute returns, which disrupts one machine's job but does not expose patron data or stop circulation.
- **F3 is low.** The open port is a real exposure and should be closed, but if someone used it they would reach a laptop with nothing sensitive on it that is rebuilt every week. Little harm would follow.

The record the volunteer files looks like this:

| Finding | Likelihood | Impact | Rating | Reason |
|---|---|---|---|---|
| F1 | Likely: the flaw is public | Severe: sensitive data, every branch affected | High | Known critical flaw on a server holding patron records |
| F2 | Possible: needs the password | Limited to one machine's function | Moderate | Password-only access to a remotely managed device |
| F3 | Possible: the service is reachable | Minimal: no data, rebuilt weekly | Low | Exploitation would cause little harm |

Notice that the tier follows the consequences and the stated facts, not how alarming the weakness sounds. A different laptop with the same open port but holding staff records would rate higher.

### Common confusions in 4.1 [coverage: LO-4.1.A, LO-4.1.B, LO-4.1.D, EK-4.1.A.1, EK-4.1.A.4, EK-4.1.B.2, EK-4.1.B.3, EK-4.1.D.4]

- **Virus versus worm.** It is tempting to call every self-copying program a virus. In this course, a virus needs a person to open or run its host file; a worm spreads by itself. If no one did anything and it still spread, it is a worm.
- **Trojan versus RAT.** A trojan is defined by its disguise; a RAT is defined by what it gives the attacker (remote control). A RAT is a kind of trojan, but not every trojan offers remote control.
- **Server as a job versus server as a box.** Students sometimes think only rack-mounted machines are servers. Any computer providing a service over a network is acting as a server; enterprise servers are simply the powerful, dedicated version.
- **Fileless versus harmless.** "No file found on disk" does not mean "no malware." Fileless malware lives in memory and uses built-in tools.
- **Scary-sounding versus high risk.** A finding's tier comes from likelihood and impact, not from the name of the weakness. The framework's own low-risk illustration is an employee laptop with an old remote-login port open, which many practitioners would rate higher. On this exam, follow the framework's tiers and the facts given about consequences, and do not let the name of an exposed service decide the tier by itself.

### Key terms for 4.1 [coverage: LO-4.1.A, LO-4.1.B, LO-4.1.C, LO-4.1.D, EK-4.1.A.1, EK-4.1.A.2, EK-4.1.A.3, EK-4.1.A.4, EK-4.1.A.5, EK-4.1.B.1, EK-4.1.B.2, EK-4.1.B.3, EK-4.1.C.1, EK-4.1.C.2, EK-4.1.C.3, EK-4.1.C.4, EK-4.1.C.5, EK-4.1.C.6, EK-4.1.C.7, EK-4.1.D.1, EK-4.1.D.2, EK-4.1.D.3, EK-4.1.D.4]

- **server**: any computer providing a service to other computers over a network; in organizations, usually a powerful dedicated machine.
- **DNS**: the service that turns human-readable names into network addresses.
- **DHCP**: the service that automatically gives a joining device its address and network settings.
- **FTP**: a service for transferring files between computers.
- **personal computer**: a desktop, laptop or notebook used by one person at a time for everyday tasks.
- **handheld computer**: a computer small enough to hold and use in your hand, such as a phone.
- **mobile computer**: a battery-powered computer meant to travel with its user, such as a phone or tablet.
- **information appliance**: a small device built for a narrow set of information tasks, such as a smartwatch.
- **embedded computer**: a computer built into a machine to control it, usually slow, cheap and short on storage.
- **IoT**: the Internet of Things; everyday equipment whose embedded controllers are connected to a network.
- **malware**: software written to disrupt a system or give someone unauthorized access.
- **virus**: malware that runs only when someone opens or runs the file it is attached to.
- **worm**: malware that spreads from device to device on its own.
- **trojan**: malware disguised as useful or harmless software.
- **RAT**: remote access trojan; a trojan that hands an attacker remote control of the device.
- **ransomware**: malware that encrypts files and demands payment for the key.
- **spyware**: malware that watches the user and reports their activity.
- **keylogger**: software or a small hardware device that records keystrokes.
- **logic bomb**: malicious code that waits for a trigger condition, such as a date, before acting.
- **rootkit**: malware that takes deep control of the operating system and hides itself.
- **fileless malware**: malware that runs in memory and uses the system's own tools instead of a program file on disk.
- **RAM**: the computer's working memory, where running programs and their data live while the power is on.
- **patch**: a small software update that fixes a specific problem.
- **vulnerability**: a weakness that an attacker can use to cause harm.
- **authentication**: checking that someone is who they claim to be before letting them in.
- **BIOS**: the firmware that starts a computer and holds its startup settings before the operating system loads.
- **basic input output system (BIOS)**: the full name of the BIOS, the startup firmware described above.
- **UEFI**: the newer startup firmware that replaces the BIOS on most modern computers and does the same job.
- **unified extensible firmware interface (UEFI)**: the full name of UEFI.
- **autorun**: a setting that launches software from inserted removable media without the user choosing to.
- **open port**: a network port on which a service is listening, and therefore a way into the device.
- **firewall**: a control that allows or blocks traffic according to rules.
- **anti-malware**: software that detects, contains and removes malicious programs.
- **device risk**: the combination of how likely a device's weakness is to be used and how much harm would follow.
- **high risk**: exploitation could expose sensitive information or disrupt critical operations.
- **moderate risk**: authentication is weak, or the weakness is less likely to be exploited.
- **low risk**: exploitation would cause little harm.

### Practice for 4.1 [coverage: LO-4.1.A, LO-4.1.B, LO-4.1.C, LO-4.1.D]

**Check yourself**

1. A staff member's laptop shares a folder of event photos with the rest of the office. Which device category describes the laptop's role while it shares the folder, and why?
2. Overnight, every computer in the branch office became infected. Logs show that no one was signed in, and no file was opened. Which malware type does this behavior point to, and which single fact decided it?
3. A smart thermostat in the meeting room is on the staff network. Name its device category and explain why it is unlikely to run anti-malware software.
4. Someone at the keyboard of `desk-01` changes the startup settings so the computer starts from a USB drive. Which weakness made this possible, and what can they now get around?
5. The circulation server and the lobby calendar laptop both have an unused service listening on an open port. Explain why the same weakness can earn different risk tiers on these two devices.
6. A program sat quietly on a staff desktop for months and erased the payroll folder on the first day of the new fiscal year. Name the malware type.

**Answers and feedback**

1. It is acting as a server, because it is providing a file-sharing service to other computers over the network. Its form is still a personal computer; "server" names the job it is doing. If you answered only "personal computer," you described its form but missed the question about its role.
2. A worm. The deciding fact is that it spread with no one opening a file or running anything. A virus would have needed someone to open or run its host file.
3. It is an embedded computer and part of the IoT. Embedded controllers are usually slow and have very little storage, so most cannot run protective software on the device itself. Protection has to come from elsewhere, such as network rules or changing its default sign-in.
4. Unprotected BIOS or UEFI settings. With external boot allowed, the person can start the computer from their own drive and get around the operating system's account and password protections. Locking the firmware settings and disabling external boot closes this gap.
5. Risk is likelihood combined with impact. On the circulation server, using that service could expose patron records and stop check-outs at every branch, so the impact is severe. On the calendar laptop, which holds nothing sensitive, little harm would follow. Same weakness, different consequences, different tier.
6. A logic bomb. It waited for a trigger condition (a date) before doing anything.

## 4.2 Authentication [coverage: LO-4.2.A, LO-4.2.B, LO-4.2.C, LO-4.2.D]

Authentication is how a device decides whether you are who you claim to be. This topic covers how passwords are stored safely (hashing and salt), how attackers try to get past passwords, which kinds of evidence a system can ask for, and which policy settings make guessing harder.

### Hash functions and their properties [coverage: LO-4.2.A, EK-4.2.A.1, EK-4.2.A.2, EK-4.2.A.3, EK-4.2.A.4]

A **cryptographic hash function** (also called a **message digest function**) takes input of any size, runs it through a fixed series of steps, and produces an output of a set size. That output has several names: the **hash**, the **checksum** or the **message digest**. Common hash functions include MD5, SHA-1, SHA-256, SHA-512, NTHash and RIPEMD-160. The SHA family (Secure Hash Algorithm) is the one you will see most.

| Function | Output size | Written as hexadecimal | Status for security use |
|---|---|---|---|
| MD5 | 128 bits | 32 characters | Deprecated |
| SHA-1 | 160 bits | 40 characters | Deprecated |
| RIPEMD-160 | 160 bits | 40 characters | |
| NTHash | 128 bits | 32 characters | |
| SHA-256 | 256 bits | 64 characters | Current |
| SHA-512 | 512 bits | 128 characters | Current |

Four properties make a hash function useful:

- **Repeatable.** The same input always produces the same digest, on any computer, at any time.
- **Fixed length.** A given function always produces a digest of the same size, whether the input is one letter or a whole film.
- **Collision resistant.** It should be impractical to find two different inputs that produce the same digest.
- **Pre-image resistant.** Given only a digest, it should be impractical to work backward to an input that produces it.

**Collisions must exist.** An n-bit digest has exactly 2^n possible values, but there are far more possible inputs than that. So some different inputs must share a digest. Picture a toy hash with a 4-bit output: it has only 2^4 = 16 possible digests, so if you hash 17 different files, at least two of them must share one. Real functions have so many possible outputs (2^256 for SHA-256) that finding a collision by chance is hopeless. Collision resistance means no one can find one on purpose either.

**Deprecated functions.** MD5 and SHA-1 still produce digests, but researchers have found efficient ways to create collisions for both. That breaks the guarantee that matching digests mean matching content, so both are deprecated for security use.

The following example hashes an empty file twice with two functions. The example tools can create only empty files, which is useful here: even zero bytes of input give a digest of the full length.

```sh runnable
touch blank
sha256sum blank
shasum -a 512 blank
```

```text expected-output
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  blank
cf83e1357eefb8bdf1542850d66d8007d620e4050b5715dc83f4a921d36ce9ce47d0d13c5d85f2b0ff8318d2877eec2f63b931bd47417a81a538327af927da3e  blank
```

Count the characters: 64 for SHA-256 (256 bits) and 128 for SHA-512 (512 bits), even though the input was empty. Run the commands again on any computer and you get the same two lines, which shows the digest is repeatable.

### Why systems store password hashes [coverage: LO-4.2.A, EK-4.2.A.5, EK-4.2.A.6]

A system that stores passwords as plain text hands every password to anyone who copies its database. Instead, a well-built system stores a **password hash**. When you sign in, it hashes what you typed and compares that digest with the stored one. If they match, you typed the right password. The system never needs to keep the password itself.

Hashing alone has a weakness: two people with the same password would have the same stored digest, so a thief could see which accounts share a password. A **salt** fixes this. The system generates random bits for each account, combines them with the password before hashing, and stores the salt alongside the digest. Identical passwords now produce different stored digests.

![Two accounts with the same password and different salts produce unrelated stored digests](../assets/unit-4-salted-hashing.svg)

Here are real SHA-256 digests (first 16 hexadecimal characters shown) for two Pinecross staff accounts that both chose `tulip2026`:

| Account | Salt | Hashed text | Stored digest begins |
|---|---|---|---|
| Account A | `9f3a1c` | `9f3a1ctulip2026` | `4cd15f6b9e873a48` |
| Account B | `b72e05` | `b72e05tulip2026` | `f3c7649d46fb02a1` |
| No salt (for comparison) | none | `tulip2026` | `c3c80c62b2ff7d71` |

At sign-in, the system reads Account A's salt, puts it in front of whatever the user typed, hashes the result and compares. The salt is not secret; its job is to make each stored digest unique.

### What makes password attacks possible [coverage: LO-4.2.B, EK-4.2.B.1, EK-4.2.B.2, EK-4.2.B.3, EK-4.2.B.4, EK-4.2.B.5, EK-4.2.B.6, EK-4.2.B.7]

**One stolen password can be enough.** If an account is protected by a password and nothing else, whoever holds the password has every permission the real user has. Multifactor authentication (MFA) is the main safeguard against this.

**Online versus offline.** This is the most important distinction in the topic.

- An **online password attack** sends each guess to the real sign-in service. The service can count failures, slow the attacker down, lock the account and record every attempt.
- An **offline password attack** happens after the attacker has stolen a copy of the stored hashes. They hash guesses on their own computer and compare. The service never sees a single guess, so it cannot rate-limit, lock out or log anything.

![Online guesses pass through the sign-in service, which can lock and log; offline guesses happen on the attacker's own computer](../assets/unit-4-online-offline.svg)

**Attacks that rely on human habits.**

- **Credential reuse.** People use the same password, or a small variation, on many services. When one service is breached and its credentials are posted publicly or sold, every other account using that password is exposed too. An attacker targeting a particular person often starts by trying that person's leaked credentials.
- **Password spraying.** The attacker picks one or a few commonly used passwords and tries them against many different accounts. Trying only one guess per account at a time keeps each account under the lockout limit.
- **Credential stuffing.** The attacker submits credentials that are already known: pairs stolen from breaches, and, in this framework, the factory default sign-ins that many switches, routers and IoT devices ship with (default credentials).

**Guessing against stolen hashes.**

- A **dictionary attack** only tries candidates from a word list: common passwords, words and familiar patterns.
- A **brute force** attack tries every possible candidate in the space (every combination of the allowed characters up to some length). It is guaranteed to finish but can take an enormous time.
- A **rainbow table** is a precomputed index of passwords and their digests, organized by digest. With a stolen unsalted digest, the attacker looks up the digest and reads off the password, skipping the hashing step.

Both dictionary and brute-force attacks are placed under offline attacks in this framework: the attacker hashes each candidate and compares it with the stolen digest. A rainbow table also works from a stolen copy of the database.

**Why salt defeats a rainbow table.** A rainbow table built for unsalted SHA-256 would contain the entry `c3c80c62b2ff7d71...` for `tulip2026`. Account A's stored digest is `4cd15f6b9e873a48...`, which appears nowhere in that table, because the table was not built with Account A's salt. To use precomputation against salted digests, the attacker would need a separate table for every salt. The framework states salt's role directly as separating identical passwords; defeating precomputed tables follows from that.

### Kinds of authentication evidence [coverage: LO-4.2.C, EK-4.2.C.1, EK-4.2.C.2, EK-4.2.C.3, EK-4.2.C.4, EK-4.2.C.5, EK-4.2.C.6]

Authentication confirms identity before granting access. The evidence a person presents is called a **factor**. This framework groups factors into four kinds:

| Factor | What it is | Examples | Strength depends on |
|---|---|---|---|
| Knowledge | Something you know | Password, PIN, answer to a security question you set up earlier | How hard it is to guess (which also tends to make it harder to remember) |
| Possession | Something you individually hold | Staff access card, bank card, phone, authentication token | How hard the item is to steal or copy |
| Biometric | A physical trait of your body | Fingerprint, palm print, face, iris or retina pattern, voice | How hard the trait is to imitate |
| Location | Where you are signing in from | Connected Wi-Fi network, GPS position, device time zone, IP address | Whether the rule's location signal is trustworthy |

**Multifactor authentication (MFA)** requires at least two *different kinds* of factor. The kind is what counts, not the number of checks.

| Sign-in requires | Factor kinds involved | MFA? |
|---|---|---|
| Password, then a 6-digit PIN | Knowledge + knowledge | No: two checks of one factor |
| Password, then answer a security question | Knowledge + knowledge | No: two checks of one factor |
| Password, then approve a prompt on the staff member's registered phone | Knowledge + possession | Yes |
| Tap staff access card, then fingerprint | Possession + biometric | Yes |
| Password, accepted only from the staff Wi-Fi network | Knowledge + location | Yes, in this framework |
| Fingerprint on two different readers | Biometric + biometric | No: two checks of one factor |

Asking for more of the same kind of factor makes guessing take longer, but one kind of theft can still beat it: a person who watches Mira type her password can also watch her type her PIN. Different kinds of factor need different kinds of theft.

### Sign-in policy settings [coverage: LO-4.2.D, EK-4.2.D.1, EK-4.2.D.2, EK-4.2.D.3, EK-4.2.D.4, EK-4.2.D.5]

Most operating systems let an administrator set a local sign-in policy. Five settings matter for this unit:

- **Password complexity.** Requires at least one character from each chosen class: uppercase A–Z, lowercase a–z, digits 0–9, symbols. Each extra class makes the pool of possible passwords bigger.
- **Minimum password length.** The shortest password the system accepts. Longer passwords, and passwords drawing on more kinds of character, take longer to crack.
- **Maximum password age.** Forces a change after a set time, commonly 90 or 120 days. Changing a password that has been exposed cuts off whoever had it. However, some standards advise against forced time-based changes, because people tend to pick a predictable next password (`Spring2026!` becomes `Summer2026!`). When a question involves rotation, check which view it states.
- **Password history.** The system remembers the hashes of the last several passwords, often 5–10 stored hashes, and refuses a new password that matches one of them. This stops people from switching back to an old password right after a forced change.
- **Account lockout.** After a set number of failed attempts, commonly 3–5 invalid login attempts, the account is locked for a configurable time. This limits how many online guesses an attacker can make.

**How length and character classes change guessing time.** Assume, just for comparison, an offline attacker who can test ten billion candidates per second. The time to try every candidate:

| Password rule | Possible passwords | Time to try them all |
|---|---|---|
| 4-digit PIN | 10,000 | instant |
| 8 lowercase letters | about 2.1 × 10^11 | about 21 seconds |
| 8 characters, each any of 62 (upper, lower, digits) | about 2.2 × 10^14 | about 6 hours |
| 8 characters, each any of 94 (all four classes) | about 6.1 × 10^15 | about 7 days |
| 12 lowercase letters | about 9.5 × 10^16 | about 110 days |
| 12 characters, each any of 94 (all four classes) | about 4.8 × 10^23 | about 1.5 million years |

Two lessons come out of this table. First, length grows the space faster than complexity does: 12 lowercase letters beats 8 characters drawn from all four classes. Second, these times only apply to brute force. A password such as `Summer2026!` meets a four-class rule but is on every dictionary list, so a dictionary attack finds it almost immediately. That is why password policies also bar dictionary words.

### Worked example: tightening desk-01's sign-in policy [coverage: LO-4.2.B, LO-4.2.C, LO-4.2.D, EK-4.2.B.1, EK-4.2.B.2, EK-4.2.C.2, EK-4.2.C.3, EK-4.2.C.6, EK-4.2.D.1, EK-4.2.D.2, EK-4.2.D.3, EK-4.2.D.4, EK-4.2.D.5]

The IT volunteer opens the local sign-in policy on `desk-01` and finds:

| Setting | Current value |
|---|---|
| Minimum password length | 6 |
| Complexity | Off |
| Maximum password age | Never |
| Password history | 0 |
| Account lockout threshold | 0 (never lock) |
| Sign-in factors | Password only |

**Step 1: what is the danger?** Six characters with no complexity rule allows passwords like `tulips`. The lockout threshold of 0 means an online attacker can guess forever. A password alone means one stolen password gives full access (EK 4.2.B.1).

**Step 2: choose new values and give a reason for each.**

| Setting | New value | Reason |
|---|---|---|
| Minimum password length | 12 | Length grows the guessing space fastest |
| Complexity | At least three of the four classes | Widens each character's choices |
| Account lockout threshold | 5 failed attempts, lock for 15 minutes | Within the common 3–5 range; stops endless online guessing without locking staff out over one typo |
| Password history | 8 | Within the common 5–10 range; blocks switching straight back to an old password |
| Maximum password age | No forced schedule; change immediately on any sign of exposure | The library follows the view that forced rotation leads to predictable passwords. A library following the other view would pick 90 or 120 days |
| Sign-in factors | Password plus the staff access card at the desk's card reader | Knowledge plus possession: a different kind of factor, so this is MFA |

**Step 3: check the factor choice.** The volunteer first considered "password plus a second PIN." That is two knowledge factors, so it is not MFA. The access card is something Mira holds, a different kind of factor, so it qualifies.

**Step 4: what this does not fix.** Lockout only limits online guessing. If someone stole the stored hash file from `desk-01`, lockout would do nothing, because the guessing would happen offline. Strong length and salting are what slow down that attacker.

### Common confusions in 4.2 [coverage: LO-4.2.A, LO-4.2.B, LO-4.2.C, LO-4.2.D, EK-4.2.A.3, EK-4.2.A.5, EK-4.2.A.6, EK-4.2.B.2, EK-4.2.B.4, EK-4.2.B.5, EK-4.2.B.7, EK-4.2.C.5, EK-4.2.C.6, EK-4.2.D.3, EK-4.2.D.5]

- **Hashing versus encryption.** Encryption is meant to be reversed with a key. A hash is meant never to be reversed (pre-image resistance). Systems store password hashes precisely because no one, including the system, can turn them back into passwords.
- **More checks versus more kinds of factor.** Password plus PIN is two checks but one kind of factor, so it is not MFA. MFA needs two different kinds.
- **Location as a factor.** Many sources treat location only as a condition attached to a sign-in rule. In this framework, location is its own authentication factor, alongside knowledge, possession and biometric. Use the framework's classification on the exam.
- **Credential stuffing versus password spraying.** Stuffing uses specific credentials that are already known (stolen pairs, and in this framework, factory default sign-ins). Spraying uses a common password guessed across many accounts. In common usage, "credential stuffing" usually means only reusing breached username and password pairs; this framework also files attempts with default credentials under it.
- **Online versus offline lockout.** Account lockout and authentication logs only help against online attempts. Against stolen hashes, nothing reaches the service.
- **Brute force online versus offline.** In everyday usage, "brute force" often also describes rapid guessing at a live sign-in page. This framework describes dictionary and brute-force attacks as offline: candidates are hashed and compared with a stolen digest. Repeated guessing at a live service is described here as online guessing, and the log patterns for it are in 4.4.
- **Salt versus secret.** A salt is stored right next to the digest and is not a secret. It works by making each account's digest unique, not by being hidden.
- **Forced rotation.** The framework gives 90 or 120 days as common values and also notes that some standards discourage forced changes. Neither is "the" answer without a stated policy view.

### Key terms for 4.2 [coverage: LO-4.2.A, LO-4.2.B, LO-4.2.C, LO-4.2.D, EK-4.2.A.1, EK-4.2.A.2, EK-4.2.A.3, EK-4.2.A.4, EK-4.2.A.5, EK-4.2.A.6, EK-4.2.B.1, EK-4.2.B.2, EK-4.2.B.3, EK-4.2.B.4, EK-4.2.B.5, EK-4.2.B.6, EK-4.2.B.7, EK-4.2.C.1, EK-4.2.C.2, EK-4.2.C.3, EK-4.2.C.4, EK-4.2.C.5, EK-4.2.C.6, EK-4.2.D.1, EK-4.2.D.2, EK-4.2.D.3, EK-4.2.D.4, EK-4.2.D.5]

- **message digest function**: another name for a cryptographic hash function: fixed steps turning any input into a fixed-size output.
- **hash output**: the fixed-size value a hash function produces.
- **checksum**: another name for the hash output, often used when checking that data has not changed.
- **message digest**: another name for the hash output.
- **Secure Hash Algorithm (SHA)**: a family of hash functions that includes SHA-1, SHA-256 and SHA-512.
- **MD5**: an older hash function with a 128-bit output; deprecated because collisions can be produced efficiently.
- **SHA-1**: an older SHA function with a 160-bit output; deprecated for the same reason.
- **SHA-256**: a SHA function with a 256-bit output (64 hexadecimal characters).
- **SHA-512**: a SHA function with a 512-bit output (128 hexadecimal characters).
- **NTHash**: a 128-bit hash function used to store passwords on some operating systems.
- **RIPEMD-160**: a hash function with a 160-bit output.
- **collision**: two different inputs that produce the same digest.
- **collision resistant**: describes a hash function for which finding a collision on purpose is impractical.
- **pre-image resistance**: the property that a digest cannot practically be worked back to an input.
- **repeatable**: the same input always gives the same digest.
- **fixed length**: a given hash function's output is always the same size.
- **deprecated**: officially discouraged for new or security use because a better or safer option exists.
- **password hash**: the digest a system stores in place of a password and compares at each sign-in.
- **salt**: random bits added to each password before hashing so identical passwords get different stored digests.
- **MFA**: multifactor authentication; sign-in that requires at least two different kinds of factor.
- **online password attack**: guessing by sending each attempt to the real sign-in service.
- **offline password attack**: guessing against a stolen copy of the stored hashes, away from the service.
- **credential reuse**: using the same or a similar password on more than one service.
- **password spraying**: trying one or a few common passwords across many accounts.
- **credential stuffing**: trying credentials that are already known, such as stolen pairs or, in this framework, factory defaults.
- **default credentials**: the sign-in name and password a device ships with from the factory.
- **dictionary attack**: offline guessing that only tries candidates from a word list.
- **brute force**: guessing that tries every possible candidate in the space.
- **rainbow table**: a precomputed index of digests and the passwords that produce them, used to look up unsalted hashes.
- **knowledge factor**: evidence you know, such as a password, PIN or security answer.
- **PIN**: a short numeric code you know; a knowledge factor.
- **possession factor**: evidence you individually hold, such as an access card, phone or token.
- **biometric factor**: evidence from a trait of your body, such as a fingerprint or face.
- **location factor**: evidence about where the sign-in comes from, used to grant or deny access.
- **Wi-Fi**: wireless local networking; the network a device has joined can serve as a location signal.
- **GPS**: satellite positioning that reports a device's physical location.
- **IP address**: the numeric network address of a device; it can hint at where a connection comes from.
- **time zone**: the local clock setting of a device, which can suggest the region it is in.
- **password complexity**: a rule requiring characters from several classes (upper, lower, digit, symbol).
- **minimum password length**: the shortest password the system accepts.
- **maximum password age**: the longest a password may be used before a change is required.
- **90 or 120 days**: common values for a maximum password age.
- **password history**: a record of previous password hashes used to block reusing them.
- **5–10 stored hashes**: the usual size of a password history.
- **account lockout**: temporarily blocking an account after too many failed sign-ins.
- **3–5 invalid login attempts**: the usual number of failures that triggers a lockout.

### Practice for 4.2 [coverage: LO-4.2.A, LO-4.2.B, LO-4.2.C, LO-4.2.D]

**Check yourself**

1. A volunteer hashes a 2-gigabyte video and a three-letter word with SHA-256. Compare the lengths of the two digests and name the property that explains it.
2. A copy of the staff portal's password database is found on a public file share. The portal stored SHA-256 digests with no salt. Name two things an attacker can learn quickly from that copy that they could not learn if each account had a unique salt.
3. The portal's authentication log shows no failed sign-ins all week, yet several staff passwords were cracked. Explain how both can be true.
4. Classify each sign-in as MFA or not MFA, and name the factor kinds: (a) password plus a code shown on a physical token the staff member carries; (b) a PIN plus an answer to "What was your first library card number?"; (c) an access card plus a face scan.
5. A policy sets the lockout threshold to 4 failed attempts. Which attack does this limit, and which attack from question 3 does it not limit at all?
6. Why is a 14-character password made only of lowercase letters likely to hold up longer against brute force than an 8-character password using all four character classes?

**Answers and feedback**

1. Both digests are exactly 256 bits (64 hexadecimal characters). That is the fixed-length property: the input size never changes the output size.
2. First, which accounts share a password, because identical passwords produce identical unsalted digests. Second, which common passwords are in use, because the attacker can match digests against a rainbow table or a list of precomputed common-password digests. With unique salts, identical passwords look different and precomputed tables do not match.
3. The cracking was an offline attack against the stolen hashes. Guessing happened on the attacker's computer, so nothing reached the portal and nothing was logged. Authentication logs only show online attempts.
4. (a) MFA: knowledge plus possession. (b) Not MFA: two knowledge factors. (c) MFA: possession plus biometric. If you marked (b) as MFA because there were two questions, remember that MFA counts kinds of factor, not number of checks.
5. It limits online guessing against a single account, such as repeated tries at Mira's password. It does nothing against offline cracking of a stolen hash file. (It also does little against password spraying, which tries each account only once or twice.)
6. Count the possibilities. 26^14 is about 6.5 × 10^19, while 94^8 is about 6.1 × 10^15, so the longer lowercase password has roughly ten thousand times as many candidates. Length increases the exponent; complexity only increases the base. (If the 14 letters form a common phrase, a dictionary attack could still find it, so length alone is not the whole story.)

## 4.3 Protecting Devices [coverage: LO-4.3.A, LO-4.3.B, LO-4.3.C, LO-4.3.D]

Protection comes in two forms: written rules that tell people how to use devices (policies), and technical tools that enforce protection on the device itself (anti-malware, updates and host firewalls).

### Policies for secure device use [coverage: LO-4.3.A, EK-4.3.A.1, EK-4.3.A.2, EK-4.3.A.3]

A policy is a written rule the organization expects people to follow. Three policies govern how staff use devices.

- **Acceptable use policy.** Sets what people may and may not do with the organization's devices. It can block certain websites, ban personal external storage, list approved peripherals (a barcode scanner or receipt printer) and require that software updates be installed.
- **Password policy.** Sets the minimum and maximum password length, how long a password may be used, whether old passwords may be reused, whether dictionary words are allowed and which character classes are required. It can also recommend a secure password manager instead of writing passwords down.
- **Software installation policy.** Restricts what users may install themselves, publishes a list of approved programs, and gives people a way to request software they need for their work.

Policies only describe expected behavior. A policy that bans USB storage does not stop someone from plugging a drive in; it gives the organization a standard to check devices against and to act on when they fall short.

### Anti-malware: signatures and quarantine [coverage: LO-4.3.B, EK-4.3.B.1, EK-4.3.B.2]

Anti-malware software (also called antivirus) finds malicious files and deals with them. It recognizes known malware by its **signature**: a telltale feature, such as a distinctive sequence of bytes or the file's hash, that identifies a specific piece of malware.

The software scans local files on a schedule and compares them against its signature database. When a file matches, it moves the file into **quarantine**, an isolated holding area where the file cannot run or be opened, and can then remove it. Quarantine first, delete later, gives staff a chance to restore a file that was flagged by mistake.

Because it depends on a database of known signatures, anti-malware is only as current as its last signature update.

### Software updates and patches [coverage: LO-4.3.C, EK-4.3.C.1, EK-4.3.C.2]

When someone discovers a vulnerability in an operating system or application, the vendor or maintainer can write a fix and send it out as an update. A **patch** is a small update that fixes one specific problem.

Keeping software up to date closes flaws that the maintainers have already fixed. Once a fix is published, the flaw it addresses becomes widely known, so a device that has not installed the fix is an easy, well-documented target. Updating removes that exposure.

### Host-based firewall rules [coverage: LO-4.3.D, EK-4.3.D.1, EK-4.3.D.2, EK-4.3.D.3, EK-4.3.D.4]

A **host-based firewall** runs on one device and controls the traffic going into and out of that device only. It adds protection even when the network around it cannot be trusted, for example when another device on the same network has already been compromised.

The firewall keeps an **access control list (ACL)**: a numbered list of rules. It checks each connection against the rules in order and applies the **first match**. It stops reading as soon as one rule matches, so the order of rules decides the result. A rule can match on:

- source or destination IP address;
- source or destination port;
- service (such as file transfer or remote login);
- protocol (such as TCP or UDP);
- application (the program making the connection).

**Outbound filtering** matters too. Blocking outgoing connections the device has no reason to make can limit data loss, for example by blocking unauthorized file transfers over FTP. As a general rule, block ports and services the device does not need.

![A four-rule list where an outbound FTP connection skips rules 1 and 2, matches rule 3 and is blocked, so rule 4 is never read](../assets/unit-4-first-match.svg)

The framework does not say what a host firewall does when no rule matches. The worked example below ends with a rule that matches everything, so every connection gets a stated answer. On the exam, do not assume a default action unless one is given.

### Worked example: desk-01 against the library's device policy [coverage: LO-4.3.A, LO-4.3.B, LO-4.3.C, LO-4.3.D, EK-4.3.A.1, EK-4.3.A.2, EK-4.3.A.3, EK-4.3.B.1, EK-4.3.C.2, EK-4.3.D.2, EK-4.3.D.3, EK-4.3.D.4, EK-4.1.C.4]

This example compares evidence collected from a device with the organization's stated policy.

**The stated policy.** Pinecross Library's device policy for staff computers says:

- P1 (acceptable use): Personal USB storage may not be connected. Approved peripherals are the barcode scanner and the receipt printer. Security updates must be installed within 7 days of release.
- P2 (software installation): Staff may not install software. Approved programs are the catalog client, the office suite and the barcode scanner driver. Requests for other software go to IT.
- P3 (password): Passwords are at least 12 characters, may not be dictionary words and may not be written down. The library provides a password manager.
- P4 (host firewall): Remote login is allowed only from the IT management computer. File transfers out of the desk are blocked.

**The host evidence.** On March 5 the IT volunteer collected this from `desk-01`:

| Item | Finding |
|---|---|
| E1 | Installed programs: catalog client, office suite, barcode scanner driver, and a video converter installed March 1 by mvale |
| E2 | Device history: a USB storage drive labelled PERSONAL was connected March 1 |
| E3 | Connected peripherals: barcode scanner, receipt printer |
| E4 | A security update released February 20 is not installed |
| E5 | A text file named `passwords.txt` on the desktop |
| E6 | Anti-malware signature database last updated February 28; last scan March 3, no detections |
| E7 | Removable media autorun is turned on |

**The host firewall rules** (in the order the firewall reads them):

```text
1 Allow 10.42.20.9 10.42.10.21 Inbound 22 SSH
2 Deny ANY 10.42.10.21 Inbound 22 SSH
3 Allow 10.42.10.21 10.42.20.5 Outbound 443 HTTPS
4 Allow 10.42.10.21 ANY Outbound ALL ANY
5 Deny 10.42.10.21 ANY Outbound 21 FTP
6 Deny ANY 10.42.10.21 Inbound ALL ANY
```

**Comparing evidence with policy.**

| Evidence | Policy | Verdict |
|---|---|---|
| E1 video converter | P2 bans self-installed software not on the approved list | Violation. Remove it; if it is needed for work, request it through IT |
| E2 USB drive | P1 bans personal USB storage | Violation |
| E3 scanner and printer | P1 lists both as approved | Complies |
| E4 update 13 days old | P1 requires updates within 7 days | Violation, and a live exposure to a known flaw |
| E5 written passwords | P3 bans writing passwords down | Violation. Move them into the password manager, then change each one |
| E6 signatures 5 days old | No policy covers signature age | Not a violation as written. Stale signatures miss newer malware, so add an update rule |
| E7 autorun on | No policy covers it | Not a violation as written, but it is a device weakness (4.1). Combined with E2, it means a drive could have run software on insertion. Recommend turning autorun off and adding it to P1 |

**Tracing the firewall against P4.** Apply first match to each connection:

| Connection | Rules checked | First match | Result |
|---|---|---|---|
| Inbound remote login (port 22) from the IT management computer `10.42.20.9` | 1 | 1 | Allowed |
| Inbound remote login (port 22) from patron Wi-Fi `10.42.50.77` | 1, 2 | 2 | Blocked |
| Outbound web (port 443) to the catalog server `10.42.20.5` | 1, 2, 3 | 3 | Allowed |
| Outbound FTP (port 21) to `10.42.60.14` | 1, 2, 3, 4 | 4 | **Allowed** |
| Inbound port 8080 from another desk, `10.42.10.35` | 1 to 6 | 6 | Blocked |

The fourth row breaks P4. Rule 5 was written to block outgoing FTP, but rule 4 above it allows all outbound traffic and matches first, so rule 5 is never reached. **The fix** is to move the FTP deny above the general allow, so the list reads 1, 2, 3, then Deny outbound 21, then Allow outbound ALL, then Deny inbound ALL. Re-trace the FTP row: rules 1 to 3 do not match, the new rule 4 does, and the transfer is blocked. The other rows give the same results as before.

### Common confusions in 4.3 [coverage: LO-4.3.A, LO-4.3.B, LO-4.3.C, LO-4.3.D, EK-4.3.A.1, EK-4.3.B.1, EK-4.3.B.2, EK-4.3.C.1, EK-4.3.D.1, EK-4.3.D.2]

- **Best match versus first match.** Students often pick the most specific rule. A host firewall does not look for the best rule; it applies the first rule in the list that matches. A broad rule high in the list overrides a precise rule below it.
- **Policy versus technical control.** A policy states what people must do; a technical control makes the device do it. "Staff may not install software" is policy. Removing installation rights from staff accounts enforces it.
- **Antivirus versus anti-malware.** Some people use "antivirus" only for tools that catch viruses. In this framework the two names mean the same thing: software that detects, quarantines and removes malicious files of any type.
- **Quarantine versus deletion.** Quarantine isolates a file so it cannot run; removal deletes it. Quarantine comes first and is reversible.
- **Patch versus update.** In everyday speech "patch" often means any security update. Here a patch is specifically a small update; "update" is the broader word.
- **Host-based versus network firewall.** A host-based firewall protects only the device it runs on, and it keeps protecting that device even if the rest of the network is compromised.

### Key terms for 4.3 [coverage: LO-4.3.A, LO-4.3.B, LO-4.3.C, LO-4.3.D, EK-4.3.A.1, EK-4.3.A.2, EK-4.3.A.3, EK-4.3.B.1, EK-4.3.B.2, EK-4.3.C.1, EK-4.3.C.2, EK-4.3.D.1, EK-4.3.D.2, EK-4.3.D.3, EK-4.3.D.4]

- **acceptable use policy**: the rules for what people may and may not do with the organization's devices.
- **password policy**: the rules for how passwords are formed, how long they last and how they are kept.
- **software installation policy**: the rules for who may install software, which programs are approved and how to request others.
- **quarantine**: an isolated holding area where a suspicious file cannot run.
- **antivirus**: another name, in this framework, for anti-malware software.
- **signature**: a telltale feature that identifies a known piece of malware.
- **patch**: a small update that fixes a specific flaw.
- **software update**: a new version of an operating system or application, often fixing known vulnerabilities.
- **host-based firewall**: a firewall running on a single device that controls that device's incoming and outgoing traffic.
- **ACL**: access control list; an ordered list of allow and deny rules.
- **first match**: the rule-processing method where the first rule that matches a connection decides its fate.
- **outbound filtering**: firewall rules that control traffic leaving the device.
- **IP address**: the numeric network address a firewall rule can match as a source or destination.
- **port**: a number that identifies which service on a device a connection is for, such as 443 for secure web traffic.
- **service**: a program on a device that answers network requests, such as remote login or file transfer.
- **protocol**: the set of rules for a type of network communication, such as TCP or UDP.

### Practice for 4.3 [coverage: LO-4.3.A, LO-4.3.B, LO-4.3.C, LO-4.3.D]

**Check yourself**

1. A branch posts a rule that staff must not visit gambling websites on library computers. Which policy is this, and is it a technical control?
2. A host firewall has two rules: rule 1 allows inbound port 22 from any source, and rule 2 denies inbound port 22 from `10.42.50.0/24`. A connection to port 22 arrives from `10.42.50.30`. What happens, and what single change makes rule 2 take effect?
3. Anti-malware flagged a file that turned out to be a staff member's legitimate spreadsheet macro. Why does quarantining it first, instead of deleting it, matter here?
4. A worm is spreading by using a flaw that its vendor fixed two months ago. Which control would have prevented infection on fully updated devices, and why?
5. A staff desktop should never send files out using FTP. Which kind of host firewall rule enforces this, and on which two fields would it match?
6. Why can anti-malware with a fully up-to-date signature database still miss a piece of malware?

**Answers and feedback**

1. An acceptable use policy. It is a written rule, not a technical control. A web filter that blocks those sites would be the technical control that enforces it.
2. Rule 1 matches first (inbound, port 22, any source), so the connection is allowed and rule 2 is never read. Moving rule 2 above rule 1 makes it take effect. If you said "blocked because rule 2 is more specific," review first match.
3. Quarantine isolates the file so it cannot run but keeps it, so IT can restore the spreadsheet once they confirm it is safe. Deleting it first would destroy legitimate work.
4. Applying the software update (patch). The flaw had already been fixed; updated devices no longer had the weakness the worm used.
5. An outbound rule that denies the connection. It would match on direction (outbound) and port 21 or the FTP service. It must sit above any broader outbound allow rule.
6. Signature scanning only recognizes malware whose signature is already in the database. Brand-new malware, or a known sample that has been changed so it no longer matches, has no matching signature yet. This connects to detection trade-offs in 4.4.

## 4.4 Detecting Attacks on Devices [coverage: LO-4.4.A, LO-4.4.B, LO-4.4.C, LO-4.4.D]

Protection sometimes fails. This topic is about noticing: which records a device keeps, which clues in those records suggest an intrusion, how to choose a detection tool for a given device, and how to read sign-in records to recognize password attacks.

### Records and indicators of compromise [coverage: LO-4.4.A, EK-4.4.A.1, EK-4.4.A.2, EK-4.4.A.3, EK-4.4.A.4, EK-4.4.A.5, EK-4.4.A.6]

**System logs** are the device's diary. They record sign-in attempts, download attempts, what users did, which processes ran and which settings changed. After an incident, investigators use them to rebuild what happened before and during the attack.

**Authentication logs** (often shortened to auth logs) record every attempt to sign in, successful or not. Reviewing them regularly can expose an attack while it is still underway.

An **indicator of compromise (IoC)** is any artifact or observation suggesting that an intrusion has happened. This unit sorts IoCs into three kinds:

| Kind | Where you find it | Examples |
|---|---|---|
| Host-based | Authentication logs, activity logs, system settings | An unfamiliar file or process; a service no one set up; a configuration change, installation or update nobody approved |
| File-based | Usually in executable files | A file whose hash matches a known piece of malware; a file name or file path associated with malicious activity |
| Behavior-based | Authentication and access logs | Many failed sign-ins; sign-ins at unusual times or from unusual places; attempts to reach sensitive data without approval; attempts to gain higher privileges |

Authentication logs appear in both the host-based and the behavior-based rows. A sign-in record can be read either way. When a question asks for a kind of IoC, read which kind it names and match the clue to that kind.

**File hashes as indicators.** A hash-based indicator follows the file's content, not its name. Renaming a file does not change its hash. The tools in this guide can only create empty files, so this example uses two empty files to stand in for one suspicious program saved under two names:

```sh runnable
touch invoice-viewer
touch renamed-copy
sha256sum invoice-viewer renamed-copy
```

```text expected-output
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  invoice-viewer
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  renamed-copy
```

Same content, same digest, whatever the name. An indicator list that flags this digest would catch both copies, while a list that only flags the name `invoice-viewer` would miss the renamed one. (This particular digest is the well-known digest of empty input, so a real indicator list would never use it. It works here only to show the comparison.)

### Choosing a detection approach [coverage: LO-4.4.B, EK-4.4.B.1, EK-4.4.B.2, EK-4.4.B.3]

Detection software on a device has to fit three limits.

**Device resources.** Detection uses memory and processing power. **Signature-based detection** compares what it sees with a list of known-bad patterns, which is fairly light work and suits weaker hardware. **Anomaly detection** learns what normal looks like for the device and flags departures from it, which takes more memory and processing. Many embedded devices cannot run any detection software at all.

**Budget.** Detection software is usually licensed per device, so the cost grows with the number of devices covered. An **endpoint detection and response (EDR)** service from an outside provider costs more, and in return gathers detection and alerts from every device into one place so the whole fleet can be watched together.

**Criticality.** Devices that hold sensitive data or run essential services are more attractive targets. When resources allow, they benefit from **hybrid detection**, which runs signature and anomaly detection together.

### Weighing detection trade-offs [coverage: LO-4.4.C, EK-4.4.C.1, EK-4.4.C.2, EK-4.4.C.3]

**Performance.** Signature matching usually answers faster than anomaly analysis, especially on devices with little processing power. A heavy detector can slow down the very device it protects, which matters on a device staff need to be quick, such as a checkout desk.

**Where detection sits in an attack.** By the time evidence appears on a device, the attacker has often already got past outer protections: locked doors and badges (physical), network firewalls and monitoring (network), and controls meant to deter or detect. Detecting the attack on the device is late, but not too late. Stopping it there can still protect sensitive data and keep critical services running.

**Accuracy.** Signature-based detection rarely raises **false positives** (alerts about harmless activity), because it only fires on known patterns. The trade-off is **evasion**: an attacker can change malware just enough that it no longer matches a known signature, and signature detection will not see it. Anomaly detection can catch new behavior but needs a baseline and generally costs more to run.

### Worked example: matching detection to Pinecross devices [coverage: LO-4.4.B, LO-4.4.C, EK-4.4.B.1, EK-4.4.B.2, EK-4.4.B.3, EK-4.4.C.1, EK-4.4.C.2, EK-4.4.C.3, EK-4.1.A.4]

The library has a detection budget and four kinds of device. The licence prices below are invented for this example.

| Device | Resources | Criticality | Choice | Reason |
|---|---|---|---|---|
| Catalog and circulation server | Plenty of memory and processing | Highest: patron records, every branch depends on it | Hybrid (signature plus anomaly) | Critical and able to carry the load |
| Staff desktops, 18 of them, including `desk-01` | Moderate | Medium: staff accounts, some patron data on screen | Signature-based anti-malware on each; consider EDR for central alerting | Light enough not to slow the desk; EDR would let one volunteer see alerts from all 18 |
| Self-checkout stations | Weak hardware | Medium: must stay fast for patrons | Signature-based only | An anomaly engine would slow checkout; signatures respond faster on weak hardware |
| Book-return sorter and thermostat controllers | Embedded, tiny storage | Low to medium | No on-device detector | They cannot run one; watch their traffic and sign-in records from elsewhere |

**Budget check.** Suppose signature-based anti-malware costs $2 per device per month and an EDR service costs $7. For 18 desktops plus 4 checkout stations, signature-based coverage costs $44 a month and EDR on all 22 would cost $154 a month. The library can decide whether central alerting across the fleet is worth the extra $110.

**What they accept.** Signature-only devices will rarely raise false alarms, but changed or brand-new malware can slip past them. The server's anomaly engine covers that gap where it matters most.

### Reading sign-in evidence [coverage: LO-4.4.D, EK-4.4.D.1, EK-4.4.D.2, EK-4.4.D.3, EK-4.4.D.4, EK-4.4.D.5]

Sign-in records let you recognize password attacks from their pattern:

| Pattern in the records | What it suggests |
|---|---|
| Many failed sign-ins for **one** account | Online password guessing against that account |
| A successful sign-in from an unexpected place or IP address, or at an unusual time | The password may have been stolen |
| Attempts against **many** accounts within seconds, often from one shared or unusual address | Password spraying |
| A quick burst of attempts using factory default account names, often from one address | Credential stuffing, as this framework defines it |
| Nothing at all, yet passwords are known to be cracked | An offline attack against stolen hashes; it leaves no sign-in records |

If the hash database itself is stolen, every password in it must be treated as exposed, so **every** affected account needs a password reset, not only the accounts that show suspicious sign-ins.

### Worked example: three sets of sign-in records [coverage: LO-4.4.A, LO-4.4.D, EK-4.4.A.1, EK-4.4.A.3, EK-4.4.A.4, EK-4.4.A.6, EK-4.4.D.1, EK-4.4.D.2, EK-4.4.D.3, EK-4.4.D.4, EK-4.4.D.5]

**Record set A: the authentication log on `desk-01`.** Mira works 8:00 to 17:00 and signs in at the desk itself. The desk accepts remote login so IT can manage it.

```text
1 - Mar  3 07:58:12 desk-01 login[904]: session opened for user mvale (uid=1001)
2 - Mar  3 17:04:40 desk-01 login[904]: session closed for user mvale
3 - Mar  4 02:41:03 desk-01 sshd[3311]: Failed password for mvale from 10.42.50.77 port 51022 ssh2
4 - Mar  4 02:41:05 desk-01 sshd[3311]: Failed password for mvale from 10.42.50.77 port 51022 ssh2
5 - Mar  4 02:41:08 desk-01 sshd[3311]: Failed password for mvale from 10.42.50.77 port 51022 ssh2
6 - Mar  4 02:41:10 desk-01 sshd[3314]: Failed password for mvale from 10.42.50.77 port 51030 ssh2
7 - Mar  4 02:41:13 desk-01 sshd[3314]: Failed password for mvale from 10.42.50.77 port 51030 ssh2
8 - Mar  4 02:41:13 desk-01 authlock[3314]: Account mvale locked for 15 minutes after 5 failures
9 - Mar  4 02:57:30 desk-01 sshd[3390]: Accepted password for mvale from 10.42.50.77 port 51188 ssh2
10 - Mar  4 02:57:31 desk-01 sshd[3390]: session opened for user mvale (uid=1001)
```

Reading it:

- Rows 1–2 are normal: a sign-in at the desk during working hours.
- Rows 3–7: five failures for **one** account in ten seconds from one address. That is online guessing against mvale.
- Row 8: the lockout worked as designed and stopped the guessing for 15 minutes.
- Row 9: a successful remote sign-in as mvale at 02:57, while the library is closed, from `10.42.50.77`, an address on the **patron Wi-Fi**, where staff accounts are never used. The unusual time and unusual source together suggest that the attacker now has Mira's password.
- Response: reset Mira's password, end the session opened in row 10, and review what that session did. Remote login from the patron Wi-Fi should never reach a staff desk at all. Rules 1 and 2 in the 4.3 worked example, which allow remote login only from the IT management computer, were added on March 5 because of this incident.

**Record set B: the staff portal at `portal.pinecross.test`.**

| Row | Time | Account | Source address | Result |
|---|---|---|---|---|
| 1 | 09:14:02 | staff 4101 | 10.42.60.14 | Failed |
| 2 | 09:14:03 | staff 4102 | 10.42.60.14 | Failed |
| 3 | 09:14:03 | staff 4103 | 10.42.60.14 | Failed |
| 4 | 09:14:04 | staff 4104 | 10.42.60.14 | Failed |
| 5 | 09:14:05 | staff 4105 | 10.42.60.14 | Failed |
| 6 | 09:14:05 | staff 4106 | 10.42.60.14 | Succeeded |
| 7 | 09:14:06 | staff 4107 | 10.42.60.14 | Failed |
| 8 | 09:20:41 | staff 4102 | 10.42.10.33 | Succeeded |

Rows 1–7 show **many different accounts**, one attempt each, within four seconds, all from one outside address. That is the pattern of password spraying: most likely one common password tried across the staff list. The log does not show the password, so the pattern is the evidence. Row 6 shows the guess worked for staff 4106, whose password must be reset at once. Row 8 is a normal sign-in from a staff desk six minutes later and is not part of the attack. Notice why lockout did not help: no account failed more than once.

**Record set C: management sign-ins for the building's devices.** These come from the library's device management system.

| Row | Time | Device | Account tried | Source address | Result |
|---|---|---|---|---|---|
| 1 | 23:10:01 | thermostat controller | admin | 10.42.50.91 | Failed |
| 2 | 23:10:01 | thermostat controller | service | 10.42.50.91 | Failed |
| 3 | 23:10:02 | meeting-room display | admin | 10.42.50.91 | Failed |
| 4 | 23:10:02 | meeting-room display | setup | 10.42.50.91 | Succeeded |
| 5 | 23:10:03 | book-return sorter | operator | 10.42.50.91 | Failed |

A burst of attempts within two seconds from one address, using account names that these devices ship with from the factory. That is credential stuffing in this framework's sense: known default credentials tried against devices. Row 4 succeeded, which means the meeting-room display still had its factory sign-in. The fix is to change the default credentials on every device, starting with that one.

**What none of these logs can show.** The same week, IT learns that an old backup of the portal's password-hash file had been left in a folder readable from the patron Wi-Fi. No log above shows any guessing against it, and no log could: cracking a stolen hash file happens offline. Because every password in that file must now be treated as exposed, every portal account in it needs a reset, not only staff 4106.

### Common confusions in 4.4 [coverage: LO-4.4.A, LO-4.4.B, LO-4.4.C, LO-4.4.D, EK-4.4.A.2, EK-4.4.A.4, EK-4.4.A.5, EK-4.4.A.6, EK-4.4.B.1, EK-4.4.B.3, EK-4.4.C.3, EK-4.4.D.1, EK-4.4.D.3, EK-4.4.D.4, EK-4.4.D.5]

- **Spraying versus guessing one account.** Many failures on **one** account means guessing that account. One or two failures on **many** accounts means spraying. Count accounts, not failures.
- **Stuffing versus spraying.** Stuffing tries specific known credentials (here, factory defaults or stolen pairs); spraying tries a common password across many accounts. A burst of factory account names points to stuffing.
- **Quiet logs versus a safe system.** An empty authentication log does not prove no one is cracking passwords. Offline attacks never touch the service.
- **Signature versus anomaly.** Signature detection matches known patterns: fast, light, few false positives, easier to evade. Anomaly detection compares against a baseline of normal: catches new behavior, costs more resources.
- **Hybrid versus "the better one".** Hybrid is not a third method; it is both methods running together. It is suggested for critical devices that have the resources.
- **File-based versus host-based IoC.** A file-based indicator is about a specific file (its hash, name or path). A host-based indicator is about the state of the device (an unexpected service, an unapproved change). An unapproved program found installed is host-based; that program's file matching a known malware hash is file-based.

### Key terms for 4.4 [coverage: LO-4.4.A, LO-4.4.B, LO-4.4.C, LO-4.4.D, EK-4.4.A.1, EK-4.4.A.2, EK-4.4.A.3, EK-4.4.A.4, EK-4.4.A.5, EK-4.4.A.6, EK-4.4.B.1, EK-4.4.B.2, EK-4.4.B.3, EK-4.4.C.1, EK-4.4.C.2, EK-4.4.C.3, EK-4.4.D.1, EK-4.4.D.2, EK-4.4.D.3, EK-4.4.D.4, EK-4.4.D.5]

- **system log**: the device's record of sign-ins, downloads, user actions, processes and setting changes.
- **IoC**: indicator of compromise; an artifact or observation suggesting an intrusion happened.
- **authentication log**: the record of every sign-in attempt and whether it succeeded; the place to spot online password attacks.
- **auth log**: the short name for an authentication log.
- **host-based IoC**: a sign of intrusion in the device's state, such as an unexpected service or an unapproved change.
- **file-based IoC**: a sign of intrusion tied to a specific file, such as a known malware hash, name or path.
- **behavior-based IoC**: a sign of intrusion in what an account does, such as repeated failures, odd sign-in times or privilege attempts.
- **anomaly detection**: detection that learns normal activity and flags departures from it.
- **EDR**: endpoint detection and response; a paid service that gathers detection and alerts from all devices into one place.
- **hybrid detection**: signature and anomaly detection used together.
- **performance**: how fast the device and its detector respond, and how much the detector slows the device.
- **attack phase**: the stage an attack has reached; device evidence often appears after outer controls were passed.
- **signature-based detection**: detection that matches activity or files against known malicious patterns.
- **false positive**: an alert about activity that is actually harmless.
- **evasion**: changing an attack so a detector does not recognize it.
- **password reset**: replacing an account's password, required for every account whose hash was exposed.
- **IP address**: the network address in a sign-in record that can reveal an unexpected source.
- **password spraying**: in a log, attempts against many accounts within seconds, often from one address.
- **credential stuffing**: in a log, a burst of attempts with known credentials such as factory defaults, often from one address.
- **offline password attack**: guessing against stolen hashes; it leaves no trace in authentication logs.

### Practice for 4.4 [coverage: LO-4.4.A, LO-4.4.B, LO-4.4.C, LO-4.4.D]

**Check yourself**

1. On a staff desktop, IT finds a new background service set to start at every boot. Nobody on staff set it up. Which kind of IoC is this?
2. A suspicious program has been copied to 40 desks under 40 different names. Why would a hash-based indicator find all 40 copies when a name-based one would not?
3. A portal log shows 60 different staff accounts, each with exactly one failed sign-in, all within 20 seconds and all from one address. Name the attack and the two features of the log that support it.
4. Explain why a book-return sorter's embedded controller would be monitored from the network rather than by software on the device.
5. The circulation server's anomaly engine keeps raising alerts every Monday morning when the weekend's returns are checked in. Which trade-off of anomaly detection does this show, and why would signature-based detection be unlikely to produce the same alerts?
6. An attacker got past the library's door badges and its network firewall and is now on `desk-01`. Explain why detecting the attack at the device is still worthwhile.

**Answers and feedback**

1. A host-based IoC: an unexpected service is a change to the device's state that nobody approved. If you said behavior-based, note that no account activity pattern is involved here.
2. A hash follows the file's content, not its name. All 40 copies have the same content, so they all have the same digest. A name-based indicator only matches the names it lists.
3. Password spraying. The evidence: many different accounts with one attempt each (not many attempts on one account), and a burst within seconds from a single address. Credential stuffing in this framework would show known credentials such as factory account names.
4. Embedded controllers usually have little processing power and very little storage, so most cannot run detection software at all. Their traffic and sign-in records can still be watched by systems elsewhere.
5. False positives. Anomaly detection flags anything that departs from its baseline, and a Monday surge of returns looks unusual even though it is harmless. Signature-based detection only fires on known malicious patterns, so ordinary busy traffic does not trigger it.
6. Evidence on the device often only appears after outer controls have been passed. Stopping the attacker at the device can still keep patron data from being taken and keep critical services running.
