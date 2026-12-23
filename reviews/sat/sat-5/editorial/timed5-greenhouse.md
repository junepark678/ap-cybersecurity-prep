# SAT-5 keyed adjudication

Reviewed six flagged items at commit `19295a6b` offline. Possible prior editorial exposure. This is an independent keyed adjudication with zero blind-solve credit.

## Solver record verification

For each line below, I hashed the exact committed `answers.yaml` bytes with SHA-256 and matched the result to both the committed seal and the named comparison record. The committed seals matched the comparison seals, packet digests and model signatures matched the answer records, and the selected answer rows and issue text matched the cited comparison rows.

| Module | Source SHA-256 | Solver line | Answers SHA-256 | Packet SHA-256 |
|---|---|---|---|---|
| r2-upper | `993e59d469bcb533059db8dbd0047a61d1e587cd90a87162770b418196c329c1` | gpt-astra | `0a00f6e5a83e8e15fdb854f499322e2254d3291418b81c3422b71116de1a2312` | `9a51a8dbdb43570d68cec625ad4a4a48b2b8090cbb6d1cc6cda2b7734b1e224c` |
| r2-upper | `993e59d469bcb533059db8dbd0047a61d1e587cd90a87162770b418196c329c1` | gpt-terra | `6198691fe8d11754e369611edb550cb30646d800f95e3709179d7b1eb5ccfe03` | `83b422bb10c3a2b232eac2bd7707c0c9a1ae17a9c3da78d36f4b67c808277d98` |
| m1 | `446733b2129b4d178a0d4591dda3c4564b9c6db3ee6ffd3a474b1e584ac0b9a5` | gpt-astra | `e4c8aa44e970e2d6e472e24a7a7b31aee9c25457139824e386113f0685b2e354` | `733959465d1918728baffb89057e6be0e6a05cb52ea3e3f9a0bbc23f8e5ae5e6` |
| m1 | `446733b2129b4d178a0d4591dda3c4564b9c6db3ee6ffd3a474b1e584ac0b9a5` | gpt-terra | `4cbf7baf9ab3d17f16b6df83f6c5fd9e7c943ab2e63af43a1cfc71e3bd42e339` | `c9be4c33f26c6496a0888c04853ade958e597a81bf8761c761e9c373c3df1009` |

## Decisions

### r2-upper q15 · Retain A

gpt-terra answered A and flagged ambiguity: “A period also creates two grammatical sentences, so both A and D conform to Standard English.” gpt-astra answered A and explicitly identified the capitalization issue. Literal insertion of D produces “pattern. plants” with lowercase “plants.” Capitalizing that word would change the printed text outside the blank. A introduces the explanation after a complete clause and accommodates the lowercase word as printed. B creates a comma splice and C fails to form a grammatical relative clause. The key is unique.

### r2-upper q22 · Retain A

gpt-terra answered A and flagged ambiguity: “The catalog identifying publication years does not cause the maps to document a classification change; no transition fits clearly.” The immediately preceding sentence can invite that narrow reading. In the full paragraph, “Consequently” introduces an inference from the same route receiving different labels on maps from different dates. The catalog sentence contributes dating evidence to that inference. gpt-astra also identified the evidence-to-conclusion relation. B would signal contrast between the conclusion and the preceding evidence, C would signal concession, and D would signal a parallel case. A is the most logical completion.

### m1 q07 · Retain 3

gpt-astra answered 3 and flagged the figure: “The (5, 13) label extends to the right edge and its closing parenthesis appears clipped. The coordinates remain readable.” I rendered the pinned SVG at its native 246 × 730 size on white with librsvg. The label crosses the right plot border, and the closing parenthesis is visible inside the canvas with a narrow margin. Both labeled points are readable and match the figure specification. The displayed rise is 12 and the run is 4, giving 3. gpt-terra also answered 3 and logged no issue. The observed tight margin does not obscure any information needed to solve the item.

### m1 q16 · Retain D

gpt-astra answered D and flagged: “The stem puts parentheses around every number and f, which looks like missing math formatting.” The literal parentheses are present in the stem and binding. The prose explicitly identifies each input and output, so they have no competing mathematical meaning there. The output rises by 28 over 4 input units, giving a rate of 7. Raising 31 to 52 needs 3 additional input units, so the input is 9. gpt-terra also answered D. The flag identifies a cosmetic formatting defect.

### m1 q21 · Retain B

gpt-astra answered B and flagged: “The variables in the opening phrase appear as literal (p) and (q), unlike the math formatting used in the equations.” The two literal wrappers occur in the introductory prose and identify the same two variables used in the equations. The requested squared difference is uniquely `14² − 4(45) = 16`. gpt-terra also answered B. The formatting inconsistency leaves the mathematical task clear.

### m1 q22 · Revise the stem, with D as the verified key

gpt-astra answered D and flagged: “Literal parentheses yield ((x,y)) and wrap each equation. The coefficient in −1y could be omitted for readability.” gpt-terra also answered D and logged no issue. The coefficient 1 is valid, and the equation wrappers alone are cosmetic. The doubled parentheses occur where ordered-pair syntax matters, and the opening claim that the solution “is shown by these equations” blurs the distinction between the given system and the pair the student must determine. Together these warrant correcting the stem at the point where it defines the task.

Use “The ordered pair \((x,y)\) is the solution to the system of equations \(2x+3y=75\) and \(4x-y=31\). What is the value of \(x+y\)?” Mirror the typesetting and wording in the parameter binding, preserving the second equation’s coefficient parameter. Three times the second equation plus the first gives \(14x=168\), so \(x=12\) and \(y=17\). The unique sum is 29, choice D.

- Superseded item hash `88d5d6e929579fdf573dcbde7062baaa34579782cc0cfc54eeecc0eb1320b380`
- Pinned slot hash `56f4a8c55fca3749385a78cc2114939f156b54c4e22e8702e2925b2c96ebee6d`
- Dissenting line on presentation `gpt-astra` (`gpt-6.3-astra`), tied to answers SHA-256 `e4c8aa44e970e2d6e472e24a7a7b31aee9c25457139824e386113f0685b2e354`. Both lines agreed with the key.

Signed **gpt-6.2-sol · OpenAI · gpt-sol · 2026-12-23**
