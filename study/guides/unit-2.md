---
unit: 2
title: Securing Spaces
topics: ["2.1", "2.2", "2.3", "2.4"]
---

# Unit 2 · Securing Spaces [coverage: LO-2.1.D]

A library visitor returns a book and sees the next reader's home address on a slip beside the scanner. The catalog could have a perfect sign-in system and still let this happen. What needs protecting is the address, wherever it appears.

Follow Mira Vale through a review of Pinecross Library. Start by asking what someone could lose. Then look at who can reach it, what would protect it and what evidence would tell you a protection failed. Try each set of questions before reading the answers.

The tags link each lesson to a learning objective (LO) and the essential knowledge (EK) it covers. The key-term lists include our own descriptive phrases. In particular, *power disruption*, *unlikely exploitation* and *control selection* describe ideas in everyday language. These are our working labels, outside the framework's formal vocabulary.

## 2.1 Cyber Foundations [coverage: LO-2.1.A, LO-2.1.B, LO-2.1.C, LO-2.1.D, LO-2.1.E, LO-2.1.F, LO-2.1.G]

Suppose a visitor asks Mira to make an exception to a desk rule. To understand the request, separate the action the visitor wants from the reason Mira might agree. The very same request can sound persuasive for seven different reasons.

### What makes the request persuasive? [coverage: LO-2.1.A, EK-2.1.A.1, EK-2.1.A.2, EK-2.1.A.3, EK-2.1.A.4, EK-2.1.A.5, EK-2.1.A.6, EK-2.1.A.7, EK-2.1.A.8]

**Key terms for reading a request**

- **Social engineering** manipulates someone into making a decision that helps an adversary. **Psychological tactics** are the ways a social engineer plays on habits, feelings or expectations to influence a target's decision.
- **Impersonation** means posing as someone else. The role someone claims can explain *why* a listener might comply.

| Key term | What does the listener feel? | Clue in Mira's report |
| --- | --- | --- |
| **Pretexting** supplies a made-up reason for a social engineer's approach. | The errand makes sense. | A supposed survey explained the visit. No survey was scheduled. |
| **Authority** trades on the power of a superior or someone speaking for one. | I owe this person obedience. | The visitor claimed to carry the director's orders. |
| **Intimidation** uses a threat to influence a choice. Intimidation threatens **negative consequences**, harm for refusing. | I fear retaliation. | The visitor threatened to file a damaging complaint if refused. |
| **Consensus** uses **social pressure**, the pull to behave like peers. | I want to fit in. | The visitor claimed all other clerks had agreed. |
| **Scarcity** emphasizes **limited availability**, a shortage of something desirable. | I might miss out. | Supposedly only two passes remained. |
| **Familiarity** borrows **trust**, the confidence placed in someone close. | A friend would vouch for this person. | The visitor claimed a connection to Mira's closest friend. |
| **Urgency** pushes someone to hurry. Urgency imposes a **deadline**, a time by which to act to avoid a loss. | I have no time to check. | The request predicted a cancellation at noon unless Mira acted. |

**Course rule.** A real request can use several tactics. For a question asking for one tactic, identify the single clue doing the persuading. Pretexting is one of the seven tactics. Choose it when the invented reason itself wins cooperation. If a visitor relies on an order from the director, the pressure comes from authority even if the story is made up.

**Common confusion.** Both a shortage and a deadline can make you hurry. Count the passes for scarcity. Look for a clock and a consequence for urgency. A threat of punishment for saying no, with no time limit, points to intimidation. Mira can pause and confirm the request through a contact she already knows.

### What evidence identifies an adversary? [coverage: LO-2.1.B, EK-2.1.B.1, EK-2.1.B.2, EK-2.1.B.3, EK-2.1.B.4, EK-2.1.B.5]

A library service goes offline during a public debate. The timing alone tells Mira little. Ask what the actor hoped to gain, what the actor understood and what access the actor already had.

**Key terms for five adversaries**

- A **script kiddie** runs tools made by others with little understanding. **Low-skilled** describes an adversary with little technical understanding. Typical motives are greed and recognition. **Greed** seeks financial gain. **Recognition** means wanting attention.
- A **hacktivist** treats an illegal compromise as justified by a cause. A **social cause** seeks change in community life. A **political cause** concerns public policy or power. Personal campaigns and efforts to stop perceived harm also fit.
- An **insider** misuses access granted for work. **Legitimate credentials** are valid proof of an approved identity. An insider may act for money or revenge, or be **recruited**, persuaded to help an outsider. **Revenge** aims to repay a perceived wrong.
- A **cyberterrorist** aims for widespread disruption of **civil infrastructure**, essentials such as water and electricity. Politics or beliefs drive the act. **Politics** involves pursuing political goals. **Beliefs** are personal convictions. The person may act alone or for a state or criminal group.
- A **transnational criminal organization** operates across borders for profit. **Intellectual property (IP)** includes original creations such as designs and learning materials. An **illegal market** is a place to trade prohibited goods, which can include stolen designs. With **ransomware**, the operator demands payment to restore access.

**Course rule.** Ask who received permission. A stranger using a stolen staff password is still an outsider. A clerk paid to abuse an assigned account is an insider.

A sponsor alone can be misleading. An ideological effort to cripple a region's essential services points to cyberterrorism. A cross-border business selling stolen designs points to organized crime. If motive and access are unknown, say what evidence is missing.

### Read an incident by phase [coverage: LO-2.1.C, EK-2.1.C.1, EK-2.1.C.2, EK-2.1.C.3, EK-2.1.C.4, EK-2.1.C.5, EK-2.1.C.6, EK-2.1.C.7]

**Course rule.** Use the six fixed phase names below in their numbered order, even if another model uses different names. An attack on a device, network or its data can skip phases. Missing evidence also leaves gaps, so mark what you can establish.

![The six phases run from reconnaissance through initial access, persistence, lateral movement and taking action to evading detection. The dashed path skips persistence.](../assets/unit-2-attack-phases.svg)

**Key terms for the six phases**

