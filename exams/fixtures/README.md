# Exam fixtures

Owned by milestone A0.3 (content and exam-package contracts). Store synthetic fixtures for exam tooling here.

- `fx-mini`: 8 questions and a small free-response question.
- `fx-full`: 60 questions and a six-source free-response question worth 14 points.

Each has canonical YAML records and a hand-checked `package.json`. All wording is invented placeholder text. The stress cases and their question numbers are listed in `docs/contracts.md`. Check them with `uv run apcy validate exams/fixtures`.
