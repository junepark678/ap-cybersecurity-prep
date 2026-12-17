---
unit: 5
title: "Unit 5 Study Guide: Securing Applications and Data"
topics: ["5.1", "5.2", "5.3", "5.4", "5.5", "5.6"]
---

This guide teaches Unit 5 from the beginning. Unit 5 is about the programs people use and the
information those programs keep: how that information gets exposed or damaged, how access to it is
limited, how encryption hides it, how careful programming keeps attackers out, and how defenders notice
when something has gone wrong.

Every example happens at **Pinecross Library**, an invented public library. Its systems librarian is
**Mira Vale** (account `mvale`), her staff laptop is `desk-01`, the library's web catalog lives at
`https://catalog.pinecross.test/`, and its internal network uses addresses in `10.42.0.0/16`. None of
these are real.

Each topic follows the same pattern: explanations tagged with the learning objective (LO) and essential
knowledge (EK) codes they teach, at least one worked example, common confusions written as contrasts, a
**Check yourself** set with **Answers and feedback**, and a key-terms list. Try every question before you
read its answer.

Blocks marked `runnable` are real commands that the repository's checker runs in an empty practice
folder; the block after each one is the output you should see. Blocks marked `text` are listings, logs or
command forms to read, not run.

## 5.1 Application and Data Vulnerabilities and Attacks [coverage: LO-5.1.A, LO-5.1.B, LO-5.1.C]

This topic is about weak spots. Some live in how data is stored or who may touch it; others live in the
code of an application. For each weak spot you should be able to say how an attacker uses it and what
happens to the data afterwards.

### How weak storage and loose rights expose data [coverage: LO-5.1.A, EK-5.1.A.1, EK-5.1.A.2, EK-5.1.A.3]

**Unencrypted storage.** A drive is just a container of bytes. If someone gets hold of the drive itself,
by stealing a laptop, pulling a disk from a discarded computer or copying a backup, the operating
system's login screen no longer stands in the way. They can attach the drive to their own machine and
open any file whose contents are stored as plain, readable data. **Encryption at rest** closes this gap:
files are stored in scrambled form, so a thief who holds the drive but not the key sees only unreadable
bytes.

**Too much authority on everyday accounts.** An **administrator** account can change system settings,
install software and, in general, open any file or run any application on the machine. A **standard
user** account can do ordinary work but cannot change how the system itself is set up. The danger comes
when regular staff are given administrator rights "to save time." Accounts get compromised: a password
is guessed, a malicious attachment is opened, a session is hijacked. Whatever the account could do, the
attacker can now do. A compromised standard account exposes that person's work; a compromised
administrator account exposes the whole machine and everything stored on it.

**Overbroad permissions.** **Access control** is the set of rules that decides who may read, change or
run each resource. When those rules are looser than they need to be, harm follows in three directions:

- **Read access too wide:** someone who has no business with a file can copy it. That is data theft.
- **Write access too wide:** someone can change or erase it. That is alteration or destruction.
- **Rights on the files an application depends on:** if anyone can edit an application's settings file
  or delete its data folder, anyone can stop the application from working.

### Applications, input and injection [coverage: LO-5.1.B, EK-5.1.B.1, EK-5.1.B.2, EK-5.1.B.3, EK-5.1.B.4]

An **application** is a program, which means it is data that a computer can execute. Some applications
run on the user's own device, such as a word processor. Others, called web applications, run on a server
and are reached across a network through a browser. Pinecross Library's catalog is a web application:
patrons type into a search page, and code on the library's server does the work.

Many fields in an application are **open-ended**: the user can type letters, digits or punctuation.
**Input validation** is the program's check that what arrived matches what the field is supposed to
hold. A quantity field should hold a number, so a careful program refuses anything else. A program that
skips this check trusts whatever it receives, and that opens the door to **injection**: the attacker
types character strings the programmer never expected, and those strings change what the program does.

**SQL** (**structured query language (SQL)**) is the language programs use to fetch and change records in
a database. A web application often builds an SQL query by gluing the user's input into a sentence of SQL.
Here is how the catalog's loan lookup might be built:

```text
Template:      SELECT title FROM loans WHERE card_id = 'VALUE'
Typed value:   20417
Query run:     SELECT title FROM loans WHERE card_id = '20417'
```

The single quotes mark where the typed value begins and ends. Now suppose a visitor types a value that
contains its own quote:

```text
Typed value:   x' OR 1=1 --
Query run:     SELECT title FROM loans WHERE card_id = 'x' OR 1=1 --'
```

