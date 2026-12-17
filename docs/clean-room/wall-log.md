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

## Framework verification for #19

The [Astra report](../../audits/wall/framework-X-r3.md) and [Opus report](../../audits/wall/framework-O-r3.md) cover revision `6d61e96`. The [Astra addendum](../../audits/wall/framework-X-r4.md) and [Opus addendum](../../audits/wall/framework-O-r4.md) cover the four revised fields in Units 1, 4 and 5 at `7111730`. They confirm the other seven files were unchanged. The addenda resolve the vocabulary finding and confirm the explanatory scope of objective 1.2.B.

The ten files and both supporting schemas matched the reviewed revision byte for byte on main at `13f1685`. The framework check passed there. This entry completes the publication step X07. A subsequent edit reopens certification for the affected file.
