# Exam 1 · Build evidence for the Opus round 4 supplement

The [independent whole-exam read](opus-r4-supplement.md) left C9 unset
because two root README examples could not run in that review environment.
The following checks cover commit `0d718669ee268aa4ea400fb1e47a59c55c0f94f1`
and exam hash `a282153edfa8b46dd639c342fa850977d41bea3f59fb25bdd027e6a18dfc373d`.
These are integration results. They do not change the reviewer’s score.

## README examples

Each row ran the corresponding test in
[`tools/verify_readme_commands.py`](../../tools/verify_readme_commands.py)
with `uv run pytest -s tools/verify_readme_commands.py -k NAME`. Each invocation
passed its selected example. The other two examples were deselected.

| Name | Environment and result |
| --- | --- |
| `check` | Python 3.12.13 and uv 0.11.29 in a clean source archive. Setup and the unrestricted suite passed with 4,425 tests passed, 24 skipped and all 22 gates passed. |
| `print` | The offline PDF image built from the pinned Dockerfile compiled and checked the pilot, then rendered and checked all seven A4 PDFs. Both rendering passes reported zero failures. Each PDF matched the reviewed proof byte for byte. |
| `fixture` | Detached checkout at the same commit with Node 26.15.0, qpdf 12.4.3 and fresh proofs outside the checkout. Build and check each verified 173 ZIP members and 172 PDFs, including 35 fixture papers, 136 study files and the combined key. Both scans checked 3,724 decoded streams. The checkout remained clean. |

The print run used the image’s `/src` mount after a host-path mount failed.
The fixture command needs Git metadata to record HEAD. Its first invocation
in an archive stopped at `git rev-parse`. The successful run used a Git
checkout with the same tracked inputs. The guard ran before output generation.
The [fixture procedure](../../docs/release-check.md#fixture-rehearsal) used
offline Podman with separate output mounts for the seven fixture and 136
study PDFs. It produced 531 page images. All 12 scanner tests passed.
The ZIP contains synthetic papers and no installers.

The [pilot README](../../exams/exam-1/README.md) validation, verification,
complete blueprint and key checks, compile, read-only compile check and
statistics command also passed. Its separate ENV-PDF run verified all 74
files. The proof inventory matches the [round 4 report](opus-r4.md).

## Page scope

Under [P33](../../docs/drafting/review-brief.md#re-review-of-changed-items),
`status` names the criteria due and `next` identifies the changed pages.
The [scope calculation](../../tools/apcy/council.py#L561-L573) compares the
previous page inventory when C8 was at 100. For Opus only Section II page 2
changed. The original reviewer inspected that page. Fable’s earlier inventory
differs on four pages and has its own scope.

## SHA-256 evidence

| Artifact | Digest |
| --- | --- |
| Offline PDF image ID | `eedff7d4ff3fdb9eea08d5e34d59a93c901f8b19a83e25f64a904711552b53fb` |
| Pilot proof inventory | `cd65d923675d1a999963ed95ec301a1f5e0236390f6807551982afd0c0b69e2b` |
| Check example log | `017a20139f4b1f72651c1d80b9c41e1a4291508cc64aebc7146baefdb5cbc5f0` |
| Pilot commands log | `a1a8161cf5059d2f104b7d6c750ab29b957d63572c81ee7a3b824e81765251b9` |
| Print example log | `177902e6a8235839c215847b5f49c23c6cddfb80ff411a55b297c3459b1e5729` |
| Fixture example log | `2122d981032e0c5c0f176c43b22b18475b4ea5c801377b05d9841943b7068209` |
| Fixture ZIP | `accffd20763840f5b600916f02aa2a408b97d795dcde7137389cd7bd46c99af7` |
