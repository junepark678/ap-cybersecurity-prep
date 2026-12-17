---
unit: 2
title: Securing Spaces
topics:
  - "2.1 Cyber Foundations"
  - "2.2 Physical Vulnerabilities and Attacks"
  - "2.3 Protecting Physical Spaces"
  - "2.4 Detecting Physical Attacks"
---

# Unit 2: Securing Spaces [coverage: LO-2.1.A, LO-2.1.B, LO-2.1.C, LO-2.1.D, LO-2.1.E, LO-2.1.F, LO-2.1.G, LO-2.2.A, LO-2.2.B, LO-2.2.C, LO-2.3.A, LO-2.3.B, LO-2.4.A, LO-2.4.B, LO-2.4.C]

This unit gives you the vocabulary that the rest of the course keeps reusing, then applies it to physical spaces: buildings, rooms, desks and the devices in them. Topic 2.1 is the foundation and is the longest part of the guide. Topics 2.2 to 2.4 follow one arc: how a physical space is attacked, how it is protected, and how an attack on it is noticed.

Each topic has the same parts:

1. A plain explanation of every idea the course expects you to know, with the framework ids it teaches in the heading.
2. At least one worked example built on one invented organization (below).
3. Common confusions, each stated as a contrast and then corrected.
4. "Check yourself" questions. Write your answer down before you read ours, which sit at the end of the topic.
5. Key terms with definitions.

**Where this course differs from everyday usage.** In a few places the course uses a word more narrowly than people usually do, or files something in a category you might not expect. Those places are marked with **Course rule** in the text. On the exam, the course rule wins.

**The running example.** Every example in this guide takes place at **Pinecross Library**, an invented public library branch. Mira Vale coordinates the branch's computers and signs in as `mvale`. The circulation desk computer in the lobby is named `desk-01`. The staff network uses addresses in `10.42.0.0/16`, and the library's internal website lives under `pinecross.test`. Badge numbers such as `B-0412` and door labels such as `D3` are invented too. None of these refers to a real place, person or system.

## Topic 2.1: Cyber Foundations [coverage: LO-2.1.A, LO-2.1.B, LO-2.1.C, LO-2.1.D, LO-2.1.E, LO-2.1.F, LO-2.1.G]

This topic sets up the questions that every later unit asks again:

- How do people get manipulated?
- Who attacks, and why?
- What steps does an attack go through?
- How big is a given risk?
- What can an organization do about it?
- How are protections sorted?
- Why should protections be stacked?

If you learn these labels precisely now, the later units get much easier, because exam questions often hinge on telling two neighbouring labels apart.

### Seven social engineering tactics [coverage: LO-2.1.A, EK-2.1.A.1, EK-2.1.A.2, EK-2.1.A.3, EK-2.1.A.4, EK-2.1.A.5, EK-2.1.A.6, EK-2.1.A.7, EK-2.1.A.8]

**Social engineering** attacks the person instead of the machine. Every social engineering attack uses **psychological tactics**: it shapes how the target feels or what the target believes, so that the target takes the action the adversary wants. That action might be reading out a password, opening a door, plugging in a drive or approving a payment. Nothing technical has to be broken if a person can be persuaded to hand the access over.

The course names seven tactics. Each one is a different lever on the target's judgment:

| Tactic | The lever | What it sounds like |
|---|---|---|
| Pretexting | A made-up but believable *reason* for the contact | "I'm updating the inventory of public computers and need the model number and admin login of the one at your desk." |
| Authority | The adversary is, or speaks for, someone the target has to obey | "This is the regional director's office. The director needs the patron export sent tonight." |
| Intimidation | A warning that refusing will bring unpleasant results | "If you won't help, I'll make sure your supervisor hears you obstructed an audit." |
| Consensus | The belief that everyone else is already doing it | "Every other branch has already sent theirs; you're the only one holding things up." |
| Scarcity | Something seems to be in short supply | "Only ten staff accounts can get the free upgrade, and seven are gone." |
| Familiarity | Trust, because the adversary passes as someone the target knows, or as a friend of that person | "Hi, it's the evening-shift volunteer. Your coworker said you'd let me borrow the desk login." |
| Urgency | A deadline, with something bad that happens if the target misses it | "The catalog goes offline at 5:00 unless you approve this reset in the next ten minutes." |

A few notes on each:

- **Pretexting** is about the *story*. The adversary invents a situation (an audit, a delivery, a survey, a repair) that makes the request seem routine. The pretext answers the target's silent question, "Why is this person asking me this?"
- **Authority** works because people are trained to comply with those above them. The adversary may claim to *be* the boss, or claim to carry the boss's instructions. Pretending to be someone else is **impersonation**, and here what is impersonated is rank or power over the target.
- **Intimidation** pushes with **negative consequences** aimed at the target: trouble, embarrassment, punishment. The pressure is fear of the threatened harm.
- **Consensus** uses **social pressure**. People take cues from their peers, and the adversary claims that the peers have already gone along.
- **Scarcity** creates a sense of **limited availability**: few items, few places, few chances left. The target acts to avoid missing out.
- **Familiarity** is about **trust**. The adversary passes as a coworker, a regular or a friend of someone near the target, so the target lowers their guard.
- **Urgency** attaches a **deadline** to the request, and missing it brings a bad outcome. The target feels there is no time to check.

**Course rule.** Exam scenarios are written so that one tactic is the main persuasive cue. Real messages often mix several tactics. When you classify, ask which lever *carries* the request: take that lever away, and does the request fall apart? Pretexting in particular is often treated elsewhere as a separate kind of attack. In this course it is simply one of the seven tactics, on equal footing with the others.

#### Worked example: sorting messages at the circulation desk [coverage: LO-2.1.A, EK-2.1.A.2, EK-2.1.A.3, EK-2.1.A.5, EK-2.1.A.6, EK-2.1.A.8]

Over one week, staff at Pinecross Library reported four suspicious contacts. For each one, find the cue that carries the request.

| # | What happened | Main cue | Tactic | Why not the runner-up |
|---|---|---|---|---|
| 1 | An email said the library's account on a book-ordering site "will be closed at midnight tonight unless the password is confirmed at the link below." | A specific deadline, with something lost if it passes | Urgency | Not scarcity: nothing is in short supply. The lever is the clock. |
| 2 | A caller said they were from "the county's equipment refund program," and that the branch needed to read out its billing account number so the refund could be issued. | A made-up program that explains why they are asking | Pretexting | Not authority: the caller never claimed rank over the clerk. They only gave a reason. |
| 3 | A flyer in the staff room offered "the last 15 seats" in a free laptop giveaway to anyone who signed in on a web form with their staff login. | Few items left | Scarcity | Not urgency: no deadline or punishment, just a shrinking supply. |
| 4 | A message signed with the name of the library system's director told Mira Vale to "send me the staff password list now; I'll explain later." | The sender claims to be someone Mira must obey | Authority | Not familiarity: the lever is the director's power, not a friendly relationship. |

The steps were the same every time:

1. Find the sentence that pushes the target to act.
2. Name what that sentence leans on: a story, rank, a threat, peers, supply, a relationship or the clock.
3. Check the nearest other tactic and say why it is weaker.

### Five kinds of adversary [coverage: LO-2.1.B, EK-2.1.B.1, EK-2.1.B.2, EK-2.1.B.3, EK-2.1.B.4, EK-2.1.B.5]

The course sorts the people behind attacks into five categories. Three questions sort them: what do they want, how skilled are they, and where do they start from?

