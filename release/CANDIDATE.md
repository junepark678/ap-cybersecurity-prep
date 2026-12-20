# Release candidate

## Candidate

| Field | Value |
| --- | --- |
| Commit | ffd41855178f283d0d18d54303385d3edbce241e |
| Private artifacts | /home/june/.cache/apcy-rc2b |
| Batch ledger | reviews/batch/ledger.yaml |
| Batch ledger SHA-256 | 1017e66e28d1ec43b6ddd150dab47a0ac74e3189dd83ae87b3f5827929f10438 |
| Batch ledger stage | fable |
| Bundle | release.zip |
| Bundle bytes | 163982504 |
| Bundle SHA-256 | 4057c24b118c73ec92395d199d654bce3549f2f3530a94f7c869b2437a3d4666 |
| Sibling file list SHA-256 | 151783160748ca0c8c6e9054c2f7a43dac9ff567e39f7eb9527eb0a502d191d4 |
| AppImage | Practice&#95;Exam-release-x86&#95;64.AppImage |
| Platform | Linux |
| Architecture | x86&#95;64 |
| AppImage SHA-256 | 1ae236a7686abb4e63dbdc2504e7655121235218593c9d16a8a2f26f0ea77d0d |
| Licence notices SHA-256 | 17be5684427e419333d3358532b12511aeaf648bddb828b5b64ebbf19c9ad3a5 |
| Dependency inventory SHA-256 | 5c2a2670138ad92612b6a61ac72d112672d818d8c15a2d1b800fff0dac0a5484 |
| Verification report SHA-256 | c03c7d1b612c4ef6b578c45798bd800e2c2834bdb359038cd33d961a6332f87f |

## Exam hashes

| Exam | SHA-256 |
| --- | --- |
| exam-1 | 7d3b6ad14cf35c499437f7ed257237d6853c5c71550a30a268ee2eddbe16194c |
| exam-2 | 7a8652e3a47de270aa307ef5c37484657221608a725375422848aed698353732 |
| exam-3 | 2652418e05098a1ae0589e3b49bfdb02387a3fcca9cc84f33f91fa778980acff |
| exam-4 | 1f57bd8fce6127d9e5de47a42ba27c1c85c1068b5984568c308a523efcbcec80 |
| exam-5 | e683eb07d2098a3f76c09fdbafbe8b0c5de8297910b533cc6a9efb7754045e0f |

## Local runs

