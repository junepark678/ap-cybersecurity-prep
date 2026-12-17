# Unit 5 review for issue 58

## Independent answers

These prompts were extracted from each guide via `git show <sha>:study/guides/unit-5.md`. The extractor emits only the six Check yourself sections ending before the Answers headings. Numbers in parentheses are guide lines. The responses below were written before opening either answer key.

### A 5.1 (179–191)

> 
> 1. An unauthorized reader copies an unchanged private transcript. Which
>    property has been lost? What extra evidence would show a second property
>    was harmed?
> 2. A review posted last week causes unwanted code to run when anyone reads
>    it today. Which component runs the code, and which type is this?
> 3. A catalog rejects a 70-byte title before copying it into a 40-byte
>    buffer. How many bytes went beyond the buffer?
> 4. The shift in the moderate row starts handling thousands of highly
>    sensitive records daily through the same overly broad share. What
>    evidence would support raising the rating?

**Independent responses**

1. Confidentiality was lost. A verified unauthorized edit would also implicate integrity. An outage preventing authorized access could show lost availability.
2. The visiting reader’s browser executes it. This is stored XSS, Type II.
3. Zero bytes. Rejection preceded copying.
4. Daily access by the extra shift or records showing frequent exposure increases likelihood. A large, sensitive population increases potential harm. Together these support moving from moderate to high.

### A 5.2 (413–425)

> 
> 1. A release is sent to a tablet and then displayed. Which safeguard
>    addresses interception and which addresses unauthorized viewing on screen?
> 2. A clerk loses a job assignment but keeps permission from a file's owner.
>    Which two models explain the different outcomes?
> 3. Can an Internal subject read Restricted material or write a Public
>    summary under the two Bell-LaPadula restrictions? Give each reason.
> 4. Someone accidentally sets `cuecard` to `750`. Remove group execute alone.
>    Write the symbolic command and give the final digits.
> 5. The mode now has a trailing plus. What would you inspect before
>    promising that only the owner can write?

**Independent responses**

1. Encrypt the transfer to protect transit. Limit who can display it, enforce screen locks and restrict fields while in use.
2. Revoking role-based access (RBAC) removes the job grant. An owner’s discretionary grant (DAC) can persist.
3. Neither. Reading Restricted would read up. Writing Public would write down, even if the text is a summary.
4. `chmod g-x cuecard` leaves 740, since group read stays.
5. Check the extended ACL using `getfacl cuecard`, including named entries, group membership and the effective mask. The plus alone does not identify extra writers.

### A 5.3 (588–598)

> 
> 1. A 64-byte input is processed with AES-256. How many complete blocks
>    of original data are there, and how long is the key?
> 2. Mira has `sealedclip` and the correct practice password. Write the
>    recovery command that creates `checkclip`.
> 3. A finder sees both `sealedclip` and `checkclip` on a lost drive. What
>    went wrong even if the secret stayed safe?
> 4. Both sizes print as 48. Which second check would give much stronger
>    evidence of recovery, and which two files should it use?

**Independent responses**

1. Four complete 16-byte blocks before padding, with a 256-bit (32-byte) key.
2. `openssl enc -aes-128-cbc -d -pbkdf2 -pass pass:PracticeOnly5 -in sealedclip -out checkclip` for the exercise only.
3. `checkclip` is recovered plaintext accessible to the finder. The ciphertext’s protection becomes irrelevant.
4. Compare SHA-256 digests with `sha256sum soundclip checkclip`, or compare the two files byte for byte. Sizes alone say nothing about equal contents.

### A 5.4 (762–772)

> 
> 1. A visitor wants a private reply from Mira. Which key should the visitor
>    give her, and which key should stay with the visitor?
> 2. A binary secret grows from 10 to 13 bits. By what factor does the
>    average work in the table's model increase?
> 3. A staff member suggests sending `deskpair` to the speaker because
>    “it has both parts.” Which command produces a suitable alternative?
> 4. A flood destroys the sole copy of Mira's private key. How does generating
>    a new pair affect yesterday's unread ciphertext and tomorrow's exchange?