1. **Reconnaissance** gathers information about a target. **Open source intelligence (OSINT)** draws on publicly available material, such as a published directory.
2. **Initial access** gains a foothold, the first point of entry to a machine. A **foothold** is an initial route to other resources. Deception, **weak credentials** that are easy to guess or **compromised credentials** already exposed to others can explain an adversary's first entry.
3. **Persistence** keeps access available for later use. The term **malware** covers software intended to cause harm or unauthorized access. A **remote access trojan (RAT)** gives an outsider hidden remote control. A **rootkit** conceals unauthorized privileged activity. Malware may support **command and control (C2)**, communication carrying orders to a compromised device and results back.
4. **Lateral movement** reaches other accounts or machines. An adversary may use lateral movement to **escalate privileges**, gaining **elevated permissions** that allow more actions or access to more data.
5. **Taking action** is the stage when an adversary carries out a goal such as stealing records or interrupting operations. Examples of taking action include collecting records and **exfiltrating** them, meaning sending them outside authorized custody, **disrupting services** by interrupting their use, or **destroying data** by making it unusable.
6. **Evading detection** conceals activity. A **log file** stores a history of events. Altered entries or the removal of planted files can signal an attempt to hide evidence.

**Course rule.** You may see movement between computers and an increase in privileges treated separately. Here the purpose of lateral movement is to reach a machine or account with wider permissions.

**Worked example · Reconstruct a night at Pinecross**

At first, Mira can confirm only that an intruder signed in for the first time and sent loan histories to an outside recipient. Those facts support initial access and taking action. They leave open whether the intruder could get back in. Cover the middle column and classify each finding as the investigation fills in the gaps.

| Finding in time order | Phase | Deciding fact |
| --- | --- | --- |
| Before the incident, the intruder studied Mira's listing in the public staff directory. | 1. Reconnaissance | The directory supplied public information about a target. |
| An outsider used Mira's stolen password for the first unauthorized session as `mvale` on `desk-01`. | 2. Initial access | This was the first foothold. |
| Investigators confirmed that a remote access trojan let the intruder return to the desk computer after that session ended. | 3. Persistence | Access survived the end of the session. |
| The intruder moved from the desk to an account on the records server with permission to export loan histories. Mira's account could only look up individual loans. | 4. Lateral movement | The move gained a new permission. |
| The intruder sent the loan histories outside the library. | 5. Taking action | The export accomplished the theft. |
| To conceal the intrusion, the same person removed the planted software and erased traces of the session. | 6. Evading detection | Investigators established who did the cleanup and why. |

If the only new fact were that the software disappeared, a defender might have removed it. The purpose matters as much as the event.

### Build a risk record [coverage: LO-2.1.D, EK-2.1.D.1, EK-2.1.D.2, EK-2.1.D.3, EK-2.1.D.4, EK-2.1.D.5, EK-2.1.D.6, EK-2.1.D.7]

Complete the sentence “A ___ could take advantage of ___ and harm ___.” If you wrote “an unlocked drawer” in the first blank, move it to the second. Try the whole sentence aloud. A curious visitor could take advantage of an unlocked drawer and harm the privacy of readers whose forms are inside.

**Key terms for what can go wrong**

- A **threat** is a potential source of harm. A **vulnerability** is a weakness that could be exploited. To **exploit** a flaw is to take advantage of it. An **asset** is something worth protecting. **Risk** describes the possibility and consequences of a threat exploiting a weakness to harm an asset.
- **Physical property** includes tangible possessions such as desks. **Digital infrastructure** includes the devices, networks and services that keep digital work running. Data includes records of loans. **Intellectual property (IP)** includes original creations such as designs and learning materials.
- **Financial resources** are funds available to do the work. **Reputation** means standing in the eyes of others. A free service can depend on both.

**Course rule.** Judge a target's appeal from the adversary's point of view and the damage from the owner's. Ask two different people to value the same resource. To a protester, a reading schedule may be valuable because thousands see it. To the library, the loss depends on whether a change would waste a few minutes or send hundreds of families to the wrong place.

**Key terms for judging likelihood and impact**

- **Likelihood** estimates the chance of a compromise. An adversary sizes up the **value of the target** by asking what a successful attack on that resource would win them. **Adversary motivation** measures willingness to pursue a target. **Adversary capability** means the skills and resources an adversary has available to pursue a target. More of any of these generally raises likelihood.
- **Difficulty** describes how hard exploitation is. The **skill required** is the expertise needed to succeed. Harder tasks usually narrow the field, though a capable, determined actor may still succeed. A **well-documented exploit** is a widely explained way to use a weakness, which lowers the expertise needed.
- **Severity** measures how bad the harm would be. **Operational impact** is the effect on daily work. **Reputational impact** is the change in public confidence. **Financial cost** expresses damage in money, including estimates for lost work and lost support where defensible.
- **Likelihood and impact** pair chance with harm. A **qualitative** assessment uses ordered descriptions such as low, moderate and high for likelihood, impact or an overall result. A **quantitative** assessment uses numbers. A **numeric scale** defines a range of possible scores. **Annual risk** expresses exposure over one year, for example as expected dollars lost.

**Course rule.** A score of 7 on a fixed 10-point scale counts as quantitative here, even if it only indicates rank. Ordered words such as *low* and *high* are qualitative. The framework pairs likelihood and severity but supplies no universal rating grid.

**Worked example · Two risks competing for one repair slot**

For this exercise Pinecross calls repeated, easy opportunities with interested actors *likely*, credible opportunities requiring unusual access *possible*, and opportunities with little incentive and strong barriers *unlikely*. A brief inconvenience is *minor*, a half-day of rework *substantial*, and widespread disclosure or cancellation of a major program *severe*. Use the library's own decision table. Other organizations can set different cutoffs.

| Likelihood in the coming year | Minor impact | Substantial impact | Severe impact |
| --- | --- | --- | --- |
| Unlikely | Low | Low | Moderate |
| Possible | Low | Moderate | High |
| Likely | Moderate | High | High |

**Key terms for the written decision**

- **Risk assessment documentation** is the record of what could happen, why and with what result. **Asset value** states the benefit at stake. A **threat description** identifies the source of harm and its potential action.
- A **final rating** summarizes a single risk. A final rating can be a label, a **scaled score** such as 7 on a 10-point scale, or a **monetary value**, an amount in a stated currency.

