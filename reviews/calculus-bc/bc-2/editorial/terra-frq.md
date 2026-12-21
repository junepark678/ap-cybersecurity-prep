# BC-2 FRQ editorial review — archive 14980c36

**Disposition: revise before publication.** Independent model editorial review, not a blind solve. The six worked mathematical answers are generally correct, but the problems below affect scoring, clues, or student interpretation. The MCQ-A23/FRQ-B01a overlap is already assigned to the MCQ revision; conclusions below apply to the archived state, not that unreviewed revision.

## Material findings

1. **B03a, a1/a2: a valid integration-by-parts choice is expressly rejected.** The negative example takes \(u=x^{-2},dv=\ln x\,dx\), although \(v=x\ln x-x\) is elementary. It gives \(I=(\ln x-1)/x+2I-2\int x^{-2}dx\), which solves to \(I=-(\ln x+1)/x+C\). a1 accepts an equivalent valid choice but the example calls this choice invalid; a2 then requires the specific preferred intermediate expression. Accept a coherent alternate derivation, or narrow the claim to an inefficient choice without declaring it invalid.
2. **B01a/b: unrequested method restrictions and duplicate points.** Horizontal slices give \(\int_0^4 2\sqrt y\,dy=32/3\); shells give \(2\pi\int_0^4 y(2\sqrt y)dy=256\pi/5\). Neither task requires vertical slices/washers, yet a1/a2 and b1 insist on those methods. a1 and a2 also award the same correct setup twice, and b2/b3 both reward the same coefficient. Explicitly allow mathematically valid alternatives and distinguish the evidence for each point within the frozen point structure.
3. **B03c discloses the central conclusion of b and offers a method its rubric does not accept.** c calls the original integral “a convergent integral,” while b asks whether it converges. It also invites a “comparison or antiderivative limit,” but c1 requires the precise \(\ln b\) antiderivative evaluation and c2 requires that specific limit. A valid comparison proof can establish divergence without those steps. Remove the giveaway and score an appropriate comparison argument or change the requested method.
4. **B02a/d: figure and stem leak and presentation.** Its long description enumerates slopes down above 20, flat at 20, up below 20, directly supplying all observations needed for a's decrease and stable equilibrium. The shared stem gives room temperature 20; d asks the long-term temperature, which a's stable equilibrium and the stem essentially supply. This meets the F10 accessibility-text and obvious-constant concerns even though the description accurately describes the field. Resolve the task/design tension without withholding meaningful accessibility information. The plotted field spans 18–22 while the initial point is 80; therefore the figure cannot show the initial trajectory or support a general visual inference above 22 without the equation. Additionally, “A propagation tank ... is kept at a constant room temperature of 20” grammatically says the tank is held at 20, contradicting the subsequent cooling from 80. Say the *room* is kept at 20.
5. **B02c: accepted method conflicts with required points and task.** c1 requires explicit separation, c2 requires c1, but the listed shifted-exponential-recognition method can solve the IVP correctly without separation. c4 further requires connecting the formula to both the equation and initial condition, although the prompt asks only to solve. Accept supported nonseparation work and/or make the requested verification explicit. In b1 the earning example has no units even though the criterion requires a slope “in degrees Celsius per hour”; the question requests an equation, not units for a separate slope.
6. **B01a/c and A02b/c/d: within-question scaffolding.** B01c supplies \(h(x)=4-x^2\), the integrand needed in a, and the B01 figure descriptions explicitly supply both intersection coordinates. These provide setup work, though not the numerical area. In A02 the definition of \(A\) over all \([0,\pi]\) is geometrically meaningful as a cumulative nonnegative area, but the displayed b/c formula applies only up to \(\pi/2\); beyond it \(A\) is constant, not a signed integral. State this distinction in the solution if presenting the rate formula as general. The A02 polar long description says \(r>0\), a component of d's reasoning, but does not give the decreasing-radius conclusion. B01 intersection disclosure and A02 positive-radius text are accurate graphical descriptions, not complete keyed answers; judge their scaffolding explicitly.

## Keyed part review

For each part, the hash below is copied exactly from the supplied `written.yaml` and identifies the reviewed part. Point evidence names the point IDs and covers the intended scoring and dependencies. Unless noted above or below, earning and non-earning examples are mathematically consistent as illustrations of their individual point; standalone fragments in dependent-point examples must be read with their required prior work. `follows` points should be assessed against the student's prior work, not treated as requiring a correct earlier answer.


- **bc-2-frq-a-q01/a** — `ddb50e7ffed878fbe455e71e62add435c0492d762a111435e8af759dd0357f0b`. 2(8+13.438+18.524+22.992)=125.908 kg. a1 weights the four left rates; a2 gives value and mass units. Negative examples omit width/use rate units.

