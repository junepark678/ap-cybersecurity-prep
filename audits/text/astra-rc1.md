# Astra · Study text and framework comparison · #102

**rc-1 · b06755f29361850a8ab27b9c5cc7943c43bd2cab · ROOM-DIRTY-AUDIT · independent review**

Two findings block my recommendation to release without a decision. E3 concerns the reuse of one particular walkthrough across several formats. T1 concerns the choice and order of sample operands. I found no redrawn source artwork and no complete index paraphrase identical to its corresponding objective or knowledge entry. A sentence can still carry a shared clause or follow the same sequence. The 15 positive structural verdicts below come from a deliberately high-overlap sample.

The six-word screen retained 22 occurrences across 373 source files, 19 across 136 study PDFs, four across 36 other PDFs and four across 14 web files. The longest retained matches were 10, 10, 7 and 7 words, respectively. Counts overlap across formats. W1–W16 account for all 49 occurrences.

The owner decides disposition under constraint 7. These severities describe comparison evidence only. No legal or technical-accuracy determination is made. No replacement prose is supplied.

## Integrity and inputs

The before and after values are identical. Both agree with the candidate record at `64e7c1ab99906dbb6c0046d5991a81e9e1df28b4:release/CANDIDATE.md`. The extracted AppImage inside the private ZIP copy also hashed to the recorded AppImage value.

|Object|Before|After|
|---|---|---|
|rc-1 peeled commit|b06755f29361850a8ab27b9c5cc7943c43bd2cab|b06755f29361850a8ab27b9c5cc7943c43bd2cab|
|release.zip SHA-256|f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf|f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf|
|Practice_Exam-release-x86_64.AppImage SHA-256|8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f|8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f|

- The candidate archives are under `/home/june/.cache/apcy-rc1/`. I inspected only private temporary copies and their extractions. I did not execute any reference code or modify the candidate.
- The primary reference was `/home/june/Downloads/ap-cybersecurity-course-and-exam-description.pdf` (SHA-256 `169ac424ba436754de71c2ba2e09541eb43bfaf170435f39f4cec55c67c597da`). All reference pages are 1-based physical PDF pages, including front matter.
- I used `/tmp/claude-1000/-home-june-ap-cy/d4bdb68c-0949-4167-9f7b-754db5d2e322/scratchpad/ceb.txt` as a complementary layout extraction and `/tmp/claude-1000/-home-june-ap-cy/d4bdb68c-0949-4167-9f7b-754db5d2e322/scratchpad/discovery-ced.md` as a navigation aid. Only the description and its extractions counted as reference prose. No external reference clone was used.
- I used issue #102 and the assigned brief. R1 applies to this post-build comparison. R5 separates named identifiers from prose. Exam and drill question content belongs to #103. This report includes their directions, explanations and answer evidence, with exam review text included to cover expressions visible only through the builds.

## Method

1. I inventoried every tracked file under `study/` and `specs/framework/` plus the three specified top-level specs. I extracted Markdown paragraphs, headings, table cells and list items, keeping visible link labels and removing targets and HTML tags. I parsed YAML string values individually, skipping ID, type and depth fields, and reserved framework titles, terms and command fields for separate review. For drill items I used explanation and option evidence. For worksheets I stopped before question 1. I read SVG titles, descriptions and text elements, and compared all 14 rendered SVGs against contact sheets of all 192 reference pages, checking topic illustrations and sample exhibits.
2. I used Poppler pdftotext in normal and raw reading orders on the description and normal reading order on all 172 candidate PDFs. PDF paragraph breaks and pages delimit runs. I included drill answer pages and directions and stopped exam section PDFs after their initial directions. I unpacked the embedded web assets from the ZIP’s AppImage using SquashFS and Brotli, verifying all 32 script and exam-figure hashes in the packaged release-data.json. Acorn tokenization yielded 12,254 literal/template segments in app.js, 10,959 containing ASCII letters. The scan includes dependency strings, which can raise incidental counts. I decoded the catalog and exam JSON statically. Question scripts contribute titles and directions only. The CSS adds no literal prose. Offsets in app.js are zero-based UTF-16 offsets. Answer locations use the payload field and zero-based string index in recursive value order, including short fields when numbering.
3. I normalized NFKC and case-folded, removed soft hyphens and apostrophes, and split punctuation, hyphens and other separators into runs of ASCII letters or digits. Thus numbers count, and hyphenated names can produce several tokens. I also tested the reference with line-final hyphens joined. No stemming, stop-word deletion, fuzzy joining or cross-page matching. The candidate units are the extracted blocks above. I found the longest exact contiguous match at each start across the three reference streams, discarded contained spans, kept partially overlapping spans that extend farther, and counted repeated candidate occurrences once each regardless of reference repetitions. The search window was 55 tokens. The observed raw maximum was 13. Reference pages include heading and footer material. I excluded unit cross-reference sequences at glossary boundaries. A cited page is one witness, sometimes an overview rather than the detailed entry.
4. I filtered hits consisting of framework or glossary names, commands and their partial syntax, standard fields in logs, labels, pure numbers/codes, title-plus-number headers, and numbered objective prefixes. This includes expanded names with articles, agency or statutory names, algorithm enumerations, generic permission selectors and paired method names. I retained mixed prose-plus-term hits, even where only a verb or connector is shared beyond a technical name. The raw maximum column precedes this hit-level filter, after source field selection. A retained short fragment can be shared without being a distinctive expression. W18 records five-token candidates for rechecking. The per-file distribution includes even one-word hits.
5. I aligned 79 LOs and 335 EK entries by code and page, separated the raw text at code boundaries, trimmed page furniture and checked layout text for fused words. For sampling I ranked each category by Python SequenceMatcher on word tokens (autojunk off), selecting the highest score for each topic and filling by score to eight LOs and twelve EKs per unit. Ties use file order. The percentage is twice aligned token count divided by total tokens. It is a prioritization aid. I judged structure by grammatical roles, progression of clauses and discretionary choice/order of examples. Shared technical nouns, a task verb, numerical facts or a necessary process sequence alone did not yield a positive verdict. Column order, fused words and continued entries can affect scores. I also inspected examples and table choices independently of the run counts.
6. I compared normalized built vocabulary and five-word windows with tracked text at the candidate commit, including app code, templates, exam sources and markup-stripped variants. I excluded audits, reviews and binary assets from the provenance corpus. I checked unmatched material for layout, assembly from fields, dependency content and actual additions. This is a static text comparison. It cannot enumerate all runtime interpolations, and PDF extraction can split, join or reorder text. The artifact inventory below records these limits.

**Location key.** F1–F5 mean `specs/framework/unit-N.yaml`, G1–G5 mean `study/guides/unit-N.md`, L means `study/glossary.md`, and R means `study/reference`. The number following a colon is a 1-based line or the start of a block. Parenthetic PDF numbers are pages of the corresponding `study/<stem>.pdf` inside release.zip. Other bundle paths are relative to its root. Web paths are relative to the embedded web root.

## Findings

31 grouped findings. 2 blocking, 15 should-review and 14 notes. A recurrence in a generated file does not create a separate finding.

|Class|Blocking|Should-review|Note|
|---|---|---|---|
|example|1|3|0|
|selection|1|1|2|
|wording|0|6|12|
|structure|0|5|0|

|ID|Severity|Class|Our location|Description PDF p.|Measurement|Sanitized assessment|
|---|---|---|---|---|---|---|
|E3|blocking|example|F5:124–128, G5:105–117,174–176 (PDF 2–3), study/assets/unit-5/traversal-climb.svg:2–3,30, L:14,16,698 (PDF 1,30)|129, 5.1.B.10|4 shared choices, 1 prose-to-figure retelling|The traversal walkthrough retains the same resource type, starting path, move count and target. The guide, diagram description and glossary teach the same case. Develop an independent scenario across those surfaces and remove the dependency in the index.|
|T1|blocking|selection|F5:355–358,372, G5:348–356,404–426 (PDF 7–8), R/crypto-and-hashing.md:295–300 (PDF 4)|136, 5.2.D.6–7|3/3 numeric demonstrations in order plus 1 symbolic example|The permissions table and reference preserve a discretionary set of commands, operands, names and order. The same symbolic choice follows. Retain the syntax and independently choose the teaching sequence and sample inputs.|
|E1|should-review|example|F4:177–201,739 and G4:66 (PDF 3)|105, 4.1.D.2–4|3/3 tiers, 1/3 also in guide|The index keeps three specific device cases in order. The guide explicitly attributes one unusual low rating. Separate those case details from the criteria. The library table at L58 has its own evidence.|
|E2|should-review|example|F5:151,160,169 and G5:144–148 (PDF 3)|130, 5.1.C.2–4|3/3 tiers, 1/3 also in guide|The three classification fields preserve the particular data assets and exposures in order. The attributed low-tier aside extends one of them. Review the examples independently of the ratings.|
|E4|should-review|example|G1:516–521,564–584|37, 46–47|3 premise elements|A relative, imitated identity and money request coincide. The medium, library context and independent fee check distinguish the treatment. Review the premise apart from the mandated defense.|
|T3|should-review|selection|F3:147,154,160,167, G3:138–143|80–81, 3.2.A.1–4|4 policy rows in order|Same progression and bundles of policy examples. The guide adds a decision column. Review which examples accompany each category, especially the last two technical requirements in the final row.|
|W1|should-review|wording|G2:153 (PDF 6), L:180 (PDF 8)|59, 2.1.E.6|10 contiguous words, 9 on guide PDF|The cost-effectiveness definition keeps the comparative predicate across two technical concepts. Rework the comparison at its guide source and refresh the derivative.|
|W2|should-review|wording|G3:337 (PDF 12)|85, 3.4.B.1|9 of 13 sentence tokens|The ACL introduction carries a definitional frame into the expanded name. Review the frame separately from the name.|
|W3|should-review|wording|G3:325 (PDF 11)|86, 3.4.C.3|8 words|The placement explanation retains the complete relationship between two endpoints. Review the relational clause.|
|W4|should-review|wording|R/log-indicators.md:356 (PDF 4)|92, 3.5.E.6|8 contiguous, 10/12 aligned|Most of the evidence cell follows one EK description, with a short change inside. Recast the observation independently.|
|W11|should-review|wording|F5:543–544, G5:759–764 (PDF 13)|143, 5.4.B.4|6 words at both sites|The same two-category phrase begins the recommendation clause in both versions. Review wording and ordering together.|
|W13|should-review|wording|exams/exam-1/items/q44.yaml:36, exam-1/explanations.pdf p11, web exams/exam-1.answers.js explanations264|102, 4.1.A.4|7 words|The answer explanation keeps a comparative opening about embedded equipment. Review its rationale only.|
|S1|should-review|structure|F1:103,242,285,292|42,47–48|4/20 sample passages|Repeated example order or parallel review structure. Check the ingredient list, the coding uses and the two reviewer clauses.|
|S2|should-review|structure|F2:315,322|63|2/20|Two consecutive physical-entry and observation definitions keep the order of qualifications and alternatives.|
|S3|should-review|structure|F3:154,167,392|80–81,89|3/20|Two policy entries and the prevention-tool explanation follow the same sequence of examples and decisions.|
|S4|should-review|structure|F4:58,356,601|103,109,117|3/20|Review the ordered examples in the device, authentication and host-indicator entries.|
|S5|should-review|structure|F5:51,637,738|127,147,149|3/20|Review the execution contrast, the input explanation and the two groups of monitoring examples.|
|T2|note|selection|F5:551–554, G5:766–770, R/crypto-and-hashing.md:61–66|143, 5.4.B.5|2 ordered pairs, then cross-family caveat|Common standard sizes constrain the examples. The selection and comparison order recur, with an additional comparison in our table.|
|T4|note|selection|F4:214–221, R/crypto-and-hashing.md:216|106, 4.2.A.1|7 consecutive tokens of names in index|The algorithm enumeration shares a prefix and order. Treat the list separately from the surrounding paraphrase.|
|W5|note|wording|G3:87 (PDF 3), F3:103|78, 3.1.C.2|6 words in guide, 5 in index|The scanning explanation keeps the same asset order and continues into the purpose clause.|
|W6|note|wording|G3:156 (PDF 6), L:266,774 (PDF 12,33)|81|6 words|Two alternate technical labels share the intervening naming formula.|
|W7|note|wording|G3:522 (PDF 17), G4:357,439 (PDF 13,15), L:391 (PDF 17)|117, 4.4.A.2|6 words at 4 source locations|An article and copula enclose the same expanded term and acronym. Different definitions follow.|
|W8|note|wording|G4:219 (PDF 8), L:19,41 (PDF 1,2)|110, 4.2.D.5|6 words|The same lockout range and condition include a common connecting word.|
|W9|note|wording|G5:450–452 (PDF 8), L:709 (PDF 31)|133, 5.2.C.3|6 words|Expanded access model and acronym continue into the same verb.|
|W10|note|wording|F4:397|110, 4.2.D.1|6 words|A short quantifier and character-selection phrase survive in the complexity example.|
|W12|note|wording|F5:847–848|140, 5.3.B.4|6 words|A commentary note retains the passive derivation clause.|
|W14|note|wording|exams/exam-2/items/q11.yaml:46, exam-2/explanations.pdf p3, web exams/exam-2.answers.js explanations62|31|6 words|Shared description of network monitoring in the rationale.|
|W15|note|wording|exams/exam-4/items/q49.yaml:46, exam-4/explanations.pdf p13, web exams/exam-4.answers.js explanations288|81, 3.2.A.4|7 words|A policy constraint follows the same grammatical form and term sequence.|
|W16|note|wording|exams/exam-4/frq.yaml:924, exam-4/scoring-guidelines.pdf p7, web exams/exam-4.answers.js scoring275|177|6 words|A short rule-edit instruction shares its object and row number. The surrounding task is outside this audit.|
|W17|note|wording|app/src/text/catalogue.ts:445, web app.js offset 110359|178|5 words|Shared scoring label. Treat separately as a functional heading.|
|W18|note|wording|Short-run register below, by file and line|Pages in register|5 words per entry|Residual short phrases in the index and study text include conventional task language and fixed relationships. Review alongside the structural verdicts. No entire objective was equal. The register omits W17 and includes built witnesses for cross-checking.|

## Expected identifiers under R5

