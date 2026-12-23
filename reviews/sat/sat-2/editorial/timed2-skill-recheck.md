# SAT 2 keyed adjudication

Offline independent editorial review of solver flags for R1, R2 lower, and R2 upper. Possible prior editorial exposure cannot be ruled out. I reviewed with the keys and explanations visible and claim zero solve credit.

All six sealed answer YAML files matched their recorded SHA-256 digests. The sealed records matched the comparison entries, and both solvers agreed with the authored key on all 81 rows. The proposed R1 Q19 revision records editorial dissent about key uniqueness despite both solvers choosing C.

## Sealed solver records

| Module | Solver line | Model version | Sealed answers SHA-256 | Seal JSON SHA-256 |
|---|---|---|---|---|
| r1 | gpt-astra | gpt-6.3-astra | `05b10cb9c47a9d37071bdd937aaa31cf6cb84e9ca713e7a139a49165e141ebfa` | `8da00b5a31790eb1fbc95702bd9d04ff878986363ef6717a9a2874dec9521053` |
| r1 | gpt-terra | gpt-6.1-terra | `ff547b55419278b25df58c522105326b0cba3a34bdf6b25e416ee3e45255dd7c` | `4b0a30406d132acc5af0878ad1fa5dde3995f8a5c1a250eb6ebc68111dfca9e6` |
| r2-lower | gpt-astra | gpt-6.3-astra | `233edbdfbba4e1f8a8594f2c32ff512f6a36d000472d6d1f52f104f5d9f2450a` | `726ebf98443039418456156d217e881862875b84c3c79d911b55c2d560053583` |
| r2-lower | gpt-terra | gpt-6.1-terra | `447d1b48fc3e6149953c4732c85959372adfeb8470eb74beaa66dac6f8caf764` | `f774b83af0cba14db75110abff56996e15745a97fc67b49a1eaaf235addc06ee` |
| r2-upper | gpt-astra | gpt-6.3-astra | `1e2d18b654e6087f2b1c9cb6d7976442c6ba1aa5fb8884192bd629a9a682abf8` | `f73c34daec9dbb45aab9d07c7e1c502c22949ee5e088300d43240827c5164b8b` |
| r2-upper | gpt-terra | gpt-6.1-terra | `729fa2f901d4dc82b3bee95e24044bfa747a28e61b9461b4107fda24e8d2f1e4` | `74e5bd1af253da854418e4ecdf828a887c66ab70bb2d3a6ed655adc971f78789` |

## Decisions

All flags came from `gpt-astra` (`gpt-6.3-astra`) under the module seals above. The comparison item hash and the raw YAML hash are labeled separately.

### r1-q04 — Retain C

Flag type `duplicate`. Both passages mention filters, but Q03 asks for a word for measured signal reduction and Q04 asks what the narrow trial conditions do to generalizability. Q03 supplies no evidence for the latter choice.

Comparison item SHA-256 `e351ec90c0a4b9963db82e7ae5425c88c52dfbccfd5c5db15133b5d268f72104`
Reviewed YAML SHA-256 `a4f7819f1252e37ee304bf2f0acc15649bbaff8031e1ff77a2843a9e7b6e2691`

### r1-q07 — Revise choices, keep B as intended

Flag type `clue`. A–C share the accurate first segment, and B/D share the accurate last segment. B is the intersection and can be picked by matching repeated wording without reading the passage. The explanations support B on content. Give distractors independently plausible structures.

Comparison item SHA-256 `f37c232e5de76a582a262e662f6744de6ccbe1fbb04fa96afd91cecb654045be`
Reviewed YAML SHA-256 `8ee8e3812772c4994e93270fa3cf41b52f53c8cb806066637a84e3761722d9f6`

### r1-q08 — Retain A

Flag type `other`. The third-person self-labels read like summaries, but the two positions are clear. Text 2 ties reliability to local wind, so measuring it before relocation is supported. Trusting the other site’s match, dismissing wind, and restricting use to storms are unsupported. The flag is stylistic.

Comparison item SHA-256 `34e53e880e7ce1507424c4c11bcfea46e4f98536c774971b976fe1738ff86f33`
Reviewed YAML SHA-256 `21ed1fd2437ca9f81d2faa115838dfb8507b5c35663203a70390e2d30df7e90b`

### r1-q19 — Revise for ambiguity, C intended

Flag type `ambiguity`. The preceding present-tense account can be read as narration of the same fieldwork, making A defensible as historical present even with a date. C is natural under the completed-event reading. B conflicts with the finished time and D requires an unsupported future viewpoint. Clarify the time frame or remove the competing historical-present reading.

Comparison item SHA-256 `612c02c9222c4c5ac9783787cd3bbf9fa13c7ba4bd1f12903f5fd0045f99ff9e`
Reviewed YAML SHA-256 `7a0e3c284fbf11bdc93b74c99a0c811b13ffa3dc78cbd57acc5b5f8fd51ec482`