- **bc-2-frq-a-q01/b** — `5f0122815e145f5c8d536596ea621af19e5e6b6e8831b58796e7fc88e280cbf4`. Integral = 128+12(1−cos 2)=144.993762… kg. b1 setup; b2 requires b1 and rounded 144.994 or accepted truncation 144.993; b3 follows b2 for kg. The premature 144.992 example is correctly rejected.

- **bc-2-frq-a-q01/c** — `ba11584e5db5a72e3005bd815a23c754465dcea886c140fd159dde4f64e6035b`. At t=4 the instantaneous inflow is about 18.524 kg/min. c1 instant, c2 magnitude, direction, units; interval/amount examples correctly fail.

- **bc-2-frq-a-q01/d** — `7f84d96e7500133d3dde602ba45b3a240d7ba4e8b83c08478569468295131bfe`. M′(3)=2+0.75 cos(0.75)=2.548766… >0 kg/min². d1 sign and value, d2 follows for units; a positive rate alone is insufficient.

- **bc-2-frq-a-q02/a** — `fbe7e5a797dd86bcd9d8c3e12451691d186dab235098fdc9bf5711016fdb4e6f`. Half the integral of (2+cos θ)²−4 on [0,π/2] is 2+π/8=2.392699… cm². a1 setup, a2 intersection, a3 requires a1; 3π/2 is the lower intersection.

- **bc-2-frq-a-q02/b** — `d9ce0225042e3132124dff75d72c514bda9c25cc2643aeef5f46a0fc1fe3f3dd`. 0.4/2·[(2+√2/2)²−4]=0.665685… cm²/s. b1 chain rule, b2 requires b1, value and units. Examples correctly test half factor and time unit.

- **bc-2-frq-a-q02/c** — `444620e9d13cc6fab87956ff3dc0807138f671b5a4acb8e70610e654a5b74827`. Q′(π/3)=−0.4(2+1/2)(√3/2)=−√3/2, so the time rate decreases. c1 derivative sign and c2 requires it; the 0.45 negative example is Q itself.

- **bc-2-frq-a-q02/d** — `ef02faf2c8889a00ee7b8376dd5976d2d06993330a4a5149b9b7f1b80e100709`. r>0 and dr/dθ=−sin θ<0 on (0,π), so distance decreases. d1 monotonicity, d2 requires it and positivity; endpoint or positive radius alone is insufficient.

- **bc-2-frq-b-q01/a** — `8b1e64d4e790ec41fa04313fc15584b2ab30734bd0998e772f41e981c18b2cda`. Area is 32/3. a1/a2 both require essentially the same top-minus-bottom setup, a2 follows a1, a3 follows a2 for value. See alternate-method and scaffold findings.

- **bc-2-frq-b-q01/b** — `ca8f97fcb500a91474d779703d06969b224403c3895bb4adc154cec2f1d1abd5`. Washers give π∫[−2,2](16−x⁴)dx=256π/5. b1 washer radii, b2 follows for integral, b3 follows for coefficient; see shell and repeated-credit findings. b3 explicitly awards coefficient alone although the task requests the volume.

- **bc-2-frq-b-q01/c** — `ac87118f4a6b17db2eb20425324b53c0dd57356722745d2e4178603b133201fd`. Polynomial h is continuous; h(−2)=0<2<4=h(0), so IVT yields c∈(−2,0), in fact c=−√2. c1 continuity, c2 bracketing, c3 requires c1. c3 does not require c2 although both hypotheses are needed for IVT: consider making the dependency reflect both or require the missing hypothesis in c3.

- **bc-2-frq-b-q02/a** — `e56fb35a9d6fd2d8af6a615c2759efd2dd4a59cb21aa8e4f3af593bf1937026f`. For T>20 slopes are negative; T=20 is attracting from both sides. a1 decrease, a2 equilibrium and stability. The answer is embedded in the accessible field description; see finding.

- **bc-2-frq-b-q02/b** — `834848bf0c157dbfba90a9c637014576927cd4476d467faf0e8ad05c63af4f0f`. T′(0)=−6; tangent T=80−6t. b1 computes slope, b2 line; the positive and negative examples have correct arithmetic. The b1 units inconsistency is noted above.

- **bc-2-frq-b-q02/c** — `05e30f91e68111452b7c6b87d208df45531979b34155e182a316ab7dffaa9b95`. Separate to ln|T−20|=−t/10+C; initial difference 60 gives T=20+60e^(−t/10). c1 separation, c2 requires c1, c3 follows c2 for initial constant, c4 follows c3 for validation. See method and verification finding.

