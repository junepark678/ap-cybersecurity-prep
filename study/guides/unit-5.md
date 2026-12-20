---
unit: 5
title: Securing Applications and Data
topics: ["5.1", "5.2", "5.3", "5.4", "5.5", "5.6"]
---

# Unit 5 · Securing Applications and Data [coverage: LO-5.1.A]

At Pinecross Library, a visitor can listen to an interview but cannot change
the speaker's release date. A catalog editor can correct a title but cannot
see the speaker's home address. The recording, date, title and address may all
appear on one screen. Which pieces should each person be able to read or
change?

Follow the library's oral history project from intake to publication. For
each decision, name the data, the action and the evidence that would tell you
whether a safeguard worked. Try the numbered questions before reading the
feedback. The runnable examples use Linux with GNU coreutils, OpenSSL
and `shasum`. Start each block in a fresh, empty practice folder with
disposable data. Read the other listings as examples on paper.

## 5.1 Application and Data Vulnerabilities and Attacks [coverage: LO-5.1.A, LO-5.1.B, LO-5.1.C]

### What can go wrong with a recording? [coverage: LO-5.1.A, EK-5.1.A.1, EK-5.1.A.2, EK-5.1.A.3, LO-5.1.C, EK-5.1.C.1]

A vulnerability is a weakness. An attack takes advantage of one. Risk
depends on how likely that is and what would happen if it worked.

**Worked example.** A speaker authorizes release of an interview next
summer. Consider three separate incidents this winter. For each, identify
exactly which promise the library broke.

- A private interview heard by a stranger has lost **confidentiality**.
  Every word on the original recording could still be intact.
- An unauthorized change to the release date breaks **integrity**. The
  attacker might change a date without hearing a second of the interview.
- If someone deletes the only copy or encrypts it and withholds the key,
  staff lose **availability**. A file can occupy space on a drive and still
  be useless to the people who need it.

Consider two ways of reaching the same material. A person holding a lost
drive may be able to read its unencrypted contents without going through
the library's sign-in screen. Encryption at rest makes those stored contents
unreadable without the right key. Keep the means of unlocking the drive
separate from it.

Now suppose the drive is unlocked on a working computer. A signed-in
account can use whatever access the computer grants it. A standard user
might be able to add captions to one collection. An administrator can
generally change system settings, manage applications and reach files
across collections. If the captioner has administrator rights, compromise
of that one account can put the whole computer at risk.

Even a standard account can have excessive rights. Permission to read every
interview enables copying. Permission to overwrite a shared catalog can ruin
the index the player needs to start. Inspect both the account's general
authority and the particular file rights.

### Where does the application send an entry? [coverage: LO-5.1.B, EK-5.1.B.1, EK-5.1.B.2, EK-5.1.B.3, EK-5.1.B.4, EK-5.1.B.5, EK-5.1.B.6]

An application is data a computer can execute as instructions. A local
audio editor runs on the workstation. With a web catalog, the browser
requests services over a network, the server runs the catalog software,
and the browser can run code delivered with the page. This division helps
you locate the effects of a fault.

Take a box labeled “number of copies.” The label tells a person what to
type. A free-text box can still carry letters and punctuation. The server
should check that the value is a whole number in the permitted range
before using it. An entry that fails that check might be a typo. Injection
becomes possible when software lets an entry change the instructions it
carries out.

**At the database.** Structured query language (SQL) lets an application
select, add, update or delete records. If the catalog builds a query by
splicing unchecked text into the instruction, the database might interpret
part of the text as a command. SQL injection could return private interviews
or alter or erase records. A safer design fixes the query structure and
passes the search value separately.

**In the browser.** Hypertext markup language (HTML) gives a page its
structure. JavaScript can make the play button work. Code running in the
page may have access to sensitive values available to that page, including
credentials or cryptographic keys. If the site presents untrusted text as
active page content, the visitor's browser may run unwanted code. This is
cross-site scripting (XSS).

Trace how that content arrived. In **Type I, reflected XSS**, a visitor
follows a link and the site echoes content from that request into the
response. In **Type II, stored XSS**, the site saves content, perhaps as a
review, and later serves it to other readers. These numbers identify delivery
routes. They tell you nothing about which incident did more harm.

### Trace size and location limits [coverage: LO-5.1.B, EK-5.1.B.7, EK-5.1.B.8, EK-5.1.B.9, EK-5.1.B.10]

A buffer is a space in memory set aside for data. Suppose a program has
room for 40 bytes of title data and receives 55. A safe program checks
capacity before copying. If the program writes all 55 bytes into that space,
15 bytes spill past its boundary. This buffer overflow can corrupt adjacent
data, crash the editor or cause unintended instructions to run with the
editor's file rights. Those rights determine which files could be read,
changed or destroyed. A long submission alone tells you nothing about
whether a write occurred.

When a page or picture is needed, the browser sends an HTTP GET request
naming it. Some applications answer by reading a file from one folder on
disk. In **directory traversal**, the name supplied in the request steers
that read outside the folder the application was built to share.

The Pinecross catalog keeps book cover thumbnails in
`/srv/catalog/static/covers/`. Its log shows a refused request for
`../../../../opt/loans/loans.csv`. Begin at the blue box in the figure.
Every slash ends one path component, and every `..` component climbs
exactly one folder.

![From /srv/catalog/static/covers/, four parent steps pass /srv/catalog/static, /srv/catalog and /srv and reach the root directory. The remaining names lead down to /opt/loans/loans.csv.](../assets/unit-5/traversal-climb.svg)

Count the climbs before you read the destination. The fourth `..` arrives
at the root directory, and only then does `opt/loans/loans.csv` lead down
to the patron loan records. Nothing after the first climb belongs to the
covers folder. The log line shows an attempt. Whether any loan record left
the server depends on the response. Two safeguards back each other up:
resolve the requested path and refuse any result outside the covers
folder, and run the catalog under an account that cannot open the loan
records at all.

### Worked example · Write the risk entry [coverage: LO-5.1.C, EK-5.1.C.1, EK-5.1.C.2, EK-5.1.C.3, EK-5.1.C.4]

Mira Vale checks the export screen on `desk-01`. Her notes distinguish what
is exposed, how likely misuse is and the resulting harm. Use all three
columns to justify the rating.

| Exposure | Likelihood evidence | Consequence | Rating |
| --- | --- | --- | --- |
| Unreleased interviews identifying people in hiding are readable on public kiosks | Visitors open this collection daily and the private tracks appear first | Disclosure could endanger speakers | High |
| A staff share lets one extra shift read private callback numbers | That shift visits the share weekly but rarely needs this folder | A small group could receive unwanted calls | Moderate |
| An extra editor can change low-value draft shelf captions | The editor seldom works on this collection | Staff can quickly retype the drafts from printed cards | Low |

A useful report for the first row reads, “Public listeners are likely to
find the private tracks in daily browsing. Disclosure could put speakers
in danger. Rate this high and remove the tracks from public results. Check
with a visitor account that playback is also refused.” Hiding a title
alone could leave the recording accessible.

**Common confusion.** Sensitivity describes the data. Risk describes a
particular exposure. Weak encryption or loose permissions on sensitive
records can justify a moderate rating. Highly likely exposure of sensitive
or regulated records with severe consequences can justify a high rating.
An equally loose rule on little-used, easily replaced material may leave
low risk. Record the facts behind each judgment.

Try the criteria on a fresh case. A share with no password and no
encryption holds last season's event flyers, which already hang on the
library noticeboard. Anyone could copy them, but a copy reveals nothing
new, so **low risk** is defensible. Now add one file of speakers' home
addresses to the same share. Exposure is exactly as likely as before, yet
the harm is now serious, so the entry moves up. Rate what the share
actually exposes, not its settings alone.

**Key terms**