**Independent responses**

1. Share the visitor’s public key with Mira using an authenticated route. Keep the visitor’s private key secret for decryption.
2. Eightfold, since three more binary digits multiply the count by 2³.
3. `openssl rsa -pubout -in deskpair -out deskshare` then share only `deskshare` after confirming its identity.
4. The old ciphertext requires the old private key and cannot be recovered from a new pair. Future senders can encrypt to the authenticated replacement public key.

### A 5.5 (918–931)

> 
> 1. Every new recording starts private, yet an old preview link plays it
>    for a visitor. Which observation bears on the default and which on
>    the design?
> 2. A form silently discards all letters from the identifier `0B42`.
>    Under the trial rules, what should the service do and why?
> 3. A developer proposes deleting all apostrophes from interview titles.
>    What legitimate data would change? How could the application protect
>    both its database operation and the displayed title?
> 4. A vendor appoints a release lead but waits months to tell customers
>    about a known exposure. Which responsibility has evidence in its favor,
>    and which needs attention?

**Independent responses**

1. Private at creation supports a secure default. A link bypassing current authorization exposes a design flaw in how access is enforced.
2. Reject the malformed ID and request four digits. Removing B silently changes the submission and leaves only three digits.
3. A title like `A Sailor's Map` would lose punctuation. Preserve original data, bind it as a parameter to a fixed query and render it as text with context-appropriate encoding.
4. Naming a lead demonstrates leadership and structure. The delay violates timely transparency and accountability.

### A 5.6 (1129–1141)

> 
> 1. The release files have unchanged hashes after row 2 of the overnight
>    log. What evidence of disclosure remains, and why did the hashes miss it?
> 2. A decoy alerts at 02:14. An analyst reads the same event at 08:30.
>    What opportunity differs between those two moments?
> 3. A colleague says the new shelf digest proves someone maliciously moved
>    a collection. Which two conclusions go beyond the evidence?
> 4. Compare application rows A and E. Which gives stronger grounds to
>    suspect SQL injection, and why?
> 5. What do the measurements in row C justify reporting? What additional
>    result would strengthen concern about a successful overflow?

**Independent responses**

1. The log records an unusual off-site tablet copying old forms at 02:13. Investigate possible disclosure. Copying left the source bytes unchanged.
2. An immediate alert could allow intervention before the 02:16 export queue event. Later review reconstructs the sequence and guides subsequent containment.
3. A changed digest establishes neither a physical collection move nor hostile intent. Even the identity of the editor is unknown.
4. A combines a quote and SQL keyword in a number field. E is natural title text in which FROM is ordinary.
5. An unusually large request and cookie were blocked, suggesting a possible attempted overflow. Correlated evidence of an out-of-bounds write, corruption or abnormal execution downstream would be stronger evidence.

### B 5.1 (229–243)

> 
> 1. A volunteer's laptop, used daily from an account with administrator rights, runs a malicious download.
>    Explain why the damage is larger than if the same volunteer had used a standard user account.
> 2. A web form's "number of copies" field accepts any text. Name the missing safeguard and the family of
>    attacks it invites.
> 3. A server keeps shared documents in `/srv/docs/public/`. A request asks for `../../secret.txt`. Which
>    full path does the server reach if it simply attaches the name to the folder?
> 4. A message-board post containing a script tag runs in the browser of everyone who opens the thread.
>    Which type of XSS is this, and by which number does this course also call it?
> 5. An attacker reads a list of members' email addresses but changes nothing. Which security goal was
>    harmed, and which goal was not?
> 6. A program reserves 16 characters for a username, and a request sends 3,000. What two outcomes could
>    follow, and which security goal does each one threaten?

**Independent responses**

1. Assuming the download inherits administrator privileges, it can change system settings and reach other users’ files. A standard account limits that scope.
2. The form lacks server-side type and range validation. It exposes the application to input attacks including injection, depending on how the value is used.
3. The normalized path is `/srv/secret.txt`, assuming ordinary parent resolution with no containment check or symlink redirection.
4. Stored XSS, Type II.
5. Confidentiality is lost. Integrity is unchanged by the read.
6. If copying is unchecked, an overflow may crash the service (availability) or corrupt data or execution (integrity, potentially confidentiality if data are exposed). Rejection is also possible.

