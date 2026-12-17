# Clean-room certification wall log

| Date | Spec file | Commit | Sanitizer session | Certifier | Result |
|---|---|---|---|---|---|
| 2026-12-17 | `specs/calibration.yaml` | `13f168582f370567c35e911fc40006091c6ee1d0` | Calibration #111 | Astra X and Opus O | Certified |
| 2026-12-17 | `specs/exam-format.md` | `13f168582f370567c35e911fc40006091c6ee1d0` | Framework revision #127 | Astra X and Opus O | Certified |
| 2026-12-17 | `specs/framework/README.md` | `13f168582f370567c35e911fc40006091c6ee1d0` | Skeleton #105 | Astra X and Opus O | Certified |
| 2026-12-17 | `specs/framework/skills.yaml` | `13f168582f370567c35e911fc40006091c6ee1d0` | Skills #122 | Astra X and Opus O | Certified |
| 2026-12-17 | `specs/framework/unit-1.yaml` | `13f168582f370567c35e911fc40006091c6ee1d0` | Vocabulary revision #135 | Astra X and Opus O | Certified |
| 2026-12-17 | `specs/framework/unit-2.yaml` | `13f168582f370567c35e911fc40006091c6ee1d0` | Framework revision #127 | Astra X and Opus O | Certified |
| 2026-12-17 | `specs/framework/unit-3.yaml` | `13f168582f370567c35e911fc40006091c6ee1d0` | Framework revision #127 | Astra X and Opus O | Certified |
| 2026-12-17 | `specs/framework/unit-4.yaml` | `13f168582f370567c35e911fc40006091c6ee1d0` | Vocabulary revision #135 | Astra X and Opus O | Certified |
| 2026-12-17 | `specs/framework/unit-5.yaml` | `13f168582f370567c35e911fc40006091c6ee1d0` | Vocabulary revision #135 | Astra X and Opus O | Certified |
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