- **Confidentiality** limits access to approved people, systems and processes.
  **Integrity** keeps information accurate and trustworthy. **Availability**
  lets authorized users get information or service when needed.
- **Encryption at rest** protects stored bytes with a key. **Access control**
  determines which actions a requester may perform.
- An **administrator** can manage the system. A **standard user** works
  within ordinary assigned rights.
- An **application** is executable software for a task. **Input validation**
  tests a value against its requirements. **Injection** lets supplied data
  influence instructions.
- **Structured query language (SQL)** expresses database operations. **SQL
  injection** changes database instructions through input.
- **Hypertext markup language (HTML)** describes page elements.
  **JavaScript** provides programmable behavior in the page.
- **XSS** lets unwanted script run in a visitor's browser. **Reflected XSS**
  (**Type I**) returns link input immediately. **Stored XSS** (**Type II**)
  delivers saved input to later viewers.
- A **buffer** holds data temporarily. A **buffer overflow** writes beyond a
  memory boundary.
- **Hypertext transfer protocol (HTTP)** sets rules for web requests and
  responses. **HTTP GET** requests a resource.
- **Directory traversal** lets a file request escape its permitted area.
  The **root directory** is the single folder at the top of a file system,
  where every absolute path begins. In the catalog example, the request
  `../../../../opt/loans/loans.csv` starts in the cover folder
  `/srv/catalog/static/covers/` and needs four parent steps to reach the root
  directory before it descends to the patron loan records.
- Use **high risk** when the evidence shows serious harm is likely, taking account of the asset and its safeguards. Here it fits highly likely exposure of very sensitive data with
  serious consequences. Use **moderate risk** for meaningful but constrained
  exposure or harm. It can arise here when weak encryption or lax permissions
  expose sensitive data to more limited harm. Use **low risk** where little
  harm is likely. Here it typically involves less sensitive data and little
  expected harm even with short keys or loose access rules.

**Check yourself**

1. An unauthorized reader copies an unchanged private transcript. Which
   property has been lost? What extra evidence would show a second property
   was harmed?
2. A review posted last week causes unwanted code to run when anyone reads
   it today. Which component runs the code, and which type is this?
3. A catalog rejects a 70-byte title before copying it into a 40-byte
   buffer. How many bytes went beyond the buffer?
4. The shift in the moderate row starts handling thousands of highly
   sensitive records daily through the same overly broad share. What
   evidence would support raising the rating?

**Answers and feedback**

1. Confidentiality was lost. A comparison showing an unauthorized edit
   would also establish loss of integrity. Copying alone leaves the source intact.
2. The browser runs it. Persistence across visits points to Type II,
   stored XSS. A link reflected in one response would point to Type I.
3. Zero. The length exceeded capacity by 30 bytes, but the check stopped
   the write.
4. Document how often the extra staff encounter records they have no reason
   to see and the serious harm disclosure could cause. Likely exposure at
   that scale with severe effects supports high risk.

## 5.2 Protecting Applications and Data · Managerial Controls and Access Controls [coverage: LO-5.2.A, LO-5.2.B, LO-5.2.C, LO-5.2.D]

### Follow one form through three states [coverage: LO-5.2.A, EK-5.2.A.1, EK-5.2.A.2, EK-5.2.A.3, EK-5.2.A.4, EK-5.2.A.5]

A speaker signs a release and supplies a telephone number. Before choosing
a safeguard, ask what information the library collected, which obligations
apply and where each copy goes.

| Where the release is now | Data state | Protection that addresses that state's exposure |
| --- | --- | --- |
| Saved on a removable drive | At rest | Lock the drive away to prevent theft or damage. Encrypt the stored file in case the drive disappears. |
| Traveling to the records office | In transit | Restrict physical access to the network links and encrypt the transfer so an intercepted copy is unreadable. |
| Open for a clerk to correct a number | In use | Limit which staff can display the record and which fields each can change. |

All three states can exist at once. While a clerk views a page, one copy
can remain on disk and another can be on its way to a second authorized
screen. Protect each copy. Disk encryption offers little help against
someone reading over the clerk's shoulder.

Classification puts data into categories by sensitivity or handling need.
The library can mark a published transcript **Public**, a draft schedule
**Internal** and signed releases **Restricted**. Labeling makes the choice
visible. A rule must then say what the label requires, such as “Only release
clerks may download Restricted forms to approved encrypted storage.”

Some categories also carry obligations from outside the organization.
Recognize these associations and check which rules cover the organization
and activity in the case.

- Names, signatures, addresses, dates of birth, Social Security numbers and
  biometric data such as fingerprints can identify a person. Consider
  combinations too. A rare occupation plus a small town might single
  someone out. For federal records, associate this information with the
  Privacy Act of 1974. The Children's Online Privacy Protection Act of 1998
  (COPPA) addresses
  collection from children under 13 by covered online services.
- A covered health provider's identifiable test result, treatment record or bill
  can reveal a person's care. Associate protected health information with
  the Health Insurance Portability and Accountability Act of 1996 (HIPAA).
- Card processing may involve the holder's name, account number, expiration,
  billing address and card verification value (CVV). The Payment Card
  Industry Data Security Standard (PCI DSS) sets industry requirements
  for protecting card data. Collecting a value to process a payment
  gives no permission to retain it afterward.

A name can appear in all three settings. Look at what the record reveals,
who holds it and why it was collected before choosing a handling rule.

### Decide what policy must specify [coverage: LO-5.2.B, EK-5.2.B.1, EK-5.2.B.2]

“Protect the releases” gives a goal. Two written policies turn that goal
into decisions a team can check.

- The **cryptography policy** assigns approved algorithms to uses, sets
  lower and upper bounds on key sizes and tells staff how to generate and
  store keys. A reviewer can check whether a chosen file cipher and the
  place its key is kept both comply.
- The **web application security policy** says when to assess the release
  portal, which tools or assessment methods to use and how soon each risk
  level requires repair. For example, Pinecross might require assessment
  before every launch, immediate correction of high risks and correction
  of moderate risks within a month. These are local deadlines.

### Worked example · Why can Mira edit? [coverage: LO-5.2.C, EK-5.2.C.1, EK-5.2.C.2, EK-5.2.C.3, EK-5.2.C.4, EK-5.2.C.5, EK-5.2.C.7]

Write the request as a sentence. “Mira's account asks to edit a transcript.”
The account is the **subject**, editing is the **operation**, and the
transcript is the **object**. Authorization decides whether to allow that
combination. Here are four ways to decide, with the same person and file.

| Model | What decides this request? | What would change the answer? |
| --- | --- | --- |
| Role-based access control | The transcript editor role includes editing this collection. Mira has that role. | Removing the assignment removes this source of access across the collection. |
| Discretionary access control | The file's owner personally granted Mira write permission on this transcript. | The owner can withdraw that one grant. A system administrator can override the owner's choice. |
| Rule-based access control | A condition checked on every request permits edits only from the office during staffed hours. | Closing time can block even an assigned editor. Opening time alone grants no underlying right in this combined setup. |
| Mandatory access control | An external administrator assigns security levels to people and records. The system compares them using a centrally chosen policy. | A change to an assigned level can change the result. The file's owner cannot waive the policy. |

Test the distinction. At noon Mira changes jobs. Under the first arrangement,
removing the editor role ends her only editing right. Under the second,
the individual grant can survive the job change. A review of departing staff
must therefore check individual grants as well as roles.

**Common confusion.** A role groups rights by job. A rule evaluates
conditions at the time of a request. The framework treats these as separate
models even when a system combines them. **Least privilege** guides the
choice in all four. Give a proofreader permission to read the draft and
submit corrections if those tasks suffice. Direct editing of the signed
release would exceed the job.