### B 5.2 (597–610)

> 
> 1. A school stores students' allergy notes and immunization dates. Which regulated category is this, and
>    which law from this unit is tied to it?
> 2. Under Bell-LaPadula, a subject cleared at the middle of three levels wants to write a summary into a
>    lower-level object. Is it allowed? Name the property that decides.
> 3. A hospital's records system gives every nurse the same access because they are nurses; a researcher
>    shares her spreadsheet with one colleague because it is hers to share. Name the model behind each.
> 4. Write the permission string produced by `chmod 754 report`, then the numeric form of `rw-------`.
> 5. A file shows `-rw-r-----`. Write one symbolic command that lets the group also edit it.
> 6. A long listing shows `-rw-r--r--+`. What does the plus tell you, and which command shows the details?
> 7. A rule blocks database logins from outside the building even for staff whose roles allow access.
>    Which model is this, and why does it not replace the role table?

**Independent responses**

1. Under the unit’s classroom mapping, health details correspond to PHI and the associated law is HIPAA. The school context alone does not establish legal coverage.
2. No, the star property forbids writing down.
3. Nurses use role-based access control and the owner uses discretionary access control.
4. `rwxr-xr--` (prepend a dash for a regular-file listing) and `600`.
5. `chmod g+w report` for a file named report. The result is 660.
6. Extra access controls, typically an extended ACL. Use `getfacl report` with the actual filename to inspect entries and effective permissions.
7. Rule-based access control adds a location condition. A role supplies the underlying grant and the rule can deny the request despite the grant.

### B 5.3 (847–856)

> 
> 1. A file is encrypted with AES using a 256-bit key. What is the block size?
> 2. In `openssl enc -aes-128-cbc -d -in draft-locked -k Maple9 -out draft`, which file is the ciphertext,
>    which file will hold the plaintext and what does `-d` request?
> 3. A team uses one secret value both to lock and to unlock its shared archive. Is this symmetric or
>    asymmetric encryption?
> 4. How many possible keys does a 10-bit key have?
> 5. Why does an attacker who knows a file was encrypted with AES still not have the contents?

**Independent responses**

1. 128 bits, or 16 bytes.
2. `draft-locked` is ciphertext, `draft` is plaintext output, and `-d` selects decryption.
3. Symmetric encryption.
4. 2¹⁰ = 1,024.
5. Knowing the public algorithm does not supply the secret key needed for decryption.

### B 5.4 (1051–1062)

> 
> 1. A student wants to send her counselor a private file using public-key encryption. Whose key does she
>    encrypt with, and which key will open it?
> 2. A server administrator discovers that a copy of the server's private key was left on a shared drive.
>    What must happen to the key pair?
> 3. Using this course's formula, what is the average number of random guesses to find a 12-bit key?
> 4. Which is the stronger key: RSA with 4096 bits or RSA with 2048 bits? Can you use the same reasoning
>    to compare RSA-2048 with AES-256?
> 5. In `openssl pkeyutl -encrypt -pubin -inkey partner.pem -in plan -out plan-locked`, what does `-pubin`
>    tell you about `partner.pem`?

**Independent responses**

1. Use the counselor’s authenticated public key. Its matching private key opens the file.
2. Treat the pair as compromised. Retire it, revoke associated credentials, generate a fresh pair securely and distribute the authenticated replacement public key. Assess past exposure.
3. The unit’s estimate is 2¹¹ = 2,048 attempts.
4. RSA-4096 offers greater resistance within RSA, all else equal. Raw bit lengths cannot rank RSA against AES.
5. The key file is being read as the partner’s public key.

### B 5.5 (1187–1197)

