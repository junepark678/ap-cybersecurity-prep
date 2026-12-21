# SAT study collection

Start with one worksheet, check your reasoning, then use the matching guide to practice the step that gave you trouble.

| Section | Domain | Guide | Worksheet | Worked key |
| --- | --- | --- | --- | --- |
| Reading and Writing | Information and Ideas | [Textual evidence guide](guides/rw-i.md) | [Textual evidence worksheet](practice/rw-i.md) | [Textual evidence key](answers/rw-i.md) |
| Math | Problem-Solving and Data Analysis | [Rate comparison guide](guides/m-pda.md) | [Rate comparison worksheet](practice/m-pda.md) | [Rate comparison key](answers/m-pda.md) |

## Diagnose your next step

1. Try a worksheet before opening its guide or key. Write your answer, one reason and a note about any hesitation.
2. Open the key and compare your reason with the worked solution. Mark the attempt **explained**, **needs review** or **skipped**. A correct guess goes under **needs review**.
3. Write down the first step to fix. For example, “Textual evidence · needs review · I checked who acted and missed when. Next time I’ll underline every part of the claim.” Work through the guide, then cover the key and solve the worksheet again from a blank page.

## Pace a short session

For an eight-minute session, spend one minute on a first pass through each worksheet, then two minutes revisiting any uncertain answers. If you get stuck, mark the step where you stopped and move on. Use the last four minutes to check the keys and write a next step for each skill. Adjust the time on your next pass based on where you needed it.

## Read offline or print

Keep the `study-sat` directory together and open `README.md` in a local Markdown viewer. A text editor also works. To print, open and print each worksheet on its own, then print the guides or keys separately as needed. If working from paper, match the skill heading and item ID on the worksheet and key.

## Add a domain

Use the repository’s `profiles/sat/1.json` for domain and skill IDs and labels. The guides above each teach one skill. The same layout can hold the full domain list below.

| Section | Domain ID | Domain |
| --- | --- | --- |
| Reading and Writing | `RW-I` | Information and Ideas |
| Reading and Writing | `RW-C` | Craft and Structure |
| Reading and Writing | `RW-E` | Expression of Ideas |
| Reading and Writing | `RW-S` | Standard English Conventions |
| Math | `M-A` | Algebra |
| Math | `M-AM` | Advanced Math |
| Math | `M-PDA` | Problem-Solving and Data Analysis |
| Math | `M-GT` | Geometry and Trigonometry |

1. Name the guide, worksheet and key after the lowercase domain ID, such as `rw-c.md`, in `guides/`, `practice/` and `answers/`. Use the same skill headings and order in all three files. Give each practice item a stable ID such as `RW-C-01-P1` and repeat it in the key.
2. Give each skill a short method, a worked example, a plausible mistake and a correction. Change the context or the question in the practice item so students have to apply the method. Link the worksheet and key with relative paths, then add the domain to the study table when all three files are ready.
3. Follow `docs/clean-room/protocol.md`. Write passages, prompts and datasets from scratch. Record the profile path and revision used for alignment and the origin of any passage or data. For this set, the alignment comes from `profiles/sat/1.json` at `753e279f`. Both passages and both datasets are fictional and written for these lessons.
4. Solve each prompt from the worksheet alone before checking the key. Verify that each evidence question has one best answer, that every rejected option has a concrete flaw and that every numeric answer has the right value, units and direction. Say which equivalent numeric entries work when needed. Keep pacing advice tied to the study session.
5. Open the set locally, follow the links and check the worksheet in print preview by itself. Keep all information needed to solve each problem in its worksheet. Check that choices and tables fit the page and that the worked key prints separately.
