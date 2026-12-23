# #415 independent offline technical acceptance

**Decision. Conditional acceptance** of product revision `7ef8eb5399d71746cd1a052c64b32c868e9567c5`. The technical evidence supports this frozen candidate. Repository maintainers must obtain successful `verified-guard` and `verified-content` checks on the exact final PR head and fresh independent PR review before merge. Publication, signing, and distribution require a separate owner decision.

I reconciled the pending acceptance and replay records with the frozen Git revision, inspected the ledger test diff, checked artifact bytes against their inventories, and read the locally retained reports, run metadata, and control logs. I used the supplied evidence offline and ran no builds or test suites. For #413 and #414 my scope was disposition, revision and digest linkage, and coverage of prior holds. I used the Astra and Terra records for independent disposition of the revised BC-1 Euler and series material. My own previous work, dissent, and solves were outside this decision. This review grants no solve credit.

## Frozen evidence

| Artifact | SHA-256 |
|---|---|
| Candidate manifest, both copies | `9daa343cf97851f3c3aa348672b3762a65ef8463cb57a4b670b8664cc3747c7d` |
| Stable print inventory, both copies | `789fd2fc871e11f662037f345dcda5f1661ab42af1571f45dfb15fdaddd9ef7c` |
| Legacy browser result | `05633bedafe0efb5f65c891e45bc629c4bd8532a7e7bb6d4f3734faf1837311d` |
| BC browser result | `8c167f329e88af0f0869a9ee0d82fa4b87af1d975f85514b4ea5c3ddf52dbe19` |
| SAT browser result | `9bd9af5fd1c1061fec7258cc05c026ced254cb8dfa158828075d66b480b307a4` |
| Linux AppImage | `e43fc81f0c24bc00eeef07431a48493f5a5c316c36915bc2c970834d56c49010` |
| Linux evidence checksum list | `64523eb86fc73125f37f81aa25c5c343f496a83ddf6b8645fc6c2fb7a81ff9f3` |

- Both candidate indexes and all three browser run records name the frozen revision. Both web trees and the desktop staging tree match all 320 manifest entries. Browser reports show 30, 22, and 63 passes, with zero skips, unexpected outcomes, or flaky results. Coverage includes 20 adaptive routes. Four aggregate controls rejected a failed attempt, retry, missing attachment, and altered bundle with exit 1 and no summary. The restored inputs passed.
- Both 1,462-entry print inventories verified against the files, including 866 PDFs per run across A4 and Letter. Retained response-sheet evidence covers 110 groups and 230 pages. The independent print record covers all 22 pages of the four changed BC PDFs. The notice audit covers both asset trees, the 281 embedded checks, and 44 relative README links.
- The Linux checksum list verified. The three native sitting records identify the same AppImage. Ubuntu 22.04 and Fedora 45 record 24 checks each. Desktop intake passed 90 tests. The initial Podman lock stopped packaging and the successful rerun supplied the retained evidence.
- #413 and #518 have Astra's frozen-candidate interface and artwork disposition. The successful font-ready replay covers both engines. The earlier blank frame has an unresolved cause. #414, #516 and #517 have a recorded disposition for renewed SAT wording, carried-forward content, and the revised BC comparison. Astra and Terra cover the BC author-overlap scope. Their reports preserve the residual similarities and the SAT evidence-binding limits.

## Regression and merge gates

The earlier ledger hold is resolved. The frozen test copies the ledger with its sibling evidence, requires the baseline to pass with and without completion, and requires the drafted fixture to pass ordinary validation before matching the specific drafted-slot rejection in completion mode. The retained targeted run passed all 1,371 tests.

The app checks passed. Node suites passed 20, 346 and 24 tests. Vitest passed 4,076 with two optional baseline writers skipped and one plot TODO. Development browser tests passed 2,050 with 36 skips, including two opt-in controls, 14 isolation cases, 12 BC path cases, and eight native-navigation placeholders. Separate configurations passed 21 isolation cases and 12 BC paths. Both HTTP seed controls failed as intended. The BC pilot passed four cases and deliberately failed two seeded cases. The pinned print-fixture run passed 234 with one deselection, and that archive environment test passed on the host.

The full repository log at the product freeze is incomplete and shows the contracts failure. The pending documentation correction describes the two history fields, and the focused rerun passed all 103 contract tests. Separate gates and clean-room guard logs passed. These are local evidence. The final-head merge gates remain outstanding. The additional development desktop smoke has no result credited here.

## Replay, ownership, and limits

Use the frozen revision, clean checkout, retained offline inputs and recorded image identities in `docs/verification/integrated-candidate.md` and `docs/verification/integrated-regressions.md`. Use a new proof root and compare the stable inventories and individual evidence outcomes. Repository maintainers own exact-head verification and review. Executable or content changes require a new freeze and affected checks.

Content maintainers own the comparison limits, prior SAT evidence bindings, and the independence of renewed review for changed material. Similarity screening can miss paraphrase, and model timing and scores do not establish student pacing or an official scale. App maintainers own first-paint font behavior and the open calculator sampling case. Desktop maintainers own manual OS dialogs, physical suspend, native navigation gaps, and other host-specific behavior. These sittings used scripted input and container pause. Browser accessibility checks sampled zoom and keyboard behavior. Live assistive technology remains unverified. Print maintainers own rerendering and visual checks after content or font changes. Physical printer behavior remains unverified.
