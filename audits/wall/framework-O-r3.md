# Framework wall certification — reviewer O, round 3

**Gate:** #19 (A1.7) · **Room:** ROOM-DIRTY-AUDIT · **Reviewer:** O (independent second certifier of this revision)
**Commit reviewed:** `6d61e962e6e2e1197a51a124b8bc493ca9edb24d` (PR #127 head; parent chain `5da9fde` → `e693434` → `6d61e96`). Read from a temporary archive of that commit; no checkout, no repo edits.
**Base compared for changed entries:** `5da9fde44f554ec10f9afd812cc38f289291fa31` (current `main`).
**Reference:** the AP Cybersecurity Course and Exam Description (CED) PDF, located by PDF page, plus the dirty-room structural map and plain-text extract named in my brief. I read no other reviewer's report.

## Verdict

**FINDINGS — 1 blocking (B-1), 2 non-blocking notes (N-1, N-2).**

The expression checks pass for every file. No run of 8 or more words is shared with the reference outside titles, terms, commands and code lists, and no sample-question text appears. The id and count completeness checks pass. Fitness passes for all 20 sampled LOs. B-1 is a narrow accuracy defect that this revision introduced in three "working labels" notes. It misstates which labels are the framework's own vocabulary, and for LO 4.4.A it withholds a classification label that question writers need. Once B-1 is fixed and re-checked, I expect to certify; nothing else blocks.

Per-file status at this commit:

| File | Blob (12) | Changed vs main | Status |
|---|---|---|---|
| specs/framework/README.md | e003bd32f3fd | no | certify |
| specs/framework/skills.yaml | a5b47f5b1f40 | no | certify |
| specs/framework/unit-1.yaml | 3c47c82a678e | yes | **blocked by B-1** |
| specs/framework/unit-2.yaml | d979fac94758 | yes | certify |
| specs/framework/unit-3.yaml | c33db31e3c9d | yes | certify |
| specs/framework/unit-4.yaml | a2193250fbfe | yes | **blocked by B-1** |
| specs/framework/unit-5.yaml | c92c3b60d1ee | yes | **blocked by B-1** |
| specs/exam-format.md | 6b8ce596b907 | yes | certify |
| specs/calibration.yaml | eb0b5b957bb9 | no | certify |
| specs/scope-boundaries.md | 554a978fa8ce | yes | certify |

## Method

1. **Shared-run scan.** Every string in the four framework YAML files, `skills.yaml` and `calibration.yaml` was walked recursively, 3,066 strings in all, including `open_points` and `not_taught`. `exam-format.md` and `scope-boundaries.md` were scanned per line and again as whole files, so that runs crossing line wraps are caught. Each string was lower-cased, tokenized and checked against every word n-gram (n ≤ 40) of a raw-order text extraction of the whole CED PDF, sample exam and scoring guidelines included. Each run found was then classified as prose, title, term, command or code list.
2. **Per-entry comparison.** Each of the 335 EK paraphrases was compared with its own reference entry. The measures were: longest shared run; longest run after removing the entry's own `terms`; the ordered content-word overlap (LCS of stemmed non-stopword tokens divided by the source's content-word count); sentence counts; and whether the best-matching sentences appear in the same order. I then read every sampled pair, and every pair that the metric flagged, side by side.
3. **Sample.** 60 EKs drawn by `random.Random(0x6d61e962)` over the 335 ids. The 20-LO fitness sample takes 4 per unit with seed `0x6d61e962 + 19`. Changed LOs and classifications were checked as well, in a separate section.
4. **Changed entries.** The YAML at the base and head commits was compared structurally. 62 LO/EK entries and 8 `open_points` notes changed, plus lines in `exam-format.md` and `scope-boundaries.md`. Each was checked against the reference for expression, accuracy and scope.
5. **Completeness.** The id sets were compared against the reference's LO and EK codes, and the taught commands against the framework pages. `apcy framework check` was run at the commit.
6. **Figure check.** For 2.1.G.4, I rendered the topic figure (CED PDF p.62) and checked the classification's group-to-control inventory against it.