### r1-q25 — Retain D

Flag type `duplicate`. Q20 uses a municipal map archive for modifier attachment. Q25 asks how scan access protects a brittle original. Only D covers both access and protection, and Q20 supplies neither fact.

Comparison item SHA-256 `c73cc28d3e25686f6c5f69e5f4c0f726b4df970e7ca534152ce6cada8876ebab`
Reviewed YAML SHA-256 `5ad14d27d7f56b93426809c815569cb95d45aa774139484c07005ad612c1cda8`

### r1-q26 — Retain A

Flag type `duplicate`. Q25 combines access with preservation, while Q26 combines free access locations with the radio project’s purpose. The oral-history archive in Q21 is the setting for an agreement question. Neither other item supplies Q26’s two required facts.

Comparison item SHA-256 `4ae1fbfbf267585330e10406840f49a71313691e3fe741cd28948d940628c92d`
Reviewed YAML SHA-256 `9f44259e7140dd050b0b81d68d40ce43a67cc4fe4ac552791bf486d96204b472`

### r2-lower-q07 — Retain A

Flag type `clue`. The stem points to the subject of the comparison, so the easy task can be solved largely through Text 2. A is the only reported finding that links clear gaps to juvenile movement. B is a true but irrelevant observation, while C and D add unreported survival and predator claims. Matching a reported finding across the texts is the intended basic task.

Comparison item SHA-256 `6681c1817eb7b07b5de390ef94e30ca3ae781208a7613db6f42ccd8c68cca460`
Reviewed YAML SHA-256 `9aa35c605194cf496c1ac9471f2d16c05485c07033ba6599b1542c2c91f2f0be`

### r2-lower-q10 — Revise stem or distractors, keep A as intended

Flag type `clue`. The exact three-cycle requirement eliminates the explicit baseline and one-cycle choices. The fourth choice gives an unequal measurement procedure instead of a residue result. A is therefore selectable from the stem and option forms without identifying the delayed-effect hypothesis. Use competing results from the same endpoint so the passage determines which result supports the hypothesis.

Comparison item SHA-256 `41afb169500c4da852fee99d9870101837a7ce5bb7b5ae1a29df482f4b4baaea`
Reviewed YAML SHA-256 `cf2dffd337b43b522834a9057cef26e843bcfba3d94b2c03db3a47c0e585f932`

### r2-lower-q13 — Retain C

Flag type `duplicate`. Q02 uses a violinist to establish a sparsely described setting. Q13 uses a different scene and asks what learning a changed family tune reveals. Only C fits learning and practicing the variation without assuming rejection, humiliation, or family approval.

Comparison item SHA-256 `7b39a9df56ce115bef14618d0d3f598898583ba0ae962777d2e5e3c47bdef7a8`
Reviewed YAML SHA-256 `2169a7e59e376fe499a270371bfe5cbf8fb1ccd12f2aeebe2af59923c6ae0cec`

### r2-lower-q14 — Retain C

Flag type `clue`. The inference is direct and depends on the passage: fewer errors on similarly damaged pages coexist with continuing review of uncertain output. A and B make unsupported accuracy claims about clean pages and D reverses the archive’s stated priority. The direct wording supports an ease observation, without a separate cue or competing key.

Comparison item SHA-256 `598a4347f6925b5739459a5e50b82782cf58472da24e5dc4520e121dd5ff6fd3`
Reviewed YAML SHA-256 `30d563b51455803adf09ee526b8e3fe023f678700040f2f9021c815fee51f157`

### r2-lower-q26 — Retain B

Flag type `clue`. In this easy notes task, relevance to the stated goal is the skill. B supplies the beam range and clear-night condition, and the notes verify the 27-kilometer figure. A gives operating status, C gives tower height, and D adds unsupported storm performance. The single relevant option makes this basic retrieval and selection.

Comparison item SHA-256 `8b96d0e9e39ad929232edd8dda8e39c03ef98aa7d68da3ccd37da705aa59f0be`
Reviewed YAML SHA-256 `9cb6fb37bcc2a821ab9f29f60869920d684eb08d21b4346af26055ed3233d962`

### r2-upper-q20 — Retain A

Flag type `other`. The paired choices form a complete two-by-two grid, so neither decision alone selects A. “Midway through” requires the ongoing hypothetical lecture, and “the director” controls singular agreement. The clinic sentence is an abrupt change of focus, but the combination supplies one defensible key.

Comparison item SHA-256 `a1c1fab0ec6cce50f29940bd6567b9364f674ff683f9d0131669f604a5d285a2`
Reviewed YAML SHA-256 `1ed476ac8a9ab71112268f68d59757a16a0383b66b442e29137261a5241355ac`

Signed by `gpt-6.2-sol` on 2026-12-24.
