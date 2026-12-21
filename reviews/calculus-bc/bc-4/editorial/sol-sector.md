# BC-4 A21 and B04(a) keyed adjudication

Both Luna replacements clear keyed review with the outcome `item-revised`. Carry the original dissenting line `[gpt-terra]` for A21 and an explicit empty list for B04(a). Fresh blind evidence is pending for both replacement hashes.

Reviewed offline on 2026-12-22 by GPT-6.2 Sol (`gpt-6.2-sol`, registered line `gpt-sol`, family `openai`) under blueprint `bc-2027-r1` and ledger protocol `bc-checks/3`. GPT-6 Luna (`gpt-6-luna`, family `openai`) authored the original drafts and both current replacements. Sol revised the superseded items in the work recorded at `62fa135fb43ada79ac22a2c639424767a94cf894` (A21) and `5fd4a229250c8db91c80f099c97de88d30f8d374` (B04). Independence here applies solely to Luna’s replacement changes, which Sol did not author. The superseded versions are documented as history without a claim of independent endorsement. This keyed review had access to the old seals and the new keys and rubrics.

## Pins and recorded outcomes

The baseline Git pin is `14452da9968192252146d7472db3b34ad2b0fb7b`. The reviewed pin is `a3b93c236e16b0d650faa97c8d14385bcfd8e080`, integrating Luna’s A21 commit `280b61c83e3c0ee66ef85820238cd2243c9884e1` and B04(a) commit `39bdd94fb4e700c5e5edef85e3d706bce84d0a49`. I recomputed the 64 canonical hashes at each pin from the Git archives and matched them to `final9.yaml` and `final10.yaml`. Only the two hashes below differ.

| Full ID | Old canonical hash (`supersedes_hash`) | New canonical hash (`item_hash`) | Outcome | `superseded_dissenting_lines` |
|---|---|---|---|---|
| `bc-4-mcq-a-q21` | `35cffe5a47039565f2fa2f1b7404da7cde3a2de9e112ff887f4aa023d00de533` | `ffa486fbf4cb190de540e10c8c558f284e31ad6ab6f0911b210737d92e344abd` | `item-revised` | `[gpt-terra]` |
| `bc-4-frq-b-q04/a` | `150bf261ec6c4f3573f77008bb1ce9443542570273b529e3d1f20dffa4b717ba` | `c54dea5c165dab4409240b67262f6e3072f49128a71baba20de581010f80d50c` | `item-revised` | `[]` |

I verified the baseline answer-table SHA-256 digests against the Git seals dated 2026-12-22. Astra (`gpt-6.3-astra`, `gpt-astra`) has digest `34e7ccd2289588d8ab63e90a0e796ebfcf3196b508c3ee86ecb3fefbbdd3de49`. Terra (`gpt-6.1-terra`, `gpt-terra`) has digest `dd292fe947fe41c685a2b8c811c19d629f9d8cfcd5a2a395cb1309eba6070f39`. Both are OpenAI lines.

- **A21 baseline.** The old bounds were $[-\pi/3,\pi/3]$ for $r=6\cos\theta$. Astra chose C, 10.50, agreeing with the exact check. Terra set up the right integral but kept only the upper sine contribution. The lower sine is negative, so subtracting it contributes another $9\sqrt3/4$. Terra reported $6\pi+9\sqrt3/4$ and chose B, 8.25. The old ledger said `agree` with a null adjudication. I reproduced both `ledger solve` findings. The old exact check and Astra identify the mathematical error. Only Astra agreed in the blind evidence, so the old row lacks the two agreeing lines required for a formal `solver-error` disposition. The new prompt has a new region, coefficient pair, option set and derivation.
- **B04(a) baseline.** Astra and Terra agreed on the derivative formula and polynomial. Terra as scorer awarded Astra a1, a3 and a4, withholding a2. Astra as scorer awarded Terra all four points. Astra’s work stated $f(0)=0$ and evaluated $f^{(n)}(0)/n!=(-1)^{n-1}/n$ for the needed orders in the coefficient calculation. Terra listed the individual center values. I reproduced the baseline `ledger point` finding. This is a rubric application discrepancy with both answer-level `agrees` flags true. Luna’s revised a2 expressly accepts Astra’s route and includes a matching scoring example. The revision also corrects the derivative value in a3’s earning example to 2 and carries it through as $2/3!=1/3$.

## A21 mathematics and options

The rays and first-quadrant condition select $0\le\theta\le\pi/3$, with positive radius out to the arc. The exact area is
$$
\frac12\int_0^{\pi/3}(12\cos\theta)^2\,d\theta
=36\left[\theta+\frac{\sin(2\theta)}2\right]_0^{\pi/3}
=12\pi+9\sqrt3.
$$
The lower endpoint contributes zero. The upper $\sin(2\pi/3)=\sqrt3/2$ gives $a+b=12+9=21$.

As an independent geometric check, $x^2+y^2=12x$ gives center $(6,0)$ and radius 6. The outer endpoints are $(12,0)$ and $(3,3\sqrt3)$. With the center lying on the lower boundary segment, the region splits into a $2\pi/3$ sector at the center and one triangle with vertices at the pole, center and upper endpoint. Their areas are $12\pi$ and $\tfrac12\cdot6\cdot3\sqrt3=9\sqrt3$.

| Option | Value | Check |
|---|---:|---|
| A | 3 | Reversing the upper sine sign yields $12-9$. |
| B | 12 | Dropping the sine contribution leaves the $\pi$ coefficient alone. |
| C | 21 | The exact sum is $12+9$. This is the unique keyed option. |
| D | 45 | Using the whole disk for the sector gives $36+9$. |