## Counts and structural checks

- `apcy framework check` at `6d61e96`: **ok**. Its constants enforce 5 units, 24 topics, 79 LOs, 335 EK ids and 16 skills.
- My independent count: 5 units, 24 topics, 79 LOs and 335 EKs. The LO and EK id sets equal the reference's code sets exactly, with none missing and none extra. skills.yaml has 16 skills (1.A–4.D) in 4 categories; 12 are assessed and 4.A–4.D are not.
- No id, `source_page` or count changed between `5da9fde` and `6d61e96`.
- The `depth` field holds 329 `taught` and 6 `named-only`.

## (1) Expression

### Longest shared runs

| Class | Longest | Where |
|---|---:|---|
| Code lists (LO/skill ids) | 40 tokens | calibration.yaml L139 FRQ LO list; L138 and exam-format.md L43 skill lists. These are identifiers, not prose |
| Commands | 13 | unit-5.yaml 5.3.B.4 OpenSSL commands (also 5.4.C.3, 3.4.D.2/3 rule syntax). These are taught commands, kept exact by design |
| Titles | 9 | unit-5 topic 5.2 title (also the 3.2, 5.1 and 5.6 titles at 6–7). These are identifiers under R5 |
| Terms inside prose | 9 | 5.2.A.4: a statute title. Also 7: the CED's name for a children's-privacy statute; 7: the hash-algorithm list in 4.2.A.1; 7: the EDR service name in the 2.1.G.4 classification; 6: the SIEM expansion in 3.5.A.4 terms |
| **Prose (outside titles, terms, commands, codes)** | **6** | unit-4.yaml 4.2.D.1 paraphrase; unit-5.yaml 5.4.B.4 paraphrase; unit-5.yaml open_points note on 5.3.B.4; unit-4.yaml open_points note on 4.4.B.1/4.4.C.1 (a detection-method term phrase). All of these are unchanged in this PR |
| Prose in fields changed by this PR | 5 | 1.3.C.3, 3.1.A.1, 3.1.A.4, 3.1.B.6, 4.1.D.2, 4.1.D.3, 5.3.A.1, 5.5.B.1 |

Run-length distribution over every scanned field: 0:37, 1:621, 2:621, 3:349, 4:152, 5:62, 6:6, 7:5, 8:2, 9:1, 10:1, 11:3, 12:2, 13:2, 40:1. **No prose run reaches 8.** This confirms the PR's statement that changed fields share at most 5 words outside terms and titles.

- **Sample-question text:** none. No spec string shares more than 6 consecutive words with any part of the reference, the sample MCQs, the FRQ and the scoring guidelines included. calibration.yaml records sample items only as abstract tuples (LO, skill, stimulus kind, shape, demand). Its rubric rows (`earns:`) are short recasts with no non-code run above 4. Its example rows (log lines, firewall rows, permissions) use invented values.
- **R5:** I confirm that unit and topic titles are the only source wording kept, and only as identifiers; they match the CED titles exactly. No LO or EK text is quoted. 0 of 79 LO paraphrases and 0 of 335 EK paraphrases equal their source text. The longest LO-to-source run is 4, in 3.5.B and 1.4.A, where the shared words are the task verb plus a term.

### Sentence-structure tracking: 60 sampled EKs

Structure key:
- **R** means recomposed: sentence boundaries or order differ from the source.
- **O** means the entry keeps the information order of a single-sentence fact or a list, with the wording recast.
- **T** means the sentences correspond one to one with clause-level paraphrase.

Runs are in words.