> 
> 1. A router arrives with its firewall turned on and forces the owner to set a new password before first
>    use. Which principle does that show?
> 2. A software maker publishes a notice the same week it discovers a flaw, explaining the risk and the fix.
>    Which part of secure by design does this show?
> 3. A field for "age in years" receives `16; DROP`. Should the program sanitize or reject, and why?
> 4. Name the three control characters listed in this unit.
> 5. A teammate says "we encrypt the whole database, so SQL injection cannot hurt us." What is wrong with
>    that reasoning?

**Independent responses**

1. Secure by default.
2. Prompt disclosure demonstrates transparency and accountability.
3. Reject. The whole field must satisfy the numeric age rule. Silently dropping arbitrary junk guesses at the intended input.
4. Single quote, double quote and semicolon, using the unit’s terminology.
5. At-rest encryption cannot prevent a vulnerable application from running unintended queries with its legitimate database access. Use parameterized queries and limit database privileges.

### B 5.6 (1426–1440)

> 
> 1. A school records the SHA-256 digest of its grading spreadsheet every Friday. Someone secretly copies
>    the spreadsheet on Tuesday without editing it. Will Friday's check notice? What is this kind of miss
>    called?
> 2. You are working in Zsh and need a SHA-256 digest of `plan.txt`. Write the command.
> 3. Which gives the faster warning: an alert when someone opens a decoy file, or a monthly review of
>    access logs? Explain in terms of timing.
> 4. A log shows `GET /files?doc=../../config` from one address. What attack does this suggest, and what is
>    the indicator?
> 5. A web log contains a search request whose field holds `select title from loans where 1=1`, all in
>    lowercase. Should a reviewer dismiss it because the keywords are not capitalized?
> 6. A small museum has a public photo page and a database of donors' home addresses and payment details.
>    Which deserves the stronger monitoring, and name two reasons.

**Independent responses**

1. No. Identical bytes yield the same digest. As a disclosure detection test this is a false negative, although the integrity check works as designed.
2. `shasum -a 256 plan.txt` with that utility installed.
3. A decoy alert can fire on access, while monthly review can miss the chance for prompt intervention.
4. Possible directory traversal. The repeated `../` segments request parent directories.
5. No. SQL keywords can be lowercase. Review syntax and context. Logged text alone cannot establish that a query ran.
6. Prioritize the donor database. Disclosure could cause significant personal or financial harm and payment information may create compliance obligations.


---

## Verdict after opening the keys

**Choose A, 94/100. B earns 78/100.** A teaches students how to distinguish evidence of exposure from evidence of alteration or intent. That habit carries through from the first incident to the last log. Its four runnable blocks and targeted questions fit a single sustained project. B adds valuable exercises and diagrams, but some conclusions contradict the displayed evidence. Its treatment of input handling in 5.5 would teach students an unreliable defense.

Issue 58 provides acceptance criteria without a numeric rubric. I used these weights for both candidates. The two outstanding publication checks below apply equally to both.

| Criterion | Possible | A | B | Decisive evidence |
|---|---:|---:|---:|---|
| Technical accuracy and framework distinctions | 40 | 38 | 28 | A scopes claims to the evidence. B overstates ACLs, validation, log coverage and several cryptographic claims. |
| Teaching from scratch and worked examples | 20 | 19 | 17 | A changes one variable at a time. B gives excellent worked tables but repeats content, especially in 5.1 and 5.2. |
| Questions, reasoning and feedback | 15 | 14 | 12 | A asks students to defend an inference or decision. B covers more prompts, with several overconfident explanations. |
| Practical work and verification | 15 | 13 | 13 | A uses disposable files and safe boundaries but checks lengths in its runnable round trips. B checks digests directly but mislabels the IV and reuses unexplained setup. |
| Organization, coverage, terms and figures | 10 | 10 | 8 | Both map the unit. A stays close to length guidance. B has more visuals, one clipped label, and long sections. |
| **Total** | **100** | **94** | **78** | **Use A as the editorial base.** |

### Blind-answer record and comparison

The first 266 lines of this file are the frozen independent responses. SHA-256 before any key was opened was `1ccaec1b5f51944db69bdda04cc2eb1e50db99286f3da5f2f5cb2c1e9d9b00cb`. I used the prompt-only extraction, the certified framework, and selected preceding tables, file names, worked commands and rules needed to resolve references in the prompts. In particular, A asks for two commands already demonstrated. Both keys stayed hidden until all 60 answers were written.

