# Release candidate

## Candidate

| Field | Value |
| --- | --- |
| Commit | b06755f29361850a8ab27b9c5cc7943c43bd2cab |
| Private artifacts | /home/june/.cache/apcy-rc1 |
| Batch ledger | reviews/batch/ledger.yaml |
| Batch ledger SHA-256 | 043dfe7e94eb20af57df28344b3f29bba4540f17bdff947640df8d7fcc806683 |
| Batch ledger stage | fable |
| Bundle | release.zip |
| Bundle bytes | 163953179 |
| Bundle SHA-256 | f0569ace313b5e506076a1fc798953e723f79ca904cca6b1ed24740fc035adcf |
| Sibling file list SHA-256 | 5a2910c3d6cb934ee8d16768dd55e5cd6be0a8c26d1666e0b79586b92454ccab |
| AppImage | Practice&#95;Exam-release-x86&#95;64.AppImage |
| Platform | Linux |
| Architecture | x86&#95;64 |
| AppImage SHA-256 | 8317d72b28071d624b8ff9ac6ff52064fafc00d087bdc92cb2ffa692df6dd74f |
| Licence notices SHA-256 | 17be5684427e419333d3358532b12511aeaf648bddb828b5b64ebbf19c9ad3a5 |
| Dependency inventory SHA-256 | 6ae69aef50e433a472275c1b29a1e6d90af4b7ae34b16ffd31719cf22a848bec |
| Verification report SHA-256 | 40b27ca0ced23031748325afa3f6d6d63ef829b4e7665d4d00d6078482d05203 |

## Exam hashes

| Exam | SHA-256 |
| --- | --- |
| exam-1 | 7d3b6ad14cf35c499437f7ed257237d6853c5c71550a30a268ee2eddbe16194c |
| exam-2 | 14efd829c8ab340603d44d198e555722e78e200bce51474915e997317bf12477 |
| exam-3 | 2652418e05098a1ae0589e3b49bfdb02387a3fcca9cc84f33f91fa778980acff |
| exam-4 | 544ffa83d8a916f76ffaefc28374bff6c98dd377b2336ae4c3712e307d8641d0 |
| exam-5 | 381479eba573324f724ea1560853c2ebba14b08b50c6ab2d97d4e7593b1101a3 |

## Local runs