| EK | Words (ours) | Longest run vs own source entry | Longest run vs whole CED, own terms removed | Ordered content overlap vs own entry | Sentences src/ours | Structure | Changed in PR |
|---|---:|---:|---:|---:|---:|---|---|
| 1.1.C.3 | 38 | 2 | 2 | 0.38 | 2/1 | R |  |
| 1.2.A.1 | 28 | 4 | 4 | 0.60 | 1/1 | O |  |
| 1.2.A.2 | 31 | 2 | 2 | 0.25 | 1/1 | O |  |
| 1.2.C.1 | 29 | 4 | 2 | 0.44 | 2/2 | T |  |
| 1.3.C.3 | 31 | 5 | 5 | 0.33 | 3/2 | R | yes |
| 1.4.A.6 | 29 | 3 | 3 | 0.62 | 1/1 | O |  |
| 1.5.A.1 | 28 | 4 | 3 | 0.43 | 2/1 | R |  |
| 2.1.A.2 | 10 | 2 | 2 | 0.43 | 1/1 | O |  |
| 2.1.C.3 | 24 | 2 | 3 | 0.33 | 1/1 | O |  |
| 2.1.E.1 | 18 | 1 | 3 | 0.28 | 5/1 | R |  |
| 2.1.E.2 | 26 | 3 | 3 | 0.36 | 2/1 | R |  |
| 2.1.G.3 | 18 | 3 | 3 | 0.29 | 1/1 | O |  |
| 2.2.A.2 | 64 | 3 | 3 | 0.20 | 2/2 | O | yes |
| 2.2.A.6 | 24 | 4 | 3 | 0.22 | 1/1 | O |  |
| 2.2.B.4 | 19 | 2 | 2 | 0.20 | 1/1 | O |  |
| 2.2.C.1 | 17 | 4 | 3 | 0.36 | 1/1 | O |  |
| 2.3.B.6 | 16 | 2 | 2 | 0.36 | 1/1 | O |  |
| 2.3.B.7 | 32 | 4 | 4 | 0.43 | 2/1 | R |  |
| 2.4.A.3 | 15 | 1 | 3 | 0.50 | 1/1 | O |  |
| 3.1.B.3 | 38 | 3 | 2 | 0.41 | 2/1 | R |  |
| 3.1.B.5 | 29 | 2 | 3 | 0.38 | 2/1 | R |  |
| 3.1.C.4 | 22 | 5 | 3 | 0.29 | 2/1 | R |  |
| 3.3.B.1 | 28 | 2 | 3 | 0.27 | 1/2 | R | yes |
| 3.3.B.2 | 18 | 2 | 2 | 0.38 | 1/1 | O |  |
| 3.4.B.2 | 20 | 2 | 2 | 0.18 | 1/1 | O |  |
| 3.4.C.2 | 24 | 4 | 4 | 0.29 | 2/1 | R |  |
| 3.5.D.4 | 38 | 5 | 5 | 0.41 | 4/1 | R |  |
| 3.5.E.4 | 30 | 3 | 3 | 0.42 | 1/1 | O | yes |
| 3.5.E.5 | 26 | 4 | 4 | 0.32 | 2/2 | R |  |
| 4.1.A.1 | 24 | 4 | 4 | 0.36 | 2/2 | O |  |
| 4.1.B.1 | 13 | 2 | 2 | 0.23 | 1/1 | O |  |
| 4.1.C.1 | 32 | 2 | 3 | 0.11 | 2/1 | R |  |
| 4.1.C.5 | 11 | 1 | 2 | 0.00 | 1/1 | O |  |
| 4.1.D.2 | 26 | 2 | 3 | 0.21 | 2/2 | O | yes |
| 4.1.D.3 | 28 | 2 | 2 | 0.17 | 3/2 | R | yes |
| 4.1.D.4 | 24 | 3 | 3 | 0.29 | 2/2 | O | yes |
| 4.2.B.3 | 37 | 2 | 2 | 0.24 | 3/2 | R | yes |
| 4.2.B.5 | 26 | 5 | 5 | 0.13 | 2/2 | R |  |
| 4.2.B.6 | 25 | 2 | 2 | 0.08 | 4/2 | R |  |
| 4.2.C.1 | 20 | 2 | 3 | 0.22 | 3/2 | R |  |
| 4.2.C.2 | 30 | 2 | 3 | 0.30 | 2/2 | O |  |
| 4.2.D.3 | 38 | 0 | 4 | 0.00 | 1/3 | R |  |
| 4.3.A.2 | 29 | 3 | 3 | 0.28 | 1/1 | O |  |
| 4.3.A.3 | 19 | 3 | 3 | 0.16 | 1/1 | O |  |
| 4.4.B.1 | 30 | 4 | 4 | 0.23 | 5/3 | R |  |
| 5.1.B.1 | 23 | 4 | 4 | 0.48 | 2/2 | T |  |
| 5.1.B.10 | 71 | 3 | 3 | 0.31 | 4/2 | R | yes |
| 5.1.C.2 | 14 | 2 | 2 | 0.09 | 2/1 | R | yes |
| 5.1.C.3 | 17 | 2 | 2 | 0.15 | 2/1 | R | yes |
| 5.2.D.4 | 21 | 2 | 4 | 0.08 | 2/2 | O |  |
| 5.2.D.6 | 33 | 4 | 4 | 0.14 | 2/3 | R | yes |
| 5.3.A.3 | 25 | 2 | 2 | 0.35 | 2/2 | T |  |
| 5.3.A.5 | 23 | 3 | 3 | 0.22 | 1/2 | R |  |
| 5.3.B.2 | 25 | 3 | 3 | 0.31 | 3/2 | R |  |
| 5.3.B.3 | 23 | 3 | 3 | 0.32 | 1/1 | O |  |
| 5.4.A.2 | 32 | 3 | 3 | 0.19 | 5/3 | R |  |
| 5.4.A.4 | 14 | 2 | 4 | 0.25 | 2/2 | O |  |
| 5.4.C.1 | 14 | 5 | 4 | 0.28 | 2/1 | R |  |
| 5.6.C.3 | 20 | 2 | 3 | 0.00 | 4/1 | R |  |
| 5.6.D.3 | 19 | 2 | 2 | 0.19 | 3/1 | R |  |