- **bc-2-frq-b-q02/d** — `158db98c6ecc3657d258265c3d8149275cf5edd674d5081cb9fdbe7e1238e9ca`. The exponential tends to zero, so T→20 °C. d1 distinguishes temperature from the temperature difference; the equilibrium and room constant disclose the answer as noted.

- **bc-2-frq-b-q03/a** — `fb340b5a82d43971951ab7caf0bb9672ce818adcbe9f351863a46cb0ea07f092`. Parts produce −(ln x+1)/x+C, verified by differentiating. a1 setup, a2 requires a1 for parts identity, a3 follows a2 for antiderivative. The rejected alternative is in fact valid; see finding 1.

- **bc-2-frq-b-q03/b** — `d6b95693823c29dd3dc9d53f2232143f62400fb97bea2e85b6a43a9fd7a04d7d`. The truncated value is 1−(ln b+1)/b→1, so it converges. b1 limit, b2 requires b1 for endpoint evaluation, b3 follows b2 for limit and conclusion. c reveals convergence.

- **bc-2-frq-b-q03/c** — `28f8ac7851297dd1928709d3eedf678a70d591f3f727e5c5f1ac5d830d39a51d`. ∫₁ᵇdx/x=ln b→∞, contrasting with value 1 in b. c1 evaluation, c2 requires c1 for divergence and contrast, c3 follows c2 for consistent notation. A comparison argument is offered but excluded by this rubric; see finding.

- **bc-2-frq-b-q04/a** — `640b84cb6c67f39cdd38b8097ed26344fc944838136a95ea4986699437056ef7`. P₃=1+x+x²/2+x³/6. a1 factorial mapping, a2 follows a1 for table substitution, a3 follows a2 for finite polynomial; the ellipsis example is an infinite series.

- **bc-2-frq-b-q04/b** — `aff54ab130455ea1c7ca60662394320c5835d100e48974d9b83db93282441b22`. On [0,1/2], |f⁽⁴⁾|=eᵗ≤e^(1/2)<2; remainder ≤2(1/2)^4/4!=1/192. b1 derivative bound, b2 requires b1 for remainder. Wrong-power example yields 1/24 and is correctly rejected.

- **bc-2-frq-b-q04/c** — `68717fbbdce0b67222ccde2abd4ffb8b7958889e70d084ec2d93aabbdfbcbae3`. At −1 the series is Σ(−1)^n/n!=e^(−1); remainder ≤1/(n+1)!→0. c1 series, c2 equality justification; alternating convergence alone does not establish the sum.

- **bc-2-frq-b-q04/d** — `066bdabb5e5106a6f923c8562a5d76fba1368c49910411789f0d40195e6e21bb`. For x≠0 successive absolute ratio |x|/(n+1)→0; the center converges directly. Interval all real numbers, no finite endpoints. d1 convergence argument, d2 endpoint explanation; infinity is not an endpoint input.

## Coverage, figures and limitations

Frozen `blueprints/calculus-bc/bc-2.yaml` specifies the same six themes, scopes, 22 part strands, calculator classes, 54 point IDs and allotted seconds as the item slots. Polar, integration by parts/improper integrals and Taylor/Lagrange content are BC; the remaining items are AB-common. Each item has 810 seconds (13.5 minutes), totaling 27 minutes for A and 54 minutes for B, within the nominal 30/60 minute sections. These are planned times, not measured student timing; A02 and B03 require multiple independent justifications and deserve a timed human trial.

Reviewed all three figure specifications and their accessibility descriptions: A02 is the positive-radius curve against the r=2 grid circle; B01 correctly shades between y=4 and y=x² from −2 to 2; B02 slope signs match −(T−20)/10 on the displayed 18–22 window. Descriptions were checked as text against their corresponding tasks; no visual rendering or screen-reader test was performed. B01's marked intersections disclose setup, and B02's directional description supplies a's core answer as detailed above.

BC-1 comparison: its calculator accumulation uses net inflow/outflow and optimization, whereas A01 here uses a tabulated left sum and one inflow model; its calculator BC task is parametric motion rather than polar area; B01's region/revolution differs from the derivative-graph question; B02 shares an exponential differential-equation/limit arc with BC-1 B03 but changes the equation, field, AB scope, and requested techniques; B03 uses integration by parts and improper integrals; B04 uses the exponential table and Lagrange rather than BC-1's arctangent-derived series. Similar generic calculus operations do not by themselves establish a duplicate.

Clue review identified the explicit B01c integrand, B03c convergence statement, B02 field/ambient clues, and the already assigned MCQ-A23 overlap. It did not run `apcy dupes` or exhaustively adjudicate its generated leak-candidate list, nor systematically compare every numerical answer to every other item stem and figure text; a complete F10 form-wide screen remains necessary. Hashes are copied from the supplied manifest, not independently recomputed. No repository or remote files were modified.