| Run | Command | Container image digests | Result counts | Log SHA-256 |
| --- | --- | --- | --- | --- |
| content (verified-content) | python3.12 tools/verify&#95;local.py b06755f29361850a8ab27b9c5cc7943c43bd2cab --job content; then dupes.yml: uv sync --locked, uv run pytest tests/test&#95;dupes.py -k synthetic&#95;bank -s --durations=3, uv run apcy dupes | {} | {"dupes FRQ parts": 70, "dupes failing": 0, "dupes items": 385, "dupes leak candidates": 0, "dupes scale test passed": 1, "gate commands passed": 22, "pytest failed": 0, "pytest passed": 5002, "pytest skipped": 29, "ruff errors": 0} | fadf13d7adc2af53ff0b73b359c6fee4e2f41f9ea1d0c7799dc55aeb804c25d7 |
| guard (verified-guard) | python3.12 tools/verify&#95;local.py b06755f29361850a8ab27b9c5cc7943c43bd2cab --job guard | {} | {"guard failed": 0, "guard passed": 1} | 6c04caa228fff50f5f7063618d74c0bf38d5fc4780be4c85bcca76490e5c7ad3 |
| app | bash $ARTIFACTS/scripts/app.sh (app.yml: apcy validate fixtures, pnpm install --frozen-lockfile, pnpm gen, keymap --check, render-release.sh, lint/type-check/test/build/no-python in parallel, check-release-content test, pnpm build:release, no-python on the release dist) | {"TeX (apcy-pdf)": "sha256:eedff7d4ff3fdb9eea08d5e34d59a93c901f8b19a83e25f64a904711552b53fb", "app (apcy-rc1-app:1)": "sha256:18600ad78ce59e6127c176fb40d9c9f032e462f8652760d7450f16732b6b1cb2"} | {"node tests failed": 0, "node tests passed": 15, "parallel checks passed": 6, "release exams rendered": 5, "vitest files passed": 64, "vitest tests passed": 1561, "vitest tests total": 1561} | 8d954e69e8f9696947008891a0584c7b9844fe078c482b18ef69a98b3ce8e3b0 |
| app-e2e | bash $ARTIFACTS/scripts/e2e.sh (app-e2e.yml: pnpm install --frozen-lockfile, pnpm build, CI=true pnpm exec playwright test with every project, write-coverage.mjs, summarize.mjs) | {"e2e (apcy-rc1-e2e:1)": "sha256:cc16c5a2b3175d87a7ee4c6eadd679788028bdafcdc495cc2b9aa9f0f07e2d93", "playwright v1.66.0-noble": "sha256:4a2f204daed3246485dcb89b1acf670414e59dbd51aa4e8a49471e9eebcf15bd", "web (pnpm source)": "sha256:ea6914e0442e1eb3678a1ab5bfdca0967e2d0921a16932dd3f7965c593fbffb0"} | {"chromium-file failed": 0, "chromium-file flaky": 0, "chromium-file passed": 8, "chromium-file skipped": 0, "chromium-http failed": 0, "chromium-http flaky": 0, "chromium-http passed": 609, "chromium-http skipped": 5, "requirements asserted": 311, "requirements defined": 314, "webkit-http failed": 0, "webkit-http flaky": 0, "webkit-http passed": 609, "webkit-http skipped": 5} | be405326b95078e08aba9542a4bdb8d70eba45333d08ec9d4070688d159975d4 |
| pdf (all) | bash $ARTIFACTS/scripts/pdf.sh (pdf.yml TARGET=all: podman build of .github/pdf.Dockerfile, then qualify-pdf.sh offline) | {"TeX image (apcy-pdf)": "sha256:eedff7d4ff3fdb9eea08d5e34d59a93c901f8b19a83e25f64a904711552b53fb"} | {"PDFs rendered": 199, "failed PDFs": 0, "page images": 905, "test&#95;pdf passed": 55, "test&#95;study&#95;pdf passed": 9} | 13ff48ae8dc4b75381772f7ca848a3c9a3bdf0dca6ad1e37b3b94df1e556d9a3 |
| release | bash $ARTIFACTS/scripts/release.sh (release.yml fixture mode: guard, scanner test, release-render.sh, release build and check; then final: release-render.sh MODE=final, apcy release build --final --desktop, apcy release check --final) | {"TeX image (apcy-pdf)": "sha256:eedff7d4ff3fdb9eea08d5e34d59a93c901f8b19a83e25f64a904711552b53fb"} | {"final ZIP members": 191, "final combined key": 1, "final desktop files": 18, "final exam PDFs": 35, "final exam hashes": 5, "final manifest entries": 190, "final study PDFs": 136, "fixture ZIP members": 173, "fixture exam PDFs": 35, "fixture study PDFs": 136} | fa057eb27007ab1707b62e60fb3871572f0d2322f5ecc41c3de72a9342e43760 |
| desktop-smoke | bash $ARTIFACTS/scripts/desktop.sh smoke (tools/desktop-linux.sh smoke) | {"fedora45 host": "sha256:1036f71b88d4a05c59574dde1c30d93c350a4f2c4e048c10a94ac9946f063853"} | {"checks failed": 0, "checks passed": 46, "gaps": 0, "skipped": 0} | 37772361f1b1d55f6b7453bbacf058b4592a89691f76e25144350e540f065382 |
| desktop-bundle | bash $ARTIFACTS/scripts/desktop.sh bundle; bash $ARTIFACTS/scripts/desktop.sh evidence (render-release.sh, then tools/desktop-linux.sh web, build, test, licences, matrix and evidence) | {"TeX (apcy-pdf)": "sha256:eedff7d4ff3fdb9eea08d5e34d59a93c901f8b19a83e25f64a904711552b53fb", "alpine base": "sha256:846446f1570e732233d3026bfa80b922f2b2dee4a2bc9f0bf57825171ef9bd49", "alpine build": "sha256:9309936937514eba8be38502881c6849574a56d113a50ca46030c12a52364f2a", "alpine325 host": "sha256:6d6fba89e01466e2c1e388cf5673c9fdaed06e57cb7ac7f5a9a8afb495019ae4", "app (node shim)": "sha256:18600ad78ce59e6127c176fb40d9c9f032e462f8652760d7450f16732b6b1cb2", "debian12 host": "sha256:e021efea360b7c357cb69419c52240d10d5f87cbe1278682cb7df0e9299108e4", "fedora45 host": "sha256:1036f71b88d4a05c59574dde1c30d93c350a4f2c4e048c10a94ac9946f063853", "fedora45-plasma host": "sha256:d66f545e952fc5d5a345dfc76b08c2e18156fc63a2864bcd471b7b109c21094b", "ubuntu2204 host": "sha256:b68ef172fa67318d00b9a59e747f0326d543402d3649ce561ce667c31054cff7", "web": "sha256:ea6914e0442e1eb3678a1ab5bfdca0967e2d0921a16932dd3f7965c593fbffb0"} | {"AppImages built": 2, "matrix checks passed": 318, "matrix runs": 14, "matrix runs passed": 14, "relocation checks passed": 9, "rust tests passed": 41} | fb26d644ecde103b5dffc89dfade42a1185912c564a0494180c5b1f68b168f90 |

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