The visitor's quote closes the value early. What follows is no longer treated as data; it is read as part
of the instruction. `OR 1=1` is true for every row, so the condition now matches every loan in the
table, and `--` tells the database to ignore the rest of the line, including the leftover quote. This is
**SQL injection**: input interpreted as database instructions. It can expose private records (every
patron's borrowing history) or damage integrity if the injected text edits or deletes records. The
programming defenses come in topic 5.5; how it shows up in logs comes in topic 5.6.

### Scripts in the browser: HTML, JavaScript and cross-site scripting [coverage: LO-5.1.B, EK-5.1.B.5, EK-5.1.B.6]

A web page is written in **HTML** (**hypertext markup language (HTML)**), which describes the page's
structure: headings, paragraphs, links, forms. **JavaScript** is a programming language that runs
**client-side**, inside the visitor's browser, to make pages interactive. Because it runs inside the
browser, script on a page can reach things the browser holds for that site, such as session cookies that
keep the visitor logged in and, on some sites, cryptographic keys.

**Cross-site scripting** (**XSS**) gets an attacker's script to run in someone else's browser while that
person is visiting a trusted site. The browser cannot tell that the script came from an attacker, so it
gives the script the same access as the site's own code. There are two forms in this course:

- **Reflected XSS** (**Type I**): the script travels inside a link. The victim clicks a crafted link to
  the real site, the site copies part of the link back into the page it returns, and the script runs.
  It affects whoever clicks that link.
- **Stored XSS** (**Type II**): the script is saved by the site itself, for example in a book review,
  a forum post or a guest-book entry. Every later visitor who views that content runs the script.

Example: the catalog lets patrons post short reviews. If it saves a review that contains a script tag
and shows it to every reader of that book's page without checking it, the script runs in each reader's
browser. That is stored XSS. The numbering Type I and Type II is just a label, not a ranking of danger.

### Memory limits: buffers and overflows [coverage: LO-5.1.B, EK-5.1.B.7, EK-5.1.B.8]

A **buffer** is a fixed amount of memory a program sets aside to hold input. If the program copies input
into the buffer without checking its length, extra characters do not disappear; they spill into the
memory next to the buffer.

| Memory position | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Reserved for | name | name | name | name | name | name | name | name | next value | next value | next value | next value |
| After typing 12 characters | P | I | N | E | C | R | O | S | S | L | I | B |

The buffer holds eight characters; the last four landed on top of whatever the program kept next to it.
That is a **buffer overflow**. If the overwritten memory held data the program needs, the program may
crash, which hurts availability. If an attacker shapes the overflowing bytes carefully, the program may
be tricked into running the attacker's code with the program's own rights, which can expose files to
reading, changing or deleting.

### Reaching server files: HTTP GET and directory traversal [coverage: LO-5.1.B, EK-5.1.B.9, EK-5.1.B.10]

Browsers talk to web servers using **HTTP** (**hypertext transfer protocol (HTTP)**). An **HTTP GET**
request asks the server to send back a resource, and very often that resource is a file stored in the
server's file system, such as an image.

Suppose the catalog shows book covers with requests like `GET /cover?img=atlas.png`. Behind the scenes,
the server stores covers in `/var/www/images/` and simply attaches the requested name to that folder:
`/var/www/images/atlas.png`.

**Directory traversal** abuses that habit. In a file path, `..` means "the directory one level up." If the
server attaches whatever name it is given, an attacker can request `../../../etc/passwd` instead of an
image name. Work out where it lands one step at a time:

| Step | Path component | Where the server is now |
|---|---|---|
| Start | (the image folder) | `/var/www/images/` |
| 1 | `..` | `/var/www` |
| 2 | `..` | `/var` |
| 3 | `..` | `/` (the **root directory**, the top of the file system) |
| 4 | `etc` | `/etc` |
| 5 | `passwd` | `/etc/passwd` |

![Diagram of three parent-directory steps climbing from the image folder to the top of the file system and then down to the account list file](../assets/unit-5/traversal-climb.svg)

Three `..` components climb from the image folder to the top of the file system, and the rest of the
path walks down into `/etc/passwd`, the file that lists the device's authorized usernames. The attacker
has used a request meant for pictures to read a sensitive system file. Counting matters: from a folder
three levels deep you need three `..` steps to reach the top. On a typical Linux system, extra `..` steps
past the top simply stay at the top, which is why attackers often stack more than they need.

### Rating and documenting the risk [coverage: LO-5.1.C, EK-5.1.C.1, EK-5.1.C.2, EK-5.1.C.3, EK-5.1.C.4]

When you find a weakness, describe what it threatens using the three security goals:

- **Confidentiality** is lost when information is disclosed to someone not allowed to see it.
- **Integrity** is lost when information is changed without permission.
- **Availability** is lost when legitimate users cannot reach the information, for example because it
  was destroyed or because an attacker encrypted it and kept the key.

Then rate the risk. This course uses three levels, and each one must be backed by facts about how
sensitive the data is, how likely an exploit is and how well the data is protected:

- **High risk:** very sensitive data, such as information protected by law or regulation, with an exploit
  that is very likely, for example highly sensitive design files stored with no encryption at all.
- **Moderate risk:** sensitive data whose protection is present but inadequate: encryption with a key
  that is too short, or access rules that let too many people in.
- **Low risk:** usually less sensitive data with similar gaps, such as short keys or loose access rules.

Sensitivity is only one factor. The course's own illustration of low risk is private internal memos left
on an unencrypted shared folder with no access controls, which many people would instinctively call
worse than low. Follow the facts the situation gives you, and say which facts drove the rating.

### Worked example: separating confidentiality from integrity [coverage: LO-5.1.C, EK-5.1.C.1, EK-5.1.C.2, EK-5.1.C.3, EK-5.1.B.4, EK-5.1.A.3]

A review of the Pinecross catalog turns up two incidents in the same week. Both used SQL injection
through the loan lookup page, but they did different things.

| | Incident 1 | Incident 2 |
|---|---|---|
| What happened | An attacker's query returned the full patron table: names, home addresses, birth dates. | An attacker's query set overdue fines to zero for 40 accounts. |
| Was anything changed? | No. Every record is exactly as it was. | Yes. Stored values were altered. |
| Was anything disclosed? | Yes, to someone not allowed to see it. | Not necessarily; the attacker may never have read other records. |
| Goal harmed | **Confidentiality** | **Integrity** |
| Why not the other one | Nothing was altered, so integrity holds even though secrecy failed. | Nobody needed to see private data; the harm is that the numbers are now wrong. |

The test to apply: ask "was it seen?" for confidentiality and "was it changed?" for integrity. The same
weakness can cause either harm, so name the harm from what actually happened, not from the attack name.

Documenting the finding uses the same facts:

| Finding | Data | Protection | Likelihood | Rating |
|---|---|---|---|---|
| Loan lookup accepts quotes in card field | Patron identity records (regulated personal data) | None beyond the login page | Already exploited twice | High |
| Staff share holds an old export of patrons | Same records | Encrypted, but with a short key | Requires staff network access | Moderate |
| Shelf-location list readable by all staff | Public shelving data | No access limits | Easy, but little harm | Low |

### Common confusions [coverage: LO-5.1.A, LO-5.1.B, LO-5.1.C]

- **Reflected XSS versus stored XSS.** Reflected (Type I) rides in a link and affects whoever clicks it;
  stored (Type II) is saved by the site and affects every later visitor. Ask: "Is the script saved on
  the site?" Saved means stored.
- **SQL injection versus XSS.** Both abuse unchecked input, but SQL injection changes a query run by the
  server's database, while XSS runs script in a visitor's browser. Ask where the injected text ends up.
- **Buffer overflow versus injection.** An overflow is about too much input spilling past reserved
  memory; injection is about characters that change meaning. Length is the clue for an overflow.
- **Confidentiality versus integrity.** Seen without permission is confidentiality; changed without
  permission is integrity. A theft that alters nothing is not an integrity failure.
- **Root directory versus a top-level account.** In directory traversal, the root directory is simply
  `/`, the top folder of the file system. It does not mean the attacker gained any account.
- **Encryption at rest versus permissions.** Permissions are enforced by the running operating system;
  someone holding the bare drive can bypass them. Encryption at rest still protects the bytes.

### Practice [coverage: LO-5.1.A, LO-5.1.B, LO-5.1.C]

**Check yourself**

1. A volunteer's laptop, used daily from an account with administrator rights, runs a malicious download.
   Explain why the damage is larger than if the same volunteer had used a standard user account.
2. A web form's "number of copies" field accepts any text. Name the missing safeguard and the family of
   attacks it invites.
3. A server keeps shared documents in `/srv/docs/public/`. A request asks for `../../secret.txt`. Which
   full path does the server reach if it simply attaches the name to the folder?
4. A message-board post containing a script tag runs in the browser of everyone who opens the thread.
   Which type of XSS is this, and by which number does this course also call it?
5. An attacker reads a list of members' email addresses but changes nothing. Which security goal was
   harmed, and which goal was not?
6. A program reserves 16 characters for a username, and a request sends 3,000. What two outcomes could
   follow, and which security goal does each one threaten?

**Answers and feedback**

1. Malware runs with the rights of the account that started it. On an administrator account it can
   change system settings and open nearly any file on the machine; on a standard account it is limited
   to what that one user could reach. If you said "the malware is stronger," refine it: the malware is
   the same, the account hands it more authority.
2. Input validation is missing, so the field is open to injection. A field meant for a count should
   accept a number only and refuse everything else.
3. `/srv/docs/public/` up one is `/srv/docs`, up two is `/srv`, then `secret.txt` gives
   `/srv/secret.txt`. Count each `..` as exactly one level; a common slip is to climb one level too many.
4. Stored XSS, also called Type II, because the site saved the script and serves it to later visitors.
   If you chose reflected, check whether a link was needed: here it was not.
5. Confidentiality was harmed. Integrity was not, because nothing was altered. Availability was not
   harmed either: the members can still use the list.
6. The program may crash, which threatens availability, or the extra input may overwrite nearby memory
   in a way that runs the attacker's code, which can expose files to reading (confidentiality) or to
   changes and deletion (integrity and availability).

### Key terms [coverage: LO-5.1.A, LO-5.1.B, LO-5.1.C]

- **encryption at rest**: storing data in encrypted form so a person holding the storage device but not
  the key cannot read it.
- **administrator**: an account that may change system settings and can generally open any file or run
  any application on the system.
- **standard user**: an account for everyday work that cannot change system-wide settings.
- **access control**: the rules and mechanisms that decide who may read, change or run a resource.
- **application**: a program; data a computer executes, running either locally or on a server reached
  over a network.
- **input validation**: checking that a value fits what its field expects before the program uses it.
- **injection**: inserting unexpected characters into input so that the program treats them as
  instructions and behaves differently.
- **SQL** / **structured query language (SQL)**: the language used to read and change records in a
  database.
- **SQL injection**: injection in which input is interpreted as SQL instructions, exposing or altering
  database records.
- **HTML** / **hypertext markup language (HTML)**: the language that describes a web page's structure.
- **JavaScript**: a programming language that runs in the browser to make pages interactive.
- **XSS**: cross-site scripting; getting an attacker's script to run in a visitor's browser on a trusted
  site.
- **reflected XSS** / **Type I**: XSS delivered in a link that the victim clicks; the site echoes the
  script back immediately.
- **stored XSS** / **Type II**: XSS saved by the site, such as in a post or review, that runs for later
  visitors.
- **buffer**: a fixed-size block of memory reserved for input.
- **buffer overflow**: input longer than its buffer that overwrites neighboring memory, possibly crashing
  the program or running attacker code.
- **HTTP** / **hypertext transfer protocol (HTTP)**: the protocol browsers and web servers use to
  exchange requests and responses.
- **HTTP GET**: a request asking a web server to send back a resource, often a stored file.
- **directory traversal**: altering a request path, usually with `..` steps, so the server reaches files
  outside the folder it meant to serve.
- **`/var/www/images/`**: in this unit's example, the server folder that holds a site's images; the
  starting point of the traversal.
- **`../../../etc/passwd`**: a traversal path that climbs three levels and then reaches the file listing
  a device's authorized usernames.
- **root directory**: the top folder of the file system, written `/`.
- **confidentiality**: keeping information from being disclosed to anyone not allowed to see it.
- **integrity**: keeping information from being changed without permission.
- **availability**: keeping information and systems usable by the people entitled to them.
- **high risk**: very sensitive (often regulated) data with a very likely exploit.
- **moderate risk**: sensitive data whose encryption or access rules are present but too weak.
- **low risk**: usually less sensitive data with short keys or loose access rules.

## 5.2 Protecting Applications and Data: Managerial Controls and Access Controls [coverage: LO-5.2.A, LO-5.2.B, LO-5.2.C, LO-5.2.D]

Topic 5.1 showed what goes wrong. This topic covers the decisions that prevent it: deciding how much
protection each kind of data deserves, writing policies, choosing an access control model and setting
file permissions on a Linux system.

### Data states and the safeguards each needs [coverage: LO-5.2.A, EK-5.2.A.2]

Data is always in one of three states, and each state is exposed in a different way:

| State | What it means | Main exposure | Typical safeguard |
|---|---|---|---|
| **Data at rest** | Stored on a disk, drive, card or backup | The storage device is stolen or damaged | Protect the media physically; encrypt it so stolen media stays unreadable |
| **Data in transit** | Moving across a cable, a wireless link or the internet | Someone taps or captures the traffic | Protect the physical channel where you can; encrypt so captured content is unreadable |
| **Data in use** | Open in readable form while a person or program works with it | The wrong person views or edits it while it is readable | Permissions that limit who can view or change it |

At Pinecross, the patron database file on the server is at rest, a patron record travelling from the
server to a clerk's screen is in transit, and the record open on that screen is in use. One record passes
through all three states in a few seconds, so it needs all three kinds of safeguard.

### Sensitivity, labels and the law [coverage: LO-5.2.A, EK-5.2.A.1, EK-5.2.A.3, EK-5.2.A.4, EK-5.2.A.5]

Organizations do not protect every file equally; that would be too costly. **Data classification** sorts
information into sensitivity tiers so the strongest safeguards go to the most sensitive tier. **Data
labeling** then marks each record or file with its tier and the handling rules that go with it, so staff
can see at a glance what precautions apply.

Some tiers are not a matter of choice. **Compliance** means following the laws and regulations that
govern how an organization collects and handles information. Three regulated categories matter here:

| Category | What it covers | Examples | Governing law or standard |
|---|---|---|---|
| **PII** (**personally identifiable information (PII)**) | Data that can identify a specific person | Name, signature, address, phone or email, fingerprints or other biometrics, Social Security number, date of birth | **Privacy Act of 1974**; for children under 13, the **Children’s Online Privacy Protection Act of 1998** adds protection |
| **PHI** (**protected health information (PHI)**) | Data about a person's health, care or payment for care | Test results, clinical notes, medical bills | **Health Insurance Portability and Accountability Act of 1996** |
| **PCI** (**payment card information (PCI)**) | What is collected to take a card payment | Cardholder name, card number, expiry date, billing address, the security code (CVV) | **PCI DSS** (**Payment Card Industry Data Security Standard (PCI DSS)**) |

Pinecross holds PII (patron names, addresses and birth dates), some of it about children under 13, and
takes card payments for fines, so it handles PCI as well. Its label for patron records might read
"Confidential: patron PII. Encrypt at rest; staff access by role only; never email."

### Policies for cryptography and web applications [coverage: LO-5.2.B, EK-5.2.B.1, EK-5.2.B.2]

Policies are managerial controls: written rules that tell people what must be done. Two kinds belong to
this unit.

A **cryptography policy** settles which algorithms are approved for which purposes (for example, which
cipher protects stored files), the smallest and largest key sizes allowed, and **key management**: how
keys are created, where and how they are stored, and who may use them.

A **web application security policy** settles when a web application must be tested for security
weaknesses (before launch, after major changes, on a schedule), how the testing is done, including any
required tools or frameworks, and how quickly flaws must be fixed at each risk level, such as "high-risk
flaws within 7 days, moderate within 30."

### Subjects, objects and four access control models [coverage: LO-5.2.C, EK-5.2.C.1, EK-5.2.C.2, EK-5.2.C.3, EK-5.2.C.4]

Every access decision has three parts. A **subject** (a user or a program acting for one) asks to
perform an **operation** (read, write, delete, run) on an **object** (a file, a record, a printer). The
access control mechanism answers allow or deny. The four models below differ in how that answer is
reached. They are four separate models; always use each one's full name.

- **Role-based access control** (**RBAC**): access comes from the subject's assigned **role**. The model
  lists, for each role, what kinds of access it gets to each object. People gain or lose access by
  gaining or losing roles.
- **Rule-based access control** (**RuBAC**): a set of rules is checked on every attempt and allows or
  denies the access. It usually sits on top of another model, so a subject who is otherwise authorized
  can still be refused, for example by a rule that blocks logins outside working hours.
- **Discretionary access control** (**DAC**): the owner of an object decides who else may use it and how.
  An **administrator**, also called a **super user**, can override the settings other subjects choose.
- **Mandatory access control** (**MAC**): described in the next section.

### Mandatory access control and Bell-LaPadula [coverage: LO-5.2.C, EK-5.2.C.5, EK-5.2.C.6]

Under **mandatory access control**, every subject and object is given a level by an administrator
outside the users' control; the users cannot change levels or share access. Each decision depends only
on how the **subject level** compares with the **object level**: above, equal or below.

The letters MAC are used for two unrelated ideas in this course. In Unit 5 they mean mandatory access
control, an access model. In Unit 3 the same letters name a media access control address, the hardware
address of a network interface. Write the full name to make clear which you mean.

**Bell-LaPadula** is a mandatory access control model built to protect confidentiality, popular with
governments and militaries. It has two properties:

- The **simple security property**: a subject may not read an object above its own level. (No reading
  up.)
- The **star property**, also written the **\* (Star) Security Property**: a subject may not write to an
  object below its own level. (No writing down.) This stops someone with high clearance from copying
  secrets into a place lower-cleared people can read.

Together they give the memory aid **WURD**: **write up, read down**.

![Diagram of Bell-LaPadula read and write decisions for a subject cleared at the middle of three levels](../assets/unit-5/bell-lapadula.svg)

| Subject cleared Internal, object at... | Read | Write |
|---|---|---|
| Restricted (above) | Denied by the simple security property | Allowed (write up) |
| Internal (equal) | Allowed | Allowed |
| Public (below) | Allowed (read down) | Denied by the star property |

### Least privilege [coverage: LO-5.2.C, EK-5.2.C.7]

**Least privilege** means giving each subject only the access its work needs and nothing more. It is a
principle, not a fifth model: you apply it inside whichever model you use, by keeping roles narrow,
rules tight, owner grants small and levels no higher than necessary. It limits the damage described in
topic 5.1, because a compromised account can only do what that account was allowed to do.

### Worked example: a role-based rule versus a right granted by a file's owner [coverage: LO-5.2.C, EK-5.2.C.1, EK-5.2.C.2, EK-5.2.C.3, EK-5.2.C.4, EK-5.2.C.7]

Pinecross uses role-based access control for its patron database and lets staff manage their own working
files. Here is part of the role table, set by the library's systems team:

| Role | Patron records | Fines ledger | Payroll folder |
|---|---|---|---|
| Circulation clerk | read, update | read | none |
| Branch manager | read | read, update | read |
| Volunteer | none | none | none |

**Situation A (role-based).** A new clerk is assigned the circulation clerk role on her first day. She
can update a patron's address immediately. Nobody who owns the patron database gave her personally
that right; it came with the role. Six months later she moves to the volunteer program, the systems team
swaps her role, and her access to patron records disappears with it.

**Situation B (discretionary).** Mira Vale creates a planning file for a summer reading event in her own
folder. As its owner, she decides to let the volunteer coordinator read it, and grants that one person
read access. No role table was involved; the right exists because the owner chose to give it. If the
library's administrator later finds the file holds patron details, the administrator can override
Mira's setting and remove the grant.

**Situation C (rule-based on top).** The library adds a rule: patron records cannot be opened between
22:00 and 06:00. A clerk working late at 22:30 is refused even though her role allows the access. The
rule sits on top of the role model and can only narrow what the role allows.

| Question | Role-based rule (A) | Owner-granted right (B) |
|---|---|---|
| Who decides? | The organization, through the role table | The file's owner |
| What is the access attached to? | The job role | The individual the owner picked |
| What removes it? | Changing the person's role | The owner, or an administrator overriding |
| Main risk | Roles that are too broad | Owners who share too freely |

Least privilege applies to both: the clerk role should not include the payroll folder, and Mira should
grant read rather than write when reading is all the coordinator needs.

### Reading Linux permissions [coverage: LO-5.2.D, EK-5.2.D.1, EK-5.2.D.2, EK-5.2.D.3, EK-5.2.D.4]

**Authorization** is deciding what an identified subject may do with a protected resource. On Linux,
the most visible form of authorization is the permission set on each file.

Each permission set shows three letters, always in the order **rwx**, with a dash wherever a permission
is missing:

- **r** (read): view the file's contents.
- **w** (write): change the file's contents.
- **x** (execute): run the file as a program.

Three of these triplets sit side by side with no spaces, for the file's **owner**, then its **group**,
then **others** (everyone else). In a long listing, one extra character comes first to show the kind of
entry; a dash means an ordinary file.

![Diagram splitting the permission string dash r w x r dash x dash dash dash into owner, group and others with numeric values 7, 5 and 0](../assets/unit-5/permission-string.svg)

A long listing from Mira's laptop (from `ls -l`):

```text
-rw-r-----+ 1 mvale circ 18432 Mar  9 08:15 patrons.csv
-rwxr-x---  1 mvale circ  4096 Mar  9 08:20 nightly-export.sh
-rw-rw-r--  1 mvale circ  2210 Mar  9 08:31 shelf-list.txt
```

| File | Owner (mvale) | Group (circ) | Others | Meaning |
|---|---|---|---|---|
| `patrons.csv` | `rw-` | `r--` | `---` | Owner reads and edits; group reads; nobody else gets in. The `+` says more rules exist. |
| the nightly-export.sh script | `rwx` | `r-x` | `---` | Owner can edit and run the script; group can read and run it; others get nothing. |
| `shelf-list.txt` | `rw-` | `rw-` | `r--` | Owner and group can read and edit; everyone else can read. |

The trailing **+** on `patrons.csv` means the file carries extra permissions beyond the three standard
triplets. Those live in the file's **ACL** (access control list), which you can inspect with
`getfacl patrons.csv`:

```text
# file: patrons.csv
# owner: mvale
# group: circ
user::rw-
group::r--
group:audit:r--
mask::r--
other::---
```

The line `group:audit:r--` is the extra permission the `+` warned about: a second group, audit, may also
read the file. For this unit, the skill is noticing the `+` and knowing the ACL is where to look; the
mask line and the commands that edit ACLs are beyond it.

### Changing permissions with chmod [coverage: LO-5.2.D, EK-5.2.D.5, EK-5.2.D.6, EK-5.2.D.7]

**chmod** changes a file's standard permissions. It accepts two notations.

**Numeric method.** Three digits stand for owner, group and others, in that order. Each digit adds up
read = 4, write = 2 and execute = 1; a 0 grants nothing.

| Command | Owner | Group | Others | String |
|---|---|---|---|---|
| `chmod 750 test` | 4+2+1 = 7: `rwx` | 4+1 = 5: `r-x` | 0: `---` | `rwxr-x---` |
| `chmod 543 test` | 4+1 = 5: `r-x` | 4 = 4: `r--` | 2+1 = 3: `-wx` | `r-xr---wx` |
| `chmod 640 test` | 4+2 = 6: `rw-` | 4 = 4: `r--` | 0: `---` | `rw-r-----` |
| `chmod 777 test` | 7: `rwx` | 7: `rwx` | 7: `rwx` | `rwxrwxrwx` |

To go the other way, from a string to digits, add the values of the letters present in each triplet.
`rw-r--r--` is 6, 4, 4, so `chmod 644`.

`777` gives everyone every right. Tie it to topic 5.1: it is the textbook case of overbroad permissions.

Try the numeric method on a practice file. `touch` makes an empty file and `stat -c %A` prints its
permission string (`stat -c %a` prints the digits):

```runnable
touch circ-notes.txt
chmod 750 circ-notes.txt
stat -c %A circ-notes.txt
chmod 543 circ-notes.txt
stat -c %A circ-notes.txt
chmod 640 circ-notes.txt
stat -c %A circ-notes.txt
stat -c %a circ-notes.txt
```

```expected-output
-rwxr-x---
-r-xr---wx
-rw-r-----
640
```

**Symbolic mode.** Instead of rewriting all three digits, name who changes and how. The pattern is
`chmod <who><+ or -><permissions> filename`:

- who: **u** (owner), **g** (group), **o** (others), **a** (all three)
- **+** adds the listed permissions; **-** removes them
- permissions: **r = read**, **w = write**, **x = execute**

So `chmod ug+rx testfile` adds read and execute for owner and group and leaves others alone. Symbolic
changes only touch what you name; everything else stays as it was.

```runnable
touch shelf-report.txt
chmod 640 shelf-report.txt
chmod ug+rx shelf-report.txt
stat -c %A shelf-report.txt
chmod a+r shelf-report.txt
stat -c %A shelf-report.txt
chmod g-x shelf-report.txt
stat -c %A shelf-report.txt
stat -c %a shelf-report.txt
```

```expected-output
-rwxr-x---
-rwxr-xr--
-rwxr--r--
744
```

Trace it: `640` is `rw-r-----`; `ug+rx` adds r (already there) and x to owner and group, giving
`rwxr-x---`; `a+r` gives others read, `rwxr-xr--`; `g-x` removes execute from group, `rwxr--r--`, which is
7, 4, 4.

This course defines these permissions for files. Folders use the same letters with different meanings,
and that is outside this unit.

### Common confusions [coverage: LO-5.2.A, LO-5.2.B, LO-5.2.C, LO-5.2.D]

- **Role-based versus rule-based access control.** Both are sometimes shortened to similar letters.
  Role-based asks "what job do you hold?"; rule-based asks "does this attempt pass the rules right now?"
  Rule-based usually narrows another model; it does not replace it.
- **Discretionary versus mandatory access control.** In discretionary access control the owner decides;
  in mandatory access control an outside administrator assigns levels and owners cannot share.
- **Mandatory access control versus a media access control address.** Same letters, unrelated ideas:
  one is an access model (Unit 5), the other a hardware address (Unit 3).
- **Read down versus write down.** Bell-LaPadula allows reading down and forbids writing down. Students
  often flip one of them. Remember WURD: write up, read down, and nothing else across levels.
- **Least privilege versus an access model.** Least privilege is a principle applied within any model,
  not a model of its own.
- **Others versus "all".** In a permission string, others means everyone who is neither the owner nor in
  the group. In symbolic mode, **a** (all) means owner, group and others together.
- **Data in use versus data at rest.** Encrypting a stored file protects it at rest; once someone opens
  it, it is readable and only permissions limit who can see or change it.

### Practice [coverage: LO-5.2.A, LO-5.2.B, LO-5.2.C, LO-5.2.D]

**Check yourself**

1. A school stores students' allergy notes and immunization dates. Which regulated category is this, and
   which law from this unit is tied to it?
2. Under Bell-LaPadula, a subject cleared at the middle of three levels wants to write a summary into a
   lower-level object. Is it allowed? Name the property that decides.
3. A hospital's records system gives every nurse the same access because they are nurses; a researcher
   shares her spreadsheet with one colleague because it is hers to share. Name the model behind each.
4. Write the permission string produced by `chmod 754 report`, then the numeric form of `rw-------`.
5. A file shows `-rw-r-----`. Write one symbolic command that lets the group also edit it.
6. A long listing shows `-rw-r--r--+`. What does the plus tell you, and which command shows the details?
7. A rule blocks database logins from outside the building even for staff whose roles allow access.
   Which model is this, and why does it not replace the role table?

**Answers and feedback**

1. Health information, so PHI, tied to the Health Insurance Portability and Accountability Act of 1996.
   Names alone would be PII, but the health content is what places it in PHI.
2. No. The star property forbids writing to an object below the subject's level, so the summary could
   not leak higher-level material downward. If you said yes because "reading down is fine," note that
   the rule for writing is the opposite of the rule for reading.
3. The nurses' access is role-based access control; the researcher's sharing is discretionary access
   control. The deciding question is who grants: the organization through a role, or the owner.
4. 7 is `rwx`, 5 is `r-x`, 4 is `r--`, so `rwxr-xr--`. `rw-------` is 6, 0, 0, so `600`.
5. `chmod g+w filename`. Adding only write for the group leaves every other permission as it was, giving
   `-rw-rw----`.
6. The file has extra permissions stored in its ACL beyond the three standard triplets; `getfacl` with
   the file name shows them.
7. Rule-based access control. It checks a condition on each attempt and can only refuse access the
   underlying role-based model would otherwise allow; the role table still decides who can access at
   all.

### Key terms [coverage: LO-5.2.A, LO-5.2.B, LO-5.2.C, LO-5.2.D]

- **compliance**: following the laws and regulations that govern how information is handled.
- **data at rest**: data stored on a device or medium.
- **data in transit**: data moving across a network or other channel.
- **data in use**: data open in readable form while a person or program works with it.
- **data classification**: sorting information into sensitivity tiers so stronger safeguards go to the
  more sensitive tiers.
- **PII** / **personally identifiable information (PII)**: data that can identify a particular person.
- **PHI** / **protected health information (PHI)**: data about a person's health, care or payment for
  care.
- **payment card information (PCI)**: the data collected to process a card payment.
- **PCI DSS** / **Payment Card Industry Data Security Standard (PCI DSS)**: the industry standard for
  protecting payment card information.
- **Privacy Act of 1974**: the main United States law associated with PII; it governs the records that
  federal agencies keep about individuals.
- **Children’s Online Privacy Protection Act of 1998**: a law adding protection for the data of children
  under 13.
- **Health Insurance Portability and Accountability Act of 1996**: the law covering PHI.
- **data labeling**: marking information with its classification and the handling rules that apply.
- **cryptography policy**: a policy naming approved algorithms for each use, allowed key sizes and key
  handling.
- **key management**: the rules for creating, storing and using cryptographic keys.
- **web application security policy**: a policy setting when and how web applications are tested and how
  fast flaws must be fixed by risk level.
- **subject**: the user or process requesting access.
- **object**: the resource being accessed.
- **operation**: the action requested, such as read or write.
- **RBAC** / **role-based access control**: access determined by the subject's assigned role.
- **role**: a named job function that carries a defined set of access rights.
- **RuBAC** / **rule-based access control**: access checked against a set of rules on each attempt,
  usually layered on another model.
- **DAC** / **discretionary access control**: the object's owner decides who gets access.
- **administrator**: in access control, a privileged account that can override access settings chosen by
  other subjects.
- **super user**: another name for an administrator account with override power.
- **MAC** / **mandatory access control**: access decided by comparing administrator-assigned levels of
  subject and object (not a hardware address).
- **subject level**: the clearance level assigned to a subject.
- **object level**: the classification level assigned to an object.
- **Bell-LaPadula**: a confidentiality-focused mandatory access control model with the simple security
  and star properties.
- **simple security property**: no reading objects above your level.
- **star property** / **\* (Star) Security Property**: no writing to objects below your level.
- **WURD** / **write up, read down**: the memory aid for what Bell-LaPadula allows.
- **least privilege**: give each subject only the access its work requires.
- **authorization**: deciding what an entity may do with a protected resource.
- **rwx**: the fixed order of the read, write and execute letters in a permission triplet.
- **owner**: the account a file belongs to; the first triplet.
- **group**: the set of accounts sharing the file's group; the second triplet.
- **others**: every account that is neither the owner nor in the group; the third triplet.
- **ACL**: access control list; extra per-file permissions beyond the standard triplets, flagged by a
  trailing `+`.
- **chmod**: the command that changes standard file permissions.
- **numeric method**: writing permissions as three digits built from read 4, write 2 and execute 1.
- **symbolic mode**: writing permission changes as who (u, g, o, a), plus or minus, and which letters.
- **r = read**: permission to view a file's contents.
- **w = write**: permission to change a file's contents.
- **x = execute**: permission to run a file as a program.

## 5.3 Protecting Stored Data with Cryptography [coverage: LO-5.3.A, LO-5.3.B]

Permissions only work while the operating system is in charge. Encryption keeps working even when it is
not: on a stolen drive, a lost USB stick or a copied backup. This topic explains the ideas and then has
you encrypt and recover a file.

### Plaintext, ciphertext, keys and algorithms [coverage: LO-5.3.A, EK-5.3.A.1, EK-5.3.A.2]

Cryptography exists to hide information from people who should not have it. The readable original is
**plaintext**. **Encryption** is the hiding step: it turns plaintext into **ciphertext**, which looks
like meaningless data. **Decryption** is the reverse step that recovers the plaintext from the
ciphertext.

An **encryption algorithm** (a cipher) is the published recipe for both steps. The secret ingredient is
the **key**: a value that the algorithm combines with the plaintext. The same algorithm with a different
key gives completely different ciphertext, and decryption only works with the appropriate key. Good
security therefore does not rely on hiding the algorithm; it relies on protecting the key.

### Keyspace [coverage: LO-5.3.A, EK-5.3.A.3]

The **keyspace** is the number of possible keys an algorithm has at a chosen key length. An attacker who
does not know the key can try keys one after another; the bigger the keyspace, the longer that search
takes on average.

| Key length | Possible keys |
|---|---|
| 4 bits | 16 |
| 8 bits | 256 |
| 16 bits | 65,536 |
| 128 bits | about 3.4 × 10^38 |

Each extra bit doubles the keyspace. Topic 5.4 turns this into numbers of guesses.

### Symmetric and asymmetric systems [coverage: LO-5.3.A, EK-5.3.A.4]

In **symmetric encryption**, one shared key does both jobs: the same key that locks the data unlocks it.
Everyone who should read the data needs a copy of that key, and the key must be passed to them safely.

In **asymmetric encryption**, keys come in a related pair: what one key of the pair encrypts, the other
decrypts. Topic 5.4 covers how the pair is used.

### Block ciphers and stream ciphers [coverage: LO-5.3.A, EK-5.3.A.5]

A **block cipher** cuts data into fixed-size chunks and turns each chunk into an output block of the same
size. A **stream cipher** works through data element by element, such as bit by bit, as it arrives. A
useful picture: a block cipher is a machine that stamps whole pages; a stream cipher is one that inks a
ribbon as it rolls past.

### AES: the standard symmetric cipher [coverage: LO-5.3.B, EK-5.3.B.1, EK-5.3.B.2]

**AES** (**Advanced Encryption Standard (AES)**) is the most widely used symmetric algorithm for binary
data. It protects Wi-Fi traffic and secure browser sessions, encrypts files and whole disks, and is built
into many processors so it runs quickly.

AES is a block cipher, and its **block size** is always 128 bits (16 bytes), no matter which **key
length** is chosen. Key length is a separate setting: AES offers 128-bit, 192-bit and 256-bit keys.
Longer keys raise security and can take somewhat more time to encrypt and decrypt.

You can see the fixed block size directly. The commands below make a 16-byte practice file, encrypt it
once with a 128-bit key and once with a 256-bit key, and print the sizes. (The long hexadecimal values
after `-K` and `-iv` are raw practice keys, used here so the output comes out the same every time.)

```runnable
touch seed.dat
openssl enc -e -aes-128-cbc -K 00112233445566778899aabbccddeeff -iv 0102030405060708090a0b0c0d0e0f10 -in seed.dat -out sample.bin
openssl enc -e -aes-128-cbc -K 00112233445566778899aabbccddeeff -iv 0102030405060708090a0b0c0d0e0f10 -in sample.bin -out sample-128.bin
openssl enc -e -aes-256-cbc -K 00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff -iv 0102030405060708090a0b0c0d0e0f10 -in sample.bin -out sample-256.bin
stat -c %s sample.bin sample-128.bin sample-256.bin
openssl enc -e -aes-128-cbc -K 00112233445566778899aabbccddeeff -iv 0102030405060708090a0b0c0d0e0f10 -a -in sample.bin
```

```expected-output
16
32
32
WiFmQx0Q7cOnMOoXROt+aGqRNterHBELTjS45goS7GM=
```

Read the sizes: the 16-byte input became 32 bytes under both key lengths. The output is always a whole
number of 16-byte blocks (this tool adds one block of padding when the input already fills its blocks),
and the key length did not change the block size at all. The last line prints the 128-bit result in a
text-safe form (`-a`): the ciphertext is unreadable without the key.

### Encrypting and decrypting a file with OpenSSL [coverage: LO-5.3.B, EK-5.3.B.3, EK-5.3.B.4]

Symmetric file encryption is available in several kinds of tool: the command-line program **OpenSSL**,
open-source applications such as **AES Crypt**, and web-based tools. This unit uses OpenSSL.

The course's commands derive the AES key from a password, so the person only has to remember the
password. They look like this:

```text
openssl enc -aes-128-cbc -e -in test -k password -out test-locked
openssl enc -aes-128-cbc -d -in test-locked -k password -out test
```

Read them part by part:

| Part | Meaning |
|---|---|
| `enc` | symmetric encryption mode of OpenSSL |
| `-aes-128-cbc` | the cipher: **AES-128-CBC**, AES with a 128-bit key (the `cbc` suffix names a chaining mode, which this unit does not explain) |
| `-e` / `-d` | encrypt / decrypt |
| `-in` / `-out` | input file / output file |
| `-k password` | the password the key is derived from; decryption must use the same one |

Newer versions of OpenSSL warn that the `-k` style uses an outdated way of turning a password into a
key. The same job, with the password given as `-pass pass:...` and a stronger derivation chosen with
`-pbkdf2`, looks like the runnable example below. Everything you need to read the course's form carries
over: same `enc`, same cipher name, same `-e`, `-d`, `-in` and `-out`.

**Worked example: board minutes on a USB stick.** Mira must carry the library board's draft minutes to a
meeting on a USB stick. If the stick is lost, the file is data at rest in a stranger's hands, so she
encrypts it first. The first two lines below only create a small practice file with fixed contents; the
real work is lines three and four.

```runnable
touch seed.dat
openssl enc -e -aes-128-cbc -K 00112233445566778899aabbccddeeff -iv 0102030405060708090a0b0c0d0e0f10 -in seed.dat -out minutes.bin
openssl enc -e -aes-128-cbc -pbkdf2 -pass pass:Tulip-Lantern-73 -in minutes.bin -out minutes-locked.bin
openssl enc -d -aes-128-cbc -pbkdf2 -pass pass:Tulip-Lantern-73 -in minutes-locked.bin -out minutes-restored.bin
stat -c %s minutes.bin minutes-locked.bin minutes-restored.bin
sha256sum minutes.bin minutes-restored.bin
```

```expected-output
16
48
16
75275e153caab806c6e6cd5c7a794deb64a29526f776baa98de494fcc8247b2b  minutes.bin
75275e153caab806c6e6cd5c7a794deb64a29526f776baa98de494fcc8247b2b  minutes-restored.bin
```

What the output shows:

- The locked file is 48 bytes: two 16-byte blocks of ciphertext plus a 16-byte header in which OpenSSL
  records the random value it mixed into the password before deriving the key.
- The restored file is 16 bytes again, and its fingerprint (a SHA-256 digest, explained in topic 5.6)
  matches the original exactly, so decryption recovered every byte.
- Decryption worked only because the same password and cipher were used. With a wrong password OpenSSL
  reports an error or produces garbage; it never quietly recovers the plaintext.

### Common confusions [coverage: LO-5.3.A, LO-5.3.B]

- **Block size versus key length.** Block size is how much data AES processes at once (always 128 bits);
  key length is how big the secret is (128, 192 or 256 bits). Changing one does not change the other.
- **Password versus key.** In the OpenSSL examples you type a password, and the tool derives the actual
  AES key from it. A weak password therefore undermines a strong cipher.
- **Encryption versus encoding.** The `-a` output above looks like letters and digits, but that text form
  is only a way to print bytes. Anyone can turn it back into bytes; only the key turns those bytes back
  into plaintext.
- **Symmetric versus asymmetric.** Symmetric uses one shared key; asymmetric uses a matched pair. AES is
  symmetric.
- **Block cipher versus stream cipher.** Fixed-size chunks versus element-by-element processing. AES is a
  block cipher.

### Practice [coverage: LO-5.3.A, LO-5.3.B]

**Check yourself**

1. A file is encrypted with AES using a 256-bit key. What is the block size?
2. In `openssl enc -aes-128-cbc -d -in draft-locked -k Maple9 -out draft`, which file is the ciphertext,
   which file will hold the plaintext and what does `-d` request?
3. A team uses one secret value both to lock and to unlock its shared archive. Is this symmetric or
   asymmetric encryption?
4. How many possible keys does a 10-bit key have?
5. Why does an attacker who knows a file was encrypted with AES still not have the contents?

**Answers and feedback**

1. 128 bits (16 bytes). AES's block size never changes with the key length. If you answered 256 bits you
   mixed up block size and key length.
2. `draft-locked` is the ciphertext (the input), `draft` will hold the recovered plaintext (the output),
   and `-d` requests decryption. The same password used to encrypt must be supplied.
3. Symmetric: one shared key does both jobs.
4. 2 to the 10th power, which is 1,024. Each bit doubles the count.
5. The algorithm is public; the security comes from the key. Without the key, the attacker would have to
   search the keyspace.

### Key terms [coverage: LO-5.3.A, LO-5.3.B]

- **plaintext**: readable information before encryption or after decryption.
- **ciphertext**: the scrambled output of encryption.
- **encryption**: turning plaintext into ciphertext.
- **decryption**: turning ciphertext back into plaintext with the appropriate key.
- **encryption algorithm**: the defined procedure for encrypting and decrypting; also called a cipher.
- **key**: the secret value an algorithm combines with data to encrypt or decrypt it.
- **keyspace**: the number of possible keys at a given key length.
- **symmetric encryption**: encryption in which one shared key both encrypts and decrypts.
- **asymmetric encryption**: encryption that uses a related pair of keys, one to encrypt and its partner
  to decrypt.
- **block cipher**: a cipher that transforms fixed-size chunks of data into output blocks.
- **stream cipher**: a cipher that processes data element by element as it arrives.
- **AES** / **Advanced Encryption Standard (AES)**: the widely used symmetric block cipher with 128-bit
  blocks.
- **block size**: the amount of data a block cipher processes at once; 128 bits for AES.
- **key length**: the size of a key in bits.
- **OpenSSL**: a command-line toolkit that can, among other things, encrypt and decrypt files.
- **AES Crypt**: an open-source application for encrypting files with AES.
- **AES-128-CBC**: the OpenSSL cipher name for AES with a 128-bit key in a particular chaining mode.

## 5.4 Asymmetric Cryptography [coverage: LO-5.4.A, LO-5.4.B, LO-5.4.C]

Symmetric encryption has one awkward requirement: both sides need the same secret key before they can
talk privately. This topic covers the system that removes that requirement, how to tell which key each
side uses, and how key length affects both security and speed.

### Why public-key encryption exists [coverage: LO-5.4.A, EK-5.4.A.1]

Imagine the library wants patrons to send scanned identity documents privately, but it has never met
most of those patrons and has no safe way to hand each one a shared secret key first. **Asymmetric
encryption**, also called public-key encryption, solves this. Two parties can exchange information
securely without ever agreeing on a shared secret in advance, because the key used to lock a message is
not the key used to unlock it.

### The key pair [coverage: LO-5.4.A, EK-5.4.A.2, EK-5.4.A.3]

The person who wants to *receive* private messages generates a **key pair**: a **public key** and a
**private key**, created together. In the model this course uses, the two keys are binary strings of the
same length that act as mathematical inverses of each other: whatever one of them encrypts, only the
other can decrypt. In practice, and in every procedure in this unit, the public key encrypts and the
private key decrypts.

The two keys are handled very differently:

- The **public key** is shared openly. The recipient can post it on a website or send it to anyone. It
  does not matter who sees it, because it cannot undo what it locks.
- The **private key** is guarded. Only the recipient holds it. If it is ever exposed, stolen, damaged or
  otherwise compromised, the whole pair must be thrown away and a new pair generated, because anyone
  with the private key can read everything that was locked with the public key.

### Which key does each side use? [coverage: LO-5.4.A, EK-5.4.A.4]

For confidentiality, the rule fits on one line: **the sender encrypts with the recipient's public key,
and the recipient decrypts with the recipient's own private key.** This is **public-key encryption**.

![Diagram showing the sender encrypting with the recipient's public key and the recipient decrypting with the private key](../assets/unit-5/public-key-flow.svg)

**Worked example: choosing keys at Pinecross.** The library's systems team generates a key pair for
receiving reports and publishes the public key on its staff page. Work through each step:

| Step | Who acts | Key used | Why |
|---|---|---|---|
| 1. Generate the pair | Systems team (the recipient) | Creates both | The recipient makes the pair so only it holds the private key. |
| 2. Publish | Systems team | Public key | Anyone may have it; it cannot decrypt. |
| 3. Mira encrypts an incident report | Mira (the sender) | The **systems team's public key** | Locks the report so only the team can open it. |
| 4. Report crosses the network | Nobody | None | Anyone capturing it sees only ciphertext. |
| 5. Team reads the report | Systems team | The **systems team's private key** | The only key that undoes the public key's work. |

Now change one fact: the systems team wants to send Mira a private reply. The roles flip. Mira is now the
recipient, so the team needs **Mira's** public key, and only **Mira's** private key opens the reply. The
question to ask is always "who is receiving?" and the answer tells you whose keys are used.

Two tempting mistakes: using the sender's own public key (the recipient cannot open it, because the
recipient lacks the sender's private key) and encrypting with your own private key for secrecy (anyone
with your public key, which is everyone, could open it).

### Key length, keyspace and guessing effort [coverage: LO-5.4.B, EK-5.4.B.1, EK-5.4.B.2, EK-5.4.B.3, EK-5.4.B.4, EK-5.4.B.5]

The **keyspace** of an n-bit binary key holds 2^n possible keys (2 to the power n). An attacker who
tries keys at random in a **brute force** search will, on average, find the right one about halfway
through, so this course counts the expected effort as **2^(n-1) expected guesses** (2 to the power n
minus 1).

| Key length n | Keyspace 2^n | Average guesses 2^(n-1) | At one million guesses per second |
|---|---|---|---|
| 3 bits | 8 | 4 | instant |
| 20 bits | 1,048,576 | 524,288 | about half a second |
| 40 bits | 1,099,511,627,776 | 549,755,813,888 | about 6.4 days |
| 41 bits | 2,199,023,255,552 | 1,099,511,627,776 | about 12.7 days |

Adding a single bit doubles both the keyspace and the average work. That is why **key length** matters:
longer keys increase security. The trade-off is that they also take more computation each time data is
encrypted or decrypted.

Computers keep getting faster and more efficient, which shortens the time any given key length can hold
out. In response, recommended key sizes for both symmetric and asymmetric algorithms are raised from time
to time, and a key length considered safe a decade ago may not be today.

Comparisons of key length only make sense **within one algorithm**:

- Within **AES**, a 256-bit key is stronger than a 128-bit key.
- Within **RSA**, a 4096-bit key is stronger than a 2048-bit key.
- Between AES and RSA, bit counts say nothing about which is stronger. A 2048-bit RSA key is not "sixteen
  times stronger" than a 128-bit AES key; the two algorithms are attacked in completely different ways.

### RSA, ECC, signatures and certificates [coverage: LO-5.4.C, EK-5.4.C.1, EK-5.4.C.2]

Two families of asymmetric algorithm are named in this unit: **RSA** and **ECC** (elliptic curve
cryptography). Besides encrypting data, asymmetric keys underpin **digital signatures**, which show that
a message came from the holder of a particular private key and was not changed, and **digital
certificates**, which bind a public key to an identity so others can trust it. This unit asks you to
recognize those uses, not to carry them out.

Asymmetric file encryption is available through **OpenSSL**, through open-source applications such as
**RSA Encryption Tool**, and through web tools.

### Generating keys and encrypting a file with OpenSSL [coverage: LO-5.4.C, EK-5.4.C.3]

The course's sequence makes a 2048-bit RSA key pair, saves its public half to its own file, encrypts with
the public key and decrypts with the private key. Key files use **PEM**, a text-based file format for
keys. The course writes it like this:

```text
openssl genrsa -out rsa.pem 2048
openssl rsa -pubout -in rsa.pem -outform PEM -out public.pem
openssl pkeyutl -encrypt -pubin -inkey public.pem -in test -out test-locked
openssl pkeyutl -decrypt -inkey rsa.pem -in test-locked -out test
```

| Line | What it does |
|---|---|
| `genrsa -out rsa.pem 2048` | Generates a 2048-bit RSA key pair; `rsa.pem` holds the private key, from which the public key can be derived. |
| `rsa -pubout -in rsa.pem ... -out public.pem` | Extracts the public key into `public.pem`, the file you share. (`-outform PEM` asks for PEM, which is already the default.) |
| `pkeyutl -encrypt -pubin -inkey public.pem` | Encrypts with a public key; `-pubin` says the key file given is a public key. |
| `pkeyutl -decrypt -inkey rsa.pem` | Decrypts with the private key. |

**Worked example: a round trip.** The commands below run the same sequence on a 16-byte practice file
(the first two lines create it) and then compare sizes and fingerprints.

```runnable
touch seed.dat
openssl enc -e -aes-128-cbc -K 00112233445566778899aabbccddeeff -iv 0102030405060708090a0b0c0d0e0f10 -in seed.dat -out secret.bin
openssl genrsa -out rsa.pem 2048
openssl rsa -pubout -in rsa.pem -out public.pem
openssl pkeyutl -encrypt -pubin -inkey public.pem -in secret.bin -out secret-locked.bin
openssl pkeyutl -decrypt -inkey rsa.pem -in secret-locked.bin -out secret-restored.bin
stat -c %s secret.bin secret-locked.bin secret-restored.bin
sha256sum secret.bin secret-restored.bin
```

```expected-output
16
256
16
75275e153caab806c6e6cd5c7a794deb64a29526f776baa98de494fcc8247b2b  secret.bin
75275e153caab806c6e6cd5c7a794deb64a29526f776baa98de494fcc8247b2b  secret-restored.bin
```

What to notice:

- The key pair itself is random, so your `rsa.pem` differs from everyone else's, yet the recovered file
  matches the original byte for byte.
- The ciphertext is 256 bytes: with a 2048-bit key (256 bytes), each RSA encryption produces output as
  long as the key. RSA is slow and size-limited compared with AES, which is one reason large files are
  usually protected with a symmetric cipher.
- Swapping the keys would fail: `public.pem` cannot decrypt `secret-locked.bin`.

### Common confusions [coverage: LO-5.4.A, LO-5.4.B, LO-5.4.C]

- **Whose public key.** For a private message, use the **recipient's** public key, never the sender's.
- **Public key versus private key.** The public key may be seen by anyone; the private key must never
  leave its owner. A leaked public key is harmless; a leaked private key means a new pair.
- **Key length versus keyspace versus expected guesses.** n is the length in bits; 2^n is the number of
  keys; 2^(n-1) is the average number of random guesses to find one.
- **Comparing across algorithms.** AES-256 versus AES-128 is a fair comparison; AES-256 versus RSA-2048
  is not, whatever the bit counts suggest.
- **Recognizing versus doing.** Digital signatures and certificates are named here for recognition; this
  unit does not teach how to create or verify them.

### Practice [coverage: LO-5.4.A, LO-5.4.B, LO-5.4.C]

**Check yourself**

1. A student wants to send her counselor a private file using public-key encryption. Whose key does she
   encrypt with, and which key will open it?
2. A server administrator discovers that a copy of the server's private key was left on a shared drive.
   What must happen to the key pair?
3. Using this course's formula, what is the average number of random guesses to find a 12-bit key?
4. Which is the stronger key: RSA with 4096 bits or RSA with 2048 bits? Can you use the same reasoning
   to compare RSA-2048 with AES-256?
5. In `openssl pkeyutl -encrypt -pubin -inkey partner.pem -in plan -out plan-locked`, what does `-pubin`
   tell you about `partner.pem`?

**Answers and feedback**

1. She encrypts with the counselor's public key; only the counselor's private key opens it. If you
   picked her own key, ask who is receiving: the receiver's keys are always the ones used.
2. The pair must be discarded and a new pair generated. Exposure of the private key compromises
   everything locked with the matching public key, even if nobody is known to have copied it.
3. 2^(12-1) = 2^11 = 2,048 guesses. The full keyspace is 2^12 = 4,096; the average is half of that.
4. RSA-4096 is stronger than RSA-2048. That comparison is valid only because both are RSA; bit counts
   cannot rank RSA against AES.
5. The key file holds a public key. Encrypting with a public key is the normal confidentiality step, so
   `partner.pem` must be the recipient's public key.

### Key terms [coverage: LO-5.4.A, LO-5.4.B, LO-5.4.C]

- **asymmetric encryption**: encryption with a key pair in which one key encrypts and its partner
  decrypts; also called public-key cryptography.
- **key pair**: a public key and a private key generated together as partners.
- **public key**: the half of a key pair that is shared openly and used by senders to encrypt.
- **private key**: the half of a key pair kept secret by its owner and used to decrypt; if compromised,
  the pair is replaced.
- **public-key encryption**: encrypting with the recipient's public key so that only the recipient's
  private key can decrypt.
- **keyspace**: the number of possible keys; 2^n for an n-bit binary key.
- **brute force**: finding a key by trying possible keys until one works.
- **2^(n-1) expected guesses**: this course's figure for the average number of random guesses to find an
  n-bit key.
- **key length**: the number of bits in a key; longer keys raise security and computing cost.
- **AES**: the standard symmetric cipher, whose key lengths can be compared with each other.
- **RSA**: a widely used asymmetric algorithm family; its key lengths can be compared with each other but
  not with AES's.
- **ECC**: elliptic curve cryptography, another asymmetric algorithm family.
- **digital signature**: an asymmetric-key value showing who produced a message and that it was not
  changed.
- **digital certificate**: a record that ties a public key to an identity so others can trust it.
- **OpenSSL**: the command-line toolkit used in this unit for RSA key generation and file encryption.
- **RSA Encryption Tool**: an open-source application for asymmetric file encryption.
- **PEM**: a text-based file format commonly used to store keys.

## 5.5 Protecting Applications [coverage: LO-5.5.A, LO-5.5.B]

Topic 5.1 described attacks that work because an application trusts what it is given. This topic covers
the two ways to stop that: build products to be secure from the start, and check every piece of input.

### Secure by design [coverage: LO-5.5.A, EK-5.5.A.1, EK-5.5.A.2]

**Secure by design** means protection is planned and built into a product at every stage of development,
not bolted on after customers find problems. A vendor who follows this approach:

- **takes responsibility for customers' security outcomes**, treating a customer's breach caused by a
  product weakness as the vendor's problem too, not just the customer's;
- practices **radical transparency and accountability**, telling customers promptly about security
  problems, fixes and lessons learned instead of keeping quiet;
- **appoints leaders and sets up structures** whose job is to make security happen, so it is someone's
  responsibility and has a budget and a plan.

### Secure by default [coverage: LO-5.5.A, EK-5.5.A.3]

**Secure by default** means the product's protective settings are already switched on the first time it
is used. The customer does not have to find a setting, read a manual or know what to turn on.

Example: a vendor sells the library a self-checkout station. Secure by default would mean it arrives
with activity logging on, no shared factory password (each station requires a new password at setup)
and remote management switched off until someone deliberately enables it. Secure by design is the wider
promise behind it: the vendor planned those protections while building the station and will tell the
library quickly if a flaw is found.

### Control characters [coverage: LO-5.5.B, EK-5.5.B.1]

When an application handles user input, it usually wraps that input in special characters that mark
where data starts and stops or where one instruction ends and the next begins. These are **control
characters**. The common ones in this unit are the **single quote** (`'`), the **double quote** (`"`) and
the **semicolon** (`;`).

If a user types control characters into a field, the application may mistake part of the typed text for
its own structure. That is exactly what happened in topic 5.1: the single quote in `x' OR 1=1 --` closed
the value early and turned the rest into instructions.

### Sanitizing and rejecting input [coverage: LO-5.5.B, EK-5.5.B.2]

**Input validation** has two forms in this course:

- **Input sanitization** cleans the value: risky characters are removed, and the cleaned value is used.
- **Rejection** refuses the value outright, and the user must enter something different.

Whichever form the programmer chooses, the check must confirm two things: the value matches what the
field expects (right type, right length, right format), and it carries no control characters that could
change how the system behaves. Done consistently, this defends against all three input attacks from
topic 5.1: **SQL injection**, **XSS** and **directory traversal**.

### Worked example: planning input checks for a library form [coverage: LO-5.5.B, EK-5.5.B.1, EK-5.5.B.2, LO-5.5.A, EK-5.5.A.3]

Mira reviews the catalog's account page before it goes live. For each field she decides what the field
expects, which attack unchecked input would invite and whether to sanitize or reject.

| Field | What it should hold | Attack if unchecked | Check | Why that form |
|---|---|---|---|---|
| Library card number | Exactly 10 digits | SQL injection (the card number goes into a query) | **Reject** anything that is not 10 digits | A card number with a quote in it is never legitimate; cleaning it would only produce a wrong number. |
| Book review text | Letters, digits, ordinary punctuation, up to 500 characters | Stored XSS (reviews are shown to later readers) | **Sanitize** by removing script markup and characters the page treats as structure, and reject anything over 500 characters | Reviews legitimately contain punctuation; throwing away the whole review for one stray character would frustrate patrons. |
| Cover image name | A name from the image folder, such as `atlas.png` | Directory traversal | **Reject** any value containing `/` or `..` | There is no legitimate reason for a folder step in an image name. |
| Display name | Letters, spaces, hyphens, apostrophes | SQL injection or XSS | **Reject** values with characters outside that set; treat the apostrophe with care | Names such as O'Neil really contain an apostrophe, so stripping it would damage good data. |

Two lessons come out of the table. First, rejection fits fields with a strict, known format;
sanitization fits free text where removing a few characters keeps the value useful. Second, the display
name shows that a control character is not always malicious. The program must keep it from changing how
the query or page is built, not just delete every quote it sees.

Mira also checks the defaults: the account page should ship with these checks already active, not
behind a setting someone must remember to enable. That is secure by default applied to input handling.

### Common confusions [coverage: LO-5.5.A, LO-5.5.B]

- **Secure by design versus secure by default.** Design is about how the product is built and how the
  vendor behaves throughout its life; default is about the state the product is in when first switched
  on. A product can have good options that are all switched off: designed with security in mind, but not
  secure by default.
- **Sanitizing versus rejecting.** Sanitizing keeps a cleaned version of the input; rejecting keeps
  nothing and asks again. Both are forms of input validation.
- **Validation versus encryption.** Encrypting a database does nothing to stop SQL injection; the query
  runs inside the application, where the data is already readable. Input checks are the defense.
- **A control character versus an attack.** A quote or semicolon is not an attack on its own. It becomes
  one when it changes how the application interprets the rest of the input.

### Practice [coverage: LO-5.5.A, LO-5.5.B]

**Check yourself**

1. A router arrives with its firewall turned on and forces the owner to set a new password before first
   use. Which principle does that show?
2. A software maker publishes a notice the same week it discovers a flaw, explaining the risk and the fix.
   Which part of secure by design does this show?
3. A field for "age in years" receives `16; DROP`. Should the program sanitize or reject, and why?
4. Name the three control characters listed in this unit.
5. A teammate says "we encrypt the whole database, so SQL injection cannot hurt us." What is wrong with
   that reasoning?

**Answers and feedback**

1. Secure by default: protection is active from first use without the owner having to turn it on.
2. Radical transparency and accountability, sharing security news promptly.
3. Reject. An age field has a strict numeric format, and any non-digit means the value is wrong. Cleaning
   it to `16` would guess at what the user meant and would hide that something odd was submitted.
4. The single quote, the double quote and the semicolon.
5. SQL injection works through the application's own queries, which run on readable data inside the
   application. Encryption at rest protects a stolen drive, not a query the application willingly runs.
   The defense is checking input.

### Key terms [coverage: LO-5.5.A, LO-5.5.B]

- **secure by design**: building protection into a product throughout development, backed by a vendor
  that owns customer security outcomes, is transparent and has leaders and structures for security.
- **secure by default**: a product's protective settings are already on when it is first used.
- **control character**: a character an application uses to mark the structure of input, such as where
  a value starts or an instruction ends.
- **single quote**: the `'` character, often used to wrap text values in queries.
- **double quote**: the `"` character, another common wrapper for values.
- **semicolon**: the `;` character, often used to end one instruction before another.
- **input validation**: checking that input fits what a field expects and carries no control characters
  that could change behavior; done by sanitizing or rejecting.
- **input sanitization**: removing risky characters from input and using the cleaned value.
- **SQL injection**: input that changes a database query; prevented by checking input.
- **XSS**: script smuggled through input into pages other people view; prevented by checking input.
- **directory traversal**: path steps smuggled through input to reach other server files; prevented by
  checking input.

## 5.6 Detecting Attacks on Data and Applications [coverage: LO-5.6.A, LO-5.6.B, LO-5.6.C, LO-5.6.D, LO-5.6.E]

Prevention eventually fails somewhere. This topic covers how defenders notice: records of who touched
what, decoy files, fingerprints of file contents and application logs. It also covers how to choose
among them and what each one misses.

### Accounting and audit logs [coverage: LO-5.6.A, EK-5.6.A.1]

**Accounting** is recording who accessed which data and when. Those records are kept in an **audit log**.
A reviewer looks for activity that does not fit the usual pattern:

- files opened, moved, deleted or copied unexpectedly, especially in bulk;
- access to files that are rarely used;
- access at unusual times, from unusual places or from an unusual kind of device compared with that
  person's normal habits.

Example: Mira normally opens the fines ledger on weekday mornings from `desk-01`. An audit log entry
showing her account copying the entire patron folder at 03:10 on a Sunday from a device the library has
never seen is worth investigating, even though her password was used.

### Decoy files [coverage: LO-5.6.A, EK-5.6.A.2]

A decoy file looks valuable, for example named as if it held card numbers, personal details or staff
passwords, but holds nothing real. This course calls such a decoy a **honeypot**. Because no legitimate
work ever needs it, any attempt to open it is suspicious, and the system can raise an alert the moment it
happens. Pinecross might place a file called `staff-passwords-2026.xlsx` in a shared folder; nobody has a
reason to open it, so an opening is a strong signal.

### Integrity checks with hashes [coverage: LO-5.6.A, EK-5.6.A.3]

A **hash** function turns a file's contents into a short, fixed-length value called a digest. Record the
digest while the file is known to be good (the baseline), then compute it again later. If the two
digests differ, the contents changed. That change might be innocent, but it might be the trace of an
attack, so it is a lead for investigation. This protects **integrity**: you can tell whether data is
still exactly what it was.

### Choosing what to monitor [coverage: LO-5.6.B, EK-5.6.B.1, EK-5.6.B.2, EK-5.6.B.3]

Monitoring costs money and attention, so match it to what is being protected:

| Method | Cost | What it covers |
|---|---|---|
| Decoy file | Low | Anyone who opens that particular file |
| Hash check | Low | Whether specific files have changed |
| Third-party **DLP** (**data loss prevention (DLP)**) service | Higher | Access to, use of and transfers of data across the whole organization |

Two factors push toward stronger monitoring. **Sensitivity**: data that would cause more harm if
exposed draws more attackers. **Criticality**: applications the organization cannot do without draw
more attackers too. Both deserve closer watching. On top of that, the type of data under the **data
classification** scheme can bring legal or regulatory monitoring requirements: private personal records,
student education records, health records and financial records may each come with different rules.

**Worked example: matching monitoring to data at Pinecross.**

| Asset | Sensitivity and criticality | Choice | Reason |
|---|---|---|---|
| Patron database (PII, including children under 13) | High sensitivity, critical to daily work, regulated | DLP service plus automated log analysis | Highest harm if exposed, legal duties apply, worth the cost. |
| Card payment records for fines | High sensitivity, regulated by PCI DSS | Automated log analysis plus a decoy file of fake card data | The industry standard expects monitoring; a decoy gives fast warning. |
| Public events web page files | Low sensitivity, moderate criticality | Scheduled hash checks of the page files | Cheap; it catches defacement (changed files). |

### Timing and blind spots [coverage: LO-5.6.C, EK-5.6.C.1, EK-5.6.C.2, EK-5.6.C.3]

When an alert arrives matters as much as whether it arrives.

- **Real-time detection** alerts defenders while the attack is happening, when stepping in can still
  limit the damage. Some DLP tools, decoy files and **automated log analysis** work this way; an alert
  on a decoy can arrive almost immediately.
- **Retrospective analysis** finds evidence after the event. Reading logs by hand later and comparing
  hash digests on a schedule both tell you what happened, but too late to stop it.

Every method also has blind spots, situations where an attack happens and no alert fires. That missed
detection is a **false negative**.

| Method | Misses... | Example |
|---|---|---|
| Hash check | Disclosure that changes nothing | An attacker copies the patron file; its digest stays the same. |
| Decoy file | Any activity that never touches the decoy | An attacker goes straight to the real fines ledger. |
| Manual log review | Nothing in principle, but it is slow | The copy is found a week later. |

### Computing and comparing digests [coverage: LO-5.6.D, EK-5.6.D.1, EK-5.6.D.2, EK-5.6.D.3]

Two facts make digests useful. Identical contents, processed by the same hash algorithm, always give the
same digest. And the digest's length is fixed for a given algorithm whatever the file size: **SHA-256**
always produces 256 bits, shown as 64 hexadecimal characters. (Older algorithms such as MD5 and SHA-1
are considered broken for security use; use SHA-256 or stronger.)

Different shells use different commands to compute a SHA-256 digest:

| Shell | Command |
|---|---|
| **PowerShell** | `Get-FileHash testfile -Algorithm SHA256` |
| **Bash** | `sha256sum testfile` |
| **Zsh** | `shasum -a 256 testfile` |

**Worked example: checking a software update.** The library's self-checkout stations receive an update
file. Mira records its digest when it arrives (the baseline). Changing its permissions does not change
the digest, because only contents count. Later, the file is replaced, and the new digest no longer
matches. (The first two lines create a 16-byte practice file with fixed contents; the second `openssl`
line stands in for someone replacing the file.)

```runnable
touch seed.dat
openssl enc -e -aes-128-cbc -K 00112233445566778899aabbccddeeff -iv 0102030405060708090a0b0c0d0e0f10 -in seed.dat -out update.bin
sha256sum update.bin
shasum -a 256 update.bin
chmod 600 update.bin
sha256sum update.bin
openssl enc -e -aes-128-cbc -K ffeeddccbbaa99887766554433221100 -iv 0102030405060708090a0b0c0d0e0f10 -in seed.dat -out update.bin
sha256sum update.bin
stat -c %s update.bin
```

```expected-output
75275e153caab806c6e6cd5c7a794deb64a29526f776baa98de494fcc8247b2b  update.bin
75275e153caab806c6e6cd5c7a794deb64a29526f776baa98de494fcc8247b2b  update.bin
75275e153caab806c6e6cd5c7a794deb64a29526f776baa98de494fcc8247b2b  update.bin
88f732e0a1105b170622562dfa00ab11a345b32e6c5810563f46ca1555a84688  update.bin
16
```

Reading the result:

| Check | Digest begins | Same as baseline? | Conclusion |
|---|---|---|---|
| Baseline (Bash) | `75275e15` | (baseline) | Recorded while known good |
| Same file, Zsh command | `75275e15` | Yes | Different command, same algorithm, same contents, same digest |
| After `chmod 600` | `75275e15` | Yes | Permissions are not contents; **file integrity** unaffected |
| After replacement | `88f732e0` | No | Contents changed between the two measurements |

Notice the last line: the replacement is still 16 bytes. A size check would have missed this change; the
digest did not. Notice also what the mismatch does not tell you: who changed the file, or whether the
change was malicious. It tells you only that the contents are no longer what they were.

When you compare digests by eye, compare the whole value. Two different digests can share their first
few characters by chance.

### Reading application logs for attack signs [coverage: LO-5.6.E, EK-5.6.E.1, EK-5.6.E.2, EK-5.6.E.3, EK-5.6.E.4]

Application and web server logs record each request. Most requests look ordinary; an attack usually
leaves characters or sizes that ordinary use does not produce. Four patterns to look for:

- **SQL injection:** a **single quote** or **double quote**, operators such as `OR 1=1`, the comment
  marker `--`, or SQL keywords such as `WHERE`, `IN` and `FROM` showing up in a field meant for ordinary
  data. Writing SQL keywords in capitals is a common convention, so **capitalized SQL keywords** in a
  data field are a useful hint. It is only a hint: SQL itself ignores letter case, so attacks can use
  lowercase too, and an innocent book title may contain the word "From."
- **XSS:** a script tag, `<script>`, inside logged user input.
- **Buffer overflow attempt:** a request far longer than normal. Check the length of the URL, any cookie,
  the query string and the request as a whole.
- **Directory traversal:** a literal `../` in the path of an **HTTP GET** request.

**Worked example: the catalog's request log.** Here is an excerpt from the catalog server. Each line
shows the time, the source address, the request and the request length in bytes.

```text
1  10:14:02  10.42.3.18   GET /catalog/search?title=river atlas                         len=61
2  10:14:40  10.42.3.18   GET /catalog/search?title=atlas' OR 1=1 --                     len=63
3  10:15:05  10.42.8.77   GET /catalog/cover?img=../../../etc/passwd                     len=64
4  10:15:31  10.42.5.20   GET /catalog/search?title=Letters From the Coast               len=71
5  10:16:12  10.42.8.77   POST /catalog/review  comment=<script>alert('x')</script>      len=88
6  10:17:45  10.42.8.77   GET /catalog/search?title=AAAAAAAAAAAAAAAA...(9,000 more A)    len=9104
7  10:18:03  10.42.3.18   GET /catalog/search?author=Vale" OR ""="                       len=60
8  10:18:30  10.42.5.20   GET /catalog/cover?img=atlas.png                               len=51
```

| Line | Verdict | Indicator | Attack |
|---|---|---|---|
| 1 | Normal | Ordinary words in the title field | none |
| 2 | Suspicious | Single quote, `OR 1=1`, `--` in a title | SQL injection |
| 3 | Suspicious | `../` steps in a GET path for an image | Directory traversal |
| 4 | Normal | "From" appears, but as an ordinary capitalized word in a real title, with no quotes or operators | none (the keyword heuristic alone would raise a false alarm) |
| 5 | Suspicious | `<script>` in a review comment | XSS (stored, if the site saves reviews) |
| 6 | Suspicious | A request over 9,000 bytes where normal ones are about 60 | Buffer overflow attempt |
| 7 | Suspicious | Double quotes and `OR` building an always-true comparison | SQL injection |
| 8 | Normal | A plain image name | none |

A short report for the systems team would list the suspicious lines, the indicator in each and the
likely attack, and would note that two source addresses (`10.42.3.18` and `10.42.8.77`) account for all
of them.

### Common confusions [coverage: LO-5.6.A, LO-5.6.B, LO-5.6.C, LO-5.6.D, LO-5.6.E]

- **Real-time versus retrospective.** A decoy alert or automated log analysis can warn during the attack;
  a scheduled hash comparison or a manual log review explains it afterward.
- **False negative versus false positive.** A false negative is an attack that raises no alert (a copy
  that leaves the hash unchanged). A false positive is an alert with no attack (line 4 above, if you
  judged by capitals alone).
- **A digest change versus proof of attack.** A changed digest proves the contents changed, not who
  changed them or why. It is evidence to investigate.
- **Hash versus encryption.** Encryption is meant to be reversed with a key; a hash is a one-way
  fingerprint with nothing to decrypt.
- **Honeypot here versus elsewhere.** In this unit a honeypot is a decoy file. The same word is often
  used elsewhere for a whole decoy computer or service; the idea, bait that no legitimate user touches,
  is the same.
- **DLP versus decoys.** DLP watches data use across the organization and costs more; a decoy watches
  one file and costs little.

### Practice [coverage: LO-5.6.A, LO-5.6.B, LO-5.6.C, LO-5.6.D, LO-5.6.E]

**Check yourself**

1. A school records the SHA-256 digest of its grading spreadsheet every Friday. Someone secretly copies
   the spreadsheet on Tuesday without editing it. Will Friday's check notice? What is this kind of miss
   called?
2. You are working in Zsh and need a SHA-256 digest of `plan.txt`. Write the command.
3. Which gives the faster warning: an alert when someone opens a decoy file, or a monthly review of
   access logs? Explain in terms of timing.
4. A log shows `GET /files?doc=../../config` from one address. What attack does this suggest, and what is
   the indicator?
5. A web log contains a search request whose field holds `select title from loans where 1=1`, all in
   lowercase. Should a reviewer dismiss it because the keywords are not capitalized?
6. A small museum has a public photo page and a database of donors' home addresses and payment details.
   Which deserves the stronger monitoring, and name two reasons.

**Answers and feedback**

1. No. A copy changes nothing in the file, so the digest stays the same. A missed attack is a false
   negative. Detecting disclosure needs a different method, such as access logs or DLP.
2. `shasum -a 256 plan.txt`. (In Bash it would be `sha256sum plan.txt`.)
3. The decoy alert. It can fire almost immediately, during the attack, when someone can still step in.
   A monthly review is retrospective and finds the evidence after the fact.
4. Directory traversal; the indicator is the `../` sequence in a GET request path.
5. No. Capital letters are only a convenient hint; SQL does not care about case. SQL keywords and an
   always-true condition in a data field are suspicious however they are written.
6. The donor database. It holds more sensitive data (PII and payment card information), so it attracts
   more attackers, and its data types carry legal or industry requirements, such as PCI DSS for card
   data.

### Key terms [coverage: LO-5.6.A, LO-5.6.B, LO-5.6.C, LO-5.6.D, LO-5.6.E]

- **accounting**: recording who accessed which data and when.
- **audit log**: the record kept by accounting, reviewed for unusual access.
- **honeypot**: in this unit, a decoy file that looks valuable but that no legitimate work touches, so
  any access triggers an alert.
- **hash**: a function that turns contents into a fixed-length digest; identical contents give identical
  digests.
- **integrity**: data remaining exactly as it should be, without unauthorized change.
- **DLP** / **data loss prevention (DLP)**: tools or services that monitor access, use and transfer of
  data across an organization.
- **criticality**: how essential an application or data set is to the organization's work.
- **sensitivity**: how much harm exposure of the data would cause.
- **data classification**: the sensitivity category of data, which can bring its own legal or regulatory
  monitoring requirements.
- **automated log analysis**: software that reviews logs continuously and alerts quickly.
- **real-time detection**: detection that alerts while an attack is in progress.
- **retrospective analysis**: examining evidence after an event, such as later log review or scheduled
  digest checks.
- **false negative**: an attack that a detection method fails to flag.
- **SHA-256**: a hash algorithm producing a 256-bit digest.
- **PowerShell**: a command shell in which `Get-FileHash` computes digests.
- **Bash**: a command shell in which `sha256sum` computes SHA-256 digests.
- **Zsh**: a command shell in which `shasum -a 256` computes SHA-256 digests.
- **file integrity**: a file's contents being unchanged since a trusted baseline; shown by matching
  digests.
- **SQL injection**: an attack whose log signs include quotes, always-true conditions, comment markers
  and SQL keywords in data fields.
- **single quote**: the `'` character; in a data field, a possible sign of SQL injection.
- **double quote**: the `"` character; also a possible sign of SQL injection.
- **`OR 1=1`**: an always-true condition used to make a query match every row.
- **`--`**: the SQL comment marker, used to make the database ignore the rest of a query.
- **capitalized SQL keywords**: SQL words written in capitals inside a data field; a review hint, not a
  rule of SQL.
- **`WHERE`**: the SQL keyword that sets which rows a query affects.
- **`IN`**: the SQL keyword that tests whether a value is in a list.
- **`FROM`**: the SQL keyword that names the table a query reads.
- **XSS**: an attack whose log sign is script markup in user input.
- **`<script>`**: the HTML tag that starts a block of script; out of place in user input.
- **buffer overflow**: an attack whose log sign is an unusually long URL, cookie, query string or
  request.
- **directory traversal**: an attack whose log sign is `../` in a request path.
- **`../`**: the path step meaning "one folder up."
- **HTTP GET**: the request type whose path may carry traversal steps.
