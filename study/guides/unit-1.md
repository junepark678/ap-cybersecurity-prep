---
unit: 1
title: Introduction to Security
topics: ["1.1", "1.2", "1.3", "1.4", "1.5"]
---

# Unit 1 · Introduction to Security [coverage: LO-1.1.A]

Mira Vale volunteers at Pinecross Library. She’s booked a recording booth for a
project about the sounds of the library just before it opens. A message on her
phone says she’s about to lose the booking. She has one hand on the door and
one thumb over the reply button.

What would you want to know before she taps it?

Throughout this guide, try making a decision with just the information Mira has.
For each worked example, cover the explanation and write down **one detail you
observed, one conclusion it supports and one step you’d take next**. If you change
your mind, circle the detail that made the difference.

The tags beside each heading connect the lesson to a learning objective (LO)
and the essential knowledge (EK) that supports it. Use them to find a topic
you want to practise again.

**Jump to a topic**

- [1.1 How a message puts you under pressure](#11-understanding-social-engineering-coverage-lo-11a-lo-11b-lo-11c)
- [1.2 What a login history can tell you](#12-suspicious-website-logins-coverage-lo-12a-lo-12b-lo-12c)
- [1.3 Who can see your activity on public Wi-Fi](#13-best-practices-for-public-networks-coverage-lo-13a-lo-13b-lo-13c)
- [1.4 How to check a convincing voice or video](#14-ai-based-cybersecurity-attacks-coverage-lo-14a-lo-14b)
- [1.5 How to catch a mistake in an AI alert](#15-leveraging-ai-in-cyber-defense-coverage-lo-15a-lo-15b)

## 1.1 Understanding Social Engineering [coverage: LO-1.1.A, LO-1.1.B, LO-1.1.C]

### Find the action hiding in the message [coverage: LO-1.1.A, EK-1.1.A.1, EK-1.1.A.2]

**Social engineering** means manipulating a person into doing something that
helps an attacker. In Mira’s case, the booking gives her a good reason to pay
attention. To judge the danger, look for the verb that tells her what to do.

Most attempts arrive electronically. An email might include an attachment, a text
might ask for a reply, or a private message on social media might point to a web
page. The same manipulation can happen in person. Imagine someone outside the
booth offering to sort out the booking if Mira reads out a code from her phone.

Look for three kinds of requests. More than one can appear in the same conversation.

| What the person is asked to do | What to watch for |
| --- | --- |
| Reveal something private | A question that draws out a personal detail, even in casual conversation. This is **elicitation**. |
| Open a file | An unexpected download or attachment that could harm the device when opened. |
| Follow a link | A shortcut to a page that may collect secrets or offer a dangerous download. |

Next, look for pressure. **Unit 1 uses two names for pressure tactics.**
Intimidation gives you something to fear if you refuse. Urgency makes you feel
that even a short delay will cost you. A single sentence can do both.

### Worked example · Read the message twice [coverage: LO-1.1.B, EK-1.1.B.1, EK-1.1.B.2, EK-1.1.B.3]

Mira’s phone shows these three lines in a text from an unfamiliar number.

> Booth booking under review.\
> Your borrowing privileges will be suspended if you don’t respond.\
> You have two minutes to reply with the sign-in code on your phone.

**First read — mark the pressure.** Try covering the last line. The threat to
borrowing privileges still works. Now uncover the last line and cover the
middle one. The short deadline still makes it hard to think. Separating the lines
helps you explain how each tactic works.

| Clue | Tactic | Effect on Mira’s decision |
| --- | --- | --- |
| “privileges will be suspended” | Intimidation | Fear of losing access makes complying feel like the safest choice. |
| “two minutes” | Urgency | She may decide there’s no time to walk a few steps to the desk and check. |

**Second read — underline the request.** “Reply with the sign-in code” asks
Mira to reveal a secret. Even if the deadline were real, why would someone
handling a booth booking need her sign-in code?

These tactics take advantage of ordinary habits of thought. Avoiding harm is
usually useful. Hurrying can be sensible when the last bus is pulling away.
Here, fear changes which danger seems most important, and time pressure crowds
out a useful check. Someone who understands how login codes work can still
feel both effects. Blaming a victim for being careless misses that explanation.

**Mira’s decision.** She leaves the message unanswered, keeps the code private
and walks to the staffed desk. She can explain what the message asked for
without showing the code. If she were away from the library, she could call
using the number printed on her library card. Replying to the sender for
reassurance would leave the same person in charge of both the claim and its
confirmation.

### Follow the possible harm [coverage: LO-1.1.C, EK-1.1.C.1, EK-1.1.C.2, EK-1.1.C.3]

A good explanation connects the requested action to a particular loss. Saying
“her information could be stolen” leaves out the most useful part of the story.
Which information, and what could someone do with it?

- **A personal answer.** A name, home address, phone number, birth date or
  employer can help someone sound like the account owner. Even a pet’s name can
  matter if a service asks for it as a challenge question during account recovery.
  Someone who learns the answer may be able to pass that check and impersonate
  the owner.
- **A fresh code.** A service might send Mira a one-time password to confirm a
  sign-in. If another person started that sign-in and already passed the other
  checks, the code could complete it. The service sets the code’s expiry time.
  The two-minute deadline in the message tells Mira nothing about that time.
- **Malware installation.** Opening a harmful attachment could put a program
  on the device that lets someone else control it.
- **Loss of browser data.** A harmful download could copy saved information
  out of the browser, even if Mira never fills out a form.
- **Credential theft.** A link could take Mira to an imitation sign-in page.
  Whoever controls it can collect the username and password she enters there.
  To check whether anyone then used those details, staff would need records
  from the real service.

Suppose Mira has already replied with the code. Waiting for it to expire leaves
open the possibility that someone has already used it. She should promptly tell
library staff through a trusted channel, check recent account activity with them
and follow the library’s account recovery instructions. Reporting exactly what
she shared helps staff decide which access to review.

**Common confusion — a clue versus a conclusion.** A real booking can have a
deadline. The deadline explains the pressure, while the request for a sign-in
secret gives Mira a specific reason to stop. Point to both details if you’re
explaining why this message deserves attention.

**Check yourself**

1. Someone at the door casually asks which pet Mira named on her account
   recovery form. There’s no threat or deadline. Which part of social engineering
   could still be present, and how could that answer matter?
2. A notice reads “You’ll lose your place if you leave this line.” Give the
   strongest Unit 1 pressure label. What extra wording would establish a short
   deadline too?
3. A caller knows Mira’s booking time and asks for her password to keep
   the booking. Mira opens the library calendar herself and sees that time
   beside her name on a public list. What does the calendar confirm?
   Why does the caller’s knowledge carry little weight?
4. A friend says, “I could only use that code once, so it was fine to share it.”
   Which use of the code has the friend overlooked?

**Answers and feedback**

1. **Elicitation.** The question draws out a private answer that may let someone
   pass a recovery check as Mira. If you looked only for threatening language,
   go back to the action the person wants.
2. **Intimidation.** Losing a place is the threatened consequence. A phrase
   such as “within the next minute” would add urgency. If you picked urgency,
   try finding a time limit in the original words.
3. **The booking time is correct.** Anyone who can read the public list
   can repeat Mira’s name and time. Those details give her no reason to
   trust the caller with her password. She can check the request with the
   library using a number she already knows.
4. **Someone else could use it first.** A single successful use may be enough
   to finish a sign-in. Ask who started the sign-in before using any code.

**Key terms**

- **Social engineering** manipulates someone into making a decision that helps
  an adversary. **Elicitation** draws information out of a person.
- An **email** goes to an electronic mailbox. A **text message** is a short
  message sent to a phone number. A **social media message** reaches a person
  through a social platform.
- A **malicious file** contains harmful content or instructions.
  A **malicious link** directs someone to a harmful destination.
- **Psychological principles** describe patterns in how people think and act.
  **Fear** is a response to a perceived threat. **Intimidation** uses a threat
  to influence a choice.
- **Urgency** pushes someone to hurry. A **time-sensitive** decision is one
  whose outcome depends on when it’s made.
- **Personal information** describes or identifies a person. **Impersonation**
  means posing as someone else. A **challenge question** checks identity by
  asking for an answer the owner is expected to know.
- A **one-time password (OTP)** is a secret valid for one use. An
  **authentication login code** is a value used to confirm a sign-in.
- The term **malware** covers software intended to cause harm or unauthorized
  access. **Credential capture** is the collection of someone’s sign-in
  details by an unauthorized party.

## 1.2 Suspicious Website Logins [coverage: LO-1.2.A, LO-1.2.B, LO-1.2.C]

### Worked example · Which rows belong together? [coverage: LO-1.2.A, EK-1.2.A.1, EK-1.2.A.2]

Mira checks the sign-in history for her library account, `mvale`. Each row
records one attempt to sign in to the website. The **source** is the network
address the library recorded for the request. A **success** means the service
accepted the sign-in. A **failure** means it refused that attempt.

Mira usually signs in just before the library opens at nine. She recognizes
the computer `desk-01`, remembers correcting a typing error there on Monday
and says she has never used a tablet with this account. Times are local.
All the addresses in this practice record belong to the library’s internal
network. Several people can share a device or appear under one address.

| Row | Day and time | Device | Source | Result |
| --- | --- | --- | --- | --- |
| 1 | Mon 08:46:12 | desk-01 | 10.42.1.20 | Failure |
| 2 | Mon 08:46:28 | desk-01 | 10.42.1.20 | Success |
| 3 | Tue 02:14:04 | Tablet | 10.42.8.16 | Failure |
| 4 | Tue 02:14:11 | Tablet | 10.42.8.16 | Failure |
| 5 | Tue 02:14:18 | Tablet | 10.42.8.16 | Failure |
| 6 | Tue 02:14:25 | Tablet | 10.42.8.16 | Failure |
| 7 | Tue 08:51:09 | desk-01 | 10.42.1.20 | Success |

Read down the result column, then across each row. Before you read on,
write the row numbers you would include in a report and a reason for each group.

**Rows 1–2 fit Mira’s account of Monday.** One rejection followed by a success
16 seconds later on her usual machine fits a corrected typo. The timing,
device and Mira’s recollection all support that explanation.

**Rows 3–6 deserve attention.** From 04 to 25 seconds past the minute is
21 seconds. In that short span there are four failures, all at an hour Mira
rarely signs in, all from a device she doesn’t recognize. The repeated source
helps group the records. The regular spacing is consistent with software making
attempts. A device automatically retrying an outdated password could also
produce regular failures.

**Row 7 needs its own explanation.** Over six and a half hours have passed. The
address and machine match Monday’s routine. Ask Mira whether she made this
sign-in. Joining it to the tablet attempts simply because it comes next in
the table could turn a routine morning visit into a false claim of a break-in.

An **online password attack** involves submitting possible passwords to a live
service or device. The guesses might be passwords many people use, variations
on familiar patterns or passwords stolen elsewhere. Guessing fits the overnight
activity. The record doesn’t show the values submitted, who submitted them or
even whether the values changed. Every attempt in the suspicious group failed.

Here is a useful report Mira can give staff.

> Please review attempts 3–6 for `mvale`. Four sign-ins failed in 21 seconds at
> about 2 a.m. I don’t recognize the tablet. I’m concerned about password
> guessing. Did this device ever get access, and were any account details changed?

**Common confusion — attempted access versus compromise.** A compromise means
someone gained unauthorized access. Even a success on an unfamiliar device
would establish that the service granted access, leaving the identity of
the person to check. Confirmation that someone else signed in without
permission would establish compromise. The current evidence warrants reporting
the activity and taking precautions now.

### Why a password that looks complicated can be predictable [coverage: LO-1.2.B, EK-1.2.B.1, EK-1.2.B.2]

Imagine a website awards a green check for including a number and another
for including punctuation. Many people satisfy both checks the same way.
They start with a word or two, add two digits from a year and put a symbol
at the end. The check marks tell you what kinds of characters are present.
They tell you very little about how surprising the choices are.

Think about the difference between what feels private and what someone
else could learn. A family member’s name, a pet mentioned in photos or a
date celebrated in public posts can narrow the choices considerably. An
attacker can use information about a person to make a password dictionary,
a list of plausible guesses. Software can submit guesses from such a list
repeatedly. This explains why even an unusual family name can be a poor
choice for that family’s accounts.

There’s also a risk that has nothing to do with how predictable a password
was when it was made. If a password stolen from another service is still
used here, it may work on the first attempt. A history with few failures
can therefore miss some kinds of account abuse.

### Choose a safeguard for each weakness [coverage: LO-1.2.C, EK-1.2.C.1, EK-1.2.C.2, EK-1.2.C.3]

Mira decides to improve her logins while staff check the records. She opens
account settings through her usual trusted route. Here’s how she can check
whether each change addresses the problem she has in mind.

| Weakness | Change | How it helps |
| --- | --- | --- |
| A short, familiar pattern | Have a password manager generate and save a long, random password. | Length gives more room for choices. Random selection makes common human habits less useful to a guesser. |
| A memorable family event in a password | For a secret she needs to remember, use a long passphrase of randomly chosen, unrelated words. | Public details and favorite quotations offer fewer clues to the choice. |
| A password shared by several accounts | Give each account its own independently chosen secret. | A leak at one service leaves the others with different passwords. |
| A password someone may already know | Replace the exposed password and enable multifactor authentication wherever available. | The old password stops working, and future sign-ins require a different kind of proof as well. |

With **multifactor authentication (MFA)**, a service can check something
Mira knows, her password, and something she has, such as a registered phone
that generates a one-time code. A person with just the password would still
face the second check. This also explains the danger of forwarding a code in
Topic 1.1. Use a code only for a sign-in you initiated on the intended service.

**Check yourself**

1. Suppose staff learn the tablet’s clock was wrong, but the website recorded
   all times using its own correct clock. Which of the three warning signs in
   rows 3–6 would you remove?
2. A new row at 02:14:32 on the same tablet says “Success.” Write one thing
   that is now established and one thing you would still ask Mira.
3. Two accounts have the same long, randomly generated password. A leak at
   one service puts which property of the password plan to the test? What
   change addresses that weakness?
4. A page asks for a password followed by a childhood nickname. A classmate
   counts two boxes and calls this MFA. How would you check that claim?

**Answers and feedback**

1. **Keep all three.** The website’s time still shows a short burst and an
   unusual hour. The device is still unfamiliar. Check which clock supplied
   the evidence before discarding a clue.
2. **Access was granted for that attempt.** Ask whether Mira authorized or
   recognizes the successful session. If you identified a particular attacker,
   point to the field that proves who was holding the tablet. There isn’t one.
3. **Uniqueness.** Replace the leaked password everywhere it was used, choosing
   a different fresh value for each account. Adding length to one shared
   replacement would leave the same problem.
4. **Count kinds of proof.** Both answers rely on something the user knows.
   A code from a registered device could add proof of possession. Another
   personal fact can also be easy to discover.

**Key terms**

- An **online password attack** tests possible secrets against a functioning
  login. A **common password** is widely chosen. A **stolen password** is one
  someone obtained without permission.
- **Failed login attempts** are rejected sign-ins. An **unusual time** falls
  outside the owner’s routine. An **unknown device** is one the owner can’t
  identify as expected.
- A **password pattern** is a repeated way of constructing a password. A
  **special character** is a symbol such as punctuation. A
  **personally significant date** marks an event important to the user.
- **Personal information** describes or identifies a person. A **password
  dictionary** collects likely password choices. An **automated tool** is
  software that carries out tasks with little repeated human input.
- **Long** describes a secret with many characters. **Random** describes a
  choice made by chance. **Unique** describes a secret used for just one
  account.
- A **password manager** stores login secrets and can generate them.
  A **passphrase** uses several words as one secret.
- **Multifactor authentication (MFA)** checks identity using at least two
  different kinds of evidence. A **one-time code** is a value accepted once
  for a particular check.

## 1.3 Best Practices for Public Networks [coverage: LO-1.3.A, LO-1.3.B, LO-1.3.C]

### Separate what a person can do from why they do it [coverage: LO-1.3.A, EK-1.3.A.1, EK-1.3.A.2]

The distinction between skill and motive applies beyond public networks.
Unit 2 calls a low-skilled adversary who relies on tools they don’t understand
a **script kiddie**. That label alone won’t tell you whether the person wants
money, attention or something else.

Imagine hearing that someone disrupted a wireless network for an entire
afternoon. You know the effect lasted a long time. How much technical skill
did it take? Why did the person do it? Each question needs its own evidence.

**For skill, look at who made the tools.** Unit 1 groups adversaries into two
broad categories. In this classification a low-skilled adversary buys
ready-made tools and relies on the known weaknesses those tools handle. A
high-skilled adversary can write tools or adapt them as defenses change.
That person may also discover a previously undocumented weakness, called a
zero day here. A skilled person can use a familiar tool too. Evidence of a
single tool purchase tells you less than evidence that the person depends
entirely on purchased tools.

**For motive, look for the outcome the person wanted.** Money suggests greed.
Wanting people to notice suggests recognition. Settling a personal score points
to revenge. Political goals, personal beliefs and dedication to a cause are
also possible. These six motives have no built-in ranking.

Try this distinction on a short report. Someone who depends entirely on
purchased tools admits wanting public credit for a disruption. The dependence
supports the low-skilled category. The wish for credit suggests recognition.
If you learned only the cost of the damage, you’d have too little evidence
to assign either label.

### Distinguish three kinds of wireless activity [coverage: LO-1.3.B, EK-1.3.B.1, EK-1.3.B.2, EK-1.3.B.3]

A wireless access point connects devices to a network by radio. It can
announce the network in little transmissions called beacons. The name you
see in a Wi-Fi menu is the service set identifier, or SSID. Think about what
changes for a person using that menu in each of these situations.

| Situation | Classification | Deciding detail |
| --- | --- | --- |
| A visitor chooses a convincing copy of the library network. The connection runs through an unauthorized access point. | **Evil twin** | A substitute access point borrows the real name or a close imitation. Its operator can record traffic passing through it. |
| An adversary deliberately overwhelms the radio frequencies in use with strong interference. Visitors can no longer exchange messages with the real access point. | **Jamming** | Legitimate communication is blocked. Unit 1 classifies this as **denial of service**. |
| Someone on foot records where the library’s wireless announcements can be heard outside the building and what type of network they advertise. | **War driving** | The person is surveying wireless coverage. Despite the name, walking counts. No connection is required. |

A slow connection alone leaves many possible explanations. To identify
jamming, look for evidence of deliberate interference. Likewise, finding
two access points with one name can be normal in a large building. To
identify an evil twin, look for evidence that one is an unauthorized imitation.

**Common confusion — capturing traffic versus reading its contents.** Imagine
a visitor reaches the intended website over a properly protected HTTPS
connection while on an evil twin. The operator can save the encrypted traffic.
Reading the protected page or form data would require the key that unlocks it.
Encryption changes what an observer can learn from a recording.

### Worked example · Inspect a network name [coverage: LO-1.3.C, EK-1.3.C.1]

Mira wants to post a public recording of the library doors opening. The
staffed desk confirms the guest network name is exactly `Pinecross Library`.
Her phone offers a name that looks right. A staff member compares the approved
name with the one the phone displays.

Try the comparison locally. This optional command just prints the two sample
names between brackets. It makes no network connection. The first quoted name
is the one staff confirmed. Keep the space just before the last quote in
the second name.

```sh runnable
printf '[%s]\n' 'Pinecross Library' 'Pinecross Library '
```
```text expected-output
[Pinecross Library]
[Pinecross Library ]
```

Read from the right bracket toward the left. On the first line you meet
the letter `y`. On the second you meet a space. Mira skips the offered network
because its name differs. If a name matches exactly, that clears this check.
An exact copy is still possible, so she asks staff about any remaining doubt
before connecting.

### Decide what a bystander could learn [coverage: LO-1.3.C, EK-1.3.C.2, EK-1.3.C.3]

Staff help Mira find the intended guest network. It has **unencrypted Wi-Fi**.
The wireless link itself gives her traffic no privacy. Many internet services
supply their own encryption. For example, HTTPS protects what she sends to
the library’s website, even on this link. Other information may travel
separately. An ordinary unencrypted DNS query asking for the network address
of `pinecross.test` can reveal the site name to a nearby observer.

Mira has two things to do. One is to read public opening hours. The other
is to visit a confidential support service whose name alone could disclose
something personal. In both cases, assume HTTPS protects the pages and the
name lookup is exposed. For the hours, she may accept the possibility that
someone learns she visited the library site. For the second task, she may
choose to wait for a connection she trusts. **Unit 1 asks you to weigh the
sensitivity of the information that could be exposed.** Explain which fact
about the task drove your choice.

A virtual private network (VPN) can change that decision. In the example
below, all traffic, including name lookups, goes through the VPN. It encrypts
the trip from Mira’s device to the VPN provider. The local network and
internet service provider can see a connection to the VPN, but the traffic
inside it is hidden from them.

![A VPN protects the route from the device to the VPN provider. HTTPS continues through the provider to the website.](../assets/unit-1-privacy.svg)

At the far end of the tunnel the VPN provider can see what comes out,
including ordinary unencrypted name lookups. HTTPS still protects the page
contents on the rest of the trip to the website. Choosing a VPN means deciding
whether to trust that provider with the information it can observe.

**Check yourself**

1. A report says someone rewrote a tool after a defense changed and wanted
   payback for a cancelled event. Which details support the Unit 1 skill
   and motive labels?
2. A report describes someone collecting beacons while walking. Later,
   deliberate radio interference stops visitors from connecting. Give a
   separate label for each activity and a broader category for the second.
3. A visitor chose the exact advertised SSID. Staff later confirmed the
   access point was an unauthorized copy. What attack fits, and what could
   its operator do with a properly encrypted HTTPS exchange?
4. A student says, “The page is encrypted, so nobody nearby can tell which
   site I looked up.” What assumption needs checking? How would the VPN in
   the diagram change who can see that lookup?

**Answers and feedback**

1. **High-skilled and revenge.** Rewriting the tool shows adaptation.
   Payback explains the motive. If you used the event’s importance to judge
   skill, look again for evidence about tool creation.
2. **War driving, then jamming.** Jamming is a denial of service attack
   because it prevents use of the network. For the first label, focus on
   what was observed, regardless of how the observer travelled.
3. **Evil twin.** The operator could record the exchange but would need the
   key to read its protected contents. A name match rules out a spelling
   difference. It can’t establish ownership.
4. **Check how the name lookup travels.** A plain DNS query could reveal
   the site. Routing that query inside the VPN hides it from local observers
   and the internet provider. The VPN provider can see the plain query as
   it leaves the tunnel.

**Key terms**

- A **low-skilled adversary** relies on ready-made tools. A
  **high-skilled adversary** can build or adapt tools and discover new flaws.
- A **known vulnerability** is an already identified weakness. An
  **undocumented vulnerability** is a flaw that hasn’t been recorded before.
  **Zero day** is the Unit 1 name for a newly discovered flaw that hasn’t been
  recorded before.
- **Greed** seeks financial gain. **Recognition** means wanting attention.
  **Revenge** aims to repay a perceived wrong.
- **Politics** involves pursuing political goals. **Beliefs** are personal
  convictions. **Dedication to a cause** means commitment to advancing a goal.
- A **wireless access point (WAP)** links wireless devices to a network.
  An **access point (AP)** connects wireless devices to a network. An **evil
  twin** imitates a trusted network to attract users.
- A **network name** is the label users see. A **service set identifier (SSID)** is the exact sequence of characters that names a Wi-Fi network.
- An **encrypted protocol** uses agreed rules to protect the contents of
  messages. **HTTPS** is the encrypted protocol used for secure web connections.
- An **electromagnetic (EM) signal** carries energy through electric and
  magnetic fields. In this unit, a **wireless signal** is a radio transmission.
  **Jamming** disrupts radio communication with interference. **Denial of
  service (DoS)** deprives authorized users of service.
- A **beacon** announces a wireless network. **War driving** surveys wireless
  networks by listening for their announcements while moving around.
- **Unencrypted Wi-Fi** lacks encryption on the wireless link. A **DNS query**
  is a lookup request, often for a site’s address. **Data sensitivity** reflects
  how much harm disclosure could cause.
- A **virtual private network (VPN)** provides an encrypted path to another
  network. A **VPN provider** runs the far end of a VPN’s encrypted path. For a
  VPN user, a **service provider** supplies the internet connection that carries
  the encrypted path.

## 1.4 AI-Based Cybersecurity Attacks [coverage: LO-1.4.A, LO-1.4.B]

### When a familiar voice asks for something unexpected [coverage: LO-1.4.A, EK-1.4.A.1, EK-1.4.A.2]

Leah Neri, a close friend, has co-produced Mira’s oral history interviews
for two years. Late one evening Mira receives a short clip of Leah talking
to the camera, with her usual habit of tapping the microphone before she
starts. Leah says the library drive has failed and asks Mira to upload
tonight’s unreleased interviews to a new storage link right away.

The face, the voice and the habit all match. What do they prove about who
is asking?

Artificial intelligence (AI) tools can learn patterns from examples. Some
can generate new sound or images that resemble a real person. A digital
avatar based on photos and recordings can appear to speak for that person
on a video call. Voice impersonation can work on a phone call where there
is no picture to question. Someone who believes the imitation may send money
or reveal private information.

The listener can also be a machine. Some services use features of a voice
to check who is signing in. A convincing imitation may fool a service that
relies on voice alone. The risk here is that a person could gain account
access even if no friend or relative ever sees the clip.

Written messages pose a related problem. Phishing uses deceptive messages
to trick people into actions such as giving up their passwords. A large
language model (LLM) is a kind of generative AI that can produce fluent
writing in many languages. A phishing message may read as naturally as a
note from a friend. Awkward phrasing once helped readers spot some scams.
An LLM can now polish a rough message in seconds, removing that warning sign.
Check who sent the message and what it asks you to do, even when every
sentence reads smoothly.

### Four other ways AI can change the risk [coverage: LO-1.4.A, EK-1.4.A.3, EK-1.4.A.4, EK-1.4.A.5, EK-1.4.A.6]

Imitated voices and persuasive writing are the two uses you’re most likely
to notice directly. For each of the next four, ask what information the
tool starts with and what could go wrong.

| What the tool has access to | What could go wrong | Whose interests are at risk? |
| --- | --- | --- |
| Confidential material in its training data or supplied by users | A specially worded request could cause an assistant to disclose private details it retained or can access. | A person named in private interview notes could lose control of their story. |
| Web pages used for training | Someone deliberately adds a false claim to a page or publishes a misleading page. If that material enters the training set, a model may repeat the claim. | Visitors could act on an invented library policy. |
| Public websites and social media | AI can rapidly collect and combine scattered public facts about someone. This information gathering is called reconnaissance. | A volunteer might trust a stranger who seems to know all about an upcoming event. |
| A large collection of program code | AI coding assistants can help an adversary write malware, turn an ordinary program to harmful use or identify weaknesses in a large project. | A flaw in a recording application could endanger many people’s files. |

**Common confusion — private facts coming out versus false claims going in.**
Suppose an assistant reveals a real, unpublished interview detail. The harm
is disclosure. Now suppose it reports a drive outage that never happened.
The harm is misinformation. To conclude that someone deliberately influenced
training, you’d need evidence that the false claim was planted and entered
the training material. A wrong answer by itself leaves the cause open.

### Worked example · Check the speaker and the claim separately [coverage: LO-1.4.B, EK-1.4.B.1, EK-1.4.B.2]

Before she opens the link, Mira lists what the clip actually gives her.

| Evidence | What it helps establish | What still needs checking |
| --- | --- | --- |
| A chatbot Mira consults says the library drive is offline this week. | One more source repeats the story. | Have library staff reported any outage? |
| The clip names tonight’s interview session. | The sender knows one accurate detail. | Was that private? Session times are listed on the library’s public events page. |
| Leah’s face, voice and microphone habit all look right. | Whoever made the clip had good samples of Leah. | Did Leah herself send it? |

**Check the claim.** Mira reads the drive status notice that library staff
maintain, then asks the evening desk. Nothing is wrong with the drive, so
the reason given for the new link is false.

**Check the speaker.** Mira does not answer inside the message thread. She
phones Leah on the number she has had saved for years. When the two began
recording sensitive interviews, they chose a secret word together, never
wrote it down and never used it in front of anyone. Mira waits for Leah
to say it first. Leah does, and says she sent no clip and knows nothing
about a new link. The word stays between them. A session time copied from
the events page could never do that job.

Each check came from a source independent of the clip. Mira declines the
upload and reports the message. Her decision holds up even if nobody ever
learns how the clip was made.

For this exercise the clip was generated. Try changing that one fact. If
someone reused a genuine old recording with a misleading caption, the same
two checks would still help. An effective safety decision can survive a
change in your theory about the technology.

**Protect the account too.** An agreed word helps two people recognize
each other. For an account that checks a voice, turn on MFA so the service
also requires independent evidence, such as approval on a registered device.
Even a successful voice imitation then leaves another check to pass. Only
approve a sign-in you started. Keep sign-in codes separate from any secret
word you share with a friend.

### Keep private material out and verify what comes back [coverage: LO-1.4.B, EK-1.4.B.3, EK-1.4.B.4]

Mira also wants help organizing her interview notes. Some chatbots and
virtual assistants use conversations for continued training. Information in
a request might be retained and later exposed. She keeps personal information
and sensitive material out of these tools, including recordings, contact
details and the secret word she shares with Leah. Even a transcript with names removed could
identify a person through a distinctive story.

She can still ask for useful help. Compare a request that includes the private
transcript with this one.

> Suggest headings for a blank interview outline about a first job.

The second request gives the tool a task it can do without the private
material. Mira can fill in the details herself offline. If the reply includes
factual claims, she verifies them against a reliable, lasting record created
by people with direct knowledge. For the fee, that was the library’s current
published schedule. Two assistants may repeat the same error, even in
different words.

**Check yourself**

1. A caller knows the exact title of a public event and sounds just like
   the organizer. Explain how each clue could mislead you. What would you
   do before sharing a private guest list?
2. A service checks a voice twice, once for each of two sentences. What
   change would protect it if both voice checks accepted an imitation?
3. A chatbot quotes a private interview accurately. Another repeats a
   made-up rule from a deliberately altered page included in its training
   set. Identify the harm in each case. Which one involves a true statement?
4. A volunteer wants to paste private contact details into a chat assistant
   to make a sign-up sheet. Suggest a safer request and explain why removing
   the chat from view afterward is a weak substitute.
5. A report says an AI tool examined a large application for weaknesses.
   A classmate describes that as writing malware. What evidence is missing?

**Answers and feedback**

1. **The title is public and the voice could be imitated.** Public details
   can turn up through reconnaissance. Use a previously verified contact
   route to confirm who asked and whether they’re entitled to the list.
   Even a genuine organizer needs permission to receive it.
2. **Add an independent factor**, such as confirmation on a registered
   device. Saying two different sentences still relies on the same voice.
3. **Disclosure first, misinformation second.** A true detail can be
   harmful precisely because it was private. The second case traces a
   falsehood back to material used for training.
4. **Ask for a blank sheet with column headings.** Fill it in privately.
   Removing a visible conversation gives no assurance about whether its
   contents were already retained or used for training.
5. **Looking for flaws and producing harmful code are different activities.**
   The report describes an inspection. You would need evidence of harmful
   software being written to support the classmate’s claim. Defenders also
   inspect applications.

**Key terms**

- **Impersonation** means posing as someone else. **Voice impersonation**
  imitates how a particular person sounds. A **digital avatar** is a computer-made
  representation of someone.
- **Voice-based authentication**, also called **voice authentication**, checks
  identity using vocal characteristics.
- **Generative AI** makes new content from learned patterns. A
  **large language model (LLM)** learns patterns in language to process and
  produce text.
- **Phishing** uses misleading messages to induce risky actions.
  **Unnatural language** is wording that sounds awkward or out of place.
- A **prompt** is a request given to an AI tool. **User input** includes
  anything the user supplies. **Training data** consists of examples a model
  learns from. A **training set** is the collection of examples used to train a
  model.
- **False information** is an inaccurate claim. **Reconnaissance** gathers
  information about a target. **Social media** lets people share posts and
  messages. A **public website** offers information anyone can read.
- An **AI-enhanced coding tool** assists with writing or reviewing programs. A
  **code base** is a project’s collection of code. A **vulnerability** is a
  weakness that could be exploited. The term **malware** covers software
  intended to cause harm or unauthorized access.
- A **shared secret** is private information agreed on by the people using it.
  A **secret word** is a shared secret used as a private identity check. To **authenticate identity**
  means to verify who someone claims to be.
- **Multifactor authentication (MFA)** checks identity using at least two
  different kinds of evidence. A **second authentication factor** adds a
  distinct kind of proof.
- A **chatbot** exchanges conversational messages. A **virtual assistant**
  helps carry out tasks in response to requests. **Continuous training** uses
  additional data to keep updating a model.
- **AI output** is the material an AI tool produces. A **reputable source** has
  relevant expertise and a record of reliability. A **non-AI-based source**
  provides evidence independent of AI generation.

## 1.5 Leveraging AI in Cyber Defense [coverage: LO-1.5.A, LO-1.5.B]

### Who should review a proposed change? [coverage: LO-1.5.A, EK-1.5.A.1, EK-1.5.A.2, EK-1.5.A.3]

The library wants to keep private interviews available to the people who
recorded them. A security team has to think about three different questions.
Who may open a recording? Does the application actually check permission?
How would staff find out about repeated attempts to open restricted material?

AI tools can help with all three. To choose a reviewer, identify **what
would change** if the team accepted the suggestion. In Unit 1 each type
of proposal needs a specific human review **before** anyone puts it into use.

| AI proposal | Person who must review it | What that person checks |
| --- | --- | --- |
| Change a setting so only approved staff can open the private archive. | A knowledgeable **security technician** | Compare the proposed access list to the approved jobs. Check that the right staff can still work and everyone else is excluded. |
| Change the application so it checks permission before playing a recording. | A knowledgeable **programmer** | Read the proposed code. Test that an authorized listener can play a sample and someone without permission can’t. |
| Raise a warning when a pattern of refused requests appears. | An experienced **detection engineer** | Try the proposed rule against examples of ordinary use and activity worth investigating. Look for missed events and needless warnings. |

A security technician can also ask a tool to review firewall rules, the
settings that allow or block network traffic. For instance, the tool might
suggest tightening access to the computer that stores recordings. The
technician should check which legitimate connections the change would
interrupt. A suggestion can close a gap and still prevent the library from
doing its work.

**Common confusion — two kinds of rules.** A firewall rule that controls
which connections may pass changes the security configuration. A detection
rule describes what the monitoring system should notice. The word “rule”
alone won’t tell you who reviews it. Look at the proposed effect. Likewise,
two changes that both protect recordings may require different reviewers if
one changes a setting and the other changes program instructions.

### Worked example · Test the warning before trusting it [coverage: LO-1.5.B, EK-1.5.B.1, EK-1.5.B.2, EK-1.5.B.3, EK-1.5.B.4]

On a busy network, opening pages, saving recordings and signing in can
produce millions of digital events in a day. Even at one second per event,
a person working eight hours without a break could examine only
8 × 60 × 60 = 28,800 events. Among a million records that leaves more than
970,000 unread. A few of them might be the only early signs of trouble.

A trained model can quickly sort incoming events by how much they resemble
harmful or harmless activity. It may flag an unusual combination of time,
device and repeated failures for someone to review first. Fast, consistent
screening can help people catch patterns they might miss in a long list.
The model can still mistake routine activity for danger or overlook a real
problem.

A team can also ask AI to **draft a rule** for an automated detection system.
A rule states a condition explicitly. You can check a proposed rule by hand,
even if you don’t know how the model learned to recognize patterns.

Here is a draft for the library. The numbers are a local proposal for this
exercise.

> Notify staff on the fourth failed sign-in for one account within any
> 30 seconds. Count only failures.

The detection engineer tests the proposal on a copy of
[Mira’s history from Topic 1.2](#12-suspicious-website-logins-coverage-lo-12a-lo-12b-lo-12c).
At each row, count failures for `mvale` in the preceding 30 seconds,
including the row you’re reading. Cover the last two columns and predict
where an alert first appears.

| Local time | Result | Failures in the window | New alert? |
| --- | --- | --- | --- |
| Mon 08:46:12 | Failure | 1 | No |
| Mon 08:46:28 | Success | 1 | No |
| Tue 02:14:04 | Failure | 1 | No |
| Tue 02:14:11 | Failure | 2 | No |
| Tue 02:14:18 | Failure | 3 | No |
| Tue 02:14:25 | Failure | 4 | Yes |
| Tue 08:51:09 | Success | 0 | No |

At 02:14:25, the window reaches back to 02:13:55. All four tablet failures
fit. Monday’s failure has long since dropped out. The later success happens
hours outside the window. This check establishes that the proposed rule
would trigger at the intended moment on this example.

**Now try to find a mistake the system could make.** In a separate staff
test, a known device retries an old password four times in 21 seconds.
The same rule fires. The activity needs attention, but treating it as a
confirmed intruder could needlessly lock a legitimate user out. In the
other direction, a single unauthorized sign-in using a stolen password
could succeed without triggering this rule at all. The engineer documents
both limits before deciding where the rule will be useful.

The team also tests the explanation attached to an AI alert.

> **Draft summary** — Four tablet failures followed by a successful tablet
> sign-in. Likely account takeover.

Check that sentence against the original device column in Topic 1.2. The
later success belongs to `desk-01`. A reviewer corrects the summary to
“Four overnight tablet failures within 21 seconds. No successful tablet
sign-in shown. Check with the account owner.” A system can count every
failure correctly and still tell the wrong story about what followed.

### Decide what happens after detection [coverage: LO-1.5.B, EK-1.5.B.3, EK-1.5.B.4]

**An alert brings in a person.** For Mira’s ambiguous record, the team
chooses to notify staff. They can contact her through a trusted route,
review any successful sessions and decide whether an account change is
needed. Sending that notification leaves the account’s access unchanged.

**A corrective action changes something.** For a different situation,
suppose a reviewed policy allows the system to pause access to a particular
recording when it detects likely unauthorized sharing. The system can apply
that limited pause automatically and notify staff to investigate. That can
stop further downloads while a person checks permission. A mistaken pause
would also delay valid listeners, so the team considers that cost when
choosing the response.

The payoff comes from shortening the time between a harmful event and a
useful response. Early intervention could protect private interviews from
exposure or keep an incident from damaging equipment, interrupting services
or destroying stored work. Faster sorting helps only if the team can act on
the right evidence.

**Check yourself**

1. A proposal would change which network connections reach the archive.
   A second would flag unusually frequent refusals. Who reviews each, and
   when?
2. The player sometimes skips a permission check. AI suggests a change to
   its program instructions. Who should test it? Give two outcomes the review
   should confirm.
3. In a fresh test, failures for one account occur at 09:00:01, 09:00:12,
   09:00:23 and 09:00:34. Would the library’s draft rule notify staff on
   the last row? Explain your count.
4. A tool labels an event “likely harmful” and sends a message to staff.
   A manager assumes the recording can no longer be downloaded. Which
   evidence would settle this?
5. Why keep the original login table when an assistant can summarize
   thousands of records so quickly? Use a specific mistake from this lesson.

**Answers and feedback**

1. **A security technician** checks the firewall configuration.
   **A detection engineer** checks the warning rule. Both reviews happen before use. If
   you chose one person for both, underline “reach” and “flag.”
2. **A programmer** reviews the code before it’s applied. An authorized
   listener should still hear the recording. An unauthorized listener
   should be denied. Testing only that the player opens misses the
   protection the change is supposed to provide.
3. **No.** At 09:00:34 the window starts at 09:00:04. Just the last three
   failures fit. If you counted four, mark the start of the window before
   counting the rows again.
4. **Look for a recorded change in access** and have authorized staff verify
   the restriction took effect. The message proves that a warning was sent.
   A separate action would be needed to pause downloads.
5. **The original records let a reviewer check the claim.** The draft
   attributed a success to the tablet when the device was `desk-01`.
   Quick screening saved reading time. Checking the relevant rows prevented
   an unsupported conclusion about account takeover.

**Key terms**

- A **security configuration** is the set of settings that protect a system.
  **Firewall rules** decide which network traffic can pass. **Access controls**
  determine who may use a resource and what they may do with it. A
  **security technician** evaluates and maintains security settings such as
  firewall rules and access controls.
- **Application code** gives a program its instructions. A **vulnerability**
  is a weakness that could be exploited. A **mitigation** reduces a risk.
  A **programmer** writes, checks and changes code.
- A **detection rule** describes a pattern to flag. An
  **automated detection system** checks activity for warning signs.
  A **detection engineer** designs and tests ways to identify suspicious
  activity.
- A **network** connects devices so they can exchange information.
  A **digital event** is an occurrence such as a sign-in or file request.
  **Malicious activity** is behavior intended to cause harm or misuse access.
- A **trained model** has learned patterns from examples. **Malicious**
  describes harmful intent. **Harmless** describes activity that poses no
  danger in the situation.
- An **alert** calls attention to a possible problem. A **corrective action**
  changes conditions to reduce or stop a problem. **Cybersecurity personnel**
  are people responsible for protecting systems and information.
- **Threat detection** identifies signs of possible harm. A **response**
  is what people or systems do about detected threats. **Digital infrastructure**
  includes the devices, networks and services that keep digital work running.
