# Clean-room certification wall log

| Date | Spec file | Commit | Sanitizer session | Certifier | Result |
|---|---|---|---|---|---|
| 2026-12-17 | `specs/calibration.yaml` | `13f168582f370567c35e911fc40006091c6ee1d0` | Calibration #111 | Astra X and Opus O | Certified |
| 2026-12-21 | `specs/calculus/bc-draft.md` | `5cf1a9a2a25fbd82f6ca0931a7d4d9cc64321599` | Calculus spec #352, revised in #421 | Astra X and Fable F | Certified |
| 2026-12-21 | `specs/calculus/bc-tech.md` | `b7f16348bc0d43457b572f68f1919f34af2bfa71` | Calculus spec #352 | Astra X and Fable F | Certified |
| 2026-12-17 | `specs/exam-format.md` | `13f168582f370567c35e911fc40006091c6ee1d0` | Framework revision #127 | Astra X and Opus O | Certified |
| 2026-12-17 | `specs/framework/README.md` | `13f168582f370567c35e911fc40006091c6ee1d0` | Skeleton #105 | Astra X and Opus O | Certified |
| 2026-12-17 | `specs/framework/skills.yaml` | `13f168582f370567c35e911fc40006091c6ee1d0` | Skills #122 | Astra X and Opus O | Certified |
| 2026-12-17 | `specs/framework/unit-1.yaml` | `13f168582f370567c35e911fc40006091c6ee1d0` | Vocabulary revision #135 | Astra X and Opus O | Certified |
| 2026-12-17 | `specs/framework/unit-2.yaml` | `13f168582f370567c35e911fc40006091c6ee1d0` | Framework revision #127 | Astra X and Opus O | Certified |
| 2026-12-17 | `specs/framework/unit-3.yaml` | `13f168582f370567c35e911fc40006091c6ee1d0` | Framework revision #127 | Astra X and Opus O | Certified |
| 2026-12-17 | `specs/framework/unit-4.yaml` | `13f168582f370567c35e911fc40006091c6ee1d0` | Vocabulary revision #135 | Astra X and Opus O | Certified |
| 2026-12-17 | `specs/framework/unit-5.yaml` | `13f168582f370567c35e911fc40006091c6ee1d0` | Vocabulary revision #135 | Astra X and Opus O | Certified |
| 2026-12-21 | `specs/sat/README.md` | `46175032b04f3cd39585804f330dfb4b07e846da` | SAT spec #365 | Astra X and Fable F | Certified |
| 2026-12-21 | `specs/sat/blueprint.md` | `46175032b04f3cd39585804f330dfb4b07e846da` | SAT spec #365 | Astra X and Fable F | Certified |
| 2026-12-21 | `specs/sat/blueprint.md` | `33ae8fcabef84ba72b33539da5b624557713c441` | SAT spec #365, revised in #422 | Astra X and Fable F | Certified |
| 2026-12-21 | `specs/sat/calculator.md` | `46175032b04f3cd39585804f330dfb4b07e846da` | SAT spec #365 | Astra X and Fable F | Certified |
| 2026-12-21 | `specs/sat/calculator.md` | `33ae8fcabef84ba72b33539da5b624557713c441` | SAT spec #365, revised in #422 | Astra X and Fable F | Certified |
| 2026-12-21 | `specs/sat/responses-and-scoring.md` | `33ae8fcabef84ba72b33539da5b624557713c441` | SAT spec #365, revised in #422 | Astra X and Fable F | Certified |
| 2026-12-21 | `specs/sat/sources.md` | `46175032b04f3cd39585804f330dfb4b07e846da` | SAT spec #365 | Astra X and Fable F | Certified |
| 2026-12-21 | `specs/sat/sources.md` | `33ae8fcabef84ba72b33539da5b624557713c441` | SAT spec #365, revised in #422 | Astra X and Fable F | Certified |
| 2026-12-17 | `specs/scope-boundaries.md` | `13f168582f370567c35e911fc40006091c6ee1d0` | Framework revision #127 | Astra X and Opus O | Certified |
| 2026-12-17 | `specs/ui/flow-tools-section-2.md` | `949fc386d9cbbf5f779f6eab6ab5cffed85b316e` | Sonnet UI revision #128 | Astra X and Fable F | Certified |
| 2026-12-17 | `specs/ui/requirements-flow.yaml` | `949fc386d9cbbf5f779f6eab6ab5cffed85b316e` | Sonnet UI revision #128 | Astra X and Fable F | Certified |
| 2026-12-17 | `specs/ui/requirements-shell.yaml` | `949fc386d9cbbf5f779f6eab6ab5cffed85b316e` | Sonnet UI revision #128 | Astra X and Fable F | Certified |
| 2026-12-17 | `specs/ui/shell-and-section-1.md` | `949fc386d9cbbf5f779f6eab6ab5cffed85b316e` | Sonnet UI revision #128 | Astra X and Fable F | Certified |

## Framework verification for #19

