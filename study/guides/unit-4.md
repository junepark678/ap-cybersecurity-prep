---
unit: 4
title: Securing Devices
topics: ["4.1", "4.2", "4.3", "4.4"]
---

# Unit 4 · Securing Devices [coverage: LO-4.1.A, LO-4.2.A, LO-4.3.A, LO-4.4.A]

A speaker gives Pinecross Library permission to play a recording, with one condition. A passage naming a neighbor must come out first. Mira Vale edits the original on `desk-01`. Only the finished cut may reach the public.

What could go wrong before the edit is complete? Follow the original through four decisions. Identify the devices that can reach it, check who can sign in, set limits on the editing computer, and use records to find out whether those limits held. In each worked example, try covering the conclusion and writing your own from the evidence.

## 4.1 Device Vulnerabilities and Attacks [coverage: LO-4.1.A, LO-4.1.B, LO-4.1.C, LO-4.1.D]

### Which computer is serving whom? [coverage: LO-4.1.A, EK-4.1.A.1, EK-4.1.A.2, EK-4.1.A.3, EK-4.1.A.4, EK-4.1.A.5]

Start with the job. A **host** is a computer on a network. A host that answers requests from other computers acts as a **server**. Large organizations often buy machines with extra processing power and storage to serve many people at once. An ordinary laptop can also serve files. The requesting computer acts as a **client** in that exchange.

Three services have different jobs. The Domain Name System (DNS) helps a client find a network address for a name such as `pinecross.test`. The Dynamic Host Configuration Protocol (DHCP) supplies settings, including an address for the client itself. The File Transfer Protocol (FTP) provides a way to move files. A computer can offer several services, and each one adds something to protect.

Now look at the hardware. A personal computer, such as a desktop, laptop or notebook, gives one person a workspace for writing, browsing, drawing, playing games or editing sound. Phones, tablets and watches fit into smaller spaces and carry their own battery power. A tablet devoted to displaying a catalog can function as an information appliance.

Inside a sound recorder, a small computer reads the buttons and tells the storage component when to save sound. Such embedded computers run specialized instructions and often cost less, run more slowly and store far less than a PC. Similar controllers operate vehicle brakes, track switches, aircraft equipment, power breakers, water pumps, medical devices and household appliances. When these everyday objects communicate over networks, they can be part of the Internet of Things (IoT). A standalone controller can do its job without a network.

**Common confusion.** A personal computer describes the machine's usual purpose. A server describes its role in an exchange. Mira's desktop can fit both descriptions while it shares a recording.

### What did the unwanted program do? [coverage: LO-4.1.B, EK-4.1.B.1, EK-4.1.B.2, EK-4.1.B.3]

Malware can interrupt work or let someone use resources without permission. To name the behavior, separate how the program arrived, what it did and how it stayed hidden.

| Observation | What it tells you |
| --- | --- |
| Someone opens an infected host file, activating code that infects other files. | A virus depends on running its host. |
| The program sends copies of itself to other machines, where they continue spreading without user action. | A worm can spread on its own. |
| A supposed sound effect conceals a harmful program. Its operator can control the computer from afar. | The disguise suggests a trojan. Remote control makes this a remote access trojan (RAT). |
| Recordings become unreadable through encryption. A demand offers a key in exchange for payment before a deadline. | Ransomware uses loss of access as pressure. Payment offers no guarantee of recovery. |
| A program reports what the editor reads and types. | Spyware watches activity. A keylogger specifically records keystrokes, which may include passwords. Hardware can record keys too. |
| Harmful code waits for a particular date, operating system version or set of characters. | A logic bomb waits for its trigger. |
| A program gains extensive control over the operating system and conceals its own presence. | A rootkit can interfere with what the system shows its operator. |

A single incident can fit several rows. A disguised utility might contain spyware. With **fileless malware**, harmful activity can take place in random access memory (RAM) through tools already on the machine. A search confined to newly saved programs could miss that activity. Process records can still provide evidence.

### Trace a weakness to a consequence [coverage: LO-4.1.C, EK-4.1.C.1, EK-4.1.C.2, EK-4.1.C.3, EK-4.1.C.4, EK-4.1.C.5, EK-4.1.C.6, EK-4.1.C.7]

A vulnerability gives you a starting point. Complete the explanation by saying who or what can reach it and what that access could change.

- **Outdated software.** A missing fix in an application or operating system (OS) can leave a known flaw exposed. A crash could interrupt an interview. A takeover could allow surveillance, changes to services or attached equipment, theft of material or destruction of files.
- **Weak identity checks.** An easily guessed password or a secret obtained by deceiving its holder may be enough to impersonate the editor when the system asks for nothing else.
- **Unprotected startup settings.** Firmware is software built into a device. Startup firmware runs before the OS. Unrestricted BIOS or UEFI settings may let someone at the machine choose external startup media or privileged recovery options. Ordinary sign-in protections for local accounts and passwords may then be ineffective.
- **Automatic execution.** If inserting removable storage starts software automatically, merely connecting a drive could start a harmful program. Disabling autorun gives the operator a chance to decide what should run.
- **Network exposure.** An open port indicates a listening service. A missing or overly broad firewall rule can let untrusted traffic reach it. Reachability creates an opportunity. It takes more evidence to establish that a service was exploited.
- **Missing anti-malware.** Without local checks, a suspicious program may continue running when a detector could have recognized and isolated it.