### Read a confidentiality policy from the middle level [coverage: LO-5.2.C, EK-5.2.C.5, EK-5.2.C.6]

In Unit 5, MAC stands for **mandatory access control**. Unit 3 uses the same
letters in **media access control** addresses for network interfaces. Write
out the intended meaning.

Bell-LaPadula is a mandatory access control model for confidentiality,
associated with government and military settings. Imagine three levels,
ordered Public, Internal, Restricted. Place a staff member at Internal.
Consider the two confidentiality restrictions by themselves.

![An Internal subject may read Public and Internal records and write Internal and Restricted records. Reading Restricted and writing Public are blocked.](../assets/unit-5/levels.svg)

- The **simple security property** prevents reading above one's level.
  The staff member can read Public and Internal material. Reading the
  Restricted release would bring a secret down.
- The **star property** prevents writing below one's level. Writing to
  Internal or Restricted is compatible with this rule. Writing staff notes
  into a Public record could leak them to every visitor.

Remember **WURD**, “write up, read down.” Same-level operations pass both
tests. Other permissions can still block an operation. Notice that a clerk
might deposit a note at a higher level and be unable to read it back.

### Decode a file listing and change its permissions [coverage: LO-5.2.D, EK-5.2.D.1, EK-5.2.D.2, EK-5.2.D.3, EK-5.2.D.4, EK-5.2.D.5, EK-5.2.D.6, EK-5.2.D.7]

The Linux command `ls -l` prints a long listing. Mira sees this regular file
on `desk-01`.

```text
-rw-r----- 1 mvale editors 486 Jun 12 11:20 cuecard
```

The leading dash marks a regular file. Set it aside. The next nine places
are three groups of three. For an ordinary file with these basic permissions,
use the owner's group of bits if the requester owns the file. Otherwise use
the group bits for a member of the named group, and the last three bits for
everyone else. Do not add the rights of different classes together.

| Class | Positions | Calculation | Result |
| --- | --- | --- | --- |
| Owner, `mvale` | `rw-` | 4 + 2 = 6 | Can read and change the cue card |
| Group, editors | `r--` | 4 = 4 | Can read it |
| Others | `---` | 0 | No file rights |

Each position has a fixed meaning. Read is worth 4, write 2 and execute 1.
A dash contributes zero. On a program file, execute permits running the
binary. A cue card needs no execute permission. Directory permissions
have different meanings and fall outside this exercise.

![In -rwxr-x--- the leading dash marks a regular file. The owner has 7, the group has 5 and others have 0.](../assets/unit-5/permission-string.svg)

A numeric mode replaces all nine positions at once. Apply each row below
on its own to a compiled practice program named `sorter`. Before you look
at the last two columns, write the listing yourself.

| Command | Long listing | Who can run `sorter`? | Who can write to it? |
| --- | --- | --- | --- |
| `chmod 711 sorter` | `-rwx--x--x` | All three classes | The owner alone |
| `chmod 770 sorter` | `-rwxrwx---` | The owner and group members | The owner and group members |
| `chmod 466 sorter` | `-r--rw-rw-` | No one | Group members and others, but not the owner. The owner is held to the first triplet even when a later one grants more. |

In the last row the owner can still run `chmod` to restore writing, because
changing the mode is the owner's privilege rather than a write.

Now inspect a separate copy of the cue card. The trailing plus in
`ls -l` signals extra access information. Who else can read it?

```text
$ ls -l cuecard
-rw-r-----+ 1 mvale editors 486 Jun 12 11:20 cuecard
$ getfacl cuecard
# file: cuecard
# owner: mvale
# group: editors
user::rw-
group::r--
group:reviewers:r--
mask::r--
other::---
```

The access control list (ACL) reveals a second group, reviewers. Here
the middle triplet shows the mask, a ceiling on both groups' rights.
Both have read access. The empty others triplet alone could never tell
you which additional groups have entries.

**Worked example.** Set the whole mode to 640, add group writing for a
joint edit, then close editing while preserving group reading. Predict the
middle digit after each change. The practice copy starts empty. Here
`stat` displays just the symbolic mode with `%A` or the digits with `%a`.

```sh runnable
touch cuecard
chmod 640 cuecard
stat -c %A cuecard
chmod g+w cuecard
stat -c %a cuecard
chmod g-w cuecard
stat -c %A cuecard
```

```expected-output
-rw-r-----
660
-rw-r-----
```

Symbolic mode edits only the bits you name and leaves the rest alone.
Write three parts with no spaces between them. First come the classes:
`u` (owner), `g` (group), `o` (others) or `a` (all). Then `+` grants or
`-` revokes. Last come the letters `r`, `w` or `x`. Suppose a copy of
`sorter` was left at 666, so anyone could overwrite it. Take writing away
from everyone but the owner, then make the program runnable in two steps.
Which digits does each command leave unchanged?

```sh runnable
touch sorter
chmod 666 sorter
chmod go-w sorter
stat -c %A sorter
chmod u+x sorter
stat -c %a sorter
chmod a+x sorter
stat -c %a sorter
```

```expected-output
-rw-r--r--
744
755
```

Removing `w` from the group and others turns 666 into 644 and leaves the
owner's 6 alone. Granting `x` to the owner raises only the first digit.
Granting it to all classes then adds 1 to the two digits that lacked it.

**Key terms**

- **Compliance** means meeting applicable obligations. **Data classification**
  assigns a handling category. **Data labeling** marks a record with its handling category.
- **Data at rest** sit in storage. **Data in transit** travel between
  endpoints. **Data in use** are values a running program currently holds
  open to read, change or calculate with.
- **Personally identifiable information (PII)** can single out a person.
  The **Privacy Act of 1974** addresses federal handling of personal records.
  The **Children’s Online Privacy Protection Act of 1998** protects children
  under 13 in covered online collection.
- **Protected health information (PHI)** links someone to health, care or
  payment information in a covered setting. The **Health Insurance Portability and Accountability Act of 1996**
  is a US law that sets rules for protecting the privacy of protected health information.
- **Payment card information (PCI)** comprises details involved in a card
  payment. The **Payment Card Industry Data Security Standard (PCI DSS)**
  sets safeguards for handling card data.
- A **cryptography policy** sets permitted cryptographic uses and sizes.
  **Key management** covers generating and looking after keys. A **web application security policy**
  sets assessment and repair requirements.
- A **subject** requests an **operation**, an action on an **object**, the
  resource involved. **Authorization** decides whether a requested action is
  allowed.
- A **role** collects job rights. **Role-based access control (RBAC)** grants
  rights by assigning roles. **Rule-based access control (RuBAC)** checks conditions
  on a request.
- **Discretionary access control (DAC)** lets the owner choose grants. An
  **administrator** can manage the system. An administrator with overriding
  authority is a **super user**.
- **Mandatory access control (MAC)** enforces assigned security levels. **Subject level**
  ranks the requester and **object level** ranks the resource.
- **Bell-LaPadula** limits information flow for confidentiality. The Bell-LaPadula
  **simple security property** bars reading up. The Bell-LaPadula **star property**,
  also called the `* (Star) Security Property`, bars writing down. **WURD** recalls
  the directions Bell-LaPadula permits, **write up, read down**.
- **Least privilege** limits authority to what the work requires.
- A file's **owner** is the account holding the file. The **group** is the set
  of users associated with a file for permission checks. **Others** are
  users who neither own the file nor belong to its group.
- **rwx** gives the order of the read, write and execute positions in a
  permission string. **r = read** contents, **w = write**
  changes, **x = execute** a program. An **access control list (ACL)** specifies which actions are permitted or denied for a resource or network connection. It
  can record additional grants.
- **chmod** changes permissions. The chmod **numeric method** sets bit totals
  per class. **Symbolic mode** adds or removes specified rights.

**Check yourself**