The [Astra report](../../audits/wall/framework-X-r3.md) and [Opus report](../../audits/wall/framework-O-r3.md) cover revision `6d61e96`. The [Astra addendum](../../audits/wall/framework-X-r4.md) and [Opus addendum](../../audits/wall/framework-O-r4.md) cover the four revised fields in Units 1, 4 and 5 at `7111730`. They confirm the other seven files were unchanged. The addenda resolve the vocabulary finding and confirm the explanatory scope of objective 1.2.B.

The ten files and both supporting schemas matched the reviewed revision byte for byte on main at `13f1685`. The framework check passed there. This entry completes the publication step X07. A subsequent edit reopens certification for the affected file.

## UI verification for #20

The [Astra report](../../audits/wall/ui-X-r2.md) and [Fable report](../../audits/wall/ui-F-r2.md) independently certify the four files above. The complete UI tree at reviewed commit `13f9f76` and on main at `949fc38` has the same Git object ID, `309a31db30d66dba69da5967013fcc1f53291b25`. Each report includes a 25-requirement sample, an operating-label inventory and a walkthrough. The [protocol](protocol.md) requires fresh certification when later captures change a file.

The following dispositions close the remaining notes without changing the reviewed files.

- F-20 describes a timer behavior. The short overlap expresses a functional constraint and provides no text for display. Write original alert copy.
- E-1 leaves the annotation selection prerequisite unverified under UI-ANN-01. Treat any chosen inactive state as our own decision in #21.
- E-2 follows UI-UBK-08. Resume on the originating screen, which may be a review screen.
- E-3 follows the complete requirement index and YAML records. Include UI-END-06 and UI-EXT-05 even where summary ranges end earlier.

## Calculus verification for #353

Astra and Fable certified both Calculus spec files independently, and each wrote three rounds of reports: [Astra r1](../../audits/wall/calculus-X-r1.md), [r2](../../audits/wall/calculus-X-r2.md), [r3](../../audits/wall/calculus-X-r3.md); [Fable r1](../../audits/wall/calculus-F-r1.md), [r2](../../audits/wall/calculus-F-r2.md), [r3](../../audits/wall/calculus-F-r3.md).

- `specs/calculus/bc-tech.md` was certified by both in round 1 on main at `b7f1634`, with Git object ID `d7976c7c298ce642587b221613d846a6dde0f329`. Its bytes have not changed since.
- `specs/calculus/bc-draft.md` was returned by both certifiers in round 1. In round 2 Fable certified it and Astra returned it. After the revision in #421, both certifiers certified the reviewed revision `e56634a`, Git object ID `1f8926927e63abef64bd7af8423ac8d3936de1b5`. Main at `5cf1a9a` carries the same object ID.

The non-blocking notes in the reports leave the certified files unchanged. The [protocol](protocol.md) requires fresh certification whenever either file changes.

## SAT verification for #366

Astra and Fable each certified the five SAT spec files independently, over two rounds: [Astra r1](../../audits/wall/sat-X-r1.md), [r2](../../audits/wall/sat-X-r2.md); [Fable r1](../../audits/wall/sat-F-r1.md), [r2](../../audits/wall/sat-F-r2.md).

- `specs/sat/README.md` was certified by both in round 1 on main at `4617503`, Git object ID `ae8e716ad9a2819be3acf1ccc2cd8bf40e31fe82`. #422 left it unchanged.
- In round 1, both certifiers returned `specs/sat/responses-and-scoring.md` and certified the other three files with non-blocking notes; those round-1 rows remain as history. #422 revised all four files. Both certifiers certified the reviewed revision `8650016` in round 2. Main at `33ae8fc` carries the same object IDs:
  - `blueprint.md`: `8bbf0180858a9112ac172eeababe0157325a6b39`
  - `calculator.md`: `ae48b8033529e726ac40fcf68cf86910a5f50346`
  - `responses-and-scoring.md`: `f54e18f244f3e90d8e71aab41740cc71630d77db`
  - `sources.md`: `5acca2441925a40d538cf8c548217cf1f7d03ad9`

The following dispositions close the remaining non-blocking notes without changing the certified files.

- X4 and F12: the `sources.md` locator pairs §2.2.9 with p. 29. The scoring model that `responses-and-scoring.md` relies on is §2.2.8.1, pp. 28–29. Use that locator, and correct it the next time `sources.md` is revised.
- X5 and F14: the summary's "any fitting" decimal means the full-length truncated or rounded forms required elsewhere in the file. The rejection example governs.
- F5 (Astra, open): besides spaces, the SAT answer grammar in #372 also rejects currency symbols such as `$`.
- X3 (Astra, open): each multiple-choice item has exactly one correct option.
- F2 and F13: these are factual ordering and short official labels, with no copied sentence. Fable marks F2 resolved and lists F13 as a non-blocking label overlap. Astra keeps F2 open as residual ordering of short facts and finds no copied expression.
- F11 (Astra, open; Fable, resolved): the source locators are incomplete. Besides the §2.2.8.1 correction above, the answer-preview detail in `responses-and-scoring.md` rests on Framework pp. 28 and 119, which `sources.md` does not index. Add both locators the next time `sources.md` is revised.

The [protocol](protocol.md) requires fresh certification whenever one of these files changes.