### Worked example · Record a defensible risk rating [coverage: LO-4.1.D, EK-4.1.D.1, EK-4.1.D.2, EK-4.1.D.3, EK-4.1.D.4]

Mira inventories three devices. Rate each finding by considering **likelihood** (how plausible harm is under the stated conditions) and **impact** (what the library or a speaker would lose). Record the reasoning so someone can revisit it when conditions change.

| Finding and exposure | Likelihood | Consequence and rating |
| --- | --- | --- |
| The sharing service on `desk-01` lacks a critical fix. Anyone on the busy public network can reach the affected version. | A known flaw and frequent contact make unauthorized access plausible. | Disclosure of the unedited interview would break the speaker's condition. **High**. |
| A room scheduling tablet accepts just a password for remote changes from a small staff network. | A stolen password would suffice, but few people can reach the controls. | Someone could disrupt an afternoon of bookings. Staff can reconstruct them from receipts. **Moderate**. |
| A disconnected demonstration player in a locked cabinet retains an obsolete program. It holds only replaceable public clips. | Access requires being at the player and getting into the cabinet. | Even a complete wipe would cost a few minutes of playback. **Low**. |

For the first row, applying the patch addresses the known flaw. Limiting who can reach the service separately reduces exposure. Recheck both facts before lowering the rating. A device can still matter after its files are gone if losing its service stops essential work.

**Rate the device, not the flaw.** Suppose the same missing update turns up on two machines. The self-checkout kiosk sits on the busy public network and reads patron library cards, so the finding supports a high rating there. A retired catalog terminal is unplugged in a storeroom and holds nothing but a blank catalog, so the same finding may rate low. Record reachability and harm separately for each device rather than copying a rating across because the weakness matches.

**Key terms**

- A **server** supplies a network resource. The **domain name system (DNS)** connects names to information such as IP addresses. **DHCP** assigns network settings and **FTP** transfers files.
- A **personal computer** supports an individual's varied tasks. A **mobile computer** travels with its user. A **handheld computer** fits in the hand. An **information appliance** focuses on a narrow information task.
- Built into a larger machine, an **embedded computer** runs one dedicated job inside it, such as timing a washer's cycle. **IoT** connects physical objects with computing and communication capabilities.
- The term **malware** covers software intended to cause harm or unauthorized access. A **virus** infects a host file. A **worm** propagates independently. A **trojan** conceals harmful functions behind an attractive purpose. A **remote access trojan (RAT)** gives an outsider hidden remote control.
- With **ransomware**, the operator demands payment to restore access. With **spyware**, the operator secretly receives activity reports. A **keylogger** records keystrokes and can expose private input.
- A **logic bomb** activates when a condition holds. A **rootkit** conceals unauthorized privileged activity. Tools already present on a device can run **fileless malware** in **RAM**, the computer's temporary working memory.
- A **vulnerability** is a weakness that could be exploited. A **patch** is a targeted update for a specific problem. **Authentication** checks a claimed identity.
- The **basic input output system (BIOS)** is an older startup system. The **unified extensible firmware interface (UEFI)** is a modern successor to BIOS. Both BIOS and UEFI can govern startup choices. With **autorun** enabled, inserting media can start software automatically.
- An **open port** has a service ready for traffic. A **firewall** filters traffic. Local **anti-malware** detects and can contain harmful software.
- Assess **device risk** by combining likelihood and harm. Use **high risk** when the evidence shows serious harm is likely, taking account of the asset and its safeguards. Use **moderate risk** for meaningful but constrained exposure or harm. Use **low risk** where little harm is likely.

**Check yourself**

1. An editor's notebook answers requests for public audio while she writes a transcript. Which personal-use category and which network role apply, and what evidence supports each?
2. A program posing as a caption tool sends keystrokes to someone else. What two labels describe its disguise and its specific collection method?
3. A locked demonstration player becomes the only machine holding a confidential interview. Which part of the original low rating changes even if access stays equally difficult?
4. An operator disables autorun but leaves startup settings unrestricted. What exposure remains for someone physically present?

**Answers and feedback**

1. The notebook is a personal computer used for writing. It also acts as a server when it supplies audio over the network. Mobile also fits if you are describing portability.
2. The false purpose suggests a trojan. Recording the keys makes it a keylogger, a more specific description than spyware.
3. Impact rises. A wipe could destroy the sole copy and disclosure could hurt the speaker. The old justification depended on public, replaceable material, so reassess the tier even with unchanged likelihood.
4. Someone could still select another startup device or recovery environment and weaken local sign-in protection. Autorun governs what happens when media are inserted into a running system.

## 4.2 Authentication [coverage: LO-4.2.A, LO-4.2.B, LO-4.2.C, LO-4.2.D]

### How can a short result describe a long recording? [coverage: LO-4.2.A, EK-4.2.A.1, EK-4.2.A.2, EK-4.2.A.3, EK-4.2.A.4]

A cryptographic hash function takes a sequence of bits and computes another sequence called a digest. For a given function, the output size stays fixed whether the input is a two-hour interview or its six-character label. Each hexadecimal digit represents four bits. SHA-256 produces 256 bits, so a complete result occupies 64 hexadecimal digits.

Run this example in a fresh, empty directory. Here `touch` creates an empty file. The next two commands compute SHA-256 and SHA-512. Even for zero bytes, the results have 64 and 128 hexadecimal digits respectively.

