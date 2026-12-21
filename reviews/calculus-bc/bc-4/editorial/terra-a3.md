# Independent keyed recheck — BC-4 MCQ-A selected items

Pinned source: commit `206e2ed88ded5d3dea3e1b112093e6cf9a867426`, extracted with `git archive` into a fresh temporary directory. Reviewed against the supplied A2 objections and A3 hashes, using no external sources. This is a keyed editorial recheck, not a blind solve, timing trial, or release acceptance.

For all 11 items, independently recomputed the repository's item hash and matched the supplied hash; compared each slot record with the frozen blueprint (excluding blueprint-only `id` and `response_format`), and checked the planned key and blueprint key grid. All match; calculator class is none. Slot times and difficulty are editorial judgments, not empirically validated. Hashes identify the repository's hashed content, not necessarily every editorial annotation: A03's hash is unchanged although its distractor notes changed. Rendered the three relevant archived SVGs and compared them with their specifications and descriptions. Did not test application/PDF rendering or screen-reader delivery.

### A03 — PASS — key C
Hash: `4a64e143a1ebc8db7d3485e8d1593038ba55100b43e9dc6b9ffd14d1874155fa`

Chain rule gives \(6x^2\cos(2x^3)\). A differentiates the inner expression as 2; B retains sine; D uses \(3x\) for the derivative of \(x^3\). Each produces its stated option and represents a recognizable error. Both A2 objections to the A and D notes are fixed; student notation and frozen slot fit are sound.

### A05 — REVISE — key A
Hash: `a29aed7108805576076db1f306ebbba30ae1b444bad76dd174e08a96bcb31514`

Secant slope is \((2-(-2))/4=1\), and \(3c^2-3=1\) gives \(c=\pm2/\sqrt3\), both interior, so the count is 2. B counts the three zeros of the function. C gives \(f'(2)-1=8\), D gives \(f'(2)=9\); these reproduce the notes numerically, resolving A2's false arithmetic. But C and D report slope quantities as counts of points, yielding 8 and 9 for a clearly stated cubic; these are very weak distractors for the requested MVT count. Replace them with credible counting misconceptions. The plot, equation, endpoint/extrema description, notation and frozen slot otherwise agree.

### A10 — PASS — key C
Hash: `3d22a33358e305cd17a391304ad6d4f72bc753e257a93b8f3e83cb6acc58821a`

The line runs from \((0,1)\) to \((4,9)\); area is \(4(1+9)/2=20\) and average is 5. A reports the left x-coordinate 0; B reports slope 2; D reports right height 9. The revised notes reproduce all three options and repair A2's incorrect arithmetic; A is a weak but recognizable coordinate/height confusion. Rendered plot, accessible endpoint description, stem notation, and frozen slot fit.

### A11 — PASS — key D
Hash: `46c1b46a0bc9acab56eed2c3690b9487838d002bba6a1338b4dbec27880fa187`

Both bounds tend to 1, so the right-hand limit is 1. A rounds \(\cos(\pi/4)=\sqrt2/2\) to 0.71; B rounds \(3\sqrt3/(2\pi)\) to 0.83; C rounds \(2\sqrt2/\pi\) to 0.9. These are recognizable fixed-point-for-limit errors, though approximations are not needed to solve the calculator-off item. The A2 false universal inequality is repaired by restricting it to sufficiently small positive x; notation and slot fit.

### A14 — PASS — key C
Hash: `eaf32d4f409717365462c9e557494f7d770714799fa780a9be3c7b267b837041`

For \(p\ne1\), the endpoint expression is \((1-a^{1-p})/(1-p)\); it has a finite limit exactly for \(p<1\). At \(p=1\), \(-\ln a\) diverges. A applies the infinity-endpoint criterion \(p>1\); B reverses the criterion and wrongly includes the boundary; D correctly identifies the side but includes the divergent boundary. A2's contradictory B note is corrected; student notation and slot fit.

### A15 — PASS — key B
Hash: `bf027924159e95ceea6d4722e6cb96d1fb988b4bdc3f888663889b71308b55f0`