Five unit names and 24 topic names occur as identifiers. Punctuation and line breaks may differ. Each title below comes from our index. Guide headings and the corresponding built guide repeat the identifiers. These are excluded from findings.

|ID|Our identifier|Index line|Guide line|Description PDF p.|
|---|---|---|---|---|
|1|Introduction to Security|F1:4|G1:7|25|
|1.1|Understanding Social Engineering|F1:9|G1:33|25|
|1.2|Suspicious Website Logins|F1:76|G1:181|25|
|1.3|Best Practices for Public Networks|F1:136|G1:335|25|
|1.4|AI-Based Cybersecurity Attacks|F1:202|G1:512|25|
|1.5|Leveraging AI in Cyber Defense|F1:275|G1:690|25|
|2|Securing Spaces|F2:4|G2:7|25|
|2.1|Cyber Foundations|F2:9|G2:15|25|
|2.2|Physical Vulnerabilities and Attacks|F2:292|G2:243|25|
|2.3|Protecting Physical Spaces|F2:405|G2:342|25|
|2.4|Detecting Physical Attacks|F2:478|G2:448|25|
|3|Securing Networks|F3:4|G3:7|26|
|3.1|Network Vulnerabilities and Attacks|F3:9|G3:23|26|
|3.2|Protecting Networks: Managerial Controls and Wireless Security|F3:137|G3:130|26|
|3.3|Protecting Networks: Segmentation|F3:202|G3:205|26|
|3.4|Protecting Networks: Firewalls|F3:258|G3:295|26|
|3.5|Detecting Network Attacks|F3:369|G3:437|26|
|4|Securing Devices|F4:4|G4:7|26|
|4.1|Device Vulnerabilities and Attacks|F4:9|G4:13|26|
|4.2|Authentication|F4:203|G4:95|26|
|4.3|Protecting Devices|F4:445|G4:237|26|
|4.4|Detecting Attacks on Devices|F4:565|G4:347|26|
|5|Securing Applications and Data|F5:4|G5:7|26|
|5.1|Application and Data Vulnerabilities and Attacks|F5:9|G5:22|26|
|5.2|Protecting Applications and Data: Managerial Controls and Access Controls|F5:171|G5:209|26|
|5.3|Protecting Stored Data with Cryptography|F5:376|G5:501|26|
|5.4|Asymmetric Cryptography|F5:470|G5:692|26|
|5.5|Protecting Applications|F5:598|G5:889|26|
|5.6|Detecting Attacks on Data and Applications|F5:657|G5:1051|26|

## Passage sample

All 100 passages are the named index paraphrases. **Yes** means the sentence or its immediate continuation tracks both structure and order. **No** allows shared terms or facts. The percentage and longest exact aligned block use unfiltered words within the corresponding code, unlike the file-wide measurements. S1–S5 collect positive verdicts.

### Unit 1

|Code|File and line|Description PDF p.|Aligned %|Block|Tracks structure and order?|
|---|---|---|---|---|---|
|1.1.A|specs/framework/unit-1.yaml:15|40|35|2|No — Recognition replaces direct identification, with a different object.|
|1.1.B|specs/framework/unit-1.yaml:33|40|36|2|No — Reframes the cause as an explanation of the victim’s action.|
|1.1.C|specs/framework/unit-1.yaml:55|41|33|2|No — Recipient moves into a relative clause.|
|1.2.C|specs/framework/unit-1.yaml:115|43|27|1|No — Changes the object of the requested explanation.|
|1.3.C|specs/framework/unit-1.yaml:181|45|34|3|No — Opens with habits and ends with settings.|
|1.4.A|specs/framework/unit-1.yaml:208|46|46|4|No — Same task and technical noun, expanded purpose clause.|
|1.5.A|specs/framework/unit-1.yaml:281|48|50|2|No — Same task verb and asset categories, recast actor and predicate.|
|1.5.B|specs/framework/unit-1.yaml:306|48|40|3|No — Moves performance claims to the end.|
|1.1.A.2|specs/framework/unit-1.yaml:25|40|32|3|No — Starts with the pair, then uses separate definitions.|
|1.1.C.3|specs/framework/unit-1.yaml:71|41|32|2|No — Changes actor and groups consequences under one condition.|
|1.2.A.1|specs/framework/unit-1.yaml:86|42|43|4|No — Separates scope from examples of guesses.|
|1.2.A.2|specs/framework/unit-1.yaml:92|42|34|2|No — Labels and compresses the signs into a list.|
|1.2.B.1|specs/framework/unit-1.yaml:103|42|35|4|Yes — Recipe components and personal details follow the same two-stage order.|
|1.2.C.1|specs/framework/unit-1.yaml:119|43|42|4|No — Splits the criteria from ways of meeting them.|
|1.2.C.2|specs/framework/unit-1.yaml:125|43|41|3|No — Moves the disfavored inputs to subject position.|
|1.3.B.3|specs/framework/unit-1.yaml:175|45|33|3|No — Leads with the search, then interprets the signal.|
|1.3.C.3|specs/framework/unit-1.yaml:197|45|42|5|No — Recasts the explanation around who can observe traffic.|
|1.4.A.6|specs/framework/unit-1.yaml:242|47|48|3|Yes — Same three uses in sequence, now grouped under one lead-in.|
|1.5.A.1|specs/framework/unit-1.yaml:285|48|44|4|Yes — Same review sequence and reviewer role, compressed into one sentence.|
|1.5.A.2|specs/framework/unit-1.yaml:292|48|36|3|Yes — Repeats the parallel proposal and review frame.|

### Unit 2

|Code|File and line|Description PDF p.|Aligned %|Block|Tracks structure and order?|
|---|---|---|---|---|---|
|2.1.A|specs/framework/unit-2.yaml:15|55|46|2|No — Changes the classification object, with a short task stem.|
|2.1.F|specs/framework/unit-2.yaml:240|60|31|2|No — Turns the category label into a subordinate clause.|
|2.1.G|specs/framework/unit-2.yaml:264|61|21|1|No — Recasts the purpose around combining protections.|
|2.2.A|specs/framework/unit-2.yaml:298|63|33|2|No — Moves frequency to the end.|
|2.2.B|specs/framework/unit-2.yaml:340|64|32|2|No — Adds a consequence series and changes the causal frame.|
|2.3.B|specs/framework/unit-2.yaml:427|67|21|2|No — Reframes the action as a choice conditional on risk.|
|2.4.B|specs/framework/unit-2.yaml:513|68|26|2|No — Puts the location decision first.|
|2.4.C|specs/framework/unit-2.yaml:542|69|30|1|No — Makes timing the outcome of applying evidence.|
|2.1.B.5|specs/framework/unit-2.yaml:97|56|40|3|No — Leads with motive and subordinates the actors.|
|2.1.C.5|specs/framework/unit-2.yaml:132|57|46|4|No — Starts with the goal, then describes movement.|
|2.1.D.3|specs/framework/unit-2.yaml:166|57|49|5|No — Condenses two risk dimensions to one pairing.|
|2.1.E.5|specs/framework/unit-2.yaml:228|59|41|4|No — Leads from limits to residual risk, with a separate inference.|
|2.2.A.1|specs/framework/unit-2.yaml:302|63|42|2|No — Short factual relation with the mechanism promoted to subject.|
|2.2.A.3|specs/framework/unit-2.yaml:315|63|45|5|Yes — Preserves the entry, means and awareness clauses in order.|
|2.2.A.4|specs/framework/unit-2.yaml:322|63|47|3|Yes — Preserves observation, purpose and the recording alternative in sequence.|
|2.2.A.5|specs/framework/unit-2.yaml:328|63|52|3|No — Compresses a definition into a single purpose clause.|
|2.2.B.1|specs/framework/unit-2.yaml:344|64|41|5|No — Puts natural events first and separates their effect.|
|2.3.B.7|specs/framework/unit-2.yaml:467|67|38|4|No — Contrasts scale in a single coordinated sentence.|
|2.4.A.2|specs/framework/unit-2.yaml:494|68|46|4|No — Condenses observation and intervention into one action.|
|2.4.A.4|specs/framework/unit-2.yaml:506|68|51|3|No — Changes emphasis to the people present. The two actions follow ordinary time order.|

### Unit 3

|Code|File and line|Description PDF p.|Aligned %|Block|Tracks structure and order?|
|---|---|---|---|---|---|
|3.1.A|specs/framework/unit-3.yaml:15|76|33|2|No — Common recognition task with frequency moved.|
|3.2.B|specs/framework/unit-3.yaml:174|81|14|1|No — Replaces the technical task verb with a setup instruction.|
|3.3.B|specs/framework/unit-3.yaml:231|82|42|2|No — Recasts a technical noun as an action.|
|3.4.B|specs/framework/unit-3.yaml:293|85|33|3|No — Changes the direction and condition clauses.|
|3.4.D|specs/framework/unit-3.yaml:340|86|48|2|No — Adds an explicit pair of opposing actions.|
|3.5.A|specs/framework/unit-3.yaml:375|89|40|2|No — Moves monitoring into a relative clause.|
|3.5.B|specs/framework/unit-3.yaml:405|90|54|4|No — Common instructional opening, different main action and outcome.|
|3.5.D|specs/framework/unit-3.yaml:466|91|32|2|No — Changes the criterion into a consequence question.|
|3.1.B.2|specs/framework/unit-3.yaml:57|77|48|4|No — Shifts agency to a person and uses a stepping-stone analogy.|
|3.2.A.2|specs/framework/unit-3.yaml:154|80|46|4|Yes — Baseline, account handling and port controls follow the same order.|
|3.2.A.4|specs/framework/unit-3.yaml:167|81|51|5|Yes — Recast opening, then the same ordered multi-condition illustration.|
|3.2.B.3|specs/framework/unit-3.yaml:190|81|44|3|No — Foregrounds the reason for protection before listing protocol status.|
|3.3.A.3|specs/framework/unit-3.yaml:225|82|47|3|No — Leads with the virtual network and contrasts two kinds of connection.|
|3.3.B.3|specs/framework/unit-3.yaml:247|83|44|5|No — Makes segments the subject and compresses the result.|
|3.4.A.2|specs/framework/unit-3.yaml:274|85|41|3|No — Puts the evidence limit first and abbreviates the fields.|
|3.4.D.1|specs/framework/unit-3.yaml:344|86|41|2|No — Reframes the requirements around the traffic involved.|
|3.5.A.1|specs/framework/unit-3.yaml:379|89|44|4|No — Starts from storage and works back to the producers.|
|3.5.A.3|specs/framework/unit-3.yaml:392|89|48|4|Yes — Same extension of analysis to intervention followed by an ordered action list.|
|3.5.D.4|specs/framework/unit-3.yaml:490|92|42|5|No — Starts with evasion and then defines the error.|
|3.5.E.3|specs/framework/unit-3.yaml:513|92|43|4|No — Organizes the indicators by observation point.|

### Unit 4

|Code|File and line|Description PDF p.|Aligned %|Block|Tracks structure and order?|
|---|---|---|---|---|---|
|4.1.C|specs/framework/unit-4.yaml:106|104|40|2|No — Adds the follow-on harm explicitly.|
|4.1.D|specs/framework/unit-4.yaml:164|105|32|2|No — Puts rating and recording before the criteria.|
|4.2.B|specs/framework/unit-4.yaml:272|107|46|2|No — Turns the causal link into a selection question.|
|4.2.C|specs/framework/unit-4.yaml:335|109|25|2|No — Adds a second operation and recasts the object.|
|4.3.A|specs/framework/unit-4.yaml:452|114|25|1|No — Shifts the focus to policies governing use.|
|4.3.B|specs/framework/unit-4.yaml:481|115|58|3|No — Adds specific operations before the product category.|
|4.3.D|specs/framework/unit-4.yaml:522|115|33|1|No — Changes the object and moves scope to the end.|
|4.4.D|specs/framework/unit-4.yaml:687|119|29|2|No — Foregrounds evidence and narrows the task.|
|4.1.A.5|specs/framework/unit-4.yaml:58|103|37|4|Yes — Definition followed by the same progression of example domains despite some internal reordering.|
|4.1.B.1|specs/framework/unit-4.yaml:71|103|35|2|No — Compresses purpose and effects under one subject.|
|4.1.D.4|specs/framework/unit-4.yaml:195|105|35|3|No — Recasts the definition. A separate illustration is retained.|
|4.2.A.1|specs/framework/unit-4.yaml:214|106|45|7|No — Rephrased process, with shared algorithm names in sequence.|
|4.2.C.3|specs/framework/unit-4.yaml:356|109|47|5|Yes — Factor definition, examples and dependence on handling remain in sequence.|
|4.3.D.2|specs/framework/unit-4.yaml:535|115|40|2|No — Moves directly from local rules to stopping behavior.|
|4.3.D.4|specs/framework/unit-4.yaml:554|116|50|4|No — Regroups endpoint fields and merges alternatives.|
|4.4.A.2|specs/framework/unit-4.yaml:584|117|47|4|No — Short definitional opening with a different predicate.|
|4.4.A.4|specs/framework/unit-4.yaml:601|117|47|4|Yes — Evidence sources precede the same ordered categories of anomalies.|
|4.4.A.6|specs/framework/unit-4.yaml:618|118|39|3|No — Shifts from classification to what two records can reveal.|
|4.4.C.2|specs/framework/unit-4.yaml:668|119|36|4|No — Condenses the lead-up and emphasizes the timing of evidence.|
|4.4.D.3|specs/framework/unit-4.yaml:711|120|47|3|No — Reorganizes the markers around account count and timing.|

### Unit 5