- **Script kiddie.** A **low-skilled** attacker who runs tools other people wrote, without understanding how the tools work. The usual motives are **greed** (money) or **recognition** (attention, bragging rights). Because the tools are ready-made, a script kiddie can still cause real damage when a weakness is easy to exploit.
- **Hacktivist.** Breaks into computers and networks to push a **social cause** or **political cause**, or a personal one, or to stop something they believe is harmful. Hacktivists believe their goal justifies breaking the law. Defacing a public website to protest a decision is a typical hacktivist act.
- **Insider.** Someone who already has authorized access to the organization's systems: an employee, a contractor, a volunteer with an account. The insider holds **legitimate credentials** and can already reach systems and data, so they skip the hardest step an outsider faces. Motives include greed and **revenge**. An outside group may also have **recruited** them, for example by paying them to copy data.
- **Cyberterrorist.** Aims at large-scale disruption of **civil infrastructure**, such as power grids or water treatment. They are driven by **politics** or **beliefs**. They may act alone or on behalf of a government or a criminal organization.
- **Transnational criminal organization.** An organized criminal group working across borders, whose main goal is profit. Its main methods are **ransomware** (malware that locks or encrypts a victim's data until a ransom is paid) and stealing **intellectual property (IP)** from companies to sell on an **illegal market**.

**Course rule.** The cyberterrorist description overlaps with the criminal organization one, since a cyberterrorist may work for a criminal group. The course separates them only by motive and target. Large-scale disruption of civil infrastructure for political or ideological reasons points to a cyberterrorist. Profit through ransomware or stolen IP points to a transnational criminal organization.

#### Worked example: who was behind it? [coverage: LO-2.1.B, EK-2.1.B.1, EK-2.1.B.2, EK-2.1.B.3, EK-2.1.B.4, EK-2.1.B.5]

| Incident summary (invented) | Clue that decides it | Category |
|---|---|---|
| The library's public events page was replaced with a banner protesting a new county policy on book challenges. | Political or social cause, made public | Hacktivist |
| A circulation clerk who was angry about a schedule change used their own valid login to delete a week of hold requests. | Started with legitimate credentials; motive was revenge | Insider |
| An attacker ran a downloaded scanning tool, found an old login page, and posted a screenshot in a forum to show off. The attacker clearly did not understand what the tool reported. | Borrowed tools, little skill, wanted recognition | Script kiddie |
| A group encrypted the files of several county offices, the library among them, and demanded payment for the key. The same group sells stolen files on illegal markets. | Ransomware for profit, organized | Transnational criminal organization |

Notice the second row. An insider is defined by where they *start*, not by their motive. If an outsider had stolen that clerk's password, the attacker would be an outsider using compromised credentials, not an insider.

### Six attack phases [coverage: LO-2.1.C, EK-2.1.C.1, EK-2.1.C.2, EK-2.1.C.3, EK-2.1.C.4, EK-2.1.C.5, EK-2.1.C.6, EK-2.1.C.7]

Throughout an attack, the adversary wants to take, wreck, interrupt or otherwise damage devices, networks or data. The course describes an attack as up to six numbered phases, always in this order:

![Six numbered boxes from reconnaissance to evading detection, with an arc showing phases can be skipped](../assets/unit-2-attack-phases.svg)

1. **Reconnaissance.** The adversary collects everything they can about the target. Much of it is **open source intelligence (OSINT)**: information anyone can find, such as staff pages, job ads, social media posts, photos of a building, or public records.
2. **Initial access.** The adversary gets a first **foothold** on a target machine. Common ways in are tricking a person (social engineering) or logging in with **weak credentials** (easy to guess) or **compromised credentials** (already stolen or leaked).
3. **Persistence.** The adversary does not want to break in again every time. So they entrench, often by planting **malware** such as a **remote access trojan (RAT)** or a **rootkit**. That malware opens a **command and control (C2)** channel. Over the channel, the adversary sends orders to the device and collects what it sends back.
4. **Lateral movement.** The adversary moves from the first machine to other computers and accounts that have **elevated permissions** over services and data. The point of lateral movement is to **escalate privileges**: to end up holding more power than the first foothold gave.
5. **Taking action.** The adversary does what they came to do: **exfiltrating** (copying out) the data they want, **disrupting services**, or **destroying data**.
6. **Evading detection.** The adversary covers their tracks. They delete or edit entries in **log files** that recorded their activity, and erase the malware and other files they planted.

**Course rule.** These six names are fixed labels. Use them exactly as given, even if you have seen other attack models with different stage names. The numbers give the order. A real attack does not have to pass through every phase. A smash-and-grab attack might go straight from initial access to taking action, with no persistence at all.

**Course rule.** The course ties lateral movement to escalating privileges: the adversary pivots *in order to* reach accounts and machines with wider permissions. In general use, some writers keep "moving sideways" and "gaining more privilege" as separate ideas. In this course they belong to the same phase.

#### Worked example: labelling an incident timeline [coverage: LO-2.1.C, EK-2.1.C.1, EK-2.1.C.2, EK-2.1.C.3, EK-2.1.C.4, EK-2.1.C.5, EK-2.1.C.6, EK-2.1.C.7]

After an incident, Pinecross Library pieced together what had happened from its records. The defender's job is to label each step with its phase.

| Step (as reconstructed) | Phase | Reason |
|---|---|---|
| The adversary read the staff directory on the library's public website and noted that Mira Vale runs the computers. | 1 Reconnaissance | Gathering freely available information |
| A fake "password expiry" email sent to Mira Vale led to a look-alike sign-in page. The password typed there was later used to sign in as `mvale` on `desk-01`. | 2 Initial access | First foothold, gained by tricking a person and then using the stolen credentials |
| A remote access tool was installed on `desk-01`. It quietly connected out to the adversary every hour. | 3 Persistence | The adversary no longer needs to break in again; the hourly connection is a C2 channel |
| From `desk-01`, the adversary signed in to the staff file server with an administrator account whose password had been saved on the desk computer. | 4 Lateral movement | Moved to a different machine and an account with wider permissions |
| Patron contact records were copied to an outside server. | 5 Taking action | Exfiltrating the wanted data |
| The file server's sign-in log entries for that night were deleted, and the remote access tool was removed from `desk-01`. | 6 Evading detection | Covering tracks in logs and erasing planted files |

A defender who can label the phases can also ask a better question for each one: what would have stopped or revealed *this* step? That question leads into controls (later in this topic) and into detection (Topic 2.4).

### Rating risk [coverage: LO-2.1.D, EK-2.1.D.1, EK-2.1.D.2, EK-2.1.D.3, EK-2.1.D.4, EK-2.1.D.5, EK-2.1.D.6, EK-2.1.D.7]

**What a risk is made of.** A **risk** needs three things at once:

- A **threat**: someone or something that could cause harm.
- A **vulnerability**: a weakness that the threat can **exploit** (take advantage of).
- An **asset**: something of value that would be compromised if the exploit succeeds.

If any one of the three is missing, there is no risk to rate. A threat with no weakness to exploit has nothing to work with, and a weakness in something worth nothing puts nothing at stake.

**Assets are broad.** An asset is anything the organization values, not only equipment. The course names:

- **Reputation**: how much patrons, partners and the public trust the organization.
- **Physical property**: buildings, furniture, computers.
- **Digital infrastructure**: networks, servers, services.
- **Data**: patron records, staff records.
- **Intellectual property**: original works, designs and methods the organization owns.
- **Financial resources**: money and the accounts that hold it.

**Likelihood and severity.** For each vulnerability, a risk assessment pairs two judgments: the **likelihood** that an attack happens, and the **severity** of the damage if it does. Keep them apart. Likelihood asks "how probable?" and severity asks "how bad?"

**What raises or lowers likelihood.** Three factors:

- **Value of the target**, judged *as the adversary sees it*. The more the adversary wants what you have, the likelier an attack. That value need not be money. A hacktivist may prize a public web page because defacing it gets attention, even though the page has no resale value.
- **Difficulty**, meaning the **skill required**. The harder an exploit is to carry out, the fewer adversaries can attempt it, so likelihood falls. A **well-documented exploit**, with published step-by-step instructions or a ready-made tool, needs little skill. Many more adversaries can use it, so likelihood rises.
- **Adversary motivation** and **adversary capability**. Highly motivated, highly capable adversaries can attempt more complex exploits, so a weakness that looks hard to use can still be likely to be used if such adversaries are interested in you.

**What makes severity.** Severity is usually stated as a **financial cost**. That cost can include the **reputational impact** (lost trust) and the **operational impact** (work that cannot get done) as well as direct losses.

**Two ways to write the result.** Assessments come in two styles:

- **Quantitative** results attach numbers. One kind is a score on a **numeric scale** (for example 1 to 10). The other is a measurable impact such as the expected money lost per year, sometimes called the **annual risk**.
- **Qualitative** results use ranked words instead of numbers. The words may sit on one ordered scale ("low, moderate, high") or come as a pair of **likelihood and impact** words ("likely / severe").

**Course rule.** A score on a fixed numeric scale counts as quantitative in this course, even when the number is really a ranking (a 7 is just "more than a 6"). Some textbooks would call that kind of score semi-quantitative, or even qualitative. Here the test is simple: a number or a money figure makes it quantitative, and ordered words make it qualitative. The course's description of qualitative assessment is built from its examples rather than a formal definition, so do not expect finer distinctions to be tested.

**Writing it down.** **Risk assessment documentation** records each risk so that someone else can check the reasoning. A complete record answers four questions:

1. What is at stake, and what is it worth? (the asset and its **asset value**)
2. What threatens it? (the **threat description**)
3. Where are the weaknesses, and how could each one be exploited? (the vulnerabilities)
4. How damaging, and how probable, would a compromise be? (severity and likelihood)

The record ends with a **final rating** for every risk, given either as a number (a **scaled score** or a **monetary value**) or as a label.

**What the course does not give you.** The course says that likelihood and severity are paired, and that the final rating can be a number or a label. It does not give a formula or a grid for combining a likelihood and a severity into one rating. When a question needs one combined label, it will supply the scale or the facts that decide it. In the examples below, the combining rules belong to Pinecross Library's own policy and are labelled that way. They are not course rules.

### Risk-rating worked examples [coverage: LO-2.1.D, EK-2.1.D.1, EK-2.1.D.2, EK-2.1.D.3, EK-2.1.D.4, EK-2.1.D.5, EK-2.1.D.6, EK-2.1.D.7, LO-2.1.E, EK-2.1.E.6]

These three examples walk through likelihood, then impact, then the rating that results. The last one shows what goes wrong when a risk is rated in the wrong category.

#### Example A: a qualitative risk record [coverage: LO-2.1.D, EK-2.1.D.1, EK-2.1.D.3, EK-2.1.D.4, EK-2.1.D.5, EK-2.1.D.6, EK-2.1.D.7]

**Situation.** `desk-01` stays signed in all day under a shared circulation account. That account can look up and export every patron's name, address and borrowing history. The computer sits on the lobby counter, facing the public queue.

Mira Vale fills in the library's risk record:

| Field | Entry |
|---|---|
| Asset and value | Patron contact and borrowing records (data). If they leak, the branch loses patrons' trust (reputation), must notify patrons, and staff lose working time. |
| Threat description | A member of the public, or someone posing as one, who wants personal details to sell or misuse |
| Vulnerability and how it could be exploited | The session is always signed in, and the screen faces the queue. Someone could read records over the counter, or reach over and start an export while the clerk steps away. |
| Likelihood | **Likely.** The records are valuable to identity thieves (value of the target, judged from the adversary's side). No skill is needed beyond reaching a keyboard (difficulty is low). The lobby gets hundreds of visitors a week, so many possible adversaries pass by. |
| Severity | **Serious.** Notification and staff time are estimated at a few thousand dollars (financial cost), plus lasting damage to trust (reputational impact). |
| Final rating | **High** under Pinecross policy, which rates any risk "high" when likelihood is *likely* and severity is *serious* or worse |

Each step does one job. Likelihood used all three factors: value as the adversary sees it, difficulty, and how many motivated adversaries there are. Severity stated a cost and included reputation. The final rating applied a rule that the *library* chose. Because the result is in words, this is a qualitative record.

To print the same record in a terminal (for example, to paste it into a report), you can use `printf`:

```sh runnable
printf '%s: %s\n' Asset 'patron records on desk-01' Likelihood likely Severity serious 'Final rating' high
```

```text expected-output
Asset: patron records on desk-01
Likelihood: likely
Severity: serious
Final rating: high
```

#### Example B: the same kind of record, written quantitatively [coverage: LO-2.1.D, EK-2.1.D.5, EK-2.1.D.6, EK-2.1.D.7, LO-2.1.E, EK-2.1.E.6]

**Situation.** Pinecross lends laptops to patrons. Some are never returned, and a few have been taken from the self-pickup shelf in the lobby.

| Field | Entry |
|---|---|
| Asset and value | 40 lending laptops at about $400 each (physical property) |
| Threat description | Theft by people who take a laptop from the pickup shelf without checking it out |
| Vulnerability | The pickup shelf is open; nothing ties a laptop to a checkout |
| Likelihood | Records show about 6 laptops lost this way each year |
| Severity | About $400 to replace each one, plus roughly $50 of staff time to reconfigure it: about $450 per loss |
| Final rating | **About $2,700 a year** (6 × $450), a monetary value |

This record is quantitative because the rating is a money figure. The number also makes the next decision easier (see Topic 2.1, Responding to risk). A locking cabinet that costs $600 to buy and about $100 a year to maintain costs less than the expected loss. That makes it **cost-effective**. A full-time guard for the shelf, costing tens of thousands of dollars a year, would not be.

#### Example C: what goes wrong when a risk is misclassified [coverage: LO-2.1.D, EK-2.1.D.3, EK-2.1.D.4, EK-2.1.D.5, EK-2.1.D.6, LO-2.1.E, EK-2.1.E.6]

A rating is only useful if it puts the risk in the right place among the others. Each case below shows the wrong rating first, then the correction.

1. **Judging target value from the defender's side.** The library's old public event calendar holds nothing anyone would pay for, so the first draft rated likelihood *rare*. But a group protesting a library decision would value the page highly, because defacing it gets attention. Re-judged from the adversary's side, likelihood is *possible*. *What went wrong:* nobody patched the calendar, and the page was defaced the week a controversial vote was in the news.
2. **Treating an easy exploit as hard.** A weakness in the room-booking system was rated *unlikely* because "it would take an expert." In fact, step-by-step instructions had been published, which makes it a well-documented exploit. Low skill required means many more possible adversaries, so likelihood should rise. *What went wrong:* the low rating pushed the fix to next year's budget.
3. **Counting only the hardware.** Losing the scanning computer in the basement was rated *minor*, because the computer itself is cheap. But it holds the only copy of a local-history digitization project, and the project grant depends on it. Once operational and reputational impact are added, severity is *serious*. *What went wrong:* a minor rating meant no one considered moving it off the floor.
4. **Over-rating a small risk.** A complaint that someone could read titles on the returns cart was rated *high*, and the branch spent its small security budget on a covered cart. *What went wrong:* the real high risk from Example A went unfunded for another quarter. Organizations rank fixes by severity against cost (Topic 2.3), so a rating that is too high steals money from risks that need it more.

The pattern: an under-rated risk gets no control and becomes the incident, and an over-rated risk uses up resources that the true high risks needed.

### Responding to risk [coverage: LO-2.1.E, EK-2.1.E.1, EK-2.1.E.2, EK-2.1.E.3, EK-2.1.E.4, EK-2.1.E.5, EK-2.1.E.6]

Once a risk has been found and assessed, the organization has exactly four ways to handle it.

- **Avoid.** Stop doing the activity that creates the risk. If the library stops storing patrons' payment card numbers, the risk of those numbers leaking disappears. **Risk avoidance** has a hard limit: an organization cannot avoid a risk whose source is central to its **mission**. A public library cannot stop offering public computers or lending materials, because that is what it exists to do.
- **Transfer.** Make another party carry the burden. The course names three possible carriers, without ranking them: an **insurance** company, a government, and **consumers** (for example, through higher fees or prices). **Risk transference** does not make the bad event less likely or less damaging. It changes who pays when the event happens.
- **Mitigate.** Deploy **security controls** that lower the risk's likelihood, its impact, or both. **Risk mitigation** is what most of this course is about: locks, training, monitoring, encryption and so on.
- **Accept.** Live with what remains. Perfect, **absolute security** cannot be achieved, so some risk is always left over. The risk that remains after avoidance, transference and mitigation is the **residual risk**, and **risk acceptance** means the organization agrees to tolerate it. In this course, the residual risk *is* the level the organization is willing to tolerate.

**Course rule.** There are exactly four strategies: avoid, transfer, mitigate and accept. "Ignore" is not a strategy, and "accept" is not the same as doing nothing without thinking. Acceptance is a deliberate decision made *after* assessment. The word "acceptance" does two jobs in this course: it is one of the four strategies, and it also names the act of living with residual risk after the other strategies have been applied.

**Choosing among solutions.** A solution is **cost-effective** when the cost of putting it in place and keeping it running is less than the loss an attack would be expected to cause (the **expected loss**). Organizations prefer cost-effective solutions. Other things being equal, they also prefer solutions that are easy to deploy and maintain, to save money and staff time.

#### Worked example: four decisions at Pinecross [coverage: LO-2.1.E, EK-2.1.E.1, EK-2.1.E.2, EK-2.1.E.3, EK-2.1.E.4, EK-2.1.E.5, EK-2.1.E.6]

| Decision | Strategy | Check |
|---|---|---|
| The library stops keeping printed sign-up sheets with patrons' phone numbers and uses a sign-up system that shows only first names. | Avoid | The risky activity (keeping phone lists on paper) ends. Sign-ups themselves continue, because they are part of the mission. |
| The county buys an insurance policy that pays for breach notification costs. | Transfer | Likelihood and impact are unchanged; the cost moves to the insurer. |
| A privacy screen filter goes on `desk-01`, and the session now locks after two minutes. | Mitigate | Both lower the likelihood that records are read or exported over the counter. |
| After those controls, the board notes that a determined person could still read a screen briefly, and decides that this is tolerable. | Accept | What is left is the residual risk, which the board has chosen to live with. |

Cost check on the third row: the filter and the lock setting cost about $80 once and almost nothing to maintain. The expected loss from Example A is in the thousands, so the mitigation is cost-effective. It is also easy to deploy, which counts in its favour.

### Classifying controls [coverage: LO-2.1.F, EK-2.1.F.1, EK-2.1.F.2, EK-2.1.F.3]

**What controls protect.** Every control supports at least one of three principles, often called the CIA triad:

- **Confidentiality.** Only authorized people, systems and processes can get at the data. Without it, you get **data theft** or destruction.
- **Integrity.** The data is accurate and can be trusted. Without it, someone can carry out **data manipulation**.
- **Availability.** Authorized users can reach data and services whenever they need them. Without it, you get unplanned **downtime**.

**Two separate ways to sort a control.** A control has a *type*, which says what space it protects or what form it takes, and a *function*, which says when in an attack it acts. These are independent: every control has one of each.

By **type**:

- A **physical control** protects the physical space: locks, fences, cameras, bollards, guards.
- A **technical control** protects the digital space: encryption, anti-malware tools, firewalls.
- A **managerial control** is a rule, policy or procedure that says what protection must exist. Examples are a **password policy**, an **incident response plan (IRP)**, and a scheduled **access review** (a regular check of who has which permissions).

By **function**:

- A **preventative control** acts *before* an attack, to stop it from happening. The course's examples are locks and encryption.
- A **detective control** acts *during* an attack, to notice it. The examples are an IDS (intrusion detection system), cameras, and a SIEM (security information and event management system, which gathers and correlates logs).
- A **corrective control** acts *after* an attack, to fix problems and restore normal operation. The examples are **vulnerability patching**, fixing a faulty card reader, and an IPS (intrusion prevention system).

**Course rule: IPS is corrective.** Most people, and most product descriptions, would call an intrusion prevention system preventative, because it blocks attacks. This course files IPS under *corrective*. The course does not give a reason for the filing. One way to remember it: an IPS acts on an attack that is already under way and stops it. Exam items follow this filing, so answer "corrective" for IPS even though it feels odd. (Unit 3 describes what network IPS tools can do; that description does not change the filing.)

**Course rule: cameras are detective.** Cameras are often said to deter crime as well. In this course's function scheme, a camera is a detective control. The course uses three functions (preventative, detective, corrective). Some other schemes add a fourth, "deterrent," but this one does not.

#### Worked example: a type-and-function grid for Pinecross [coverage: LO-2.1.F, EK-2.1.F.1, EK-2.1.F.2, EK-2.1.F.3]

| Control at Pinecross | Type | Function | Main principle served |
|---|---|---|---|
| Badge lock on the server closet door (D3) | Physical | Preventative | Confidentiality, by keeping unauthorized people away from the server |
| Camera over the front entrance | Physical | Detective | Confidentiality and integrity, by revealing who entered |
| Full-disk encryption on `desk-01` | Technical | Preventative | Confidentiality |
| IDS watching traffic on `10.42.0.0/16` | Technical | Detective | All three, by noticing an intrusion |
| IPS on the same network | Technical | Corrective (course filing) | Availability and integrity, by stopping an attack in progress |
| Monthly patching of staff computers | Technical | Corrective | Integrity and availability |
| Replacing the faulty card reader on D2 | Physical | Corrective | Confidentiality, by restoring a working lock |
| Written password policy | Managerial | *not filed by the course* | Confidentiality |
| Quarterly access review of staff accounts | Managerial | *not filed by the course* | Confidentiality |

The last two rows are deliberately left blank for function. Every one of the course's function examples is physical or technical. When a managerial control appears in a question, expect to be asked its type, and do not assume the course has a function filing for it.

### Layered defense [coverage: LO-2.1.G, EK-2.1.G.1, EK-2.1.G.2, EK-2.1.G.3, EK-2.1.G.4]

**Defense in depth**, also called **layered defense**, means protecting sensitive data and systems with a mixture of control types instead of relying on any single one. It helps in two ways:

- **Each threat gets a fitting control.** Threats differ. A lock does nothing against a phishing email, and training does nothing against a flood. Layering lets the organization pair each threat with the control that handles it best.
- **Resilience.** If an adversary finds a **bypass** around one control, another control may still stop them or limit the damage.

**The six layers.** The course's statement lists six layers in a layered defense:

- The **human layer** (the people).
- The **physical layer** (the setting).
- Four technical layers: the **network layer**, the **device layer**, the **application layer** and the **data layer**.

The course gives only these names. It does not say what each layer contains.

![Six tiles: human, physical, and four technical layers named network, device, application and data](../assets/unit-2-defense-layers.svg)

**A second grouping.** The same topic also groups controls in a different way: five labelled groups. The groups, and the controls filed under each, are:

| Five-group grouping | Controls filed there |
|---|---|
| Policy/governance group | Security policies, such as password and acceptable-use policies |
| Data and applications group | Encryption, access controls, data loss prevention (DLP) software |
| Network group | Authentication mechanisms, encryption, firewalls, network segmentation |
| Device group | An endpoint detection and response (EDR) service, authentication, anti-malware software, a host-based firewall |
| Physical perimeter group | Locks, security guards, gates or fences, cameras |

Compared with the six layers, the five-group grouping:

- merges data and applications into one group;
- calls the physical layer the physical perimeter;
- adds a policy/governance group;
- has no group for people.

Encryption and authentication each appear in two groups.

**Course rule.** Two groupings exist, and they do not line up one-to-one. Whenever you answer a layering question, say which grouping you are using: "the six-layer statement grouping" or "the five-group grouping." A question may ask which group of one named grouping holds a control. It will never ask you to convert from one grouping to the other, and you should not try.

#### Worked example: layers around the server closet [coverage: LO-2.1.G, EK-2.1.G.1, EK-2.1.G.2, EK-2.1.G.3, EK-2.1.G.4]

The staff file server sits in the server closet behind door D3. Pinecross protects it with several controls:

1. A badge lock on D3.
2. A camera covering the door.
3. A motion sensor inside the closet.
4. Encrypted disks in the server.
5. Annual staff training about never lending a badge.

**Resilience in action.** Suppose an adversary bypasses the first control by borrowing a badge from a careless volunteer:

- The camera records the entry.
- The motion sensor alerts staff.
- If the adversary carries off a disk anyway, the encryption keeps the patron records unreadable.

One failure did not become a breach.

**Fitting the control to the threat.** The training targets the human side (badge lending). The lock and camera target the physical side. The encryption targets the data itself. Each threat got the control that suits it.

**Filing by grouping.** Under the *five-group grouping*:

- The lock and the camera are in the physical perimeter group.
- Disk encryption is in the data and applications group.
- The written badge policy that the training enforces is in the policy/governance group.

Under the *six-layer statement grouping*, all we can say from the course is that people are the human layer and the closet is part of the physical layer. The course names those layers but does not list their contents, so stop there.

### Common confusions in 2.1 [coverage: LO-2.1.A, LO-2.1.B, LO-2.1.C, LO-2.1.D, LO-2.1.E, LO-2.1.F, LO-2.1.G]

- **Urgency vs scarcity.** *Confusion:* "Only today!" is scarcity. *Correction:* a deadline with a consequence is urgency. Scarcity is about limited *supply* ("only five left"). Ask whether the lever is the clock or the quantity.
- **Authority vs familiarity.** *Confusion:* any message that uses a known person's name is familiarity. *Correction:* if the person named is someone the target must *obey*, the lever is authority. Familiarity is about trust in someone known or friendly, not about rank.
- **Pretexting vs authority.** *Confusion:* "a caller claiming to be from the IT office" is always pretexting. *Correction:* if the caller's power to command is what makes the target comply, it is authority. If the invented reason for the call is what makes the request seem normal, it is pretexting.
- **Intimidation vs urgency.** *Confusion:* any threat is urgency. *Correction:* urgency needs a deadline. A threat of trouble without a ticking clock is intimidation.
- **Insider vs stolen credentials.** *Confusion:* anyone using a real employee's login is an insider. *Correction:* an insider *starts* with authorized access. An outsider using stolen credentials is still an outsider.
- **Cyberterrorist vs transnational criminal organization.** *Confusion:* any large organized attack is cyberterrorism. *Correction:* decide by motive and target. Political or ideological disruption of civil infrastructure points to a cyberterrorist. Profit through ransomware or stolen IP points to a transnational criminal organization.
- **Persistence vs lateral movement.** *Confusion:* installing a backdoor on a second server is persistence. *Correction:* *moving* to the second machine to gain wider permissions is lateral movement. Making sure you can come back without breaking in again is persistence.
- **Threat vs vulnerability vs risk.** *Confusion:* "Our unpatched server is a threat." *Correction:* the unpatched server has a *vulnerability*. The *threat* is whoever or whatever could exploit it. The *risk* needs a threat, a vulnerability and an asset together.
- **Likelihood vs severity.** *Confusion:* "It would be a disaster, so it is likely." *Correction:* how bad something would be (severity) says nothing about how probable it is (likelihood). Rate them separately.
- **Quantitative vs qualitative.** *Confusion:* a 1-to-5 score is qualitative because it only ranks. *Correction:* in this course, a number on a fixed scale or a money figure is quantitative, and ordered words are qualitative.
- **Transfer vs mitigate.** *Confusion:* buying insurance reduces the risk. *Correction:* insurance moves who pays. It lowers neither likelihood nor impact. Only controls mitigate.
- **Accept vs ignore.** *Confusion:* accepting a risk means not dealing with it. *Correction:* acceptance is a decision made after assessment, and usually after other strategies, to tolerate the residual risk.
- **Type vs function.** *Confusion:* "physical, technical, preventative" is a list of three types. *Correction:* type (physical, technical, managerial) and function (preventative, detective, corrective) are two separate classifications. Every control has one of each.
- **IPS.** *Confusion:* an IPS prevents, so it is preventative. *Correction:* this course files IPS as corrective. IDS and SIEM are detective.
- **Six layers vs five groups.** *Confusion:* the "physical layer" and the "physical perimeter group" are interchangeable names, so you can map one grouping onto the other. *Correction:* the two groupings differ in number and makeup. Name the one you are using and never convert between them.

### Check yourself: 2.1 [coverage: LO-2.1.A, LO-2.1.B, LO-2.1.C, LO-2.1.D, LO-2.1.E, LO-2.1.F, LO-2.1.G]

Write your answers before you read the answers at the end of this topic.

1. A caller tells a clerk: "The weekend crew all moved to the new shared login last month. You're the only desk still on the old one, so just read me yours and I'll switch you over." Which tactic is the main cue? Name one tempting wrong answer and say why it is wrong.
2. A volunteer who holds a valid staff account is paid by an outside group to copy donor records. Which adversary category fits the volunteer, and what is the deciding fact?
3. Put these steps in phase order and name each phase: (a) a remote access tool is deleted from a computer; (b) the attacker reads the library's public job posting to learn which software it uses; (c) a captured administrator account is used to sign in to a second server.
4. "Spring floods could reach the basement, where the book-scanning computer sits directly on the floor." Name the threat, the vulnerability and the asset.
5. An analyst says the risk of an attack on the public event calendar is low because the calendar is worth nothing in money. Which likelihood factor did the analyst misjudge, and how should it be judged?
6. A report says: "Risk score for the room-booking flaw: 7 on our 1-to-10 scale." Is that quantitative or qualitative in this course?
7. The library buys a policy that pays for breach notification. Which strategy is this, and does it lower the likelihood of a breach?
8. Give the type and the function of: (a) an IPS on the staff network; (b) a camera over the lobby; (c) a quarterly review of staff accounts.
9. In the five-group grouping, which group holds an endpoint detection and response service? How many layers does the statement grouping list?

### Key terms: 2.1 [coverage: LO-2.1.A, LO-2.1.B, LO-2.1.C, LO-2.1.D, LO-2.1.E, LO-2.1.F, LO-2.1.G]

#### Tactics [coverage: LO-2.1.A]

- **social engineering**: manipulating a person, not a machine, into giving the adversary what they want.
- **psychological tactics**: the levers (feelings and beliefs) that social engineering pulls to steer a target's choice.
- **pretexting**: inventing a believable reason or situation that makes an unusual request seem routine.
- **authority**: the tactic of acting as, or for, someone the target is expected to obey.
- **impersonation**: pretending to be another person, such as a boss, a coworker or an official.
- **intimidation**: the tactic of threatening the target with unpleasant results if they refuse.
- **negative consequences**: the trouble, loss or punishment that an intimidation or urgency message warns about.
- **consensus**: the tactic of convincing the target that their peers are already doing what is asked.
- **social pressure**: the push a person feels to match what others around them do.
- **scarcity**: the tactic of making something seem to be in short supply.
- **limited availability**: the impression that only a few items, places or chances remain.
- **familiarity**: the tactic of passing as someone the target knows, or as a friend of that person.
- **trust**: confidence in a person that lowers the target's guard; the goal of familiarity.
- **urgency**: the tactic of attaching a deadline, with a bad outcome if it is missed.
- **deadline**: a time limit set on a request to rush the target.

#### Adversaries [coverage: LO-2.1.B]

- **script kiddie**: an unskilled attacker who runs other people's tools without understanding them.
- **low-skilled**: lacking the knowledge to build or adapt attack tools oneself.
- **greed**: wanting money or goods; a common motive for script kiddies and insiders.
- **recognition**: wanting attention or bragging rights for an attack.
- **hacktivist**: an attacker who breaks into systems to advance a cause, believing the cause justifies breaking the law.
- **social cause**: a goal about society, such as a community issue, that motivates a hacktivist.
- **political cause**: a goal about government or policy that motivates a hacktivist.
- **insider**: a person who already holds authorized access to the organization's systems and misuses it.
- **legitimate credentials**: real, authorized login details issued by the organization.
- **recruited**: enlisted by an outside party, for example an insider paid by attackers.
- **revenge**: wanting to harm the organization for a perceived wrong; a common insider motive.
- **cyberterrorist**: an attacker who seeks large-scale disruption of civil infrastructure for political or ideological reasons.
- **civil infrastructure**: the systems a society depends on, such as power and water.
- **politics**: beliefs about government and power that can drive an attacker.
- **beliefs**: convictions, religious or ideological, that can drive an attacker.
- **transnational criminal organization**: an organized criminal group working across borders, mainly for profit.
- **ransomware**: malware that locks or encrypts a victim's data and demands payment to restore it.
- **intellectual property (IP)**: valuable creations an organization owns, such as designs, code and research.
- **illegal market**: an underground marketplace where stolen data and IP are sold.

#### Attack phases [coverage: LO-2.1.C]

- **reconnaissance**: phase 1; collecting information about the target.
- **initial access**: phase 2; gaining the first foothold on a target machine.
- **persistence**: phase 3; entrenching so the adversary can return without breaking in again.
- **lateral movement**: phase 4; pivoting to other machines and accounts in order to gain wider permissions.
- **taking action**: phase 5; carrying out the goal, such as stealing, disrupting or destroying.
- **evading detection**: phase 6; hiding the attack by editing logs and erasing planted files.
- **open source intelligence (OSINT)**: information anyone can legally obtain from public sources.
- **foothold**: a first point of access from which an adversary can go further.
- **compromised credentials**: login details that have already been stolen or leaked.
- **weak credentials**: passwords or logins that are easy to guess or crack.
- **command and control (C2)**: a channel the adversary uses to send orders to infected devices and receive their output.
- **remote access trojan (RAT)**: malware disguised as something harmless that gives the adversary remote control of a device.
- **rootkit**: malware that hides deep in a system to keep the adversary's access concealed.
- **escalate privileges**: gain permissions beyond those the adversary started with.
- **elevated permissions**: rights wider than an ordinary user's, such as an administrator's.
- **exfiltrating**: copying data out of the victim's systems to a place the adversary controls.
- **disrupting services**: stopping systems or services from working for their users.
- **destroying data**: deleting or corrupting data so that it cannot be used.
- **log file**: a record that a system keeps of events and activity.
- **malware**: software written to cause harm or give an adversary unauthorized control.

#### Risk assessment [coverage: LO-2.1.D]

- **risk**: the possibility of harm that exists when a threat can exploit a vulnerability in an asset.
- **threat**: anyone or anything that could cause harm, such as an adversary or a natural event.
- **vulnerability**: a flaw or weakness that a threat can take advantage of.
- **asset**: anything the organization values.
- **exploit**: to take advantage of a vulnerability; also a method for doing so.
- **financial resources**: money and the accounts that hold it, counted as assets.
- **intellectual property**: owned creations, such as designs and original works, counted as assets.
- **digital infrastructure**: networks, servers and online services, counted as assets.
- **physical property**: buildings, equipment and other tangible items, counted as assets.
- **reputation**: the trust and good name an organization holds with the public; an asset that attacks can damage.
- **likelihood**: how probable it is that an attack on a given vulnerability happens.
- **severity**: how much damage a successful attack would do.
- **value of the target**: how much an adversary wants what a target holds, judged from the adversary's point of view.
- **difficulty**: how hard an exploit is to carry out; harder exploits are less likely to be used.
- **skill required**: the expertise an exploit demands; the less required, the more adversaries can use it.
- **well-documented exploit**: an exploit with published instructions or tools, so it needs little skill.
- **adversary motivation**: how strongly an adversary wants to attack; it raises likelihood.
- **adversary capability**: how skilled and well-resourced an adversary is; it widens the exploits they can try.
- **financial cost**: damage expressed in money; the usual way to state severity.
- **reputational impact**: loss of trust or good name caused by an incident.
- **operational impact**: disruption to the work the organization needs to do.
- **quantitative**: expressed as a number, such as a score on a fixed scale or a money amount.
- **qualitative**: expressed as ranked words, such as low, moderate and high.
- **numeric scale**: a fixed range of numbers, such as 1 to 10, used to score risk.
- **annual risk**: the money an organization expects to lose to a risk in a year.
- **likelihood and impact**: a pair of ratings, one for probability and one for damage, written together.
- **risk assessment documentation**: the written record of each risk's asset, threat, weaknesses, likelihood, severity and final rating.
- **asset value**: what an asset is worth to the organization.
- **threat description**: the part of a risk record that says what could cause harm.
- **final rating**: the number or label a risk record ends with.
- **scaled score**: a final rating given as a number on a fixed scale.
- **monetary value**: a final rating given as an amount of money.

#### Responses to risk [coverage: LO-2.1.E]

- **avoid**: stop the activity that creates the risk.
- **transfer**: shift the burden of a risk to another party.
- **mitigate**: reduce a risk's likelihood or impact with controls.
- **accept**: choose to tolerate the risk that remains.
- **risk avoidance**: the strategy of eliminating a risk by ending its source activity; impossible when that activity is central to the mission.
- **mission**: the core purpose an organization exists to carry out.
- **risk transference**: the strategy of making another party, such as an insurer, carry a risk's cost.
- **insurance**: a paid agreement under which an insurer covers certain losses.
- **consumers**: the customers or users of a service, who can end up carrying a transferred cost.
- **risk mitigation**: the strategy of lowering likelihood or impact by deploying controls.
- **security controls**: measures that protect assets by reducing risk.
- **residual risk**: the risk left after avoidance, transference and mitigation; the level the organization tolerates.
- **risk acceptance**: deciding to live with residual risk.
- **absolute security**: complete protection against every risk, which can never be achieved.
- **cost-effective**: costing less to put in place and maintain than the loss it is expected to prevent.
- **expected loss**: the loss an attack would be expected to cause.

#### Controls [coverage: LO-2.1.F]

- **confidentiality**: only authorized people, systems and processes can access the data.
- **integrity**: data stays accurate and trustworthy.
- **availability**: authorized users can reach data and services whenever needed.
- **data theft**: taking data without permission; the result of lost confidentiality.
- **data manipulation**: changing data without permission; the result of lost integrity.
- **downtime**: a period when a service cannot be used; the result of lost availability.
- **physical control**: a control that protects physical space, such as a lock or a guard.
- **technical control**: a control that protects digital space, such as encryption or a firewall.
- **managerial control**: a rule, policy or procedure that sets out what protection must exist.
- **incident response plan (IRP)**: a written plan for how the organization reacts to a security incident.
- **access review**: a scheduled check of who has access to what, to remove access that is no longer needed.
- **password policy**: a written rule set for how passwords must be created and handled.
- **preventative control**: a control that stops an attack before it happens.
- **detective control**: a control that notices an attack while it is happening.
- **corrective control**: a control that fixes problems and restores normal operation after an attack.
- **IDS**: intrusion detection system; watches for signs of attack and alerts; detective in this course.
- **IPS**: intrusion prevention system; acts against an attack in progress; filed as corrective in this course.
- **SIEM**: security information and event management; collects and correlates logs from many sources; detective in this course.
- **vulnerability patching**: applying updates that fix known weaknesses; corrective in this course.

#### Layered defense [coverage: LO-2.1.G]

- **defense in depth**: protecting assets with several different kinds of control, not just one.
- **layered defense**: another name for defense in depth.
- **control**: any measure that reduces risk.
- **resilience**: the ability to keep protecting assets even after one control fails.
- **bypass**: a way around a control that lets the adversary avoid it.
- **human layer**: the layer made up of the people in an organization; named, not described, by the course.
- **physical layer**: the layer made up of the physical setting; named, not described, by the course.
- **network layer**: a technical layer named in the six-layer statement grouping.
- **device layer**: a technical layer named in the six-layer statement grouping.
- **application layer**: a technical layer named in the six-layer statement grouping.
- **data layer**: a technical layer named in the six-layer statement grouping.
- **policy/governance group**: in the five-group grouping, the group for security policies such as password and acceptable-use policies.
- **data and applications group**: in the five-group grouping, the group for encryption, access controls and DLP software.
- **physical perimeter group**: in the five-group grouping, the group for locks, guards, gates or fences, and cameras.

### Answers: check yourself 2.1 [coverage: LO-2.1.A, LO-2.1.B, LO-2.1.C, LO-2.1.D, LO-2.1.E, LO-2.1.F, LO-2.1.G]

1. **Consensus.** The lever is "everyone else already switched; you're the last one." Urgency is a tempting wrong answer, but there is no deadline and no penalty for waiting. Familiarity is also wrong, because the caller does not pass as anyone the clerk knows.
2. **Insider.** The deciding fact is that the volunteer *starts* with authorized access. Being recruited and paid by outsiders is one of the ways insiders are described, and it does not change the category.
3. (b) **Reconnaissance**, phase 1. (c) **Lateral movement**, phase 4. (a) **Evading detection**, phase 6. The order is b, c, a.
4. Threat: the flood, a natural event. Vulnerability: the computer sits on the floor of a room that can flood. Asset: the scanning computer, together with the data and service it provides.
5. **Value of the target.** It must be judged from the adversary's viewpoint, and that value need not be money. A hacktivist might value the calendar because defacing it gets attention.
6. **Quantitative.** A score on a fixed numeric scale counts as quantitative in this course.
7. **Transfer.** No. Insurance changes who pays after a breach. It does not lower the likelihood or the impact.
8. (a) Technical, corrective (the course files IPS as corrective). (b) Physical, detective. (c) Managerial. The course gives no function filing for it.
9. The **device group**. The statement grouping lists **six** layers.

## Topic 2.2: Physical Vulnerabilities and Attacks [coverage: LO-2.2.A, LO-2.2.B, LO-2.2.C]

Digital defenses assume that the adversary is somewhere else. This topic covers what happens when the adversary can walk in, look over a shoulder, go through the trash or put hands on a device. It covers the common physical attacks, how physical weaknesses lead to loss, and how to rate physical risk.

### Common physical attacks [coverage: LO-2.2.A, EK-2.2.A.1, EK-2.2.A.2, EK-2.2.A.3, EK-2.2.A.4, EK-2.2.A.5, EK-2.2.A.6]

**Social engineering** often plays a part in a **physical attack**. Many physical attacks need a person to look away, hold a door or believe a story. The tactics from Topic 2.1 work in person as well as by email or phone.

The course names five common physical attacks:

- **Piggybacking.** The adversary talks an **authorized individual** into letting them through the door of a **restricted area**. The authorized person acts *on purpose*: they open the door or hold it, but only because they have been deceived. Common ruses:
  - posing as someone on a maintenance or inspection errand;
  - claiming to have forgotten their badge or **access token**;
  - arriving with arms full of boxes so that someone holds the door.
- **Tailgating.** The adversary gets into a restricted area by following closely behind an authorized person who *does not notice*. The result is **unauthorized access** without anyone choosing to grant it.
- **Shoulder surfing.** Watching someone view or type sensitive information, such as a password, a PIN or a screen of records, so that it can be used later. The adversary may use a **camera** to record the session and study it afterwards.
- **Dumpster diving.** Searching a target's **physical trash** for anything useful: printed lists, sticky notes with passwords, old badges, discarded drives.
- **Card cloning.** Copying an **access card** so that the copy works like the original. Whoever holds a cloned card can reach everything the legitimate holder is authorized to reach.

**Course rule: piggybacking vs tailgating.** Sort by *awareness*, not by who physically opened the door:

- If the authorized person *knowingly* lets the adversary in, having been deceived, it is **piggybacking**.
- If the adversary slips in behind someone who *never notices*, it is **tailgating**.

In everyday speech the two words are often used interchangeably, and some other sources split them a different way. On this exam, use the awareness test.

#### Worked example: naming the attack [coverage: LO-2.2.A, EK-2.2.A.1, EK-2.2.A.2, EK-2.2.A.3, EK-2.2.A.4, EK-2.2.A.5, EK-2.2.A.6]

| What Pinecross staff reported | Attack | Deciding detail |
|---|---|---|
| A man in a reflective vest said he had come "to check the fire panel." A staff member badged him through the staff workroom door (D2). | Piggybacking | The staff member chose to let him in, because of the inspection story |
| A woman walked through D2 a step behind a clerk who was reading a phone and never looked back. | Tailgating | The authorized person did not know she was there |
| A patron stood unusually close to the circulation desk while Mira Vale typed the `mvale` password into `desk-01`, holding a phone up at screen height. | Shoulder surfing, possibly with a camera | Watching sensitive entry so it can be used later |
| Recycling bins behind the building were found opened, and a box of old printouts of patron overdue notices was missing. | Dumpster diving | Searching discarded physical trash |
| A staff badge reader logged badge `B-0391` opening D3 at 22:40. The badge's owner was at home with their badge in a drawer. | Card cloning (suspected) | A copy of the card works with all the access of the original |

The first two rows are the pair the exam most likes to test. In both, a person went through D2 behind an authorized person. The difference is whether that authorized person *knew* and chose to let them in.

### How physical weaknesses lead to loss [coverage: LO-2.2.B, EK-2.2.B.1, EK-2.2.B.2, EK-2.2.B.3, EK-2.2.B.4, EK-2.2.B.5]

**Threats include nature.** A **threat** is not always a **human adversary** who sets out to cause harm or disruption. A **natural disaster**, such as a flood, fire, storm or earthquake, can physically wreck computers and data and knock out the digital services they provide. It counts as a threat in exactly the same way.

**Four ways an asset is compromised.** When an asset suffers **compromise**, it usually shows up as one of four outcomes:

| Outcome | Principle it breaks | Example at Pinecross |
|---|---|---|
| **Unauthorized access** to data or to restricted places | Confidentiality | Someone reads the patron database or walks into the server closet |
| **Unauthorized modification** of data | Integrity | Someone edits fines or hold requests |
| **Disruption of services** | Availability | The catalog or the public Wi-Fi goes down |
| **Theft** or destruction of digital or physical resources | Confidentiality and availability | A laptop is stolen; a server is smashed |

A **vulnerability** is the flaw or weakness that makes any of these possible.

**Power is a physical target.** Attacks on power make a device and its services unavailable. The course names three forms of **power disruption**:

- tampering with an electrical panel's **fuse** or **breaker**;
- unplugging or cutting power cables;
- damaging distribution equipment such as a **substation** or a **transformer**.

(Power disruption is our descriptive label for this group, not a term the course itself uses.)

**Entry leads to theft or copying.** If an adversary can enter the space where **sensitive information** is kept, they can steal it (**theft**) or duplicate it (**copying**). Copying is easy to miss, because nothing is gone afterwards.

**Hands-on access to a device.** Physical access exposes a device in two ways:

1. **Through its ports.** The adversary can attach a **keylogger** (a device that records every keystroke) to a **port**, or plug in an **external drive** that carries **malware**. Either can harvest user data, and malware may hand the adversary control of the device.
2. **Through physical destruction.** Smashing, burning or soaking the hardware removes the device, its data and its services all at once.

#### Worked example: tracing physical weaknesses to outcomes [coverage: LO-2.2.B, EK-2.2.B.1, EK-2.2.B.2, EK-2.2.B.3, EK-2.2.B.4, EK-2.2.B.5]

| Weakness at Pinecross | Threat | What could happen | Outcome |
|---|---|---|---|
| The breaker panel in the public hallway has no lock. | A person who flips the breakers | The lobby computers and the Wi-Fi equipment lose power | Disruption of services |
| The archive's filing cabinet of donor agreements is never locked. | A visitor who wanders in | Pages are photographed and later sold | Unauthorized access, plus copying of sensitive information |
| `desk-01` has open USB ports at the back, facing the public. | A patron with a keylogger or a malware-laden drive | Keystrokes, including passwords, are captured, or malware gives remote control | Unauthorized access, and possibly unauthorized modification |
| The scanning computer sits on the basement floor. | Floodwater | The hardware and the only copy of the scans are ruined | Destruction, plus disruption of services |

Each row runs weakness, then threat, then event, then outcome. The last row has no human adversary at all.

### Rating physical risk [coverage: LO-2.2.C, EK-2.2.C.1, EK-2.2.C.2, EK-2.2.C.3, EK-2.2.C.4]

**Why physical access changes everything.** Many **technical controls** and security **layers** lose most of their value once an adversary has **physical access** to a device. Here are three examples:

- A strong password does not help if a keylogger captures it as it is typed.
- A firewall does not help if the adversary carries the whole computer out of the building.
- Encryption does not help if the device is destroyed and the only copy is lost.

This is why physical risk deserves its own rating.

The course gives three levels for physical risk. Each one is defined by facts about the situation, so a rating must point to those facts.

- **High risk.** Sensitive systems or information sit in a space where entry is not restricted or controlled well enough. The key facts are *sensitive* and *inadequately* protected by **restricted access** or **controlled access**.
- **Moderate risk.** The exposed thing is **noncritical**: it is worth little in itself. But an adversary who gets to it gains a **foothold** toward other, more valuable resources. The danger lies in what it leads to.
- **Low risk.** The exposed thing has **low value**, *and* exploitation is unlikely. Both conditions must hold. (Unlikely exploitation is our descriptive label for the second condition, not a course term.)

**Course rule.** These levels are not just "a medium score on a grid." In particular, *moderate* has a specific meaning in this course: the exposed item has little value of its own but is a route to something that matters. When you rate, name the facts about exposure, likelihood and consequences that put the situation in its level.

#### Worked example: rating four situations at Pinecross [coverage: LO-2.2.C, EK-2.2.C.1, EK-2.2.C.2, EK-2.2.C.3, EK-2.2.C.4]

For each situation: judge likelihood, judge impact, then assign the level and the fact that decides it.

**Situation 1: the propped closet door.** On hot days, staff prop open the server closet door (D3) with a wedge. The closet holds the staff file server with patron records.

- *Likelihood:* the door opens onto a staff corridor that patrons sometimes wander into. While it is propped, nothing checks who walks in.
- *Impact:* the server holds sensitive patron data, and the server itself is critical.
- *Rating:* **High.** Sensitive systems sit in a space whose access control has effectively been switched off.

**Situation 2: the catalog kiosk.** A public catalog kiosk in the reading room has an exposed USB port. The kiosk stores nothing, but it is connected to the staff network (`10.42.0.0/16`).

- *Likelihood:* the kiosk is in public view all day, so anyone can reach the port.
- *Impact:* the kiosk itself is noncritical. But malware planted there would give an adversary a foothold on the staff network.
- *Rating:* **Moderate.** The item has little value in itself but is a route to more valuable resources.

**Situation 3: the paper cupboard.** An unlocked cupboard in the lobby holds printer paper and toner.

- *Likelihood:* there is little reason to target it, and nothing in it leads anywhere.
- *Impact:* small, cheap supplies.
- *Rating:* **Low.** Low value, and exploitation is unlikely.

**Situation 4: the signed-in desk computer.** `desk-01` stays signed in to the patron database, facing the public queue, while clerks step away to help at the shelves.

- *Likelihood:* the lobby is busy, the screen is in view, and the keyboard is within reach.
- *Impact:* every patron's records can be viewed or exported.
- *Rating:* **High.** Sensitive information sits in a space without adequate access restriction.

**What goes wrong when one of these is misclassified:**

- **Kiosk rated low.** "It stores nothing" is true, but it is not the deciding fact; the foothold is. A low rating means no one disables the port. The first malware infection then spreads from the kiosk into the staff network, and the damage is far larger than the kiosk's worth.
- **Paper cupboard rated high.** Money goes to a locked cabinet for paper while the propped server-closet door (Situation 1) waits another budget cycle.
- **Closet door rated moderate.** Calling the server "just a gateway" misses that the server *is* the sensitive asset. A moderate rating would put it below the risks that really are high.

To write any of these up, use the record format from Topic 2.1: asset and value, threat, vulnerability, likelihood, severity, final rating.

### Common confusions in 2.2 [coverage: LO-2.2.A, LO-2.2.B, LO-2.2.C]

- **Piggybacking vs tailgating.** *Confusion:* they are two names for the same thing. *Correction:* in this course, piggybacking means a deceived authorized person *knowingly* lets the adversary in. Tailgating means the adversary follows someone who is *unaware*.
- **Who opened the door.** *Confusion:* if the adversary held the door themselves, it must be tailgating. *Correction:* the test is awareness. If the authorized person saw them and chose to allow it, it is piggybacking, whoever's hand was on the door.
- **Shoulder surfing vs dumpster diving.** *Confusion:* both mean "spying on information." *Correction:* shoulder surfing watches information *as it is used* (typed or on screen). Dumpster diving collects information that has been *thrown away*.
- **Threats are always people.** *Confusion:* a threat must be an attacker. *Correction:* natural disasters are threats too.
- **Copying vs theft.** *Confusion:* if nothing is missing, nothing was taken. *Correction:* copying sensitive information compromises it as fully as stealing the original.
- **Moderate vs low.** *Confusion:* an item worth little is low risk. *Correction:* low needs both low value *and* unlikely exploitation. A low-value item that gives a foothold toward valuable resources is moderate.
- **Technical controls cover physical access.** *Confusion:* "the drive is encrypted, so physical access doesn't matter." *Correction:* hands-on access lets an adversary capture passwords as they are typed, plant malware or destroy the device. Many technical controls lose their value.

### Check yourself: 2.2 [coverage: LO-2.2.A, LO-2.2.B, LO-2.2.C]

1. A visitor with an armful of book donations asks a clerk to badge the staff door for them, and the clerk does. Is this piggybacking or tailgating? What single fact decides it?
2. Someone slips through a badge-locked door a step behind a staff member who never turns around. Name the attack.
3. Someone pulls the power cable of the network switch in a closet. Which of the four compromise outcomes is this, and which principle does it break?
4. The self-checkout station in the lobby stores no data, but its case is unlocked and it connects to the staff network. Rate the physical risk, and say why it is not low.
5. `desk-01` uses full-disk encryption. Give one way that hands-on access still puts it at risk.

### Key terms: 2.2 [coverage: LO-2.2.A, LO-2.2.B, LO-2.2.C]

- **physical attack**: an attack carried out in person against a space or a device.
- **social engineering**: manipulating people; often the way a physical attack gets started.
- **piggybacking**: getting into a restricted area because an authorized person, deceived, knowingly lets you in.
- **authorized individual**: a person who is permitted to enter a space or use a system.
- **restricted area**: a space that only authorized people may enter.
- **access token**: a physical item, such as a badge or key fob, that proves a person may enter.
- **tailgating**: getting into a restricted area by following an authorized person who does not notice.
- **unauthorized access**: getting into data or a place without permission.
- **shoulder surfing**: watching someone view or type sensitive information so it can be used later.
- **camera**: a device that records or transmits images; a shoulder surfer may use one to record what they see.
- **dumpster diving**: searching a target's discarded trash for useful information or items.
- **physical trash**: paper, devices and other items an organization throws away.
- **card cloning**: copying an access card so the copy works like the original.
- **access card**: a card that opens doors or systems for its holder.
- **threat**: anything that could cause harm, whether a person or a natural event.
- **natural disaster**: a flood, fire, storm, earthquake or similar event that can destroy equipment and data.
- **human adversary**: a person who sets out to cause harm or disruption.
- **vulnerability**: a flaw or weakness that makes compromise possible.
- **compromise**: harm to an asset through unauthorized access, modification, disruption, theft or destruction.
- **disruption of services**: a service being knocked out or made unusable.
- **theft**: taking a digital or physical resource without permission.
- **unauthorized modification**: changing data without permission.
- **power disruption**: our descriptive label (not a course term) for attacks that cut a device's electricity.
- **fuse**: a part in an electrical panel that breaks the circuit when current is too high; tampering with it cuts power.
- **breaker**: a resettable switch in an electrical panel; flipping or damaging it cuts power.
- **substation**: a facility in the power grid that steps voltage up or down; damaging it cuts power to an area.
- **transformer**: equipment that changes voltage for distribution; damaging it cuts power.
- **sensitive information**: information that would cause harm if seen, changed or taken by the wrong people.
- **copying**: duplicating information, which leaves the original in place but still compromises it.
- **keylogger**: a device or program that records every keystroke.
- **external drive**: a removable storage device, such as a USB drive, that can carry malware.
- **malware**: harmful software.
- **port**: a physical connector on a device, such as a USB socket.
- **physical destruction**: damaging hardware so that the device, its data and its services are lost.
- **physical access**: being able to touch a device or enter a space in person.
- **technical controls**: digital protections such as passwords, encryption and firewalls.
- **layers**: the multiple controls of a layered defense.
- **high risk**: in this course, sensitive assets in a space without adequate access restriction or control.
- **restricted access**: entry limited to authorized people.
- **controlled access**: entry that is checked or managed, for example by a badge reader.
- **moderate risk**: in this course, an exposed item of little value in itself that offers a foothold toward other resources.
- **foothold**: a first point of access from which an adversary can go further.
- **noncritical**: of little importance or value on its own.
- **low risk**: in this course, a low-value asset whose exploitation is unlikely.
- **low value**: worth little to the organization or to an adversary.
- **unlikely exploitation**: our descriptive label (not a course term) for a small chance that a weakness is used.

### Answers: check yourself 2.2 [coverage: LO-2.2.A, LO-2.2.B, LO-2.2.C]

1. **Piggybacking.** The deciding fact is that the clerk *knowingly* let the visitor in, deceived by the armful of donations.
2. **Tailgating.** The authorized person was unaware.
3. **Disruption of services.** It breaks availability.
4. **Moderate.** The station is noncritical in itself, but its unlocked case and network connection give an adversary a foothold toward the staff network. It is not low because the deciding fact is that foothold: low is for a low-value item whose exploitation is also unlikely, and this one sits within public reach with a route to more valuable resources.
5. Any one of these: a keylogger on a port captures the password as it is typed, so the encryption can be unlocked; a malware-laden drive plugged in while the computer is unlocked; or the device is destroyed or carried away, removing its data and services.

## Topic 2.3: Protecting Physical Spaces [coverage: LO-2.3.A, LO-2.3.B]

Protecting a space takes rules for people and barriers for things. This topic covers the managerial side first (policies and training), then the physical and power controls that mitigate physical risk, and how to choose and rank them.

### Policies and training [coverage: LO-2.3.A, EK-2.3.A.1, EK-2.3.A.2]

**Security awareness training** teaches employees three ways to help protect the organization:

1. **Recognize social engineering**, including **phishing**: messages, usually emails, that try to trick the reader into giving up information or opening something harmful.
2. **Never let anyone into a restricted area on your own badge.** This is the **badging** rule: each person enters on their own credentials. It is the direct answer to piggybacking.
3. **Prevent device theft** by keeping laptops, phones and other devices secured and in sight.

A **workstation security policy** protects the physical workplace. It can be tiered, so that stricter rules apply where more sensitive data is handled. Typical rules:

- **Lock devices whenever they are left unattended**, so that no one can use a signed-in session.
- **Clear sensitive papers off desks.** This rule is called a **clean desk policy**.
- **Block onlookers.** Use a **privacy screen filter**, which makes the screen readable only from straight in front, or a similar barrier against shoulder surfing.
- **Protect the power supply.** Plug devices into a **surge protector**, which absorbs voltage spikes, or an **uninterruptible power supply (UPS)**, which keeps a device running from a battery when power fails.

Training and policies are managerial controls (Topic 2.1). They are rules and programs that shape what people do. They protect the physical space through people's behaviour.

#### Worked example: a tiered workstation policy for Pinecross [coverage: LO-2.3.A, EK-2.3.A.1, EK-2.3.A.2]

| Tier | Where | What the data is | Rules |
|---|---|---|---|
| 1 | Public catalog kiosks in the reading room | Public catalog only | Kiosk mode resets after each session; surge protector |
| 2 | `desk-01` at the circulation desk | Patron records, in public view | Lock whenever unattended; privacy screen filter; clean desk (no printed patron lists left out); UPS so a power blip does not corrupt a checkout |
| 3 | Staff workroom computers | Staff records, donor agreements | All tier 2 rules, plus no visitors at the desk and printouts kept in a locked drawer |

Along with the policy, Pinecross runs a short annual training session. It covers spotting phishing ("expired password" emails are the most common at the branch), the one-badge-one-person rule at doors D2, D3 and D5, and never leaving a lending laptop unattended on the returns cart.

Each rule answers a specific attack from Topic 2.2:

| Rule | Attack it answers |
|---|---|
| Lock when unattended | A signed-in session being used by someone else |
| Privacy filter | Shoulder surfing |
| Clean desk | Opportunistic theft or reading of papers |
| UPS | Power disruption |
| Badging rule | Piggybacking |

### Choosing physical mitigations [coverage: LO-2.3.B, EK-2.3.B.1, EK-2.3.B.2, EK-2.3.B.3, EK-2.3.B.4, EK-2.3.B.5, EK-2.3.B.6, EK-2.3.B.7, EK-2.3.B.8]

**Start from the attack.** A defender chooses a control by first imagining how the weakness could be exploited. Then they ask three questions: what would **prevent** it, what would **detect** it, and what would **correct** its effects? This is **control selection** (our descriptive label, not a course term). It is the same type-and-function thinking from Topic 2.1, applied to one weakness at a time.

The course names these physical mitigations:

- **Perimeter barriers.** A **fence**, a **gate** or a **bollard** (a short, sturdy post that stops vehicles) around a facility. A ring of barriers **deters** adversaries: it discourages them from even attempting physical entry.
- **Locks.** A **lock** on a door, on a **server cabinet**, or on the device itself keeps equipment out of reach and stops it from being carried off.
- **Card readers.** A **card reader** checks each **badge**. It keeps an **access log** of which badge was used, at which entrance and at what time, and it turns away badges that are not authorized. (The log becomes important for detection in Topic 2.4.)
- **Vestibules and turnstiles.** An **access control vestibule** is a small space between two doors, where the second door opens only after the first has closed. A **turnstile** lets one person through per badge. Both make it hard for a badge holder to bring an unauthorized person through, whether on purpose or by accident. They are aimed squarely at piggybacking and tailgating.
- **Disabled ports.** If a device's **USB port** is switched off, an **external drive** plugged into it cannot load **malware**.
- **Backup power.** Backup power comes in two scales:
  - A **UPS** gives stored power to *one* device when mains power fails, usually for minutes.
  - A **power generator** can feed an *entire building* or a set of critical devices through a longer **power outage**.

**Ranking the fixes.** No organization can do everything at once. Organizations **prioritize** mitigations by weighing the **severity** of each risk against the **cost** of each proposed fix. High severity and low cost goes first. Low severity and high cost goes last, or the risk is accepted instead.

**Course rule.** "Deter" is how the course describes what perimeter barriers do. It is not a fourth control function. The function scheme from Topic 2.1 has only preventative, detective and corrective.

#### Worked example: a mitigation plan for the risks rated in 2.2 [coverage: LO-2.3.B, EK-2.3.B.1, EK-2.3.B.3, EK-2.3.B.4, EK-2.3.B.5, EK-2.3.B.6, EK-2.3.B.7, EK-2.3.B.8]

Mira Vale takes the four situations rated in Topic 2.2 and plans controls for each. For each weakness, the plan asks: how could it be exploited, and what prevents, detects or corrects that?

| Risk (rating from 2.2) | How it could be exploited | Proposed control | Cost (estimate) |
|---|---|---|---|
| Propped server-closet door, D3 (high) | Someone walks in and takes or tampers with the server | Door closer and propped-door alarm on D3; lockable server cabinet inside | $350 |
| `desk-01` signed in, facing the queue (high) | Records read or exported over the counter | Auto-lock after two minutes; privacy screen filter; staff training on locking | $80 |
| Catalog kiosk USB port (moderate) | A malware drive plugged in gives a foothold on the staff network | Disable the kiosk's USB ports; lock the kiosk case | $40 |
| Paper cupboard (low) | Supplies taken | None; accept | $0 |

Then Mira Vale ranks the work by severity against cost:

1. **`desk-01` controls.** High severity, very low cost, so these go first.
2. **Server-closet door.** High severity, modest cost, so it comes next.
3. **Kiosk ports.** Moderate severity, but almost no cost, so it follows straight after.
4. **Paper cupboard.** Low severity, so the risk is accepted.

Two more decisions came out of the same review:

- **Power.** A short outage last winter corrupted the circulation database during a checkout. A UPS for `desk-01` and the file server (one device each) costs about $300. The board also priced a building generator at about $15,000. For a library that can simply close during a long outage, the UPS units are cost-effective and the generator is not. The library accepts the risk of long outages.
- **The staff door.** The board asked whether a vestibule should replace D2. A vestibule would strongly resist piggybacking and tailgating, but it costs far more than the other fixes combined. For now, Pinecross relies on the card reader's log and the badging rule. The vestibule question returns in Topic 2.4, where placement is decided by sensitivity.

### Common confusions in 2.3 [coverage: LO-2.3.A, LO-2.3.B]

- **UPS vs surge protector vs generator.** *Confusion:* all three "protect power." *Correction:* a surge protector absorbs spikes but supplies no power when the mains fail. A UPS keeps *one* device running from stored power. A generator powers a *building* or a set of critical devices.
- **Lock when unattended vs clean desk.** *Confusion:* a clean desk policy means locking your computer. *Correction:* locking the device protects the digital session. A clean desk policy is about sensitive *papers* left out.
- **Card reader vs vestibule.** *Confusion:* a card reader stops piggybacking. *Correction:* a card reader rejects unauthorized badges and logs use. It does not stop a badge holder from letting someone else through. Vestibules and turnstiles are what make that hard.
- **Training vs policy vs physical control.** *Confusion:* awareness training is a physical control because it protects a physical space. *Correction:* training and policies are managerial: they are rules and programs. Locks, fences and cameras are physical.
- **Deter as a function.** *Confusion:* fences are "deterrent controls," a fourth function. *Correction:* the course says perimeter barriers deter, but its function scheme has only preventative, detective and corrective.
- **The most expensive fix first.** *Confusion:* the costliest control must be the most important. *Correction:* rank by the severity of the risk weighed against the cost of the fix. Cheap fixes for severe risks come first.

### Check yourself: 2.3 [coverage: LO-2.3.A, LO-2.3.B]

1. Which keeps a single computer running when the mains power fails: a surge protector, a UPS or a generator? What does each of the other two do?
2. Security awareness training covers three ways to help. Which one directly answers piggybacking?
3. Choose a mitigation for this risk: someone could plug a malware-laden drive into a public kiosk.
4. Two fixes are proposed. One is a $300 lock for the cabinet holding the file server, which faces a high risk. The other is an $8,000 vestibule for the archive, which faces a moderate risk. Which should come first, and on what basis?
5. What three things does a card reader record, and what does it do with a badge that is not authorized?

### Key terms: 2.3 [coverage: LO-2.3.A, LO-2.3.B]

- **security awareness training**: teaching employees to spot social engineering, follow the badging rule and prevent device theft.
- **phishing**: deceptive messages, usually emails, that trick people into giving up information or opening harmful content.
- **badging**: entering a restricted area on your own badge only, and never letting someone else in on it.
- **device theft**: someone stealing a laptop, phone or other device.
- **workstation security policy**: rules for protecting workstations and the physical workplace, often tiered by data sensitivity.
- **clean desk policy**: a rule to clear sensitive papers off desks.
- **privacy screen filter**: a screen cover that makes the display readable only from directly in front.
- **surge protector**: a device that shields equipment from voltage spikes.
- **uninterruptible power supply (UPS)**: a battery unit that keeps one device running when mains power fails.
- **prevent**: stop an attack before it happens.
- **detect**: notice an attack while it is happening.
- **correct**: fix the effects of an attack and restore normal operation.
- **control selection**: our descriptive label (not a course term) for choosing a control by imagining the attack and asking what would prevent, detect or correct it.
- **fence**: a perimeter barrier that discourages and blocks entry on foot.
- **gate**: a controlled opening in a perimeter barrier.
- **bollard**: a short, sturdy post that stops vehicles from getting through.
- **deter**: discourage an adversary from attempting entry at all.
- **lock**: a device that secures a door, cabinet or piece of equipment.
- **server cabinet**: a lockable enclosure that holds servers and network equipment.
- **card reader**: a device that reads a badge, logs its use and rejects unauthorized badges.
- **badge**: a card that identifies its holder and opens doors they are authorized to use.
- **access log**: the record of which badge was used at which entrance and when.
- **access control vestibule**: a small space between two doors that makes it hard to bring an unauthorized person through.
- **turnstile**: a gate that lets one person through at a time.
- **USB port**: a connector for removable devices; disabling it blocks malware on external drives.
- **external drive**: a removable storage device.
- **malware**: harmful software.
- **power generator**: a machine that supplies electricity to a building or critical devices during an outage.
- **power outage**: a loss of mains electricity.
- **severity**: how much harm a risk would cause; weighed against cost when ranking fixes.
- **cost**: what a proposed fix takes to buy, install and maintain.
- **prioritize**: rank mitigations so the most worthwhile are done first.

### Answers: check yourself 2.3 [coverage: LO-2.3.A, LO-2.3.B]

1. A **UPS** keeps a single computer running from stored power. A surge protector absorbs voltage spikes but supplies no power. A generator can power a whole building or a set of critical devices.
2. **Badging**: never let anyone into a restricted area on your own badge.
3. **Disable the kiosk's USB ports**, so a plugged-in drive cannot load malware. Locking the kiosk case is a good second layer.
4. **The $300 cabinet lock.** Rank by the severity of the risk against the cost of the fix. It addresses a higher-severity risk at a far lower cost.
5. It records **which badge, which entrance and what time**. It turns away the unauthorized badge.

## Topic 2.4: Detecting Physical Attacks [coverage: LO-2.4.A, LO-2.4.B, LO-2.4.C]

Prevention sometimes fails, and defenders then need to notice. This topic covers the means of noticing a physical attack, where to put those means so they work, and how to use them, together with door records, to tell when an attack is under way.

### Four ways to notice a physical attack [coverage: LO-2.4.A, EK-2.4.A.1, EK-2.4.A.2, EK-2.4.A.3, EK-2.4.A.4]

The course names four detection methods for physical attacks:

- **Cameras.** A **camera** works best when its feed is both **recording** (saved for later) and under **monitoring** (watched live). The footage documents what an adversary did. It is especially valuable for **after-incident investigation**, when defenders reconstruct what happened.
- **Guards.** A **security guard** watches an area and responds on seeing something suspicious. Unlike a camera, a guard can act on the spot.
- **Motion sensors.** A **motion sensor** alerts security staff that something is moving where nothing should be.
- **Employees.** The people who work in a space are often the first to notice an **unauthorized person**, and any **employee** can alert security.

**Course rule.** Cameras, guards, motion sensors and employees are the four detection methods named for physical attacks. Locks and vestibules come up in this topic too (see placement below), but they are preventative controls. Do not call them detective.

#### Worked example: who noticed what [coverage: LO-2.4.A, EK-2.4.A.1, EK-2.4.A.2, EK-2.4.A.3, EK-2.4.A.4]

| Event at Pinecross | Method that noticed it | What it could do |
|---|---|---|
| A clerk saw an unfamiliar person in the staff workroom with no visitor sticker and called the branch manager. | Employee | Raise the alarm early; the clerk knows who belongs |
| At 02:10, the sensor in the server closet reported movement while the building was closed. | Motion sensor | Alert security that something moved where nothing should |
| The next morning, recorded footage of D3 showed a person in a hooded jacket at 02:08. | Camera (recorded) | Document the event for investigation |
| During a busy Saturday, the guard at the lobby post stopped someone heading for the staff corridor. | Guard | Observe and respond on the spot |

### Placing detective controls [coverage: LO-2.4.B, EK-2.4.B.1, EK-2.4.B.2, EK-2.4.B.3, EK-2.4.B.4]

A detection method only helps where it can see, hear or sense the attack. The course gives placement guidance for each method.

**Cameras.** Choose a camera's position by weighing four things:

- its **coverage** (how much it can see);
- its **angle**;
- how easily an adversary could reach it for **tampering**;
- how useful its footage of an adversary's activity at that spot would be.

Points of **ingress** (entry) and **egress** (exit) are common camera sites, because everyone who comes or goes passes them.

**Motion sensors.** Do not put one in a **high-traffic area**. A busy space triggers frequent **false alarms**, and staff soon start ignoring alerts, including the real one. Better sites are places where no movement is expected, such as a **server room**, or places where sensitive material is stored and few people go.

**Locks and vestibules.** Every entrance to an area holding sensitive information or systems should have a **lock**. The most sensitive areas can add an **access control vestibule**, which counters **piggybacking** and **tailgating**. (As noted above, these are preventative controls that the course discusses alongside placement.)

**Guards.** Deploy them according to the spot:

- A **stationary guard** stays put and covers one area, entrance or valuable item continuously. Stationary guards work best at a **chokepoint**, where traffic funnels through one place: a gate, a lobby, a door into a more secure zone.
- A **patrolling guard** moves around and suits the **perimeter** and outdoor areas. A patrolling guard is harder for an adversary to predict, and because the guard might come back at any moment, the adversary is under time pressure.

#### Worked example: placing controls at Pinecross Library [coverage: LO-2.4.B, EK-2.4.B.1, EK-2.4.B.2, EK-2.4.B.3, EK-2.4.B.4]

Pinecross has a modest budget for three cameras, two motion sensors and one guard shift. Here is the reasoning, place by place.

- **Front entrance (D1).** Everyone enters and leaves here, so it is the main point of ingress and egress. *Camera:* yes, mounted high inside the lobby, where it is hard to reach and faces arriving people. *Guard:* the lobby is the chokepoint, so the one guard shift is a **stationary** post here during open hours.
- **Rear loading door (D4).** This is a second point of ingress, opening onto the parking area and out of the staff's sight. *Camera:* yes.
- **Server closet (D3).** This holds the most sensitive system. *Camera:* yes, outside the door, to capture who goes in. *Motion sensor:* yes, inside, because no one should be moving in there most of the time.
- **Local-history archive (D5).** Sensitive donor records are stored here, and few people go in. *Motion sensor:* yes.
- **Public reading room.** It is busy all day. *Motion sensor:* **no**, because it would raise constant false alarms. The cameras at the entrances already capture who came in.
- **Outside.** When the county adds a night guard, that guard should **patrol** the perimeter and the parking area instead of standing at one spot.
- **Locks and a vestibule.** D2, D3 and D5 each have a badge lock, because every entrance to a sensitive area needs a lock. If the library later funds one vestibule, it belongs at D3: the server closet is the most sensitive area, and a vestibule there counters piggybacking and tailgating.

![Floor plan of the invented library showing cameras at D1, D4 and D3, motion sensors in the server closet and the archive, a stationary guard in the lobby and a patrol route outside](../assets/unit-2-library-floorplan.svg)

### Using detective controls and door records [coverage: LO-2.4.C, EK-2.4.C.1, EK-2.4.C.2, EK-2.4.C.3]

**Cameras after a breach.** After a **physical breach** is detected, defenders use both live and recorded **footage** to retrace the adversary's path and actions. Cameras also provide ongoing visual monitoring of a space. **Facial recognition** software can be added, so that the system raises an alert when an unauthorized person enters a controlled area.

**Motion sensors paired with cameras.** A **motion detector** on its own says only that something moved. Paired with a camera, it lets defenders look at the space the moment an alert fires and **verify** whether the breach is genuine: an intruder, or a cleaner who stayed late.

**Door entry logs.** When staff unlock a restricted door with an **electronic badge**, the reader can record the badge and the time. A **door sensor** can also record how long the door stayed open. The result is an **entry log**. Piggybacking or tailgating may show up in it as an **open duration that is longer than normal**, because the door stays open while a second person goes through.

#### Worked example: reading the D3 door log [coverage: LO-2.4.C, EK-2.4.C.1, EK-2.4.C.2, EK-2.4.C.3]

Here is one day's export from the server closet door (D3). The last column is how many seconds the door stayed open. You can print the same rows in a terminal:

```sh runnable
printf '%s %s %s %s %s\n' 08:02:15 B-0412 D3 granted 5 09:47:30 B-0418 D3 granted 4 11:15:02 B-0527 D3 denied 0 11:15:40 B-0412 D3 granted 38 13:22:09 B-0418 D3 granted 6 16:58:51 B-0433 D3 granted 21
```

```text expected-output
08:02:15 B-0412 D3 granted 5
09:47:30 B-0418 D3 granted 4
11:15:02 B-0527 D3 denied 0
11:15:40 B-0412 D3 granted 38
13:22:09 B-0418 D3 granted 6
16:58:51 B-0433 D3 granted 21
```

**Step 1: set the baseline.** On ordinary entries the door is open for 4 to 6 seconds. That is the normal length of time for one person to walk through.

**Step 2: flag the long durations.**

| Time | Badge | Result | Open (s) | Flag |
|---|---|---|---|---|
| 08:02:15 | B-0412 | granted | 5 | normal |
| 09:47:30 | B-0418 | granted | 4 | normal |
| 11:15:02 | B-0527 | denied | 0 | note: rejected badge |
| 11:15:40 | B-0412 | granted | 38 | **unusually long** |
| 13:22:09 | B-0418 | granted | 6 | normal |
| 16:58:51 | B-0433 | granted | 21 | **unusually long** |

**Step 3: read the context.**

- **11:15.** Badge `B-0527` was turned away at 11:15:02. Thirty-eight seconds later, an authorized badge opened the door, and it stayed open for 38 seconds. One reading fits well: someone without access was let in by an authorized person, which would be piggybacking. The log alone cannot show whether the badge holder knew, so it could also be tailgating.
- **16:58.** A 21-second opening with no rejected badge nearby. Possibly someone followed the badge holder in (tailgating). Possibly the badge holder was carrying equipment in. The log cannot tell these apart either.

**Step 4: verify with the cameras.** The log points to *when*. The recorded footage from the camera outside D3 shows *who* and *how*. In this invented case, the 11:15 footage shows the holder of `B-0412` holding the door for a person in a delivery uniform: piggybacking. The 16:58 footage shows a staff member wheeling in a cart of replacement drives: no incident.

Each tool did one job. The card reader logged the entries, the door sensor timed them, and the camera verified them. A motion sensor in the closet, paired with the same camera, would let staff run the same verify step live after hours.

### Common confusions in 2.4 [coverage: LO-2.4.A, LO-2.4.B, LO-2.4.C]

- **Cameras prevent vs detect.** *Confusion:* cameras are preventative because people behave when watched. *Correction:* in this course, cameras are detective. They document and reveal an attack, and they are most effective when recorded and monitored.
- **Motion sensors belong everywhere.** *Confusion:* more sensors means more security. *Correction:* a sensor in a busy area floods staff with false alarms, so real alerts get ignored. Put sensors where movement is not expected.
- **Stationary vs patrolling guards.** *Confusion:* a patrolling guard is always better because they cover more ground. *Correction:* stationary guards suit chokepoints, where traffic funnels. Patrolling guards suit perimeters and outdoor areas, where unpredictability and time pressure matter.
- **Locks and vestibules as detection.** *Confusion:* because the course mentions them under placement, they are detective controls. *Correction:* they are mainly preventative. The four detection methods are cameras, guards, motion sensors and employees.
- **A long door-open time proves tailgating.** *Confusion:* any long open duration is a tailgating event. *Correction:* a long duration is a *flag*. It may mean piggybacking or tailgating, or something innocent. Verify with camera footage, and use nearby entries, such as a rejected badge, as context.
- **Motion alert means breach.** *Confusion:* an alert from a motion detector confirms an intruder. *Correction:* pair it with a camera to verify whether the breach is genuine.

### Check yourself: 2.4 [coverage: LO-2.4.A, LO-2.4.B, LO-2.4.C]

1. Why is the public reading room a poor place for a motion sensor? Name a better place.
2. Should the guard for the lobby be stationary or patrolling? What about a guard for the parking lot? Give the reason for each.
3. On a door log, normal open times are 4 to 6 seconds, and one entry shows 38 seconds. What could it mean, and what would you check next?
4. A motion sensor in the server closet alerts at 02:10. What other detective control lets staff verify whether the breach is genuine?
5. Name the four detection methods the course gives for physical attacks.
6. List the factors to weigh when choosing where to mount a camera, and name a common camera site.

### Key terms: 2.4 [coverage: LO-2.4.A, LO-2.4.B, LO-2.4.C]

- **camera**: a detective control that records or shows a space; most effective when both recorded and monitored.
- **recording**: saving camera footage so it can be reviewed later.
- **monitoring**: watching a camera feed live.
- **after-incident investigation**: reconstructing what happened once an incident is over.
- **security guard**: a person who watches an area and responds to suspicious activity.
- **motion sensor**: a device that alerts security when something moves where it should not.
- **employee**: a person who works in the space; often the first to notice an intruder.
- **unauthorized person**: someone who is not permitted in a space.
- **coverage**: how much of an area a camera can see.
- **angle**: the direction and viewpoint from which a camera sees.
- **tampering**: interfering with a device, such as blocking, moving or disabling a camera.
- **ingress**: a point of entry.
- **egress**: a point of exit.
- **false alarm**: an alert with no real intrusion behind it.
- **high-traffic area**: a space where many people move all the time.
- **server room**: a room that holds servers, where movement is rarely expected.
- **lock**: a device that secures an entrance; every entrance to a sensitive area should have one.
- **access control vestibule**: a two-door entry space that counters piggybacking and tailgating.
- **piggybacking**: an authorized person, deceived, knowingly lets an adversary in.
- **tailgating**: an adversary follows an authorized person in without that person noticing.
- **stationary guard**: a guard posted at one spot for continuous coverage; best at chokepoints.
- **patrolling guard**: a guard who moves around a route; best for perimeters and outdoor areas.
- **perimeter**: the outer boundary of a facility.
- **chokepoint**: a place where traffic is funneled through one passage, such as a gate or lobby.
- **facial recognition**: software that identifies faces and can alert when an unauthorized person enters a controlled area.
- **physical breach**: an adversary's unauthorized entry into a physical space.
- **footage**: video recorded or shown by a camera.
- **motion detector**: another name for a motion sensor.
- **verify**: confirm whether an alert reflects a genuine breach.
- **electronic badge**: a badge read by a card reader to unlock a door.
- **door sensor**: a sensor that records when a door opens and how long it stays open.
- **entry log**: the record of door openings, including badges, times and open durations.

### Answers: check yourself 2.4 [coverage: LO-2.4.A, LO-2.4.B, LO-2.4.C]

1. The reading room is busy all day, so a sensor there would raise frequent false alarms, and staff would start ignoring alerts. Better places are where movement is not expected, such as the server closet, or where sensitive material is stored and few people go, such as the archive.
2. **Lobby: stationary.** It is a chokepoint where traffic funnels. **Parking lot: patrolling.** It is a perimeter or outdoor area, where an unpredictable guard puts adversaries under time pressure.
3. It could be piggybacking or tailgating, because the door stayed open while a second person went through. It could also be innocent. Next, check the camera footage for that time, and look at nearby log entries, such as a rejected badge just before.
4. A **camera** covering the closet. Looking at its feed when the alert fires lets staff verify whether the breach is genuine.
5. **Cameras, guards, motion sensors and employees.**
6. Weigh coverage, angle, exposure to tampering, and how useful the footage of an adversary would be at that spot. Entry and exit points (ingress and egress) are common sites.