Summary: 31 R, 26 O, 3 T. The longest run against an entry's own source is 5. The longest run against the whole CED, with the entry's own terms removed, is also 5. The mean ordered content overlap is 0.28. The three T entries are 1.2.C.1, 5.1.B.1 and 5.3.A.3, each 2 sentences and at most 29 words, with a longest non-term run of 4 or less. See N-1.

The full corpus scan flags a few more short entries with the same pattern. They are listed in N-1. None is a multi-sentence passage carrying its examples in source order, which was the pattern of the earlier blocking items X01–X03 and X09, all of which are now recomposed.

## Changed entries re-check (5da9fde → 6d61e96)

Every changed LO/EK field:

| Id | Fields changed | Longest run, changed prose fields (non-term) | Longest run incl. terms | Verdict |
|---|---|---:|---:|---|
| 1.2.B | paraphrase | 3 | 3 | pass; see N-2 |
| 1.3.A.1 | paraphrase | 2 | 4 | pass |
| 1.3.A.2 | paraphrase | 3 | 3 | pass |
| 1.3.B.3 | paraphrase | 3 | 3 | pass |
| 1.3.C.3 | paraphrase | 5 | 5 | pass |
| 1.4.A.1 | terms | — | 3 | pass |
| 1.4.A.4 | terms | — | 2 | pass |
| 2.1.A.5 | paraphrase | 3 | 3 | pass |
| 2.1.B.4 | paraphrase | 4 | 4 | pass |
| 2.1.C.1 | paraphrase, classification | 4 | 4 | pass; X01 recomposed; numbering rule correct |
| 2.1.C.5 | terms | — | 2 | pass |
| 2.1.C.6 | terms | — | 2 | pass |
| 2.1.C.7 | paraphrase | 2 | 3 | pass |
| 2.1.E.3 | paraphrase | 3 | 5 | pass |
| 2.1.F.1 | paraphrase, terms | 4 | 4 | pass |
| 2.1.G.4 | paraphrase, terms, classification | 7 | 7 | pass; 7-word run is the EDR service name inside the figure label inventory (term) |
| 2.2.A.2 | paraphrase, classification | 4 | 4 | pass; X08 sorting rule matches source (knowing grant vs unnoticed entry) |
| 2.2.B.2 | paraphrase | 4 | 4 | pass |
| 2.2.C.3 | paraphrase | 2 | 2 | pass |
| 3.1.A.1 | paraphrase, terms | 5 | 5 | pass |
| 3.1.A.4 | paraphrase | 5 | 5 | pass |
| 3.1.B.6 | paraphrase | 5 | 5 | pass |
| 3.3.B.1 | paraphrase | 3 | 3 | pass |
| 3.4.A.4 | paraphrase | 3 | 5 | pass |
| 3.4.B.3 | paraphrase | 3 | 3 | pass |
| 3.4.D.2 | paraphrase, terms | 4 | 4 | pass |
| 3.5.A.2 | paraphrase | 4 | 4 | pass |
| 3.5.A.4 | paraphrase | 4 | 4 | pass; X09 recomposed (sentence boundaries, clause and source order differ) |
| 3.5.B.2 | paraphrase | 4 | 4 | pass |
| 3.5.D.3 | paraphrase | 4 | 4 | pass |
| 3.5.E.1 | paraphrase | 3 | 3 | pass |
| 3.5.E.3 | paraphrase | 3 | 4 | pass |
| 3.5.E.4 | paraphrase | 3 | 3 | pass |
| 4.1.C.3 | terms | — | 5 | pass |
| 4.1.D.2 | classification | 5 | 5 | pass |
| 4.1.D.3 | classification | 5 | 5 | pass |
| 4.1.D.4 | classification | 4 | 4 | pass |
| 4.2.A.1 | paraphrase | 4 | 7 | pass; 7-word run is the hash-algorithm list (terms) |
| 4.2.A.2 | terms | — | 1 | pass |
| 4.2.A.3 | terms | — | 3 | pass |
| 4.2.B.3 | paraphrase | 2 | 2 | pass |
| 4.2.D | paraphrase | 3 | 3 | pass; X10 scope covers all five login settings |
| 4.3.B | paraphrase | 3 | 3 | pass; scope matches both EKs |
| 5.1.B.2 | paraphrase | 3 | 3 | pass |
| 5.1.B.3 | terms | — | 4 | pass |
| 5.1.B.5 | terms | — | 4 | pass |
| 5.1.B.9 | terms | — | 4 | pass |
| 5.1.B.10 | paraphrase, terms, hands_on | 3 | 3 | pass |
| 5.1.C.2 | classification | 4 | 4 | pass |
| 5.1.C.3 | classification | 3 | 3 | pass |
| 5.1.C.4 | classification | 4 | 4 | pass; sensitivity stated as one factor, matches source |
| 5.2.A.4 | paraphrase, terms | 3 | 9 | pass; 9-word run is a statute title; see N-1 on order |
| 5.2.C.2 | paraphrase, terms | 4 | 5 | pass |
| 5.2.C.3 | paraphrase, terms | 4 | 5 | pass |
| 5.2.C.4 | paraphrase, terms | 4 | 4 | pass |
| 5.2.C.5 | paraphrase, terms, classification | 3 | 4 | pass; see N-1 |
| 5.2.C.6 | paraphrase, classification | 4 | 4 | pass |
| 5.2.D.6 | paraphrase, terms | 4 | 4 | pass |
| 5.3.A.1 | paraphrase, terms | 5 | 5 | pass |
| 5.4.A.1 | paraphrase | 4 | 4 | pass; see N-1 |
| 5.5.B.1 | paraphrase | 5 | 5 | pass |
| 5.5.B.2 | paraphrase | 2 | 2 | pass; X03 recomposed; example order reversed |

