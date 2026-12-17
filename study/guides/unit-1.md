---
unit: 1
title: Introduction to Security
topics: ["1.1", "1.2", "1.3", "1.4", "1.5"]
---

# Unit 1: Introduction to Security [coverage: 1.1.A, 1.1.B, 1.1.C, 1.2.A, 1.2.B, 1.2.C, 1.3.A, 1.3.B, 1.3.C, 1.4.A, 1.4.B, 1.5.A, 1.5.B]

This unit is about security for one person. It is not yet about data centers, firewalls or encryption
algorithms. You will learn how people get talked into helping an attacker, how weak logins get
guessed, what can go wrong on a shared Wi-Fi network, and how artificial intelligence (AI) changes
both attack and defense. Most of the unit is conceptual. The hands-on parts are reading tasks: you
pick out the pressure in a message, find the warning signs in a login history, and compare network
names character by character.

**How each topic is laid out.** Every topic follows the same pattern: plain explanations, then one
or more worked examples, then a list of common confusions, then "check yourself" questions with
answers, then key terms. Try each check-yourself question before you read its answer. The answers
are in their own subsection for that reason.

**What the tags mean.** The square-bracket tag after each heading names the parts of the course
framework that the section teaches. A three-part id such as `1.2.A` is a learning objective (what
you should be able to do). A four-part id such as `1.2.A.2` is an essential knowledge statement (a
fact or idea you need for it).

**Framework notes.** Some sections contain a block that starts with **Framework note**. It marks a
place where this course classifies or names something differently from everyday speech, or where
the course deliberately leaves a question open. On the exam, the course's version is the one that
counts.

**The running example.** Every example follows one invented person and place, so you can watch the
same events from five angles. Mira Vale (she/her) is a high school student who volunteers at the help desk of
Pinecross Library. Mira signs in to the library's staff site, `pinecross.test`, with the username
`mvale`, usually from the help-desk computer `desk-01`. The library's internal network uses
addresses in `10.42.0.0/16`, and the library offers free guest Wi-Fi to the public. None of these
people, places, addresses or messages is real.

**Contents**

