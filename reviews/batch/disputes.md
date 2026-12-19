# Batch disputes

## batch-opus-r1-09 · exam-3 set s02 and exam-5 set s03 · set architecture

**Finding:** batch-opus-r1-09.

**Deduction:** Diversity, −1 (Minor). Both sets are message-document sets about one account compromise. Both run LOs 1.1.C → 1.2.C → 2.1.A in that order. Both open with a likelihood or harm judgment and close by classifying a pressure tactic. The finding itself says the item decisions differ, so this is not a P20 cell repeat. The point was taken because P21 records matching set layouts.

**Change:** Nothing changed. Every cheap fix that keeps the LOs and the key grid fails:

- **Reordering inside exam 5 s03.** The keys at q35–q38 are D, C, A, A, and each changed MCQ keeps its key letter. Swapping q37 (4.2.B) and q38 (2.1.A) is the only reorder that keeps the grid. It still leaves 1.1.C → 1.2.C → 2.1.A in order, and now the three are adjacent, as in exam 3. Any other reorder changes the 15/15/15/15 grid at 35–38. Every reorder also changes which LO the blueprint slots hold.
- **Reordering inside exam 3 s02.** The keys at q27–q29 are C, B, A, all different. Any reorder changes the grid.
- **Changing the closing decision.** The EKs fix the closing tactic classification. Exam 5 q38 holds 2.1.A.6 and 2.1.A.8 (urgency and scarcity), skill 1.A, in the easy recognition slot. Exam 3 q29 holds 2.1.A.2 (pretexting), skill 1.A. A 1.A item on these EKs still identifies the tactic, so the closing move stays.
- **Changing the opening decision.** The openings are already different decisions on different EKs: exam 3 q27 compares likelihood and impact across two services (1.1.C.2, skill 1.C), and exam 5 q35 traces what the outsider obtained (1.1.C.3, skill 1.B). The likelihood-and-harm judgment the finding cites in exam 5 is q37, which is pinned to 4.2.B.1 and skill 1.C.

The finding's own candidate fix is to replace exam 5's closing 2.1.A item with another Unit 1 or Unit 4 LO. That changes the LO in a frozen blueprint slot and the exam's LO coverage. Under the brief for this round, that is a structural blueprint change, so it goes here as a dispute and not as an item edit.

**Evidence:**

- `blueprints/exam-5.yaml`, set `exam-5-s03`, slots 35 (application, 1.1.C), 36 (judgment, 1.2.C), 37 (judgment, 4.2.B) and 38 (recognition, 2.1.A).
- `blueprints/exam-3.yaml`, set `exam-3-s02`, slots 27–29 (1.1.C, 1.2.C, 2.1.A).
- `exams/exam-5/items/q35.yaml`–`q38.yaml`, fields `key` (D, C, A, A), `ek` and `skill`.
- `exams/exam-3/items/q27.yaml`–`q29.yaml`, fields `key` (C, B, A), `ek` and `skill`.
- `tests/test_blueprint_freeze.py` pins the blueprints. `uv run apcy keys check --complete` enforces the key grid.
- `reviews/batch/opus-r1-tables.md`, rows 1.1.C, 1.2.C and 2.1.A: "The item decisions differ" and "Different decisions."