\(f'=3x^2-48=3(x-4)(x+4)\), so the positive root is 4. A selects the negative root −4, C reports \(x^2=16\) as x, D subtracts 3 from 48 and then also fails to take a square root, producing 45. D is a weak two-error distractor but its derivation is explicit. The solution now uses the actual polynomial and answer, fixing A2; notation and frozen slot fit.

### A16 — REVISE — key B
Hash: `4bcf63d2cb7980d94d0040e4953a8f810a3e35b0bbd826dc59b5d2f127980bf8`

Near \((0,2)\), \(f(x)=\sqrt{4-x^2}\), so \(f'(0)=0\) and \(f''(0)=-1/2\): a local maximum. A assigns a positive second derivative and hence a minimum, C incorrectly assumes the second derivative is zero, and D incorrectly makes the slope undefined; all are distinct. A2's objection persists: the A note says the relation between positive second derivative and local minimum is reversed, but that relation is correct. Explain instead that A assigns the wrong second-derivative sign. Student-facing math is delimited, but the solution and second method use undelimited mathematical text; the latter includes literal parentheses around LaTeX, a readability concern in rendered explanations. Slot fits.

### A18 — PASS — key C
Hash: `3cea899293fa917efed45e965fb226e346fcef9f8a15f21db481c91d8daf781d`

For C, \(f'(x)=(x+1)^2(x-2)/3\): negative on both sides of −1, zero at −1 and 2, then positive after 2. B has the opposite signs; A has a maximum at −1 and is positive before −1; D has a minimum at −1 and increases after it. Their rationales match. The literal student-facing shared paragraph explicitly says **all four** graph alternatives have a horizontal tangent at \(x=-1\), and its parameter binding resolves to the same text; this addresses A2's placeholder and missing-access-information concerns for readers who receive the paragraph plus the long description. The description itself still omits B/C's flat tangents, so it is not fully standalone; including that detail in the description as well would be a useful accessibility improvement. Table and alternative descriptions distinguish C, and the plotted curves agree with the descriptions. Subject to the stated rendering/screen-reader limitation, notation and slot fit.

### A25 — PASS — key D
Hash: `e8780733cb98303d7276625c42546b8127ab10943eaa6b69ac3b4187c7f4efd5`

The literal visible stem specifies parameter \(t=1\), matching the table, alt text and binding; A2's placeholder is fixed. \(d^2y/dx^2=(x'y''-y'x'')/(x')^3=(10-3)/8=7/8=0.875\). A reverses numerator, −7/8; B retains only the negative product, −3/8; C keeps only \(y''\) over the cubed denominator, 5/8. These reproduce the revised notes; B/C are partial-formula errors and weaker than a complete quotient-rule misconception, but no longer require the unexplained absolute value identified in A2. Table labels, exact terminating decimals, notation and slot fit.

### A26 — PASS — key A
Hash: `796df5cd2db468d8b9d8dfdec26ffffdecbfca7b54a8197840ff356f8385a1b4`

Integration by parts gives \([x\ln x-x]_2^7=7\ln7-2\ln2-5\), so \(k=-5\). B omits the remaining integral, giving 0; C keeps only the positive lower-endpoint contribution +2; D adds endpoint magnitudes 7+2=9. The new options and notes replace A2's arbitrary repeated additions with reproducible endpoint/parts errors. D is a weak sign-error combination but is arithmetically coherent; notation and slot fit.

### A27 — REVISE — key B as intended
Hash: `a6b790e3f94d20c0df1183175e9661a960e2a22be3d96f539106b8323a6a92a2`

The series is \(\sin(\pi/6)=1/2\). The solution intends \(3+4(1/2)=5\). However the literal stem asks “What is \(3+4\) times the sum of the series”; the displayed expression \(3+4\) is the quantity multiplied by the sum, naturally giving \((3+4)(1/2)=7/2\), absent from the choices. Make the intended operation explicit, e.g. “What is 3 plus 4 times the sum ...?” or show \(3+4\sum\cdots\); update the binding and task as well. Under the intended expression A reverses all signs to get \(3+4(-1/2)=1\), C substitutes sine's maximum 1 to get 7, and D uses cosecant 2 to get 11. These reproduce the notes and are exact, addressing A2's rounding/exactness objection; C/D are weaker than standard angle-value errors but recognizable. The frozen slot fits the intended sine-series recognition task.