```sh runnable
touch blank
sha256sum blank
shasum -a 512 blank
```

```text expected-output
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  blank
cf83e1357eefb8bdf1542850d66d8007d620e4050b5715dc83f4a921d36ce9ce47d0d13c5d85f2b0ff8318d2877eec2f63b931bd47417a81a538327af927da3e  blank
```

Now compare the first twelve digits of four SHA-256 results. Each character in Mira's label takes one byte, including the space. Only the last input ends with a newline byte.

| Label bytes | Beginning of digest | Reading |
| --- | --- | --- |
| `Take 7` | `71c66a10b084` | Record the result as a reference. |
| `Take 7` again | `71c66a10b084` | Repeating the exact input repeats the full digest. |
| `take 7` | `931614cdc651` | Changing the capital letter changes the result here. |
| `Take 7` followed by a newline | `63bf3556f503` | Even an invisible editing change counts. |

A differing digit establishes different inputs when both calculations use the same function correctly. Matching beginnings alone tell little. For a real integrity check, compare the **full** digest with a trusted value. A match provides strong evidence that the content is intact when the function is secure.

Why stop short of proof? A three-bit result has just eight possible values, from `000` to `111`. Give nine distinct recordings a three-bit digest each and at least two must share one. In general, an *n*-bit output has 2ⁿ possibilities. With more inputs than outputs, collisions must exist.

A good function makes finding **any two** distinct inputs that collide impractical. A separate property makes it impractical to find **an input for a given digest** in a large, unpredictable input space. Those are collision resistance and pre-image resistance respectively. MD5 and SHA-1 have practical collision weaknesses. Treat both as deprecated for security. Recognizing a hash by name does not make it a good choice for storing passwords.

### How can the service check a secret it didn't save? [coverage: LO-4.2.A, EK-4.2.A.5, EK-4.2.A.6]

Fast functions such as SHA-256 suit file integrity checks. For password storage, use a dedicated password hashing function designed to make each comparison costly.

When Mira enrolls, the service generates a random **salt** and combines it with her password in that function. It saves the salt, settings and resulting hash under `mvale`. Someone reading the record sees no plaintext password.

![Two accounts use the same password with different random salts. Each record stores its own salt and hash. Signing in to the first account uses its original salt.](../assets/unit-4-salted-hashing.svg)

At sign-in the service retrieves Mira's **saved** salt and settings. It processes the supplied password the same way and compares the full result with her stored hash. The right password reproduces the hash. A typo will almost certainly change it. A match passes the password check. Any other required checks still apply.

A salt can be public. Different salts normally give different results even for the same password, hiding a simple clue to reuse. They also prevent sharing one calculation across those accounts. Salting alone adds little cost to a single comparison. A predictable password remains vulnerable if its record is copied.

### Where would the evidence appear? [coverage: LO-4.2.B, EK-4.2.B.1, EK-4.2.B.2, EK-4.2.B.3, EK-4.2.B.4, EK-4.2.B.5, EK-4.2.B.6, EK-4.2.B.7]

A stolen password could let someone exercise all of Mira's permissions if that secret is the only check. Credentials can circulate through public leaks or sales. Someone targeting Mira may start with leaked credentials. Reuse and predictable variations put her other accounts at risk too.

![Online password checks pass through the sign-in service, which records attempts and enforces lockout. Offline comparisons use a copied record and produce no sign-in event.](../assets/unit-4-password-checks.svg)

Use two questions to classify a report. **Where was a match tested?** That determines which controls could see it. **What was tried?** That distinguishes attacks that can look alike in a log.

| Report | Classification and reason |
| --- | --- |
| A service receives the same common password for many accounts. | Password spraying. The common guess spans many identities. |
| A service receives account and password pairs known to have leaked elsewhere. | Credential stuffing. The pairs come from an earlier exposure. |
| A device reports attempts with its factory sign-in pair. | Credential stuffing here, even though the pair came from the manufacturer. |
| A copied database is checked against likely words. | Offline dictionary attack. The list restricts which possibilities are considered. |
| An offline comparison considers every possibility within a defined range. | Brute force. The defining feature is exhaustive coverage. |
| A stolen unsalted digest is looked up using previously computed relationships between passwords and hashes. | A rainbow table can speed up a match if it covers that password and hash function. |

The first three reports involve **online** attempts. The last three describe **offline** comparisons. An unsalted table cannot directly check a salted record. Only the live service can enforce its lockout. Using a recovered password there later can leave a sign-in record.

**Course convention.** Here credential stuffing includes both stolen and factory pairs. Some writers reserve it for stolen pairs reused across services. The course illustrates dictionary and brute-force searches offline. In wider use those terms describe how candidates are chosen, so either can also describe attempts at a live service.

### Count kinds of evidence [coverage: LO-4.2.C, EK-4.2.C.1, EK-4.2.C.2, EK-4.2.C.3, EK-4.2.C.4, EK-4.2.C.5, EK-4.2.C.6]

Typing `mvale` claims an identity. Authentication asks for evidence to support it. Multifactor authentication (MFA) requires at least two different kinds of evidence, so exposure of one kind may still leave another barrier.