| Run | Command | Container image digests | Result counts | Log SHA-256 |
| --- | --- | --- | --- | --- |
| content (verified-content) | python3.12 tools/verify&#95;local.py ffd41855178f283d0d18d54303385d3edbce241e --job content; then dupes.yml: uv sync --locked, uv run pytest tests/test&#95;dupes.py -k synthetic&#95;bank -s --durations=3, uv run apcy dupes | {} | {"dupes FRQ parts": 70, "dupes failing": 0, "dupes items": 385, "dupes leak candidates": 0, "dupes scale test passed": 1, "gate commands passed": 22, "pytest failed": 0, "pytest passed": 5051, "pytest skipped": 29, "ruff errors": 0} | 53c3f2d2db2d4e5a9cb82199f7f1aeed49ed043ad1490c8bce6985b910d3590e |
| guard (verified-guard) | python3.12 tools/verify&#95;local.py ffd41855178f283d0d18d54303385d3edbce241e --job guard | {} | {"guard failed": 0, "guard passed": 1} | b4a55675e179a4963ef6a811509edd1826365134f1d84140ca9e1e961a642329 |
| app | bash $ARTIFACTS/scripts/app.sh (app.yml: apcy validate fixtures, pnpm install --frozen-lockfile, pnpm gen, keymap --check, render-release.sh, lint/type-check/test/build/no-python in parallel, check-release-content test, pnpm build:release, no-python on the release dist) | {"TeX (apcy-pdf)": "sha256:eedff7d4ff3fdb9eea08d5e34d59a93c901f8b19a83e25f64a904711552b53fb", "app (apcy-rc2b-app:1)": "sha256:18600ad78ce59e6127c176fb40d9c9f032e462f8652760d7450f16732b6b1cb2"} | {"node tests failed": 0, "node tests passed": 15, "parallel checks passed": 6, "release exams rendered": 5, "vitest files passed": 64, "vitest tests passed": 1561, "vitest tests total": 1561} | 88d212ed7818ca440e760267d03d970f0d87a6a93045cc79f41aa511dfd688f0 |
| app-e2e | bash $ARTIFACTS/scripts/e2e.sh (app-e2e.yml: pnpm install --frozen-lockfile, pnpm build, CI=true pnpm exec playwright test with every project, write-coverage.mjs, summarize.mjs) | {"e2e (apcy-rc2b-e2e:1)": "sha256:cc16c5a2b3175d87a7ee4c6eadd679788028bdafcdc495cc2b9aa9f0f07e2d93", "playwright v1.66.0-noble": "sha256:4a2f204daed3246485dcb89b1acf670414e59dbd51aa4e8a49471e9eebcf15bd", "web (pnpm source)": "sha256:ea6914e0442e1eb3678a1ab5bfdca0967e2d0921a16932dd3f7965c593fbffb0"} | {"chromium-file failed": 0, "chromium-file flaky": 0, "chromium-file passed": 8, "chromium-file skipped": 0, "chromium-http failed": 0, "chromium-http flaky": 0, "chromium-http passed": 609, "chromium-http skipped": 5, "requirements asserted": 311, "requirements defined": 314, "webkit-http failed": 0, "webkit-http flaky": 0, "webkit-http passed": 609, "webkit-http skipped": 5} | ed1d60fc41eecfc1eb8d0d7f464baa17a72ddff36d527fc4a2c6d80035d0ed9b |
| pdf (all) | bash $ARTIFACTS/scripts/pdf.sh (pdf.yml TARGET=all: podman build of .github/pdf.Dockerfile, then qualify-pdf.sh offline) | {"TeX image (apcy-pdf)": "sha256:eedff7d4ff3fdb9eea08d5e34d59a93c901f8b19a83e25f64a904711552b53fb"} | {"PDFs rendered": 199, "failed PDFs": 0, "page images": 918, "pytest failed": 0, "test&#95;pdf passed": 55, "test&#95;study&#95;pdf passed": 9} | 29adb819b49c9967ca5e252d512ac309e77f0df50b14eae2daae17a6dde4009c |
| release | bash $ARTIFACTS/scripts/release.sh (release.yml fixture mode: guard, scanner test, release-render.sh, release build and check; then final: release-render.sh MODE=final, apcy release build --final --desktop, apcy release check --final) | {"TeX image (apcy-pdf)": "sha256:eedff7d4ff3fdb9eea08d5e34d59a93c901f8b19a83e25f64a904711552b53fb"} | {"final ZIP members": 191, "final combined key": 1, "final desktop files": 18, "final exam PDFs": 35, "final exam hashes": 5, "final manifest entries": 190, "final study PDFs": 136, "fixture ZIP members": 173, "fixture exam PDFs": 35, "fixture study PDFs": 136} | 9b01962fad17eb24c441b8fc8370646e406b64aae7de097d47ccb37f41692f6f |
| desktop-smoke | bash $ARTIFACTS/scripts/desktop.sh smoke (tools/desktop-linux.sh smoke) | {"fedora45 host": "sha256:1036f71b88d4a05c59574dde1c30d93c350a4f2c4e048c10a94ac9946f063853"} | {"checks failed": 0, "checks passed": 46, "gaps": 0, "skipped": 0} | bde15e40f92cd6285ce2a8818cebf83976e5e08ad1dd71398e9de7b785ef1609 |
| desktop-bundle | bash $ARTIFACTS/scripts/desktop.sh bundle; bash $ARTIFACTS/scripts/desktop.sh evidence (render-release.sh, then tools/desktop-linux.sh web, build, test, licences, matrix and evidence) | {"TeX (apcy-pdf)": "sha256:eedff7d4ff3fdb9eea08d5e34d59a93c901f8b19a83e25f64a904711552b53fb", "alpine base": "sha256:846446f1570e732233d3026bfa80b922f2b2dee4a2bc9f0bf57825171ef9bd49", "alpine build": "sha256:9309936937514eba8be38502881c6849574a56d113a50ca46030c12a52364f2a", "alpine325 host": "sha256:6d6fba89e01466e2c1e388cf5673c9fdaed06e57cb7ac7f5a9a8afb495019ae4", "app (node shim)": "sha256:18600ad78ce59e6127c176fb40d9c9f032e462f8652760d7450f16732b6b1cb2", "debian12 host": "sha256:e021efea360b7c357cb69419c52240d10d5f87cbe1278682cb7df0e9299108e4", "fedora45 host": "sha256:1036f71b88d4a05c59574dde1c30d93c350a4f2c4e048c10a94ac9946f063853", "fedora45-plasma host": "sha256:d66f545e952fc5d5a345dfc76b08c2e18156fc63a2864bcd471b7b109c21094b", "ubuntu2204 host": "sha256:b68ef172fa67318d00b9a59e747f0326d543402d3649ce561ce667c31054cff7", "web": "sha256:ea6914e0442e1eb3678a1ab5bfdca0967e2d0921a16932dd3f7965c593fbffb0"} | {"AppImages built": 2, "matrix checks passed": 318, "matrix runs": 14, "matrix runs passed": 14, "relocation checks passed": 9, "rust tests passed": 41} | 6f344620063ce909cb144b8da957167f8a569aadc8a6ccc426fc36541b7b6a49 |

## Tool versions

| Tool | Version or digest |
| --- | --- |
| Python | 3.12.13 (host); 3.12.16 (print image) |
| uv | 0.11.29 |
| Node | 26.15.0 |
| pnpm | 12.29.0 |
| Rust | 1.100.1 (Alpine Linux Rust 1.100.1-r0) |
| Playwright | 1.66.0 |
| TeX image | sha256:eedff7d4ff3fdb9eea08d5e34d59a93c901f8b19a83e25f64a904711552b53fb |
| Alpine image | sha256:4982316723c1242097cdb63f1362899011d8f95168da8a619a774453b7d9e1c1 |
