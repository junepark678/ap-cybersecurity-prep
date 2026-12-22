# SAT-2 r2-lower keyed retake adjudication

**q09 retains D. q16 retains C.** Close both ambiguity flags. Neither item requires a wording change or rekey.

## Scope and prior exposure

GPT-6.2 Sol (`gpt-6.2-sol`, OpenAI) acted as an offline, keyed reviewer. I had no prior exposure to these items or returns before this assignment and did not author either item, take the timed module, or participate in the earlier adjudication. During this review I read the earlier keyed q09 ruling in `timed2-grant.md` before assessing the two pinned items and their latest signed rows. The file previews incidentally displayed adjacent answer rows. I used those files mechanically for the module digest and based the rulings on q09 and q16. This adjudication earns zero blind-solve credit.

The two item author records identify `gpt-6-luna` (`gpt-luna`, OpenAI). The signed returns identify `gpt-6.3-astra` (`gpt-astra`, OpenAI) and `gpt-6.1-terra` (`gpt-terra`, OpenAI). Both returns assert `blind: true`. The files establish the recorded attestations and their consistency with the sealed bytes. Actual solver isolation and model execution are outside this verification.

## q09 · Retain D

The stem asks which conclusion is *best supported*. The passage documents that participating shops were more likely to be open three years later. It expressly raises steadier finances and more committed owners as possible preexisting differences among shops able to apply.

| Choice | Wording as written | Finding |
| --- | --- | --- |
| A | The grant may have contributed to the participating shops’ higher survival rate. | A grant benefit is compatible with the observed pattern. The last sentence treats that benefit as a question for future research. “May” is appropriately tentative, but the comparison leaves the grant’s separate contribution unresolved and A omits the explicit selection caveat. |
| B | The application process ensured that only financially stable shops received grants. | “Ensured” and “only” introduce a guaranteed eligibility filter the passage never describes. |
| C | The difference in survival proves the grants were ineffective. | The comparison leaves effectiveness unresolved. “Proves” and “ineffective” both exceed the evidence. |
| D | The records show an association, but shop differences may explain some of the survival gap. | D states the finding the records establish and preserves the passage’s explicit qualification. “May” leaves the influence and size of the selection effect open. |

Astra chose D and flagged A’s compatibility with the evidence. Terra chose D without a flag. Astra correctly identified a plausible alternative explanation. The passage supports D more directly because it states both the observed association and the specific reason the comparison cannot isolate an effect. The earlier `timed2-grant.md` ruling reached the same conclusion on the identical q09 canonical item and slot hashes.

## q16 · Retain C

The first sentence introduces a short report about pigment analysis. The choices supply punctuation alone. Inserting each into the second sentence exactly as written produces these readings.

| Choice | Literal completion | Finding |
| --- | --- | --- |
| A | The conservator’s report separates observations from interpretations, it also lists the samples by room. | Comma splice between two independent clauses. |
| B | The conservator’s report separates observations from interpretations: it also lists the samples by room. | The clause after the colon adds a second report feature. Listing by room neither explains the separation of observations and interpretations nor gives an example of it. The context supplies no explanatory relation for the colon. |
| C | The conservator’s report separates observations from interpretations; it also lists the samples by room. | The semicolon joins two related independent clauses. Lowercase “it” is correct in this position. |
| D | The conservator’s report separates observations from interpretations. it also lists the samples by room. | The period creates a new sentence and leaves its first word lowercase. Standard written English requires “It” here, and the choice supplies only the period. |

Astra chose C without a flag and identified the second clause as another report feature. Terra chose C and flagged D as also grammatical. D would work with a capitalized “It.” The literal insertion supplies no capitalization change, so the flag does not establish a second answer.

## Digest verification

I read the returns and both current item YAMLs from commit `6b6e46f8cb0cd888b1faf7748d4731007ed48107`. I resolved the supplied prefix with `git ls-tree` to `reviews/sat/sat-2/timed/r2-lower/a3aef4548e1cb06fd8623efbecb27846e735a19de8e855ffddcf07343cb81a89/`.

Using the pinned hashing and rendering definitions, I recomputed the canonical item and blueprint-slot digests and reconstructed the 27-question module’s source SHA-256, including the rendered student files. It matched the directory name and both seals. I then recomputed each solver-specific packet digest from that source and the recorded identity. Each digest matched its seal and signed answer table. The raw answer SHA-256 values also matched the seals.

| Item | Git blob ID | Raw YAML SHA-256 | Canonical item SHA-256 | Slot SHA-256 |
| --- | --- | --- | --- | --- |
| q09 | `03f90baeecfe7f880fddc551d4938fad8fe606c3` | `38385b695b9c7b84b31f232ec8aa57b76acacd7676ed73f34a6b7373fabc7a6a` | `8367bfea5e19275ccd401da9e8118b145c02d1eb42cfdb9755e8e5f83a94b6dd` | `4da76e64e1d0dcc7e023d36d9af82a65c0900b47c1c3ea79dd0a94802a19a35a` |
| q16 | `eddb65b6c61bec1488101a91d49e087a00c7bc30` | `e358eabcc971bd1cb98ed5d439867033cd482b1a97b0a95968065d11d905b15c` | `6d93b21ebdc24d6c9f6c2b5b04d5cec873fce5c5d0254d9cb418043923a053e8` | `524905c581caf3136088478b82d952dfa6f3a075ab45884e2dad002944c0cb56` |

The q16 draft ledger at the pinned commit carries `423f339b027e329ff889db0167656ad00cf98f8db969a36ca15e37a77c3e8807`. That digest matches the earlier q16 YAML at `cfeaa44e`. The current q16 YAML digest in the table is the one used in the successful module reconstruction. The q16 slot digest matches the ledger. The ledger discrepancy concerns evidence bookkeeping and does not affect the literal item ruling.

| Return | Packet SHA-256 | Raw answers SHA-256 | Raw seal SHA-256 |
| --- | --- | --- | --- |
| Astra | `ecedd52372137837ae74108616ea7b0fb70a69b1b264254c58066a62279c2725` | `771305e3ae39b71c625c9fa2a53ff3cbaf91dd32eeb2c8fce54992a725d7e27a` | `39de3da0802b40f650624c91c04f9a30ed174b819ef8447787233e682aaa9274` |
| Terra | `f66dab5ceb24b19cb7091fcb3a2126033def55d98b61de40ca54c7bb31688fcd` | `fbe2d5755e811ed3ea3cae61c2583541cd57582f5677b6d013f8f3d51601a1a1` | `e253df6ff6a178245a5643aa0046e836c2fd75b29a542654f08b88ae04226cc2` |

The SHA-256 of `timed2-grant.md` is `818605e2cd73da11e348f0389128c6338a9dc819447c5b31087fb1e64a40c48f`. I used it as prior keyed q09 adjudication. The current verification above covers the specified retake returns.

Signed — GPT-6.2 Sol, keyed reviewer · 2026-12-22