| Factor | What the service checks | Limitation to consider |
| --- | --- | --- |
| Knowledge | A password, personal identification number (PIN) or answer to a chosen security question | Harder secrets may also be harder to recall. |
| Possession | Control of an individually issued card, phone or token | Protection depends on how easily the object can be stolen or copied. |
| Biometric | A fingerprint, palm print, facial feature, iris or retinal pattern, or voice | Distinctive traits can be hard to imitate, but comparisons can make mistakes. |
| Location | A permitted place inferred from Wi-Fi, GPS, an IP address or a time zone | A shared address or broad time zone can describe many people. |

**Course convention.** Some systems use location only as a clue for assessing risk. Here location counts as its own factor when access requires it. Recording an address without testing it adds no factor.

**Common confusion.** Count the kinds of evidence required, even if there are several prompts. One incident can still compromise more than one kind.

| Sign-in checks | Required kinds | MFA? |
| --- | --- | --- |
| Password and PIN | Knowledge twice | No |
| Fingerprint at two readers | Biometrics twice | No |
| Password and issued token | Knowledge and possession | Yes |
| Password accepted only on staff Wi-Fi as a location check | Knowledge and location | Yes, here |
| Password with address logged for later review | Knowledge alone | No |

### Worked example · Configure the editing desk [coverage: LO-4.2.D, EK-4.2.D.1, EK-4.2.D.2, EK-4.2.D.3, EK-4.2.D.4, EK-4.2.D.5]

Pinecross requires the following settings on `desk-01`. Translate each requirement into a choice, then predict what the device should do. The numbers belong to this policy.

| Written requirement | Selected setting | Test of the decision |
| --- | --- | --- |
| At least 14 characters | Minimum length 14 | Reject 13 characters even if every class appears. |
| Include uppercase, lowercase, digits and symbols | Require at least one of each | Reject a long entry missing a digit. |
| Change on evidence of disclosure, with no scheduled expiry | Disable periodic expiration | Replace a leaked password immediately, regardless of age. |
| Prevent reuse of the last six passwords | Remember six previous hashes with their salts | Reject a match with the fifth most recent. |
| Suspend access for ten minutes on the fourth consecutive failure | Threshold 4, duration 10 minutes | Three failures leave one attempt before lockout. |

Allowing 52 letters instead of 26 doubles the choices at each position. Each extra position multiplies the possibilities by the alphabet size. With independent, equally likely choices, a larger space takes longer to search on average. A rule *requiring* certain classes narrows which strings qualify. Predictable patterns can still pass.

To check history, compare the proposed password against each previous record using that record's own salt and settings. This catches exact repeats within the window. A small variation can pass.

**Course convention.** Some policies require a change after 90 or 120 days. Others discourage scheduled expiration because people may choose predictable replacements. Apply the stated rule and act on evidence of disclosure immediately.

Suppose failures occur at 09:00, 09:01, 09:02 and 09:04. The lock starts at **09:04**. With a fixed duration and no extensions, even a correct password at 09:10 must wait until **09:14**. This limits repeated guesses against one account. It can also delay a legitimate editor who mistypes. A lock record alone cannot tell you whether attempts continued.

**Key terms**

- A **message digest function** computes a **hash output**, also called a **message digest**. A **checksum** is a value for detecting changes, sometimes computed with a noncryptographic method.
- **Secure Hash Algorithm (SHA)** names a family of hash functions. **SHA-256** yields a fixed 256-bit digest. **SHA-512** gives a 512-bit result. **SHA-1** is an older 160-bit member of the SHA family. **MD5** is a 128-bit hash function outside the SHA family. Both SHA-1 and MD5 are **deprecated**, meaning unsuitable for new security use.
- **NTHash** is a legacy password digest. **RIPEMD-160** is another 160-bit digest algorithm.
- A function is **repeatable** if identical input gives identical output. A digest of **fixed length** keeps the same size for every input. A **collision** occurs when distinct inputs have equal digests.
- A function is **collision resistant** if finding a colliding pair is impractical. With **pre-image resistance**, finding an input for a specified result is impractical.
- A **password hash** is the saved comparison value for a secret. A **salt** is a random input chosen separately for each stored password.
- An **online password attack** tests possible secrets against a functioning login. An **offline password attack** tests guesses against copied password data.
- With **credential reuse**, a secret carries across accounts. In **password spraying**, one common guess spans many users. In **credential stuffing**, attempts involve stolen or preset credentials. **Default credentials** are the manufacturer's preset sign-in values.
- A **dictionary attack** draws guesses from a list of likely passwords. **Brute force** tries candidate values exhaustively. A **rainbow table** uses precomputed hash relationships to speed lookup.
- **Authentication** checks a claimed identity. **Multifactor authentication (MFA)** checks identity using at least two different kinds of evidence. A **knowledge factor** relies on memory, such as a **PIN**, a secret number. A **possession factor** checks control of an object. A **biometric factor** checks a personal trait.
- A **location factor** checks where access originates. A **Wi-Fi** connection uses a local wireless network. **GPS** estimates position using satellites. An **Internet Protocol (IP) address**, or **IP address**, identifies an interface on a network. A **time zone** defines a region's local time.
- A **password complexity** rule sets character requirements. The **minimum password length** specifies the shortest allowed entry. The **maximum password age** sets an expiration interval, sometimes **90 or 120 days**.
- Keeping a **password history** blocks recent repeats, often with **5–10 stored hashes**. An **account lockout** suspends sign-in, commonly after **3–5 invalid login attempts**.