Each entry below compares the numbered response above with the key. “Agree” means the core conclusion matches. Caveats identify where a student could draw a false inference from the explanation. All line references refer to the indicated revision's guide.

| Candidate and topic | Key lines | Comparison by question |
|---|---|---|
| A 5.1 | 194–202 | 1 agree on confidentiality and an unauthorized edit. 2 agree on browser and Type II. 3 agree on zero bytes. 4 agree on likelihood and severity. |
| A 5.2 | 428–438 | 1 agree on encrypted transit and restricted display. 2 agree on role versus owner. 3 agree on both prohibitions. 4 agree on `g-x` and 740. 5 agree on ACL inspection. The plus alone identifies no writer. |
| A 5.3 | 601–609 | 1 agree on four blocks and 256 bits. 2 same decryption command. 3 same exposed plaintext. 4 same two files and digest comparison. |
| A 5.4 | 775–782 | 1 agree on the visitor’s pair. 2 agree on eightfold. 3 same public export. 4 agree on old data loss and future use of the replacement. |
| A 5.5 | 934–942 | 1 agree on the default and bypass. 2 agree to reject. 3 agree on preserving punctuation, binding and safe text output. 4 agree on leadership and delayed communication. |
| A 5.6 | 1144–1155 | 1 agree on the copy evidence. 2 agree on intervention timing. 3 agree on two unfounded inferences. 4 agree on row A. 5 agree on suspected attempt and the need for evidence of an actual overwrite. |
| B 5.1 | 246–260 | 1 agree assuming inherited privileges. 2 agree on validation and injection risk. 3 same normalized path. 4 agree on Type II. 5 agree on confidentiality and unchanged integrity. The stem does not establish whether members can use the list. 6 agree on two possible harms if copying is unchecked. |
| B 5.2 | 613–627 | 1 matches the classroom PHI association, with a material reservation about the school example. 2 agree on the star property. 3 agree on both models. 4 both conversions match. 5 same symbolic change. 6 agree on inspecting the ACL. 7 agree for the specific layered deny rule. |
| B 5.3 | 859–866 | 1 agree on 128 bits. 2 agree on the two filenames and direction. 3 agree on symmetric. 4 agree on 1,024. 5 agree that knowing AES is insufficient. The further claim that exhaustive search is necessary goes beyond the prompt. |
| B 5.4 | 1065–1073 | 1 agree on the counselor’s pair. 2 agree on replacing the exposed pair. 3 agree on the course estimate of 2,048. 4 agree on the within-RSA comparison. 5 agree on the expected key type. The flag alone cannot establish the owner. |
| B 5.5 | 1200–1207 | 1 agree on secure defaults. 2 agree on transparency. 3 agree to reject. 4 agree on all three symbols. 5 agree that storage encryption does not block injected queries. The answer’s proposed defense is inadequate. |
| B 5.6 | 1443–1453 | 1 agree on false negative for disclosure. 2 same command. 3 agree on immediate decoy alert. 4 agree on traversal, with the path value supplied in a query parameter. 5 agree about keyword case. 6 agree on prioritizing donors. Payment details alone do not establish card processing. |

A has 26 matching core answers. B has 34 recognizable intended answers. I would revise B’s explanations before relying on them for self-grading, especially 5.2 Q1, 5.4 Q5 and 5.5 Q5.

### Technical assessment by topic

**5.1 — Application and data risks. A passes. B needs qualifications.**

A 28–56 isolates disclosure, alteration and loss of access on the same interview. Its rejected input and resolved path trace separate a risky submission from its outcome. All three risk ratings in 126–147 have exposure, likelihood and consequence evidence. A could include the index’s counterintuitive low-risk memo example as a course-specific illustration.

