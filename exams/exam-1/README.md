# Practice Exam 1

Allow 80 minutes for Section I, a 10-minute break and 50 minutes for Section II.
The unit counts, number and sizes of shared sets, stimulus mix and difficulty
split are project assumptions under ruling R6. Timing estimates have not been
validated in a student trial. This pilot still requires council review.

## Section I counts and record hashes

Section I has 60 questions, including 16 questions in 5 shared sets.
The reading load is 5,903 words. Estimated answering time is 3,990 seconds.

| Group | Count by value |
| --- | --- |
| Unit | 1 (6), 2 (10), 3 (14), 4 (14), 5 (16) |
| Topic | 1.1 (1), 1.2 (2), 1.3 (1), 1.4 (1), 1.5 (1), 2.1 (3), 2.2 (3), 2.3 (1), 2.4 (3), 3.1 (3), 3.2 (1), 3.3 (2), 3.4 (3), 3.5 (5), 4.1 (3), 4.2 (4), 4.3 (2), 4.4 (5), 5.1 (3), 5.2 (3), 5.3 (2), 5.4 (2), 5.5 (1), 5.6 (5) |
| Skill category | 1 (18), 2 (24), 3 (18) |
| Skill | 1.A (6), 1.B (5), 1.C (3), 1.D (4), 2.A (7), 2.B (6), 2.C (6), 2.D (5), 3.A (5), 3.B (4), 3.C (4), 3.D (5) |
| Stimulus | command-output (5), config-table (10), figure (4), log (13), message-document (8), stem-only (20) |
| Difficulty | easy (16), hard (15), medium (29) |
| Answer | A (15), B (15), C (15), D (15) |

| Record | SHA-256 |
| --- | --- |
| Exam | `681044229fb0d9994430a38f04c825911c1c27177a5d49e16759897bc72e9d4f` |
| Manifest | `2ecb5061eed7458fdf9e58bece2204136028d5c2815ce51bac626ecf3a8449c7` |
| FRQ | `c5866c5c639691f9613b72ae98453b11a3f72143d2abbee356497d0a70019def` |

## Reproduce the pilot

From the repository root in ENV-PY, run

```sh
make setup && make check
uv run apcy validate exams/exam-1
uv run apcy verify exams/exam-1
uv run apcy blueprint conform --complete exams/exam-1
uv run apcy keys check --complete exams/exam-1
uv run apcy compile exams/exam-1
uv run apcy compile exams/exam-1 --check
uv run python tests/test_exam_readme.py
```

The compiler writes individual question hashes, the key and alignment tables
under `build/exam-1/`. In ENV-PDF with a fresh writable `/out` mount, run

```sh
TARGET=exam EXAM=exam-1 bash .github/qualify-pdf.sh
(cd /out && sha256sum -c SHA256SUMS)
```

The seven documents, render report and 150 dpi page images are under
`/out/exam-1/pdf/`.