1. A release is sent to a tablet and then displayed. Which safeguard
   addresses interception and which addresses unauthorized viewing on screen?
2. A clerk loses a job assignment but keeps permission from a file's owner.
   Which two models explain the different outcomes?
3. Can an Internal subject read Restricted material or write a Public
   summary under the two Bell-LaPadula restrictions? Give each reason.
4. Someone accidentally sets `cuecard` to `750`. Remove group execute alone.
   Write the symbolic command and give the final digits.
5. The mode now has a trailing plus. What would you inspect before
   promising that only the owner can write?

**Answers and feedback**

1. Encrypt the transfer for data in transit. Restrict who can open the
   record on the tablet for data in use. The screen shows readable content.
2. Role-based access control ties one right to the job. Discretionary
   access control lets the owner's separate grant persist.
3. Both actions are barred. Reading up violates the simple security
   property and writing down violates the star property.
4. `chmod g-x cuecard` gives `740`. Only the middle digit changes, from
   read plus execute (5) to read alone (4). The owner still has execute
   permission. A separate `chmod a-x cuecard` would restore `640`.
5. Inspect the ACL with `getfacl cuecard`. Check named entries and the mask.
   If the mode is still 740, the read-only mask rules out effective write
   access through those entries. The plus alone identifies no extra writer.

## 5.3 Protecting Stored Data with Cryptography [coverage: LO-5.3.A, LO-5.3.B]

### What would someone find on the drive? [coverage: LO-5.3.A, EK-5.3.A.1, EK-5.3.A.2, EK-5.3.A.3, EK-5.3.A.4]

Mira needs to carry an unreleased audio file between two library rooms.
Suppose she puts a copy on a removable drive and drops it in a hallway.
A finder can examine every stored byte. The goal is to keep the interview
confidential even in that situation. **Cryptography** uses mathematical
methods to protect information. Here Mira uses encryption for secrecy.

Start with the original, called **plaintext**. A recording counts as
plaintext even though opening its raw bytes in a text editor would look
like nonsense. Anyone with an ordinary audio player can understand it.
Encryption takes the original bytes and a key, runs a specified calculation
and produces **ciphertext**. A player can no longer recover the interview
from those bytes alone. Decryption uses the appropriate key to recover the
original bytes, including silences, background sounds and all.

The algorithm describes the calculation. The key selects the particular
transformation applied to this copy. Many people can know the algorithm.
The protection depends on keeping the necessary secret key out of the
finder's hands. Renaming an audio file or hiding its icon would leave the
playable bytes available to anyone who recognizes the format.

How many keys could the algorithm use? A bit has two possible values.
With two bits the choices are `00`, `01`, `10` and `11`. Appending one bit
doubles the possibilities because each old choice can end in either 0 or 1.
With uniformly chosen keys, a larger keyspace means more guesses on
average. A predictable password can still leave someone with far fewer
plausible starting points.

Two arrangements solve different sharing problems.

| Arrangement | What encrypts? | What recovers the recording? | What must Mira plan? |
| --- | --- | --- | --- |
| Symmetric encryption | A secret key | The same secret key | Keep it available in the second room and away from the drive's finder. |
| Asymmetric encryption for a recipient | The recipient's public key | The matching private key | Identify the right public key. Only the recipient needs the private part. |

For this trip Mira will both save and open the file. She can keep a single
secret under her control throughout. That makes symmetric encryption a
natural fit. If a different person needs the original, a shared secret must
reach that person securely. Putting it in a note on the same drive would
give the finder both pieces.

### Count blocks and key bits separately [coverage: LO-5.3.A, EK-5.3.A.5, LO-5.3.B, EK-5.3.B.1, EK-5.3.B.2]

A **block cipher** processes one fixed-width group of bits at a time,
producing an output block of the same width. A **stream cipher** works
through successive units, such as bits or bytes, as the data arrive.
This distinction describes how data are processed. The symmetric versus
asymmetric distinction describes which keys are needed.

The Advanced Encryption Standard (AES) is a symmetric block cipher.
Its input is binary, so the same algorithm can protect text, images or
sound. AES can protect stored files, Wi-Fi traffic and data carried in
browser sessions. Some processors have instructions that speed up the
work.

**Worked example.** The library's recorder produces a test fragment of 48
bytes. A byte is eight bits. An AES block holds 128 bits, so each block
takes 128 ÷ 8 = 16 bytes. Draw a boundary after every 16 bytes of input.

| Key choice | Input bytes in the first block | Second block | Third block | Secret key length |
| --- | --- | --- | --- | --- |
| AES-128 | 1–16 | 17–32 | 33–48 | 128 bits |
| AES-256 | 1–16 | 17–32 | 33–48 | 256 bits |

Both choices cover the same three blocks of original data. The larger
key raises resistance to exhaustive guessing and can require more work
during encryption and decryption. File tools may add information or fill
out blocks, so this calculation alone cannot predict the size of a saved
encrypted file.

**Common confusion.** The 128 in AES-128 describes the key. Its equality
to the block width is a coincidence of this choice. Switching to AES-256
changes the key width while the data still enter in 16-byte blocks.

### Worked example · Recover a disposable file [coverage: LO-5.3.B, EK-5.3.B.3, EK-5.3.B.4]

A graphical tool such as AES Crypt can perform file encryption. Browser
tools also exist. Keep sensitive files and secrets away from unfamiliar
web services. Here we use the local OpenSSL command-line tool with
invented data.

Trace the course notation on paper. Which file connects the two lines?

```text
openssl enc -aes-128-cbc -e -in soundclip -k PracticeOnly5 -out sealedclip
openssl enc -aes-128-cbc -d -in sealedclip -k PracticeOnly5 -out checkclip
```

The first line writes `sealedclip`, and the second line reads it back.
Recovery goes to a third name, `checkclip`, so `soundclip` is still there
to compare against. `-k PracticeOnly5` passes a throwaway password. OpenSSL
may warn that this form derives the key in an outdated way, and spelling
the password differently would not change that.

The practice run below keeps the same three file names and the same
password. It writes the password as `-pass pass:PracticeOnly5` and adds
`-pbkdf2` in both directions to choose a newer derivation. Its first line
makes the sample recording.

```sh runnable
openssl rand -out soundclip 48
openssl enc -aes-128-cbc -e -pbkdf2 -pass pass:PracticeOnly5 -in soundclip -out sealedclip
openssl enc -aes-128-cbc -d -pbkdf2 -pass pass:PracticeOnly5 -in sealedclip -out checkclip
stat -c %s soundclip checkclip
```

```expected-output
48
48
```

1. The first command creates 48 random practice bytes to stand in for the
   sound fragment. Each run gets different data.
2. The `enc` command selects file encryption operations. The flag
   `-aes-128-cbc` chooses the cipher and its mode of operation. Use the
   same selection in both directions. The flag `-e` encrypts and `-d`
   decrypts.
3. The word after `pass:` supplies a practice password. OpenSSL derives
   the key from that password using the method selected by `-pbkdf2`.
   Use the same password and matching settings for recovery.
   A password printed on a command line can be visible to others or saved
   in history. Use only the throwaway value here.
4. The options `-in` and `-out` name the source and destination of each
   step. The final command prints the byte counts of the original and
   recovered copies.

Make the smallest claim the output supports. Recovery completed and the
two lengths agree. Two different 48-byte recordings could also have equal
lengths. In that same folder run `sha256sum soundclip checkclip` to compare
the contents. Here is one run. Each long value is a digest, a summary
calculated from the file's bytes. Topic 5.6 explains how to use it.

```text
73ac827c2e8fd2980db2d7b38738ec7c20943d7393d37a211bd701cc0e1cf00c  soundclip
73ac827c2e8fd2980db2d7b38738ec7c20943d7393d37a211bd701cc0e1cf00c  checkclip
```

