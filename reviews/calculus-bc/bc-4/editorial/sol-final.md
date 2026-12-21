# BC-4 FRQ A01 final keyed adjudication

All three parts clear keyed review at `8919ad5930afc03664f6d4f2c8e3442cb870538f`. Classify (a), (b) and (c) as `item-revised` against `bca6ce7bf9637773b01a2a3456a74e4f95b81329`. Fresh blind solves and scoring are pending for all three final hashes.

Reviewed offline on 2026-12-22 by GPT-6.2 Sol (`gpt-6.2-sol`, line `gpt-sol`, provider family `openai`), independent of the recorded author and original dissenting line. The blueprint is `bc-2027-r1` and the ledger uses `bc-checks/3`. This was a keyed review with access to the solutions, rubrics and old seals.

## Canonical hashes and original dissent

| Part | Old canonical hash (`supersedes_hash`) | Final canonical hash (`item_hash`) | Outcome | `superseded_dissenting_lines` |
|---|---|---|---|---|
| a | `ac1a2c86d39dc57b2aff3e249ba1b5fe9ec8245b37a0abebfe825e677de21c21` | `c04bec32253e2f33242090bc55e735589cf1cca3e2051e8dd0b0c4d93dda05a1` | `item-revised` | `[]` |
| b | `1113ff2369094ca1b5e2024b6200e410880b3ebb6e5c296fd8c790deb8d06244` | `1fc250206e2e882fe05741fc31620e85b6cae4affe5831d451198e18da2cc790` | `item-revised` | `[gpt-terra]` |
| c | `6c18e70bfc331ffbaab53b9ef478ec0d230cd9d83c017a2120d24fe667f70c45` | `62735f8d3a8380f8f9e39a7db485ddd10c807606bae48eea6ada940f4733e109` | `item-revised` | `[]` |

I recomputed the canonical part hashes from the Git item and SVG bytes. The old hashes match the draft export `orig-draft.yaml` and the sealed baseline evidence. The final hashes match `final9.yaml`. All three parts receive new hashes because the canonical payload includes the shared SVG digest as well as each part's rubric. Against the sealed baseline, the item replaces the linear–parabolic region and all three audited answers, adds an explicit numerical crossing task in (a), and changes the cross sections from squares to hypotenuse-defined isosceles right triangles in (c).

Since the prior keyed review at `12c76a0f65d1b8b76ca5d9039ba395cc7700b255`, the item changes are confined to the shared figure layout (scale, horizontal window and label positions), a2 calculator-crossing evidence and b2 premature-rounding calibration. The focused test also adds coverage for those scoring changes.

The historical author is Luna (`gpt-6-luna`). The baseline seals dated 2026-12-22 match the Git answer tables of Astra (`gpt-6.3-astra`, `gpt-astra`, SHA-256 `eea9434a28843203b3922cd5102d604fe99a4a712a8a8356a69fa6f4d8df191e`) and Terra (`gpt-6.1-terra`, `gpt-terra`, SHA-256 `18f1604a6513390b9d0403c3b3f22e90f0f7b90cb406ae49a01219dd9fa77b79`). All three historical identities are OpenAI. Both solvers earned all points on the original (a) and (c), with exact values $4/3$ and $16/15$. For original (b), Terra gave the correct washer setup and antiderivative, then reported $128\pi/15\approx26.808$. Evaluating at the bounds gives $\pi(32/3-32/5)=64\pi/15\approx13.404$, which agrees with Astra and the machine check. Astra's scoring of Terra correctly awards b1 and b3 and denies b2. The baseline ledger still sets (b) to `agree` with no adjudication. I reproduced its two `ledger solve` findings. Astra is the sole blind agreement on that old (b) hash, so the old evidence is insufficient for a formal `solver-error` outcome. Preserve the old seals and scores in Git history and carry Terra's dissent on (b) alone.

## Mathematics and credit