|Code|File and line|Description PDF p.|Aligned %|Block|Tracks structure and order?|
|---|---|---|---|---|---|
|5.1.C|specs/framework/unit-5.yaml:131|129|35|1|No — Splits assessment and recording into successive actions.|
|5.2.C|specs/framework/unit-5.yaml:245|133|43|3|No — Makes model selection the main question.|
|5.3.A|specs/framework/unit-5.yaml:383|139|38|3|No — Same instructional opening, rephrased result.|
|5.3.B|specs/framework/unit-5.yaml:429|140|42|3|No — Replaces a task noun with two actions.|
|5.4.C|specs/framework/unit-5.yaml:561|143|27|1|No — Leads with the tools and adds generation as an explicit step.|
|5.5.A|specs/framework/unit-5.yaml:605|146|54|3|No — Recasts the two named principles as actions.|
|5.5.B|specs/framework/unit-5.yaml:633|147|40|2|No — Leads from checking input to a reduced risk.|
|5.6.A|specs/framework/unit-5.yaml:664|148|48|3|No — Expands the methods before naming the target.|
|5.1.B.1|specs/framework/unit-5.yaml:51|127|56|4|Yes — Same progression from a definition to local and remote execution, condensed.|
|5.2.A.3|specs/framework/unit-5.yaml:201|131|39|4|No — Reorganizes the purpose around assigning protection levels.|
|5.2.C.3|specs/framework/unit-5.yaml:265|133|36|5|No — Condenses the decision mechanism and separates use with other controls.|
|5.2.C.5|specs/framework/unit-5.yaml:277|134|39|4|No — Starts with the model and groups the comparisons.|
|5.2.C.6|specs/framework/unit-5.yaml:284|134|46|4|No — Shared two-property sequence follows the model, with different explanatory clauses.|
|5.3.A.2|specs/framework/unit-5.yaml:393|139|33|3|No — Combines two operations and removes intermediate steps.|
|5.3.B.3|specs/framework/unit-5.yaml:451|140|33|3|No — Regroups a list of software choices under the operations.|
|5.4.A.1|specs/framework/unit-5.yaml:482|142|53|4|No — Single purpose statement with common names for the participants and keys.|
|5.4.C.1|specs/framework/unit-5.yaml:565|143|53|5|No — Combines names and applications and reverses the final pair.|
|5.5.B.1|specs/framework/unit-5.yaml:637|147|40|5|Yes — Keeps the input mechanism, naming step and example sequence.|
|5.6.B.3|specs/framework/unit-5.yaml:717|149|41|3|No — Leads with types of data and compresses the compliance point.|
|5.6.C.2|specs/framework/unit-5.yaml:738|149|37|3|Yes — Preserves the split and order of two groups of monitoring examples.|

## Worked examples

A yes indicates an analogous example, including a comparable procedural demonstration. The explanation distinguishes a shared concept from reuse of a particular case. The first table covers every marked worked example, including inline labels. The second records additional demonstrations and closely related illustrations.

### 40 marked worked examples

|Our passage|Description PDF p.|Similar example?|
|---|---|---|
|G1:58 Read the message twice|35, 40, 160–161|Yes, pressure in a message. Booking terms and the two readings differ.|
|G1:183 Which rows belong together?|35–36, 42, 162|Yes, compare sign-in records. Different account, events and grouping logic.|
|G1:392 Inspect a network name|36, 44–45|Yes, public access decision. Local name comparison and the whitespace test are distinct.|
|G1:564 Check the speaker and the claim separately|37, 46–47|Yes, relative and payment premise. Separate verification of the fee adds a second decision. See E4.|
|G1:723 Test the warning before trusting it|48–49, 90|No comparable worked calculation or local warning test.|
|G2:73 Reconstruct a night at Pinecross|53, 57|No comparable incident timeline. Phase categories are shared.|
|G2:109 Two risks competing for one repair slot|58–59|Yes, nonfinancial incentive. The repair choice, two records and local grid differ.|
|G2:135 Put a price on annual risk|58–59|No equivalent fleet-cost arithmetic or loss history.|
|G2:186 Classify the action in each work order|59–61|No parallel work orders. The classification axes are shared.|
|G2:257 Three accounts of one doorway|63–64|Yes, entry behavior. The three reports make a different evidence comparison.|
|G2:314 Mira's walk-through notes|65|Yes, tier exercise. Different objects and exposure chains in all three rows.|
|G2:364 Write two tiers of the desk policy|66|No corresponding two-tier desk policy.|
|G2:392 Read a door decision|67–69|No matching schedule or badge decisions.|
|G2:410 Follow a power interruption|67|Yes, power continuity. The local durations and service decisions differ.|
|G2:463 Two uses for one camera|68–69|Yes, camera use. The same corridor at two times is a new comparison.|
|G2:478 Compare positions before buying equipment|53, 68–69|Yes, placement task. Library plan and trade-offs differ.|
|G2:508 The long opening|69|Yes, door records. Distinct times, corroboration and longer-event reversal.|
|G3:85 Write a risk finding|78–79, 156|Yes, risk ranking. New findings, scanner labels and local reassessment.|
|G3:160 Review a staff wireless installation|80–81|Yes, wireless policy checks. Installation constraints and audit results differ.|
|G3:233 Can a tablet reach the loans?|82–84|Yes, segmentation. Distinct network, parties and path tests.|
|G3:356 Write and trace the preview rules|86–87, 158|Yes, precedence and exceptions. Own hosts, row conditions and preview requirement.|
|G3:464 How many alerts will Mira see?|90, 94|No matching scored event set or threshold calculation.|
|G3:491 Choose a detector for each network|90–92, 94|Yes, method selection. Performance trade-offs applied to different environments.|
|G3:530 Find the change in the logs|92–93, 162|Yes, changed mappings. Other evidence, values and comparison windows differ.|
|G4:54 Record a defensible risk rating|105|Yes, two analogous rating mechanisms. Library cases differ. The appended convention at L66 repeats a specific case, E1.|
|G4:185 Configure the editing desk|110|Yes, configuration task. Different local settings and time arithmetic.|
|G4:276 Compare the desk with policy|114–115|No matching desk evidence or pass/fail sequence.|
|G4:289 Which transfers can leave the desk?|116, 165|Yes, outbound restriction. Different endpoints, rows and repair.|
|G4:404 Reconstruct the evening session|99–100, 117–120, 166–171|Yes, correlate records. Different machines, events and conclusions.|
|G5:29 |127, 129|No parallel interview or three winter incidents.|
|G5:119 Write the risk entry|129–130|Yes, risk tiers. New interview cases. The L144 aside retains a specific case, E2.|
|G5:272 Why can Mira edit?|133–134|Yes, access decisions. The single editing request across models differs.|
|G5:380 |135–136, 157|Yes, mode changes. New editing sequence. Adjacent command choices recur, T1.|
|G5:559 |140|Yes, block count. Different fragment and comparison across key lengths.|
|G5:578 Recover a disposable file|140–141|Yes, taught command pair. Distinct disposable file, recovery and checks.|
|G5:725 |142, 145|Yes, key roles. Reverse message and collection context differ.|
|G5:773 Follow a small file through RSA|144–145|Yes, command workflow. Additional file-size and recovery observations.|
|G5:974 Review a batch of release slips|146–147|Yes, input checks. Different form, batch and field decisions.|
|G5:1060 |148–150|Yes, unusual activity. New shift baseline, account and timed events.|
|G5:1122 Compare a trusted digest with a fresh reading|150|Yes, digest verification. Own sample file, environment checks and changes.|

### Additional demonstrations

|Our passage|Description PDF p.|Similar example?|
|---|---|---|
|G1:386 |44–45|Yes, encrypted traffic visibility. New visitor decision.|
|G1:436 |45|Yes, observer comparison. Original library route and diagram.|
|G1:516 |37, 46–47|Yes, introduces the later payment case, E4.|
|G2:107 |58–59|Yes, numeric scale. A brief classification check.|
|G3:36 |76, 92|Yes, changed destination. Own addresses and timeline.|
|G3:53 |77|Yes, redirection. A distinct library hostname.|
|G3:55 |77, 92|Yes, amplification. Different setting and diagnosis.|
|G4:101 |106, 111|Yes, digest behavior. Different local comparison.|
|G4:203 |110|No matching lockout timeline.|
|G5:96 |129|No matching buffer capacity and input pair.|
|G5:105 |129|Yes, specific path narrative, E3.|
|G5:211 |131|Yes, data states. One form supplies the new through-line.|
|G5:298 |134|Yes, clearance rules. A distinct middle-level check.|
|G5:322 |135–136|Yes, file modes. Local listing differs, but three subsequent choices match, T1.|
|G5:358 |135–136|No equivalent extended group and mask demonstration.|
|G5:404 |136|Yes, one shared operation, followed by different changes, T1.|
|G5:744 |143|Yes, related comparison choices, T2.|
|G5:1190 |150–151, 161, 170|Yes, interpreting requests. New fields, thresholds and limitations.|

## Figure comparison

All paths are relative to study/assets/. Each entire SVG was reviewed from L1, including the text alternatives. The page column identifies the closest relevant material, including prose where there is no counterpart image.

|Figure|Description PDF p.|Redraw?|
|---|---|---|
|unit-1-privacy.svg:1|45|No. The two protection spans are the guide’s own illustration.|
|unit-2-attack-phases.svg:1|57|No. A labeled progression applies the phase list.|
|unit-2-defense-layers.svg:1|61–62|No. Same layer concepts, different grouping and encoding.|
|unit-2-library-floorplan.svg:1|53, 68–69|No. The building and placement exercise are specific to the guide.|
|unit-3-alert-threshold.svg:1|90, 94|No. Discrete scored decisions illustrate a different calculation.|
|unit-3-arp-poisoning.svg:1|76, 92, 162|No. Gateway snapshots use local values.|
|unit-3-segments.svg:1|82–84|No. Library topology with its own sites and subnets.|
|unit-4-first-match.svg:1|115–116, 165|No. One request is followed through the guide’s rules.|
|unit-4-password-checks.svg:1|107–108, 112–113|No. The contrast concerns where attempts are observable.|
|unit-4-salted-hashing.svg:1|107, 111–113|No. Enrollment and later verification are combined in a new flow.|
|unit-5/levels.svg:1|134, 137–138|No. The decision grid applies a standard model.|
|unit-5/permission-string.svg:1|135–136|No. A shared mode value is part of T1, the positional diagram is independent.|
|unit-5/public-key-flow.svg:1|142–145|No. Key roles recur, with different routing, labels and staging.|
|unit-5/traversal-climb.svg:1|129|No redraw. The underlying prose example is the issue, E3.|

## Tables and arrangement

Each row lists table starts in the named source. I compared field choice, order, example membership and row progression, including aligned text listings. The PDF versions use the same underlying study selections. Drill answer lists and the checklist use question or curriculum ordering. The glossary uses alphabetical order.

|Source and lines|Reference pages|Selection and arrangement|
|---|---|---|
|G1 48,71,196,271,375,550,568,703,754|35–38,40–49,160–162|The login comparison uses a familiar record type. The library adds device evidence, interpretation and its own chronology. Review the video premise under E4.|
|G2 26,77,113,124,143,188,215,259,282,318,368,396,414,424,484,512|53,55–69|The grid, competing records, door history and elapsed-time table supply new cells and judgments. Recurrent classifications track the required categories.|
|G3 13,31,93,138,164,215,237,250,305,341,364,384,393,403,445,472,503,534,549,559,568,578,629|73–94,158,162|T3 concerns policy selection. The other tables use new inventory, ranges, risk evidence, scores and case traces. A run of four network header fields also occurs on p158. Their roles follow rule syntax.|
|G4 31,58,116,149,166,177,189,243,261,280,301,311,359,388,408,427|99–100,102–120,165–171|Five adjacent host rule field labels recur at L301 and p165. The final field and data differ. The desk records have a different chronology and case. See E1 for the prose after the rating table.|
|G5 125,217,279,337,352,534,563,728,753,821,982,996,1067,1106,1133,1207|125,127–151,157|T1 concerns the numeric choices at L352. Other tables add role decisions, byte counts, inputs and evidence checks. E2 concerns the aside following the risk exercise.|
|R/crypto-and-hashing.md 19,36,49,61,81,124,170,218,233,266,278,295–300|106–113,136,139–145,150|T1 and T2 cover the reused selections. Other rows break down arguments, computed values and observations with new comparison columns.|
|R/firewall-tables.md 18,67,104,125,133|85–88,158,165|Field sequence partly follows the taught notation. Both tables have five entries and a local range, exception and outbound case. The before/after comparison is new.|
|R/log-indicators.md 17,353,363,375,391 and fixed-width records|89–94,117–120,148–151,161–171|Common logging fields and categories. New event values and interpretation columns. W4 covers a specific cell.|
|R/permissions.md 21,55 and listings|135–136,157|File metadata follows the command output. The ordered digit grid enumerates the full domain.|
|study/drills/README.md 11,67|23,25–26,135–136|Internal schema and links to local generators. No matching catalog arrangement.|
|specs/exam-format.md 8,19,45 and specs/framework/skills.yaml:2|23,153–155|Section fields and skill code order reflect the exam. Skills are flattened into a list. The verb table uses independent task descriptions.|
|specs/calibration.yaml 36–58,68–134,136–155|156–174,176–191|Sample indexing preserves question order for 22 entries and scoring order for 14 criteria. The local annotations, format grammars and measurement fields serve as metadata. Field correspondence is expected. No sample question text was assessed.|
|F1–F5 topics and learning_objectives at L7 onward, study/checklist.md:13 onward|25–26,39,54,75,101,126|Required order and code hierarchy. Explicit example lists in E1–E3, T1–T4 and S1–S5 remain separate concerns.|

## Built text and provenance

No untraced instructional paragraph surfaced in a study PDF, exam review PDF, catalog or decoded answer payload. The following inventory groups repeated template expansions by location. It includes non-instructional additions so apparent built-only strings can be checked. Template variables denote the value in the individual file. Boilerplate from dependencies is identified by location and function only.