**Check yourself**

1. A system generates a fresh salt each time Mira signs in and compares the result with her enrollment hash. Why would a correct password usually fail?
2. A detector confirms that several attempts used the correct factory pairs for different devices. Which attack label fits here, and which detail distinguishes it from spraying?
3. A password, a security answer and a fingerprint are all required. How many factor types are present? What happens to that count if the fingerprint check is removed?
4. On the desk's timeline, could a correct password sign in at 09:12? Would the same policy stop comparisons against a stolen database?
5. How many distinct inputs guarantee at least one collision for a four-bit digest? Explain why the guarantee says little about finding a pair for SHA-256.

**Answers and feedback**

1. Changing the salt changes the input. Retrieve the enrollment salt to reproduce the saved value. A fresh salt belongs with a newly stored password.
2. Credential stuffing under the course definition. Evidence of preset pairs identifies the source of the credentials. Spraying would involve a common guess across accounts.
3. Two kinds, knowledge and biometrics. Removing the fingerprint leaves only knowledge, even with two questions, so the remaining checks cannot constitute MFA.
4. No to both. The lock runs until 09:14, and only the live service enforces it. A separate copy can be checked without contacting that service.
5. Seventeen. Four bits can represent sixteen values, so at least two inputs must share one. Existence gives no efficient way to find a pair for a strong function with 2²⁵⁶ possible results.

## 4.3 Protecting Devices [coverage: LO-4.3.A, LO-4.3.B, LO-4.3.C, LO-4.3.D]

### Turn a rule into something you can check [coverage: LO-4.3.A, EK-4.3.A.1, EK-4.3.A.2, EK-4.3.A.3]

Mira needs to remove the neighbor's name without cutting the surrounding sentence. She finds a tool that could help. Before connecting a drive or installing the tool, she has three different questions to settle.

| Question | Policy to consult | What a useful policy specifies |
| --- | --- | --- |
| May I use the editing desk this way? | Acceptable use | Which sites staff may visit, which storage devices and peripherals they may attach, and when they must install updates |
| How should I protect my sign-in? | Password | Length and age limits, character requirements, restrictions on dictionary words and recent passwords, and approved ways to store secrets |
| Who can add this program? | Software installation | Which programs have approval, who may install them and how to request an exception or a new tool |

A policy can state minimum and maximum values for length or age. Read which bound applies. A **minimum age** sets how soon a user may change a password again. A **maximum age** sets how long it can be kept. The library recommends a secure password manager so staff can keep separate secrets without leaving written copies at the desk.

Pinecross permits a foot pedal for playback but bars personal storage. Only support staff may install approved programs. Mira can connect the pedal. She should request the editing tool and describe the job it would do. Even if the program is already approved, permission to *use* it and permission to *install* it are separate decisions.

### Read a scan report [coverage: LO-4.3.B, EK-4.3.B.1, EK-4.3.B.2]

**Course convention.** Antivirus and anti-malware refer to the same protection here. Despite its name, an antivirus tool can detect several kinds of malware.

A scanner can examine local files on a schedule. A signature is a recognizable feature associated with known malware. The scanner compares files with its collection of signatures. A match can trigger an alert and move the file into quarantine, where normal programs cannot use it. After review, staff can remove it or restore a harmless file that triggered a false alarm.

Consider this maintenance record from `desk-01`.

| Time | Recorded event | Conclusion supported |
| --- | --- | --- |
| 12:00 | Scheduled scan began | The scan started. Its result is still unknown. |
| 12:03 | Known signature matched an installer in the download area | A specific file needs attention. The record does not say it ran. |
| 12:04 | Installer quarantined | The tool isolated the file. A copy may still exist. |
| 12:30 | Removal completed | The tool reports deleting the quarantined object. |

If the report ended at 12:04, claiming deletion would go too far. If no signature matched, you would still need to consider threats missing from the signature collection, including harmful activity with little on disk.

### Verify a repair [coverage: LO-4.3.C, EK-4.3.C.1, EK-4.3.C.2]

**Course convention.** A **patch** is a small, targeted software update. Vendors sometimes bundle several fixes and features in one larger update. The maintainer of the sharing service from Topic 4.1 has issued a patch for the known flaw. Updating the OS alone can leave the application exposed.

**Common confusion.** Updating a scanner's signatures gives it more patterns to recognize. Patching the sharing application changes the software with the weakness. A clean scan cannot substitute for a missing fix.

### Worked example · Compare the desk with policy [coverage: LO-4.3.A, LO-4.3.C, EK-4.3.A.1, EK-4.3.A.2, EK-4.3.A.3, EK-4.3.C.1, EK-4.3.C.2, LO-4.1.C, EK-4.1.C.4]

Before reopening `desk-01`, support must check the maintenance notice and Pinecross's standing rules. For each observation, decide whether the evidence establishes compliance, establishes a violation or leaves a question open.

| Written requirement | Host evidence | Decision |
| --- | --- | --- |
| Run OS revision 42 and sharing revision 8 before reopening. | OS 42 running. Sharing 8 downloaded, 7 running. | The OS passes. Keep the desk closed until revision 8 is active. |
| Permit the playback pedal. Prohibit personal storage. | The pedal is connected. A drive marked “Personal” appears in yesterday's device history. | The pedal is allowed. Check ownership against equipment records. A label alone cannot settle it. |
| Only support may install approved software. | The installation log identifies a support technician as the installer of the approved editor. | Both approval and installer requirements are met. |
| Require a minimum of 14 characters. | Local settings accept passwords as short as 10 characters. | The setting violates policy even if every current password is long enough. Restore the minimum and verify it. |

