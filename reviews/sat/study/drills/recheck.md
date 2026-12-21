# Targeted recheck of #407

Model: gpt-6.1-terra (Codex). Scope: offline, read-only review of commit 00c982f1a8c0dd364885619c9fb30a9535615a4c, graphing worksheet and key, SAT study replay, relevant app source, prior independent review and supplied replay log.

## Findings

No outstanding blocking findings identified in the reviewed scope. The prior graphing instruction finding is resolved: G1 now directs the student to editable Expression 1, Add expression, and Expression 2, and the matched key records the same expressions. Workspace.tsx renders ExpressionRow inputs and the Add expression button; ExpressionRow.tsx supplies numbered input labels. Graph text defines Bounds, its four input labels and Apply bounds, and Points, Show, and Intersections. The replay uses those exact accessible controls and syntax.

The mathematics and domain check: 18+4x = 6+6x at (6,42); Harbor is cheaper at integer fleet sizes 0–5, the plans tie at 6, and Cedar is cheaper at 7–12. Intercepts, slopes, examples, and key explanations agree with the worksheet's whole-number 0–12 domain. The key's statements about nonnegative whole numbers and decisions within the modeled range are consistent with that domain.

The supplied boxed1.log reports the replay passed in chromium-file-sat-pilot, chromium-sat-pilot and webkit-sat-pilot (3 passed). The committed test selects Untimed, accesses the reference and graphing controls, enters both expressions, sets bounds, asserts the (6, 42) intersection, and checks linear fit and predictions. This directly supports the previously unexecuted point-readout check, subject to log provenance below.

A git diff between 657b05c1 and 00c982f1 for study-sat and app/src shows only the two graphing files changed. Thus the prior independent review's results and qualifications for the other four worksheets, keys, and app source remain applicable; this recheck did not redo their full independent solution. Its minor moth-site wording ambiguity remains as previously described, with no identified effect on the requested answer.

## Limits

No network, app launch, new test execution, tracker or PR access was used. The supplied log does not itself identify the source SHA, environment, or invocation; it reports a passing run of a test with the same name and source line, so it is evidence of the logged replay rather than independent proof of its provenance. The test exercises representative tool paths, not every worksheet instruction, accessibility scenario, deployment, or numeric input variant. Prior review's duplication and numeric-parser limitations continue to apply.