Your random input will give you different numbers. Compare the two
digests from your own run. A match gives strong evidence of recovery.

Return to the lost drive. After this exercise the folder holds two
readable copies. If Mira copied the whole folder onto the drive, anyone
could listen to either one. Transfer only the encrypted copy, keep the
secret separate and confirm recovery in a protected location. Encryption
is a preventative control for confidentiality here. It also leaves the
question of unauthorized modification to a separate integrity check.

**Key terms**

- **Plaintext** is the original usable data. **Ciphertext** is the protected
  result of encryption. **Encryption** turns plaintext into ciphertext and **decryption** restores the plaintext.
- An **encryption algorithm** gives the procedure for turning plaintext into ciphertext. A **key** is a value that controls how a cryptographic algorithm transforms data. The **keyspace** contains the possible keys at the
  chosen size.
- With **symmetric encryption**, one secret key shared by both sides locks
  the data and later unlocks it.
  **Asymmetric encryption** uses a related key pair.
- A **block cipher** transforms fixed-width groups. A **stream cipher**
  processes a succession of small units.
- The **Advanced Encryption Standard (AES)** is a symmetric cipher with
  a 128-bit **block size**, the data width per block. **Key length** counts
  the bits in the key.
- **OpenSSL** is a command-line cryptography toolkit. **AES Crypt** is a file
  encryption application. **AES-128-CBC** specifies AES with a 128-bit key and
  the CBC mode of operation.

**Check yourself**

1. A 64-byte input is processed with AES-256. How many complete blocks
   of original data are there, and how long is the key?
2. Mira has `sealedclip` and the correct practice password. Write the
   recovery command that creates `checkclip`.
3. A finder sees both `sealedclip` and `checkclip` on a lost drive. What
   went wrong even if the secret stayed safe?
4. Both sizes print as 48. Which second check would give much stronger
   evidence of recovery, and which two files should it use?

**Answers and feedback**

1. Four blocks, since 64 ÷ 16 = 4. The key has 256 bits. The block width
   remains 128 bits.
2. `openssl enc -aes-128-cbc -d -pbkdf2 -pass pass:PracticeOnly5 -in sealedclip -out checkclip`.
   The encrypted file is the input to the reverse operation.
3. The recovered file exposes the original bytes directly. The finder
   needs no key to open that copy.
4. Compare SHA-256 digests of `soundclip` and `checkclip`. The encrypted
   copy represents different bytes, so comparing it to the original would
   test the wrong pair.

## 5.4 Asymmetric Cryptography [coverage: LO-5.4.A, LO-5.4.B, LO-5.4.C]

### Start with the person who must open the message [coverage: LO-5.4.A, EK-5.4.A.1, EK-5.4.A.2, EK-5.4.A.3, EK-5.4.A.4]

A speaker wants to send a short, private pickup code to Mira Vale at
Pinecross Library. They have no shared password. If they sent a new
password beside a symmetrically encrypted message, anyone who intercepted
both could read the code. Public-key encryption lets them start without
having arranged a common secret.

Work backward from the last step. Mira must recover the code, so she must
hold the private key. That determines whose public key the speaker needs.