**Is the policy sufficient?** The review also finds autorun enabled. None of the written rules addresses automatic execution. Flag that exposure separately and recommend disabling autorun. Staff correct the password setting, confirm the drive belongs to the library and verify revision 8 is running. The listed checks now pass. The next test concerns network access.

### Worked example · Which transfers can leave the desk? [coverage: LO-4.3.D, EK-4.3.D.1, EK-4.3.D.2, EK-4.3.D.3, EK-4.3.D.4]

A host-based firewall makes decisions on the device itself. Even if another machine inside the library becomes unsafe, the editing desk can still reject its requests. Inbound traffic comes toward the desk. Outbound traffic leaves it. Controlling both directions limits who can reach the service and where recordings can go.

Pinecross sets three rules for **new connections** after the repair.

- The review terminal at `10.42.4.31` may contact the desk at `10.42.4.18` using HTTPS on port 443.
- The desk may contact only the publishing destination at `10.42.4.72`, also using HTTPS on port 443.
- Deny other new connections in both directions, including FTP. Replies within approved connections are handled separately in this example.

Read the current access control list (ACL) below. Each numbered row is one rule. Source means the origin of the connection, destination means the recipient, and port means the destination port. This model checks the named service separately from its port. HTTPS is the secure web protocol used for these transfers. A port number alone cannot identify the application. ALL matches any value in its column.

```text
Rule Action Source     Destination Direction Port Service
1    Allow  10.42.4.31 10.42.4.18  Inbound   443  HTTPS
2    Deny   ALL        10.42.4.18  Inbound   ALL  ALL
3    Allow  10.42.4.18 ALL         Outbound  443  HTTPS
4    Deny   10.42.4.18 ALL         Outbound  ALL  ALL
```

**Course convention.** Start at the top for each new connection. Check **all fields within a row**. One mismatch sends you to the next row. The first complete match decides the action, even if a later rule would give a different answer. Here explicit denials cover the remaining traffic. Without a matching row, you would need the firewall's stated default.

| New request | Trace | Policy check |
| --- | --- | --- |
| Review terminal to desk, HTTPS 443 | Rule 1 matches. Allow. | Correct. Rule 2 never takes effect for this request. |
| `10.42.4.90` to desk, HTTPS 443 | Wrong source for 1. Rule 2 denies. | Correct. The service is limited to the review terminal. |
| Desk to publisher, HTTPS 443 | Rules 1 and 2 face inward. Rule 3 allows. | Correct, but check one more destination. |
| Desk to `10.42.4.90`, HTTPS 443 | Rules 1 and 2 miss. Rule 3 accepts any destination. | Violates policy. An unapproved recipient can receive data. |
| Desk to publisher, FTP 21 | Direction skips 1 and 2. Port and service miss 3. Rule 4 denies. | Correct. The approved destination alone is insufficient. |

![Before repair, a new HTTPS connection from the desk to 10.42.4.90 skips both inbound rules. Rule 3 allows it before rule 4 can deny it.](../assets/unit-4-first-match.svg)

**Repair and retest.** In rule 3, replace destination ALL with `10.42.4.72`. Leave its other fields unchanged. Now the publisher still matches 3. The other destination falls through to 4 and is denied. The inbound decisions stay the same. Adding a denial at the end for the other destination would fail because the original rule 3 would already have allowed it.

Firewalls can also filter by source port, transport protocol or application. Block unneeded services and ports. Even the repaired rules here cannot tell whether a clip sent to the right destination contains the neighbor's name. A person still needs to check which cut is ready for release.

**Key terms**

- An **acceptable use policy** describes permitted activities on equipment. A **password policy** sets rules for selecting, keeping and changing secrets. A **software installation policy** controls which programs may be added and by whom.
- An **antivirus** program detects and can remove malware. A **signature** is a known identifying pattern. Placing an item in **quarantine** isolates it from ordinary use.
- A **software update** revises an installed program or OS. A **patch** is a targeted update for a specific problem.
- A **host-based firewall** filters traffic for one computer. An **access control list (ACL)** specifies which actions are permitted or denied for a resource or network connection. The firewall's ACL is an ordered list of decisions. The **first match** is the earliest row satisfying every condition. That row wins. A host-based firewall uses **outbound filtering** to control traffic leaving its device.
- An **Internet Protocol (IP) address**, or **IP address**, identifies an interface on a network. A **port** can be a physical connector on a device or a numbered logical endpoint for network traffic. Here it is a numbered endpoint for traffic. A **service** is a function offered over the network. A **protocol** specifies rules for communication.

**Check yourself**

1. The library approves a new sound editor this morning. May Mira install it herself under the stated policy? Give the deciding detail.
2. At 12:15, what action against the installer can Mira confirm, and what later claim would be premature?
3. A corrected application is running, but the OS still runs revision 41. Can staff reopen the desk under the maintenance notice?
4. After the firewall repair, the desk initiates HTTPS on port 443 toward the review terminal. Which rule decides the outcome, and why doesn't the terminal's existing permission help?

**Answers and feedback**

