# Practice Exam 2

Allow 80 minutes for Section I, a 10-minute break and 50 minutes for Section II.
The unit counts, number and sizes of shared sets, stimulus mix and difficulty
split are project assumptions under ruling R6. Timing estimates have not been
validated in a student trial. The [A4 assembly proof](page-proof.md) records
the original build reproduced at `99ed1e2`. See the [council reports](../../reviews/exam-2/)
for page checks on later revisions.

## Section I counts and record hashes

Section I has 60 questions, including 16 questions in 5 shared sets.
The reading load is 6,196 words. Estimated answering time is 3,976 seconds.

| Group | Count by value |
| --- | --- |
| Unit | 1 (6), 2 (10), 3 (14), 4 (14), 5 (16) |
| Topic | 1.1 (1), 1.2 (2), 1.3 (1), 1.4 (1), 1.5 (1), 2.1 (4), 2.2 (2), 2.3 (2), 2.4 (2), 3.1 (3), 3.2 (2), 3.3 (1), 3.4 (3), 3.5 (5), 4.1 (4), 4.2 (4), 4.3 (2), 4.4 (4), 5.1 (3), 5.2 (3), 5.3 (2), 5.4 (2), 5.5 (1), 5.6 (5) |
| Skill category | 1 (20), 2 (23), 3 (17) |
| Skill | 1.A (7), 1.B (5), 1.C (4), 1.D (4), 2.A (6), 2.B (4), 2.C (5), 2.D (8), 3.A (4), 3.B (3), 3.C (5), 3.D (5) |
| Stimulus | command-output (4), config-table (8), figure (4), log (14), message-document (10), stem-only (20) |
| Difficulty | easy (14), hard (14), medium (32) |
| Answer | A (15), B (15), C (15), D (15) |

| Record | SHA-256 |
| --- | --- |
| Exam | `14efd829c8ab340603d44d198e555722e78e200bce51474915e997317bf12477` |
| Manifest | `f998a6a08be1bdd947b86ee750ab2017bc3e35afe051744ee3df421f2b58703b` |
| FRQ | `914727d928bb467b41002e6b2714d140756df405b2a7772c839f955da147e570` |

## Reproduce the draft

From the repository root in ENV-PY, run

```sh
make setup && make check
uv run apcy validate exams/exam-2
uv run apcy verify exams/exam-2
uv run apcy blueprint conform --complete exams/exam-2
uv run apcy keys check --complete exams/exam-2
uv run apcy compile exams/exam-2
uv run apcy compile exams/exam-2 --check
uv run python tests/test_exam_readme.py exam-2
```

The compiler writes individual question hashes, the key and alignment tables
under `build/exam-2/`. After editing the source records, refresh the counts
and hashes above before rerunning the checks.

```sh
uv run python tests/test_exam_readme.py --write exam-2
uv run pytest -q tests/test_exam_readme.py
```

In ENV-PDF with a fresh writable `/out` mount, run

```sh
TARGET=exam EXAM=exam-2 bash .github/qualify-pdf.sh
(cd /out && sha256sum -c SHA256SUMS)
```

The qualification script writes the seven documents, render report and
150 dpi page images under `/out/exam-2/pdf/`.
