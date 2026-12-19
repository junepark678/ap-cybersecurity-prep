# Practice Exam 4

Allow 80 minutes for Section I, a 10-minute break and 50 minutes for Section II.
The unit counts, number and sizes of shared sets, stimulus mix and difficulty
split are project assumptions under ruling R6. Timing estimates have not been
validated in a student trial. The [A4 assembly proof](page-proof.md) records
the original build reproduced at `99ed1e2`. See the [council reports](../../reviews/exam-4/)
for page checks on later revisions.

## Section I counts and record hashes

Section I has 60 questions, including 16 questions in 5 shared sets.
The reading load is 6,439 words. Estimated answering time is 4,048 seconds.

| Group | Count by value |
| --- | --- |
| Unit | 1 (7), 2 (10), 3 (13), 4 (14), 5 (16) |
| Topic | 1.1 (1), 1.2 (1), 1.3 (2), 1.4 (2), 1.5 (1), 2.1 (4), 2.2 (3), 2.3 (1), 2.4 (2), 3.1 (3), 3.2 (1), 3.3 (2), 3.4 (2), 3.5 (5), 4.1 (3), 4.2 (3), 4.3 (3), 4.4 (5), 5.1 (3), 5.2 (3), 5.3 (2), 5.4 (2), 5.5 (1), 5.6 (5) |
| Skill category | 1 (19), 2 (23), 3 (18) |
| Skill | 1.A (7), 1.B (5), 1.C (3), 1.D (4), 2.A (6), 2.B (4), 2.C (7), 2.D (6), 3.A (5), 3.B (4), 3.C (5), 3.D (4) |
| Stimulus | command-output (5), config-table (10), figure (4), log (12), message-document (9), stem-only (20) |
| Difficulty | easy (14), hard (15), medium (31) |
| Answer | A (15), B (15), C (15), D (15) |

| Record | SHA-256 |
| --- | --- |
| Exam | `20175a72846eccaf9c03013ab8d4460a6a024bce6a0b270438a9faa6585893af` |
| Manifest | `a06c82c3c39ca3f2e12aa79adbf77b68b3a4c57ce327db11c76c01c7779782b6` |
| FRQ | `7fc91b8c15c007df84e46e7274bd367ae2ac9f4bea0229145e1a740bb108be8a` |

## Reproduce the draft

From the repository root in ENV-PY, run

```sh
make setup && make check
uv run apcy validate exams/exam-4
uv run apcy verify exams/exam-4
uv run apcy blueprint conform --complete exams/exam-4
uv run apcy keys check --complete exams/exam-4
uv run apcy compile exams/exam-4
uv run apcy compile exams/exam-4 --check
uv run python tests/test_exam_readme.py exam-4
```

The compiler writes individual question hashes, the key and alignment tables
under `build/exam-4/`. After editing the source records, refresh the counts
and hashes above before rerunning the checks.

```sh
uv run python tests/test_exam_readme.py --write exam-4
uv run pytest -q tests/test_exam_readme.py
```

In ENV-PDF with a fresh writable `/out` mount, run

```sh
TARGET=exam EXAM=exam-4 bash .github/qualify-pdf.sh
(cd /out && sha256sum -c SHA256SUMS)
```

The qualification script writes the seven documents, render report and
150 dpi page images under `/out/exam-4/pdf/`.
