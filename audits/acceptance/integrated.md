# Internal acceptance of the three-program candidate

The product revision for #336 and #415 is
`7ef8eb5399d71746cd1a052c64b32c868e9567c5`.
The [evidence and replay guide](../../docs/verification/integrated-candidate.md)
identifies each build, command, check, skip and retained artifact.
The [regression commands](../../docs/verification/integrated-regressions.md)
cover the separate fixtures. The candidate manifest starts with
`9daa343cf978` and the print inventory with `789fd2fc871e`.
Use the full digests in the guide when comparing a rebuild.

[Astra](me2-415-astra.md) and [Sol](me2-415-sol.md) independently
accepted the technical evidence subject to the merge checks below.
[Terra](me2-415-terra.md) confirmed the BC-1 package comparison.
The earlier ledger test hold is resolved. After the review snapshots,
the separate development shell run passed all 47 cases, including
the navigation checks skipped in browsers.

This decision covers offline technical acceptance only. Publication,
signing and distribution require a separate owner decision. The pull
request adds these records and the two missing schema field descriptions
after the product freeze. Its final head must pass both required
[verification checks](../../docs/local-verification.md) and independent
review before merge. A change to executable inputs or content requires
a new freeze and affected checks.

## Evidence by issue

| Issue | Result at the product revision |
|---|---|
| #410 | Two clean builds agreed on the 15 forms, 320 web files and 1,462 stable print files. Production excludes the AB fixture. The [legacy exam hashes](../../tests/test_legacy_compatibility.py) and [saved attempts](../../app/src/storage/files.test.ts) remain covered. |
| #411 | All 115 integrated browser cases passed, including all 20 adaptive routes. Three Linux application sittings and both launch matrices passed. Four damaged reports failed the aggregate check. |
| #412 | Two paper sizes, 866 PDFs and 110 response-sheet groups were checked. Reviewers examined all 230 sheet pages and [all 22 changed booklet and review pages](me2-412-bc.md). Both [guides and notices](me2-412-notices.md) passed the included checks. |
| #413 and #518 | [Astra](me2-413-astra.md) and [Sol](me2-413-sol.md) cleared the integrated interface and the replacement visibility artwork. The settled BC choice formulas were visible in both engines. |
| #414 and #517 | [Astra](me2-414-astra.md) and [Sol](me2-414-sol.md) cleared the reviewed original materials, including the renewed SAT wording. Their combined scope includes 240 BC and 735 SAT questions, all branches and the guide and drill sets. |
| #414 and #516 | [Terra](me2-414-terra.md) and [Astra](me2-414-astra.md) checked the revised Euler and series work. Sol was excluded from approval of those edits. [Terra](me2-415-terra.md) reconciled the replacement package and paper evidence. |
| #415 | Conditional technical acceptance. The two checks and fresh PR review above remain merge conditions. |

The [original findings](initial-me2/) and [intermediate rechecks](recheck-me2/)
remain in the record. Reviewers worked against frozen material. Separate
clean sessions made the product changes. The [BC ledger history](../../reviews/calculus-bc/batch/bank.md)
and [SAT review](../../reviews/sat/batch/all-forms.md) record superseded
disagreements and renewed evidence. The comparison and package decisions
give no additional solve credit.

## Limits and ownership

- **Content maintainers** retain the BC coefficient and remainder
  similarity and the short conventional SAT instruction noted in the
  comparison. Repeat #414 on new material. Automated matching and
  targeted reading can miss paraphrase. Preserve the earlier SAT-1
  Math evidence bindings and repeat the blind protocol for any changes.
  Shared-provider model results can be correlated. They cannot establish
  student pacing or an official score scale.
- **App maintainers** should replay the first timed BC question after
  font readiness in both browser engines if blank choices recur. Record
  first paint and native font loading separately. The original blank
  frame remains unexplained. The [calculator sweep](../../app/src/calculator/plot/sweep.test.ts)
  tracks the open oscillation example in #351. Finite sampling can miss
  features near discontinuities.
- **Desktop maintainers** own native file-picker, physical suspend and
  other host-specific behavior. Repeat the Linux commands, use a fresh
  profile and compare the exported attempt and restored score. The
  embedded evidence covers 281 assets. The web comparison covers all
  320. The browser backup tests and scripted native file input leave
  manual OS dialog behavior unverified.
- **Print maintainers** should repeat the paired renders and inspect
  affected pages at 300 dpi for any content or font change. The PDF
  comparison leaves printer margins and hardware behavior untested.
- **Repository maintainers** should check the final head statuses and
  rerun CI when hosted workers are available. The project permits
  locally verified statuses. Keep hosted startup failures visible
  separately from completed local suites.