B 119–132 and 187–209 give unusually clear memory and incident comparisons. B 183–185 accurately reflects the special example in the classification field of EK 5.1.C.4. Its worked risk table would benefit from explicit consequences and an actual exposure for the low row. Making already public information available to staff is not inherently a harmful permissions gap. At 74–93 and 1382–1389, substitute inert observations for complete injection strings and executable-looking examples. The safety lint checks identifiers and destinations, so passing it does not assess this editorial risk. Keep the two delivery routes for XSS, but qualify access to browser state by the page's privileges and available values.

**5.2 — Data handling and authorization. A passes. B needs correction.**

A 212–250 handles concurrent copies, classification and context-dependent obligations. Both policy types are concrete. The same requester, action and file are held constant across all four models at 269–284. A 295–315 treats Bell–LaPadula as two confidentiality constraints with other permission checks still possible. Triplet order, precedence, sums and symbolic changes are correct in 319–371. For Q5, consider a separate listing with a plus and a clearly open question about which named users can read. A preceding 740 mode can distract readers into debating effective write rights beyond the required ACL recognition.

B 414–448 and 508–575 provide strong role, owner and file-mode traces, but 478 says nobody else can read the file while 482–499 explicitly grant read to an additional group. Replace the first conclusion with “The others triplet is empty. Inspect the ACL to identify additional readers.” Report the extra group only after inspection. Avoid describing the displayed middle triplet as a complete inventory of effective readers. At 380–382 specify that the comparison is for the illustrated level policy. At 339–345 and 613–614 distinguish classroom health-data associations from determining coverage in a specific setting. Use a covered health provider for Q1 and state the context. Health content alone is insufficient to establish that conclusion from the given facts.

**5.3 — Stored data and AES. A passes. B needs correction.**

A 449–481 explains binary plaintext and key custody. The 48-byte fragment yields three blocks before padding under both key widths. The command flags, derived password key and follow-up comparison are sound. A 556–567 correctly limits what equal sizes establish. Add a one-sentence definition of cryptography before the working terms and make the digest comparison directly observable if practical.

B 747–769 correctly shows the displayed sizes under CBC padding. At 749, `-K` supplies the raw key and `-iv` supplies an initialization vector. They are different inputs. At 795–798 correct the source of the deprecation warning. Here both password options warned with legacy derivation and neither warned when PBKDF2 was selected. Avoid teaching that changing the password flag fixes the derivation. Label repeated fixed values and command-line passwords as disposable demonstration data. Explain at 875 that some keys are public. Qualify the later statement about exhaustive search when a weak password is used.

**5.4 — Asymmetric cryptography. A passes. B passes the calculations with caveats.**

A 621–659 identifies the recipient in both directions, explains trust in the supplied public key, and distinguishes loss from exposure. It confines equal length and inverse operations to the framework model. A 663–688 makes the half-space estimate meaningful by specifying a random order with each value checked once. RSA/ECC, signature and certificate coverage stays at recognition level. Direct RSA is demonstrated on a short token. The 256-byte output agrees with the 2,048-bit modulus.

B’s time conversions at 953–958 and command sequence at 1009–1026 check out. B 948–951, 1042–1043 and 1069 should say approximately halfway through a randomly ordered list of distinct candidates. Unrestricted independent random draws allow repeats. Keep the course estimate. Clarify at 942–944 that the inverse picture is a simplified model. At 1072–1073, `-pubin` specifies how to read a file. The command cannot authenticate the recipient. Add A’s key-substitution warning.

**5.5 — Design, defaults and input. A passes. B needs substantive revision.**

A 794–836 tests authorization across old links, new installations and later changes. A 845–901 explains the course’s special punctuation terminology, preserves legitimate data and distinguishes validation from authorization. The table connects SQL binding, output handling and file containment to the receiving component. The 5.5 feedback follows the declared field rules.

B 1108–1127 covers vendor responsibilities and initial protection well. Revise 1147–1167, 1180–1183, 1205–1207 and 1222–1225. The prose treats checking input as sufficient for three distinct problems. An allowed apostrophe in a valid name still needs safe handling. Teach parameter binding at the database, text rendering or contextual encoding at the page, and approved identifiers with resolved-path containment for files. Distinguish the application issuing a query from the database executing it. Mark “control character” as the framework’s special usage here.

