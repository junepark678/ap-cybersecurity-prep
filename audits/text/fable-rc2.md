# rc-2 delta re-audit: study text and framework index (Fable, dirty room) (#102)

Room: ROOM-DIRTY-AUDIT. Read-only comparison. This report covers only what
changed between the base and the audited commit. It records locations and
measurements, proposes no wording and fixes nothing. Whether a similarity is
lawful is the owner's decision; severities follow the rubric in section 1.5 and
are not legal conclusions.

Our text is quoted freely. Reference text appears only as shared fragments of at
most 12 words, and every such fragment is also our own text at the location
given. The report contains no reference images and no reference code blocks.

## Result in brief

| Severity | Count | Classes |
|---|--:|---|
| blocking | 0 | – |
| should-review | 5 | EK wording in the index, not resolved 1 · sentence tracks source, partly resolved 1 · source run introduced by the rewrite 1 · source list items kept 1 · example command argument left outside the fix list 1 |
| note | 6 | partly resolved index lines, mirrored lists, wording that was already there, index content, kept particulars, expected matches |

- **rc-1 blocking finding B-01 is resolved.** The cost-effective definition
  now shares at most 2 words in a row with its source sentence (10 at rc-1).
- **E3 (traversal example) and T1 (permissions examples) are resolved** on every
  listed surface.
- In the shipped study text (guides, reference sheets, glossary, checklist,
  figure) the changed lines share **one** run of six or more words outside
  terms and commands with the reference, 6 words long (8 such runs before, the
  longest 10).
- In the framework index the same count **rose from 1 to 6**, and the longest
  rose from 6 to 10 words. Four of the 43 listed index paraphrases now follow
  their source statement more closely than at rc-1. The index is not shipped,
  so none of this is blocking under the rubric; it is finding
  `fable-rc2-A01` to `A03`.
- Of the 72 checklist rows in section 2, 53 are resolved, 15 partly resolved
  and 4 not resolved. All 4 and 13 of the 15 are index lines.

## 1. Header

### 1.1 What was audited

| Item | Value |
|---|---|
| Repository | `junepark678/ap-cybersecurity-prep` |
| Audited commit | `d598909801a5a26adf756d07d6b09a9ea52c7618` (`integrate/rc2`) |
| Base | `7d99232099c106c4e770f6740fe7d392dbb2a47d` (21 commits before the audited commit) |
| Branch of this report | `audit/rc2-fable`, created at the audited commit |
| Scope | every changed hunk in `git diff 7d99232 d598909 -- study specs/framework`: 62 files, 1,819 added lines. 16 files and 373 added lines are outside `study/drills/`. Drill question text belongs to #103; drill files are measured for shared runs only. |
| Fix issue checked | #317 (merged as `f6011447`) |
| Audit date | 2026-12-20 |

### 1.2 HEAD before and after

| Check | Value |
|---|---|
| `git rev-parse HEAD` before the audit | `d598909801a5a26adf756d07d6b09a9ea52c7618` |
| `git rev-parse HEAD` after the audit, before my commit | `d598909801a5a26adf756d07d6b09a9ea52c7618` |

HEAD did not change during the audit. The only commit on top of it is the one
that adds the three rc-2 reports. All scripts and intermediate files stayed in
a private scratch folder.

### 1.3 References used

| Reference | Path | SHA-256 |
|---|---|---|
| Course and exam description, PDF, 192 pages | `<course-description.pdf>` | `169ac424ba436754de71c2ba2e09541eb43bfaf170435f39f4cec55c67c597da` |
| Layout text extract of the same PDF | `<D>/ceb.txt` | `cca540e8f9e29f4eaada9f57526d525fd26616f118b1ec2056dfa2421975392c` |
| Discovery notes on the same PDF | `<D>/discovery-ced.md` | `21ec08c13d3cab26e50d378fcb00e43ac390d4ee6aae6313a385fbb33bb3742f` |

`<D>` is `<scratch>`.
The three hashes equal those in my rc-1 report. No clone was used. No reference
code was built, installed or run. Reference pages are cited as `pN`, the PDF
page number, with the objective (LO) or knowledge (EK) code where one applies.

### 1.4 Method and parameters

The method is the one in my rc-1 report (`audits/text/fable-rc1.md`, section
1.5), applied to changed lines only.

- **Reference text.** Two extractions per page, `pdftotext -raw` (poppler
  26.09.0) and `mutool draw -F txt`; a run counts if it matches either. The 79
  objective and 335 knowledge statements parsed by code at rc-1 were reused.
- **Normalization, both sides.** Unicode NFKC; lower case; curly quotes folded;
  an apostrophe inside a word dropped; all other punctuation is a word boundary,
  so a run can cross commas and sentence ends; in-word hyphens measured joined
  and split, the larger figure reported; Markdown link targets and HTML or SVG
  tags removed from our side; numbers are words.
- **Shared runs.** A suffix automaton over the reference word sequence gives the
  longest reference run at every position of our text. Only runs with at least
  one word on a changed line are kept. "Before" is the removed lines at the
  base; "after" is the added lines at the audited commit.
- **Run classes.** As at rc-1: *Cmd* (command line, rule notation, permission
  letters), *Term* (a named thing or spelled-out abbreviation, with at most an
  article or one adjoining word), *Hdr* (a row of column labels with the cells
  after it), *LO* (an objective code and the first words of our line), *Prose*
  (everything else). "Outside terms and commands" means Hdr + LO + Prose.
- **Statement-level measures.** Content words are the words left after a stop
  list, reduced by a crude suffix stemmer. *Run*: longest exact word run shared
  with the same-code statement. *LCS*: longest common subsequence of content
  words divided by our length; it measures shared order. *LCS-src*: the same
  divided by the source length. *F*: harmonic mean of the two. *Share ≥3*:
  share of our words inside runs of 3 or more shared with the statement.
  *Word order*: common subsequence of all words, as a count out of the source
  sentence's words.
- **Nearest source sentence.** Each of the 339 passages on or beside a changed
  line outside the drills was paired with its closest sentence out of 3,414
  reference sentences, and every pair with F of 0.42 or more or a run of 5 or
  more was read.
- **Verdicts in section 2.** *resolved*: the passage no longer has the measured
  property that was filed, and by reading it has its own structure. *partly
  resolved*: the structure changed, but one of these remains or was introduced:
  a shared prose run of 6 or more outside a term; LCS of 0.45 or more; share ≥3
  of 0.40 or more; the source's sentence sequence; a source example particular.
  *not resolved*: the statement's clauses are in the source's order and either
  LCS is 0.55 or more or a shared run reaches 8 words.

### 1.5 Severity rubric (unchanged from rc-1)

| Severity | Rule |
|---|---|
| blocking | An objective or knowledge sentence is reproduced nearly whole in shipped text, contrary to R5: a shared prose run of 10 or more words, or at least 60% of a source sentence's words in the same order together with a run of 6 or more. |
| should-review | A prose run of 6 to 9 words; a sentence that tracks a source sentence; a source illustrative example retold or its particulars reused; a source table or exhibit arrangement reused. |
| note | Expected, term-driven, short or label-only matches, and items that belong to another audit. |

The framework index (`specs/framework/`) is not in the study PDFs or the app.
R5 still applies to it, and the guides are written from it, so index wording is
reported as should-review at most, as at rc-1 (finding S-09 there).

## 2. The #317 checklist

One row per checklist item. Line numbers are at the audited commit. Where the
issue gave an rc-1 line that has moved, the row says so.

### 2.1 Blocking items

| Item | Our new location | Verdict | Measurement |
|---|---|---|---|
| **B-01** cost-effective safeguard | `study/guides/unit-2.md:153`, second and third sentences ("To test whether a safeguard is **cost-effective**, total what it will cost to buy and run over a period …"); derived `study/glossary.md:180` | **resolved** | Against EK 2.1.E.6 second sentence (p59): longest shared run 2 words (10 at rc-1); F 0.32 (0.80); 8 of the source sentence's 16 words in order (13 at rc-1), spread over a 50-word sentence of ours. Structure: a procedure in the imperative with a comparison clause, not a definition with a swapped subject. Does not track. The glossary entry is the guide sentence verbatim. |
| **E3** traversal example | `study/guides/unit-5.md:109–125` (walkthrough), `:184` (key term); figure `study/assets/unit-5/traversal-climb.svg` (title, description and 16 text labels); `study/glossary.md:14`, `:16`, `:698`; index `specs/framework/unit-5.yaml:124–128` | **resolved** | Against the example under EK 5.1.B.10 (p129): application, starting folder, number of upward steps (four), target file and what it holds all differ. No source path string remains in `study/` or `specs/` (search for both source paths: 0 hits). No shared run of 4 or more words on these lines or in the figure, apart from the unit and topic label in the glossary's link text. The index keeps the concept and has dropped the stored case: `terms:` holds two terms and `hands_on:` describes the task without a path. The same example is used on all listed surfaces. The served folder is still a folder of pictures behind a web application (note `fable-rc2-A10`). |
| **T1** permissions examples | `study/guides/unit-5.md:362–373` (table of three numeric modes), `:418–445` (symbolic sequence); `study/reference/crypto-and-hashing.md:295–300`; index `specs/framework/unit-5.yaml` `commands:` under EK 5.2.D.6 and 5.2.D.7 | **resolved** | Against the examples under EK 5.2.D.6 (p135) and 5.2.D.7 (p136): none of our three numeric modes equals any of the source's three; the file name differs; the symbolic example is a different operation on a different file name; the guide's symbolic sequence (remove write, then add execute twice) is its own. Search for the three source modes with `chmod`, the source's symbolic operand and both source file names in the listed line ranges: 0 hits. One 7-word Cmd-class run remains on a changed line, the permission-letter legend at `crypto-and-hashing.md:299` ("owner g group o others a all"; 5 words of it at `unit-5.md:420`), unchanged in substance from rc-1 and a method of operation. |