1. No. Only support staff may install software. Approval settles which program they can install.
2. Quarantine is confirmed at 12:04. Deletion appears only at 12:30, after the time in question.
3. No. The two requirements apply together. OS revision 41 falls short of the required revision 42 even with the application fixed.
4. Rule 4 denies it. Rules 1 and 2 apply inbound, and the terminal is outside rule 3's single permitted destination. The terminal's permission covers a connection it initiates toward the desk.

## 4.4 Detecting Attacks on Devices [coverage: LO-4.4.A, LO-4.4.B, LO-4.4.C, LO-4.4.D]

### Decide what a record can establish [coverage: LO-4.4.A, EK-4.4.A.1, EK-4.4.A.2, EK-4.4.A.3, EK-4.4.A.4, EK-4.4.A.5, EK-4.4.A.6]

The library has patched the desk and narrowed its firewall rules. One evening, the desk reports an attempt to open the original interview. Was the speaker's condition broken? Start by asking what the desk actually recorded.

A system log is a time-ordered record of events. Depending on the source, it can show sign-in and download attempts, actions taken by users, programs starting and settings changing. Read the minutes **before** the suspected incident as well as the incident itself. A service starting unexpectedly at 19:59 may help explain why it could accept requests at 20:00.

An authentication log records sign-in attempts and their outcomes. An access log records requests to use a resource. A successful sign-in can be followed by a denied request for a recording. Keep both decisions when reconstructing events.

An **indicator of compromise** (IoC) is a clue that someone may have gained unauthorized access. Name the feature that makes it suspicious and the comparison that supports your judgment.

| Focus | Example on the editing desk | What to compare |
| --- | --- | --- |
| Host-based | A new background process, an unexpected service, an unfamiliar file or an unexplained change to a setting | The usual running programs, approved installations and scheduled updates |
| File-based | An executable has a digest associated with malware, a suspicious name or a path linked to previous incidents | Known file indicators, including full hashes. A familiar name by itself gives weak evidence. |
| Behavior-based | Repeated failures, unusual sign-in hours or places, requests for restricted audio or efforts to gain extra privileges | The normal schedule, job duties and access patterns of the person involved |

These categories can overlap. A series of failures recorded on a device is host evidence. The repetition across time is the behavior of interest. If asked for a behavior-based indicator, describe that pattern explicitly.

**Does a new name hide a file?** In a fresh, empty directory, create two files with identical contents and different names. Compare the digits before each filename.

```sh runnable
touch rough-cut
touch final-cut
sha256sum rough-cut final-cut
```

```text expected-output
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  rough-cut
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  final-cut
```

Renaming a file leaves its bytes unchanged. A known digest can identify the same content under either name. This particular digest belongs to every empty file, so a match here gives no reason to suspect malware.

### Choose monitoring the device can sustain [coverage: LO-4.4.B, EK-4.4.B.1, EK-4.4.B.2, EK-4.4.B.3]

A signature detector looks for known patterns. An anomaly detector needs a **baseline**, a description of what usually happens, so it can recognize departures. A hybrid detector does both. Monitoring takes processor time and memory that the recording software also needs.

Consider three entries from the library's equipment review.

| Device and constraints | Choice and reasoning |
| --- | --- |
| Small recorder controller with no space or support for extra programs | A local detector cannot run here. Review the records the connected computer can supply and acknowledge the gap in visibility inside the recorder. |
| Limited playback tablets holding public material | Choose lightweight signature checks if testing shows playback stays smooth. The devices have little capacity for ongoing comparisons with normal behavior. |
| Editing desk holding confidential originals, with spare processing power | Favor hybrid detection. Sensitive recordings make the desk an attractive target, and unusual use of a legitimate program might lack a known malware signature. |

Check the budget per device. Suppose local monitoring costs 6 credits per supported device each month. A third-party endpoint detection and response (EDR) service costs 10 and collects alerts from the fleet for central review. For eight supported devices, those totals are 48 and 80 credits. A 60-credit budget covers the local option across all eight. Central review may be valuable, but buying it for every device would require another 20 credits. Check what each plan actually detects as well as where it sends alerts.

### Weigh the effect during an incident [coverage: LO-4.4.C, EK-4.4.C.1, EK-4.4.C.2, EK-4.4.C.3]

**Speed matters twice.** A slow detector may warn too late, and a busy detector can slow the work it protects. Signature matching generally responds faster than anomaly analysis on limited hardware. Check both alert delay and whether the desk drops audio during a recording.

A specific signature usually produces few false positives. Signature matching is generally easier to evade than anomaly detection. A changed program may lose the recognized pattern while its unusual behavior remains visible. Escaping detection this way is **evasion**. Anomaly analysis may flag unfamiliar behavior sooner than a new signature becomes available, but an approved late editing shift might look suspicious too. Flagging the authorized shift as an intrusion would be a false positive.

**Timing changes what can still be saved.** A person may get past physical barriers and network monitoring before the first warning on the computer. At initial access, a warning could lead staff to stop an unauthorized session. Later, while the intruder is taking action, intervention could still prevent release of the recording or interruption of a critical service. An alert alone does not establish that anyone intervened.

### Worked example · Reconstruct the evening session [coverage: LO-4.4.D, EK-4.4.D.1, EK-4.4.D.2, EK-4.4.D.3, EK-4.4.D.4, EK-4.4.D.5]

