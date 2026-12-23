# Room-clean keyed adjudication

Reviewer: Codex (gpt-6.2-sol), acting as the review sub-agent. The supplied materials exposed the author keys and solver responses. Prior editorial exposure is possible. This is a keyed review with zero solve credit.

## Decisions

- **module.10b632 · sat-5-r2-upper-q17 — Retain A.** Both solvers chose A. The matching em dashes close the interruption before the main verb, and the internal comma introduces the appositive that renames the second test. B and C mix boundary marks, and D omits the appositive comma. Astra correctly notes that the aside repeats the safety test from the preceding sentence. Trimming that repetition is optional editorial polish.
- **module.c3ddd1 · sat-5-r2-upper-q17 — Retain A.** Both solvers chose A. The outer em dashes and the internal appositive comma are both required for this construction. Astra’s additional concern about the two “after” phrases is fair. The first locates the trial after the test, and the second locates it after review and documentation. The sentence is grammatical and its key stays unique. Smoothing the timing phrases is optional editorial polish.
- **module.c3ddd1 · sat-5-r2-upper-q22 — Revise the passage and completion.** Astra chose the keyed A, which draws a conclusion from the dated labels. Terra chose C. C needs a concession, and the catalog sentence states no limitation for “Nevertheless” to overcome. Terra’s concern about the inference is valid: the two maps directly show different recorded labels, while “a change in how the route was classified” can imply an actual reclassification. The catalog sentence also intervenes between the label comparison and the conclusion, making “Consequently” less direct. Put the dated label evidence just before the blank and state the conclusion in terms of what the maps record. Astra’s overlap flag is substantiated by the supplied Q09: both passages hinge on a single lane given different labels in archival maps from different dates. Q09 asks for the historian’s explanation based on surveyors’ sources, while Q22 tests a transition to an inference. The distinct skills limit the duplication concern. Changing Q22’s setting or evidence is optional editorial diversification.
- **module.fafdda · sat-3-r2-lower-q04 — Retain C.** Both solvers chose C. Intentionally spaced related shapes make the varied tiles read as one sequence. “Decorative” is plausible as a description of the display, as Astra observed, but it leaves the passage’s specific cue about visual links unexplained. “Random” and “fragmented” conflict with the deliberate pattern and the echoes it creates.

## Provenance and verification

All six answer YAML byte hashes match their seals’ `answers_sha256` and the corresponding flag-row references. Each seal’s source hash matches its flags file, each answer document’s packet hash matches its seal, and the flagged entries match the corresponding answer records. Both solver versions are OpenAI models: gpt-6.3-astra and gpt-6.1-terra. The author keys are attributed to gpt-6-luna. Only the supplied room files were consulted. Source and item hashes below are recorded metadata. Source and packet bytes were unavailable for recomputation. The item YAML hashes are independently computed from supplied bytes. Solver timing, difficulty, and provenance beyond these file checks were not independently verified.

### module.10b632

- Revision `af53987e4b0908874821f62c3e2017600d88319d`
- Source SHA-256 `08ecdb0f30e27f7e88ffd6bb1f7600b5c9b952447a449cc548d2932bfe577199`
- Flags SHA-256 `4fb3a2f98ff233f1fc5806b72b15bac79e2c6218210aa832564f3ee3e3b24682`
- sat-5-r2-upper-q17 item hash `0490e9cc2f02fb7a8d744e4b265133702ad1544ef1b405b092352a6f00e3bc4a` and YAML SHA-256 `2a27cf2970ef2e3f35826742bd234f93d0358176ac2f8e21754ccdfe095b17f7`
- gpt-6.3-astra verified answers SHA-256 `8147f6e320932cec11612f84cbce15a5ebabf1e76681342d36952d5191209b4f` and seal SHA-256 `fab60cf549c6329eb6753cc0a16b9f8c97e67584d4064d61db50730e7920c66d`
- gpt-6.1-terra verified answers SHA-256 `34b03987c2a20e00e52245e5f6677401e031b95ac86ebbb9d8b3c97f2576e309` and seal SHA-256 `4bd9bf664d823cb91aac8cb14a6f4a105d17660b7861532966b17993c8110167`

### module.c3ddd1

- Revision `e04157354c1d310c9e719a81310dab3a5cd94683`
- Source SHA-256 `194a163d42e6cb4e4ec19bce4b6ca957789c52d2adfc682c525296d9cc974c73`
- Flags SHA-256 `f36c96b7c4fa2189e20fdb6feae06e65cd51baae01e9f83c450c19c8db9ca703`
- sat-5-r2-upper-q17 item hash `0490e9cc2f02fb7a8d744e4b265133702ad1544ef1b405b092352a6f00e3bc4a` and YAML SHA-256 `2a27cf2970ef2e3f35826742bd234f93d0358176ac2f8e21754ccdfe095b17f7`
- sat-5-r2-upper-q22 item hash `0bf2f3963400d528fee9ffb9fc930408fd33ad6d58d50d20d49a03db5a1f20c4` and YAML SHA-256 `c3bcf9fd57b8f11a66f78482e9bea89784ed4ecd62ea4bf61066e758542e6815`
- gpt-6.3-astra verified answers SHA-256 `f14ff2cb87f57c9c220e6d9617afd80f93a78f8943524fdc1dae19510b077214` and seal SHA-256 `3496672eea18acfb72de6c1142607ed83dd3a7fafd2ef5bc29f65540ba41fd49`
- gpt-6.1-terra verified answers SHA-256 `4f575fdafade517af059c035453fa5ecd52309542b81bc509fa108e19076b458` and seal SHA-256 `854cb37ce75db0c3a2d8128b96fe8d65966ce7e3586efb856a2de51be66c8755`

### module.fafdda

- Revision `e04157354c1d310c9e719a81310dab3a5cd94683`
- Source SHA-256 `aa428a56d64769aab6dd93d0634212e155955c245d9b9c5a0af216d8ca5dbda9`
- Flags SHA-256 `2a145608c01157d34a4f33f0d3269ab8f52c1a3206e2eea802d75fe4061859b9`
- sat-3-r2-lower-q04 item hash `79112ac5fd590b698a649642e9a1718a1abf01cd4c72bce907b1b6fd82647754` and YAML SHA-256 `1ccbf012d0ca5d06954d9065522ec34189c500b8aee940605fbc373087ad82c4`
- gpt-6.3-astra verified answers SHA-256 `6c6f5ab32d29b6722ecc2361bf5588dcfa70a542743376c3b73a232ed31ca95c` and seal SHA-256 `deaa0148c78b6be8fcef04a36e0751016c5edbc66d6721ebe3f9831e6ebb1c91`
- gpt-6.1-terra verified answers SHA-256 `2cf4bea93cfe37db03ee1ec3003c6bc9a7c0a4fa4e2f460251d5a11efa6f5685` and seal SHA-256 `17bde98945b9b5e6db9d95240f349ffa78e839eeaea20c1fb260eb0fb19150bc`

Peer sat-3-r2-lower-q09 YAML SHA-256 `7d350a004cb560464c5a43abf202b2845a6a677da605947e0b4c706d73f16313`. The room supplies the peer YAML without separate peer item or source hash metadata.