Accuracy of changed classifications, each checked against the reference:

- **2.1.C.1.** The phase labels and their numbering match the source list, and so does the statement that not every phase is used.
- **2.1.G.4.** The six-layer statement matches the source. The five figure groups, and the controls listed under each, match the figure on PDF p.62 item for item: policy/governance; data and applications; network; device; physical perimeter. The rule that an item must name its grouping is sound, and the scope-boundaries line and unit-2 open point agree with it. The figure's drawing and layout are not reproduced; only the label inventory is recorded, as facts.
- **2.2.A.2.** The awareness-based rule matches the source definitions of piggybacking (an authorized person is manipulated into granting entry) and tailgating (entry without the person's awareness). The scope-boundaries 2.2.A line agrees.
- **4.1.D.2–4 and 5.1.C.2–4.** Each tier rule matches its source tier, and each example is an accurate short identification of the framework's illustration. The 5.1.C.4 caveat, that sensitivity is one factor and not the deciding one, fits the source's low tier.
- **5.2.C.2–6.** The four models carry their full names, and each definition matches its source. Bell-LaPadula's two properties and the mnemonic are correct. The disambiguation between mandatory access control and media access control is consistent across unit-3, unit-5 and scope-boundaries.
- **LO scope.** 1.2.B (password habits turned into guesses) covers both of its EKs. 4.2.D (settings that make accounts harder to compromise) covers all five login settings: complexity, minimum length, maximum age, history and lockout. 4.3.B (signature scanning and quarantine) covers both of its EKs.
- **Terms.** These changes all align with framework wording or remove labels the framework does not use: voice impersonation, the escalate-privileges wording, numeric method, collision resistant, pre-image resistance, repeatable, and the acronym expansions. The deleted CIA triad, CIDR, keyspace (in 4.2.A.2) and data-poisoning labels do not appear in the framework.
- **exam-format.md skill table.** The "both independently and with AI support" condition is attached to exactly 1.A, 1.C, 1.D, 2.C, 2.D and 3.D, matching the skills page (PDF p.23). The rows are recast, with no run above 6 (category names).
- **scope-boundaries.md.** The PGP line is removed. PGP appears only in a lab-scenario description, not in any EK, so its removal leaves no EK-level scope gap. The new 2.1.G.4 and 5.2.C–D lines are accurate.
- **open_points notes added in this PR.** The unit-2 2.1.G.4 note, the unit-3 MAC note and the unit-5 MAC note are accurate. The unit-2 and unit-3 "working labels" notes name genuinely project-coined labels. The unit-1, unit-4 and unit-5 "working labels" notes are wrong: see **B-1**.

## (2) Completeness

- **LO and EK ids:** all present (79/79 and 335/335).
- **Taught commands:** all present, with 21 command strings:
  - firewall rule notation: 3.4.D.2 and 3.4.D.3, 4 rules;
  - `ls -l` and `getfacl`: 5.2.D.4;
  - numeric and symbolic `chmod` forms with the worked examples: 5.2.D.6 and 5.2.D.7;
  - OpenSSL symmetric encrypt and decrypt: 5.3.B.4;
  - OpenSSL RSA key generation, public-key export, encrypt and decrypt: 5.4.C.3;
  - `Get-FileHash`, `sha256sum` and `shasum -a 256`: 5.6.D.2.

  Two other command names appear in the reference only inside sample-FRQ sources, not in the framework: a socket-listing command and a file-print command. Their absence is correct. `not_taught` lists the plausible out-of-scope tools.
- **Classification rules a question needs:** present. These cover:
  - the social-engineering tactic set (7);
  - attack phases (6);
  - risk strategies (4) and residual risk;
  - control type versus control function, with the framework's IPS-as-corrective filing;
  - the defense-in-depth groupings;
  - piggybacking versus tailgating;
  - the risk tiers in 2.2.C, 3.1.C, 4.1.D and 5.1.C;
  - wireless protocol strength;
  - screened subnet and DMZ;
  - stateless, stateful and NGFW firewalls, and ACL first match;
  - NIDS, NIPS and SIEM;
  - signature, anomaly and hybrid detection;
  - salt, online versus offline attacks, and stuffing versus spraying;
  - the four access-control models and Bell-LaPadula;
  - AES and RSA/ECC facts;
  - hash properties and deprecated hashes.

  One exception: the IoC-category labels for 4.4.A are compromised by B-1.
- **Skills:** 16 of 16. Paraphrases are recast (longest run 3), with the AI condition on the six skills that carry it in the source. Category 4 is marked unassessed, consistent with the exam-format facts.
- **Exam format** (PDF pp.23 and 153–155). These facts all match the source:
  - section timing, question counts and weights (60 / 80 min / 70% and 1 / 50 min / 30%);
  - 25–40% for each of skill categories 1–3, with no weight for category 4;
  - FRQ assesses categories 2 and 3;
  - five FRQ task verbs;
  - parts A–E and 14 points;
  - the FRQ skill alignment.
- **Calibration** (PDF pp.166–167 alignment table). These match the source:
  - LO and skill alignment for all 22 sample MCQs;
  - key counts A5/B6/C6/D5;
  - set membership for Q08–Q10 and Q17–Q20;
  - FRQ skill list and 15-LO list.

  I did not re-measure the per-item word counts, which follow the file's stated method.

## (3) Fitness: 20 sampled LOs

| LO | Verdict | Basis |
|---|---|---|
| 1.1.A | PASS | Channels, the three target actions and the two pressure tactics are defined; a classification note limits the tactic list in Unit 1 |
| 1.2.A | PASS | Attack definition, three warning signs and a log-reading hands-on |
| 1.3.C | PASS | Exact-name network check, unencrypted-network exposure and the VPN visibility shift: enough for a "who can see the traffic" item |
| 1.5.B | PASS | Event volume, AI triage, alerting and automatic correction, and response speed |
| 2.1.E | PASS | Exactly four strategies, the limit on avoidance, transfer recipients, mitigation, residual risk and acceptance, and the cost-effectiveness rule, plus a scope-boundaries rule |
| 2.2.B | PASS | Threat sources, four forms of compromise, three forms of power attack, information theft, port abuse and destruction |
| 2.3.A | PASS | Awareness-training topics and workstation-policy items, including tiers |
| 2.4.A | PASS | Four detection means, closed by a classification note |
| 3.2.A | PASS | Router, switch, VPN and wireless policy contents; recognition-level limits for split tunneling and EAP |
| 3.3.A | PASS | Screened subnet and DMZ equivalence, relative protection, subnet containment; VLAN marked named-only |
| 3.5.A | PASS | Log sources, NIDS alert-only, NIPS actions, SIEM correlation and analyst workflow; NIDS and NIPS are separated by classification notes |
| 3.5.E | PASS | Seven indicator patterns with log-reading hands-ons; the ARP log grammar is in calibration |
| 4.1.A | PASS | Server, PC, handheld, embedded and IoT. Minor: the handheld category name appears only in `terms` |
| 4.3.C | PASS | Patch and update definitions and their effect |
| 4.3.D | PASS | Host firewall scope, ACL first match, outbound blocking and filter criteria; the missing default action is flagged as an open point |
| 4.4.C | PASS | Speed and performance, attack phase, and the trade-off between false positives and evasion |
| 5.2.C | PASS | Subject, object and operation; four models by full name; MAC disambiguation; Bell-LaPadula; least privilege. Minor: 5.2.C.1 does not enumerate the four operations |
| 5.3.B | PASS | AES facts, tools, exact OpenSSL commands, and open points on the output-name inconsistency and key derivation |
| 5.6.B | PASS | Cost, sensitivity and data-classification criteria |
| 5.6.C | PASS | Real-time versus retrospective detection, and false negatives for hashes and decoys (decoy = honeypot, named in 5.6.C.1 terms) |

Supplementary fitness check of the LOs whose scope or classifications changed: 1.2.B PASS (see N-2), 4.2.D PASS, 4.3.B PASS, 2.1.C PASS, 2.1.G PASS, 2.2.A PASS, 4.1.D PASS, 5.1.C PASS. **4.4.A is CONDITIONAL, blocked by B-1.** Its EKs are sufficient, but the unit-4 note forbids presenting the framework's own name for one IoC category as framework vocabulary.

## Findings

### B-1 (blocking): "working labels" notes misidentify framework vocabulary as project-coined

- **Where:**
  - unit-1.yaml L342 (`open_points`, ids ["1"]);
  - unit-4.yaml L789 (ids ["4"]);
  - unit-5.yaml L897 (ids ["5"]).

  All three notes were added in this PR as the N-10 fix.
- **What:** Each note gives examples of labels said to be "our own descriptive labels, not wording the framework uses". It then forbids questions from presenting such a label as framework vocabulary. Several of the examples are in fact the framework's own wording:
  - unit 1: `unknown device` (the 1.2.A.2 entry, PDF p.42) and `personally significant date` (the 1.2.B.1 entry, PDF p.42);
  - unit 4: `behavior-based IoC`. This is the framework's name for the IoC category of the 4.4.A.6 entry (PDF p.118), parallel to host-based, file-based and network-based IoCs;
  - unit 5: `numeric method`. This is the framework's name for the numeric `chmod` form in the 5.2.D.5–5.2.D.6 entries (PDF p.135). The same PR changed the 5.2.D.6 term to exactly this label.

  The unit-2 and unit-3 notes are accurate.
- **Why it blocks:** The spec gives clean-room writers a false statement about which terms are framework vocabulary. For 4.4.A, the LO behind sample MCQ Q12 and part of the sample FRQ alignment, writers would be barred from using the framework's IoC category name in classification items. That conflicts with the unit-4 open point on 4.4.A.4 and 4.4.A.6, which treats host-based and behavior-based as categories an item must name. Mock items would then drift from exam vocabulary.
- **Fix request (sanitizer, unit-1/4/5 only):** Correct each note's example list so that it names only labels the framework does not itself use. Change nothing else. On re-check, I will confirm that no example in the five notes matches the framework's wording.

### N-1 (non-blocking, no action required for certification): residual order-following in short factual entries

- In the sample, 1.2.C.1, 5.1.B.1 and 5.3.A.3 keep one-to-one sentence correspondence with their sources.
- Outside the sample, the full scan flags the same pattern in 2.1.D.2, 3.3.A.1, 3.3.A.3, 3.4.A.2, 3.4.C.3, 3.5.B.4, 4.3.C.1, 4.4.A.3 and 4.4.D.3.
- Two entries changed in this PR, 5.2.C.5 and 5.4.A.1, were corrected for accuracy and as a result now follow their source sentence closely.
- 5.2.A.4 (changed) keeps the source's PII → PHI → PCI order and each category's example order.

Every entry here is a one- or two-sentence definition, indicator, or list of regulatory facts. None shares a non-term run longer than 4 words with its source (5.2.A.4: 3, after removing statute titles). I assess them as facts with limited alternative expression rather than copied expression. If the orchestrator wants the stricter reading of the sanitizer clause, these are the candidate entries.

### N-2 (non-blocking): LO 1.2.B task verb

The recast LO uses "Describe" where the source LO's task verb is "Explain". The restored scope is correct. The change could lower the demand level writers target for this LO; that is the orchestrator's call.

## Acceptance-criteria status (this report)

| AC | Status |
|---|---|
| Names the commit reviewed | Yes: `6d61e962e6e2e1197a51a124b8bc493ca9edb24d` |
| Lists sample ids and longest shared run; no run of 8+ outside titles, terms and commands | Yes: 60 ids above; longest prose run is 6; runs of 8+ occur only in code lists, commands, titles and statute titles |
| 20 LOs with a verdict per LO | Yes: 20 PASS, plus a supplementary set (4.4.A is conditional on B-1) |
| Findings closed or linked to a follow-up issue | B-1 is open; it needs a sanitizer fix or a blocking follow-up issue |
| No reference text beyond short identifying fragments | Yes: pointers, page numbers, labels and measurements only |
| Certified commit on `main` | Not yet: this commit is the PR head; the orchestrator's main-tree match applies after merge |
| `apcy framework check` passes (5/24/79/335/16) | Yes, at `6d61e96` |
| R5: titles are the only source wording kept; no LO or EK text quoted | Confirmed |