The review terminal at `10.42.4.31` may request edited clips from the desk. Mira works on originals locally and normally uses the terminal between 09:00 and 17:00. No late work was scheduled. The service requires a password and an issued token, with the four-failure lockout from Topic 4.2. All times use the same local clock. After the time, read the host and the program that wrote the message. The field `src` gives the source address. A session number ties later actions to a sign-in that passed both checks.

```text
1 - Apr 16 16:40:11 desk-01 signin: user=mvale src=10.42.4.31 both checks passed session=52
2 - Apr 16 16:52:32 desk-01 signin: user=mvale session=52 closed
3 - Apr 16 20:07:01 desk-01 signin: user=mvale src=10.42.4.31 password failed
4 - Apr 16 20:07:05 desk-01 signin: user=mvale src=10.42.4.31 password failed
5 - Apr 16 20:07:08 desk-01 signin: user=mvale src=10.42.4.31 password failed
6 - Apr 16 20:07:16 desk-01 signin: user=mvale src=10.42.4.31 both checks passed session=64
7 - Apr 16 20:07:19 desk-01 audio: session=64 requested unedited interview, denied
8 - Apr 16 20:07:24 desk-01 audio: session=64 requested publishing rights, denied
```

**Read in three passes.**

1. **Group attempts.** Rows 1–2 show a completed afternoon session. Rows 3–5 show three failures for the same identity from the same address in seven seconds. That cluster supports possible online guessing. A typing problem remains possible. Three failures fall short of four, so the next attempt could proceed.
2. **Check the success against a baseline.** Row 6 records a new session outside Mira's ordinary hours. A stolen password is one concern, especially after the failures. A success from an unfamiliar address or place would also raise concern. Here the address is familiar, but it cannot tell us who used the terminal. The token check passed too. Confirm whether Mira was there and had her token.
3. **Follow the session number.** Rows 7–8 connect the new session to attempts to read restricted data and gain further privileges. Both requests were denied. The evidence warrants investigation. It does not show that the original was read, that rights changed or that a recording reached the public.

**Common confusion.** Several failures for one identity differ from attempts across many identities. Compare these separate summaries from the library's sign-in monitors. They omit passwords.

| Report | Best-supported interpretation |
| --- | --- |
| In a few seconds, one source contacts 26 accounts. A detector confirms a single common guess across them. | Password spraying. The spread across accounts and the common guess fit together. Unusual source addresses could also warrant review. |
| Several devices report attempts from one address in rapid succession. Their warnings specifically identify factory credentials. | Credential stuffing under the course definition. A factory username alone would leave the password unknown. The warning identifies the pair. |

There is no universal count or time cutoff for either pattern. Speed alone cannot tell you which credentials were involved.

**Responding to exposure.** If a password hash database is breached, treat every password in it as exposed and require a reset for each affected account. Offline comparisons happen away from the service, beyond the reach of its authentication log. A reset invalidates the old password for future sign-ins. An open session may continue until it expires or someone ends it, so check the session records separately.

**Key terms**

- A **system log** records device events. An **authentication log**, or **auth log**, records attempts to establish identity and their results.
- An **indicator of compromise (IoC)** is a clue to intrusion. A **host-based IoC** comes from device state or records. A **file-based IoC** concerns a file's identity or location. A **behavior-based IoC** concerns an activity pattern.
- **Signature-based detection** looks for known patterns. Use **anomaly detection** to spot departures from a baseline. **Hybrid detection** runs both kinds of check together, matching known signatures while also flagging departures from a baseline. **EDR** collects endpoint evidence to support detection and response.
- Detector **performance** includes response speed and effects on normal work. An **attack phase** describes what an intruder is doing at that stage. A **false positive** flags a benign event. **Evasion** means escaping detection.
- An **Internet Protocol (IP) address**, or **IP address**, identifies an interface on a network. In **password spraying**, one common guess spans many users. In **credential stuffing**, attempts involve stolen or preset credentials.
- An **offline password attack** tests guesses against copied password data. A **password reset** replaces the old secret so it no longer works for future password checks.

**Check yourself**

1. Which session number connects the late sign-in to the request for more rights? Cite the rows and state what the outcome rules out for that request.
2. Someone attributes the late session entirely to a leaked password. Which recorded detail leaves a gap in that explanation?
3. Suppose rows 3–5 instead concerned three different identities. Without evidence of the values tried, what could you suspect and what would remain uncertain?
4. If an approved evening recording session triggers an unusual-hours alert, how would you classify the alert after verifying the activity was legitimate?
5. Suppose the desk records a password reset for Mira at 20:08. Can you mark session 64 closed at that time? Use the afternoon session to describe the evidence you would look for.

**Answers and feedback**

1. Row 6 opens session 64 and row 8 records its denied request. The request did not grant publishing rights. An attempt and a grant would have different outcomes.
2. Row 6 records both checks passing. The token requirement leaves a second piece of evidence to explain. A log of success cannot establish who held the token.
3. The same origin reaching multiple identities quickly could suggest spraying. Without evidence of a common guess or stolen or default pairs, the entries cannot reliably distinguish spraying from stuffing.
4. A false positive for suspected intrusion. The detector correctly noticed the unusual hour, but the activity was legitimate.
5. No. The reset confirms a password change. Row 2 explicitly records the end of session 52. Look for a similar entry naming session 64 and use its timestamp as the closing time.
