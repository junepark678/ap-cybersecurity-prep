# Exam fixtures

Owned by milestone A0.3 (content and exam-package contracts). Store synthetic fixtures for exam tooling here.

- `fx-mini`: 8 questions and a small free-response question.
- `fx-full`: 60 questions and a six-source free-response question worth 14 points.
- `fx-verify` (milestone A0.5): 18 questions whose answers are computable (16 with verification hooks, 2 conceptual) and the `fx-mini` free-response question. Check the keys with `uv run apcy verify exams/fixtures`.

Each has canonical YAML records and a hand-checked `package.json`. All wording is invented placeholder text. The stress cases and their question numbers are listed in `docs/contracts.md`. Check them with `uv run apcy validate exams/fixtures`. `uv run apcy frq gate` checks every FRQ; `fx-mini` and `fx-verify` carry a partial FRQ (parts A and B) and are exempt from the A to E, 14-point and skill-category rules at their fixture path only.

Schema-v2 plan fixtures (`plan.json` and `keys/`) compile with `uv run apcy compile-plan exams/fixtures/<form> -o app/e2e/fixtures/plans/<form>`. `fx-bc-score` (#361) is a synthetic Calculus BC form of four parts, 42 keyed questions and six written questions whose 16 criteria are worth 19 points; one written question names no subject. Its keys cycle A to D, and every criterion text and worked answer is invented placeholder text. A test checks that its compiled copy is current. `fx-bc-frq` (#360, ADR 0006) is a synthetic handwritten free-response form of two parts and six paper questions, each written in three or four lettered parts. A graphing calculator is allowed in the first part and none in the second, which includes the first to read. One prompt has a described table and one a described flow diagram. Its prompts, worked answers and rubric lines are invented placeholder text. Its compiled copy, which a test checks, drives `e2e/frq-paper.spec.ts`, and `apcy render` prints its response booklets.