1. [1.1 Understanding Social Engineering](#11-understanding-social-engineering-coverage-11a-11b-11c)
2. [1.2 Suspicious Website Logins](#12-suspicious-website-logins-coverage-12a-12b-12c)
3. [1.3 Best Practices for Public Networks](#13-best-practices-for-public-networks-coverage-13a-13b-13c)
4. [1.4 AI-Based Cybersecurity Attacks](#14-ai-based-cybersecurity-attacks-coverage-14a-14b)
5. [1.5 Leveraging AI in Cyber Defense](#15-leveraging-ai-in-cyber-defense-coverage-15a-15b)
6. [Unit wrap-up: one week at Pinecross](#unit-wrap-up-one-week-at-pinecross-coverage-11a-12a-13b-14b-15b)

## 1.1 Understanding Social Engineering [coverage: 1.1.A, 1.1.B, 1.1.C]

Many attacks in this unit don't begin with a broken computer. They begin with a person who has been
persuaded. This topic teaches you to spot the persuasion, to explain why it works so well, and to
predict what a victim stands to lose.

### What social engineering is and how it arrives [coverage: 1.1.A, 1.1.A.1]

**Social engineering** is manipulating a person into doing something that helps an adversary. The
target is a human decision, not a flaw in software. The adversary doesn't need to defeat a lock if
someone inside will open the door for them.

Most social engineering arrives in an electronic message:

- an **email**;
- a **text message** (SMS or a chat app);
- a **social media message**, such as a direct message, a comment that tags you, or a friend
  request with a note attached.

It also happens face to face. A visitor at the help desk who "just needs" a patron's phone number
is trying the same thing in person.

Whatever the channel, the message is built to get you to do one of three things:

| The act the adversary wants | What it looks like |
|---|---|
| Give away private details (**elicitation**) | "Reply with your date of birth to confirm." "What was the name of your first pet?" |
| Open a **malicious file** | An attachment called an invoice, a form, a photo or a schedule |
| Follow a **malicious link** | "Verify your account here." "See who viewed your profile." |

Here is a habit worth building. When you finish reading a message that feels off, ask yourself:
*Which of the three does it want from me?* Every social engineering message ends in one of these
three requests. If you can name the request, you can refuse it.

### Two pressure tactics: intimidation and urgency [coverage: 1.1.A, 1.1.A.2]

A bare request ("send me your birthday") rarely works. Adversaries add pressure. This unit names two
pressure tactics.

- **Intimidation** threatens a bad outcome if you don't comply. The outcome might be a locked
  account, a fine, getting reported, losing a privilege, or getting someone else in trouble.
- **Urgency** invents a reason you must act *right now*: a deadline minutes away, a "final notice",
  or an offer that "expires tonight".

The two often appear together, but they are different ideas. Intimidation is about *what* bad thing
will happen. Urgency is about *when* you must act. A message can use one without the other.

| Sounds like intimidation | Sounds like urgency |
|---|---|
| "Your account will be closed." | "within the next 10 minutes" |
| "Failure to respond will be reported." | "Act now." |
| "You will lose your spot." | "Today only." |
| "Legal action may follow." | "This link expires at midnight." |

> **Framework note.** In Unit 1, intimidation and urgency are the only two tactics the course
> names. Unit 2 adds a longer list, for example leaning on someone's claimed authority or saying
> that "everyone else already did it". When a message pressures you some other way, notice it, but
> don't stretch the two Unit 1 labels to cover it. Everyday speech often calls any pressure a
> "scare tactic". The course separates the threat of a consequence (intimidation) from the
> pressure of time (urgency).

### Why pressure works [coverage: 1.1.B, 1.1.B.1, 1.1.B.2, 1.1.B.3]

Social engineers don't need to fool everyone. They rely on **psychological principles**, the
well-known tendencies in how people decide and behave. Those tendencies hold for most people most of
the time, including smart people, careful people and security experts.

**Fear powers intimidation.** People are wired to steer clear of harm. When a message puts a harmful
outcome in front of you, your attention narrows to escaping it. The quickest escape on offer is
usually the one the message supplies: tap the link, reply with the detail. The adversary designs
the message so that complying *feels* like the safe choice.

**Time pressure powers urgency.** When something seems **time-sensitive**, people reflexively hurry.
That reflex helps in a real emergency and hurts you in a fake one. Hurrying removes the short pause
in which you would normally ask two questions: *Does this request make sense?* and *Is it safe?*
Urgency doesn't attack your judgment. It attacks the time you need to use it.

Put together, fear supplies a reason to act and urgency removes the time to think. The defense
follows directly: **put the pause back.** A genuine organization can wait five minutes while you
check through a channel *you* choose. You can type the real address yourself, call a number you
already have, or ask the person in person.

### What a victim can lose [coverage: 1.1.C, 1.1.C.1, 1.1.C.2, 1.1.C.3]

The three acts lead to three kinds of harm.

**Personal information enables impersonation.** Your name, birth date, home address, employer,
phone number and even your pet's name are **personal information**. With enough of it, an adversary
can pose as you to other people and organizations. That is **impersonation**. The same facts are
often the answers to **challenge questions**, the "What was your first pet's name?" prompts that many
websites use to confirm who you are before a password reset. A leaked pet's name can turn into
a reset account.

**A one-time code gives away the door.** Many services prove it's you by sending a
**one-time password (OTP)** or an **authentication login code** by text, email or an app. Such a
code is meant to be typed into the service's own sign-in page, one that *you* opened. If you read
the code to someone, reply with it, or type it into a page someone sent you, you hand the adversary
the one piece they were missing. They can then use that service in your name.

**A file or a link can do three kinds of damage.** Opening a malicious download or following a
malicious link can:

1. install **malware** (harmful software) on your device;
2. pull out data your browser has stored, such as saved passwords, autofill details, or the tokens
   that keep you signed in;
3. send you to a counterfeit page that looks like a real sign-in screen and records whatever you
   type. That is **credential capture**.

### Worked example: a text that wants three things [coverage: 1.1.A.1, 1.1.A.2, 1.1.B.2, 1.1.B.3, 1.1.C.1, 1.1.C.2, 1.1.C.3]

At 4:52 p.m. on a Friday, Mira's phone shows this text message.

```text
From: +1 555 0142
PINECROSS LIBRARY STAFF NOTICE: Volunteer account mvale was flagged
for a policy violation and will be DISABLED at 5:00 PM today.
Disabled volunteers are removed from the schedule and reported to
their school. To keep your access, verify now:
https://pinecross-card.test/verify
Then reply with your date of birth and the 6-digit code we just sent you.
```

**Step 1: find the pressure.** Read line by line and label each piece.

| Phrase | What it does | Unit 1 label |
|---|---|---|
| "will be DISABLED" | Threatens loss of access | Intimidation |
| "at 5:00 PM today" (8 minutes away) | Sets a deadline too short to check anything | Urgency |
| "removed from the schedule and reported to their school" | Raises the stakes with harsher consequences | Intimidation |
| "verify now" | Demands immediate action | Urgency |

**Step 2: find the requests.** The message asks for all three acts at once, which is unusual and a
warning sign in itself.

| Request | Which act | What it could cost Mira |
|---|---|---|
| Open `https://pinecross-card.test/verify` | Follow a malicious link | The real staff site is `pinecross.test`. This address only *contains* the name. A copied sign-in page there could capture Mira's password, or the page could deliver malware. |
| "reply with your date of birth" | Elicitation | A birth date helps an adversary impersonate Mira and answer challenge questions. |
| "the 6-digit code we just sent you" | Elicitation of an authentication login code | The code would let the adversary finish signing in as Mira. |

**Step 3: notice what the code tells you.** A sign-in code arrives only when someone starts a
sign-in. Mira didn't start one, so someone else did, just now. That detail turns a scam text into
evidence that someone may already be working on her account. Topic 1.2 follows this clue.

**Step 4: put the pause back.** The 5:00 p.m. deadline belongs to the adversary, not to the library.
Mira doesn't tap the link and doesn't reply. She calls the library's front desk on the number
already saved in her phone. The coordinator confirms that the library sends no such notices, and
Mira forwards a screenshot of the text to the library's IT technician. She
mentions the code she didn't ask for, because that is the most useful fact in the whole message.

### Common confusions [coverage: 1.1.A, 1.1.B, 1.1.C]

- **Intimidation vs. urgency.** Intimidation is a threatened consequence ("you'll be reported").
  Urgency is a time limit ("within 10 minutes"). "Your prize expires in an hour" uses urgency with
  no threat at all.
- **Social engineering vs. breaking into a computer.** Social engineering targets a person's
  decision. No software flaw is needed, so technical defenses alone aren't enough.
- **"It only counts if I click."** Not true. Replying with private details *is* the attack
  succeeding. That is elicitation, and it needs no link at all.
- **"The code expires soon, so sharing it is harmless."** A code only has to work for the minute
  the adversary needs. Its short life protects you only if nobody else gets it.
- **"My pet's name is just trivia."** For many sites, it is a challenge-question answer, which makes
  it a key to your account.
- **"The link has the library's name in it, so it's the library's."** Anyone can put a name inside
  an address. `pinecross-card.test` is a different site from `pinecross.test`.

### Check yourself [coverage: 1.1.A, 1.1.B, 1.1.C]

1. Label each line as intimidation, urgency, or neither.
   (a) "Respond within the hour or this offer disappears."
   (b) "If you ignore this, your parents will be told about your account activity."
   (c) "Hi! Your new library card is ready to pick up at the front desk."
2. Using the idea of how people react to time pressure, explain why adding "act within 10 minutes"
   makes a scam more likely to work.
3. A "get to know you" quiz on social media asks, "What street did you grow up on? What was your
   first pet's name?" Which of the three acts is it after, and what harm could follow?
4. Mira receives a sign-in code she didn't request. A minute later a caller who says they are from
   library IT asks her to read the code aloud "to confirm her identity." What does the caller gain
   if she does?
5. Name three things that can happen to a victim who opens a malicious file or follows a malicious
   link.

#### Answers [coverage: 1.1.A.2, 1.1.B.3, 1.1.C.1, 1.1.C.2, 1.1.C.3]

1. (a) Urgency. The deadline is the pressure, and losing an offer isn't a threatened punishment.
   (b) Intimidation. It threatens a consequence and sets no deadline. (c) Neither. It asks for
   nothing private, has no link, and applies no pressure.
2. People tend to hurry when something seems time-critical. Hurrying cuts out the pause in which
   the victim would ask whether the request makes sense and whether it's safe. A short deadline
   removes the evaluation step.
3. Elicitation, because it draws out private details. Those details are common challenge-question
   answers, so they could help an adversary reset the victim's accounts or impersonate them.
4. Access to the service in Mira's name. The code completes a sign-in that someone else started.
   The call combines elicitation with the claimed need to "confirm" her.
5. Malware is installed on the device; data stored in the browser is pulled out; the victim lands
   on a counterfeit page that captures the credentials they type.

### Key terms [coverage: 1.1.A.1, 1.1.A.2, 1.1.B.1, 1.1.B.2, 1.1.B.3, 1.1.C.1, 1.1.C.2, 1.1.C.3]

- **social engineering**: manipulating a person, rather than a machine, into acting in a way that
  helps an adversary.
- **elicitation**: getting a target to reveal private details, often by making the question seem
  harmless or required.
- **malicious file**: an attachment or download built to cause harm when opened.
- **malicious link**: a link that leads to harm, such as a counterfeit sign-in page or a malware
  download.
- **email**: an electronic message sent to an inbox; one of the usual delivery routes.
- **text message**: a short message sent to a phone number; one of the usual delivery routes.
- **social media message**: a direct message, comment or request on a social platform; one of the
  usual delivery routes.
- **intimidation**: pressure through a threatened bad outcome for not complying.
- **urgency**: pressure through an invented need to act immediately.
- **psychological principles**: predictable tendencies in how people decide and behave, which
  social engineers exploit.
- **fear**: the drive to avoid harm; intimidation uses it to provoke a hasty reaction.
- **time-sensitive**: seeming to need action before a deadline; urgency fakes this so the victim
  skips careful thought.
- **impersonation**: posing as someone else in order to be trusted as them.
- **personal information**: details that identify a person, such as name, birth date, address,
  employer, phone number or pet's name.
- **challenge question**: a question a site asks to confirm identity, such as a first pet's name;
  its answer is often guessable from personal information.
- **one-time password (OTP)**: a code that works once, for a short time, to prove identity.
- **authentication login code**: a code sent during sign-in to confirm that the real account owner
  is signing in.
- **malware**: software written to harm a device, its data or its user.
- **credential capture**: collecting usernames and passwords that a victim types into a
  counterfeit page.

## 1.2 Suspicious Website Logins [coverage: 1.2.A, 1.2.B, 1.2.C]

A password is the most common lock on the internet. This topic shows you how adversaries pick
locks by guessing, how to read the traces that guessing leaves, and which habits make guessing
fail.

### Online password attacks [coverage: 1.2.A, 1.2.A.1]

An **online password attack** goes after a *live* login: the real sign-in page of a website, an
app, or a device's lock screen. Each guess is submitted to the real system, which accepts or
rejects it. The guesses come from three places:

- **common passwords**: the short list of passwords that huge numbers of people choose;
- passwords that follow **common patterns** (covered below);
- **stolen passwords**: passwords leaked from some *other* site. They work whenever someone reuses
  the same password in more than one place.

Online attacks have a weakness. Because every guess goes through the real system, every guess can
be recorded. That record is the login history, and reading it is the hands-on skill of this topic.

> **Framework note.** "Online" here means guessing against a live login, not "on the internet in
> general." Unit 4 contrasts this with attacks on stored copies of passwords and divides the
> sources of guesses more finely. For Unit 1, it's enough to know the three sources above.

### Reading the signs in a login history [coverage: 1.2.A, 1.2.A.2]

Three signs suggest that someone is guessing at a login:

1. **A burst of failed login attempts** in a short window. A person who mistypes fails once or
   twice. A tool fails dozens of times a minute.
2. **Attempts at an unusual time**: unusual *for that account's owner*. 2:00 a.m. is ordinary for
   a night-shift worker and strange for a student who only signs in after school. You need a
   baseline of the owner's normal pattern before "unusual" means anything.
3. **Attempts from an unknown device**: a computer, phone or browser the owner doesn't recognize.

The more signs a row (or a group of rows) fits, the stronger the case that it's an attack.

**Suspicious is not the same as compromised.** These signs tell you that someone is probably
*trying* to get in. They don't tell you that anyone *succeeded*. A failed attempt is, by
definition, a failure. The rows that deserve the hardest look are successes that the owner can't
explain. Even then, the history alone usually can't settle the question. You have to check with
the owner.

### Worked example: Mira's login history [coverage: 1.2.A.1, 1.2.A.2, 1.2.C.3]

After seeing the text from topic 1.1, the library's IT technician pulls the recent sign-in history
for `mvale` on the staff site. First, the baseline: Mira volunteers on Tuesdays and Thursdays from
3:30 to 6:00 p.m. on `desk-01`, and sometimes checks her schedule from her phone in the evening.
The staff site uses a password plus a code sent to the owner's phone.

| Row | When | Result | Device | Source |
|---|---|---|---|---|
| 1 | Tue 15:31 | Success | `desk-01` | library staff network, 10.42.3.15 |
| 2 | Tue 20:47 | Success | Mira's phone (seen before) | Mira's home network |
| 3 | Thu 02:11:02 | Failed | Unrecognized Linux PC | unfamiliar network, 203.0.113.77 |
| 4 | Thu 02:11:05 | Failed | Unrecognized Linux PC | 203.0.113.77 |
| 5 | Thu 02:11:09 | Failed | Unrecognized Linux PC | 203.0.113.77 |
| 6 | Thu 02:11–02:14 | 27 more failures | Unrecognized Linux PC | 203.0.113.77 |
| 7 | Thu 02:40 | Failed | Unrecognized Windows PC | unfamiliar network, 203.0.113.91 |
| 8 | Thu 15:29 | Success | `desk-01` | 10.42.3.15 |
| 9 | Fri 07:55 | Success | New Windows laptop (never seen before) | Mira's home network |
| 10 | Fri 16:51 | Password accepted; code never entered | Unrecognized Linux PC | 203.0.113.77 |

**Trace the rows against the three signs.**

| Rows | Burst? | Unusual time? | Unknown device? | What it shows | What it does *not* show |
|---|---|---|---|---|---|
| 1, 2, 8 | No | No | No | Mira's normal pattern | — |
| 3–6 | Yes: 30 failures in 3 minutes | Yes | Yes | Strong evidence of an online guessing attack, almost certainly an automated tool | That the attack worked: every attempt failed |
| 7 | No: one attempt | Yes | Yes | Suspicious, probably linked to the same night | Anything on its own; a single failure could have an innocent cause |
| 9 | No | No | Yes | A success from a device the history has never seen | Whether it was Mira. The technician asks, and Mira says she set up a new laptop that morning. Explained. |
| 10 | No | No | Yes, plus the same source as the burst | The correct password was entered from the attacker's source. **Someone other than Mira knows her password.** | That the account was entered: the second factor stopped the sign-in |

Row 10 is the most important line in the table. It matches the text from topic 1.1, which arrived
one minute later and asked for "the 6-digit code we just sent you". The adversary had the password
and needed the code. Put precisely: Mira's *password* is compromised, but her *account*, so far, is
not. Multifactor authentication held.

How did the adversary get the password? Mira admits it is the same one she uses on a gaming site.
That makes a **stolen password**, leaked from the gaming site and reused here, the likeliest
source. Thursday's burst may have been a list of common or patterned guesses that all failed. The
technician can't prove where the password came from, and doesn't need to. Either way, the fix is the same:

- Mira changes the password to a long, random, unique one from a password manager;
- MFA stays on;
- Mira doesn't read anyone the code (topic 1.1).

### How adversaries choose their guesses [coverage: 1.2.B, 1.2.B.1, 1.2.B.2]

People make passwords in predictable ways, and adversaries build their guesses around those habits.
One very common **password pattern** is:

![A password split into four labeled parts: a word, a second word, a two-digit year and a symbol at the end. Each part comes from a short list of likely choices.](../assets/unit-1/password-anatomy.svg)

1. one or two ordinary words, often capitalized at the start;
2. a two-digit number, very often a year;
3. a **special character** (a symbol such as `!`) on the end, usually to satisfy a site rule.

Other favorite ingredients are the names of family members and pets, and a
**personally significant date** such as a birthday, an anniversary or a graduation year.

**A tailored dictionary.** An adversary who has researched one target can turn those habits into a
**password dictionary**, a list of likely passwords built for that person. An **automated tool**
then submits the list one entry after another, far faster than any person could type. Suppose the
following **personal information** about Mira is public:

| Public fact | Where it showed up | Ingredients it supplies |
|---|---|---|
| Cat named Biscuit | Photos posted on social media | `Biscuit` |
| Birthday March 14 | A "happy birthday" post | `0314`, `14`, `03` |
| Class of 2027 | School club page | `2027`, `27` |
| Volunteers at Pinecross | The library's volunteer page | `Pinecross` |

A few early entries in the tailored dictionary might be `Biscuit27!`, `Biscuit0314!`,
`Pinecross27!` and `MiraBiscuit14!`. The arithmetic is what matters. Twenty likely words, a hundred
two-digit numbers and five common end symbols give 20 × 100 × 5 = 10,000 guesses. To a person
that's a lot. To an automated tool, it's a short list.

### Making a login harder to beat [coverage: 1.2.C, 1.2.C.1, 1.2.C.2, 1.2.C.3]

A strong password has three qualities.

- **Long**: every extra character multiplies the number of possible guesses.
- **Random**: not built from a recipe, so no shortcut list contains it.
- **Unique**: used for one account only, so a leak elsewhere doesn't unlock it.

Two practical ways to get there:

- A **password manager** creates a long random password for each account and remembers it for you.
  You only need to remember one strong master passphrase.
- A **passphrase** is several randomly chosen, unrelated words, which are long and still possible to
  remember. The words must be chosen randomly, for example by a generator. A song lyric or a famous
  quote is a phrase other people know and can guess.

Keep names, dates and other words or numbers with personal meaning out of passwords entirely. That
information is exactly what a tailored dictionary is made from.

Finally, wherever it's offered, turn on **multifactor authentication (MFA)**. With MFA, signing in
needs something beyond the password, such as a **one-time code** from an app or a text. MFA is a
second layer: in row 10 above, the adversary had the right password and still didn't get in.

| Candidate | Problem | Better choice |
|---|---|---|
| `Biscuit2027!` | Textbook recipe: pet name, year, symbol | A password-manager password |
| `Pa$$w0rd2026` | A common password with swaps (`$` for `s`, `0` for `o`) that every guessing list already includes | A password-manager password |
| `Pinecross-Mira-0314` | Long, but every part is public personal information | A random passphrase |
| The same strong password on six sites | Not unique: one leak exposes all six | A different password per site, kept in a password manager |
| Four random unrelated words from a generator (make your own, never one printed in a guide) | — | Good as a passphrase; add MFA |

### Common confusions [coverage: 1.2.A, 1.2.B, 1.2.C]

- **Suspicious activity vs. a compromised account.** A burst of failures shows that someone is
  trying. A success the owner didn't make shows that someone got in. Most warning signs are the
  first kind. Treat them seriously, but don't call them proof.
- **"Complex-looking" vs. strong.** Swapping `o` for `0` and adding `!` follows rules that guessing
  tools already know. Length and randomness are what make a password hard to guess.
- **A passphrase vs. a famous phrase.** A passphrase is made of *randomly chosen* words. A lyric,
  motto or quote is predictable, however long it is.
- **"MFA means my password doesn't matter."** MFA is a layer on top of the password, not a
  replacement for it. It also fails if you give the code away (topic 1.1).
- **"Unusual time" means "at night."** It means unusual *for this person*. You need the owner's
  normal pattern first.

### Check yourself [coverage: 1.2.A, 1.2.B, 1.2.C]

1. A login history shows 45 failed attempts on one account between 03:02 and 03:05 from a tablet the
   owner has never used. Which warning signs does it show, and does it prove that the account was
   compromised?
2. A student's password is `Tigers25#`. Explain which parts of the common pattern it follows and
   why that helps an adversary.
3. An adversary learns from public posts that a target's dog is named Pepper and that the target was
   married in 2019. Describe how the adversary could turn this into an attack on the target's
   login.
4. Your friend uses one 20-character random password for every account. Which of the three
   qualities of a strong password is missing, and what could go wrong?
5. An adversary has guessed a user's password, but the user has MFA turned on. What still stands in
   the adversary's way, and how could social engineering get around it?

#### Answers [coverage: 1.2.A.2, 1.2.B.1, 1.2.B.2, 1.2.C.1, 1.2.C.3]

1. All three signs, if 3 a.m. is unusual for this owner: a burst of failures, an unusual time and
   an unknown device. That is strong evidence of a guessing attack. It doesn't prove a compromise,
   because every attempt failed. Look for any *success* the owner can't explain.
2. A word (`Tigers`), a two-digit number that is probably a year (`25`) and a symbol on the end (`#`). Each
   part comes from a short list of likely choices, so a guessing tool can try every combination
   quickly.
3. Build a tailored dictionary from those ingredients (for example `Pepper2019!`, `Pepper19#`) and
   let an automated tool submit the guesses to the live login one after another.
4. Unique. If any one site leaks the password, it becomes a stolen password that works on all the
   other accounts.
5. The second factor, such as a one-time code. An adversary could try to trick the user into
   revealing the code, for example with a fake "confirm your identity" message.

### Key terms [coverage: 1.2.A.1, 1.2.A.2, 1.2.B.1, 1.2.B.2, 1.2.C.1, 1.2.C.2, 1.2.C.3]

- **online password attack**: guessing passwords against a live login, so that each guess is
  checked by the real system.
- **common password**: one of the passwords chosen by very many people; guessing lists start with
  them.
- **stolen password**: a password leaked from one place and tried in another; it works when the
  owner reused it.
- **failed login attempts**: rejected sign-ins; a burst of them in a short window is a warning sign.
- **unusual time**: a sign-in time that doesn't fit the owner's normal pattern.
- **unknown device**: a computer, phone or browser the account owner doesn't recognize.
- **password pattern**: a predictable recipe for building a password, such as word(s) + two-digit
  year + symbol.
- **special character**: a symbol such as `!` or `#`; usually tacked on at the end, where it adds
  little.
- **personally significant date**: a date that means something to the owner, such as a birthday,
  anniversary or graduation year.
- **password dictionary**: a list of likely passwords, sometimes tailored to one target from
  research about them.
- **automated tool**: software that submits guesses one after another without a person typing them.
- **personal information**: identifying details such as names, dates and pets, which make poor
  password material.
- **password manager**: software that creates and stores a long, random, unique password for each
  account.
- **passphrase**: several randomly chosen, unrelated words used as a long, memorable password.
- **long**: having many characters; length multiplies the number of possible guesses.
- **random**: not built from a recipe or personal facts, so no shortcut list contains it.
- **unique**: used for one account only.
- **multifactor authentication (MFA)**: signing in with the password plus at least one more proof
  of identity.
- **one-time code**: a short-lived code that serves as an extra proof of identity during sign-in.

## 1.3 Best Practices for Public Networks [coverage: 1.3.A, 1.3.B, 1.3.C]

This topic has three parts: how to classify the adversary, three attacks on wireless networks, and
the habits that protect you on public or shared Wi-Fi.

> **Framework note.** The topic's title is about public networks, but its first objective,
> classifying adversaries by skill and motive, has no obvious link to that title. Study it as a
> separate sub-theme.

### Classifying adversaries by skill [coverage: 1.3.A, 1.3.A.1]

The course sorts adversaries into two skill groups, and the dividing line is **who makes the
tools**.

| | **Low-skilled adversary** | **High-skilled adversary** |
|---|---|---|
| Tools | Buys or downloads ready-made malicious tools | Writes new tools, or reworks existing ones as defenses change |
| What they can attack | Only **known vulnerabilities**, the weaknesses the ready-made tools were built for | Known vulnerabilities *and* flaws nobody has documented yet |
| Typical limit | Stuck once the known weakness is fixed | Adapts when defenses change |

An **undocumented vulnerability** that a high-skilled adversary discovers and uses is called a
**zero day**. The name reflects that defenders have had zero days to fix a flaw they don't know
about.

Low-skilled does *not* mean harmless. A ready-made tool aimed at a system that hasn't fixed a
known weakness can do real damage. The skill label tells you about the adversary's *range*, not
their danger to an unprotected target.

### Classifying adversaries by motive [coverage: 1.3.A, 1.3.A.2]

The course names six motives and doesn't rank them:

- **greed**: wanting financial gain;
- **recognition**: wanting to be noticed or admired;
- **revenge**: wanting to get back at someone;
- **politics**: pursuing a political agenda;
- **beliefs**: acting on personal convictions;
- **dedication to a cause**: devotion to a cause or movement.

For this course you only need to know the six names and match them to the facts a scenario gives.
When a scenario states the motive, use that one. Don't guess at a "deeper" motive the facts don't
support.

> **Framework note.** Everyday labels such as "script kiddie" or "hacktivist" mix skill and motive
> into one word. This course asks two separate questions: *How skilled?* (two levels, decided by who
> makes the tools) and *Why?* (six motives, no ranking). Unit 2 describes low-skilled adversaries
> again under the name "script kiddies".

### Worked example: sorting four adversaries [coverage: 1.3.A.1, 1.3.A.2]

| Profile (all invented) | Skill clue | Skill | Motive clue | Motive |
|---|---|---|---|---|
| Buys a ready-made Wi-Fi attack kit online and sells the accounts it captures | Bought the tool | Low | Sells accounts for money | Greed |
| A former volunteer, angry about being dismissed, runs a downloaded tool against a known, unfixed flaw in the library's catalog | Downloaded tool, known flaw | Low | Getting back at the library | Revenge |
| Finds a flaw in catalog software that no one has documented and writes original code to use it, defacing library sites to protest a city council vote | Found an undocumented flaw, wrote own code | High (zero day) | Protest over a political decision | Politics |
| Rewrites a public tool each time the target updates its defenses, then posts videos of each break-in to gain followers | Reworks tools as defenses change | High | Wants an audience | Recognition |

Look at the method. For skill, find *who built the tool* and *whether the flaw was already known*.
For motive, find what the adversary *wants*, in the scenario's own words.

### Three wireless attacks [coverage: 1.3.B, 1.3.B.1, 1.3.B.2, 1.3.B.3]

First, some vocabulary. A **wireless access point (WAP)**, often just called an **access point
(AP)**, is the device that creates a Wi-Fi network. It regularly sends out a **beacon**, a short
announcement carrying the network's name, its **service set identifier (SSID)**. Your phone builds
its list of available networks from those beacons.

**Evil twin.** An adversary sets up a rogue WAP whose SSID matches, or closely resembles, a real
network's name. Anyone who joins it by mistake sends their traffic through the adversary's
equipment, and the adversary can capture all of it. Encryption still matters here. Traffic sent
with an **encrypted protocol** such as **HTTPS** can be captured, but its contents can't be read
without the key.

![An evil twin: a phone joins a rogue access point broadcasting the same name as the library's real one. The adversary can read unencrypted pages and lookups but sees only scrambled data for HTTPS.](../assets/unit-1/evil-twin.svg)

**Jamming.** The adversary floods the area with strong **electromagnetic (EM) signals**, radio
noise tuned to the network's frequencies. Legitimate traffic between users and the access point
can't get through. Nothing is stolen. The network simply stops working for the people entitled to
use it.

**War driving.** The adversary moves around a target, on foot or in a vehicle, listening for
beacons. A beacon reveals what kind of wireless network is deployed, and where its **wireless
signal** can be picked up *outside* the building. That shows the adversary where they could sit to
attack it later.

| | Evil twin | Jamming | War driving |
|---|---|---|---|
| What the adversary does | Imitates a real network | Drowns the network in interference | Scouts for beacons |
| Victim must connect? | Yes, by mistake | No | No |
| Main effect | Captured traffic | Nobody can use the network | Information for a later attack |
| What the victim loses | Privacy of their traffic | Use of the network | Nothing yet: it's scouting |

> **Framework note.** The course files jamming as a **denial of service (DoS)** attack. In everyday
> talk, "denial of service" often means flooding a website with requests, and jamming gets called
> "interference". In this course, any attack whose effect is to stop legitimate use is DoS.
> Jamming does it with radio noise instead of network traffic.

### Habits for public and shared networks [coverage: 1.3.C, 1.3.C.1, 1.3.C.2, 1.3.C.3]

**1. Check the network name character for character.** Before joining, compare the **network name**
(SSID) with the one the venue publishes, for example on a sign or a receipt. Every letter, hyphen,
underscore and capital must match. Be honest about the limit of this habit: an evil twin can copy
the name *exactly*, and then a name check can't tell the two apart. The check catches look-alikes,
not perfect copies.

**2. Weigh your data before using unencrypted Wi-Fi.** **Unencrypted Wi-Fi** (an open network with no
password) doesn't scramble traffic between your device and the access point. Most internet
protocols today encrypt their own traffic, so the contents of an HTTPS page stay protected. Some
data stays exposed, though. A **DNS query**, the lookup your device makes to turn a name like
`pinecross.test` into an address, can often be read on such a network. So whether to join is a
judgment about **data sensitivity**: how much it would matter if someone saw what you are doing.

> **Framework note.** The course does not prescribe one decision for unencrypted Wi-Fi. Everyday
> advice is often "never use public Wi-Fi". This course treats it as a judgment: know the factors
> (what stays exposed, how sensitive your task is) and reason from them.

**3. Understand what a VPN changes.** A **virtual private network (VPN)** encrypts all your traffic
on its way to the **VPN provider's** system. Anyone in between, including the Wi-Fi operator and
your internet **service provider**, sees only scrambled traffic heading to the VPN. But the VPN
provider sees your traffic as it leaves the tunnel. A VPN doesn't remove the observer. It *moves*
the observer, from your service provider to your VPN provider. Choosing a VPN means choosing whom to
trust.

![Two paths compared. Without a VPN, the Wi-Fi and service provider can see lookups and any unencrypted traffic. With a VPN, they see only an encrypted tunnel, and the VPN provider takes over their view.](../assets/unit-1/vpn-visibility.svg)

> **Framework note.** VPNs are often advertised as making you "invisible" or "anonymous". The
> course's statement is narrower: a VPN changes *who* can observe your traffic.

### Worked example: joining the library's guest Wi-Fi [coverage: 1.3.B.1, 1.3.C.1, 1.3.C.2, 1.3.C.3]

The sign at Pinecross Library's front desk reads: *Guest Wi-Fi: Pinecross-Guest (no password)*. A
patron's phone lists these networks:

| Network shown | Compared with `Pinecross-Guest` | Verdict |
|---|---|---|
| `Pinecross-Guest` | Exact match | Candidate (see below) |
| `Pinecross_Guest` | Underscore instead of hyphen | Not the published network |
| `PinecrossGuest` | Hyphen missing | Not the published network |
| `Pinecross-Guest-FREE` | Extra text | Not the published network |
| `Pinecorss-Guest` | Two letters swapped (`ro` became `or`) | Not the published network |

The look-alikes are probably evil twins, or at least not the library's network. The exact match is
the right one to join, but the patron can't rule out a rogue access point copying the name
perfectly. So the patron also thinks about the task:

| Task on the open guest network | What an eavesdropper could learn | How sensitive? |
|---|---|---|
| Checking the bus timetable | The timetable site's name (from the DNS query) | Low |
| Signing in to a school portal over HTTPS | The portal's name, but not the password or the pages | Medium: contents protected, but a rogue copy of the network still sees where you go |
| Filling in a medical form | Possibly which clinic or service the patron uses, even if the form contents are encrypted | High: the patron might wait for a trusted network, use a VPN, or use their phone's mobile data |

There is no single right answer for the last two rows. The skill is naming what is exposed and
weighing it against how sensitive the task is. If the patron turns on a VPN, the library's guest
network sees only encrypted traffic going to the VPN provider, and the VPN provider becomes the
party that can see where the traffic goes.

### Common confusions [coverage: 1.3.A, 1.3.B, 1.3.C]

- **Evil twin vs. jamming vs. war driving.** An evil twin *imitates* a network to capture traffic.
  Jamming *drowns* a network so that nobody can use it. War driving *scouts* for networks. Only the
  evil twin needs the victim to connect.
- **Captured vs. read.** On an evil twin, HTTPS traffic is still captured. What protects you is that
  its contents can't be read without the key.
- **"A VPN makes me invisible."** A VPN shifts who can see your traffic. It doesn't make the traffic
  disappear.
- **Low-skilled vs. low danger.** Low skill limits an adversary to known weaknesses. That is plenty
  against a system that hasn't fixed them.
- **Zero day vs. "a new attack."** A zero day is a *vulnerability* that nobody has documented. A new
  scam message using an old trick is not a zero day.
- **"The name matched exactly, so it's safe."** An exact match passes the name check, but an evil
  twin can copy a name perfectly.

### Check yourself [coverage: 1.3.A, 1.3.B, 1.3.C]

1. An adversary uses a downloaded toolkit to break into routers that haven't been updated, in order
   to sell access. Classify their skill and motive, and give the clue for each.
2. Students in a school library suddenly find that no device can stay connected to Wi-Fi, and
   nothing has been stolen. Which wireless attack fits, and how does the course classify it?
3. Someone walks slowly around an office building with a laptop that logs every Wi-Fi beacon it
   hears, noting where each signal is strongest outside the walls. Name the attack and say what the
   adversary learns.
4. While connected to a café's open Wi-Fi, a user visits only HTTPS sites. Name one kind of data a
   nearby eavesdropper could still see.
5. A user turns on a VPN at an airport. Who can no longer see the contents of the traffic, and who
   now can?

#### Answers [coverage: 1.3.A.1, 1.3.A.2, 1.3.B.2, 1.3.B.3, 1.3.C.2, 1.3.C.3]

1. Low-skilled: the toolkit was downloaded, and it targets a known weakness (routers that haven't
   been updated). Greed: they want to sell access.
2. Jamming. The course classifies it as a denial of service attack, because it stops legitimate use
   rather than stealing anything.
3. War driving. The adversary learns what wireless networks the building uses and where their
   signals can be picked up outside.
4. DNS queries, which reveal the names of the sites being looked up.
5. The airport Wi-Fi and the user's service provider can no longer see it; they see only encrypted
   traffic heading to the VPN. The VPN provider can now see the traffic.

### Key terms [coverage: 1.3.A.1, 1.3.A.2, 1.3.B.1, 1.3.B.2, 1.3.B.3, 1.3.C.1, 1.3.C.2, 1.3.C.3]

- **low-skilled adversary**: one who relies on ready-made malicious tools and so can only exploit
  known weaknesses.
- **high-skilled adversary**: one who writes or reworks tools as defenses change and can find
  undocumented flaws.
- **known vulnerability**: a weakness that has already been documented, the kind ready-made tools
  target.
- **zero day**: an undocumented vulnerability, found and used before defenders know it exists.
- **undocumented vulnerability**: a flaw that nobody has publicly recorded yet.
- **greed**: the motive of financial gain.
- **recognition**: the motive of wanting to be noticed.
- **revenge**: the motive of getting back at someone.
- **politics**: the motive of advancing a political agenda.
- **beliefs**: the motive of acting on personal convictions.
- **dedication to a cause**: the motive of devotion to a cause or movement.
- **evil twin**: a rogue access point whose name matches or resembles a real network, set up to
  capture the traffic of anyone who joins it.
- **wireless access point (WAP)**: the device that creates a Wi-Fi network and connects wireless
  devices to it.
- **access point (AP)**: a shorter name for a wireless access point.
- **service set identifier (SSID)**: the name a wireless network announces.
- **SSID**: abbreviation of service set identifier; the network's broadcast name.
- **network name**: the everyday phrase for a Wi-Fi network's SSID.
- **HTTPS**: the encrypted form of the protocol used to load web pages.
- **encrypted protocol**: a way of communicating that scrambles its contents so that only the key
  holder can read them.
- **jamming**: overwhelming a wireless network's frequencies with interference so legitimate
  traffic can't get through.
- **electromagnetic (EM) signal**: radio energy; strong EM interference is what jamming uses.
- **denial of service (DoS)**: any attack that stops legitimate users from using a system or network.
- **war driving**: scouting an area on foot or by vehicle for wireless beacons.
- **beacon**: a short, repeated announcement from an access point that carries its network name.
- **wireless signal**: the radio transmission of a Wi-Fi network, which often reaches beyond the
  building.
- **unencrypted Wi-Fi**: a wireless network that doesn't scramble traffic between devices and the
  access point.
- **DNS query**: the lookup a device makes to turn a site's name into an address; often visible on
  unencrypted Wi-Fi.
- **data sensitivity**: how much harm would follow if particular data were seen by others.
- **virtual private network (VPN)**: a service that encrypts your traffic on its way to the VPN
  provider's system.
- **VPN provider**: the operator of a VPN; it can see your traffic as it leaves the tunnel.
- **service provider**: the company that carries your internet traffic; it can't see inside a VPN
  tunnel.

## 1.4 AI-Based Cybersecurity Attacks [coverage: 1.4.A, 1.4.B]

AI hasn't given adversaries new goals. They still want your money, your login and your data. What AI
changes is cost and quality. Attacks that used to take skill, time or a good ear for language are
now cheap, fast and convincing. This topic covers six ways adversaries use AI-powered tools, and
four personal habits that blunt them.

### Six ways adversaries use AI [coverage: 1.4.A]

#### Voice impersonation and digital avatars [coverage: 1.4.A, 1.4.A.1]

AI tools can learn from recordings and photos of a real person and produce a **digital avatar**, a
synthetic voice, face, or both, that talks like them in real time. With it, an adversary can carry
out **voice impersonation** on a phone call, or full **impersonation** on a video call. The
targets are relatives, coworkers or a bank, and the goals are money or private information.

This matters more every year because organizations increasingly use **voice-based
authentication**, where the caller's voice itself is checked as proof of identity. A good enough
cloned voice can pass that check.

#### Phishing without the language mistakes [coverage: 1.4.A, 1.4.A.2]

**Phishing** is sending fraudulent messages that pose as a trusted sender in order to get the
recipient to click, open or reveal something. For years, **unnatural language** gave phishing away:
odd grammar and phrasing from writers working outside their own language. **Generative AI**, such as
a **large language model (LLM)**, removes that clue. An adversary can now produce fluent, natural
phishing in any language, in any tone, tailored to any recipient.

#### Coaxing secrets out of a model [coverage: 1.4.A, 1.4.A.3]

An LLM can hold confidential data from two sources: **user input** that people typed into it, and
the **training data** it learned from. An adversary can write a **prompt**, the instruction or
question given to the model, designed to coax that data back out. If it was ever fed in, assume it
might come out.

#### Planting false information [coverage: 1.4.A, 1.4.A.4]

LLMs learn from huge collections of web pages. An adversary who publishes **false information** on
new or modified web pages may get those pages into a model's **training set**. The model can then
repeat the falsehood, confidently and to anyone who asks.

#### Automated reconnaissance [coverage: 1.4.A, 1.4.A.5]

**Reconnaissance** is gathering information about a target before an attack. AI tools can automate
it: they comb **social media** and every **public website** for anything publicly available about a
person or an organization, and organize it into a profile in minutes. That profile feeds the
attacks in topics 1.1 and 1.2: challenge-question answers, a tailored password dictionary, and
believable details for a scam message.

#### AI-assisted coding for attackers [coverage: 1.4.A, 1.4.A.6]

An **AI-enhanced coding tool**, a coding assistant powered by AI, can help an adversary in three
ways:

1. drafting new **malware**;
2. repurposing the code of an existing, legitimate application for malicious ends;
3. hunting for a **vulnerability** (a weakness) in a very large **code base**, far faster than a
   person reading it.

Topic 1.5 shows defenders using the same capability. The tool is the same. The intent and the
human review around it differ.

| AI use | What AI adds for the adversary |
|---|---|
| Voice impersonation or digital avatar | A believable copy of someone the victim trusts |
| Generative phishing | Fluent, tailored messages with no language clues |
| Prompting secrets out of a model | Access to data people or the training data put in |
| Planting false information | A model that repeats the adversary's claims |
| Automated reconnaissance | A detailed profile of the target, fast |
| AI-enhanced coding | New malware, repurposed code and flaw-hunting at scale |

### Four habits that blunt AI-assisted attacks [coverage: 1.4.B]

#### Agree on a shared secret [coverage: 1.4.B, 1.4.B.1]

Set up a **shared secret** (a **secret word** or phrase) with close friends and family, agreed in
person and never posted or texted. In a high-stakes moment ("I'm in trouble, send money now"), ask
for it. It lets the two of you **authenticate identity**, confirming who is really there, in a way
a digital avatar can't fake, because the word isn't in any recording or post the AI learned from.

#### Turn on multifactor authentication [coverage: 1.4.B, 1.4.B.2]

If a cloned voice defeats **voice authentication**, a **second authentication factor**, delivered
through **multifactor authentication (MFA)**, still blocks the sign-in. The adversary may have Mira's
voice, but not the code on Mira's phone. Switch MFA on wherever it's offered.

#### Keep sensitive information out of prompts [coverage: 1.4.B, 1.4.B.3]

Some **chatbots** and **virtual assistants** feed what users type back into **continuous training**
of the model. Anything you put in a **prompt** could later be coaxed out by someone else (see
"Coaxing secrets out of a model" above). So never enter personal or sensitive information into
such tools: not yours, and not anyone else's.

#### Verify AI output [coverage: 1.4.B, 1.4.B.4]

Never take **AI output** at face value. Confirm anything important with a **reputable source** that
is a **non-AI-based source** and durable: an official website you typed in yourself, a printed
notice, a textbook, or a person you reach on a number you already have. Checking one chatbot against
another doesn't count, because both may have learned the same planted falsehood.

| Attack | Habit that blunts it |
|---|---|
| Voice impersonation or digital avatar of a friend or relative | Shared secret |
| Cloned voice used against voice-based authentication | MFA |
| Prompting secrets out of a model | Keep sensitive information out of prompts |
| Planted false information | Verify AI output with non-AI sources |

### Worked example: the call that sounded like Mira [coverage: 1.4.A.1, 1.4.A.5, 1.4.B.1, 1.4.B.2]

**The setup (reconnaissance).** An AI tool collects what's public about Mira: a "volunteer spotlight"
video on the library's social media page with a minute of Mira talking, birthday posts from family
that show who her grandfather is, and the library's public volunteer schedule.

**The call (voice impersonation).** On a Tuesday afternoon, while Mira is in class, her grandfather
gets a video call. The face and voice are Mira's.

> "Grandpa, I'm at the library and I knocked a laptop off the desk. They say they'll call the police
> unless I pay six hundred dollars in the next hour. Please don't tell Mom. Can you send it now?"

This blends topic 1.1's tactics with topic 1.4's tools: intimidation ("call the police"), urgency
("in the next hour"), and a digital avatar to make it believable.

**The check (shared secret).** Last year the family agreed on a secret word at dinner, and nobody has
ever typed it anywhere. Her grandfather asks, "What's our word?" The avatar stalls ("Grandpa, there's
no time!") and can't produce it. He hangs up and calls Mira's phone number from his contacts. Mira
answers from the school hallway. She is fine.

**The second attempt (voice authentication vs. MFA).** The same adversary calls the staff site's
password-reset line, which recognizes enrolled staff by voice. The cloned voice passes. But a reset
also needs a code texted to Mira's phone, and the adversary doesn't have it. MFA blocks the
reset.

**What each defense did:**

| Moment | AI-powered attack | Habit that stopped it |
|---|---|---|
| Video call to her grandfather | Digital avatar of Mira | Shared secret word |
| Call to the reset line | Cloned voice against voice-based authentication | Second factor through MFA |

### Worked example: a polished message and a confident chatbot [coverage: 1.4.A.2, 1.4.A.4, 1.4.B.4]

A patron asks a chatbot, "What's the website for renewing a Pinecross Library card?" The chatbot
answers confidently: `pinecross-card.test/renew`. That address belongs to the adversary from topic
1.1, who published dozens of pages repeating the claim. A model that learned from those pages now
repeats it as fact.

The same week, the patron receives a renewal reminder in flawless, friendly English. It carries the
library's logo and links to the same address. There isn't a single spelling mistake.

At the help desk, Mira shows the patron how to check:

1. **Ignore the polish.** Fluent writing proves nothing now, because generative AI writes fluently
   for anyone.
2. **Check against a non-AI source.** The address printed on the back of the patron's library card,
   and on the sign by the desk, is `pinecross.test`. Those are durable, reputable, non-AI sources.
3. **Conclude.** The chatbot's answer and the email agree with each other only because the adversary
   is behind both. The printed sources win.

### Worked example: what goes into a prompt [coverage: 1.4.A.3, 1.4.B.3]

Mira wants a free chatbot's help with some help-desk writing. Before pasting anything, she sorts it:

| What Mira considers pasting | Paste it? | Why |
|---|---|---|
| "Make this paragraph about our summer reading program sound friendlier." | Yes | Nothing personal or sensitive |
| The full list of patrons with overdue books, with phone numbers, "to format as a table" | No | Other people's personal information; it could enter training and be coaxed out later |
| Her staff password, asking "Is this strong?" | No | Never put a password into a prompt, for any reason |
| "A patron says they paid a fine that still shows. How do I phrase a polite reply?" (no names or details) | Yes | She removed everything identifying first |

> **Framework note.** People tend to treat a chat window as private, like a diary. The course
> warns that *some* tools reuse what you type for continuous training. You usually can't tell from
> the outside which tools do, so the safe habit is to keep sensitive information out of every
> prompt.

### Common confusions [coverage: 1.4.A, 1.4.B]

- **"Good grammar means it's legitimate."** That clue is gone. Judge the request, the pressure and
  the link, not the writing quality.
- **"I'd recognize their voice or face."** A digital avatar is built from real recordings of that
  person. Recognition is exactly what it fakes.
- **Voice impersonation vs. voice-based authentication.** Voice impersonation is the attack.
  Voice-based authentication is a target it can defeat. MFA is the backstop.
- **"Check with a second AI."** Verification needs a non-AI source. Two models can share one
  planted falsehood.
- **A shared secret vs. a password reused with family.** A shared secret is agreed in person between
  two people, never written online, and not guessable from public information.
- **"MFA is useless against AI."** It's the opposite. MFA is the habit that still works after the
  voice has been cloned.

### Check yourself [coverage: 1.4.A, 1.4.B]

1. A company's phone helpline lets customers reset accounts by voice recognition alone. Which
   AI-powered attack makes this risky, and which habit from this topic closes the gap?
2. A security trainer says, "Look for spelling mistakes; that's how you spot phishing." Explain why
   this advice is out of date.
3. A student pastes a classmate's medical note into a chatbot to "make it sound more formal." Explain
   the risk using the idea of continuous training.
4. A chatbot tells you that your school's exam schedule moved to next Monday. What should you do
   before acting on it, and what kind of source counts?
5. List two ways an adversary could use an AI-enhanced coding tool.
6. How could an adversary get an LLM to repeat a false claim about a local business?

#### Answers [coverage: 1.4.A.1, 1.4.A.2, 1.4.A.4, 1.4.A.6, 1.4.B.2, 1.4.B.3, 1.4.B.4]

1. Voice impersonation with an AI-generated voice can pass voice-based authentication. Multifactor
   authentication closes the gap: a second factor, such as a code, still blocks the reset.
2. Generative AI such as an LLM writes fluent, natural text in any language, so the unnatural-language
   clue no longer separates phishing from real messages.
3. Some chatbots feed user input into continuous training. The classmate's private medical details
   could become part of the model and be coaxed out later by someone else's prompt. Personal or
   sensitive information shouldn't go into such tools.
4. Confirm it with a reputable, non-AI source, such as the school's official site (typed in
   yourself), a printed notice, or a teacher. Another chatbot doesn't count.
5. Any two of: drafting new malware; repurposing a legitimate application's code for malicious ends;
   searching a very large code base for vulnerabilities.
6. By publishing the false claim on new or modified web pages that end up in the model's training
   set.

### Key terms [coverage: 1.4.A.1, 1.4.A.2, 1.4.A.3, 1.4.A.4, 1.4.A.5, 1.4.A.6, 1.4.B.1, 1.4.B.2, 1.4.B.3, 1.4.B.4]

- **voice impersonation**: imitating a real person's voice, now often with an AI-generated copy.
- **digital avatar**: an AI-generated likeness of a real person's voice, face or both, built from
  recordings and photos.
- **impersonation**: posing as someone else to be trusted as them.
- **voice-based authentication**: proving identity by having a system recognize your voice.
- **generative AI**: AI that produces new text, images, audio or video.
- **large language model (LLM)**: a generative AI model trained on huge amounts of text to produce
  fluent language.
- **LLM**: abbreviation of large language model.
- **phishing**: fraudulent messages that pose as a trusted sender to trick the recipient.
- **unnatural language**: awkward wording that once helped reveal phishing; generative AI removes it.
- **prompt**: the instruction or question a user gives to an AI model.
- **training data**: the material a model learned from; it can contain confidential information.
- **user input**: whatever users type into a model; some tools keep and learn from it.
- **training set**: the collection of data used to train a model; planted web pages can end up in
  it.
- **false information**: untrue claims; planted in a training set, they can be repeated by a model.
- **reconnaissance**: gathering information about a target before an attack.
- **social media**: public platforms where people post about themselves; a rich source for
  reconnaissance.
- **public website**: any site anyone can read; AI tools can comb such sites automatically.
- **AI-enhanced coding tool**: a coding assistant powered by AI, useful to both attackers and
  defenders.
- **malware**: software written to cause harm.
- **vulnerability**: a weakness that an adversary could exploit.
- **code base**: the whole body of source code for an application or system.
- **shared secret**: something only two parties know, used to confirm each other's identity.
- **secret word**: a prearranged word or phrase used as a shared secret.
- **authenticate identity**: to confirm that someone is who they claim to be.
- **multifactor authentication (MFA)**: signing in with more than one kind of proof, such as a
  password plus a code.
- **voice authentication**: another name for voice-based authentication.
- **second authentication factor**: an extra proof beyond the first (such as a code after a voice
  check or password).
- **chatbot**: an AI program that holds a text conversation.
- **virtual assistant**: an AI helper that answers questions or performs tasks by voice or text.
- **continuous training**: ongoing training of a model on new data, sometimes including what users
  type.
- **AI output**: anything an AI tool produces, such as an answer, text or code; it can be wrong.
- **reputable source**: a trustworthy, established source of information.
- **non-AI-based source**: a source that wasn't generated by AI, such as an official page, a printed
  notice or a person.

## 1.5 Leveraging AI in Cyber Defense [coverage: 1.5.A, 1.5.B]

The capabilities that help adversaries help defenders too. This topic covers two kinds of defensive
use. In the first, AI reviews a team's settings, code and detection rules. In the second, AI sorts
huge streams of events and responds faster than people can. In the first kind, a qualified human
always checks the AI's suggestions before they take effect. In the second, AI alerts go to people
who check them.

![Two defensive uses of AI. Top: AI proposals for configurations, code and detection rules pass through a named human reviewer before taking effect. Bottom: millions of events go into a trained model, which logs harmless ones and alerts staff or takes corrective action on probably malicious ones.](../assets/unit-1/ai-defense.svg)

### AI as a reviewer's assistant [coverage: 1.5.A, 1.5.A.1, 1.5.A.2, 1.5.A.3]

**Reviewing security configurations.** An AI tool can inspect a **security configuration**, such as
**access controls** (who may use what) and **firewall rules** (what traffic may pass), and propose
safer replacements. A knowledgeable **security technician** must vet each proposal before it
takes effect.

**Reviewing application code.** An AI tool can scan **application code** for a **vulnerability** and
suggest a **mitigation**, a change that removes or reduces the weakness. A knowledgeable
**programmer** must look over each suggestion before it's applied.

**Writing detection rules.** An AI tool can generate a **detection rule**, a condition that tells an
**automated detection system** what to flag. An experienced **detection engineer** must review the
rule before it goes into the system.

| AI proposes | Who must review it first |
|---|---|
| A change to access controls or firewall rules | Security technician |
| A fix for a flaw in application code | Programmer |
| A new detection rule | Detection engineer |

Why insist on review? The AI can only see what it was shown. The human reviewer knows what the
system is *for*, what else depends on it, and what the AI might have gotten wrong.

> **Framework note.** Everyday talk says "keep a human in the loop". The course is more specific:
> human review is a stated condition, and it names the reviewer for each job. Configuration advice
> goes to a security technician, code advice to a programmer, and detection rules to a detection
> engineer. On the exam, match the reviewer to the kind of suggestion.

### Worked example: three AI suggestions and their reviews [coverage: 1.5.A.1, 1.5.A.2, 1.5.A.3]

Pinecross Library's small IT team starts using an AI assistant. Its staff network is
`10.42.3.0/24` and the guest Wi-Fi is `10.42.100.0/24`. Here are three of its suggestions.

**1. A firewall rule (reviewed by the security technician).**

| | Content |
|---|---|
| Current rule | Guest Wi-Fi devices may reach any device on the staff network. |
| AI proposal | Block all traffic from the guest Wi-Fi to the staff network. |
| Technician's review | The goal is right: guests have no business reaching staff computers. But the self-service print station guests use, 10.42.3.40, sits on the staff network, and a blanket block would break public printing. |
| Applied version | Block guest Wi-Fi traffic to the staff network, except printing traffic to the print station at 10.42.3.40. |

The AI's suggestion was safer than the old rule but incomplete. The technician's knowledge of how
the library actually works made it right.

**2. A code fix (reviewed by a programmer).** The AI flags that the volunteer sign-up form saves
applicants' phone numbers in a file that every staff account can read. It suggests encrypting the
stored phone numbers. The programmer agrees that this is a vulnerability. Checking the suggestion,
they find that the volunteer coordinator's weekly call list reads that same file, so they update
the call list to match before applying the fix.

**3. A detection rule (reviewed by a detection engineer).** The AI drafts a rule: *alert whenever a
staff account signs in from a device never seen before.* The detection engineer sees the problem.
New phones and laptops are common (remember Mira's new laptop), so the rule would bury the team in
alerts. The engineer narrows it: *alert when a sign-in from a new device follows five or more failed
attempts on the same account within a day, or when the correct password is entered from a source
linked to earlier failures.*

### AI at the scale of millions of events [coverage: 1.5.B, 1.5.B.1, 1.5.B.2, 1.5.B.3, 1.5.B.4]

A **network** records a **digital event** every time something happens: a sign-in, a web request, a
file copy, a device joining Wi-Fi. Even modest networks produce millions of events a day. No team
of human analysts can examine them all closely, yet a few of them probably come from
**malicious activity**.

A **trained model**, an AI system that has learned from many labeled examples, can quickly sort new
events into probably **malicious** and probably **harmless**. Note the word *probably*: the model
gives its best judgment, not proof.

When it spots probable malice, an AI tool can be configured to do one of two things (or both):

| Response | What happens | Example |
|---|---|---|
| **Alert** | Notifies **cybersecurity personnel**, who investigate | "Possible guessing attack on account `mvale`" sent to the technician's phone |
| **Corrective action** | The tool itself takes a step matched to what it found | Temporarily blocking one source address from the sign-in page |

The payoff is speed. **Threat detection** and **response** both happen earlier, so the team can
step in before **digital infrastructure** (the networks, servers and devices an organization relies
on) or data is lost, damaged or destroyed.

### Worked example: a night of events at Pinecross [coverage: 1.5.B.1, 1.5.B.2, 1.5.B.3, 1.5.B.4]

Pinecross Library's network logs about 1.8 million events a day. The trained model flags a handful.
These five rows connect to the login history from topic 1.2.

| When | Event | Model's call | Configured response | Human check |
|---|---|---|---|---|
| Thu 02:11–02:14 | 30 failed sign-ins for `mvale` from 203.0.113.77 | Probably malicious | Corrective action: block that address from the sign-in page for 24 hours. Alert the technician. | Next morning, the technician confirms that Mira wasn't signing in. It was a real guessing attempt, and none succeeded. |
| Thu 03:00 | Nightly backup copies 12 GB from the staff server to backup storage | Probably harmless (matches every night) | None; logged only | None needed |
| Fri 07:55 | Sign-in for `mvale` from a new laptop on a home network | Uncertain | Alert only | The technician asks Mira: it's her new laptop. Closed as harmless. |
| Fri 16:51 | Correct password for `mvale` from 203.0.113.77 (the 24-hour block has expired); code never entered | Probably malicious | Corrective action: force a password reset on `mvale`. Urgent alert to the technician. | The technician calls Mira, who has just reported the scam text. She sets a new password. |
| Fri 16:52 | Text to Mira's phone asking for the code (reported by Mira) | — (not a network event) | — | Linked by the technician to the row above |

**What the AI added.** Without it, Thursday's burst would have sat unread in a log for days. With it,
the source was blocked within minutes. Friday's password use triggered a reset before the adversary
could try any other way in. The defense was faster, and the team stepped in before any data was
touched.

**What the humans added.** The model called Friday morning's new laptop "uncertain". Only a person
asking Mira could settle it. The model called Friday afternoon "probably malicious". The technician
turned that into a confirmed finding (Mira's password is known to someone else) and a decision.
Note the distinction from topic 1.2 again: the AI's flags are *evidence* of suspicious activity, and
the human check establishes what actually happened.

### Common confusions [coverage: 1.5.A, 1.5.B]

- **"The AI suggested it, so it's approved."** A suggestion is not a change. In this course, each
  kind of suggestion needs a named human reviewer before it takes effect.
- **"Any person can sign off."** The reviewer must have the right expertise: a security technician
  for configurations, a programmer for code, a detection engineer for detection rules.
- **Alert vs. corrective action.** An alert tells people. A corrective action is the tool acting
  itself. A tool can be configured to do either or both.
- **"Probably malicious" vs. a confirmed attack.** A trained model sorts by likelihood. A human
  investigation confirms what happened.
- **"AI defense replaces analysts."** AI handles the scale that people can't. People handle the
  judgment that AI can't be trusted with alone.
- **Attacker's AI vs. defender's AI.** Flaw-hunting in code (topic 1.4) and code review (this topic)
  are the same capability. What differs is who uses it and whether a qualified human checks the
  result.

### Check yourself [coverage: 1.5.A, 1.5.B]

1. An AI tool recommends removing a rule that lets every employee reach the payroll server. Who
   should review the recommendation before it's applied?
2. An AI coding assistant proposes a fix for a flaw in a school's grade-reporting app. A teacher who
   uses the app says it "looks fine." Is that enough under this course's rules? Explain.
3. Why can't a security team simply have analysts examine every event on their network?
4. An AI tool notices a laptop sending large amounts of data to an unfamiliar address at 3 a.m. and
   disconnects that laptop from the network. Is this an alert or a corrective action? What could the
   tool have been configured to do instead?
5. Explain how AI-assisted detection could prevent damage that a slower process would miss.

#### Answers [coverage: 1.5.A.1, 1.5.A.2, 1.5.B.1, 1.5.B.3, 1.5.B.4]

1. A security technician, because it's a change to access controls and firewall rules, which are
   security configuration.
2. No. A code fix must be reviewed by a knowledgeable programmer. A user's impression isn't a review
   of the code.
3. Networks produce millions of events a day, far more than humans can examine closely. A trained
   model sorts them so that people can focus on the probable threats.
4. A corrective action, because the tool itself acted. It could instead have been configured to
   alert cybersecurity personnel, or to do both.
5. It spots probable threats early and can act or alert at once, so people can step in before data
   or digital infrastructure is lost, damaged or destroyed.

### Key terms [coverage: 1.5.A.1, 1.5.A.2, 1.5.A.3, 1.5.B.1, 1.5.B.2, 1.5.B.3, 1.5.B.4]

- **security configuration**: the settings that control a system's protections, such as access
  controls and firewall rules.
- **firewall rules**: statements that decide which network traffic is allowed or blocked.
- **access controls**: settings that decide who may use which systems or data.
- **security technician**: the knowledgeable professional who must vet AI-proposed configuration
  changes.
- **application code**: the source code of a program; AI can scan it for flaws.
- **vulnerability**: a weakness that an adversary could exploit.
- **mitigation**: a change that removes or reduces a weakness.
- **programmer**: the knowledgeable professional who must review AI-suggested code fixes.
- **detection rule**: a condition that tells a detection system what to flag.
- **automated detection system**: software that watches activity and flags matches to its rules
  without a person watching.
- **detection engineer**: the experienced professional who must review AI-generated detection rules.
- **digital event**: a recorded happening on a system or network, such as a sign-in or file copy.
- **malicious activity**: actions carried out by an adversary.
- **network**: connected devices that exchange data, and that log events as they do.
- **trained model**: an AI system that has learned from examples and can sort new data.
- **malicious**: probably caused by an adversary.
- **harmless**: probably normal and benign.
- **alert**: a notification sent to people so they can investigate.
- **corrective action**: a step the tool itself takes to counter what it found.
- **cybersecurity personnel**: the people responsible for protecting an organization's systems.
- **threat detection**: finding hostile activity.
- **response**: the actions taken once a threat is found.
- **digital infrastructure**: the networks, servers, devices and services an organization depends
  on.

## Unit wrap-up: one week at Pinecross [coverage: 1.1.A, 1.2.A, 1.3.B, 1.4.B, 1.5.B]

The same adversary touched every topic in this unit. Retell the week in order, and name the idea
each moment illustrates.

| Day | What happened | Topic and idea |
|---|---|---|
| Earlier | An AI tool profiled Mira from public posts | 1.4: automated reconnaissance |
| Tuesday | A digital avatar of Mira called her grandfather; the secret word stopped it | 1.4: voice impersonation; shared secret |
| Tuesday | A cloned voice passed the reset line; MFA stopped it | 1.4: voice-based authentication; MFA |
| Thursday 02:11 | A burst of failed sign-ins on `mvale` | 1.2: signs of an online password attack |
| Thursday 02:11 | The AI blocked the source and alerted the technician | 1.5: corrective action and alert |
| Friday 07:55 | A new-device sign-in turned out to be Mira's laptop | 1.2 and 1.5: suspicious isn't compromised; human check |
| Friday 16:51 | The correct password from the attacker's address; no code | 1.2: password compromised, account not; MFA held |
| Friday 16:52 | A text pressed Mira for the code | 1.1: intimidation, urgency, elicitation |
| Any day | Look-alike guest networks around the library | 1.3: evil twin; check the name; weigh sensitivity |

If you can explain every row, and say which habit protected Mira at each step, you are ready for
this unit.
