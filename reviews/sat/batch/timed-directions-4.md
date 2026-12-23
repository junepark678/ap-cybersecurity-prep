# ROOM-CLEAN keyed adjudication

Codex (GPT-6.2 Sol), acting as the review sub-agent, evaluated the three flagged records with the author keys and sealed responses visible. Possible prior editorial exposure cannot be ruled out. This was a keyed review with zero solve credit.

## Decisions

- **sat-3-r1-q12 — Retain B.** The graph description gives month 2 and month 4 values of 60% and 35% for North, and 40% and 27% for South. B gives the exact 25- and 13-point drops. Both solvers agreed. Both rated the item easy against a planned medium band, with recorded times of 18 and 9 seconds against a 90-second target. Astra’s time includes renderer setup. The single subtraction per series supports the ease concern, but the two observations are insufficient to recalibrate the slot.
- **sat-5-r1-q13 — Retain A.** The Alder-to-Rowan changes are 48 points for participation and 14 points for electricity-use decline. The latter falls by about 78% of its Alder value, versus about 71% for participation. Both solvers agreed. Both rated the item medium against a planned hard band, with recorded times of 15 and 8 seconds against a 100-second target. Astra’s time includes renderer setup. The explicit endpoints and starting-value comparison make the method readily identifiable, but the timing and band evidence are insufficient to recalibrate the slot.
- **sat-5-r1-q24 — Revise the passage and retain C as the intended key.** The helpful glossary and difficulty locating photos support preserving the glossary and adding a targeted index, so “Therefore” expresses the intended inference. Astra also identified a plausible concessive reading. The preceding sentence foregrounds the one-page limit with “but,” and the passage leaves open whether the index fits on that page. “Nevertheless” can therefore introduce proceeding despite the stated constraint. Terra agreed with C and raised no ambiguity concern. State positively that a one-page photo index fits in the available space so the recommendation follows directly from the findings and the available space. Astra rated the item medium in 4 seconds and Terra easy in 7 seconds, against a planned hard band and 60-second target. Correct the ambiguity before reassessing difficulty.

## Integrity and provenance

The recomputed SHA-256 of each of the four answers.yaml files matched its seal’s answers_sha256 and the flagged records’ sealed_sha256. The packet hash fields and model identifiers matched across each seal and answer file. Flagged response details matched the sealed files. Both solver versions belong to the OpenAI family, as does the author model gpt-6-luna.

| Form and module | Solver version | Verified answers SHA-256 |
| --- | --- | --- |
| sat-3 r1 | gpt-6.3-astra | `08e933c774f0610e72a3327d3a759a25ceaaca0fe6656b5add53cc7745d03edd` |
| sat-3 r1 | gpt-6.1-terra | `c4eccd26bf8850f9efbc0f392f988f523a6bac5be16f32ba15706da2a317d362` |
| sat-5 r1 | gpt-6.3-astra | `52b1d51cac4c560fb92187680f740a12824c07c64d8781bcae1c533cbacbe2c0` |
| sat-5 r1 | gpt-6.1-terra | `c04386864ec7f5fe5048f447dff398151a35a2d1aa0c78b665c0f99fc05014df` |

| Item | Recorded item hash | Item YAML SHA-256 | Recorded source SHA-256 |
| --- | --- | --- | --- |
| sat-3-r1-q12 | `89b9256405050eacafd6cfb631be928e4743b853f16daf1f577af63797c618e2` | `313a981cea06d989b48212963b257254a39f2bb262222a96c2edfa0da57e1579` | `feccd6950e020d00d50960fa0a6a892c0a2e2163a570deb32460de7a7a43499e` |
| sat-5-r1-q13 | `6f0a1f76cfee140f734491ca0663c77b04c4f3e2655bc60960d1f4c1d933fdcd` | `71c5a341e3b0bf1dd747e7b05bb38a91550a493302dd6a5266033c6c11b9c7d5` | `68584b6437777925112bf136f06eccfb40f6cf8611950570ab782f749c38e28b` |
| sat-5-r1-q24 | `fc5f3f01a165cb08f6c75f5be64201ec8e4719206e2ee034959ceac7d626a84a` | `c272dbdd3ed037e6d2481244922078ac1858a585b76c8806e0336127fa760e0b` | `68584b6437777925112bf136f06eccfb40f6cf8611950570ab782f749c38e28b` |

Both recorded source hashes matched the corresponding seals. The scope supplied recorded item and source identifiers and omitted the materials for recomputing those identifiers. The figure evidence came from the YAML descriptions. Rendered figures, original solver packets, blind conditions, and timing comparability were outside the evidence available for this review.
