# SAT 3 keyed adjudication

I reviewed the three revision 1 item YAMLs offline against their full stems, options, keys, and rationales. All four stored answer files matched the SHA-256 in their seals and the corresponding comparison entries. Both solvers selected the keyed answer on every item. The Astra flags are recorded below. Terra reported no issues.

| Module | Solver line | Verified answers.yaml SHA-256 |
| --- | --- | --- |
| r1 | gpt-astra (gpt-6.3-astra) | `eb94e6bb29df640ff8e7ac52df08a2a6aff30b10de4d0e8603ca41d9298f10ec` |
| r1 | gpt-terra (gpt-6.1-terra) | `3f7c8445ad5c96a61c725fab7c84a14d5159a5d279c9eed4d13e0a6c259c0a64` |
| r2-lower | gpt-astra (gpt-6.3-astra) | `67992035659324ad52e536f23ef94c8a3490a57924da9700f202b1d2cd6e8a05` |
| r2-lower | gpt-terra (gpt-6.1-terra) | `f423723c40d6cd7a1709b00408c23d7f882c8b03d5e498afcb3796070582859b` |

The source records, comparisons, and seals agree on the module source digests. The r1 digest is `62a1d66d5fcc89f32cf264300c54312b08d4a11283442ce128d27f3de53e7079` (source revision `999568c557bf8e90b1b38de1af62fa5aceadd158`). The r2-lower digest is `078af8ce9e4e4862a6785ddf3635c54aad3d7148101eb32b8fa2f2fb75c28a08` (source revision `4df44c0b0428215842d737c0a7d43b4a97e3f971`). The comparison item hashes and local YAML byte digests below identify their respective records.

## sat-3-r1-q05 — Retain C

Comparison item hash `e3477af18a0114fd8b3c8c58e88a68047baefb3cae9acdd0923fde29aa14b640`. YAML SHA-256 `294734951dadcb51531e912683be5ed5cdb9148c4316dbb622f9e9cc2406be29`.

Astra selected C and flagged a thin emotional link (r1 answers.yaml lines 35–41). Terra selected C with no flag (lines 35–41). The repeated image of the hands connects ordinary work before dawn with sorting returned family letters after the bakery closes. The delayed disclosure gives that change emotional weight, even though the synopsis leaves the baker’s feelings implicit. That makes C a defensible retrospective inference. A invents a lifelong preference, B invents the letters’ contents, and D invents a cause for the closure.

## sat-3-r1-q06 — Revise stem and rationale, keeping A as the intended key

Comparison item hash `bf67a53bf2d82a9d956ef0105e0079fcdb7d4b88e7856853d127faea8f9be9c8`. YAML SHA-256 `689b17d672ffdad791b9e9551826029c674bf6808e337060268b809dade2f767`.

Astra selected A and flagged D as capturing the explicit closing contrast (r1 answers.yaml lines 42–48). Terra selected A with no flag (lines 42–48). A explains how the examples support the opening claim that quiet streets can still be occupied. B contradicts the intermittent sound and C invents a response to traffic. D is a substantive competitor under the broad stem because the closing sentence uses the sounds from both examples as the basis for the traffic comparison. The rationale itself credits that function before faulting D for omitting the opening claim. A remains the stronger account of the essay’s overall purpose. Ask how the examples support the opening claim, and explain that D describes the closing comparison while leaving the opening claim unanswered.

## sat-3-r2-lower-q14 — Retain D

Comparison item hash `0f26c42c96cd644f50e42f5e70dcc90fd86e74da78420d50018e520c5e758f21`. YAML SHA-256 `2e9b2ff8ea184fd5a9f328c2474be87ac90c21a79f2636fccdd7f4e4d68dab87`.

Astra selected D and flagged A and B as plausible given the field caveat (r2-lower answers.yaml lines 98–104). Terra selected D with no flag (lines 98–104). D captures the observed warm-versus-cool difference and explicitly limits the inference by leaving field performance open. A correctly notes the soil control, but its soil-effect hypothesis has no tested comparison. B extrapolates to outdoor conditions from a caveat about field variability. C proposes a difference in moisture even though the jars received equal amounts. Read in the scope of the test, D’s claim concerns softening in the tested conditions, with no claim about complete breakdown or outdoor rates. A and B remain weaker possibilities under the stem’s evidence requirement.

Signed by gpt-6.2-sol on 2026-12-24 (Asia/Seoul). Prior editorial exposure is possible. Independent keyed review with zero solve credit.
