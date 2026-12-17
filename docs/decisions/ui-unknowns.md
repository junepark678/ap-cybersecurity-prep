# UI unknowns for practice exams

Astra's independent proposal for #21 at `55101a9`. The [decision table](../../specs/ui/decisions.md) gives the requirement IDs, behaviours and reasons. This record explains the choices that affect more than one screen. It uses the [certified UI files and dispositions](../clean-room/wall-log.md#ui-verification-for-20) and the [exam format](../../specs/exam-format.md). It makes no claim about an unobserved reference screen.

## Section II alternatives

A student may need to compare a log row with a rule, write part of an answer and then check the same row again. The design keeps the student's place in both the evidence and the response.

| Choice | Alternative considered | Why the alternative lost |
|---|---|---|
| Side-by-side panes with a movable divider (DEC-54) | A single column or separate top-level source and response tabs | A long scroll or view change would hide the prompt or the evidence during comparison. A fixed split would leave wide logs cramped even when a prompt is short. |
| Source tabs plus All sources (DEC-55) | One scrolling list alone | Students would have to find the same source repeatedly. A tab returns to the exact row, while All sources keeps continuous reading available. |
| Five labelled editors (DEC-56) | One shared response box | The student would have to maintain every part heading. The review page could only flag an empty answer as a whole without guessing how the student labelled it. |
| One editor per letter, with student-written subpart labels (DEC-56) | One additional scratch editor | A sixth box would make it unclear which text belongs to the response. The five lettered parts are stable across forms even when the scoring split changes. |
| A review page listing parts (DEC-60, DEC-61) | End directly from the working view or mark the whole question | A list can point to an empty part without suggesting that any answer is correct. A question-wide mark cannot identify a particular gap. |

An example check starts on part B. Scroll a log horizontally, switch to a policy tab, then return to the log. Its row numbers and both scroll offsets should survive. In All sources the same row should carry its saved highlight. The typed answer and caret position in B should survive all three tab changes. Dragging the divider past either limit should stop at 30% or 70%.

## Starts, deadlines and recovery

The suggested second introduction would put a step between the break and the question. The [certified transitions](../../specs/ui/flow-tools-section-2.md#32-our-state-list) retire S7. DEC-20 puts the second set of directions inside the working view. DEC-26 keeps both ways of leaving the break immediate under R17 and constraint 8.

| Check | Expected result |
|---|---|
| Spend two minutes on the Section I introduction, then start. | Question 1 opens at 80:00. |
| Hide the clock at 5:01. At 5:00 use the timer shortcut twice. | The clock becomes red and visible. The first press closes the original warning. The second leaves the digits visible and Hide disabled. |
| Go from part E to review with one blank part. Press Next there, then Escape. | Review shows the blank letter. Only the second Next opens the R10 confirmation. Escape restores review with the deadline unchanged. |
| Confirm an early end of Section I. Skip the break immediately. | The ten-minute break starts at confirmation. Skip Break opens part A at 50:00. Section I cannot be reopened. |
| Wait beyond the scheduled break. | The display stays at 0:00 until Resume Testing Now opens part A at 50:00. |
| Take an unscheduled break from either review screen. | Resume Testing returns to that review screen if time remains, as required by #20 E-2. Expiry instead opens the scheduled break or completion. |
| Exit Section I, then resume four minutes after its deadline. Repeat with a return twelve minutes after the deadline. | The first return shows 6:00 of break time. The later return shows 0:00 with the resume control. Neither starts Section II. |
| Exit Section II and resume after its deadline while offline. | Completion opens with the saved attempt. The app offers no upload. Both home controls preserve the same attempt. |

## Coverage and handoff

The [shell list](../../specs/ui/shell-and-section-1.md#unknowns) has 57 distinct table IDs plus an inline reference to the measured focus ring. The [flow list](../../specs/ui/flow-tools-section-2.md#11-unknowns) has 57 distinct IDs. Each has one decision row, including the repeated review and line-reader entries. The table also covers six additional YAML records with open states or unverified behaviour, including #20 E-1's selection prerequisite. Its inactive state is a practice choice.

The warning in DEC-24 is original text under #20 F-20. DEC-28 and DEC-31 include the exit and completion controls from the full indices under #20 E-3. R2 fixes the separator's function and placement. B0.4 owns its original colour order and dash lengths. Results and further practice options remain with B3.1.