Let $f(x)=x+1.5$, $g(x)=x^5+0.35\sin x$ in radians, and $d=f-g$. On $[0,1]$, $g(x)\le x+0.35<f(x)$. For $x\ge1$, $d'(x)\le1-5+0.35<0$. The sign change on $(1,1.25)$ gives the unique positive intersection at $b=1.18766582198087863655\ldots$, $y=2.68766582198087863655\ldots$. Over the shaded region $f\ge g\ge0$.

| Part | Independently evaluated reference | Three-decimal credit | Rounding margin |
|---|---|---|---:|
| a | $\int_0^b d\,dx=1.79986228306196919\ldots$ square units | 1.800 rounded or 1.799 truncated | 0.137716938 |
| b | $\pi\int_0^b(f^2-g^2)\,dx=13.87420741048404512\ldots$ cubic units | 13.874 rounded or truncated | 0.207410484 |
| c | $\int_0^b d^2/4\,dx=0.73128837516002169\ldots$ cubic units | 0.731 rounded or truncated | 0.211624840 |

The margin is the distance of 1,000 times the reference from the nearest multiple of 0.5. Each exceeds 0.05. Under BC-A4 and BC-A5, the evaluation points also accept a longer decimal beginning 1.799, 13.874 or 0.731 respectively, or an equivalent exact evaluated value with that point's required work.

- **(a), 3 points.** a1 earns for the full upper-minus-lower integral or an equivalent setup. a2 requires a1, calculator crossing evidence and a correct evaluation. Using only the figure estimate $b=1.19$ gives $1.7998374794\ldots$. The revised criterion denies a2 for this response even if the final rounded or truncated area is accepted numerically. The published non-earning example also gives an incorrect area, so I checked the numerically correct graph-only response directly against the criterion. A solver may show the calculator's displayed result and retain all available digits, or show an equivalent root command and result. The example's extra digits illustrate the reference. An exact evaluated area still requires the crossing evidence, and a setup alone earns a1 only. a3 awards square units with arithmetic follow-through.
- **(b), 3 points.** b1 earns for washers with outer radius $f$ and inner radius $g$, a full disk difference, or equivalent horizontal shells. Since $g$ increases on $[0,b]$, the shell at height $y$ has radius $y$ and width $g^{-1}(y)-\max(0,y-1.5)$ for $0\le y\le b+1.5$. b2 requires a valid setup and evaluation. The unscaled washer integral is $4.41629738172148\ldots$. Rounding it to 4.416 first gives $4.416\pi=13.87327315825\ldots$, which reports as 13.873 and loses b2. The calibration now records and tests that result. Rounding the two disk volumes before subtraction gives 13.875, and rounding $\pi$ to 3.142 gives 13.876. Those values also fail under the evaluation criterion. b3 awards cubic units with arithmetic follow-through.
- **(c), 3 points.** c1 earns for integrating $d^2/4$ over the full base, including equivalent forms. c2 requires c1 and correct evaluation. Multiplying by the shape factor after rounding the unscaled integral to 2.925 still yields an accepted 0.731. c3 earns for explaining that the gap is the hypotenuse, each leg is $d/\sqrt2$, and integrating the resulting area $d^2/4$ gives volume. Follow-through applies to a consistently carried earlier error. Treating the sections as squares fails the geometry. Each part can be solved from the shared stimulus with the other parts covered.

## Graph, accessibility, calculator and time

The regenerated SVG is 331 × 450 px, down from 411 × 640 px. Scale changes from 150 to 100 px per unit and the right edge of the $x$-window moves from 2 to 2.35 to fit the repositioned labels. Grid spacing is 0.25 units. Both functions run from $x=0$ to 1.25. I rendered the pinned SVG and inspected the curve labels, axis labels, intercepts and hatched region. The labels and curves fit inside the frame. The hatch ends at the correct crossing, with no point label supplying its value.