| Field | Record 1 · Public reading schedule | Record 2 · Draft shelf labels |
| --- | --- | --- |
| Asset and value | Accurate directions for 400 visitors to a one-day program | Draft labels representing half a day of staff work |
| Threat | A group seeking publicity has announced an effort to interrupt the event. | A disgruntled former volunteer might spoil the draft. |
| Weakness and possible use | A public suggestion form publishes changes without review. False times could replace the real ones. | A former volunteer still has edit rights, but only at a supervised staff terminal during an approved visit. The person could change the labels there. |
| Likelihood | **Likely.** A motivated group can use an ordinary form repeatedly with little skill. | **Possible.** The permission makes alteration credible, but arranging a supervised visit limits opportunity. |
| Impact | **Severe.** A false time could force cancellation and undermine confidence in future events. | **Substantial.** Staff would spend half a day rebuilding the draft. |
| Final rating | **High.** Read across likely to severe. | **Moderate.** Read across possible to substantial. |

**Common confusion.** A free event can look worthless in an inventory of sales. Marking its likelihood *unlikely* because there is no money to steal ignores the group's desire for an audience. At severe impact the wrong row gives *moderate*. Both repairs now look equally pressing. If staff fix label permissions first, the program can be lost before anyone reviews the form. With the corrected rating, Mira puts publication review first.

**Worked example · Put a price on annual risk**

Pinecross also lends 40 laptops worth $400 each. Anyone can take one from an open pickup shelf without checking it out. Past records suggest six such thefts per year. Each replacement costs $400 plus $50 of staff time to prepare it. At that frequency the final rating is **6 losses per year × $450 per loss = $2,700 per year**. The $16,000 value of the whole fleet answers a different question. It tells Mira what all 40 machines cost, even though she expects to replace only six.

### Decide what to do about the risk [coverage: LO-2.1.E, EK-2.1.E.1, EK-2.1.E.2, EK-2.1.E.3, EK-2.1.E.4, EK-2.1.E.5, EK-2.1.E.6]

**Key terms for the four responses**

| Decision | What changes? | Library example |
| --- | --- | --- |
| **Avoid** | **Risk avoidance** ends the activity that creates a particular exposure. The **mission** is the organization's essential purpose, which limits what it can give up. | Retire an optional public submission service. Giving up lending itself would defeat the library's purpose. |
| **Transfer** | **Risk transference** shifts a burden to another party. **Insurance** pays covered losses under an agreement. A government or **consumers**, the users of a service, can also bear costs that an organization transfers. | A policy covers part of the expense of rescheduling. Publication errors remain possible. |
| **Mitigate** | **Risk mitigation** uses **security controls**, protective measures that reduce the chance or size of a loss. | Keep submissions and require staff approval before publication. |
| **Accept** | **Risk acceptance** means deciding to live with an exposure within tolerance. | Keep draft rework on the list of costs the library can absorb. |

**Key terms for the trade-off**

- **Residual risk** is exposure left after avoidance, transfer and mitigation. **Absolute security** would rule out every loss, an unattainable guarantee.
- **Expected loss** is the average harm anticipated over a period. To test whether a safeguard is **cost-effective**, total what it will cost to buy and run over a period and set that against the loss the attack would be expected to cause in the same period; the safeguard pays its way only if its total is the lower figure. When a safeguard would stop only some of the loss, weigh the part it saves against its total instead.

**Course rule.** There are four responses. Acceptance can be the original decision or the decision to live with the residual risk after other measures bring it within tolerance. Transferring a cost can lower the library's own bill while leaving the underlying disruption just as likely.

Suppose a separate scheduling error has a one-in-four chance each year of costing $800, with at most one such loss a year. The expected annual loss is $200. If review cuts the chance to one in twenty, that falls to $40. A first-year cost of $60 to set up and $50 to maintain comes to $110, below the $160 saved. The library gains $50 in expected value. Check staff time too. A review no one can sustain will deliver little of the projected benefit.

### Classify a protection three ways [coverage: LO-2.1.F, EK-2.1.F.1, EK-2.1.F.2, EK-2.1.F.3]

Start with the property you need to preserve. A library can publish accurate opening hours for everyone while keeping loan histories private. Both kinds of record must be accessible when staff need them.

**Key terms for the three goals**

- **Confidentiality** limits access to approved people, systems and processes. Exposure of information can enable **data theft**, unauthorized taking of information, or give someone the chance to destroy it.
- **Integrity** keeps information accurate and trustworthy. **Data manipulation** changes information improperly, such as altering a recorded start time.
- **Availability** lets authorized users get information or service when needed. **Downtime** is the interval a service is out of use.

Next identify the kind of protection, then its job in the incident. A camera and a lock can be the same type and perform different functions.

**Key terms by type**

- A **physical control** protects a place or object. Examples include a lock, fence, camera, guard or vehicle barrier called a bollard.
- A **technical control** protects digital resources. Encryption makes information unreadable without the right key, anti-malware tools counter harmful software and firewalls filter traffic.
- A **managerial control** directs how people manage protection. A **password policy** sets rules for selecting, keeping and changing secrets. An **incident response plan (IRP)** assigns actions when something goes wrong. An **access review** is a scheduled check that people still need their permissions.

**Key terms by function**

- A **preventative control** acts ahead of harm. Locks restrict entry and encryption protects information from being read.
- A **detective control** identifies suspicious events. An intrusion detection system (**IDS**) raises alerts. **Security information and event management (SIEM)** brings records together to find related events. A camera lets a guard see an entry.
- A **corrective control** fixes a problem or restores operation. **Vulnerability patching** applies software fixes to known weaknesses. Repairing a faulty card reader also qualifies.
- An intrusion prevention system (**IPS**) can intervene to halt an attack. The framework assigns IPS to the corrective category.

**Course rule.** Type and function answer independent questions. The name and blocking behavior of an IPS suggest prevention, but classify it as **corrective**. IDS and SIEM are detective. A visible camera may discourage someone, yet its assigned function is also detective. Locks and encryption are preventative. A scheduled access review is managerial by type. The framework assigns it no specific function, so look for what the reviewer actually does before inferring one.

**Worked example · Classify the action in each work order**