### 2.2 Should-review: prose around a term

| Item (rc-1 id) | Our new location | Verdict | Measurement against the same source statement |
|---|---|---|---|
| ACL introduction (S-01) | `study/guides/unit-3.md:337`, first sentence ("A firewall decides by working down a list of rules that administrators have put in order, its access control list (ACL).") | **resolved** | EK 3.4.B.1 (p85): run 4, the term itself (9 at rc-1); F 0.33; 7 of the source's 26 words in order. Subject and clause order differ. The index line for the same statement went the other way; see `unit-3.yaml:297` in section 2.4. |
| Where a firewall goes (S-02) | `study/guides/unit-3.md:325`, fourth sentence ("Any link that carries the library's traffic out toward outside networks also needs a firewall on it.") | **resolved** | EK 3.4.C.3 (p86): run 2 (8 at rc-1); F 0.22; 3 of 19 source words in order. The clause naming the two sides is gone. |
| Smurf indicator cell (S-03) | `study/reference/log-indicators.md:356`, second cell ("A burst of ICMP echo requests addressed to the broadcast address, each forged to carry one victim's address as its source") | **resolved** | EK 3.5.E.6 (p92): run 2 (8 at rc-1); F 0.31; 7 of 22 source words in order. Own structure, with a second fact the source sentence does not carry. |
| Vulnerability scanner (S-04), guide | `study/guides/unit-3.md:87`, first sentence ("Point a vulnerability scanner at a web application, a single laptop or a whole network, and it searches automatically for weaknesses that have already been documented.") | **resolved** | EK 3.1.C.2 (p78): run 1 (6 at rc-1); F 0.26 (0.78); 3 of 15 source words in order. The three-item list has a different order and different items. |
| Vulnerability scanner (S-04), index | `specs/framework/unit-3.yaml:103` | **resolved** | Run 2 (5 at rc-1); LCS 0.27 (0.30); share ≥3 0.00 (0.18). List order differs from the source's and from an exact reversal. |
| Hybrid detection (S-05) | `study/guides/unit-3.md:524`, `study/guides/unit-4.md:440`, `study/glossary.md:372` ("**Hybrid detection** runs both kinds of check together, matching known signatures while also flagging departures from a baseline.") | **resolved** | EK 3.5.C.3 (p91): run 2, the term (4 at rc-1); F 0.20 (0.80); 2 of 9 source words in order. Identical on all three surfaces. |
| Hash definition and algorithm list (S-06), sheet | `study/reference/crypto-and-hashing.md:216`, five sentences | **partly resolved** | EK 4.2.A.1 (p106). The first sentence is ours (input examples first, then the fixed-length output). The second sentence ("That output is called a hash, checksum or message digest, which is why the function is also called a message digest function.") shares a 6-word run with the source, "also called a message digest function", and gives the output's three names in the source's order (run 4). 9 of its 22 words are in the source's order. The algorithm list is now our own selection and order: four names in two sentences. Finding `fable-rc2-A02`. |
| Hash definition and algorithm list (S-06), index | `specs/framework/unit-4.yaml:214–224` | **partly resolved** | Run **10** (6 at rc-1): "a cryptographic hash function, also called a message digest function". The run is the function's two names with the joining words; it opens our sentence as it opens the source's. LCS 0.44 (0.50); share ≥3 0.18 (0.41). The rest of the first sentence is reordered. All six of the source's algorithm names are still listed, in a different order, in the paraphrase and in `terms:`. Finding `fable-rc2-A02`. |
| Data in use (S-07) | `study/guides/unit-5.md:452–453`; `study/glossary.md:200` ("**Data in use** are values a running program currently holds open to read, change or calculate with.") | **resolved** | p131: run 4, the term with its verb ("data in use are"; 5 at rc-1); F 0.27 (0.75). The predicate is ours. |
| Symmetric encryption (S-07) | `study/guides/unit-5.md:677–678`; `study/glossary.md:803` ("With **symmetric encryption**, one secret key shared by both sides locks the data and later unlocks it.") | **resolved** | EK 5.3.A.4 (p139): run 2 (5 at rc-1); F 0.33 (0.67). |
| Security guard (S-07) | `study/guides/unit-2.md:459`; `study/glossary.md:729` | **resolved** | EK 2.4.A.2 (p68): run 1 (4 at rc-1); F 0.16 (0.71). Own examples of what a guard does. |
| Value of the target (S-07) | `study/guides/unit-2.md:102`, second sentence; `study/glossary.md:866` | **resolved** | p58, EK 2.1.D.4: run 5, the term with its article ("the value of the target"; 5 at rc-1); F 0.35 (0.75). The sentence is built around the adversary's question, not the source's claim. |
| Embedded computer (S-07) | `study/guides/unit-4.md:72`, first sentence; `study/glossary.md:289` | **resolved** | p102, EK 4.1.A.4: run 1 (3 at rc-1); F 0.24 (0.73). Own example. |
| Two-category phrase (rc-1 N-04) | `specs/framework/unit-5.yaml:545–546`; `study/guides/unit-5.md:782–785` ("… for shared-key ciphers such as AES and for key-pair systems such as RSA alike.") | **resolved** | EK 5.4.B.4 (p143): run 1 in the index (6 at rc-1) and no run of 4 or more in the guide passage; LCS 0.09 (0.36). The six-word phrase is gone from both. |

### 2.3 Objective lines

The checklist line and the index line carry the same text for each objective.

| Objective | Our new location | Verdict | Measurement against the source objective |
|---|---|---|---|
| LO 3.5.B (p90) | `specs/framework/unit-3.yaml:405`; `study/checklist.md:61` ("Describe how AI can help an organization notice threats and act on them.") | **resolved** | Run 1 (4 at rc-1; the 7-word LO-opener run is gone); LCS 0.29 (0.57); 3 of 14 source words in order. |
| LO 2.1.A (p55) | `specs/framework/unit-2.yaml:15`; `study/checklist.md:31` ("Given an attack that manipulates people, name the type of social engineering it uses.") | **resolved** | Run 2, the term; LCS 0.22 (0.80); the source objective has 4 words and 2 of them, the term, are in ours. Own structure. |
| LO 5.2.C (p133) | `specs/framework/unit-5.yaml:245`; `study/checklist.md:92` ("Given a requirement for protecting an application or its data, choose the access control model that meets it.") | **resolved** | Run 3, the term "access control model"; LCS 0.30 (0.67); 4 of 11 source words in order. Clause order reversed. |
| LO 1.5.A (p48) | `specs/framework/unit-1.yaml:281`; `study/checklist.md:26` ("Describe the ways AI tools help defenders protect data, applications and networks.") | **resolved** | Run 2; LCS 0.40 (0.40); 5 of 15 source words in order. The sentence keeps the source's subject–verb–object order; the three objects are in exact reverse order. Content-word containment rose from 0.40 to 0.70. It was the least close of the four at rc-1 and its measures are below every threshold used here. |

### 2.4 Knowledge paraphrases in the index

All 43 listed `paraphrase:` lines changed. Columns give rc-1 → rc-2 values
against the same-code statement.

Summary over the 43 lines: median LCS 0.52 → 0.35; median share ≥3 0.39 → 0.20;
lines with share ≥3 of 0.40 or more, 21 → 2; lines with LCS of 0.60 or more,
18 → 3; **lines with a run of 6 or more, 0 → 5; longest run 5 → 9**. LCS rose on
9 lines and the longest run rose on 7.

Verdict counts: **27 resolved, 12 partly resolved, 4 not resolved.**

