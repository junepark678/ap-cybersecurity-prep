# Practice Exam 5

Allow 80 minutes for Section I, a 10-minute break and 50 minutes for Section II.
The unit counts, number and sizes of shared sets, stimulus mix and difficulty
split are project assumptions under ruling R6. Timing estimates have not been
validated in a student trial. The [A4 assembly proof](page-proof.md) records
the original build reproduced at `99ed1e2`. See the [council reports](../../reviews/exam-5/)
for page checks on later revisions.

## Section I counts and record hashes

Section I has 60 questions, including 16 questions in 5 shared sets.
The reading load is 6,251 words. Estimated answering time is 4,065 seconds.

| Group | Count by value |
| --- | --- |
| Unit | 1 (6), 2 (10), 3 (14), 4 (14), 5 (16) |
| Topic | 1.1 (1), 1.2 (1), 1.3 (1), 1.4 (1), 1.5 (2), 2.1 (4), 2.2 (2), 2.3 (1), 2.4 (3), 3.1 (3), 3.2 (1), 3.3 (2), 3.4 (3), 3.5 (5), 4.1 (4), 4.2 (4), 4.3 (2), 4.4 (4), 5.1 (3), 5.2 (2), 5.3 (2), 5.4 (2), 5.5 (2), 5.6 (5) |
| Skill category | 1 (20), 2 (22), 3 (18) |
| Skill | 1.A (7), 1.B (5), 1.C (4), 1.D (4), 2.A (6), 2.B (4), 2.C (7), 2.D (5), 3.A (6), 3.B (4), 3.C (3), 3.D (5) |
| Stimulus | command-output (5), config-table (9), figure (4), log (14), message-document (8), stem-only (20) |
| Difficulty | easy (15), hard (16), medium (29) |
| Answer | A (15), B (15), C (15), D (15) |

| Record | SHA-256 |
| --- | --- |
| Exam | `e27151380172f18f0224881077fd11ec88749f31ff3e4aa01a847c382cdb7c54` |
| Manifest | `0667c3880adde0db23bcdb06a3c0866b85389f8dcb0bbf28dae6f78da49e2893` |
| FRQ | `73d6d47bc6edef66d63e0ae2e1e34a5ae034b5f4112a6fe2ace470e7b5bb94a1` |

## Reproduce the draft

From the repository root in ENV-PY, run

```sh
make setup && make check
uv run apcy validate exams/exam-5
uv run apcy verify exams/exam-5
uv run apcy blueprint conform --complete exams/exam-5
uv run apcy keys check --complete exams/exam-5
uv run apcy compile exams/exam-5
uv run apcy compile exams/exam-5 --check
uv run python tests/test_exam_readme.py exam-5
```

The compiler writes individual question hashes, the key and alignment tables
under `build/exam-5/`. After editing the source records, refresh the counts
and hashes above before rerunning the checks.

```sh
uv run python tests/test_exam_readme.py --write exam-5
uv run pytest -q tests/test_exam_readme.py
```

In ENV-PDF with a fresh writable `/out` mount, run

```sh
TARGET=exam EXAM=exam-5 bash .github/qualify-pdf.sh
(cd /out && sha256sum -c SHA256SUMS)
```

The qualification script writes the seven documents, render report and
150 dpi page images under `/out/exam-5/pdf/`.