| Work order | Main goal here | Type and function | Reason |
| --- | --- | --- | --- |
| Fit a lock on the loan cabinet. | Confidentiality | Physical, preventative | Stops unapproved readers reaching the records. |
| Alert on unexpected timetable edits using a SIEM. | Integrity | Technical, detective | Reveals a possible change after the editing event appears in the records. |
| Repair the reader that keeps staff out of the equipment room. | Availability | Physical, corrective | Restores authorized entry. |

The requirement to check the reader each month is managerial. Separate that written requirement from the repair itself.

### Why a second protection matters [coverage: LO-2.1.G, EK-2.1.G.1, EK-2.1.G.2, EK-2.1.G.3, EK-2.1.G.4]

A door lock cannot correct a mistaken publication. Training helps an editor spot an odd request, while a separate approval step can catch an error the editor missed. If a laptop disappears, encryption may still protect the records inside. Each choice answers a different part of the problem.

**Key terms for layered protection**

- A **control** is a safeguard. **Defense in depth**, also called **layered defense**, mixes control types to address different threats and give one safeguard a chance to cover another's failure.
- To **bypass** a safeguard is to get past it. **Resilience** is the ability to withstand trouble and limit the harm even when something fails.

**Course rule.** Use the grouping the question names. Never convert one grouping into the other. The **statement grouping** names six layers without specifying their contents. The following associations are memory aids.

![Six named layers. Human and physical accompany four technical layers, network, device, application and data.](../assets/unit-2-defense-layers.svg)

- The **human layer** concerns people and the **physical layer** concerns the surroundings.
- The **network layer** concerns connections and the **device layer** concerns individual machines.
- The **application layer** concerns programs and the **data layer** concerns the information they use.

The **figure grouping** uses a five-group classification to organize controls. It includes governance, combines data with applications and has no separate human group. A control can appear in several rows. Read the grouping specified in a problem before classifying anything.

| Key term in the five-group classification | Controls filed there |
| --- | --- |
| The **Policy/governance group** covers organizational rules. | Password and acceptable-use policies |
| The **Data and applications group** covers information and software. | Encryption, access controls and data loss prevention (DLP) tools that guard against information leaving improperly |
| The **Network group** covers communications. | Authentication to check identity, encryption, firewalls and segmentation to separate parts of a network |
| The **Device group** covers a single machine. | Endpoint detection and response (EDR) tools that spot and address device threats, authentication, anti-malware software and a firewall on the host |
| The **Physical perimeter group** covers protected boundaries. | Locks, guards, gates, fences and cameras |

### Check yourself [coverage: LO-2.1.A, EK-2.1.A.5, LO-2.1.B, EK-2.1.B.3, LO-2.1.C, EK-2.1.C.4, LO-2.1.D, EK-2.1.D.7, LO-2.1.E, EK-2.1.E.3, LO-2.1.F, EK-2.1.F.2, EK-2.1.F.3, LO-2.1.G, EK-2.1.G.4]

1. A visitor's entire reason for an exception is that every other branch gave one. Which tactic supplies the pressure?
2. An outside group pays a clerk to misuse the clerk's approved access. Which label fits the clerk, and why?
3. Investigators find a way for an intruder to return to the same machine without repeating the original entry. Which phase does this establish?
4. In the Pinecross rating table, move from possible to unlikely for the draft shelf labels. The loss stays at half a day of rework. Which impact column applies, and how does the rating change?
5. A contract makes a third party pay for canceled sessions. What response does the payment clause represent?
6. A proposal pairs an IPS with a camera watching the cabinet that houses it. What type and function does the framework assign to each?
7. In the five-group classification, where would Mira look for a rule about acceptable use?

**Answers**

1. Consensus. The request rests on fitting in with peers. Scarcity might sound plausible if you imagine a limited number of exceptions, but the visitor mentions no shortage.
2. Insider. Recruitment by outsiders leaves the clerk's original authorized access central to the case.
3. Persistence. A durable way back in extends access beyond the first entry.
4. Stay in the substantial column. Moving from the possible row to the unlikely row drops the rating from moderate to low.
5. Transfer. The clause moves the financial burden while the chance of cancellation can stay the same.
6. The IPS is technical and corrective under this framework, even when it can block traffic. The camera is physical and detective because it watches the space for suspicious activity.
7. Policy/governance. An acceptable-use rule states what the organization permits.

## 2.2 Physical Vulnerabilities and Attacks [coverage: LO-2.2.A, LO-2.2.B, LO-2.2.C]

Look at the library from both sides of a staff door. A person in the public queue might see a screen without entering the office. A person in the office might see no sensitive information but have access to the cabinet keys. Draw the boundary around what matters, then ask who can see it, touch it or interrupt its use.

### Follow the people at the door [coverage: LO-2.2.A, EK-2.2.A.1, EK-2.2.A.2, EK-2.2.A.3, EK-2.2.A.4, EK-2.2.A.5, EK-2.2.A.6]

**Key terms for entry**

- A **physical attack** uses access to a place, object or view to cause harm. **Social engineering** manipulates someone into making a decision that helps an adversary. The two often occur together when a stranger seeks entry.
- An **authorized individual** has permission to enter a particular **restricted area**, a space reserved for approved people. An **access token** is something carried to demonstrate permission, such as a badge. Entering without permission is **unauthorized access**.
- **Piggybacking** happens when someone deceives an authorized person into deliberately admitting them. **Tailgating** happens when an intruder follows someone in unnoticed.

**Course rule.** People sometimes use these two door terms interchangeably. In this course, decide what the authorized person knew about the *entry*. A clerk may see the visitor and be completely wrong about the visitor's right to enter. The clerk's awareness of letting someone through is the crucial clue.

**Worked example · Three accounts of one doorway**

| Report from the shift | Conclusion | Why |
| --- | --- | --- |
| A clerk believed a visitor carrying bulky returns had left a badge upstairs. The clerk waved the visitor through. Security later confirmed the visitor had no permission. | Piggybacking | The explanation persuaded the clerk to grant entry. |
| A clerk reviewing a recording was surprised to see a stranger follow through the doorway. The clerk had seen no one enter behind them. | Tailgating | The clerk never noticed the follower. |
| A counter recorded two people during one door opening. There is no witness account. | Investigate further | This tells us neither whether both had permission nor what either person noticed. |

A badge story and a supposed inspection errand can each sound plausible. Staff should follow the visitor procedure and let the designated person verify access.