The ascending integer options use consistent notation. The first quadrant and named rays locate the region without a diagram, and the prompt identifies the coefficient sum as the answer. The no-calculator Unit 9 slot allows 120 seconds. Setting the bounds, applying power reduction, evaluating at the two endpoints and adding the coefficients fits that allowance on editorial inspection.

## B04(a) mathematics and criteria

The base case is $f'(x)=(1+x)^{-1}$. The chain and power rules multiply the coefficient by $-n$ and change the exponent from $-n$ to $-(n+1)$, proving
$$
f^{(n)}(x)=\frac{(-1)^{n-1}(n-1)!}{(1+x)^n}\quad(n\ge1).
$$
At $x=0$, $f(0)=0$ and the first three derivatives are $1,-1,2$. Dividing by $n!$ gives $1,-1/2,1/3$ and $P_3(x)=x-x^2/2+x^3/3$. Independently, the finite geometric identity for $(1+x)^{-1}$ gives terms $1-x+x^2$ through degree two. Integrating those terms from 0 to $x$ gives the same cubic and zero constant.

| Criterion | Scoring check |
|---|---|
| a1 | Award for the correct general derivative plus a supported pattern. The base case and $-n$ recurrence earn it. A list of derivatives by itself omits the general formula, and a bare formula omits support. |
| a2 | Award for $f(0)=0$ plus evidence of evaluating at the center for orders 1, 2 and 3. Both the explicit values and the displayed coefficient formula earn it. Applying the updated language to the old work as calibration, both Astra and Terra earn a2. A bare correct polynomial, an omitted needed center value or an incorrect third derivative of 1 fails this point. |
| a3 | Award for showing division by the correct factorial, including with a carried value. The new example’s $2/3!=1/3$ earns. A carried $f^{(3)}(0)=1$ with $1/3!=1/6$ loses a2 and can earn a3 with consistent scaling throughout. The non-earning $2/3$ uses the wrong denominator. |
| a4 | Award for correctly attaching the coefficients to the finite powers through degree three, including correctly carried coefficients. The carried cubic coefficient $1/6$ still earns when placed on $x^3$. An ellipsis continuing the series or a coefficient on the wrong power fails. |

The prompt clearly asks for a general formula, reasoning and the cubic with coefficient work. The four points fit one handwritten response page and the 360-second no-calculator Unit 10 allocation on editorial inspection. In the question’s 900-second allowance, planned time is 810 seconds across all three parts. Under the 1.5× pacing rule the thresholds for flagging solves are over 180 seconds for A21 and over 540 seconds for B04(a). The earlier sealed A21 times were 4 seconds each and B04(a) times were 7 and 6 seconds. These are old model times. No student timing or physical printing was measured.

## Readability and Forms 1–4 screening

I regenerated the print source from the pinned archive and found it byte-identical to the supplied `full10/src`. The print evidence matched its supplied SHA-256 inventory. I inspected rasterized A4 and Letter student and review pages. The A21 student item and all four options fit on A4 page 7 and Letter page 10, with the keyed integral legible on review page 3 in both sizes. B04’s shared stem and prompts are on page 5 in both student booklets. The a2 text is complete on review page 4 in both sizes. Letter continues with a3 and a4 on page 5. The dedicated response page is page 14 in both sizes and gives the no-calculator instruction. Both target items have text-only stimuli. The sampled PDFs are untagged. Live assistive-technology and physical print behavior are outside this review.

I reran the repository exam-item screen at 0.50 on the pinned Forms 1–4 sources. It covered 168 MCQs and 89 FRQ parts and reported zero duplicate pairs. The authored-skeleton check found no repeats and none of the 26 within-form token clue candidates involved either target. I also searched student stems, options and figure descriptions for these formulas and values and compared the nearest structures by hand. This supplements the token screen, which skips standalone numeric keys.

- **A21.** Form 1 B11 uses a limacon loop, Form 2 A28 selects a petal integral and Form 2 FRQ A02 sweeps area between two curves with a rotating ray. Form 3 B13 asks for an integral for the common area of two polar curves. Form 4 B10 asks for a polar tangent slope. These share polar notation or an area method without giving the A21 interval and coefficient combination. The radius $12\cos\theta$ and exact coefficient pair give no cross-item clue. The numeric key 21 appeared only in the target among the Form 4 student content screened.
- **B04(a).** Form 1 B13 uses the cubic for $\sin(2x)$ to calculate an actual error. Form 2 FRQ B04(a) uses given derivative-table values for $e^x$ and Form 3 A15 uses $e^{2x}$. Form 3 B04 contains the same logarithm inside a numerical integrand and gives no derivative formula or coefficients. Form 4 B11 matches a quadratic to the cosine graph, and A27 uses the sine series. B04(b) asks for convergence and B04(c) calls for the fourth derivative, with neither supplying the general derivative or the cubic. The new a2 wording is in the scorer material.

The pinned BC-4 item check passed for all 48 records. The A21 exact check returned 21 with both methods in agreement and the B04 focused suite passed all eight cases. Parts B04(b) and (c) were read for clues. Drills, guides and Form 5 were outside the duplicate review.

## Pending blind evidence

The verdicts are keyed adjudications. Before qualification under `bc-checks/3`, each current hash needs two agreeing registered nonauthor lines distinct from each other, with only the current student view and no exposure to the old key. Seal the responses before scoring and use a B04(a) scorer whose line differs from the author and the solver being scored. Same-provider lines are permitted under this protocol and may share correlated errors. The old submissions and scoring remain historical evidence. This review, test output and the old seals contribute no current blind line.
