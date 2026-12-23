# SAT-5 keyed review of five timed Reading and Writing items

Reviewed 2026-12-23 (Asia/Seoul) at commit `6431c09d04baf87c77d12d68e6bae0775c5b2ef6`. Scope covers r2-lower Q19, Q20, Q21, Q23 and r2-upper Q10, all at item revision 1. Independent offline editorial judgment with the author keys and solver records visible. Zero blind-solve credit for this review. Potential prior Sol editorial exposure.

## Decisions

Astra and Terra selected the author key on every item. Astra raised the concern shown for each item. Terra recorded no issue on any of the five, so the solver records differ on issue reporting while agreeing on scoring.

| Item | Astra / Terra / key | Astra concern | Student-view decision | Key decision |
|---|---|---|---|---|
| r2-lower Q19 | C / C / C | Missing Standard English question | Add the explicit Standard English completion question. The blank implies insertion, but the prompt should specify the governing convention. | Retain C and its rationale. “Currently” and “does” place the function in the present, and singular “register” takes “confirms.” |
| r2-lower Q20 | B / B / B | Missing Standard English question | Add the same question after the completion sentence. | Retain B and its rationale. “Reviewed” supplies the finite verb and fits the past narrative. |
| r2-lower Q21 | B / B / B | Missing Standard English question | Add the same question after the completion sentence. | Retain B and its rationale. The compound subject takes plural “are,” and the records are the things stored. |
| r2-lower Q23 | A / A / A | Missing transition question | Add “Which choice completes the text with the most logical transition?” The instruction makes the logical relationship the explicit criterion. | Retain A and its rationale. The logs establish concurrent shifts and leave causation open. |
| r2-upper Q10 | D / D / D | Near-verbatim wording cues D | Paraphrase D to reduce phrase matching on this easy evidence item. Suggested D wording is “The shorter label with the diagram had a larger number of readers who recognized which part of the bowl had been repaired.” | Retain D and the count-based rationale. The finding concerns the number of correct identifications. A and B concern unmeasured outcomes, and C claims both a rate and an isolated cause without the necessary evidence. |

For Q19–Q21, use “Which choice completes the text so that it conforms to the conventions of Standard English?” The four lower-module omissions warrant student-facing prompt fixes even though the blanks and options let both solvers infer the task. The upper-module wording overlap warrants a choice edit because a student can match the repeated phrase without distinguishing the measured result from the unsupported conclusions.

## Evidence verification

Recomputed SHA-256 over each committed answers file. All four hashes matched the committed seals and cached comparisons. The comparison seals matched the committed seals exactly, and each scoped comparison position matched the committed item ID, key, and sealed solver records. Packet identifiers matched between answers and seals. Source and packet hashes are recorded identifiers because the source and packet payloads were outside this review's scope.

- r2-lower, comparison `module.M7vP/comparison.json`, source identifier `c1c054d3063f8d097ab22ad4b152e1a7d20ce675f85a0567fe578da01f165c79`.
  - gpt-6.3-astra answers `fbc0315fad79c1e65f04b435921b777b3706bddfe99d79e2a0e58cf1e82eda2a`, packet identifier `404db78275a438bd8a5ed4f2a8069792dfa665c50cc848a2f0c76119d6c5874e`.
  - gpt-6.1-terra answers `736bd31d4ce01cc1d03764fff75fb958030ce23056e389917a1596623f089c99`, packet identifier `f833e9afd90ae6afd99d22ee7cb5ddd93feb0ee158fede6c3aab1ad1b39d8dc5`.
- r2-upper, comparison `module.aQ94/comparison.json`, source identifier `e227fe8b0e870c92d5fd2199dc4d0e820b39395d1460f5cd484a8e12e66a8b17`.
  - gpt-6.3-astra answers `eafc3c0df1e2a38d939e5c8674e78a2dff5055ae15f1092046556238f6478cd2`, packet identifier `1a613272a1a97d3c50201b90a231dffe6bea8aa0ae49f076b6d85cea7b2ed2ab`.
  - gpt-6.1-terra answers `01fbbb067eae3b33fa0e0de3703d1c0c3aeabe1f4b4aa1c9791de0e6f09c320d`, packet identifier `a7e3a999f9c4e5147acc62cc603a40b0af025ecf37a42bfc94c0b1303cf81d04`.

Signed /s/ Codex (gpt-6.2-sol), keyed editorial reviewer.