| Line | Code | Page | Run | LCS | LCS-src | Share ≥3 | Verdict | What was seen |
|---|---|---|---|---|---|---|---|---|
| `unit-1.yaml:103` | EK 1.2.B.1 | p42 | 4 → 4 | 0.43 → 0.41 | 0.27 → 0.27 | 0.18 → 0.14 | resolved | Restructured. |
| `unit-1.yaml:168` | EK 1.3.B.2 | p45 | 5 → 4 | 0.52 → 0.48 | 0.42 → 0.42 | 0.41 → 0.33 | partly resolved | Facts still run in the source's order; the attack's name moved to the end. |
| `unit-1.yaml:242` | EK 1.4.A.6 | p47 | 3 → 3 | 0.57 → 0.33 | 0.59 → 0.32 | 0.21 → 0.10 | resolved | Three uses listed in exact reverse of the source's order. |
| `unit-1.yaml:252` | EK 1.4.B.1 | p47 | 5 → 5 | 0.19 → 0.41 | 0.14 → 0.33 | 0.41 → 0.24 | resolved | Two short phrases kept: "close friends and relatives" (4), "a secret word or phrase" (5). |
| `unit-1.yaml:258` | EK 1.4.B.2 | p47 | 4 → 3 | 0.32 → 0.47 | 0.29 → 0.43 | 0.38 → 0.22 | partly resolved | Now two sentences in the source's order (instruction, then the cloned-voice condition). At rc-1 the order was reversed. |
| `unit-1.yaml:285` | EK 1.5.A.1 | p48 | 4 → 6 | 0.45 → 0.30 | 0.43 → 0.33 | 0.36 → 0.28 | partly resolved | Sentence order swapped, but the rewrite introduced a 6-word run: "firewall rules and access controls, and". At rc-1 the two items were in the other order (run 4). |
| `unit-1.yaml:292` | EK 1.5.A.2 | p48 | 3 → 3 | 0.46 → 0.24 | 0.38 → 0.25 | 0.12 → 0.10 | resolved | Restructured. |
| `unit-2.yaml:166` | EK 2.1.D.3 | p57 | 5 → 2 | 0.62 → 0.40 | 0.31 → 0.25 | 0.50 → 0.00 | resolved | Restructured. |
| `unit-2.yaml:179` | EK 2.1.D.5 | p58 | 4 → 1 | 0.45 → 0.20 | 0.11 → 0.06 | 0.39 → 0.00 | resolved | Restructured. |
| `unit-2.yaml:228` | EK 2.1.E.5 | p59 | 4 → 4 | 0.50 → 0.67 | 0.38 → 0.50 | 0.45 → 0.32 | **not resolved** | The three facts (what remains, the tolerated level, what acceptance admits) are now in the source's order. At rc-1 they were reversed. |
| `unit-2.yaml:250` | EK 2.1.F.2 | p60 | 4 → 4 | 0.67 → 0.29 | 0.23 → 0.13 | 0.46 → 0.29 | resolved | Three control types in exact reverse of the source's order. |
| `unit-2.yaml:315` | EK 2.2.A.3 | p63 | 5 → 3 | 0.73 → 0.31 | 0.47 → 0.24 | 0.42 → 0.13 | resolved | Restructured. |
| `unit-2.yaml:322` | EK 2.2.A.4 | p63 | 3 → 2 | 0.67 → 0.35 | 0.42 → 0.25 | 0.22 → 0.00 | resolved | Restructured. |
| `unit-2.yaml:494` | EK 2.4.A.2 | p68 | 4 → 1 | 0.57 → 0.25 | 0.44 → 0.22 | 0.36 → 0.00 | resolved | Restructured. |
| `unit-2.yaml:546` | EK 2.4.C.1 | p69 | 5 → 5 | 0.45 → 0.66 | 0.38 → 0.56 | 0.57 → 0.24 | **not resolved** | Monitoring, face-recognition alerts, then footage after a breach: now the source's order. At rc-1 the breach came first. Run "paired with facial recognition software" (5). |
| `unit-3.yaml:19` | EK 3.1.A.1 | p76 | 5 → 5 | 0.37 → 0.42 | 0.30 → 0.34 | 0.44 → 0.37 | partly resolved | Opens with our own label sentence; the four sentences after it keep the source's sequence. |
| `unit-3.yaml:33` | EK 3.1.A.3 | p77 | 5 → 8 | 0.35 → 0.58 | 0.29 → 0.42 | 0.40 → 0.28 | **not resolved** | Now in the source's order, and the rewrite introduced an 8-word run: "an authoritative name server (NS) and plants a". |
| `unit-3.yaml:40` | EK 3.1.A.4 | p77 | 5 → 6 | 0.46 → 0.45 | 0.37 → 0.35 | 0.36 → 0.39 | partly resolved | Definitions moved to the front. The rewrite introduced a 6-word run: "to the network's broadcast address, the". |
| `unit-3.yaml:69` | EK 3.1.B.4 | p78 | 5 → 3 | 0.41 → 0.33 | 0.35 → 0.27 | 0.52 → 0.17 | resolved | Restructured. |
| `unit-3.yaml:116` | EK 3.1.C.4 | p79 | 5 → 4 | 0.69 → 0.50 | 0.30 → 0.22 | 0.45 → 0.25 | partly resolved | Same clause skeleton; the three methods are in exact reverse order. |
| `unit-3.yaml:154` | EK 3.2.A.2 | p80 | 4 → 3 | 0.62 → 0.20 | 0.47 → 0.12 | 0.34 → 0.09 | resolved | Own examples; see section 2.5. |
| `unit-3.yaml:167` | EK 3.2.A.4 | p81 | 5 → 4 | 0.66 → 0.41 | 0.48 → 0.32 | 0.33 → 0.24 | partly resolved | Own examples except one provision kept from the source statement (sign-in through EAP checked by an approved authentication server); see section 2.5. |
| `unit-3.yaml:247` | EK 3.3.B.3 | p83 | 5 → 5 | 0.73 → 0.45 | 0.44 → 0.28 | 0.47 → 0.53 | partly resolved | Clauses swapped; 53% of the line's words still sit in shared runs of 3 or more (47% at rc-1). Run "different security policies and controls" (5). |
| `unit-3.yaml:286` | EK 3.4.A.4 | p85 | 5 → 5 | 0.37 → 0.47 | 0.35 → 0.45 | 0.50 → 0.39 | partly resolved | Clause order swapped; the three added features are now in the source's order (reversed at rc-1). |
| `unit-3.yaml:297` | EK 3.4.B.1 | p85 | 5 → 9 | 0.33 → 0.69 | 0.28 → 0.61 | 0.36 → 0.33 | **not resolved** | Follows the source sentence from subject to object. The rewrite introduced a 9-word run: "called an access control list (ACL), that a firewall". 15 of the source's 26 words (58%) appear in ours in order. |
| `unit-3.yaml:392` | EK 3.5.A.3 | p89 | 4 → 7 | 0.62 → 0.46 | 0.42 → 0.35 | 0.32 → 0.38 | partly resolved | Same skeleton, three actions in exact reverse order. The rewrite introduced a 7-word run: "blocking specific IP or MAC addresses, or". |
| `unit-3.yaml:490` | EK 3.5.D.4 | p92 | 5 → 3 | 0.62 → 0.29 | 0.41 → 0.22 | 0.47 → 0.20 | resolved | Restructured. |
| `unit-4.yaml:40` | EK 4.1.A.3 | p102 | 3 → 2 | 0.38 → 0.25 | 0.14 → 0.14 | 0.40 → 0.00 | resolved | Restructured. |
| `unit-4.yaml:59` (was :58) | EK 4.1.A.5 | p103 | 4 → 3 | 0.52 → 0.33 | 0.28 → 0.15 | 0.24 → 0.09 | resolved | Restructured. |
| `unit-4.yaml:356` | EK 4.2.C.3 | p109 | 5 → 3 | 0.58 → 0.17 | 0.52 → 0.19 | 0.25 → 0.07 | resolved | Restructured. |
| `unit-4.yaml:554` | EK 4.3.D.4 | p116 | 4 → 2 | 0.73 → 0.25 | 0.50 → 0.19 | 0.37 → 0.00 | resolved | Five match fields in exact reverse of the source's order. |
| `unit-4.yaml:601` | EK 4.4.A.4 | p117 | 4 → 3 | 0.68 → 0.28 | 0.38 → 0.13 | 0.26 → 0.09 | resolved | Three log sources in reverse order. |
| `unit-4.yaml:668` | EK 4.4.C.2 | p119 | 4 → 5 | 0.63 → 0.28 | 0.34 → 0.20 | 0.37 → 0.12 | resolved | Run "an attack at the device" (5). |
| `unit-4.yaml:677` | EK 4.4.C.3 | p119 | 3 → 3 | 0.60 → 0.42 | 0.19 → 0.16 | 0.43 → 0.20 | resolved | Restructured. |
| `unit-5.yaml:51` | EK 5.1.B.1 | p127 | 4 → 3 | 0.83 → 0.29 | 0.45 → 0.23 | 0.35 → 0.11 | resolved | Restructured. |
| `unit-5.yaml:266` (was :265) | EK 5.2.C.3 | p133 | 5 → 5 | 0.69 → 0.45 | 0.31 → 0.22 | 0.40 → 0.26 | partly resolved | Layering fact moved first. The rewrite introduced the source's verb phrase "checks a set of rules" (5; "evaluates" at rc-1). The working-hours condition is kept from rc-1. |
| `unit-5.yaml:272` (was :271) | EK 5.2.C.4 | p134 | 4 → 4 | 0.60 → 0.36 | 0.24 → 0.16 | 0.44 → 0.20 | resolved | Restructured. |
| `unit-5.yaml:388` (was :387) | EK 5.3.A.1 | p139 | 5 → 4 | 0.43 → 0.38 | 0.41 → 0.36 | 0.48 → 0.31 | resolved | Restructured. |
| `unit-5.yaml:483` (was :482) | EK 5.4.A.1 | p142 | 4 → 4 | 0.50 → 0.21 | 0.60 → 0.30 | 0.41 → 0.19 | resolved | Restructured. |
| `unit-5.yaml:501` (was :500) | EK 5.4.A.3 | p142 | 4 → 5 | 0.35 → 0.55 | 0.17 → 0.31 | 0.37 → 0.47 | partly resolved | The first sentence now follows one source sentence clause for clause (16 of its 22 words in the source's order; run "if the private key is", 5). Statement order differs from the source. |
| `unit-5.yaml:640` (was :637) | EK 5.5.B.1 | p147 | 5 → 2 | 0.44 → 0.17 | 0.50 → 0.17 | 0.20 → 0.00 | resolved | Three characters in exact reverse order. |
| `unit-5.yaml:720` (was :717) | EK 5.6.B.3 | p149 | 3 → 3 | 0.73 → 0.31 | 0.44 → 0.22 | 0.43 → 0.13 | resolved | Four data categories in exact reverse order. |
| `unit-5.yaml:741` (was :738) | EK 5.6.C.2 | p149 | 3 → 3 | 0.50 → 0.26 | 0.33 → 0.20 | 0.31 → 0.24 | resolved | Three alerting tools in exact reverse order. |

The shipped guide, glossary and reference text built on these statements was
scanned on its changed lines (section 3) and none of the runs above appears
there. The guide sentence for EK 3.4.B.1 is resolved (section 2.2); only its
index line regressed.

### 2.5 Source examples reused in our text

| Item (rc-1 id) | Our new location | Verdict | Measurement |
|---|---|---|---|
| Device-risk aside (S-10) | `study/guides/unit-4.md:66` ("**Rate the device, not the flaw.** …") | **resolved** | Against the three examples on p105: different devices, no service or port named, own reasoning (one finding on two machines). No attribution to the framework. No shared run of 4 or more words. |
| Device cases stored in the index (S-15) | `specs/framework/unit-4.yaml:178–200`, `:739–740` | **resolved** | The three "framework's example" sentences and the example in the open point are removed. The criteria sentences stay; they were there at rc-1 (note `fable-rc2-A08`). |
| Data-risk aside (S-11) | `study/guides/unit-5.md:152–158` ("Try the criteria on a fresh case. …") | **resolved** | Against the example under EK 5.1.C.4 (p130): different data, no owner, and a second step that changes the rating. No attribution to the framework. No shared run of 4 or more words. The storage condition, a share with no password and no encryption, is kept from the rc-1 passage (note `fable-rc2-A10`). |
| Data cases stored in the index (S-15) | `specs/framework/unit-5.yaml:151`, `:159`, `:167` | **resolved** | The three "framework's example" sentences are removed; the criteria stay. |
| Scam premise | `study/guides/unit-1.md`, the worked example and its table (34 added lines; premise in the first added paragraph, "Leah Neri, a close friend, …") | **resolved** | Against EK 1.4.A.1 and 1.4.B.1 (pp46–47): the premise is now a friend, a video clip and a request to upload files. No relative, no request for money. The defence (a secret word agreed in advance, a second independent check) is kept, as asked. No shared run of 4 or more words on the added lines. |
| Policy category examples | Table rows `study/guides/unit-3.md:140–143`; paragraph `:145`; index `specs/framework/unit-3.yaml:147`, `:154`, `:160`, `:167` | **partly resolved** | Against EK 3.2.A.1–3.2.A.4 (pp80–81). Router, switch and VPN rows and their index lines now carry our own examples; none of the source's listed provisions is in them. The wireless row and `unit-3.yaml:167` keep one of the source's three wireless provisions: sign-in through EAP checked by an approved authentication server (shared runs: the spelled-out term, 4 words, and "approved authentication server", 3). The other two wireless provisions are gone. The paragraph at `:145` then names three more of the source's listed provisions as further examples ("One might forbid split tunneling on the VPN. Another might switch off a service nobody uses, such as Telnet, or send every administrator login to a central authentication server instead of local user accounts."), in our wording; longest shared run 2. Finding `fable-rc2-A04`. |
| Command arguments (S-14) | `study/reference/crypto-and-hashing.md:77–211` (50 changed lines, among them `:77–78`, `:98–103`, `:118–121`, `:149–156`, `:172–174`); `study/guides/unit-5.md:608–621`, `:814–822`; `specs/framework/unit-5.yaml` `commands:` under EK 5.3.B.4, 5.4.C.3 and 5.6.D.2; `study/drills/unit-5/topic-5.3/items/q02.yaml:17`, `worksheet.md:20` | **resolved at every listed location** | Against pp140, 144 and 150: input, output and key file names and the example password are ours throughout and consistent between the sheet, the guide and the index. Longest shared run on these lines is 7 words, the command form up to its first argument ("openssl enc -aes-128-cbc -e -in"; 13 at rc-1). The key-pair commands share no run of 6 or more (12 at rc-1). An unchanged block in the same sheet, not in the issue's list, still uses a source file name (finding `fable-rc2-A05`). |
| Rules stored in the index (S-15) | `specs/framework/unit-3.yaml:354–355`, `:363–364` | **resolved** | Against pp86–87: four rules with our own address blocks. No run of 6 or more (11 at rc-1); the longest is 5 words of rule notation. The first pair uses the same two port numbers as the source's pair with the actions exchanged (note `fable-rc2-A10`). |

### 2.6 Count of rows

| Group | Rows | Resolved | Partly resolved | Not resolved |
|---|--:|--:|--:|--:|
| Blocking items (2.1) | 3 | 3 | 0 | 0 |
| Prose around a term (2.2) | 14 | 12 | 2 | 0 |
| Objective lines (2.3) | 4 | 4 | 0 | 0 |
| Index paraphrases (2.4) | 43 | 27 | 12 | 4 |
| Source examples (2.5) | 8 | 7 | 1 | 0 |
| **All** | **72** | **53** | **15** | **4** |

## 3. Shared runs over the changed hunks

Runs with at least one word on a changed line. "Outside" = Hdr + LO + Prose.

| Changed lines in | Side | Words | Longest run | Longest outside terms and commands | Runs ≥6 | Cmd | Term | Hdr | LO | Prose | **Outside** |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Guides, reference sheets, glossary, checklist, figure | before | 2,937 | 13 (Cmd) | 10 | 31 | 22 | 1 | 0 | 1 | 7 | **8** |
| Guides, reference sheets, glossary, checklist, figure | after | 3,681 | 7 (Cmd) | 6 | 11 | 10 | 0 | 0 | 0 | 1 | **1** |
| Framework index | before | 2,245 | 13 (Cmd) | 6 | 13 | 10 | 2 | 0 | 0 | 1 | **1** |
| Framework index | after | 2,286 | 10 (Prose) | 10 | 9 | 2 | 1 | 0 | 0 | 6 | **6** |
| Topic drills (`study/drills/unit-N/`) | after | 532 | 7 (Cmd) | – | 2 | 2 | 0 | 0 | 0 | 0 | **0** |
| Generated drills (`study/drills/generated/`) | after | about 16,000 | 9 (Hdr) | 9 | 29 | 0 | 0 | 29 | 0 | 0 | **29** |

Distribution of all maximal runs on the added lines, hyphens split: guides and
the rest, 4 words: 30, 5: 9, 6: 4, 7: 7; index, 4: 37, 5: 21, 6: 3, 7: 3, 8: 1,
9: 1, 10: 1.

**Every run of six or more on an added line outside the drills:**

| Our location | Words | Class | Run (our text) | Reference |
|---|--:|---|---|---|
| `study/reference/crypto-and-hashing.md:216` | 6 | Prose | "also called a message digest function" | p106, EK 4.2.A.1 |
| `study/reference/crypto-and-hashing.md:77`, `:78`, `:100`, `:101`; `study/guides/unit-5.md:608`, `:609` | 7 | Cmd | "openssl enc -aes-128-cbc -e -in" and the `-d` form | p140, EK 5.3.B.4 |
| `study/reference/crypto-and-hashing.md:98`, `:149`, `:182` | 6 | Cmd | "openssl enc -aes-128-cbc -e" | p140 |
| `study/reference/crypto-and-hashing.md:299` | 7 | Cmd | "owner g group o others a all" (permission-letter legend) | p136, EK 5.2.D.7 |
| `specs/framework/unit-4.yaml:214` | 10 | Prose | "a cryptographic hash function, also called a message digest function" | p106, EK 4.2.A.1 |
| `specs/framework/unit-3.yaml:297` | 9 | Prose | "called an access control list (ACL), that a firewall" | p85, EK 3.4.B.1 |
| `specs/framework/unit-3.yaml:33` | 8 | Prose | "an authoritative name server (NS) and plants a" | p77, EK 3.1.A.3 |
| `specs/framework/unit-3.yaml:392` | 7 | Prose | "blocking specific IP or MAC addresses, or" | p89, EK 3.5.A.3 |
| `specs/framework/unit-1.yaml:285` | 6 | Prose | "firewall rules and access controls, and" | p48, EK 1.5.A.1 |
| `specs/framework/unit-3.yaml:40` | 6 | Prose | "to the network's broadcast address, the" | p77, EK 3.1.A.4 |
| `specs/framework/unit-3.yaml:40` | 6 | Term | "a distributed denial of service (DDoS)" | p77 |
| `specs/framework/unit-5.yaml:466`, `:467` | 7 | Cmd | "openssl enc -aes-128-cbc -e -in" and the `-d` form | p140 |

Four of the six Prose runs in the index have a term at their core (the two
function names, the list name with its abbreviation, the server role with its
abbreviation, the address term). They are classed Prose because each carries
two or more of the source's surrounding words, which is more than the Term
class allows.

Drills. The two topic-drill runs are the same command form as above
(`items/q02.yaml:17`, `worksheet.md:20`). All 29 generated-drill runs are the
header row of the rule table with the first cells after it ("direction protocol
port source 1 allow …", 6 to 9 words, in `study/drills/generated/rule-swap/`);
the column order was accepted as a method of operation (rc-1 S-16). There were
32 such runs on the removed lines.

## 4. The two additional edits outside the #317 list

| Edit | Our location | Verdict | Measurement |
|---|---|---|---|
| Reference sheet, example 2 | `study/reference/permissions.md:111–114`, `:120`, `:126–127` (`chmod 615 sample` and its explanation) | **independent; no source value remains** | At the base this example used one of the source's three numeric modes (p135). The new mode is not one of them, and the explanation is rewritten for the new digits. No shared run of 4 or more words on these lines. |
| Reference sheet, example 9 | `study/reference/permissions.md:228–230`, `:234`, `:236`, `:241–243` (`chmod 744 binder`, then `chmod go+x binder`, ending at 755) | **independent; no source value remains** | At the base this example used the source's symbolic operand (p136) and ended at one of the source's numeric modes. Both are gone from these lines. Longest shared run: 4 words ("the group and others"). |
| Reference sheet, the `go+x` line | `study/reference/permissions.md:83–84` (check 2 under "Two checks keep a symbolic change narrow") | **independent** | The operand in the explanation now matches example 9 and is not the source's. Longest shared run: 4 words ("the group and others"). |
| Regenerated glossary lines | `study/glossary.md:14`, `:16`, `:180`, `:200`, `:289`, `:372`, `:698`, `:729`, `:803`, `:866` | **derived, consistent** | Each of the 10 changed entries is a guide sentence verbatim (checked by string match against the guides). Their verdicts are those of the guide sentences in sections 2.1 and 2.2: all resolved. No run of 6 or more on these lines. |
| Regenerated checklist lines | `study/checklist.md:26`, `:31`, `:61`, `:92` | **derived, consistent** | Each equals the index objective line (section 2.3). The 7-word LO-opener run at `:61` is gone. |

One unchanged line in the same sheet still sets a mode equal to one of the
source's three, on our own file name, as the second step of a sequence
(`study/reference/permissions.md:153`). It is not on a changed line and the
mode is a common one (note `fable-rc2-A10`).

## 5. New passages in the changed hunks

339 passages lie on or beside a changed line outside the drills, and 336 of
them pair with a reference sentence. Against that sentence: F below 0.30 for
200, 0.30 to 0.49 for 123, 0.50 or more for 13; longest shared run 0 to 2 words
for 265 passages, 3 or 4 for 50, 5 or more for 21.

The 31 passages with F of 0.50 or more or a run of 5 or more were all read, and
so were the 19 others with F of 0.42 or more:

- 17 are index lines: those in sections 2.2 and 2.4, the VPN policy line
  `specs/framework/unit-3.yaml:160` (run 5, LCS 0.31, own examples), and the
  three `classification:` lines in note `fable-rc2-A08`.
- 8 are the permission-letter legend from section 3 or key-term entries whose
  shared words are the term itself (for example "An **indicator of compromise
  (IoC)** is a clue to intrusion.", run 6 with the abbreviation, at
  `study/guides/unit-3.md:522` and `unit-4.md:439`; unchanged text beside a
  changed sentence).
- 4 are chance pairings with unrelated reference lines (a topic title paired
  with an objective line, a scoring note paired with a short sentence).
- 2 are the passages in findings `fable-rc2-A02` (the sheet's hash sentence)
  and `fable-rc2-A04` (the split-tunneling sentence).

No other new passage in the guides, reference sheets, glossary, checklist or
figure tracks a source sentence, and no new worked example or aside retells a
source example. The figure's 16 labels, title and description share no run of
4 or more words with the reference.

## 6. Findings

Reference fragments in this table are shared runs and are also our own text.

### 6.1 Blocking

None.

### 6.2 Should review

| Id | Severity | Class | Our location | Reference location | Measurement | Description |
|---|---|---|---|---|---|---|
| fable-rc2-A01 | should-review | EK wording in the framework index (R5); #317 item not resolved | `specs/framework/unit-3.yaml:297` (EK 3.4.B.1); `specs/framework/unit-3.yaml:33` (EK 3.1.A.3); `specs/framework/unit-2.yaml:546` (EK 2.4.C.1); `specs/framework/unit-2.yaml:228` (EK 2.1.E.5) | p85; p77; p69; p59, the same-code statement | `:297`: run 9 (was 5), LCS 0.69 (0.33), 15 of the source's 26 words in order (58%), 61% of its content words. `:33`: run 8 (5), LCS 0.58 (0.35). `:546`: run 5, LCS 0.66 (0.45), LCS-src 0.56. `:228`: run 4, LCS 0.67 (0.50). | Four index paraphrases that #317 asked to be restructured now follow their source statement more closely than at rc-1. In each, the rewrite put the facts back into the order the statement gives them; two also gained a long shared phrase around a term. `:297` is one sentence that runs from the same subject through the same named list to the same object; by the numbers it sits at the edge of this report's blocking rule (58% of the source's words in order, 61% of its content words, run 9), and it is not blocking because the index is not shipped. Each of the four needs a different arrangement of its facts than the statement's, and `:297` and `:33` need the words either side of the term to be their own. The guide sentence for the first statement (`study/guides/unit-3.md:337`) is already resolved and shows it can be done. |
| fable-rc2-A02 | should-review | sentence tracks source; #317 item partly resolved (rc-1 S-06) | `study/reference/crypto-and-hashing.md:216`, second sentence; `specs/framework/unit-4.yaml:214` | p106, EK 4.2.A.1 | Sheet: run 6 "also called a message digest function"; the output's three names in the source's order (run 4). Index: run 10 "a cryptographic hash function, also called a message digest function" (6 at rc-1); six of six source algorithm names kept. | The definition was rebuilt and the sheet's algorithm list is now our own choice. Two things remain. The sheet's second sentence still gives the output's three alternative names as one list in the source's order and attaches the function's second name with the source's connecting words. The index line opens with the function's two names joined exactly as in the source, and still lists all six of the source's algorithm names (reordered) in the paraphrase and in `terms:`, although #317 asked for our own selection. In the index the first clause needs its own way of introducing the two names, and the algorithm list needs to be a selection; in the sheet the naming sentence needs its own shape. |
| fable-rc2-A03 | should-review | shared prose run introduced by the rewrite (index) | `specs/framework/unit-3.yaml:392` (EK 3.5.A.3); `specs/framework/unit-1.yaml:285` (EK 1.5.A.1); `specs/framework/unit-3.yaml:40` (EK 3.1.A.4) | p89; p48; p77 | Runs of 7, 6 and 6 words where the rc-1 lines had 4, 4 and 5: "blocking specific IP or MAC addresses, or"; "firewall rules and access controls, and"; "to the network's broadcast address, the". | Three more listed index lines were restructured as asked, but each picked up a source phrase of six or seven words that the rc-1 line did not have. In the first two the phrase is a list item or a pair of items worded and ordered as in the statement; in the third it is the words around an address term. The sentences are otherwise their own. Each phrase needs rewording or reordering so that no six-word stretch is the statement's. |
| fable-rc2-A04 | should-review | source list items kept as examples; #317 item partly resolved | `study/guides/unit-3.md:143` (wireless row, second example) with `specs/framework/unit-3.yaml:167`; `study/guides/unit-3.md:145`, sixth and seventh sentences | pp80–81, the provisions listed under EK 3.2.A.1, 3.2.A.3 and 3.2.A.4 | One of the source's three wireless provisions kept in the row and the index (shared runs of 4 and 3 words, both names of things). Three more source provisions named in one new paragraph; longest shared run 2 words; nearest-sentence F 0.50 on a 7-word sentence. | #317 asked for our own examples in each of the four policy categories, "in particular the two technical requirements in the last row". Three rows now have only our examples. The last row dropped two of the source's provisions and kept the third. A new paragraph after the table then names three of the provisions that were removed from the router and VPN rows, as further examples, in our own words. These provisions are what the knowledge statements list, so a guide may need to teach them; whether they may stay as named examples, and whether the last row should keep its one, is the owner's call. The wording is not the issue here; the selection is. |
| fable-rc2-A05 | should-review | example command argument left outside the fix list (rc-1 S-14 class) | `study/reference/crypto-and-hashing.md:243–249` (runnable block: the file name in seven commands, three of them `sha256sum testfile`), `:253–255` (its output); `study/reference/log-indicators.md:166`, `:173`, `:177` (the same file name in an exhibit and its reading) | p150, the hash command example under EK 5.6.D.2 | The three-times-repeated command equals the source's shell hash command including its file name (2 words). Not on a changed line. | #317 asked for the source's file names in the encryption, key-pair and hash commands to be replaced with ours "consistently", and listed the locations from my rc-1 report. Every listed location is fixed. One runnable block further down the same sheet, and one exhibit in another sheet, still use the source's hash-example file name. My rc-1 list did not include these lines, so the fix could not have covered them. The name is a plain one and the overlap is two words; it is reported because the rest of the sheet now uses our own name for the same job. Use the sheet's own file name there as well if consistency is wanted. |

### 6.3 Notes

| Id | Severity | Class | Our location | Reference location | Measurement | Description |
|---|---|---|---|---|---|---|
| fable-rc2-A06 | note | index paraphrases partly resolved | The 12 lines marked "partly resolved" in section 2.4, other than those in A01 and A03: `unit-1.yaml:168`, `:258`; `unit-3.yaml:19`, `:116`, `:167`, `:247`, `:286`; `unit-5.yaml:266`, `:501` | the same-code statement | LCS 0.41 to 0.55; runs 3 to 5; share ≥3 0.22 to 0.53 | Nine listed index lines were restructured but still sit at or over one of the thresholds in section 1.4, mostly because the facts keep the statement's sequence or a short source phrase survives beside a term. Four of them (`unit-1.yaml:258`, `unit-3.yaml:19`, `unit-3.yaml:286`, `unit-5.yaml:501`) moved toward the statement's order compared with rc-1 (LCS rose). None has a run of six or more. Listed so the owner can see the residue; each is weaker than the rc-1 finding it came from. |
| fable-rc2-A07 | note | mirrored lists | Index lines `unit-1.yaml:242`; `unit-2.yaml:250`; `unit-3.yaml:116`, `:392`; `unit-4.yaml:554`, `:601`; `unit-5.yaml:640`, `:720`, `:741`; objective LO 1.5.A at `unit-1.yaml:281` and `study/checklist.md:26` | the same-code statement | 10 rewritten lines give a list of 3 to 5 items in exactly the reverse of the statement's order | #317 asked for our own order where a paraphrase lists items. In ten lines the new order is the statement's order read backwards. The items are the statement's facts, so the selection cannot change; the measured order overlap is low. Reported as a pattern only: a reversed list is still positioned by the source's list. |
| fable-rc2-A08 | note | wording already present at rc-1, on changed lines | `specs/framework/unit-4.yaml:184`, `:193`; `specs/framework/unit-5.yaml:151` (`classification:` fields) | p105, EK 4.1.D.2 and 4.1.D.3; p130, EK 5.1.C.2 | F 0.53, 0.63 and 0.61; LCS 0.62, 0.75 and 0.77 of our content words; runs 5, 5 and 4 ("sensitive data or critical operations"; "less likely to be exploited") | The fix removed the stored example sentence from each of these fields. The criterion sentence left behind was already there at rc-1 and was not changed. Each is a short restatement of the statement's criterion in nearly its order. Not introduced by the delta and not in #317; listed because the lines are in the changed hunks. |
| fable-rc2-A09 | note | index content (outside this audit) | `specs/framework/unit-3.yaml:147`, `:154`, `:160`, `:167` | pp80–81 | Read, not measured | The four policy paraphrases now describe our own example provisions. The provisions the statements themselves list survive only as entries in `terms:` and in two `classification:` notes. A writer working from the index alone no longer sees them as statement content in the paraphrase. This is a coverage and accuracy question for the clean-room reviewer, not a similarity finding. |
| fable-rc2-A10 | note | particulars kept or coinciding | `study/guides/unit-5.md:152–153` (a share with no password and no encryption); `specs/framework/unit-3.yaml:354–355` (first rule pair); `study/guides/unit-5.md:109–110` (picture folder behind a web application); `study/reference/permissions.md:153`; `study/drills/generated/chmod/seed-03-12.md:13`, `seed-10-12.md:48` | p130; p86; p129; pp135–136 | One particular each | Small overlaps left after the examples were replaced. The data-risk case keeps the rc-1 passage's storage condition, which is also the source example's, with different data and reasoning. The first stored rule pair uses the same two port numbers as the source's pair, with the actions exchanged and our addresses. The traversal case is still a picture folder served by a web application, the usual setting for this attack. One unchanged sheet line sets a mode that equals one of the source's three. Two generated drill files contain a symbolic operand and a mode equal to the source's, on our file name; generated drills belong to #103. None of these retells a source example. |
| fable-rc2-A11 | note | expected matches | Section 3: 12 Cmd runs and 1 Term run outside the drills; 2 Cmd runs in topic drills; 29 Hdr runs in generated drills | pp77, 136, 140, 158 | Runs of 6 to 9 words | Command forms up to their first argument, the permission-letter legend, one spelled-out abbreviation and the rule-table header row. Methods of operation or names (Constraint 7; rc-1 S-16 accepted). |

## 7. Status of every filed rc-1 finding in this area

| rc-1 finding | Status at rc-2 |
|---|---|
| B-01 (blocking), cost-effective definition | **resolved** |
| S-01 ACL sentence (guide) | resolved |
| S-02 firewall placement | resolved |
| S-03 Smurf indicator cell | resolved |
| S-04 vulnerability scanner (guide and index) | resolved |
| S-05 hybrid detection, three places | resolved |
| S-06 hash definition and algorithm list | **partly resolved** (`fable-rc2-A02`) |
| S-07 five key-term definitions | resolved, all five |
| S-08 four objective lines | resolved, all four |
| S-09 index paraphrases (43 lines filed) | 27 resolved, 12 partly resolved, **4 not resolved** (`fable-rc2-A01`, `A03`, `A06`) |
| S-10 device-risk aside | resolved |
| S-11 data-risk aside | resolved |
| S-12 / E3 traversal example and figure | resolved |
| S-13 / T1 permissions examples | resolved |
| S-14 command arguments | resolved at every listed location; residual outside the list (`fable-rc2-A05`) |
| S-15 source examples stored in the index | resolved |
| Scam premise and policy category examples (filed in #317 from the other audit) | scam premise resolved; policy examples **partly resolved** (`fable-rc2-A04`) |
| N-04 two-category phrase | resolved |
| S-16, S-17, N-01 to N-12 other than N-04 | accepted as is by the orchestrator; not re-examined |

## 8. Limits of this re-audit

- Only changed hunks were examined, as the brief asks. Unchanged text was not
  re-measured, except where a search for leftover example values reached it
  (`fable-rc2-A05`, `A10`).
- No release bundle was built or read for rc-2. Built PDFs were not checked;
  the glossary and checklist were checked against their sources by string
  match.
- Drill question text is outside this audit (#103). Drill files were scanned
  for shared runs only.
- The other auditor's reports were not read.
- Technical accuracy was not assessed. Note `fable-rc2-A09` flags one place
  where the fix may have changed what the index records.
- The verdict thresholds in section 1.4 are mine. A different cut-off would
  move lines between "resolved" and "partly resolved"; the measurements in
  section 2.4 are given so the owner can apply another one.

## Re-check after #331 (8de68421)

Room: ROOM-DIRTY-AUDIT, read-only, same auditor. This section covers only the
lines changed by #331 and measures them with the method, normalization and
thresholds of sections 1.4 and 1.5 above. It proposes no wording.

### R.1 Result in brief

| Severity | Count | Classes |
|---|--:|---|
| blocking | 0 | – |
| should-review | 0 | – |
| note | 3 | index lines that moved toward the statement's order 1 · residue inside resolved lines 1 · expected matches 1 |

- **No changed line has a shared prose run of six or more words.** Before the
  change the same lines had seven such runs (10, 9, 8, 7, 6, 6 in the index and
  6 in the sheet). The longest prose run on a changed line is now 4 words.
- **No changed line newly tracks a source statement** in wording: by the rule
  of section 1.4 none is "not resolved", and none gained shared wording.
- Five index lines moved toward their statement's *order* while their wording
  moved away (note `fable-rc2-A12`). One of them, `unit-2.yaml:250`, crosses a
  numeric threshold (LCS 0.54).
- Of 25 rows: **19 resolved, 4 partly resolved, 0 not resolved**, and 2 lines
  for which I had raised nothing at rc-2. One of those two still has nothing to
  file; the other is one of the five in note `A12`.
- rc-2 findings `A01`, `A02`, `A03` (as to the runs) and `A05` are resolved.

### R.2 What was checked

| Item | Value |
|---|---|
| Checked commit | `8de6842180f1c2b44d8ac81a1e2027fd522d8ada` (`integrate/rc2`, PR #331) |
| Base | `f107890f`. Its `specs/` and `study/` trees equal those of the rc-2 audited commit `d598909` (`git diff d598909 f107890f -- specs study` is empty), so the "rc-2" values below are the values in section 2. |
| Scope | `git diff f107890f 8de68421 -- specs/framework study/reference study/checklist.md`: 8 files, 37 changed lines. 21 knowledge paraphrases and 1 objective line in the index, the `terms:` list under EK 4.2.A.1, 1 checklist line, 1 prose line and 10 command or output lines in the crypto sheet, 3 lines in the log sheet. |
| Branch | `audit/rc2-317-fable`, created at the checked commit |
| HEAD before and after | `8de6842180f1c2b44d8ac81a1e2027fd522d8ada` both times; the only commit on top is the one that adds this section |
| References | The three files of section 1.3, same SHA-256 values, re-verified today |
| Tools | The rc-2 scripts, re-run unchanged apart from the commit range. They reproduce the rc-2 values of sections 2.2 to 2.4 for every line below. |
| Date | 2026-12-20 |

Columns in R.3: *Run* is the longest exact word run shared with the same-code
statement; a whole-reference scan of the changed lines found nothing longer on
any line. *In order* is the count of the statement's words that appear in our
line in the same order. *Sequence* was counted as at rc-2: by reading, and only
where the order measures support it (every line counted for sequence at rc-2
had LCS of 0.42 or more; here LCS or LCS-src of 0.40 or more).

### R.3 One row per changed line

Values are rc-2 → now. "rc-2" is the status and finding id from sections 2 and 6.

#### Framework index

| Our location | Code | rc-2 | Run | LCS | LCS-src | Share ≥3 | In order | Verdict | What was seen |
|---|---|---|---|---|---|---|---|---|---|
| `unit-1.yaml:103` | EK 1.2.B.1, p42 | resolved; none raised | 4 → 4 | 0.41 → 0.35 | 0.27 → 0.39 | 0.14 → 0.13 | 16 → 21 of 55 | **new: note** (`A12`) | The three habits now come in the statement's order (the pattern came last at rc-2). Names and dates are folded into the pattern as the origin of its parts, with our own instances. The pattern sentence is as close to its source item as it was (F 0.53 → 0.50; 15 → 14 of 35 words in order). Run: "a two-digit number". |
| `unit-1.yaml:242` | EK 1.4.A.6, p47 | resolved; A07 | 3 → 4 | 0.33 → 0.33 | 0.32 → 0.41 | 0.10 → 0.09 | 10 → 11 of 29 | **resolved** | Three sentences in two stages. The three uses are in neither the statement's order nor its reverse. Run: "existing application code to". |
| `unit-1.yaml:258` | EK 1.4.B.2, p47 | partly; A06 | 3 → 4 | 0.47 → 0.30 | 0.43 → 0.38 | 0.22 → 0.13 | 10 → 12 of 34 | **resolved** | The cloned-voice condition now leads and the instruction follows. Run: the term "a second authentication factor". |
| `unit-1.yaml:281`; `study/checklist.md:26` | LO 1.5.A, p48 | resolved; A07 | 2 → 1 | 0.40 → 0.31 | 0.36 → 0.36 | 0.00 → 0.00 | 5 → 5 of 15 | **resolved** | Own structure: one object as the end, the other two as means. No longer the reverse of the statement's list. Content-word containment 0.70 → 0.46. The checklist line equals the index line (string match). |
| `unit-1.yaml:285` | EK 1.5.A.1, p48 | partly; A03 | 6 → 4 | 0.30 → 0.27 | 0.33 → 0.33 | 0.28 → 0.09 | 9 → 9 of 31 | **resolved** | The filed 6-word run is gone and the two list items are replaced by our own instances. The two sentences are now in the statement's order (swapped at rc-2); no measure is near a threshold. Run: "a knowledgeable security technician", there at rc-2. |
| `unit-2.yaml:228` | EK 2.1.E.5, p59 | not resolved; A01 | 4 → 3 | 0.67 → 0.22 | 0.50 → 0.25 | 0.32 → 0.05 | 17 → 15 of 42 | **resolved** | The three facts are no longer in the statement's order. The three strategies are named with our own verbs in a different order. |
| `unit-2.yaml:250` | EK 2.1.F.2, p60 | resolved; A07 | 4 → 4 | 0.29 → 0.54 | 0.13 → 0.27 | 0.29 → 0.15 | 11 → 14 of 72 | **partly resolved** (`A12`) | No longer mirrored: the three types are now in the statement's own order, and LCS rose over the 0.45 threshold. It stands one hundredth under the "not resolved" line of 0.55. The framing is ours (two types named for a space, the third set apart) and none of the statement's example lists is used. Run: "the physical space and". |
| `unit-2.yaml:546` | EK 2.4.C.1, p69 | not resolved; A01 | 5 → 4 | 0.66 → 0.26 | 0.56 → 0.26 | 0.24 → 0.11 | 24 → 12 of 54 | **resolved** | Footage after a breach now comes first and live watching second, which is not the statement's order. The 5-word run is gone. The second sentence still follows the statement's breach sentence clause by clause (F 0.46; 9 of its 22 words in order; run "once a physical breach", there at rc-2). |
| `unit-3.yaml:33` | EK 3.1.A.3, p77 | not resolved; A01 | 8 → 5 | 0.58 → 0.25 | 0.42 → 0.29 | 0.28 → 0.21 | 26 → 20 of 76 | **resolved** | Opens from the user's side; the impersonation and the attack's name come last. The 8-word run is cut back to the term with its abbreviation, "an authoritative name server (NS)" (Term). |
| `unit-3.yaml:40` | EK 3.1.A.4, p77 | partly; A03 | 6 → 6 | 0.45 → 0.41 | 0.35 → 0.40 | 0.39 → 0.26 | 33 → 38 of 104 | **partly resolved** (`A12`) | The filed 6-word prose run is gone. The 6 that remains is the spelled-out abbreviation "a distributed denial of service (DDoS)" (Term, as at rc-2). The attack and its steps now lead and both definitions close the line, so five of the statement's six sentences are met in their order; at rc-2 the definitions led. LCS-src and the in-order count rose. |
| `unit-3.yaml:116` | EK 3.1.C.4, p79 | partly; A06, A07 | 4 → 4 | 0.50 → 0.24 | 0.22 → 0.22 | 0.25 → 0.11 | 11 → 12 of 63 | **resolved** | Three sentences grouped by what each route attacks; neither the statement's order nor its reverse. Run: "spoofing a legitimate device" (the listed term replaced our earlier verb). |
| `unit-3.yaml:286` | EK 3.4.A.4, p85 | partly; A06 | 5 → 5 | 0.47 → 0.39 | 0.45 → 0.60 | 0.39 → 0.27 | 10 → 17 of 31 | **partly resolved** (`A12`) | The three added features are regrouped, are no longer in the statement's order, and LCS is under 0.45. But the base filtering moved from the end of the line to the front, where the statement has it, and the first sentence follows the statement's first half (sentence LCS 0.64, F 0.45). 17 of the statement's 31 words now appear in order (55%; 32% at rc-2). Nearly all of them are the names of the five things the statement lists. Run: the term "a next-generation firewall (NGFW)". |
| `unit-3.yaml:297` | EK 3.4.B.1, p85 | not resolved; A01 | 9 → 4 | 0.69 → 0.26 | 0.61 → 0.28 | 0.33 → 0.12 | 15 → 9 of 26 | **resolved** | Inverted: the decision first, then the list, then who writes it. The only run left is the term "access control list (ACL)". |
| `unit-3.yaml:392` | EK 3.5.A.3, p89 | partly; A03, A07 | 7 → 4 | 0.46 → 0.31 | 0.35 → 0.29 | 0.38 → 0.08 | 19 → 12 of 49 | **resolved** | The 7-word run is gone. The three actions are reworded and in neither the statement's order nor its reverse. Run: the system's spelled-out name. |
| `unit-4.yaml:40` | EK 4.1.A.3, p102 | resolved; none raised | 2 → 2 | 0.25 → 0.18 | 0.14 → 0.14 | 0.00 → 0.00 | 3 → 4 of 29 | **new: nothing to file** | Own definition and three own examples, none of them the statement's. |
| `unit-4.yaml:213` (was :214) and the `terms:` list below it | EK 4.2.A.1, p106 | partly; A02 | 10 → 4 | 0.44 → 0.36 | 0.40 → 0.35 | 0.18 → 0.17 | 28 → 25 of 70 | **resolved** | The 10-word opening run is gone; the function's second name now comes after the output's names and by its own route. Five of the statement's six algorithm names remain, in our own order and grouping; the sixth is removed from the paraphrase and from `terms:`. Residue: the output's three names still arrive in the statement's order, spread over two sentences. Runs: "a cryptographic hash function" and "a message digest function" (terms with an article), "called a message digest". |
| `unit-4.yaml:552` (was :554) | EK 4.3.D.4, p116 | resolved; A07 | 2 → 2 | 0.25 → 0.32 | 0.19 → 0.38 | 0.00 → 0.00 | 8 → 8 of 25 | **resolved** | Split into "where" and "what". The fields are in neither the statement's order nor its reverse. |
| `unit-4.yaml:598` (was :601) | EK 4.4.A.4, p117 | resolved; A07 | 3 → 2 | 0.28 → 0.26 | 0.13 → 0.15 | 0.09 → 0.00 | 7 → 10 of 54 | **resolved** | Places first, indicators second. The three places are in neither the statement's order nor its reverse. |
| `unit-5.yaml:266` | EK 5.2.C.3, p133 | partly; A06 | 5 → 5 | 0.45 → 0.33 | 0.22 → 0.22 | 0.26 → 0.21 | 22 → 19 of 109 | **resolved** | Effect and our own example first, mechanism second. The working-hours condition kept at rc-2 is replaced by a different condition. The verb-phrase run is broken; the 5 that remains is the model's name with its abbreviation (Term). |
| `unit-5.yaml:640` | EK 5.5.B.1, p147 | resolved; A07 | 2 → 2 | 0.17 → 0.29 | 0.17 → 0.42 | 0.00 → 0.00 | 6 → 16 of 41 | **partly resolved** (`A12`) | No longer mirrored: the three characters are now in the statement's own order, with the two quotes grouped. The opening sentence is ours and the definition is turned around. Every numeric measure is under its threshold, but each one rose (in-order words 15% → 39%). |
| `unit-5.yaml:720` | EK 5.6.B.3, p149 | resolved; A07 | 3 → 3 | 0.31 → 0.14 | 0.22 → 0.17 | 0.13 → 0.08 | 5 → 6 of 30 | **resolved** | The four category names are replaced by two concrete cases of our own. |
| `unit-5.yaml:740` (was :741) | EK 5.6.C.2, p149 | resolved; A07 | 3 → 3 | 0.26 → 0.16 | 0.20 → 0.17 | 0.24 → 0.11 | 9 → 10 of 52 | **resolved** | Purpose first, live tools second, retrospective checks last. The tools are in neither the statement's order nor its reverse. |

Summary over the 21 knowledge lines: median LCS 0.44 → 0.29; median share ≥3
0.24 → 0.11; lines with LCS of 0.45 or more, 10 → 1; with LCS of 0.55 or more,
4 → 0; with a run of 6 or more against their own statement, 6 → 1 (the Term run
at `unit-3.yaml:40`); longest run 10 → 6. LCS rose on 3 lines (`unit-2.yaml:250`,
`unit-4.yaml:552`, `unit-5.yaml:640`), LCS-src on 8, and the longest run on 2
(3 → 4 both). Our lines grew from a median of 34 to 54 words, which lowers LCS
and share ≥3 by itself; LCS-src and the in-order count do not depend on our
length and are given for that reason.

#### Reference sheets

| Our location | Reference | rc-2 | Measurement | Verdict | What was seen |
|---|---|---|---|---|---|
| `study/reference/crypto-and-hashing.md:216` | p106, EK 4.2.A.1 | partly; A02 | Run 6 → 4; LCS 0.27 → 0.21; share ≥3 0.14 → 0.06; in order 18 → 16 of 70 | **resolved** | The naming sentence is replaced by two sentences of their own shape. "also called a message digest function" (6) and "checksum or message digest" (4) are gone. The names now arrive in a different order, each tied to where the reader meets it. Against any reference sentence the two new sentences reach F 0.37 and 0.27; their longest shared runs are 3 words (the term "message digest function") and 2. The 4 that remains is "a cryptographic hash function" in the first sentence, which did not change. |
| `study/reference/crypto-and-hashing.md:243–249`, `:253–255` | p150, the hash command example under EK 5.6.D.2 | A05 | File-name match 2 words → 0; Cmd run 6 → 6 | **resolved** | The file name is now the sheet's own name from its other blocks. It does not occur in the reference (0 hits in both extractions). The old name has 0 hits in `study/` and `specs/`. The Cmd run at `:243` and `:248`, "openssl enc -aes-128-cbc -e", is the command form and did not change. |
| `study/reference/log-indicators.md:166`, `:173`, `:177` | the same | A05 | No run of 4 or more | **resolved** | The same rename in the exhibit and in its reading. |

#### Count of rows

| Group | Rows | Resolved | Partly resolved | Not resolved | New (none raised at rc-2) |
|---|--:|--:|--:|--:|--:|
| Index knowledge lines | 21 | 15 | 4 | 0 | 2 |
| Objective line with its checklist line | 1 | 1 | 0 | 0 | 0 |
| Reference sheets | 3 | 3 | 0 | 0 | 0 |
| **All** | **25** | **19** | **4** | **0** | **2** |

### R.4 Shared runs on the changed lines

Runs with at least one word on a changed line, hyphens split, whole reference.

| Changed lines in | Side | Words | Longest run | Longest outside terms and commands | Runs ≥6 | Cmd | Term | Prose | **Outside** |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|
| Framework index | before | 849 | 10 (Prose) | 10 | 7 | 0 | 1 | 6 | **6** |
| Framework index | after | 1,287 | 6 (Term) | 4 | 1 | 0 | 1 | 0 | **0** |
| Reference sheets and checklist | before | 191 | 6 (Prose, Cmd) | 6 | 3 | 2 | 0 | 1 | **1** |
| Reference sheets and checklist | after | 216 | 6 (Cmd) | 4 | 2 | 2 | 0 | 0 | **0** |

Maximal runs of 4 or more on the added lines: index, 4 words: 16, 5: 4, 6: 1;
sheets and checklist, 4: 1, 6: 2. Every run of 5 or more is a Term or Cmd run:
"a distributed denial of service (DDoS)" (6), "an authoritative name server
(NS)", "a next-generation firewall (NGFW)", "rule-based access control
(RuBAC)" and "a denial of service (DoS)" (5 each), and the command form (6).

**Answer to the brief's second question.** No changed line introduced a shared
run of six or more words. Two lines gained one word on their longest run
(3 → 4), both on a term or a short phrase beside one.

### R.5 Nearest source sentence

The 61 sentences on the changed prose lines were each paired with their closest
sentence out of the same reference pool as section 5. F below 0.30 for 19, 0.30
to 0.49 for 39, 0.50 or more for 3; longest run 0 to 2 words for 19, 3 or 4 for
38, 5 or more for 4 (all four are the Term runs listed in R.4).

The 10 sentences with F of 0.42 or more or a run of 5 or more were read:

- 4 are driven by terms: the opening sentence of `unit-3.yaml:40` (F 0.52; the
  shared words are the attack's and the protocol's names), the closing sentence
  of `unit-1.yaml:103` (F 0.62 against a 7-word list item; the shared words are
  the listed term and one noun), and the two sentences that carry the 5-word
  Term runs at `unit-3.yaml:33` and `unit-5.yaml:266`.
- 2 were as close at rc-2 and only changed position or a few words: the pattern
  sentence at `unit-1.yaml:103` (F 0.56 in this pairing) and the breach
  sentence at `unit-2.yaml:546` (F 0.46).
- 2 are covered by the rows above: the first sentence of `unit-3.yaml:286`
  (F 0.45) and the closing definition at `unit-3.yaml:40` (F 0.41, run 6 Term).
- 2 state one fact in a frame of our own: the opening sentence of
  `unit-3.yaml:33` (F 0.44, run 2, 2 of 12 words in order) and the last
  sentence of `unit-2.yaml:228` (F 0.43, run 3, 8 of 15 words in order, most of
  them function words).

No sentence pairs with a statement other than its own code's above F 0.40.

**Answer to the brief's second question, continued.** No changed line newly
tracks a source statement in the sense of the rubric in section 1.5, a sentence
that follows a source sentence in wording and order. What did change in the
direction of the source is order only, in the five lines of note
`fable-rc2-A12`.

### R.6 Remaining problems

Blocking: none. Should-review: none.

| Id | Severity | Class | Our location | Reference location | Measurement | Description |
|---|---|---|---|---|---|---|
| fable-rc2-A12 | note | index lines that moved toward the statement's order | `specs/framework/unit-2.yaml:250` (EK 2.1.F.2); `unit-5.yaml:640` (EK 5.5.B.1); `unit-3.yaml:286` (EK 3.4.A.4); `unit-3.yaml:40` (EK 3.1.A.4); `unit-1.yaml:103` (EK 1.2.B.1) | the same-code statement: p60, p147, p85, p77, p42 | `:250` LCS 0.29 → 0.54. `:640` in-order words 6 → 16 of 41. `:286` in-order words 10 → 17 of 31, LCS-src 0.45 → 0.60. `:40` in-order words 33 → 38 of 104. `:103` in-order words 16 → 21 of 55. No run of 6 or more outside a term on any of them. | The rewrite removed the mirrored lists and the long shared phrases, and in these five lines it did so by putting items or facts back into the order the statement gives them. In the first two a short list that was the statement's list reversed is now the statement's list as it stands. In the third the opening clause moved to where the statement has it. In the fourth and fifth the facts run in the statement's sequence where they did not at rc-2. The wording of all five is their own, and the first three are partly a consequence of the terms the statement names. `:250` is the only one over a numeric threshold, and it is one hundredth under the line where section 1.4 would call it "not resolved". Listed so the owner can see the residue. If an own order is still wanted for the two lists, it needs to be neither the statement's order nor its reverse. |
| fable-rc2-A13 | note | residue inside resolved lines | `specs/framework/unit-2.yaml:546`, second sentence; `unit-1.yaml:285`; `unit-4.yaml:213` | p69, p48, p106 | `:546` sentence F 0.46, run 4, 9 of 22 words in order. `:285` LCS 0.27, two sentences in the statement's order. `:213` LCS 0.36, five of six algorithm names kept. | Three small things left in lines that are otherwise resolved. One sentence of the camera line still follows its source sentence clause by clause, as it did at rc-2. The two sentences of the configuration-review line are now in the statement's order; a statement of two facts has only two orders, so this carries little weight. The hash line still gives the output's three names in the statement's order, over two sentences, and keeps five of the six algorithm names; these are what the statement requires a reader to know. |
| fable-rc2-A14 | note | expected matches | R.4: 5 Term runs in the index, 2 Cmd runs in the crypto sheet | pp45, 77, 85, 133, 140 | Runs of 5 and 6 words | Spelled-out abbreviations with an article, and the command form up to its options. Names and a method of operation (Constraint 7). |

### R.7 Status of the rc-2 findings after #331

| rc-2 finding | Status |
|---|---|
| A01 (should-review), four index lines following their statement | **resolved**, all four (`unit-3.yaml:297`, `:33`; `unit-2.yaml:546`, `:228`) |
| A02 (should-review), hash naming sentence in the sheet and the index | **resolved** in both; small residue in the index (`A13`) |
| A03 (should-review), three source phrases introduced in the index | **resolved** as to all three phrases; `unit-3.yaml:40` stays partly resolved for sequence (`A12`) |
| A04 (should-review), policy category examples in the unit 3 guide | not touched by #331; stands as reported |
| A05 (should-review), example file name outside the fix list | **resolved** in both sheets |
| A06 (note), nine partly resolved index lines | 4 changed: `unit-1.yaml:258`, `unit-3.yaml:116`, `unit-5.yaml:266` resolved; `unit-3.yaml:286` still partly resolved (`A12`). The other 5 were not touched. |
| A07 (note), ten mirrored lists | all 10 changed; none is mirrored now. 8 are in neither the statement's order nor its reverse. 2 are in the statement's own order (`unit-2.yaml:250`, `unit-5.yaml:640`; `A12`). |
| A08 to A11 (notes) | not touched by #331 |

### R.8 Limits of this re-check

- Only the lines changed by #331 in the three named paths were examined.
  `tests/test_reference_crypto_logs.py` changed in the same commit and is
  outside this area. Unchanged lines were not re-measured; the 5 untouched
  lines of `A06` and findings `A04` and `A08` to `A11` keep their rc-2 status.
- No release bundle or PDF was built or read.
- The other auditor's reports and brief were not read.
- Technical accuracy of the rewritten lines was not assessed. Several of them
  replace the statement's own list items with our instances
  (`unit-1.yaml:285`, `unit-4.yaml:40`, `unit-5.yaml:720`) or drop one
  (`unit-4.yaml:213`); as with note `A09`, whether the index still records what
  the statement requires is a question for the clean-room reviewer.
- "Sequence" verdicts rest on my reading, supported by the order measures. The
  measurements are given so the owner can apply another cut-off.
