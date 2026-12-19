# Practice Exam 3

Allow 80 minutes for Section I, a 10-minute break and 50 minutes for Section II.
The unit counts, number and sizes of shared sets, stimulus mix and difficulty
split are project assumptions under ruling R6. Timing estimates have not been
validated in a student trial. The [A4 assembly proof](page-proof.md) records
the original build reproduced at `99ed1e2`. See the [council reports](../../reviews/exam-3/)
for page checks on later revisions.

## Section I counts and record hashes

Section I has 60 questions, including 16 questions in 5 shared sets.
The reading load is 6,217 words. Estimated answering time is 4,007 seconds.

| Group | Count by value |
| --- | --- |
| Unit | 1 (6), 2 (10), 3 (14), 4 (14), 5 (16) |
| Topic | 1.1 (2), 1.2 (1), 1.3 (1), 1.4 (1), 1.5 (1), 2.1 (4), 2.2 (2), 2.3 (2), 2.4 (2), 3.1 (3), 3.2 (2), 3.3 (2), 3.4 (2), 3.5 (5), 4.1 (3), 4.2 (3), 4.3 (3), 4.4 (5), 5.1 (3), 5.2 (3), 5.3 (1), 5.4 (2), 5.5 (2), 5.6 (5) |
| Skill category | 1 (18), 2 (23), 3 (19) |
| Skill | 1.A (6), 1.B (6), 1.C (3), 1.D (3), 2.A (8), 2.B (4), 2.C (6), 2.D (5), 3.A (8), 3.B (3), 3.C (4), 3.D (4) |
| Stimulus | command-output (5), config-table (10), figure (4), log (13), message-document (8), stem-only (20) |
| Difficulty | easy (16), hard (15), medium (29) |
| Answer | A (15), B (15), C (15), D (15) |

| Record | SHA-256 |
| --- | --- |
| Exam | `1d5016e23200190e52b52410bc0b141030a037de83682135715240b4bbb275cf` |
| Manifest | `9e2d04a35fd4afef8c36a3ffcca1802d85c269ad5e508c995f4f812507b8e3ed` |
| FRQ | `58e39514a8a6c7afedaaa1296134c577770ca3351fc06f8db7c5bf84b57d3f61` |

## Reproduce the draft

From the repository root in ENV-PY, run

```sh
make setup && make check
uv run apcy validate exams/exam-3
uv run apcy verify exams/exam-3
uv run apcy blueprint conform --complete exams/exam-3
uv run apcy keys check --complete exams/exam-3
uv run apcy compile exams/exam-3
uv run apcy compile exams/exam-3 --check
uv run python tests/test_exam_readme.py exam-3
```

The compiler writes individual question hashes, the key and alignment tables
under `build/exam-3/`. After editing the source records, refresh the counts
and hashes above before rerunning the checks.

```sh
uv run python tests/test_exam_readme.py --write exam-3
uv run pytest -q tests/test_exam_readme.py
```

In ENV-PDF with a fresh writable `/out` mount, run

```sh
TARGET=exam EXAM=exam-3 bash .github/qualify-pdf.sh
(cd /out && sha256sum -c SHA256SUMS)
```

The qualification script writes the seven documents, render report and
150 dpi page images under `/out/exam-3/pdf/`.
