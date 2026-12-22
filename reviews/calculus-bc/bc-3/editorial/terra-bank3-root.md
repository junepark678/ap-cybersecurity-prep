# ROOM-CLEAN #405 · BC-3 offline keyed root recheck

Reviewer: GPT-6.1 Terra (OpenAI). Compared commit 1ea2ab913def452db08cd4556ccc86f9f36ef0a2 with 80bbcae932a47506536c5abffa5cf0b41d3fa028. The two part-content SHA-256 digests below were independently recomputed from each commit using the repository's `bc_frq.part_hash`; they match the current entries in diff3 and previous entries in diff3c. These are part-content digests, not raw YAML file hashes. Reviewed the named prior Terra and Sol reports and the changed keyed records.

Scope and limits: This is a keyed editorial recheck by a reviewer previously exposed to solutions and rubrics, not a blind student solve or independent scoring approval. Slot fit is a reasoned check against the displayed metadata and prior blueprint review, not a new print or timing trial. The BC-4 comparison is targeted, not an exhaustive semantic screen of the bank or study materials. Prior reports' independent-review and screening limitations still apply.

## bc-3-frq-b-q03/c — PASS

Current digest: 4e24c2fdeddb89cc08be18d15c2561fca05b0128de536515c004941c0a7ec079
Previous digest: 8445ab57554f54f5ce6e39faf06c81e0acdd39da1a654283fc842152b202342b

Item-revised: the prior divergent power integral is replaced by a convergent finite-endpoint improper integral. For a>0, u=√x gives ∫ₐ⁴ dx/[√x(2+√x)] = 2ln4 − 2ln(2+√a), whose limit is 2ln2. Alternatively 0<f(x)≤1/(2√x), and the comparator has finite integral 2 on [0,4]; limit comparison with x^(-1/2) has ratio 1/2. The stated convergence, substitution and comparisons are correct.

Rubric: c1 correctly credits a right-sided truncation or valid comparison setup and rejects ordinary endpoint treatment, a wrong direction, and an unusable convergence comparison. c2 correctly credits the finite evaluated limit or a valid comparison, and rejects incorrect work, an integrable lower bound alone, or unsupported convergence. Its substitution example can earn c2 with the proper improper setup supplied for c1; the transformed lower endpoint 0 denotes the evaluated limit, not a standalone justification for treating the original integrand as continuous. The divergent 1/x comparison alone cannot prove convergence. c3 correctly requires a supported explicit conclusion; a finite limit without a stated conclusion does not earn it. The dependency rules and examples are consistent with these decisions.

The noncalculator Unit 6 improper-integral statement/justification slot, three points, 270 seconds and one page are plausible for either short method; no timed or print trial was performed. Sol's prior recheck correctly identified the previous x^(-3/2) item as a special case of solved BC-4 A14. The replacement is not a pure power in that family: BC-4's p<1 criterion supplies the integrability of x^(-1/2), but the student must still establish an appropriate upper or limit comparison, or carry out the substitution. Thus the previous complete direct specialization is removed, while the transferable criterion and comparison method remain.

## bc-3-frq-b-q04/b — PASS

Current digest: 15e581be4eebe9e47a20fdf105f423ab420bf8b521b14ae15b847dbd726b60ae
Previous digest: b30d41c3eaa411137e3493c99c1c77e331cc3e83fa2053e56c918d46c1bfdfb2

Item-revised: the sole change is replacing Unicode ≤ with LaTeX \le in b2's non-earning example; its mathematical and scoring meaning is unchanged. Ratio or root test yields |x−1|/3 and radius 3, with center x=1 separately convergent. At −2 the terms are (2n+1)(−1)ⁿ; at 4 they are 2n+1. Neither tends to zero, so the interval is (−2,4).

Rubric: b1 correctly awards the limiting expression and radius, rejecting the omitted factor 3. b2 correctly credits the open interval from center and radius with consistent follow-through; including endpoints solely because the ratio is at most one is invalid because the ratio test is inconclusive at equality. b3 correctly requires both justified endpoint classifications and the assembled interval; testing only the left endpoint is insufficient. With a consistently carried erroneous R=1, 0 and 2 both converge by the ratio test and [0,2] is valid follow-through for b3, without making b1 correct. The stated dependencies and examples support these decisions.

The noncalculator Unit 10 interval-of-convergence slot, three rubric points, 270 seconds and one page are plausible for a radius and two term tests; this is not a timing or print certification. The former harmonic/alternating endpoint template overlap with BC-1 A18 and BC-4 B04/b remains removed for this item; their mutual overlap remains.

## Preserved dissent and qualifications

Sol recommended changing one of BC-1 B02, BC-3 B01/c and BC-5 B07's three-trapezoid tasks; Terra considered the shared operation acceptable with optional variety. Their tables and results differ, but the operation transfers. Sol recommended changing the BC-1 A23 / BC-3 B02/a 9–12–15 geometry; Terra considered variety optional because the shared −1.5 has different roles and does not supply the dolly's two-constraint answer. These positions are not consensus.

The BC-2 B04/a / BC-3 A15 / BC-5 B01 exponential-cubic transfer and BC-1 / BC-5 arctangent derivation transfer remain bank-level issues from the prior review: Sol recommended changes; Terra regarded the arctangent derivation as ordinary reusable method unless more variety is required. This targeted recheck does not certify a BC-5 remedy. The remainder-factor cluster retains Sol's recommended variety edit and Terra's keep/optional-variety position. The BC-3 motion items have different models and tasks.

Historical BC-3 B06 F001 was withdrawn under the plotted interval: local and absolute readings both select D, with tied absolute extrema; an unstated extension beyond the graph cannot establish global extrema. Historical F002's withdrawal for the then-distinct exact sum and the later recommendation to remove a repeated convergence step address different scopes. Sol's study recheck identified other study transfers; this review does not independently certify their resolution.