**Key terms for what else can be taken**

- **Shoulder surfing** means observing private information as someone reads or enters it. A **camera** captures a view of a place. The observer could study a recording later. No doorway crossing is necessary.
- **Dumpster diving** means searching discarded material for useful information. **Physical trash** includes thrown-away objects like a spoiled printout listing people's names.
- An **access card** is a credential a reader checks for permission. **Card cloning** duplicates an access card's credential. Where the card alone authorizes entry, a working duplicate carries the same reach as the original, including every room it opens. If the original holder was at home with the card when a door opened, a clone is one possible explanation. The reader alone cannot identify who presented the credential.

### Connect a physical weakness to a digital consequence [coverage: LO-2.2.B, EK-2.2.B.1, EK-2.2.B.2, EK-2.2.B.3, EK-2.2.B.4, EK-2.2.B.5]

When a loan terminal goes dark, separate the cause from the outcome. A storm and deliberate damage can interrupt the same service. A failed terminal alone gives no basis for accusing a person.

**Key terms for causes and outcomes**

- A **threat** is a potential source of harm. A threat can be a **human adversary**, someone intending harm, or a **natural disaster**, a damaging event such as a flood. Water can ruin computers, destroy the only copy of a record and interrupt service.
- A **vulnerability** is a weakness that could be exploited. One example is storing essential equipment in a room that floods. A **compromise** occurs when an asset loses protection. The same weakness can lead to several outcomes.

| Four forms of compromise | What Mira finds | How we apply the three security goals here |
| --- | --- | --- |
| 1. Unauthorized access to a space or data | Someone enters the records room without permission. | The entry is a physical breach. Confidentiality is at risk even if no one can show that a record was read. |
| 2. **Unauthorized modification** changes something without permission. | Someone changes the return date on a loan. | Integrity fails because staff can no longer trust the date. |
| 3. **Disruption of services** interrupts work people depend on. | The checkout desk loses power. | Availability fails for borrowers waiting to check out. |
| 4. **Theft** takes property or information without permission. Destruction makes a resource unusable. | Someone steals or breaks the only loan terminal. | Availability fails in either case. Encryption may still protect the confidentiality of stored records. |

**Key terms for reading a facilities report**

- **Power disruption** interrupts the electricity a device needs. In an electrical panel a **fuse** breaks the circuit by melting under excess current. A **breaker** is a protective switch that interrupts a circuit.
- A **substation** is a point where electricity is switched or distributed. A **transformer** changes voltage between parts of the supply system.

Mira groups power incident reports by where the loss occurred. Tampering with panel fuses or breakers, disconnected or cut supply cables, and damage to a substation or transformer can each deprive machines of electricity. What stops depends on what that part feeds. One dead terminal might leave another desk working. A wider outage could suspend every checkout. Facilities staff handle electrical faults.

**Key terms for a desk inspection**

- **Sensitive information** needs protection from disclosure. **Copying** creates a second version. A paper list still in its usual place can have lost confidentiality.
- A **port** can be a physical connector on a device or a numbered logical endpoint for network traffic. A **keylogger** records keystrokes and can expose private input. An **external drive** is separate storage that connects to a computer. An untrusted drive can carry malware capable of collecting data or giving someone control. The term **malware** covers software intended to cause harm or unauthorized access.
- **Physical destruction** damages hardware beyond use. Services on it stop, and information stored only there may be lost.

Inspect the *reach* of each weakness. When visitors can touch an unattended terminal, staff need to account for attached devices as well as the screen and papers. A sign-in rule by itself does little for a printed list or a damaged power cable.

### Write a physical risk finding [coverage: LO-2.2.C, EK-2.2.C.1, EK-2.2.C.2, EK-2.2.C.3, EK-2.2.C.4]

**Key terms for rating exposure**

- **Physical access** is the ability to reach a place or object. **Technical controls** are digital safeguards. Several **layers**, successive protections, can lose effectiveness together when someone can handle the equipment.
- **Restricted access** sets limits on who belongs in an area. **Controlled access** enforces limits on who may enter. A sign can announce the restriction while an unstaffed, open doorway leaves it unenforced.
- Use **high risk** when the evidence shows serious harm is likely, taking account of the asset and its safeguards. Here it applies when inadequate access protection exposes sensitive resources directly.
- Use **moderate risk** for meaningful but constrained exposure or harm. In this unit, moderate risk applies when a **noncritical** item, something of little importance by itself, offers a foothold. A **foothold** is an initial route to other resources.
- Use **low risk** where little harm is likely. In this unit, low risk requires both **low value**, little worth at stake, and **unlikely exploitation**, little chance of the weakness being used.

**Worked example · Mira's walk-through notes**

**Course rule.** Use the physical criteria above for these findings. The library's earlier grid belongs to its scheduling exercise. Cover the final column and write a finding that explains both the opportunity and what could be lost.

| Exposure | Opportunity and likely consequence | Rating and reason |
| --- | --- | --- |
| A drawer of confidential address changes stands open beside the public copier. | Visitors wait beside it all day. Reading the slips is easy and would expose private addresses. | **High.** Sensitive information is within direct reach without adequate control. |
| A cheap key on an unattended returns cart opens a staff corridor. The records room beyond it has a separate lock. | Anyone near the cart could take it. It gives a credible first step into the building's staff areas, though the key itself is cheap and the records remain locked. | **Moderate.** The danger is the route onward. |
| A spare plastic sign holder sits loose in a locked, rarely used closet. | Few people enter. Taking it would gain no other access and cost little to remedy. | **Low.** Both the opportunity and the consequences are small. |

**Common confusion.** Using the replacement cost alone puts the key beside the sign holder. That mistake leaves the corridor exposed. If instead the key directly opened an unattended drawer of private records beside the queue, the facts would justify high risk. Ask what remains between the exposed object and the sensitive asset.

### Check yourself [coverage: LO-2.2.A, EK-2.2.A.2, EK-2.2.A.3, EK-2.2.A.6, LO-2.2.B, EK-2.2.B.1, EK-2.2.B.4, LO-2.2.C, EK-2.2.C.3]