|Built location|Text or pattern found in the build|Source check|
|---|---|---|
|All 100 study/*-seed-*-12.pdf running heads and feet|Practice, family name in sentence case, Seed N, 12 problems, page number|Filename-derived combination in tools/apcy/pdf/study.py:85–93. Each family and seed is listed in the file register.|
|study/topic-*.pdf, unit-*.pdf, other study PDFs, page headers and footers|Practice, Study guide or Reference with topic, unit or title and page number|Same generator. Section labels, link text and coverage codes are source-backed.|
|exam-1 through exam-5, section-i.pdf and section-ii.pdf p1, answer-sheet.pdf p1, answer-key.pdf pp1–2, all-keys.pdf pp1–10|Form number, section totals and time, question ranges, row numbers and alignment rows|Generated labels and data combinations from tools/apcy/pdf/documents.py and exam metadata. No additional instruction identified.|
|Each exam’s explanations.pdf, scoring-guidelines.pdf and score-worksheet.pdf|Question plus answer letter, part plus points, evidence row references and calculated scores|Template expansions in tools/apcy/pdf/documents.py:165–230 onward. Extracted neighboring columns can look like additional sentences.|
|Web catalog, form headers and home screen|Practice Exam N and the interpolated question count with written-section label|app/src/text/catalogue.ts:199,222 plus catalog data. No residual five-word window in the decoded catalog, answer or directions payloads.|
|Web app.js offsets 101–1831 and 9787–10783|Composite scoring IDs and namespace strings|Generated or dependency metadata. No displayed study prose.|
|Web app.js offset 113332|Bundled third-party notice string, 37,798 characters|License aggregation. No study instruction.|
|Web app.js around offsets 193064–400469 and 566761–730141|Editor messages, parser errors, paths, required-field, pattern and bounds diagnostics|68 editor and 579 validation blocks with unmatched windows. Bundled library and generated validation text. The teaching and scoring UI labels trace to the app sources, including W17.|
|study/file-access-seed-*-12.pdf p2, permissions.pdf p1, unit-5.pdf pp3,7|Permission characters fused with following numbers or labels, split rating text|Extraction artifacts at row and column edges. Discounted as new text.|
|study/log-indicators.pdf p1 and unit-4.pdf pp4,14|Broken long field values, digest fragments and truncated session labels|Extraction artifacts within listings and diagrams. No new prose.|

The vocabulary check yielded 114 distinct unmatched tokens across the build, including fragments of table cells, library identifiers and dynamic diagnostics. The five-word screen returned 7,406 distinct windows across 2,185 blocks, including 686 app.js blocks. These are candidate differences before checking formatting and provenance. A window across two columns, a generated number and a label, or two neighboring rubric fields need not appear literally in one source file. This test has less sensitivity to short rearrangements of existing words and content conveyed only by images.

## W18 · Short-run register

These are five-token witnesses after the file filter, grouped by source and ordered by occurrence. The notation is our block start, PDF page or web field → reference page. A pair can occur more than once. Common phrases and incidental field boundaries are retained here for review. The repeated locations make any changes in the built reading order visible. The 79 LO and 335 EK paraphrases had zero full-entry matches against their own references.

|Source or build|Location → page|
|---|---|
|specs/framework/unit-1.yaml|168→45, 197→45, 204→30, 212→46, 236→47, 252→47, 299→48, 310→48|
|specs/framework/unit-2.yaml|79→56, 166→57, 216→59, 315→63, 344→64, 535→110, 546→69|
|specs/framework/unit-3.yaml|19→76, 19→76, 23→76, 23→76, 23→76, 40→77, 40→77, 40→77, 69→78, 81→44, 103→78, 116→79, 116→79, 124→79, 147→80, 167→81, 247→83, 253→83, 360→87, 438→91, 445→90, 452→91, 459→91, 490→92|
|specs/framework/unit-4.yaml|183→105, 192→105, 307→108, 335→41, 356→109, 426→110, 576→117|
|specs/framework/unit-5.yaml|189→131, 324→182, 387→139, 565→143, 637→147|
|study/checklist.md|74→41|
|study/drills/unit-4/topic-4.3/answers.md|45→86|
|study/drills/unit-4/topic-4.3/items/q04.yaml|53→86|
|study/drills/unit-5/topic-5.4/answers.md|35→144|
|study/drills/unit-5/topic-5.4/items/q03.yaml|46→144|
|study/glossary.md|164→108, 200→131, 357→106, 493→106, 494→106, 703→144, 734→48, 803→139, 889→108|
|study/guides/unit-1.md|246→135, 848→48|
|study/guides/unit-2.md|64→108|
|study/guides/unit-3.md|143→81|
|study/guides/unit-4.md|207→106|
|study/guides/unit-5.md|432→131, 488→133, 658→139, 862→144|
|study/reference/crypto-and-hashing.md|43→142, 295→182, 300→136|
|study/reference/log-indicators.md|59→169, 108→171, 377→90, 387→92|
|study/reference/permissions.md|145→182|
|exam-1/explanations.pdf|4→67|
|exam-2/explanations.pdf|14→86|
|exam-3/explanations.pdf|1→143, 5→182|
|exam-4/explanations.pdf|1→75, 6→92, 8→115, 14→106|
|exam-5/explanations.pdf|1→68, 12→182|
|study/checklist.pdf|3→41|
|study/crypto-and-hashing.pdf|1→142, 2→140, 4→182, 4→136|
|study/glossary.pdf|8→108, 9→131, 15→106, 21→106, 21→106, 30→144, 32→48, 35→139, 38→108|
|study/log-indicators.pdf|1→169, 2→171, 4→90, 4→92|
|study/permissions.pdf|2→182|
|study/topic-4.3.pdf|3→86|
|study/topic-5.4.pdf|2→144|
|study/unit-1.pdf|4→42, 4→135, 14→48|
|study/unit-2.pdf|2→108|
|study/unit-3.pdf|5→81|
|study/unit-4.pdf|8→106|
|study/unit-5.pdf|8→131, 9→133, 11→139, 15→144|
|exams/exam-1.answers.js|explanations107→67|
|exams/exam-2.answers.js|explanations322→86|
|exams/exam-3.answers.js|explanations6→143, explanations108→182|
|exams/exam-4.answers.js|explanations6→75, explanations126→92, explanations168→115, explanations322→106|
|exams/exam-5.answers.js|explanations6→68, explanations276→182|

## Shared runs by file

**Max** and **≥6** measure retained matches. **Lengths** gives the count at every observed length as length×count, including singleton runs. Omitted lengths have count zero. **Witness** gives a candidate block start and a reference page for the first retained maximum. **Raw** is the maximum before the hit filter. A dash indicates no retained match. Source locations are lines, PDF locations are pages, and web locations follow the method above. Count files independently because PDFs, glossary entries and item YAML can repeat one source passage.

### Specifications (10)

|File|Max|≥6|Lengths|Witness → p.|Raw|
|---|---|---|---|---|---|
|specs/calibration.yaml|3|0|1×425, 2×70, 3×6|17→86|4|
|specs/exam-format.md|4|0|1×263, 2×115, 3×21, 4×6|5→1|10|
|specs/framework/README.md|2|0|1×11, 2×1|3→114|2|
|specs/framework/skills.yaml|3|0|1×103, 2×60, 3×10|6→23|3|
|specs/framework/unit-1.yaml|5|0|1×637, 2×360, 3×72, 4×14, 5×8|168→45|5|
|specs/framework/unit-2.yaml|5|0|1×1119, 2×613, 3×128, 4×37, 5×7|79→56|7|
|specs/framework/unit-3.yaml|5|0|1×1045, 2×627, 3×164, 4×46, 5×24|19→76|5|
|specs/framework/unit-4.yaml|6|1|1×874, 2×509, 3×81, 4×21, 5×7, 6×1|397→110|7|
|specs/framework/unit-5.yaml|6|2|1×927, 2×632, 3×124, 4×34, 5×5, 6×2|543→143|9|
|specs/scope-boundaries.md|4|0|1×209, 2×82, 3×15, 4×1|34→59|5|

### Study prose and figures (30)

|File|Max|≥6|Lengths|Witness → p.|Raw|
|---|---|---|---|---|---|
|study/README.md|4|0|1×926, 2×104, 3×104, 4×58|293→30|6|
|study/assets/unit-1-privacy.svg|3|0|1×17, 2×13, 3×8|2→41|3|
|study/assets/unit-2-attack-phases.svg|3|0|1×20, 2×14, 3×1|3→65|3|
|study/assets/unit-2-defense-layers.svg|2|0|1×44, 2×22|2→173|5|
|study/assets/unit-2-library-floorplan.svg|3|0|1×47, 2×15, 3×1|3→100|3|
|study/assets/unit-3-alert-threshold.svg|3|0|1×27, 2×4, 3×1|3→90|3|
|study/assets/unit-3-arp-poisoning.svg|3|0|1×48, 2×10, 3×1|2→77|3|
|study/assets/unit-3-segments.svg|2|0|1×25, 2×8|3→30|2|
|study/assets/unit-4-first-match.svg|3|0|1×21, 2×18, 3×1|24→158|3|
|study/assets/unit-4-password-checks.svg|3|0|1×31, 2×9, 3×2|4→128|3|
|study/assets/unit-4-salted-hashing.svg|3|0|1×36, 2×6, 3×4|4→75|3|
|study/assets/unit-5/levels.svg|2|0|1×29, 2×6|2→9|2|
|study/assets/unit-5/permission-string.svg|4|0|1×16, 2×13, 4×1|2→182|4|
|study/assets/unit-5/public-key-flow.svg|4|0|1×23, 2×13, 3×1, 4×1|3→145|4|
|study/assets/unit-5/traversal-climb.svg|3|0|1×34, 2×11, 3×3|2→172|3|
|study/checklist.md|5|0|1×364, 2×222, 3×119, 4×9, 5×1|74→41|7|
|study/drills/README.md|4|0|1×297, 2×70, 3×6, 4×2|5→66|4|
|study/glossary.md|10|7|1×5811, 2×2360, 3×439, 4×36, 5×9, 6×6, 10×1|180→59|10|
|study/guides/README.md|2|0|1×9, 2×1|3→114|2|
|study/guides/unit-1.md|5|0|1×2928, 2×1418, 3×145, 4×16, 5×2|246→135|7|
|study/guides/unit-2.md|10|1|1×3504, 2×1368, 3×143, 4×15, 5×1, 10×1|153→59|10|
|study/guides/unit-3.md|9|5|1×3718, 2×1613, 3×212, 4×27, 5×1, 6×3, 8×1, 9×1|337→85|9|
|study/guides/unit-4.md|6|3|1×3070, 2×1168, 3×120, 4×12, 5×1, 6×3|219→110|6|
|study/guides/unit-5.md|6|2|1×3972, 2×1708, 3×168, 4×21, 5×4, 6×2|450→133|12|
|study/plan.md|4|0|1×63, 2×21, 4×1|3→24|7|
|study/reference/README.md|2|0|1×10, 2×1|3→114|2|
|study/reference/crypto-and-hashing.md|5|0|1×874, 2×442, 3×77, 4×15, 5×3|43→142|13|
|study/reference/firewall-tables.md|4|0|1×319, 2×176, 3×14, 4×2|129→85|6|
|study/reference/log-indicators.md|8|1|1×1625, 2×577, 3×72, 4×19, 5×4, 8×1|356→92|8|
|study/reference/permissions.md|5|0|1×327, 2×152, 3×25, 4×2, 5×1|145→182|7|

### Topic drill sources (133)

|File|Max|≥6|Lengths|Witness → p.|Raw|
|---|---|---|---|---|---|
|study/drills/unit-1/topic-1.1/answers.md|3|0|1×130, 2×59, 3×8|1→25|3|
|study/drills/unit-1/topic-1.1/items/q01.yaml|3|0|1×54, 2×14, 3×1|44→103|3|
|study/drills/unit-1/topic-1.1/items/q02.yaml|3|0|1×31, 2×13, 3×1|70→177|3|
|study/drills/unit-1/topic-1.1/items/q03.yaml|3|0|1×49, 2×23, 3×4|57→101|3|
|study/drills/unit-1/topic-1.1/worksheet.md|3|0|1×4, 2×2, 3×1|1→25|3|
|study/drills/unit-1/topic-1.2/answers.md|3|0|1×128, 2×52, 3×8|1→25|3|
|study/drills/unit-1/topic-1.2/items/q01.yaml|3|0|1×51, 2×14, 3×1|60→108|3|
|study/drills/unit-1/topic-1.2/items/q02.yaml|3|0|1×44, 2×9, 3×2|56→12|3|
|study/drills/unit-1/topic-1.2/items/q03.yaml|3|0|1×34, 2×23, 3×4|54→92|3|
|study/drills/unit-1/topic-1.2/worksheet.md|3|0|1×4, 2×2, 3×1|1→25|3|
|study/drills/unit-1/topic-1.3/answers.md|3|0|1×111, 2×49, 3×4|1→26|3|
|study/drills/unit-1/topic-1.3/items/q01.yaml|3|0|1×29, 2×9, 3×1|39→148|3|
|study/drills/unit-1/topic-1.3/items/q02.yaml|3|0|1×44, 2×22, 3×1|57→45|3|
|study/drills/unit-1/topic-1.3/items/q03.yaml|3|0|1×38, 2×11, 3×1|46→147|3|
|study/drills/unit-1/topic-1.3/worksheet.md|3|0|1×4, 2×2, 3×1|1→26|3|
|study/drills/unit-1/topic-1.4/answers.md|3|0|1×127, 2×63, 3×5|1→26|3|
|study/drills/unit-1/topic-1.4/items/q01.yaml|3|0|1×43, 2×14, 3×2|43→148|3|
|study/drills/unit-1/topic-1.4/items/q02.yaml|3|0|1×47, 2×18, 3×1|59→16|3|
|study/drills/unit-1/topic-1.4/items/q03.yaml|3|0|1×38, 2×21, 3×1|54→111|3|
|study/drills/unit-1/topic-1.4/worksheet.md|3|0|1×4, 2×2, 3×1|1→26|3|
|study/drills/unit-1/topic-1.5/answers.md|3|0|1×109, 2×62, 3×4|1→26|3|
|study/drills/unit-1/topic-1.5/items/q01.yaml|2|0|1×21, 2×17|36→185|2|
|study/drills/unit-1/topic-1.5/items/q02.yaml|2|0|1×46, 2×11|53→61|2|
|study/drills/unit-1/topic-1.5/items/q03.yaml|3|0|1×41, 2×31, 3×2|70→90|3|
|study/drills/unit-1/topic-1.5/worksheet.md|3|0|1×4, 2×2, 3×1|1→26|3|
|study/drills/unit-2/topic-2.1/answers.md|4|0|1×165, 2×75, 3×4, 4×2|37→163|4|
|study/drills/unit-2/topic-2.1/items/q01.yaml|3|0|1×44, 2×10, 3×1|46→57|3|
|study/drills/unit-2/topic-2.1/items/q02.yaml|3|0|1×31, 2×12, 3×1|44→177|3|
|study/drills/unit-2/topic-2.1/items/q03.yaml|4|0|1×48, 2×23, 4×1|47→163|4|
|study/drills/unit-2/topic-2.1/items/q04.yaml|4|0|1×47, 2×15, 3×1, 4×1|58→86|4|
|study/drills/unit-2/topic-2.1/worksheet.md|3|0|1×4, 2×2, 3×1|1→54|3|
|study/drills/unit-2/topic-2.2/answers.md|3|0|1×121, 2×45, 3×6|1→54|3|
|study/drills/unit-2/topic-2.2/items/q01.yaml|3|0|1×25, 2×4, 3×1|39→63|3|
|study/drills/unit-2/topic-2.2/items/q02.yaml|2|0|1×46, 2×14|45→10|2|
|study/drills/unit-2/topic-2.2/items/q03.yaml|3|0|1×52, 2×19, 3×4|45→60|3|
|study/drills/unit-2/topic-2.2/worksheet.md|3|0|1×4, 2×2, 3×1|1→54|3|
|study/drills/unit-2/topic-2.3/answers.md|3|0|1×142, 2×59, 3×5|1→66|3|
|study/drills/unit-2/topic-2.3/items/q01.yaml|3|0|1×37, 2×22, 3×1|52→67|3|
|study/drills/unit-2/topic-2.3/items/q02.yaml|3|0|1×58, 2×15, 3×1|54→190|3|
|study/drills/unit-2/topic-2.3/items/q03.yaml|3|0|1×50, 2×15, 3×1|78→86|3|
|study/drills/unit-2/topic-2.3/worksheet.md|3|0|1×4, 2×2, 3×1|1→66|3|
|study/drills/unit-2/topic-2.4/answers.md|4|0|1×118, 2×52, 3×6, 4×1|5→16|4|
|study/drills/unit-2/topic-2.4/items/q01.yaml|4|0|1×32, 2×13, 3×1, 4×1|51→16|4|
|study/drills/unit-2/topic-2.4/items/q02.yaml|2|0|1×51, 2×10|57→3|2|
|study/drills/unit-2/topic-2.4/items/q03.yaml|3|0|1×36, 2×22, 3×4|65→148|3|
|study/drills/unit-2/topic-2.4/worksheet.md|3|0|1×4, 2×2, 3×1|1→68|3|
|study/drills/unit-3/topic-3.1/answers.md|3|0|1×112, 2×54, 3×7|1→75|3|
|study/drills/unit-3/topic-3.1/items/q01.yaml|3|0|1×25, 2×13, 3×2|35→148|3|
|study/drills/unit-3/topic-3.1/items/q02.yaml|3|0|1×40, 2×9, 3×3|53→124|3|
|study/drills/unit-3/topic-3.1/items/q03.yaml|3|0|1×49, 2×23, 3×1|57→68|3|
|study/drills/unit-3/topic-3.1/worksheet.md|3|0|1×4, 2×2, 3×1|1→75|3|
|study/drills/unit-3/topic-3.2/answers.md|3|0|1×113, 2×58, 3×6|1→80|3|
|study/drills/unit-3/topic-3.2/items/q01.yaml|3|0|1×30, 2×17, 3×3|49→10|3|
|study/drills/unit-3/topic-3.2/items/q02.yaml|2|0|1×45, 2×15|51→43|2|
|study/drills/unit-3/topic-3.2/items/q03.yaml|3|0|1×39, 2×20, 3×2|56→135|3|
|study/drills/unit-3/topic-3.2/worksheet.md|3|0|1×4, 2×2, 3×1|1→80|3|
|study/drills/unit-3/topic-3.3/answers.md|4|0|1×126, 2×67, 3×2, 4×1|5→82|4|
|study/drills/unit-3/topic-3.3/items/q01.yaml|4|0|1×39, 2×14, 3×1, 4×1|51→82|4|
|study/drills/unit-3/topic-3.3/items/q02.yaml|2|0|1×38, 2×27|40→135|2|
|study/drills/unit-3/topic-3.3/items/q03.yaml|2|0|1×49, 2×18|60→3|2|
|study/drills/unit-3/topic-3.3/worksheet.md|3|0|1×4, 2×2, 3×1|1→82|3|
|study/drills/unit-3/topic-3.4/answers.md|4|0|1×132, 2×83, 3×10, 4×2|33→132|4|
|study/drills/unit-3/topic-3.4/items/q01.yaml|3|0|1×34, 2×13, 3×3|36→107|3|
|study/drills/unit-3/topic-3.4/items/q02.yaml|3|0|1×21, 2×31, 3×3|76→158|3|
|study/drills/unit-3/topic-3.4/items/q03.yaml|4|0|1×28, 2×11, 4×2|47→132|4|
|study/drills/unit-3/topic-3.4/items/q04.yaml|3|0|1×50, 2×20, 3×2|55→104|3|
|study/drills/unit-3/topic-3.4/worksheet.md|3|0|1×4, 2×2, 3×1|1→85|3|
|study/drills/unit-3/topic-3.5/answers.md|4|0|1×204, 2×75, 3×10, 4×2|43→17|6|
|study/drills/unit-3/topic-3.5/items/q01.yaml|2|0|1×44, 2×20|51→89|6|
|study/drills/unit-3/topic-3.5/items/q02.yaml|3|0|1×51, 2×16, 3×1|81→139|3|
|study/drills/unit-3/topic-3.5/items/q03.yaml|3|0|1×43, 2×16, 3×6|56→189|3|
|study/drills/unit-3/topic-3.5/items/q04.yaml|4|0|1×64, 2×19, 3×2, 4×2|54→91|4|
|study/drills/unit-3/topic-3.5/worksheet.md|3|0|1×4, 2×2, 3×1|1→89|3|
|study/drills/unit-4/topic-4.1/answers.md|3|0|1×156, 2×70, 3×9|1→101|3|
|study/drills/unit-4/topic-4.1/items/q01.yaml|3|0|1×23, 2×15, 3×2|36→128|3|
|study/drills/unit-4/topic-4.1/items/q02.yaml|3|0|1×28, 2×15, 3×3|39→102|3|
|study/drills/unit-4/topic-4.1/items/q03.yaml|3|0|1×53, 2×15, 3×1|46→180|3|
|study/drills/unit-4/topic-4.1/items/q04.yaml|3|0|1×54, 2×18, 3×1|55→29|3|
|study/drills/unit-4/topic-4.1/worksheet.md|3|0|1×4, 2×2, 3×1|1→101|3|
|study/drills/unit-4/topic-4.2/answers.md|3|0|1×157, 2×96, 3×12|1→106|3|
|study/drills/unit-4/topic-4.2/items/q01.yaml|3|0|1×35, 2×19, 3×5|38→106|3|
|study/drills/unit-4/topic-4.2/items/q02.yaml|3|0|1×48, 2×22, 3×1|49→110|3|
|study/drills/unit-4/topic-4.2/items/q03.yaml|3|0|1×39, 2×30, 3×2|54→162|3|
|study/drills/unit-4/topic-4.2/items/q04.yaml|3|0|1×36, 2×17, 3×3|48→110|3|
|study/drills/unit-4/topic-4.2/worksheet.md|3|0|1×4, 2×2, 3×1|1→106|3|
|study/drills/unit-4/topic-4.3/answers.md|5|0|1×137, 2×77, 3×16, 5×1|45→86|5|
|study/drills/unit-4/topic-4.3/items/q01.yaml|3|0|1×27, 2×14, 3×3|40→64|3|
|study/drills/unit-4/topic-4.3/items/q02.yaml|3|0|1×34, 2×14, 3×7|45→150|3|
|study/drills/unit-4/topic-4.3/items/q03.yaml|3|0|1×45, 2×21, 3×1|59→29|3|
|study/drills/unit-4/topic-4.3/items/q04.yaml|5|0|1×31, 2×21, 3×4, 5×1|53→86|5|
|study/drills/unit-4/topic-4.3/worksheet.md|3|0|1×4, 2×2, 3×1|1→114|3|
|study/drills/unit-4/topic-4.4/answers.md|3|0|1×200, 2×71, 3×7|1→117|3|
|study/drills/unit-4/topic-4.4/items/q01.yaml|3|0|1×34, 2×22, 3×3|39→73|3|
|study/drills/unit-4/topic-4.4/items/q02.yaml|2|0|1×54, 2×14|51→3|2|
|study/drills/unit-4/topic-4.4/items/q03.yaml|3|0|1×55, 2×18, 3×1|54→60|3|
|study/drills/unit-4/topic-4.4/items/q04.yaml|3|0|1×57, 2×11, 3×2|65→142|3|
|study/drills/unit-4/topic-4.4/worksheet.md|3|0|1×4, 2×2, 3×1|1→117|3|
|study/drills/unit-5/topic-5.1/answers.md|4|0|1×149, 2×77, 3×15, 4×1|27→125|4|
|study/drills/unit-5/topic-5.1/items/q01.yaml|3|0|1×44, 2×11, 3×3|38→128|3|
|study/drills/unit-5/topic-5.1/items/q02.yaml|4|0|1×30, 2×21, 3×4, 4×1|47→125|4|
|study/drills/unit-5/topic-5.1/items/q03.yaml|3|0|1×30, 2×16, 3×3|46→52|3|
|study/drills/unit-5/topic-5.1/items/q04.yaml|3|0|1×46, 2×19, 3×4|42→128|3|
|study/drills/unit-5/topic-5.1/worksheet.md|3|0|1×4, 2×2, 3×1|1→126|3|
|study/drills/unit-5/topic-5.2/answers.md|3|0|1×152, 2×63, 3×11|1→131|5|
|study/drills/unit-5/topic-5.2/items/q01.yaml|3|0|1×26, 2×9, 3×3|37→133|5|
|study/drills/unit-5/topic-5.2/items/q02.yaml|3|0|1×43, 2×13, 3×1|51→164|3|
|study/drills/unit-5/topic-5.2/items/q03.yaml|3|0|1×37, 2×14, 3×2|43→183|3|
|study/drills/unit-5/topic-5.2/items/q04.yaml|3|0|1×47, 2×19, 3×3|55→135|4|
|study/drills/unit-5/topic-5.2/worksheet.md|3|0|1×4, 2×2, 3×1|1→131|3|
|study/drills/unit-5/topic-5.3/answers.md|4|0|1×139, 2×79, 3×13, 4×1|45→140|4|
|study/drills/unit-5/topic-5.3/items/q01.yaml|3|0|1×17, 2×21, 3×3|40→144|3|
|study/drills/unit-5/topic-5.3/items/q02.yaml|3|0|1×35, 2×20, 3×1|53→93|3|
|study/drills/unit-5/topic-5.3/items/q03.yaml|3|0|1×38, 2×15, 3×5|37→140|3|
|study/drills/unit-5/topic-5.3/items/q04.yaml|4|0|1×48, 2×16, 3×3, 4×1|58→140|4|
|study/drills/unit-5/topic-5.3/worksheet.md|3|0|1×4, 2×2, 3×1|1→139|3|
|study/drills/unit-5/topic-5.4/answers.md|5|0|1×164, 2×68, 3×13, 4×1, 5×1|35→144|5|
|study/drills/unit-5/topic-5.4/items/q01.yaml|3|0|1×32, 2×7, 3×4|44→142|3|
|study/drills/unit-5/topic-5.4/items/q02.yaml|3|0|1×35, 2×16, 3×4|41→148|3|
|study/drills/unit-5/topic-5.4/items/q03.yaml|5|0|1×50, 2×25, 4×1, 5×1|46→144|5|
|study/drills/unit-5/topic-5.4/items/q04.yaml|3|0|1×46, 2×14, 3×4|41→53|3|
|study/drills/unit-5/topic-5.4/worksheet.md|3|0|1×4, 2×2, 3×1|1→142|3|
|study/drills/unit-5/topic-5.5/answers.md|4|0|1×175, 2×66, 3×4, 4×1|13→188|4|
|study/drills/unit-5/topic-5.5/items/q01.yaml|4|0|1×42, 2×19, 4×1|37→188|4|
|study/drills/unit-5/topic-5.5/items/q02.yaml|3|0|1×33, 2×16, 3×2|45→111|3|
|study/drills/unit-5/topic-5.5/items/q03.yaml|2|0|1×48, 2×13|48→133|2|
|study/drills/unit-5/topic-5.5/items/q04.yaml|2|0|1×49, 2×13|52→36|2|
|study/drills/unit-5/topic-5.5/worksheet.md|3|0|1×4, 2×2, 3×1|1→146|3|
|study/drills/unit-5/topic-5.6/answers.md|3|0|1×198, 2×70, 3×6|1→148|3|
|study/drills/unit-5/topic-5.6/items/q01.yaml|3|0|1×56, 2×12, 3×2|38→12|3|
|study/drills/unit-5/topic-5.6/items/q02.yaml|3|0|1×48, 2×16, 3×1|59→104|3|
|study/drills/unit-5/topic-5.6/items/q03.yaml|3|0|1×48, 2×13, 3×2|52→111|3|
|study/drills/unit-5/topic-5.6/items/q04.yaml|2|0|1×54, 2×14|56→3|2|
|study/drills/unit-5/topic-5.6/worksheet.md|3|0|1×4, 2×2, 3×1|1→148|3|

### Generated drill sources (200)

|File|Max|≥6|Lengths|Witness → p.|Raw|
|---|---|---|---|---|---|
|study/drills/generated/chmod/seed-01-12-answers.md|2|0|1×11, 2×7|11→172|2|
|study/drills/generated/chmod/seed-01-12.md|4|0|1×31, 2×11, 3×1, 4×1|7→136|4|
|study/drills/generated/chmod/seed-02-12-answers.md|2|0|1×14, 2×13|9→171|2|
|study/drills/generated/chmod/seed-02-12.md|4|0|1×31, 2×11, 3×1, 4×1|7→136|4|
|study/drills/generated/chmod/seed-03-12-answers.md|3|0|1×10, 2×15, 3×1|17→171|3|
|study/drills/generated/chmod/seed-03-12.md|4|0|1×31, 2×11, 3×1, 4×1|7→136|4|
|study/drills/generated/chmod/seed-04-12-answers.md|3|0|1×12, 2×12, 3×1|9→171|3|
|study/drills/generated/chmod/seed-04-12.md|4|0|1×31, 2×11, 3×1, 4×1|7→136|4|
|study/drills/generated/chmod/seed-05-12-answers.md|2|0|1×12, 2×13|5→171|2|
|study/drills/generated/chmod/seed-05-12.md|4|0|1×31, 2×11, 3×1, 4×1|7→136|4|
|study/drills/generated/chmod/seed-06-12-answers.md|3|0|1×8, 2×11, 3×1|27→171|3|
|study/drills/generated/chmod/seed-06-12.md|4|0|1×31, 2×11, 3×1, 4×1|7→136|4|
|study/drills/generated/chmod/seed-07-12-answers.md|3|0|1×8, 2×11, 3×1|9→171|3|
|study/drills/generated/chmod/seed-07-12.md|4|0|1×31, 2×11, 3×1, 4×1|7→136|4|
|study/drills/generated/chmod/seed-08-12-answers.md|2|0|1×8, 2×20|5→172|2|
|study/drills/generated/chmod/seed-08-12.md|4|0|1×31, 2×11, 3×1, 4×1|7→136|4|
|study/drills/generated/chmod/seed-09-12-answers.md|2|0|1×10, 2×7|5→172|2|
|study/drills/generated/chmod/seed-09-12.md|4|0|1×31, 2×11, 3×1, 4×1|7→136|4|
|study/drills/generated/chmod/seed-10-12-answers.md|2|0|1×11, 2×16|5→182|2|
|study/drills/generated/chmod/seed-10-12.md|4|0|1×31, 2×11, 3×1, 4×1|7→136|4|
|study/drills/generated/file-access/seed-01-12-answers.md|2|0|1×17, 2×6|5→182|2|
|study/drills/generated/file-access/seed-01-12.md|3|0|1×34, 2×11, 3×2|5→154|3|
|study/drills/generated/file-access/seed-02-12-answers.md|2|0|1×17, 2×10|7→157|2|
|study/drills/generated/file-access/seed-02-12.md|3|0|1×34, 2×11, 3×2|5→154|3|
|study/drills/generated/file-access/seed-03-12-answers.md|2|0|1×19, 2×5|7→172|2|
|study/drills/generated/file-access/seed-03-12.md|3|0|1×34, 2×11, 3×2|5→154|3|
|study/drills/generated/file-access/seed-04-12-answers.md|2|0|1×20, 2×11|5→182|2|
|study/drills/generated/file-access/seed-04-12.md|3|0|1×34, 2×11, 3×2|5→154|3|
|study/drills/generated/file-access/seed-06-12-answers.md|2|0|1×19, 2×5|9→135|2|
|study/drills/generated/file-access/seed-06-12.md|3|0|1×34, 2×11, 3×2|5→154|3|
|study/drills/generated/file-access/seed-10-12-answers.md|2|0|1×25, 2×10|11→182|2|
|study/drills/generated/file-access/seed-10-12.md|3|0|1×34, 2×11, 3×2|5→154|3|
|study/drills/generated/file-access/seed-13-12-answers.md|2|0|1×20, 2×7|7→182|2|
|study/drills/generated/file-access/seed-13-12.md|3|0|1×34, 2×11, 3×2|5→154|3|
|study/drills/generated/file-access/seed-14-12-answers.md|2|0|1×18, 2×9|5→182|2|
|study/drills/generated/file-access/seed-14-12.md|3|0|1×34, 2×11, 3×2|5→154|3|
|study/drills/generated/file-access/seed-26-12-answers.md|2|0|1×12, 2×6|5→171|2|
|study/drills/generated/file-access/seed-26-12.md|3|0|1×34, 2×11, 3×2|5→154|3|
|study/drills/generated/file-access/seed-53-12-answers.md|2|0|1×11, 2×6|9→172|2|
|study/drills/generated/file-access/seed-53-12.md|3|0|1×34, 2×11, 3×2|5→154|3|
|study/drills/generated/key-exchange/seed-01-12-answers.md|2|0|1×77, 2×24|1→142|2|
|study/drills/generated/key-exchange/seed-01-12.md|3|0|1×12, 2×19, 3×1|5→140|3|
|study/drills/generated/key-exchange/seed-02-12-answers.md|2|0|1×69, 2×32|1→142|2|
|study/drills/generated/key-exchange/seed-02-12.md|3|0|1×12, 2×19, 3×1|5→140|3|
|study/drills/generated/key-exchange/seed-04-12-answers.md|2|0|1×75, 2×25|1→142|2|
|study/drills/generated/key-exchange/seed-04-12.md|3|0|1×12, 2×19, 3×1|5→140|3|
|study/drills/generated/key-exchange/seed-05-12-answers.md|2|0|1×76, 2×26|1→142|2|
|study/drills/generated/key-exchange/seed-05-12.md|3|0|1×12, 2×19, 3×1|5→140|3|
|study/drills/generated/key-exchange/seed-11-12-answers.md|2|0|1×73, 2×28|1→142|2|
|study/drills/generated/key-exchange/seed-11-12.md|3|0|1×12, 2×19, 3×1|5→140|3|
|study/drills/generated/key-exchange/seed-15-12-answers.md|2|0|1×75, 2×25|1→142|2|
|study/drills/generated/key-exchange/seed-15-12.md|3|0|1×12, 2×19, 3×1|5→140|3|
|study/drills/generated/key-exchange/seed-25-12-answers.md|3|0|1×84, 2×15, 3×1|23→172|3|
|study/drills/generated/key-exchange/seed-25-12.md|3|0|1×12, 2×19, 3×1|5→140|3|
|study/drills/generated/key-exchange/seed-32-12-answers.md|2|0|1×77, 2×24|1→142|2|
|study/drills/generated/key-exchange/seed-32-12.md|3|0|1×12, 2×19, 3×1|5→140|3|
|study/drills/generated/key-exchange/seed-55-12-answers.md|3|0|1×83, 2×16, 3×1|23→172|3|
|study/drills/generated/key-exchange/seed-55-12.md|3|0|1×12, 2×19, 3×1|5→140|3|
|study/drills/generated/key-exchange/seed-69-12-answers.md|2|0|1×77, 2×23|1→142|2|
|study/drills/generated/key-exchange/seed-69-12.md|3|0|1×12, 2×19, 3×1|5→140|3|
|study/drills/generated/keyspace/seed-01-12-answers.md|2|0|1×14, 2×6|5→10|2|
|study/drills/generated/keyspace/seed-01-12.md|3|0|1×27, 2×14, 3×1|5→110|3|
|study/drills/generated/keyspace/seed-02-12-answers.md|2|0|1×26, 2×6|7→74|3|
|study/drills/generated/keyspace/seed-02-12.md|3|0|1×27, 2×14, 3×1|5→110|3|
|study/drills/generated/keyspace/seed-03-12-answers.md|2|0|1×20, 2×8|5→74|2|
|study/drills/generated/keyspace/seed-03-12.md|3|0|1×27, 2×14, 3×1|5→110|3|
|study/drills/generated/keyspace/seed-04-12-answers.md|2|0|1×26, 2×6|9→74|2|
|study/drills/generated/keyspace/seed-04-12.md|3|0|1×27, 2×14, 3×1|5→110|3|
|study/drills/generated/keyspace/seed-05-12-answers.md|3|0|1×19, 2×5, 3×1|9→109|3|
|study/drills/generated/keyspace/seed-05-12.md|3|0|1×27, 2×14, 3×1|5→110|3|
|study/drills/generated/keyspace/seed-06-12-answers.md|2|0|1×19, 2×5|7→10|2|
|study/drills/generated/keyspace/seed-06-12.md|3|0|1×27, 2×14, 3×1|5→110|3|
|study/drills/generated/keyspace/seed-07-12-answers.md|2|0|1×21, 2×7|5→91|3|
|study/drills/generated/keyspace/seed-07-12.md|3|0|1×27, 2×14, 3×1|5→110|3|
|study/drills/generated/keyspace/seed-08-12-answers.md|2|0|1×25, 2×7|7→74|3|
|study/drills/generated/keyspace/seed-08-12.md|3|0|1×27, 2×14, 3×1|5→110|3|
|study/drills/generated/keyspace/seed-09-12-answers.md|2|0|1×17, 2×7|7→10|2|
|study/drills/generated/keyspace/seed-09-12.md|3|0|1×27, 2×14, 3×1|5→110|3|
|study/drills/generated/keyspace/seed-17-12-answers.md|2|0|1×12, 2×12|5→10|2|
|study/drills/generated/keyspace/seed-17-12.md|3|0|1×27, 2×14, 3×1|5→110|3|
|study/drills/generated/login-window/seed-01-12-answers.md|2|0|1×41, 2×9|1→189|2|
|study/drills/generated/login-window/seed-01-12.md|2|0|1×53, 2×20|1→189|2|
|study/drills/generated/login-window/seed-02-12-answers.md|2|0|1×50, 2×6|1→189|2|
|study/drills/generated/login-window/seed-02-12.md|2|0|1×53, 2×20|1→189|2|
|study/drills/generated/login-window/seed-03-12-answers.md|2|0|1×50, 2×7|1→189|2|
|study/drills/generated/login-window/seed-03-12.md|2|0|1×53, 2×20|1→189|2|
|study/drills/generated/login-window/seed-04-12-answers.md|2|0|1×45, 2×10|1→189|2|
|study/drills/generated/login-window/seed-04-12.md|2|0|1×53, 2×20|1→189|2|
|study/drills/generated/login-window/seed-05-12-answers.md|2|0|1×50, 2×9|1→189|2|
|study/drills/generated/login-window/seed-05-12.md|2|0|1×53, 2×20|1→189|2|
|study/drills/generated/login-window/seed-06-12-answers.md|2|0|1×43, 2×6|1→189|2|
|study/drills/generated/login-window/seed-06-12.md|2|0|1×53, 2×20|1→189|2|
|study/drills/generated/login-window/seed-07-12-answers.md|2|0|1×40, 2×10|1→189|2|
|study/drills/generated/login-window/seed-07-12.md|2|0|1×53, 2×20|1→189|2|
|study/drills/generated/login-window/seed-08-12-answers.md|2|0|1×47, 2×8|1→189|2|
|study/drills/generated/login-window/seed-08-12.md|2|0|1×53, 2×20|1→189|2|
|study/drills/generated/login-window/seed-09-12-answers.md|2|0|1×49, 2×7|1→189|2|
|study/drills/generated/login-window/seed-09-12.md|2|0|1×53, 2×20|1→189|2|
|study/drills/generated/login-window/seed-10-12-answers.md|2|0|1×36, 2×9|1→189|2|
|study/drills/generated/login-window/seed-10-12.md|2|0|1×53, 2×20|1→189|2|
|study/drills/generated/numeric-to-string/seed-01-12-answers.md|2|0|1×7, 2×1|25→171|5|
|study/drills/generated/numeric-to-string/seed-01-12.md|3|0|1×10, 2×3, 3×2|5→172|3|
|study/drills/generated/numeric-to-string/seed-04-12-answers.md|1|0|1×8|1→2|4|
|study/drills/generated/numeric-to-string/seed-04-12.md|3|0|1×10, 2×3, 3×2|5→172|3|
|study/drills/generated/numeric-to-string/seed-06-12-answers.md|1|0|1×7|1→2|4|
|study/drills/generated/numeric-to-string/seed-06-12.md|3|0|1×10, 2×3, 3×2|5→172|3|
|study/drills/generated/numeric-to-string/seed-07-12-answers.md|2|0|1×7, 2×1|7→171|5|
|study/drills/generated/numeric-to-string/seed-07-12.md|3|0|1×10, 2×3, 3×2|5→172|3|
|study/drills/generated/numeric-to-string/seed-10-12-answers.md|1|0|1×7|1→2|4|
|study/drills/generated/numeric-to-string/seed-10-12.md|3|0|1×10, 2×3, 3×2|5→172|3|
|study/drills/generated/numeric-to-string/seed-11-12-answers.md|3|0|1×8, 2×1, 3×1|13→171|4|
|study/drills/generated/numeric-to-string/seed-11-12.md|3|0|1×10, 2×3, 3×2|5→172|3|
|study/drills/generated/numeric-to-string/seed-158-12-answers.md|2|0|1×7, 2×2|11→171|4|
|study/drills/generated/numeric-to-string/seed-158-12.md|3|0|1×10, 2×3, 3×2|5→172|3|
|study/drills/generated/numeric-to-string/seed-18-12-answers.md|2|0|1×5, 2×7|7→171|5|
|study/drills/generated/numeric-to-string/seed-18-12.md|3|0|1×10, 2×3, 3×2|5→172|3|
|study/drills/generated/numeric-to-string/seed-45-12-answers.md|2|0|1×6, 2×2|5→171|4|
|study/drills/generated/numeric-to-string/seed-45-12.md|3|0|1×10, 2×3, 3×2|5→172|3|
|study/drills/generated/numeric-to-string/seed-88-12-answers.md|2|0|1×6, 2×3|9→171|4|
|study/drills/generated/numeric-to-string/seed-88-12.md|3|0|1×10, 2×3, 3×2|5→172|3|
|study/drills/generated/packet-trace/seed-01-12-answers.md|3|0|1×39, 2×9, 3×4|7→87|3|
|study/drills/generated/packet-trace/seed-01-12.md|2|0|1×14, 2×12|5→134|2|
|study/drills/generated/packet-trace/seed-02-12-answers.md|3|0|1×39, 2×9, 3×2|23→87|3|
|study/drills/generated/packet-trace/seed-02-12.md|2|0|1×14, 2×12|5→134|2|
|study/drills/generated/packet-trace/seed-03-12-answers.md|3|0|1×39, 2×9, 3×2|7→87|3|
|study/drills/generated/packet-trace/seed-03-12.md|2|0|1×14, 2×12|5→134|2|
|study/drills/generated/packet-trace/seed-04-12-answers.md|3|0|1×39, 2×9, 3×3|5→87|3|
|study/drills/generated/packet-trace/seed-04-12.md|2|0|1×14, 2×12|5→134|2|
|study/drills/generated/packet-trace/seed-05-12-answers.md|2|0|1×39, 2×5|9→133|2|
|study/drills/generated/packet-trace/seed-05-12.md|2|0|1×14, 2×12|5→134|2|
|study/drills/generated/packet-trace/seed-06-12-answers.md|3|0|1×39, 2×7, 3×2|7→87|3|
|study/drills/generated/packet-trace/seed-06-12.md|2|0|1×14, 2×12|5→134|2|
|study/drills/generated/packet-trace/seed-07-12-answers.md|2|0|1×39, 2×11|7→158|2|
|study/drills/generated/packet-trace/seed-07-12.md|2|0|1×14, 2×12|5→134|2|
|study/drills/generated/packet-trace/seed-08-12-answers.md|2|0|1×39, 2×13|5→158|2|
|study/drills/generated/packet-trace/seed-08-12.md|2|0|1×14, 2×12|5→134|2|
|study/drills/generated/packet-trace/seed-09-12-answers.md|3|0|1×39, 2×9, 3×4|5→87|3|
|study/drills/generated/packet-trace/seed-09-12.md|2|0|1×14, 2×12|5→134|2|
|study/drills/generated/packet-trace/seed-10-12-answers.md|3|0|1×39, 2×5, 3×2|11→87|3|
|study/drills/generated/packet-trace/seed-10-12.md|2|0|1×14, 2×12|5→134|2|
|study/drills/generated/request-class/seed-01-12-answers.md|3|0|1×35, 2×22, 3×3|9→128|3|
|study/drills/generated/request-class/seed-01-12.md|3|0|1×39, 2×6, 3×2|5→128|3|
|study/drills/generated/request-class/seed-02-12-answers.md|3|0|1×40, 2×21, 3×1|5→128|3|
|study/drills/generated/request-class/seed-02-12.md|3|0|1×39, 2×6, 3×2|5→128|3|
|study/drills/generated/request-class/seed-03-12-answers.md|3|0|1×26, 2×20, 3×4|5→128|3|
|study/drills/generated/request-class/seed-03-12.md|3|0|1×39, 2×6, 3×2|5→128|3|
|study/drills/generated/request-class/seed-04-12-answers.md|3|0|1×30, 2×20, 3×5|5→150|3|
|study/drills/generated/request-class/seed-04-12.md|3|0|1×39, 2×6, 3×2|5→128|3|
|study/drills/generated/request-class/seed-05-12-answers.md|3|0|1×33, 2×21, 3×3|9→128|3|
|study/drills/generated/request-class/seed-05-12.md|3|0|1×39, 2×6, 3×2|5→128|3|
|study/drills/generated/request-class/seed-06-12-answers.md|3|0|1×30, 2×18, 3×2|5→150|3|
|study/drills/generated/request-class/seed-06-12.md|3|0|1×39, 2×6, 3×2|5→128|3|
|study/drills/generated/request-class/seed-07-12-answers.md|3|0|1×32, 2×20, 3×2|5→128|3|
|study/drills/generated/request-class/seed-07-12.md|3|0|1×39, 2×6, 3×2|5→128|3|
|study/drills/generated/request-class/seed-08-12-answers.md|3|0|1×24, 2×15, 3×1|5→150|3|
|study/drills/generated/request-class/seed-08-12.md|3|0|1×39, 2×6, 3×2|5→128|3|
|study/drills/generated/request-class/seed-09-12-answers.md|3|0|1×32, 2×20, 3×3|11→151|3|
|study/drills/generated/request-class/seed-09-12.md|3|0|1×39, 2×6, 3×2|5→128|3|
|study/drills/generated/request-class/seed-12-12-answers.md|3|0|1×32, 2×22, 3×6|5→128|3|
|study/drills/generated/request-class/seed-12-12.md|3|0|1×39, 2×6, 3×2|5→128|3|
|study/drills/generated/rule-swap/seed-01-12-answers.md|3|0|1×35, 2×57, 3×4|11→87|3|
|study/drills/generated/rule-swap/seed-01-12.md|3|0|1×28, 2×14, 3×2|5→60|3|
|study/drills/generated/rule-swap/seed-02-12-answers.md|3|0|1×39, 2×46, 3×1|15→87|3|
|study/drills/generated/rule-swap/seed-02-12.md|3|0|1×28, 2×14, 3×2|5→60|3|
|study/drills/generated/rule-swap/seed-03-12-answers.md|3|0|1×36, 2×52, 3×4|13→87|3|
|study/drills/generated/rule-swap/seed-03-12.md|3|0|1×28, 2×14, 3×2|5→60|3|
|study/drills/generated/rule-swap/seed-04-12-answers.md|3|0|1×36, 2×57, 3×2|9→87|3|
|study/drills/generated/rule-swap/seed-04-12.md|3|0|1×28, 2×14, 3×2|5→60|3|
|study/drills/generated/rule-swap/seed-05-12-answers.md|3|0|1×34, 2×57, 3×5|5→154|3|
|study/drills/generated/rule-swap/seed-05-12.md|3|0|1×28, 2×14, 3×2|5→60|3|
|study/drills/generated/rule-swap/seed-06-12-answers.md|3|0|1×34, 2×56, 3×5|11→87|3|
|study/drills/generated/rule-swap/seed-06-12.md|3|0|1×28, 2×14, 3×2|5→60|3|
|study/drills/generated/rule-swap/seed-07-12-answers.md|3|0|1×39, 2×47, 3×1|17→87|3|
|study/drills/generated/rule-swap/seed-07-12.md|3|0|1×28, 2×14, 3×2|5→60|3|
|study/drills/generated/rule-swap/seed-08-12-answers.md|3|0|1×35, 2×64, 3×1|11→87|3|
|study/drills/generated/rule-swap/seed-08-12.md|3|0|1×28, 2×14, 3×2|5→60|3|
|study/drills/generated/rule-swap/seed-09-12-answers.md|3|0|1×36, 2×57, 3×2|15→87|3|
|study/drills/generated/rule-swap/seed-09-12.md|3|0|1×28, 2×14, 3×2|5→60|3|
|study/drills/generated/rule-swap/seed-10-12-answers.md|3|0|1×36, 2×60, 3×2|13→87|3|
|study/drills/generated/rule-swap/seed-10-12.md|3|0|1×28, 2×14, 3×2|5→60|3|
|study/drills/generated/string-to-numeric/seed-01-12-answers.md|1|0|1×4|1→110|5|
|study/drills/generated/string-to-numeric/seed-01-12.md|2|0|1×15, 2×3|5→68|2|
|study/drills/generated/string-to-numeric/seed-03-12-answers.md|1|0|1×4|1→110|4|
|study/drills/generated/string-to-numeric/seed-03-12.md|2|0|1×15, 2×3|5→68|2|
|study/drills/generated/string-to-numeric/seed-04-12-answers.md|1|0|1×4|1→110|4|
|study/drills/generated/string-to-numeric/seed-04-12.md|2|0|1×15, 2×3|5→68|2|
|study/drills/generated/string-to-numeric/seed-05-12-answers.md|1|0|1×4|1→110|5|
|study/drills/generated/string-to-numeric/seed-05-12.md|2|0|1×15, 2×3|5→68|2|
|study/drills/generated/string-to-numeric/seed-109-12-answers.md|1|0|1×4|1→110|5|
|study/drills/generated/string-to-numeric/seed-109-12.md|2|0|1×15, 2×3|5→68|2|
|study/drills/generated/string-to-numeric/seed-27-12-answers.md|1|0|1×4|1→110|4|
|study/drills/generated/string-to-numeric/seed-27-12.md|2|0|1×15, 2×3|5→68|2|
|study/drills/generated/string-to-numeric/seed-39-12-answers.md|1|0|1×4|1→110|4|
|study/drills/generated/string-to-numeric/seed-39-12.md|2|0|1×15, 2×3|5→68|2|
|study/drills/generated/string-to-numeric/seed-55-12-answers.md|1|0|1×4|1→110|4|
|study/drills/generated/string-to-numeric/seed-55-12.md|2|0|1×15, 2×3|5→68|2|
|study/drills/generated/string-to-numeric/seed-67-12-answers.md|1|0|1×4|1→110|5|
|study/drills/generated/string-to-numeric/seed-67-12.md|2|0|1×15, 2×3|5→68|2|
|study/drills/generated/string-to-numeric/seed-84-12-answers.md|1|0|1×4|1→110|4|
|study/drills/generated/string-to-numeric/seed-84-12.md|2|0|1×15, 2×3|5→68|2|

### Built study PDFs (136)

|File|Max|≥6|Lengths|Witness → p.|Raw|
|---|---|---|---|---|---|
|study/checklist.pdf|5|0|1×380, 2×222, 3×119, 4×9, 5×1|3→41|7|
|study/chmod-seed-01-12.pdf|4|0|1×48, 2×18, 3×1, 4×1|1→136|4|
|study/chmod-seed-02-12.pdf|4|0|1×51, 2×24, 3×1, 4×1|1→136|4|
|study/chmod-seed-03-12.pdf|4|0|1×47, 2×26, 3×2, 4×1|1→136|4|
|study/chmod-seed-04-12.pdf|4|0|1×49, 2×23, 3×2, 4×1|1→136|4|
|study/chmod-seed-05-12.pdf|4|0|1×49, 2×24, 3×1, 4×1|1→136|4|
|study/chmod-seed-06-12.pdf|4|0|1×45, 2×22, 3×2, 4×1|1→136|4|
|study/chmod-seed-07-12.pdf|4|0|1×45, 2×22, 3×2, 4×1|1→136|4|
|study/chmod-seed-08-12.pdf|4|0|1×45, 2×31, 3×1, 4×1|1→136|4|
|study/chmod-seed-09-12.pdf|4|0|1×47, 2×18, 3×1, 4×1|1→136|4|
|study/chmod-seed-10-12.pdf|4|0|1×48, 2×27, 3×1, 4×1|1→136|4|
|study/crypto-and-hashing.pdf|5|0|1×858, 2×447, 3×71, 4×16, 5×4|1→142|13|
|study/file-access-seed-01-12.pdf|3|0|1×63, 2×17, 3×2|1→154|3|
|study/file-access-seed-02-12.pdf|3|0|1×60, 2×21, 3×2|1→154|3|
|study/file-access-seed-03-12.pdf|3|0|1×64, 2×16, 3×2|1→154|3|
|study/file-access-seed-04-12.pdf|3|0|1×65, 2×22, 3×2|1→154|3|
|study/file-access-seed-06-12.pdf|3|0|1×65, 2×16, 3×2|1→154|3|
|study/file-access-seed-10-12.pdf|3|0|1×70, 2×21, 3×2|1→154|3|
|study/file-access-seed-13-12.pdf|3|0|1×65, 2×18, 3×2|1→154|3|
|study/file-access-seed-14-12.pdf|3|0|1×63, 2×20, 3×2|1→154|3|
|study/file-access-seed-26-12.pdf|3|0|1×58, 2×17, 3×2|1→154|3|
|study/file-access-seed-53-12.pdf|3|0|1×56, 2×17, 3×2|1→154|3|
|study/firewall-tables.pdf|4|0|1×330, 2×180, 3×17, 4×3|1→158|6|
|study/glossary.pdf|10|7|1×5968, 2×2362, 3×438, 4×36, 5×9, 6×6, 10×1|8→59|10|
|study/key-exchange-seed-01-12.pdf|3|0|1×95, 2×43, 3×1|1→140|3|
|study/key-exchange-seed-02-12.pdf|3|0|1×87, 2×51, 3×1|1→140|3|
|study/key-exchange-seed-04-12.pdf|3|0|1×93, 2×44, 3×1|1→140|3|
|study/key-exchange-seed-05-12.pdf|3|0|1×94, 2×45, 3×1|1→140|3|
|study/key-exchange-seed-11-12.pdf|3|0|1×91, 2×47, 3×1|1→140|3|
|study/key-exchange-seed-15-12.pdf|3|0|1×93, 2×44, 3×1|1→140|3|
|study/key-exchange-seed-25-12.pdf|3|0|1×102, 2×34, 3×2|1→140|3|
|study/key-exchange-seed-32-12.pdf|3|0|1×95, 2×43, 3×1|1→140|3|
|study/key-exchange-seed-55-12.pdf|3|0|1×101, 2×35, 3×2|1→140|3|
|study/key-exchange-seed-69-12.pdf|3|0|1×95, 2×42, 3×1|1→140|3|
|study/keyspace-seed-01-12.pdf|3|0|1×47, 2×20, 3×1|1→110|3|
|study/keyspace-seed-02-12.pdf|3|0|1×59, 2×20, 3×1|1→110|3|
|study/keyspace-seed-03-12.pdf|3|0|1×53, 2×22, 3×1|1→110|3|
|study/keyspace-seed-04-12.pdf|3|0|1×59, 2×20, 3×1|1→110|3|
|study/keyspace-seed-05-12.pdf|3|0|1×52, 2×19, 3×2|1→110|3|
|study/keyspace-seed-06-12.pdf|3|0|1×52, 2×19, 3×1|1→110|3|
|study/keyspace-seed-07-12.pdf|3|0|1×54, 2×21, 3×1|1→110|3|
|study/keyspace-seed-08-12.pdf|3|0|1×58, 2×21, 3×1|1→110|3|
|study/keyspace-seed-09-12.pdf|3|0|1×50, 2×21, 3×1|1→110|3|
|study/keyspace-seed-17-12.pdf|3|0|1×45, 2×26, 3×1|1→110|3|
|study/log-indicators.pdf|8|1|1×1600, 2×573, 3×73, 4×15, 5×4, 8×1|4→92|8|
|study/login-window-seed-01-12.pdf|2|0|1×103, 2×29|1→189|2|
|study/login-window-seed-02-12.pdf|2|0|1×112, 2×26|1→189|2|
|study/login-window-seed-03-12.pdf|2|0|1×112, 2×27|1→189|2|
|study/login-window-seed-04-12.pdf|2|0|1×107, 2×30|1→189|2|
|study/login-window-seed-05-12.pdf|2|0|1×114, 2×28|1→189|2|
|study/login-window-seed-06-12.pdf|2|0|1×107, 2×25|1→189|2|
|study/login-window-seed-07-12.pdf|2|0|1×102, 2×30|1→189|2|
|study/login-window-seed-08-12.pdf|2|0|1×111, 2×27|1→189|2|
|study/login-window-seed-09-12.pdf|2|0|1×113, 2×26|1→189|2|
|study/login-window-seed-10-12.pdf|2|0|1×98, 2×29|1→189|2|
|study/numeric-to-string-seed-01-12.pdf|3|0|1×32, 2×4, 3×2|1→172|5|
|study/numeric-to-string-seed-04-12.pdf|3|0|1×33, 2×3, 3×2|1→172|4|
|study/numeric-to-string-seed-06-12.pdf|3|0|1×32, 2×3, 3×2|1→172|4|
|study/numeric-to-string-seed-07-12.pdf|3|0|1×32, 2×4, 3×2|1→172|5|
|study/numeric-to-string-seed-10-12.pdf|3|0|1×32, 2×3, 3×2|1→172|5|
|study/numeric-to-string-seed-11-12.pdf|3|0|1×33, 2×4, 3×3|1→172|4|
|study/numeric-to-string-seed-158-12.pdf|3|0|1×32, 2×5, 3×2|1→172|4|
|study/numeric-to-string-seed-18-12.pdf|3|0|1×30, 2×10, 3×2|1→172|5|
|study/numeric-to-string-seed-45-12.pdf|3|0|1×31, 2×5, 3×2|1→172|4|
|study/numeric-to-string-seed-88-12.pdf|3|0|1×31, 2×6, 3×2|1→172|5|
|study/packet-trace-seed-01-12.pdf|3|0|1×62, 2×21, 3×4|4→87|3|
|study/packet-trace-seed-02-12.pdf|3|0|1×62, 2×21, 3×2|4→87|3|
|study/packet-trace-seed-03-12.pdf|3|0|1×62, 2×21, 3×2|4→87|3|
|study/packet-trace-seed-04-12.pdf|3|0|1×62, 2×21, 3×3|4→87|3|
|study/packet-trace-seed-05-12.pdf|2|0|1×62, 2×17|1→134|2|
|study/packet-trace-seed-06-12.pdf|3|0|1×62, 2×19, 3×2|4→87|3|
|study/packet-trace-seed-07-12.pdf|2|0|1×62, 2×23|1→134|3|
|study/packet-trace-seed-08-12.pdf|2|0|1×62, 2×25|1→134|3|
|study/packet-trace-seed-09-12.pdf|3|0|1×62, 2×21, 3×4|4→87|3|
|study/packet-trace-seed-10-12.pdf|3|0|1×62, 2×17, 3×2|4→87|3|
|study/permissions.pdf|5|0|1×298, 2×149, 3×28, 4×2, 5×1|2→182|7|
|study/plan.pdf|4|0|1×69, 2×21, 4×1|1→24|7|
|study/request-class-seed-01-12.pdf|3|0|1×85, 2×29, 3×5|1→128|3|
|study/request-class-seed-02-12.pdf|3|0|1×90, 2×28, 3×3|1→128|3|
|study/request-class-seed-03-12.pdf|3|0|1×76, 2×27, 3×6|1→128|3|
|study/request-class-seed-04-12.pdf|3|0|1×80, 2×27, 3×7|1→128|3|
|study/request-class-seed-05-12.pdf|3|0|1×83, 2×28, 3×5|1→128|3|
|study/request-class-seed-06-12.pdf|3|0|1×80, 2×25, 3×4|1→128|3|
|study/request-class-seed-07-12.pdf|3|0|1×82, 2×27, 3×4|1→128|3|
|study/request-class-seed-08-12.pdf|3|0|1×74, 2×22, 3×3|1→128|3|
|study/request-class-seed-09-12.pdf|3|0|1×82, 2×27, 3×5|1→128|3|
|study/request-class-seed-12-12.pdf|3|0|1×82, 2×29, 3×8|1→128|3|
|study/rule-swap-seed-01-12.pdf|3|0|1×72, 2×75, 3×6|1→60|3|
|study/rule-swap-seed-02-12.pdf|3|0|1×76, 2×63, 3×3|1→60|3|
|study/rule-swap-seed-03-12.pdf|3|0|1×73, 2×67, 3×7|1→60|3|
|study/rule-swap-seed-04-12.pdf|3|0|1×73, 2×75, 3×4|1→60|3|
|study/rule-swap-seed-05-12.pdf|3|0|1×71, 2×73, 3×7|1→60|3|
|study/rule-swap-seed-06-12.pdf|3|0|1×71, 2×73, 3×7|1→60|3|
|study/rule-swap-seed-07-12.pdf|3|0|1×76, 2×64, 3×3|1→60|3|
|study/rule-swap-seed-08-12.pdf|3|0|1×72, 2×82, 3×3|1→60|3|
|study/rule-swap-seed-09-12.pdf|3|0|1×73, 2×73, 3×4|1→60|3|
|study/rule-swap-seed-10-12.pdf|3|0|1×73, 2×77, 3×4|1→60|3|
|study/string-to-numeric-seed-01-12.pdf|2|0|1×34, 2×3|1→68|5|
|study/string-to-numeric-seed-03-12.pdf|2|0|1×34, 2×3|1→68|5|
|study/string-to-numeric-seed-04-12.pdf|2|0|1×34, 2×3|1→68|4|
|study/string-to-numeric-seed-05-12.pdf|2|0|1×34, 2×3|1→68|5|
|study/string-to-numeric-seed-109-12.pdf|2|0|1×34, 2×3|1→68|5|
|study/string-to-numeric-seed-27-12.pdf|2|0|1×34, 2×3|1→68|4|
|study/string-to-numeric-seed-39-12.pdf|2|0|1×34, 2×3|1→68|4|
|study/string-to-numeric-seed-55-12.pdf|2|0|1×34, 2×3|1→68|4|
|study/string-to-numeric-seed-67-12.pdf|2|0|1×34, 2×3|1→68|5|
|study/string-to-numeric-seed-84-12.pdf|2|0|1×34, 2×3|1→68|4|
|study/topic-1.1.pdf|3|0|1×135, 2×63, 3×12|1→25|3|
|study/topic-1.2.pdf|3|0|1×135, 2×56, 3×12|1→25|3|
|study/topic-1.3.pdf|3|0|1×117, 2×52, 3×8|1→26|3|
|study/topic-1.4.pdf|3|0|1×134, 2×65, 3×9|1→26|3|
|study/topic-1.5.pdf|3|0|1×115, 2×65, 3×8|1→26|3|
|study/topic-2.1.pdf|4|0|1×171, 2×79, 3×8, 4×2|2→163|4|
|study/topic-2.2.pdf|3|0|1×127, 2×49, 3×10|1→54|3|
|study/topic-2.3.pdf|3|0|1×147, 2×63, 3×9|1→66|3|
|study/topic-2.4.pdf|4|0|1×125, 2×55, 3×10, 4×1|2→16|4|
|study/topic-3.1.pdf|3|0|1×117, 2×57, 3×12|1→75|3|
|study/topic-3.2.pdf|3|0|1×118, 2×62, 3×10|1→80|3|
|study/topic-3.3.pdf|4|0|1×133, 2×69, 3×6, 4×1|2→82|4|
|study/topic-3.4.pdf|4|0|1×137, 2×87, 3×14, 4×2|3→132|4|
|study/topic-3.5.pdf|4|0|1×209, 2×79, 3×15, 4×2|3→17|6|
|study/topic-4.1.pdf|3|0|1×163, 2×72, 3×13|1→101|3|
|study/topic-4.2.pdf|3|0|1×164, 2×100, 3×16|1→106|3|
|study/topic-4.3.pdf|5|0|1×143, 2×79, 3×22, 5×1|3→86|5|
|study/topic-4.4.pdf|3|0|1×205, 2×75, 3×11|1→117|3|
|study/topic-5.1.pdf|4|0|1×154, 2×83, 3×19, 4×1|2→125|4|
|study/topic-5.2.pdf|3|0|1×157, 2×67, 3×16|1→131|5|
|study/topic-5.3.pdf|4|0|1×143, 2×85, 3×17, 4×1|2→140|4|
|study/topic-5.4.pdf|5|0|1×169, 2×73, 3×17, 4×1, 5×1|2→144|5|
|study/topic-5.5.pdf|4|0|1×182, 2×68, 3×8, 4×1|3→188|4|
|study/topic-5.6.pdf|3|0|1×202, 2×74, 3×10|1→148|3|
|study/unit-1.pdf|5|0|1×3004, 2×1446, 3×143, 4×16, 5×3|4→42|7|
|study/unit-2.pdf|9|1|1×3619, 2×1402, 3×146, 4×14, 5×1, 9×1|6→59|9|
|study/unit-3.pdf|9|5|1×3818, 2×1650, 3×211, 4×28, 5×1, 6×3, 8×1, 9×1|12→85|9|
|study/unit-4.pdf|6|3|1×3150, 2×1197, 3×117, 4×11, 5×1, 6×3|8→110|6|
|study/unit-5.pdf|6|2|1×4067, 2×1736, 3×163, 4×20, 5×4, 6×2|8→133|12|

### Built exam PDFs and combined key (36)

|File|Max|≥6|Lengths|Witness → p.|Raw|
|---|---|---|---|---|---|
|all-keys.pdf|3|0|1×331, 2×29, 3×5|1→153|6|
|exam-1/answer-key.pdf|3|0|1×63, 2×9, 3×1|1→153|6|
|exam-1/answer-sheet.pdf|2|0|1×12, 2×9|1→31|2|
|exam-1/explanations.pdf|7|1|1×2879, 2×1034, 3×81, 4×10, 5×1, 7×1|11→102|7|
|exam-1/score-worksheet.pdf|3|0|1×34, 2×12, 3×2|1→31|3|
|exam-1/scoring-guidelines.pdf|4|0|1×1254, 2×493, 3×68, 4×2|3→134|4|
|exam-1/section-i.pdf|3|0|1×23, 2×16, 3×1|1→14|3|
|exam-1/section-ii.pdf|4|0|1×28, 2×20, 4×1|1→128|4|
|exam-2/answer-key.pdf|3|0|1×68, 2×5, 3×1|1→153|6|
|exam-2/answer-sheet.pdf|2|0|1×14, 2×7|1→31|2|
|exam-2/explanations.pdf|6|1|1×2921, 2×1113, 3×92, 4×15, 5×1, 6×1|3→31|6|
|exam-2/score-worksheet.pdf|3|0|1×36, 2×10, 3×2|1→31|3|
|exam-2/scoring-guidelines.pdf|4|0|1×1260, 2×555, 3×53, 4×5|3→31|4|
|exam-2/section-i.pdf|3|0|1×24, 2×15, 3×1|1→14|3|
|exam-2/section-ii.pdf|4|0|1×31, 2×18, 4×1|1→128|4|
|exam-3/answer-key.pdf|3|0|1×67, 2×5, 3×1|1→153|6|
|exam-3/answer-sheet.pdf|2|0|1×14, 2×7|1→31|2|
|exam-3/explanations.pdf|5|0|1×2812, 2×1082, 3×93, 4×15, 5×2|1→143|6|
|exam-3/score-worksheet.pdf|3|0|1×36, 2×10, 3×2|1→31|3|
|exam-3/scoring-guidelines.pdf|4|0|1×1233, 2×450, 3×49, 4×8|2→65|4|
|exam-3/section-i.pdf|3|0|1×24, 2×15, 3×1|1→14|3|
|exam-3/section-ii.pdf|4|0|1×30, 2×18, 4×1|1→128|4|
|exam-4/answer-key.pdf|3|0|1×67, 2×5, 3×1|1→153|6|
|exam-4/answer-sheet.pdf|2|0|1×14, 2×7|1→31|2|
|exam-4/explanations.pdf|7|1|1×2761, 2×1091, 3×83, 4×3, 5×4, 7×1|13→81|7|
|exam-4/score-worksheet.pdf|3|0|1×36, 2×10, 3×2|1→31|3|
|exam-4/scoring-guidelines.pdf|6|1|1×1300, 2×568, 3×67, 4×9, 6×1|7→177|6|
|exam-4/section-i.pdf|3|0|1×24, 2×15, 3×1|1→14|3|
|exam-4/section-ii.pdf|4|0|1×31, 2×18, 4×1|1→128|4|
|exam-5/answer-key.pdf|3|0|1×66, 2×5, 3×1|1→153|6|
|exam-5/answer-sheet.pdf|2|0|1×14, 2×7|1→31|2|
|exam-5/explanations.pdf|5|0|1×3209, 2×1166, 3×100, 4×7, 5×2|1→68|5|
|exam-5/score-worksheet.pdf|3|0|1×36, 2×10, 3×2|1→31|3|
|exam-5/scoring-guidelines.pdf|4|0|1×1174, 2×476, 3×75, 4×7|3→108|4|
|exam-5/section-i.pdf|3|0|1×24, 2×15, 3×1|1→14|3|
|exam-5/section-ii.pdf|4|0|1×31, 2×18, 4×1|1→128|4|

### Embedded web assets (14)

|File|Max|≥6|Lengths|Witness → p.|Raw|
|---|---|---|---|---|---|
|index.html|1|0|1×2|1→14|1|
|app.css|0|0|—|—|0|
|app.js|5|0|1×11564, 2×2646, 3×256, 4×14, 5×1|110359→178|5|
|exams/catalog.js|2|0|1×9, 2×1|exams1→31|2|
|exams/exam-1.answers.js|7|1|1×3739, 2×1413, 3×135, 4×12, 5×1, 7×1|explanations264→102|7|
|exams/exam-1.questions.js|4|0|1×41, 2×28, 3×1, 4×1|section2.directions→128|4|
|exams/exam-2.answers.js|6|1|1×3723, 2×1581, 3×130, 4×20, 5×1, 6×1|explanations62→31|6|
|exams/exam-2.questions.js|4|0|1×44, 2×26, 3×1, 4×1|section2.directions→128|4|
|exams/exam-3.answers.js|5|0|1×3609, 2×1459, 3×129, 4×23, 5×2|explanations6→143|6|
|exams/exam-3.questions.js|4|0|1×43, 2×26, 3×1, 4×1|section2.directions→128|4|
|exams/exam-4.answers.js|7|2|1×3611, 2×1581, 3×138, 4×13, 5×4, 6×1, 7×1|explanations288→81|7|
|exams/exam-4.questions.js|4|0|1×44, 2×26, 3×1, 4×1|section2.directions→128|4|
|exams/exam-5.answers.js|5|0|1×3938, 2×1560, 3×163, 4×14, 5×2|explanations6→68|5|
|exams/exam-5.questions.js|4|0|1×44, 2×26, 3×1, 4×1|section2.directions→128|4|
