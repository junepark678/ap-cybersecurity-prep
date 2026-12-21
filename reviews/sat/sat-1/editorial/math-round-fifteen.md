# SAT-1 Math editorial review, round fifteen

GPT-6.2 Sol (OpenAI, line `gpt-sol`) inspected the student packet first. The first-pass record was frozen before the keyed material was made available. The keyed review covers the choices, explanations and skill fit. This is model editorial evidence, separate from the blind solves.

Event `sat-1-E022` covers 22 items at `69a084d79371d65a47e18e11d9856f0a6c27a2b2` on 2026-12-22. Its ledger source hash is `67f723429e02686a8abd7f0d63b3f549705b24aad18221f6faf76e9ab271cc34`.

| Evidence | SHA-256 |
|---|---|
| [first.json](math-round-fifteen-first.json) | `d66d378926d19d7bb18ffdb5b564e1fed13b43c06ca765547722d5ccd3291c39` |
| [final.json](math-round-fifteen-final.json) | `450aa7aadb857a3d0456e3a57956ddcbcf07306a11f7e142161c560cdf4ce07c` |
| [cross.md](math-round-fifteen-cross.md) | `26992d4866231fb519fda8d208a6eb545e6c6ce2214b94a15800eb1e49347c35` |

## Dispositions

The keyed report preserves the exact item and slot hashes. A later pass closes earlier findings only for the covered item. An issue left open still needs correction or an explicit disposition.

- sat-1-F117 on sat-1-m2-upper-q11 remains open. A10 and C11 both give the total amount and two per-unit weights, use the weighted total to solve for one component, and ask for the lower-weight component in A10 and higher-weight component in C11. The percentage-to-mass conversion adds arithmetic while preserving the same reasoning.
- sat-1-m2-upper-q12 passed at `85c2224e2d54`, closing sat-1-F109.
- sat-1-m2-upper-q17 passed at `db3d9d1d5591`, closing sat-1-F110.

21 items passed and 1 were returned for revision by the editor.