1. A visitor invents a repair appointment. An employee believes the story and deliberately ushers the unauthorized visitor inside. Which entry term fits?
2. Where a card alone grants access, which rooms can a working copy open compared with the original?
3. Staff find every confidential slip in the drawer after a stranger photographed them. Which of confidentiality, integrity or availability did the photograph compromise?
4. Floodwater ruins a terminal kept on a basement floor known to collect water. Which fact is the threat and which is the vulnerability?
5. An unattended, inexpensive token admits its holder only to a passage toward other staff rooms. Why would recording just its purchase price give a poor risk estimate?

**Answers**

1. Piggybacking. The employee knowingly let someone in because of deception. An unnoticed follower would indicate tailgating.
2. The duplicate carries the original card's permissions. It supplies no additional rights to rooms outside that set.
3. Confidentiality. The photograph made another copy while leaving the papers intact.
4. The flood is the threat. Keeping the terminal where water collects is the weakness that exposed it.
5. The token provides a foothold toward other resources. That credible onward route makes this a moderate physical risk despite low replacement cost.

## 2.3 Protecting Physical Spaces [coverage: LO-2.3.A, LO-2.3.B]

The address slips beside the copier need immediate attention. A camera could show who read a slip, but the address would already be exposed. Moving the slips out of reach changes what can happen on the next shift. Start with a sentence about the harm you want to prevent. Then describe what someone will do differently or what a device will enforce.

### Turn a rule into a habit [coverage: LO-2.3.A, EK-2.3.A.1, EK-2.3.A.2]

Policies and training are managerial protections. A policy sets expectations. Training gives people practice applying them, especially when following the rule feels awkward. At a busy library, declining to hold a staff door can feel rude. Staff can offer directions to the public desk while leaving the permission check to someone authorized to make it.

**Key terms for staff practice**

- **Security awareness training** teaches people to recognize danger and rehearse a safe response. **Phishing** uses misleading messages to induce risky actions.
- **Badging** means presenting a badge for an access decision. Each person uses their own authorization. Staff should never admit someone else on their badge.
- **Device theft** is the unauthorized taking of equipment. Securing a portable device before walking away protects the equipment even if the screen is already locked.

Mira practices three moments in an ordinary shift. A message asks for an exception to the visitor rule. She checks it through the library's known contact process. A visitor approaches a staff entrance. She directs the visitor to check-in. At closing, she accounts for the shared tablets and locks them away. Each practice ends with an action another employee could observe.

**Key terms for the desk**

- A **workstation security policy** sets rules for the equipment, information and immediate surroundings at a work position. A **clean desk policy** requires people to put sensitive papers away when they are no longer under direct supervision.
- A **privacy screen filter** limits how much someone off to one side can see. Someone directly behind the user may still have a clear view.
- A **surge protector** limits brief spikes in voltage reaching equipment. An **uninterruptible power supply (UPS)** uses stored energy to keep attached equipment running for a limited time when the ordinary supply fails.

**Worked example · Write two tiers of the desk policy**

Mira drafts a policy using the most sensitive information handled at a station to set its tier. A station that sometimes handles private records needs the stronger rules even during a quiet shift.

| Where the rule applies | What the worker must do | What Mira can check |
| --- | --- | --- |
| Every station, including public program lookup | Lock the screen whenever leaving it unattended. Clear private papers and secure portable equipment. Use the assigned surge protection or UPS. | At handoff, the departing worker locks the screen, stores slips and accounts for the tablet. The power equipment matches the station plan. |
| Address changes on `desk-01` | Keep every rule above. Turn the display away from the line, use a privacy filter, put each completed slip directly in locked storage and keep the station on its assigned UPS. | Test the view from the queue with a blank practice form. Check that storage is available and the station is on backup power. |

**Common confusion.** A tidy stack of private forms is still readable. A clean desk rule concerns exposure. A filter narrows the viewing angle, a screen lock protects an unattended session, and a cabinet keeps paper out of reach. Each addresses a different way information could escape.

### Choose a control by what would change [coverage: LO-2.3.B, EK-2.3.B.1, EK-2.3.B.2, EK-2.3.B.3, EK-2.3.B.4, EK-2.3.B.5, EK-2.3.B.6]

**Key terms for control selection**

- **Control selection** means matching a safeguard to a particular weakness and the harm that could follow.
- To **prevent** is to stop harm before it happens. To **detect** is to notice an event. To **correct** is to repair a problem or restore normal service.

**Course rule.** A fence, gate or bollard can deter an attempt at the perimeter. Deterrence describes an effect here. The framework recognizes only three functions, so there is no fourth category called “deterrent.” At the door, ask who can pass. At the desk, ask who can touch the equipment.

**Key terms from the property line to the desk**

- To **deter** is to discourage an attempt. A **fence** marks and obstructs a boundary. A **gate** controls a crossing through a fence or wall. A **bollard** is a sturdy post that limits vehicle passage.
- A **lock** secures an opening or fastens an object in place. A **server cabinet** is an enclosure for computing equipment. Locks can protect the room, the cabinet inside it and individual machines against removal.
- A **badge** carries an access credential. A **card reader** checks a badge credential against permissions and refuses unauthorized badges. A card reader's **access log** records which badge was presented, at which entrance and when.
- An **access control vestibule** is a small entry space with controlled doors that separate admission steps. A **turnstile** meters people through a passage one at a time. Both make it harder for an extra person to pass on a single approval.
- A **USB port** is a device connection that can carry data. An **external drive** is separate storage that connects to a computer. The term **malware** covers software intended to cause harm or unauthorized access. Such a drive might carry it. Disabling unused USB data ports closes that route from drive to machine.

**Worked example · Read a door decision**

The library grants Mira's badge access to the staff corridor during the day. Only equipment staff have server room access. The controller lists the badge assigned to `mvale` in both rows below.

| Time | Entrance | Decision | Reason |
| --- | --- | --- | --- |
| 10:05 | Staff corridor | Grant | The badge has daytime corridor permission. |
| 10:06 | Server room | Deny | The corridor grant gives no equipment-room permission. |

Should staff repair the server room reader because the same badge worked a minute earlier? Check the permissions for each entrance. Both decisions match the policy. The corridor grant tells us the badge could unlock that door. To tell whether Mira herself walked through, staff would need another source, such as a guard who recognized her at the crossing.

### Keep a critical desk running [coverage: LO-2.3.B, EK-2.3.B.7, EK-2.3.B.8]