**5.6 — Monitoring and integrity. A passes. B needs correction.**

A 953–1006 uses a baseline to interpret a sequence of events, connects detection time to intervention, and distinguishes an account from its operator. The two shelf digests in 1043–1059 were independently recomputed including the line feed. A 1075–1100 separates an indicator, observed outcome and follow-up. It correctly treats uppercase SQL keywords as a heuristic and covers URL, query, cookie and total sizes. Add an explicit mention that the decoy-file example is one use of the broader term honeypot.

B 1279–1285 and 1321–1361 use cost, sensitivity, permissions and a same-size content replacement well. Establish the update baseline through a known-good source, since receipt alone does not make it trusted. Correct “Nothing in principle” at 1304 and the universal logging claim at 1365. Review can miss unlogged, incomplete, unavailable or overlooked events. Say SQL **keywords** are case-insensitive at 1371 and 1449. Label the log as a decoded summary, distinguish query values from URL paths, and avoid claiming the quotation fragment in row 7 establishes an always-true comparison without its surrounding query. State that a decoy can be configured to alert rather than promising every access will do so.

### Coverage and gate evidence

I ran separate temporary `git archive` overlays. Each used `d85d58b0253423699a65c401a500ebfc9bb653f4` for the tooling, tests, schemas, registry, approved framework and scope, study directories and production exam directories. Only the respective guide and SVG assets came from `a8e707fb4240a7d1b69dc2aea569b217a90335be` or `8017e50ab5ad4eebfece617d927943bab3c87e82`. No checkout, repository edits, GitHub writes, unrelated reviews, outside sources or reference material were used.

Each archive used `uv sync --locked --offline` with Python 3.12.13 followed by `uv run --no-sync` for the commands below. These are issue-specific checks. I did not run unrelated repository gates.

| Topic | LOs covered, both | EKs covered, both | Distinct term labels in topic, both | A questions | B questions | A words | B words |
|---|---:|---:|---:|---:|---:|---:|---:|
| 5.1 | 3/3 | 17/17 | 32/32 | 4 | 6 | 1,511 | 2,906 |
| 5.2 | 4/4 | 21/21 | 54/54 | 5 | 7 | 1,915 | 3,236 |
| 5.3 | 2/2 | 9/9 | 18/18 | 4 | 5 | 1,283 | 1,473 |
| 5.4 | 3/3 | 12/12 | 17/17 | 4 | 5 | 1,343 | 1,848 |
| 5.5 | 2/2 | 5/5 | 11/11 | 4 | 5 | 1,378 | 1,302 |
| 5.6 | 5/5 | 16/16 | 34/34 | 5 | 6 | 1,725 | 2,282 |
| **Total** | **19/19** | **80/80** | **166/166** | **26** | **34** | **9,155** | **13,047** |

I compared each coverage report's distinct mapped IDs against the certified YAML, then read the teaching sections. For terms I searched only the corresponding key-terms lists, folding case, punctuation variants, Markdown emphasis and whitespace, and read the definitions. There are 147 distinct labels across the unit. A groups related labels in shared definitions. B uses more individual bullets. Its glossary corrections above address substance. Word counts approximate each topic including headings, tables, questions, feedback and definitions, excluding coverage tags and fenced blocks. The target permits longer large topics, so length is an editorial consideration.

| Check | A | B |
|---|---|---|
| `apcy study lint` | Pass | Pass |
| `apcy study coverage` plus ID comparison | Pass | Pass |
| `apcy study run-examples` | 4/4 pass | 6/6 pass |
| `apcy registry check` and `apcy lint safety` | Both pass | Both pass |
| `pytest tests/test_guide_scenarios.py tests/test_study.py -q` | 181 passed | 181 passed |
| `apcy dupes` and unadapted `apcy dupes --cross-bank --fail-at 0.5` | Exit 0, zero items | Exit 0, zero items |
| Extracted prompt comparison at 0.50 | 26 prompts × 0 exam units | 34 prompts × 0 exam units |
| Exact-copy positive control, isolated from production run | Detected, 1.000 | Detected, 1.000 |
| Worked examples, corrective contrasts and ≥3 answered questions | 6/6 topics | 6/6 topics |
| Confidentiality versus integrity, role versus owner | 28–38 and 267–284 | 187–201 and 414–445 |
| Runnable file permissions, AES, RSA and hashing | 350, 528, 706, 1032 | 523, 551, 751, 805, 1009, 1327 |
| SVG parsing and local rendering | 1 clear | 4 parse, 1 visibly clips |

