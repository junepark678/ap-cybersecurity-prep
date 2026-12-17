# Exam fixtures

Owned by milestone A0.3 (content and exam-package contracts). Store synthetic fixtures for exam tooling here.

- `fx-mini`: 8 questions and a small free-response question.
- `fx-full`: 60 questions and a six-source free-response question worth 14 points.
- `fx-verify` (milestone A0.5): 18 questions whose answers are computable (16 with verification hooks, 2 conceptual) and the `fx-mini` free-response question. Check the keys with `uv run apcy verify exams/fixtures`.

Each has canonical YAML records and a hand-checked `package.json`. All wording is invented placeholder text. The stress cases and their question numbers are listed in `docs/contracts.md`. Check them with `uv run apcy validate exams/fixtures`. `uv run apcy frq gate` checks every FRQ; `fx-mini` and `fx-verify` carry a partial FRQ (parts A and B) and are exempt from the A to E, 14-point and skill-category rules at their fixture path only.