**Key terms for power and priorities**

- A **power outage** is a loss of normal electricity. A **power generator** produces electricity for selected critical loads or an entire building, depending on its capacity. A UPS can keep one device running during the wait for a generator.
- **Severity** measures how bad the harm would be. **Cost** includes purchase and operation. To **prioritize** is to rank work by the risks it reduces and the resources it consumes.

**Worked example · Follow a power interruption**

For a planned exercise, the station's UPS can supply its actual load for eight minutes. The building generator serves the station's circuit after three minutes. Assume the other systems the desk needs remain available.

| Elapsed time | Normal supply | What powers the desk? |
| --- | --- | --- |
| 0 minutes | Lost | The UPS immediately draws on stored energy. |
| 3 minutes | Still out | The generator supplies the circuit. The UPS has bridged the gap with five minutes of reserve. |
| 12 minutes | Still out | The running generator keeps the circuit supplied beyond the original battery time. |

**Common confusion.** A surge protector alone supplies no energy during a blackout. A generator with a startup delay can leave a gap. The UPS covers that delay only if it can support the actual equipment for long enough. If startup took ten minutes, the eight-minute UPS would leave a two-minute gap.

Mira has $350 to put the plan into practice this month. The library already has a generator. The following fictional quotes include the first month's upkeep.

| Proposed improvement | Harm addressed | Cost | Decision |
| --- | --- | --- | --- |
| Locking storage at the copier | High risk of immediate address disclosure | $120 | Fund first and move the slips now. |
| UPS at the critical service desk, `desk-01` | Repeated three-minute interruptions force lengthy restarts. | $210 | Fund second to cover the measured delay. |
| Lock for the spare sign holder | A small, unlikely loss | $30 | Defer. The two higher priorities leave $20. |

The cheapest purchase would crowd out one of the first two. The reasoning depends on the consequences and the quoted coverage. If the generator did not serve the desk, the same UPS would buy only eight minutes and the decision would need another look.

### Check yourself [coverage: LO-2.3.A, EK-2.3.A.1, EK-2.3.A.2, LO-2.3.B, EK-2.3.B.4, EK-2.3.B.6, EK-2.3.B.7, EK-2.3.B.8]

1. A relief worker asks to use Mira's badge while waiting for a replacement. What should Mira do?
2. A worker locks the screen at lunch but leaves a completed change form facing up. Which rule still needs attention?
3. At noon the corridor reader grants access to Mira's badge. A working door sensor shows the door stayed closed until the grant expired. Can both records be accurate? Should staff count a crossing here?
4. A public lookup terminal needs no removable storage. Which change closes the route from a plugged-in drive?
5. If a UPS supports the desk for six minutes and the generator supplies its circuit after nine, how long is the gap? Why does the gap matter when comparing quotes?

**Answers**

1. Keep the badge and direct the worker to the approved replacement or visitor process. Each person needs individual authorization.
2. The clean desk rule. Put the form in protected storage so an onlooker cannot read it.
3. Yes. The reader can release the lock even if nobody pushes the door open. Count one approval and zero crossings through that door during the grant.
4. Disable the unused USB data ports. The drive then has no data connection through those ports.
5. Three minutes. A cheaper unit that runs out early still allows a shutdown, so its price alone gives a poor measure of its value.

## 2.4 Detecting Physical Attacks [coverage: LO-2.4.A, LO-2.4.B, LO-2.4.C]

A door stayed open for 18 seconds. Is that long? Mira needs a comparison for that door, evidence of what happened during the interval and a way to contact someone who can respond. A useful detection plan starts with what the team needs to see, who will notice and how they can check an alert.

### Match the observer to the question [coverage: LO-2.4.A, EK-2.4.A.1, EK-2.4.A.2, EK-2.4.A.3, EK-2.4.A.4]

Pinecross has a public lobby, a staff corridor and a rarely visited room for computing equipment. Tracking every movement in the lobby would keep security busy all day. A single movement inside the closed equipment room could deserve an immediate look.

**Key terms for the four detection methods**

- A **camera** captures a view of a place. **Monitoring** means watching a camera feed as events happen. **Recording** saves images for later use. An **after-incident investigation** reconstructs what happened once a problem comes to light.
- A **security guard** is a person posted to watch over a space who can step in, by questioning someone, blocking a door or calling for help, when something looks wrong.
- A **motion sensor** signals movement in its detection area. Its alert tells staff when and where to look.
- An **employee** is a member of the workforce. Someone familiar with a work area may be the first to notice an **unauthorized person**, someone without permission to be there, and can notify security.

**Worked example · Two uses for one camera**

During desk hours, a guard watching the live corridor feed sees a stranger enter the staff corridor and alerts the team nearby. That evening an employee reports a missing tablet. A reviewer goes back to the saved corridor images to see whether anyone carried a tablet out. Live viewing gave the team a chance to respond promptly. Saving the images made the later question answerable. A camera aimed at the entrance alone may show a person arriving while leaving the shelf itself out of view.

**Common confusion.** An unfamiliar face is a reason to check permission. An authorized substitute may be new to everyone on duty. Conversely, someone familiar can enter a room outside their assigned area. Describe what you observed and let staff verify authorization.

### Decide where to watch [coverage: LO-2.4.B, EK-2.4.B.1, EK-2.4.B.2, EK-2.4.B.3, EK-2.4.B.4]

**Key terms for the site walk**

- **Coverage** is the area a camera can see. A camera's **angle** is the direction and perspective of its view. **Tampering** means interfering with equipment, for example by moving it out of alignment.
- **Ingress** means entry and **egress** means exit. Check both directions when judging whether a recording will answer a question.
- A **high-traffic area** has frequent activity. A **false alarm** signals a possible security problem when there is none. A **server room** houses computers that provide services to other systems and may see little foot traffic.
- A **stationary guard** stays at an assigned post. A **chokepoint** is a place where several paths narrow to a single crossing. A **patrolling guard** moves through an area, such as the **perimeter**, the outer boundary of a site.

**Worked example · Compare positions before buying equipment**

![In the proposed plan a guard and camera cover the crossing from the lobby to the staff corridor. The corridor leads to the server and records rooms, each with its own camera and motion sensor. A patrol circles the building.](../assets/unit-2-library-floorplan.svg)

