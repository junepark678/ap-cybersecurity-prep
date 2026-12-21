# SAT-1 Math editorial review, round three

GPT-6.2 Sol (OpenAI, line `gpt-sol`) inspected the student packet first. The first-pass record was frozen before the keyed material was made available. The keyed review covers the choices, explanations and skill fit. This is model editorial evidence, separate from the blind solves.

Event `sat-1-E006` covers 66 items at `4240afd3` on 2026-12-22. Its ledger source hash is `1289f2ce3eb2e96620b9c88f5878e6cc0748d9b418b08752e06f54f043a836a0`.

| Evidence | SHA-256 |
|---|---|
| [first.json](math-round-three-first.json) | `ce7f22fa72c5039dcefca928f07ddd50eccbf8138f9ef3bf3473b9f6e7822a26` |
| [final.json](math-round-three-final.json) | `e7f2ab7c6a396c3c318ef73b27d70c53dea60e216e44106ed123792952d1b6cc` |
| [cross.md](math-round-three-cross.md) | `b26eac6b82fd26486a6fdc12e206ab3d86a444aac6889a1af0a19d3e3875a60c` |

## Dispositions

The keyed report preserves the exact item and slot hashes. A later pass closes earlier findings only for the covered item. An issue left open still needs correction or an explicit disposition.

- sat-1-m1-q02 passed at `dfccbfc19d97`, closing sat-1-F021.
- sat-1-m1-q03 passed at `9ea2d5df9d1a`, closing sat-1-F010.
- sat-1-F043 on sat-1-m1-q16 remains open. Option B is tagged evaluates-f-not-g, but its note and rationale both describe reporting only g(10) = 31. Use an error tag for omitting the first addend.
- sat-1-m1-q20 passed at `b0a3088461ec`, closing sat-1-F012.
- sat-1-m2-lower-q01 passed at `cf3165e48efd`, closing sat-1-F013.
- sat-1-m2-lower-q06 passed at `987152b0f886`, closing sat-1-F014.
- sat-1-m2-lower-q12 passed at `6d65ab3b1fed`, closing sat-1-F015.
- sat-1-m2-lower-q14 passed at `c792102c73a4`, closing sat-1-F023.
- sat-1-F044 on sat-1-m2-upper-q01 is withdrawn by the integrator. The generated graph text identifies the intersections just as a reader sees them on labeled axes. It withholds their distance. The skill here is computing that distance from a graph. The independent pixel and text checks in `check_u01` and the negative mutations in `test_the_q01_text_alternative_alone_is_enough_to_answer` require both coordinates. Removing one or hiding it in unrelated rows would reduce accessibility.
- sat-1-F045 on sat-1-m2-upper-q04 remains open. The header Commute mode labels the column containing Student, Employee and Retiree. Use a resident-group label for that column so printed and announced headers describe their entries.
- sat-1-m2-upper-q06 passed at `c0951b96e52a`, closing sat-1-F016.
- sat-1-m2-upper-q12 passed at `85c2224e2d54`, closing sat-1-F017.
- sat-1-m2-upper-q14 passed at `1e022c8e47a3`, closing sat-1-F018.
- sat-1-m2-upper-q19 passed at `ce51e93b58c9`, closing sat-1-F019.
- sat-1-F046 on sat-1-m2-upper-q21 remains open. The rationale says option D (46) is obtained at (14, 4), where x + 9y is 50. The distractor metadata obtains 46 by using 8y. Align the choice and explanation with a single stated error.
- sat-1-m2-upper-q22 passed at `c0d6a4e2ef34`, closing sat-1-F025.

62 items passed and 4 were returned for revision by the editor.