The short alt text names the equations and shaded span. The long description gives the upper, lower and left boundaries, the curve endpoints and an approximate crossing $(1.19,2.69)$. This matches the graph, including $g(1.25)\approx3.38$. The renderer exposes alt text on the image and the description in a keyboard-focusable disclosure. I extracted page 2 of the final A4 and Letter question booklets and checked the labels, all three prompts and the instruction to use a separate response page for each part. Each final question booklet is three pages and byte-identical to its `full8` counterpart inspected by Luna (`gpt-6-luna`, OpenAI) on 2026-12-22. The print PDFs are untagged. This check covers the digital text equivalent and print layout, with live assistive-technology and physical-printer testing outside the evidence.

I independently used high-precision decimal bisection with Taylor-series trigonometry and integrated the expanded expressions by antiderivative. The archive's focused test suite passed all 12 cases after I verified its sources against the pin. It compares bisection with Newton and Gauss–Kronrod with composite Simpson, checks the figure and rubric bindings, and rejects mutations that remove a2 evidence or b2 calibration. The prior `sol-numerical.md` engine replay found both crossing coordinates and all three integrals. The calculator display of $b$, `1.18766582198`, preserves each accepted three-place result. Supplied logs `num7.log` and `ui7.log` record 62 Vitest passes and three standalone Chromium calculator passes across BC-2 through BC-4. The final `num9.log` and `ui9.log` repeat those pass counts. The calculator path and fixtures are identical across the last Git delta. The browser suite verifies crossing coordinates and enters the authored integration bound separately.

Nine points fit the frozen graphical, AB-common area/volume slot and its `[5, 1, 1, 2]` practice allocation. The radians intersection and numerical definite integrals are ordinary calculator operations. The planned allocation is 270 seconds per part, 810 seconds total within the 900-second question allowance, with one response page per part. The rubric and calculation fit those budgets on editorial inspection. The protocol flags a solve over 405 seconds for any of these parts. Historic Astra/Terra times of 6/4, 5/4 and 5/4 seconds apply to the old version. Browser runtimes measure replay. Final blind pacing remains pending.

## Duplicate and clue disposition

I reran the repository duplicate and leak comparisons on verified Form 1–4 sources. Across 168 MCQs and 89 FRQ parts, they flagged zero pairs at 0.50 and no authored skeleton strings repeated. None of the 26 token clue candidates involves A01. A separate student-visible exact-string search found the approximate `1.19` only in A01 and found no appearances of the precise crossing or the accepted decimal keys. I checked the nearest problem structures by hand.

| Part | Cross-form duplicates and within-form clues |
|---|---|
| a | Clear. BC-1 MCQ A25 uses horizontal inverse boundaries, BC-2 FRQ B01(a) has a parabolic gap with exact area $32/3$, and BC-3 MCQ B07 uses a split trigonometric area. Their setups and values do not transfer. The only local shortcut was the shared $1.19$ estimate, now addressed by a2. |
| b | Clear. BC-1 MCQ B09 rotates around a shifted axis, BC-2 FRQ B01(b) uses different radii and bounds with value $256\pi/5$, and BC-3 MCQ A03 uses disks about the $y$-axis. A01(a) evaluates a gap and A01(c) squares a gap. Neither supplies the washer difference or its value. |
| c | Clear. BC-2 MCQ A23 uses square sections over different boundaries. BC-4 MCQ B13 is a local method cue through its squared gap, but uses a semicircle diameter, factor $\pi/8$ and logarithmic boundaries. It gives neither the triangle conversion and factor $1/4$ nor the volume here. |

The duplicate review covers Forms 1–4. Drills, guides and Form 5 were outside this review.

## Pending blind evidence

Under `bc-checks/3`, each final part needs two agreeing, distinct registered nonauthor lines that have not seen the old key and receive only the current student view. Record the final hash, seal the responses before scoring, and apply the rubric through a scorer whose line differs from the author and the solver being scored. Same-provider lines are allowed under this ledger and can share correlated errors. The old seals establish history and dissent. This keyed adjudication, earlier keyed reviews, numerical checks and browser replays supply no current blind line.