The named library, person, username and device agree with the study namespace. B’s domain and network also fall under the registered study entries. The study file-name list is empty. The registry contract checks for conflicts with another namespace on file names. Its pass does not establish individual registration of each disposable practice filename.

I reran the four encryption round trips in isolated folders and compared actual file bytes. A recovered 48 and 12 bytes respectively, B recovered 16 and 16. All matched. The OpenSSL password-flag probe used only disposable local inputs. I rendered all five SVGs at native size with `rsvg-convert`. In B’s Bell–LaPadula figure the footer is cut off at the right edge and the top read and write labels nearly touch. Keep A’s figure. The other three B figures rendered readably here. Originality against outside material was outside this review.

**Two publication checks remain open.**

1. **Production duplicate and scenario comparison.** The default tool reads YAML records, so I converted each question into an independent prompt-only drill part without answers or fabricated options. I ran `apcy dupes --drills extracted --cross-bank --report-at 0.5 --fail-at 0.5 --out-dir build/extracted`. The guide counts above were confirmed by the bank loader. All five production exam directories at the base contain only README files. No production comparison exists and no maximum score can be reported. The synthetic twin verifies detection, not uniqueness. Repeat with populated exam directories and review scenario reuse separately.
2. **PR classification notes.** No PR description was supplied for assessment. For A, list the distinctions at 87–91 (XSS numbering), 126–147 (risk evidence), 286–315 (four models, least privilege, mandatory access control versus the address term, Bell–LaPadula), 326–343 (file classes and ACLs), 497–514 (AES block width), 565–567 (preventative encryption), 635–640 and 663–695 (simplified pair model, confidentiality direction, search estimate, within-algorithm comparisons, RSA and ECC), 845–853 (control characters), 970 and 1008–1027 (decoys, fixed digest size, deprecated hashes and shell conventions), 1061–1064 and 1091–1094 (integrity limits and SQL capitalization). Add the low-risk example caveat below if adopted.

### Edits and useful ports for A

1. **Keep A’s structure and examples.** Make explicit that the framework’s unusual low-risk memo example in EK 5.1.C.4 is a supplied classification. Have students justify ratings from the exposure, likelihood and consequence in each new case. B 183–185 provides the useful cue.
2. **Add B’s permission diagram and a compact symbolic trace.** The `750` diagram pairs cleanly with A’s existing question. B 548–575 shows how to change multiple classes while preserving unmentioned bits. Keep A’s caution about the ACL and add the file-versus-directory scope reminder. If showing an ACL excerpt, reveal extra readers only after the inspection.
3. **Carry over the content checks, with A’s disposable-data safeguards.** B 811–827 and 1017–1031 model visibly matching digests. A’s generated input varies by run, so avoid promising fixed digests. Retain the separate per-run comparisons, or use a documented deterministic demonstration input where appropriate. B 1321–1361 is worth adapting as a short permissions-versus-content exercise with a trusted starting digest and a same-size change.
4. **Keep the unusual cases.** B 1123–1127 offers a quick example outside the recording project, B 1279–1285 provides a useful resource-allocation decision and B 1418–1420 gives a concise decoy terminology note. Select one or two. Avoid the long setup commands, complete attack strings, unqualified legal conclusions and abbreviated defense advice.
5. **Preserve the strongest assessment tasks.** Keep A’s displaced job grant, rejected oversize submission, visible plaintext, lost private key, punctuation-preserving form and overnight investigation. These ask students to explain decisions in new circumstances. A useful addition would be one shell-selection question and one short permission conversion drawn from B’s skills coverage.