![The sender obtains the recipient's public key, encrypts the message and sends ciphertext. The recipient keeps the paired private key for decryption.](../assets/unit-5/public-key-flow.svg)

1. **Prepare.** Mira generates a linked pair of keys together. She guards
   the private part and makes the public part available to speakers.
2. **Address.** The speaker gets a trusted copy of Mira's public key.
   If the speaker used a stranger's key, the stranger would be able to
   recover the message with the matching private key.
3. **Send.** The speaker encrypts the pickup code using Mira's public key.
   The resulting ciphertext can cross a channel other people can observe.
4. **Recover.** Mira uses the corresponding private key to recover the
   code. Having the published key and a copy of the ciphertext does not
   give another listener the secret needed for this step.

The framework pictures the keys as equal-length binary values with inverse
operations. In that simplified picture, either transformation can be undone
with its partner. Use that picture to remember the pairing. Actual public
and private key files may store different amounts of information. For
confidentiality the direction matters. An operation that anyone with the published part could
reverse would offer no secrecy.

**Worked example.** Now Mira must return a private collection number.
Keep track of who needs to read each message.

| Message | Recipient | Key the sender uses | Key that can recover the contents |
| --- | --- | --- | --- |
| Pickup code going to the library | Mira | Mira's public key | Mira's private key |
| Collection number going back | Speaker | Speaker's public key | Speaker's private key |

Changing direction changes the recipient. The speaker needs a pair for
the reply even though the speaker needed no private key to send the first
message. Each party keeps its own private key.

What if someone copies Mira's private key? Messages protected under the
old public key may be exposed, including saved ciphertext. Retire the
compromised pair, generate a fresh one and make sure senders use the new
public part. If the private part is destroyed, a new pair allows future
exchanges but cannot recover old messages. Treat theft, exposure and damage
as reasons to replace the pair.

### Reason about the cost of guessing [coverage: LO-5.4.B, EK-5.4.B.1, EK-5.4.B.2, EK-5.4.B.3, EK-5.4.B.4, EK-5.4.B.5]

For an idealized secret of `n` independent bits, each with two equally
likely values, there are `2^n` candidates. Imagine listing the candidates
in a random order and checking each once. Sometimes the correct one is
near the top and sometimes it is near the bottom. Use half the space,
`2^(n-1)`, as the framework's estimate of the average work. Read the
exponent as “n minus one.” The worst case takes the entire list.

| Illustrative secret | Possible values | Approximate average checks |
| --- | --- | --- |
| 8 bits | 256 | 128 |
| 9 bits | 512 | 256 |
| 12 bits | 4,096 | 2,048 |

Four extra bits multiply the count by 2 × 2 × 2 × 2 = 16. The table uses
tiny numbers to show the calculation. They would make poor real keys.
At twice the checking speed, the same amount of work would take half as
long. As machines speed up, published minimum key sizes are raised from
time to time, for shared-key ciphers such as AES and for key-pair systems
such as RSA alike. Longer keys can increase work for authorized encryption
and decryption too.

**Common confusion.** Compare bit counts within one algorithm. AES-256
offers a larger keyspace than AES-128. Within RSA, 4,096-bit keys generally
provide more resistance than 2,048-bit keys. It does not follow that RSA
with a 2,048-bit key offers eight times the protection of AES-256. The
algorithms rely on different mathematical problems. The little binary
table cannot tell you the work needed to break RSA.

### Worked example · Follow a small file through RSA [coverage: LO-5.4.C, EK-5.4.C.1, EK-5.4.C.2, EK-5.4.C.3]

RSA and elliptic curve cryptography (ECC) are asymmetric families. You
may encounter them in digital signatures and certificates. A signature
helps a recipient check who signed data and whether the data changed.
A certificate supports trust in the association between a public key and
an identity. That association matters at the moment a speaker chooses
Mira's key.

For a local demonstration, use OpenSSL. Graphical applications such as
RSA Encryption Tool and web-based tools also exist. Keep private keys
under the recipient's control. The exercise plays both parts in one
temporary folder so you can see the handoff. Use disposable keys only.
Direct RSA encryption has a size limit, so the practice file contains a
short random token. A long recording would need a different arrangement.

First trace the course commands on paper. Think of the first, second
and fourth lines as Mira's work and the third as the speaker's.

```text
openssl genrsa -out deskpair.pem 2048
openssl rsa -pubout -in deskpair.pem -outform PEM -out deskshare.pem
openssl pkeyutl -encrypt -pubin -inkey deskshare.pem -in pickup -out wrapped
openssl pkeyutl -decrypt -inkey deskpair.pem -in wrapped -out unwrapped
```

Mira keeps `deskpair.pem` and hands out `deskshare.pem`. The practice run
repeats the same four steps with the same names minus the `.pem` endings.
It also leaves out `-outform PEM`, because PEM is already the default.

```sh runnable
openssl rand -out pickup 12
openssl genrsa -out deskpair 2048
openssl rsa -pubout -in deskpair -out deskshare
openssl pkeyutl -encrypt -pubin -inkey deskshare -in pickup -out wrapped
openssl pkeyutl -decrypt -inkey deskpair -in wrapped -out unwrapped
stat -c %s pickup wrapped unwrapped
```

```expected-output
12
256
12
```

Read the commands by tracing files. The key file after `-inkey` and the
data file after `-in` play different roles.

| Step | What the command produces | Who should have it? |
| --- | --- | --- |
| `rand` | Twelve dummy bytes in `pickup` | The speaker starts with this stand-in for the code. |
| `genrsa` | A 2,048-bit RSA private key containing the information needed to export its public part, in `deskpair` | Mira keeps this private. |
| `rsa -pubout` | The public portion in `deskshare`, in the default PEM text format | Speakers can receive this file. |
| `pkeyutl -encrypt` | Ciphertext in `wrapped` | The speaker sends this to Mira. |
| `pkeyutl -decrypt` | Recovered bytes in `unwrapped` | Mira reads these privately. |

The option `-pubin` tells the encryption command to expect a public key
file. The speaker must still verify whose key it is. Decryption uses
the private file. The encrypted token occupies 256
bytes in this example because 2,048 bits divided by eight gives 256 bytes.
The two 12-byte counts are consistent with recovery. Run
`sha256sum pickup unwrapped` in the same folder. As with AES, look for
a match within your own run. Here is one example.

```text
87d6fa012efd5d32e24cb14a4dfccbfb055e6be49270954bab7a2864a6fb78ce  pickup
87d6fa012efd5d32e24cb14a4dfccbfb055e6be49270954bab7a2864a6fb78ce  unwrapped
```

A useful check on your understanding is to draw a line between sender and
recipient. Only the exported public part has to go out from Mira for this
first message. Only the ciphertext has to come back. If your drawing sends
the private key across the line, revisit who needs to open the message.

**Key terms**

- **Asymmetric encryption** uses a related **key pair**. In **public-key encryption**
  for confidentiality, a sender uses the recipient's shareable **public key**.
  In public-key encryption, the recipient recovers the data with the secret
  **private key**.
- **Key length** counts the bits in the key. The **keyspace** contains the
  possible keys at the chosen size. **Brute force** tries candidate values
  exhaustively. `2^(n-1) expected guesses` is the course estimate for reaching
  a uniformly placed secret about halfway through a list of `2^n`
  possibilities.
- The **Advanced Encryption Standard (AES)** is a symmetric cipher with a 128-bit block size, the data width per block. AES uses a shared secret key. **RSA** and **ECC** (elliptic curve cryptography)
  are families using paired keys.
- A **digital signature** provides evidence about the signer and integrity
  of signed data. A **digital certificate** connects a key with an identity.
- **OpenSSL** is a command-line cryptography toolkit. **RSA Encryption Tool**
  is an application for RSA operations. **PEM** is a text format for
  storing material such as keys. Public and private material can both
  appear in it.

**Check yourself**

1. A visitor wants a private reply from Mira. Which key should the visitor
   give her, and which key should stay with the visitor?
2. A binary secret grows from 10 to 13 bits. By what factor does the
   average work in the table's model increase?
3. A staff member suggests sending `deskpair` to the speaker because
   “it has both parts.” Which command produces a suitable alternative?
4. A flood destroys the sole copy of Mira's private key. How does generating
   a new pair affect yesterday's unread ciphertext and tomorrow's exchange?

**Answers and feedback**

1. Share the visitor's public key. Keep the visitor's private key to
   recover the reply. The visitor is the recipient this time.
2. Eightfold. The estimates rise from `2^9` to `2^12`, three doublings.
3. `openssl rsa -pubout -in deskpair -out deskshare` exports the public
   part. Sharing the entire private file would also give away the means
   to recover incoming messages.
4. Yesterday's message is unrecoverable without the lost private key. Tomorrow's
   sender can use the new public key once it is available and trusted.

## 5.5 Protecting Applications [coverage: LO-5.5.A, LO-5.5.B]

### Inspect the first five minutes of use [coverage: LO-5.5.A, EK-5.5.A.1, EK-5.5.A.2, EK-5.5.A.3]

The library replaces its oral history portal. Mira signs in to a fresh
installation, uploads a practice recording and leaves every setting alone.
A visitor can already play it. The portal has a privacy switch, but the
speaker expected an editor to review the recording before publication.
Who should have prevented this surprise?

**Secure by design** starts with the decisions made while planning and
building the product. If publication requires a release, the product team
can model an interview as a private draft until a reviewer records approval.
Every way to play a recording should consult that decision. This includes
a direct link someone saved last week, the search page and a player
embedded in another page.

Follow the requirement through development.

1. During planning, name the people who could be hurt by early publication
   and the action that must require approval.
2. During implementation, make the service that supplies audio check the
   recording's release state. A missing state should leave the draft
   private. Hiding the play button changes only one screen.
3. During testing, try the permitted and refused cases with dummy data.
   An editor should be able to review a draft. A visitor should be refused
   until the release is recorded. Withdrawing approval should stop future
   playback requests through old links too.
4. After a change, repeat these checks. A newly added preview player
   could otherwise bypass the original decision.

**Secure by default** asks what protection a customer gets before changing
anything. A new recording should begin private and public sharing should
require an intentional choice by someone authorized to make it. A setting
that a customer could enable after reading instructions is only an available
feature. The visitor's successful playback in the opening incident is
evidence about the shipping configuration.

A vendor's responsibilities extend beyond code. Taking responsibility for
customer outcomes means finding and fixing the source of repeated exposure
across installations. Radical transparency and accountability mean promptly
explaining what went wrong, who may be affected, what customers can do now
and when to expect further news. Leadership makes this feasible by naming
someone with authority over releases and giving a team the time and means
to investigate, repair and retest. A timeline of public notices gives
evidence about communication. A record of who can halt an unsafe release
gives evidence about leadership.

**Common confusion.** A design decision governs how the system enforces a
restriction. A default chooses the initial state. A product can check its
sharing flag carefully on every request and still start every recording
public. It can also start every recording private yet forget to check the
flag when generating previews. Look for both kinds of evidence.

### Decide what each field can mean [coverage: LO-5.5.B, EK-5.5.B.1, EK-5.5.B.2]

The release form has a recording number, a title and an optional comment.
A person sees three boxes. Software receives three values that could later
appear in a database query, a page or a file lookup. Before accepting a
value, specify the shape of valid data and how it will be used.

Consider the title `A Sailor's Map`. The single quote belongs to the title.
In some languages quotes mark where a text value begins or ends. If a
program constructs an instruction by wrapping a typed value in quotes, a
quote inside the value could disturb that boundary. A double quote can
serve a similar purpose in other contexts. A semicolon can separate
statements. The course calls punctuation with these special roles
**control characters**. Elsewhere in computing the term can refer to
nonprinting characters, such as a tab. Here the important issue is how
the next piece of software will interpret the character.

Use three questions when reading an input requirement.

- **What belongs here?** Specify the type, permitted length or range and
  any allowed choices. A quantity of copies might have to be a whole number
  from 1 through 5. Even a perfectly formed 6 would fail.
- **Can the program safely correct this entry?** Sanitization removes or
  changes unwanted material and uses the resulting value. Rejection
  refuses the entry and asks for a new one. If cleaning could change which
  recording the speaker meant, reject the entry.
- **What will receive the value?** Check on the server before using it.
  A browser hint can help a person enter data, but a request may arrive
  without that browser check. Keep data separate from instructions even
  after it passes validation.

### Worked example · Review a batch of release slips [coverage: LO-5.5.B, EK-5.5.B.1, EK-5.5.B.2]

The library accepts a four-digit recording identifier, including leading
zeros. Staff have agreed that spaces at the two ends are accidental and
can be removed. No internal punctuation is permitted. A title may contain
ordinary punctuation and must be displayed as plain text. Mira reviews the
following trial results on `desk-01`.

| Field and submission | Decision | Value used and reason |
| --- | --- | --- |
| Identifier with a space on either side of `0042` | Sanitize, then validate | Trimming leaves four digits. Keep `0042` including both zeros. |
| Identifier `00-42` | Reject | An internal dash violates the rule. The policy gives no permission to guess a different spelling. |
| Identifier `42` | Reject | Two digits fail the length check even though they form a number. |
| Title `A Sailor's Map` | Accept as data | Preserve the apostrophe in the stored name. Treat the whole title as text when displayed. |

Follow the first row one step further. Suppose `0042` exists but belongs
to a different speaker. The entry is valid in form. A separate authorization
check must still refuse an attempted change to another person's release.
Correctly formed data can describe an action the requester may not take.

Now trace the same form to three destinations.

| Destination | Risk when data acquire unintended meaning | Protective design |
| --- | --- | --- |
| Database search | SQL injection could change which records the query selects. | The application sends a fixed query and binds the identifier as a separate parameter. The database executes the query. |
| Visitor page | XSS could make a browser run a comment as script. | Render comments as text, encoding special characters for the page context. |
| Audio storage | Directory traversal could take a lookup outside the collection. | Map approved identifiers to permitted recordings on the server. Keep the resolved location inside the collection. |

A blanket ban on apostrophes would damage genuine titles. It would also
leave the storage decision unanswered. Choose field checks that preserve
the author's meaning, then protect the place where the value will be used.
Check that the cleaned result still satisfies the field rule. A field
containing just spaces could become empty after trimming. Even an
encrypted database needs these safeguards. Once the application has
access, the database can return readable results to its queries.

**Key terms**

- **Secure by design** builds safeguards into product decisions, development
  and continuing maintenance. **Secure by default** makes protection active
  at first use.
- A **control character** here is a symbol with a special role in the
  receiving language. A **single quote** (`'`) or **double quote** (`"`)
  may bound text. A **semicolon** (`;`) may mark a statement boundary.
- **Input validation** tests a value against its requirements.
  **Input sanitization** cleans a value for use. Rejection returns it for
  correction instead.
- **SQL injection** changes database instructions through input. **XSS** lets
  unwanted script run in a visitor's browser. **Directory traversal** lets a
  file request escape its permitted area.

**Check yourself**

1. Every new recording starts private, yet an old preview link plays it
   for a visitor. Which observation bears on the default and which on
   the design?
2. A form silently discards all letters from the identifier `0B42`.
   Under the trial rules, what should the service do and why?
3. A developer proposes deleting all apostrophes from interview titles.
   What legitimate data would change? How could the application protect
   both its database operation and the displayed title?
4. A vendor appoints a release lead but waits months to tell customers
   about a known exposure. Which responsibility has evidence in its favor,
   and which needs attention?

**Answers and feedback**

1. Starting private is a protective default. Playback through the old
   link exposes a design gap because the preview path failed to enforce
   the release decision.
2. Reject and request a corrected identifier. Only outer spaces may be
   trimmed. Removing the letter would also leave just three digits.
3. `A Sailor's Map` would lose its apostrophe. Pass the intact title as a
   separate database value and render it as plain text in the page.
4. The appointment shows designated leadership. The long silence conflicts
   with prompt, transparent communication about customer risk.

## 5.6 Detecting Attacks on Data and Applications [coverage: LO-5.6.A, LO-5.6.B, LO-5.6.C, LO-5.6.D, LO-5.6.E]

### Reconstruct a night at the library [coverage: LO-5.6.A, EK-5.6.A.1, EK-5.6.A.2, EK-5.6.A.3, LO-5.6.C, EK-5.6.C.1, EK-5.6.C.2, EK-5.6.C.3]

At opening time, every recording still plays. Could someone have taken
a copy overnight? Think about what each source of evidence measures.
An audit log records actions. A decoy can signal unusual interest. A
hash comparison can reveal a change to the data.

**Worked example.** Mira normally uses `desk-01` in the library from
09:00 to 17:00. Her account handles current recordings, rarely opens old
release forms and has no task involving payment records. The library has
planted a decoy that looks like a collection of card records but contains
only invented data. The audit service reports successful operations in
local time.

| Row | Time | Account | Device and location | Operation |
| --- | --- | --- | --- | --- |
| 1 | 16:48 | `mvale` | `desk-01`, library | Opened today's recording |
| 2 | 02:13 next day | `mvale` | Tablet, off site | Copied old release forms |
| 3 | 02:14 | `mvale` | Tablet, off site | Opened the payment decoy |
| 4 | 02:16 | `mvale` | Tablet, off site | Moved the copied forms to an export queue |

Read across a row before comparing rows. Row 1 fits the established
pattern. In row 2 the hour, location, device type and choice of records
all depart from it. Row 3 adds a reason for immediate investigation.
A decoy file is meant to have no ordinary readers. This unit calls it
a **honeypot**. The broader term can also describe a whole decoy system.
In row 4 a move toward export raises the stakes. The row still leaves
actual delivery outside the library unconfirmed.

Accounting associates activities such as opens, copies, moves and deletions
with an account and time. Report the account name precisely. The rows
alone cannot establish who was holding the tablet. An approved overnight
project might explain part of the activity. Check the work schedule and
transfer records before deciding what happened.

A real-time alert can prompt staff to check the account as soon as the
decoy opens. Automated log analysis could also flag the unusual combination
in row 2 within seconds. During a scheduled review the next morning, an
analyst can trace the account's activity before and after the alert and
compare it with approved work. Both methods can miss events that were
never logged or whose records are incomplete. Reviewers can also overlook
a recorded clue.

### Choose monitoring for the harm you care about [coverage: LO-5.6.B, EK-5.6.B.1, EK-5.6.B.2, EK-5.6.B.3, LO-5.6.C, EK-5.6.C.2, EK-5.6.C.3]

A public catalog can be critical because a day offline stops lending.
A signed release can be sensitive because disclosure hurts a speaker,
even if the library could operate without it for a day. Valuable or
sensitive targets can attract extra attention. Prioritize monitoring by
both exposure and consequence. Private, education, healthcare and financial
records may also have distinct monitoring obligations. Check applicable
requirements before trading one control for a cheaper one.

| Need | Reasonable choice | Blind spot or cost |
| --- | --- | --- |
| Spot changes to a rarely updated public index | Compare a saved digest with a fresh one each morning at low cost. | A read-only copy leaves the digest unchanged. An edit reversed before morning could also escape notice. |
| Notice browsing of records no one should use | Place an inexpensive decoy with an alert on access. | A visitor who touches only real records never triggers it. |
| Watch sensitive transfers across departments | A data loss prevention service can monitor access, use and movement and may alert during a transfer. | A third-party service costs more and needs coverage of the relevant devices and channels. |

If the library can monitor only one export queue in real time, choose
signed releases over published transcripts. Both queues move files,
but catching a private release before it leaves could prevent disclosure.

A missed attack is a **false negative**. For the overnight copy, a quiet
hash check is quite predictable. A digest measures file contents. To learn
whether data moved, seek the copy and transfer events. Conversely, a decoy
hit deserves investigation even if a routine indexing process later turns
out to have opened it.

### Worked example · Compare a trusted digest with a fresh reading [coverage: LO-5.6.D, EK-5.6.D.1, EK-5.6.D.2, EK-5.6.D.3]

A hash function calculates a short value called a digest from the bytes
of a file. With a given algorithm, identical inputs give identical
outputs. SHA-256 produces 256 bits, written as 64 hexadecimal characters,
whether the input is empty or an hour of audio. A hexadecimal character
represents four bits. MD5 and SHA-1 are deprecated for secure use.

Choose a tool available in the stated environment. These three forms
request the same algorithm on a file named `shelfmark`.

| Environment | Command | Where to look |
| --- | --- | --- |
| PowerShell | `Get-FileHash shelfmark -Algorithm SHA256` | Hash column |
| Bash with the checksum utility | `sha256sum shelfmark` | Digest before the file name |
| Zsh with the checksum utility | `shasum -a 256 shelfmark` | Digest before the file name |

These are common pairings. Installed utilities determine which commands
a shell can run. Dedicated programs and websites can calculate digests
too. Use a local tool for private files.

Try both utilities on an empty file. Predict which part of the output
will change when Mira takes away group reading.

```sh runnable
touch shelfmark
chmod 640 shelfmark
stat -c %a shelfmark
sha256sum shelfmark
chmod 600 shelfmark
stat -c %a shelfmark
shasum -a 256 shelfmark
```

```expected-output
640
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  shelfmark
600
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  shelfmark
```

The mode changed from 640 to 600. The digest stayed the same because
the file still holds zero bytes. To detect permission changes, monitor
the mode or the events that change it.

Now compare two recorded readings from a library shelf label. At
10:00 Mira approves the text `Aisle 7` followed by a single line feed.
She saves its SHA-256 digest in a separately protected record. At 11:00
the file reads `Aisle 8` followed by the same line feed. The first row
below is the trusted baseline and the second is the new reading.

```text
shelfmark - 53593e0400e0eb05d301f08f1f19960a21ee14cb0c9ee411946453ff82d829bd
shelfmark - dee22250e65db9da265dfe99c479310290540248f7f059aaa9b4ac04c8a49ff9
```

Check that the file and algorithm agree, then compare the full digests.
Here the first character already differs. The bytes changed between
readings even though the file length stayed the same. A person authorized
to move a collection could have corrected the location. Consult the edit
history to decide whether to treat this as an incident. A baseline that
any editor could silently replace would weaken the whole comparison.

**Common confusion.** A mismatch establishes a content change. It leaves
the cause open. A match provides strong evidence of equal contents at the
two readings. It leaves intervening reads, copies and temporary changes
unresolved. Hashing is an integrity check. Encryption addresses secrecy.

### Read an application alert without overstating it [coverage: LO-5.6.E, EK-5.6.E.1, EK-5.6.E.2, EK-5.6.E.3, EK-5.6.E.4]

Mira reviews this excerpt from the catalog's request log. The number
field takes four digits, a caption takes plain text and a cover needs
a picture identifier. The gateway rejects requests over 4,096 bytes.
Paths and fields are URL-decoded for readability. Brackets mark excerpts
or a list of detected tokens. Lengths are byte counts from the original
request. Read the results at the right before deciding what happened.

```text
A 11:10 GET  /record  field=number tokens=[', WHERE, OR, 1=1, --] rejected
B 11:12 POST /caption field=caption excerpt=[<script>]            rejected
C 11:14 GET  /catalog request=9200 cookie=8700                   gateway-block
D 11:16 GET  /cover/../[omitted]                                 refused
E 11:18 GET  /search  field=title value=[FROM THE PIER]          accepted
```

| Row | Interpretation | Limit or follow-up |
| --- | --- | --- |
| A | A quote and query terms in a number suggest SQL injection. | The token list alone cannot show what the database executed. |
| B | Script markup in a caption suggests XSS. | Check whether the site stored or displayed anything. A rejection gives no evidence of browser execution. |
| C | The cookie alone exceeds the whole request limit. A buffer overflow attempt is possible. | Compare URL, query string, cookie and total lengths. The gateway block gives no evidence of a write beyond memory bounds. |
| D | A parent segment in the GET path suggests directory traversal. | Check the resolved file location and access result. A path supplied after `?` would be in the query string. |
| E | The words make sense as a title. | Check how the application handled the value if other evidence suggests misuse. |

The framework uses capitalized SQL keywords as clues. SQL keywords are
case-insensitive. Row E shows the other problem with
relying on capitalization. An ordinary title contains a word that also
appears in queries. Field expectations and neighboring symbols matter.

A concise report could read, “At 11:10 row A shows a quote and a query
keyword in a digits-only identifier. Suspect an SQL injection attempt.
The application rejected the entry. Check database activity at that
time for unexpected reads or changes.” Include the time, location of the
clue, possible mechanism, observed result and next evidence needed.

**Key terms**

- **Accounting** traces activity to accounts and times. An **audit log**
  is the recorded history of activity that accounting traces. A **honeypot** is a monitored decoy.
- A **hash** is a content digest. **Integrity** keeps information accurate and
  trustworthy. **File integrity** concerns whether a file remains as intended.
- **Data loss prevention (DLP)** monitors and can restrict sensitive data use
  and movement. **Criticality** measures dependence on an asset.
  **Sensitivity** concerns harm from exposure. **Data classification** assigns
  a handling category.
- **Automated log analysis** uses software to recognize events. **Real-time
  detection** flags activity as it happens. **Retrospective analysis**
  examines past evidence. A **false negative** misses an actual threat.
- **SHA-256** yields a fixed 256-bit digest. **PowerShell**, **Bash** and
  **Zsh** are command shells in which a suitable hashing tool can run.
- **SQL injection** changes database instructions through input. A **single
  quote** (`'`) or **double quote** (`"`) may bound text. In `OR 1=1`, the
  equality is always true if the database evaluates it as a condition. `--`
  can mark a comment in SQL. These are review clues when unexpected in a data
  field.
- **Capitalized SQL keywords** are visual cues to investigate. `WHERE`
  introduces a filter, `IN` can test membership and `FROM` identifies
  a data source in a query.
- **XSS** lets unwanted script run in a visitor's browser. `<script>` begins a
  script element. A **buffer overflow** writes beyond a memory boundary.
- **HTTP GET** requests a resource. `../` indicates a parent directory, a
  possible sign of directory traversal beyond the allowed location.
  **Directory traversal** lets a file request escape its permitted area.

**Check yourself**

1. The release files have unchanged hashes after row 2 of the overnight
   log. What evidence of disclosure remains, and why did the hashes miss it?
2. The morning reviewer finds approval for Mira to catalog new recordings
   overnight at `desk-01` in the library. Which clue in row 2 does that
   explain? Give two reasons to keep investigating.
3. A colleague says the new shelf digest proves someone maliciously moved
   a collection. Which two conclusions go beyond the evidence?
4. Compare application rows A and E. Which gives stronger grounds to
   suspect SQL injection, and why?
5. What do the measurements in row C justify reporting? What additional
   result would strengthen concern about a successful overflow?

**Answers and feedback**

1. The audit log records an off-site copy using an unusual device and time.
   Copying can leave every source byte intact. Investigate the destination
   and whether the copy was authorized.
2. The shift explains the hour. The copy came from an off-site tablet
   even though the assignment specified a library workstation. Copying
   old release forms also falls outside the approved cataloging task.
3. The digest shows changed file bytes. It establishes neither malicious
   intent nor physical movement of books. Check the edit approval and shelf.
4. A combines a quote and query vocabulary where only digits belong.
   In E, the word fits an ordinary title. Case alone is weak evidence.
5. Report a possible overflow attempt involving an oversized cookie and a
   gateway rejection. A correlated application error showing a write beyond
   a buffer would be stronger evidence of an actual overflow.
