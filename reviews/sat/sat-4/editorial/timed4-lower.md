# SAT Form 4 lower modules

GPT-6.2 Sol (OpenAI) · 2026-12-22 · Offline editorial adjudication

Reviewed commit `5e9ab9064881e246f36cbd04a8770dce7f3b9d9c`. The review covers Reading and Writing Module 2 lower q15–20 and Math Module 2 lower q10. The current item text, keys, signed answer tables, and seals came from `git show` at that commit.

## Signed evidence

- `r2-lower` source SHA-256 `07c7e956a7efc04ee5b83eb6393ee3ffd09628d08fd610c83d7a797907eba521`
- `m2-lower` source SHA-256 `45fb9b5108bda586100f08c912d22536164dbfb2772af3f01b9abc27237d91b6`

| Module | Signed model | Packet SHA-256 recorded in seal and table | Verified answers SHA-256 |
| --- | --- | --- | --- |
| R2 lower | GPT-6.3 Astra | `ed20fbe92ed2ec15ff8af7c3e59e7962c425c3c152be2bc54a6615ef7aae0f67` | `ed9f3da68dd1b7274ea4724020906cb3dcfeb253bdf27a5ad4bf942a98912d0b` |
| R2 lower | GPT-6.1 Terra | `d65a86494148f1670a6c04ffc486bf470bb197a72b127400201416fcbe09c645` | `9bb5382238862f9d54c53af6fb46fec68ff8699539bad35a89df21b08cc3420c` |
| M2 lower | GPT-6.3 Astra | `83da8cd2b11cf7143344018c43858fe96eb7caa586a25f6ba12eab3cfa6c10c2` | `638f820ed845c0d7eebc8e4079fdc6aea8b128a588ea3fed73bc76cf689982c2` |
| M2 lower | GPT-6.1 Terra | `da78819e6010836cd5cab7b3ca91bb7b2c05ea9ff8b3e5763e8a6dc13c528ac7` | `7f6af86fb4b6fe298d423ee5feebc25c47bd1f56c2dd7fe258d34985bccd6c03` |

The source hashes match the review directory names. The four answer-file digests match their seals, and the solver identities and packet digests match between tables and seals. Both tables per module declare `blind: true` and have complete rows. The solvers agree on all 27 R2 lower responses and all 22 M2 lower responses. Their seven in-scope choices also match the item keys.

## Decisions

Times are the recorded Astra/Terra elapsed seconds. All seven item YAML files declare revision 1. The Git blobs identify the exact versions adjudicated.

| Item | Key | Time | Decision and rationale | Git blob |
| --- | --- | --- | --- | --- |
| R2 lower q15 | A | 3/3 s | **Retain.** “A centered lump of clay” provides a clear singular head with an intervening prepositional phrase. Keep this as the basic singular-agreement item. | `025ba05d04f663de735799728bbe2561b8a9c247` |
| R2 lower q16 | D | 4/3 s | **Revise.** The adjacent q15 and q16 both select present-tense “is” before a comparative adjective and both offer “are” and “were.” Changing the key position leaves the same elimination strategy. The remaining “these measurement is” distractor also inserts a second subject. Use a different construction within the slot’s skill and build plausible distractors around it. | `cfee906cb7187ae20eb626ef134a746285178808` |
| R2 lower q17 | A | 4/3 s | **Revise.** Keep the possessive operation for variety. “The map’s edges are worn” is grammatical and a collection can contain a single map whose edges are worn. The plural verb agrees with “edges” in both readings. Add a cue that explicitly ties the wear to multiple maps and update the support quote and rationale. This is an editorial finding. Both solvers chose A and recorded no issue. | `a187b819bf4d0af1aeb52f807909dd22389714b9` |
| R2 lower q18 | C | 3/3 s | **Retain.** The student chooses a subject–predicate pair for the plural photographs. The four choices vary the subject and verb together, giving this item a distinct task within the block. | `5c94eed804f9313975079bfa5ea76884e484578b` |
| R2 lower q19 | D | 3/3 s | **Revise.** Replace this direct singular present-tense check with another construction within RW-S-02 to reduce the concentration. The observatory setting and the change from “is” to “provides” add little variation in the grammatical decision. | `f850e3b83005b873619f07860c1f7d4401901a1c` |
| R2 lower q20 | C | 4/3 s | **Retain.** The plural subject, finite verb, and coordination with “compare” add a second cue to the agreement decision. Address Astra’s block-level concern through q16 and q19. Both solvers rated q20 easy against its assigned medium band. Record the difference for difficulty review. | `81c1b9cbd5eb28880751cd703775b525f0688b1d` |
| M2 lower q10 | D | 9/3 s | **Revise the stem and its parameter binding.** The stem says the graphs “are shown on a graphing calculator,” which describes an existing display. The item supplies equations, declares no graphic, and its calculator path calls for plotting both equations. Tell students to graph the equations. The positive crossing remains `(8, 36)` and the other crossing is `(−3, 25)`. Both solvers rated the item medium against its assigned easy band. | `4defdff7fb335ff0935012f9e61b06131a814b30` |

For Math q10, suggested student-facing wording is “Use a graphing calculator to graph y = (x − 2)² and y = x + 28. At which positive x-coordinate do the graphs cross?” Apply the instruction to the parameterized stem as well. No supplied graphic is needed for that task. Align the rationale with the student plotting the equations.

## Dissent and prior Sol screening

- R2 lower q16 and q20 carry Astra’s `duplicate` flags. The first identifies the repeated “is/are/were” choices in q15–16. The second identifies a concentration of basic subject–verb agreement across five of the six items. Terra recorded no issues on these rows. The shared Standard English prompt is routine. The concern is how often the same rule and cues settle the answer in this short block.
- M2 lower q10 carries Astra’s `figure` flag. Astra called out the absence of the figure the wording leads the student to expect and noted that the equations still suffice. Terra recorded no issue and solved by factoring. Both answers were D. The discrepancy concerns what the item tells the student to do and what it supplies.
- GPT-6.2 Sol’s decision 0009 editorial screen at `e930b130c78dec433a2bac828ec90cb401fde646` recognized the two singular “is” questions as a common easy agreement task. The q15 and q16 blobs match the current snapshot. The earlier screen at `09fdf5e5fe6596dc8b5abc006cd9abe8f2a91b51` also noted the shared three choices and flagged q15’s then-truncated support quote. The current q15 quote is complete. The later timed Astra flag adds evidence about the effect of placing those questions next to each other.
- GPT-6.2 Sol’s math editorial screen at `eb8e43c2ba6e2ca1197960b0fd7c0dd56a455e17` reviewed the same q10 blob. It confirmed the roots, the distractors, and a viable calculator path when the viewport includes `(8, 36)`. It found no transferable answer among the supplied peer comparisons. That supports retaining the underlying math while revising the display claim identified by Astra.

This adjudication produced **zero new blind solves** and no timed observations. The prior Sol records provide offline editorial evidence under decision 0009. The recorded Astra and Terra times and bands are model observations. Student timing, empirical difficulty, and rendered calculator behavior were outside this review. The source and packet hashes above are the sealed identifiers. The raw answer bytes were independently hashed.