Trace the route from the front door to the records room. The lobby camera covers the front entrance. The corridor camera shows the crossing and the room doors. Once a door closes, only a camera inside that room can show what happens there.

| Place and question | Choice | What could go wrong with another placement? |
| --- | --- | --- |
| Lobby entrance and exit · Who crossed and in which direction? | Cover both directions with a view of the threshold and the people crossing it. Mount the camera where casual interference is difficult. | A high view of the whole lobby might show only heads. A low, reachable mount invites interference. |
| Door between lobby and staff corridor · Who needs a permission check? | Post a stationary guard where everyone must pass. The guard can also watch a valuable display beside that point. | A guard walking a long route would leave the crossing unattended between visits. |
| Outside wall and grounds · Has anything changed along the boundary? | Use a patrolling guard to cover several outdoor stretches. Varying the rounds makes the guard's return harder to predict and puts an intruder under time pressure. | A single fixed post cannot see around the entire building. |
| Server room after closing · Is anyone moving inside? | Pair a motion alert inside the room with a camera view of the interior. | In the lobby, routine visitors would trigger so many alarms that staff might overlook a genuine one. |

Try a harmless walk-through. Have an authorized employee carry an empty return tray across the doorway in each direction. Can a reviewer distinguish arrival from departure and tell whether the tray left the room? A wider image is useful only if the details needed for the decision remain visible.

**Key terms for protections at the same sites**

- A **lock** secures an opening or fastens an object in place. Fit one at every entrance to a sensitive space. If a room also has a delivery door, secure it too.
- An **access control vestibule** is a small entry space with controlled doors that separate admission steps. Consider it at the most sensitive boundaries to impede piggybacking and tailgating. **Piggybacking** happens when someone deceives an authorized person into deliberately admitting them. **Tailgating** happens when an intruder follows someone in unnoticed.

**Course rule.** Locks and vestibules appear in the placement discussion because they protect the same doorways. Both are primarily preventative. The four detection methods are cameras, guards, motion sensors and alert employees.

### Read the door records and test an explanation [coverage: LO-2.4.C, EK-2.4.C.1, EK-2.4.C.2, EK-2.4.C.3]

**Key terms for combining evidence**

- An **electronic badge** supplies a credential to a reader. A **door sensor** measures when a door opens and closes. An **entry log** links events such as badge use, location and time. Here it includes the duration supplied by the sensor.
- A **motion detector** reports movement. To **verify** an alert is to look for independent evidence that confirms or explains it.
- A **physical breach** is a violation of a protected boundary. Camera **footage** is the sequence of images showing activity. **Facial recognition** compares face images and can alert staff to a possible unauthorized entrant. Check a match or a failed match against other evidence.

**Worked example · The long opening**

Mira reviews the staff corridor door after a shift when the proposed guard post was still vacant. Routine single-person openings there take three to six seconds. The library flags openings **longer than eight seconds** for review, allowing a little extra time. This rule is local to this door. The clocks on the door, camera and room detector agree. Each row below represents one approved badge presentation and the opening that followed. Mira has hidden account names other than her own in this copy.

| Row | Door opened | Badge | Open seconds |
| --- | --- | --- | --- |
| 1 | 08:12:10 | `mvale` | 4 |
| 2 | 09:46:20 | Withheld | 18 |
| 3 | 11:23:02 | `mvale` | 8 |
| 4 | 14:07:30 | Withheld | 13 |
| 5 | 15:35:11 | `mvale` | 5 |

**First pass.** Compare each duration to the rule. Rows 2 and 4 exceed eight seconds. Row 3 is longer than usual but exactly at the cutoff. It stays out of the automatic review list. Short entries cannot guarantee that everyone had permission.

**Second pass.** Add the durations to the opening times. Review 09:46:20 through 09:46:38 and 14:07:30 through 14:07:43, with a little time on either side. The first interval shows one employee guiding a loaded book cart through. The employee was authorized. The longer opening has an ordinary explanation.

**Third pass.** In the second interval, the camera shows a second person passing behind the badge holder. At 14:07:52 a detector signals movement inside a normally empty records room off the corridor. Security checks the live room feed, sees the second person and sends a guard. The guard finds a broken lock on the records room door and confirms the person lacked permission for both spaces. Saved images let Mira trace the person's route from the entrance to the records room and see which cabinet they approached.

**Fourth pass.** A separate reader record shows a denial at 14:07:25, five seconds before row 4. Denials appear separately because the lock stayed shut. Review the earlier footage too. It shows the follower presenting a badge before stepping aside. The timing alone could have linked two unrelated visitors.

**Finding.** Row 4 merits investigation even though row 2 lasted longer. The duration suggested extra passage, the images established who moved where, and the authorization check established a breach. The badge holder reports being unaware of the follower, which supports tailgating. If the holder had been deceived into deliberately admitting the person, the same timings could fit piggybacking. Seeing someone approach a cabinet does not establish that records were taken.

### Check yourself [coverage: LO-2.4.A, EK-2.4.A.1, LO-2.4.B, EK-2.4.B.2, EK-2.4.B.4, LO-2.4.C, EK-2.4.C.2, EK-2.4.C.3]

1. A report arrives two days after a missing display was last seen. What camera capability lets a reviewer retrace the exit?
2. Where should a single guard stay if the main need is continuous observation of the only crossing into the staff zone?
3. What makes an open reading room a poor site for an all-day motion alarm, and where would the same alarm help more?
4. The corridor rule flags openings longer than eight seconds. Of 7, 8 and 11 seconds, which would the library flag, and what can the time alone establish?
5. A motion alert coincides with a scheduled delivery. What should the reviewer check before closing the alert?

**Answers**

1. Recording. Saved footage covering the exit can be replayed even if no one noticed the departure live.
2. Put a stationary guard at that chokepoint. Patrolling elsewhere would leave gaps in observation.
3. Ordinary readers generate repeated false alarms that can dull the response. A normally empty server room is a better choice.
4. Only 11 seconds exceeds eight. It establishes an unusually long opening under this rule. Person count, permission and awareness require other evidence.
5. Look at the live or saved camera view for the alerted place and time and verify the people and activity against the authorized delivery. A calendar entry alone cannot explain every movement.
