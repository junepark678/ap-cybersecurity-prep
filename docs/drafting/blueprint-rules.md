# Blueprint rules

The rules every exam blueprint (`blueprints/`) and every drafted exam must meet. This file is the single written source for the rule values; `apcy blueprint check`, `apcy blueprint conform` and `apcy keys check` enforce them, and the constants file in `tools/apcy/` mirrors these numbers.

These numbers are enforced by A0.6 (#7) and consumed by A2.2 (#23). Where the course description is silent they are **assumptions**, accepted by ruling R6 in the tracker's Decisions log (#1). Every document that repeats them (the exam-format spec, the blueprint notes, the README) labels them as assumptions, and A0.6 keeps them in one constants file so a later correction is a one-file change.

**Which rules are R6 assumptions.** The course description fixes the section format (60 questions, one FRQ, the timings and weights) and the framework. It does not publish the following, so every value below for them is an R6 assumption:

- unit allocations (the unit counts and their ranges)
- skill-category splits
- item-set count and size, and how many questions sit in sets
- the stimulus mix and the number of stimulus-backed questions
- the difficulty split
- the key distribution
- the reading load and the timing budget
- the Section II point splits (ruling R3)

**Relation to `specs/exam-format.md`.** That spec's Assumptions section gives the nominal per-form targets and allows a form-specific difference when one is noted. This file narrows those targets into checkable ranges. Where this file lets a form depart from a nominal target (the skill splits), the departure is the form-specific difference the spec allows, and each exam's blueprint records it.

**Per exam, Section I (60 questions, four options A–D, one best answer)**

| Rule | Value |
| --- | --- |
| Unit counts (target; allowed range) | Unit 1: 6 (5–8); Unit 2: 10 (9–12); Unit 3: 14 (12–15); Unit 4: 14 (12–15); Unit 5: 16 (14–17) |
| Topic coverage | Each of the 24 topics has at least 1 question; no topic has more than 5 |
| LO use | No LO more than twice in one exam |
| Skill categories 1, 2, 3 | Nominal 20 / 20 / 20, as in the exam-format spec. Each exam's actual split stays within 15–24 per category, and the five exams use five different splits. Each exam's blueprint records its split as a form-specific difference |
| Skill letters | Within each category no letter (A–D) falls below 15% of that category across the exam, except 3.B which needs at least 1 |
| Skill category 4 | Not assessed; no question is tagged with it |
| AI-support questions | 3–6 per exam whose stimulus is an AI tool's output, alert or recommendation; a slot with no stimulus (stem-only) does not count |
| Item sets | Exactly 5 sets of 3–4 questions sharing one stimulus (as in the exam-format spec); 15–18 questions in sets; a set's questions are consecutive; sets sit between questions 15 and 55; set positions differ between exams |
| Stimulus mix (target ±2) | logs 13; configuration or tables 10; messages or documents 8; command or crypto output 5; figures 4 (40 stimulus-backed questions, set questions included, as in the exam-format spec); stem-only or one-sentence scenario 20 |
| Keys | Every slot has a planned key. Exactly 15 per letter; longest run 3, at most two runs of 3; no repeating pattern of period p (2–6) spanning at least max(8, 2p) consecutive questions; a set never uses one letter for all its questions |
| Option order | `natural-numeric` (ascending) for numeric or ordered options; `alpha` for short term lists; `free` otherwise. Key balance is reached by choosing which slot carries which letter, never by breaking natural order |
| Difficulty | E/M/H about 15/30/15 ("about" means each count within ±2 of its target); first 8 questions E or M; each 15-question quarter has 3–5 H |
| Timing budget | Sum of estimated seconds at most 4,400 |
| Reading load | 5,500–7,000 words, a shared stimulus counted once; within ±8% of the five-exam mean |

**Across the five exams**

- Every one of the 79 LOs appears at least twice in the batch; at least 60% of the 335 EK ids are the stated basis of some key.
- Two questions on the same LO differ in at least two of `task_shape`, `evidence_kind`, `direction`.
- Any two key grids differ in at least 40 of 60 positions.
- Mean difficulty index (E=1, M=2, H=3) of each exam is within ±0.1 of the batch mean.
- No organization, setting, person, hostname, username, domain, file name or address block is shared between exams (scenario registry). Study material uses its own namespace.
- The eleven drafting clusters of A3 together cover exactly 300 slots: 220 standalone questions in A3.1–A3.9 and 80 questions in sets in A3.10 and A3.11. No cluster owns more than 45 slots (A2.2, #23). The per-cluster figures in those issues are estimates; the frozen blueprint is the authority.

**Per exam, Section II**

- One device; 5–6 row-numbered sources about it; parts A–E; 14 criteria worth 0 or 1 each; task verbs Identify, Explain, Describe, Determine, Write; only skill categories 2 and 3.
- At least one "Write" criterion that requires a command.
- At least one criterion that needs two sources read together.
- Exams 1–3 use the 2/2/3/3/4 point split across A–E. Exams 4 and 5 use different splits (each part 2–4 points, 14 in total) and a different mapping of source types to parts, so the batch does not train one fixed pattern. (Ruling R3.)
- Across the batch no two FRQs share: the device type, the password-attack variant, the second attack, the firewall failure mode, or the permission task.
