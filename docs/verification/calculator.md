# Desktop yes, phone no

Acceptance on 28 December 2026 for #720, #718 and #721. The desktop can go out. Hold the phone for one fault that changes the apparent value of an answer. The three last phone fixes all held on the signed build.

## The power of ten can disappear

Set Android text size to 200% and hold the phone upright. Open the calculator on a Math question. Enter 1 divided by 3 to the power 15. At ordinary size the result is 6.969171938 × 10⁻⁸. At 200% the visible number starts with 6.9691719 and ends at the screen edge. **All of × 10⁻⁸ is missing.** The unit is missing too. This happened over the question and on scratch paper. Swiping sideways did not reveal the rest. The calculation itself was right.

On a 411 CSS pixel screen the result extended from about 219 to 548, with the unit starting at 552. In `app/src/shell/phone/paper/paper.css` lines 156–160 the rows hide horizontal overflow and the end gets at most 55%. The unbroken result sets its own size in `app/src/calculator/ui/Calculator.css` lines 211–214. It reached 38.25 px despite the cap on the parent.

Keep the fix local to the phone row in `app/src/shell/phone/paper/Calculator.tsx` lines 157–175 and its CSS. Apply the phone text cap to the result itself. If it still needs more room, give the whole result and unit a line below the expression. Verify that both ends, including the exponent, fit at 200% with the keys open.

## Files checked

The candidate came from `1b40e41459cbbb723a10bd79fddff0d25a395589`. The acceptance branch started at `75c29ec72`. Only tests changed between them. The previous phone release came from `1f576958fbcccfd658b25a486bb960ce0da90ae0` and the earlier desktop from `6f029caab3c93f67a7d58218e2ae83327e22b17d`.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| Earlier Practice_Exam-release-x86_64.AppImage | 91,609,592 | `daa9ed465b9511ec3a880ba771c1df9cc8a85b3bd5cd1c24829dfcffd38076bf` |
| Candidate Practice_Exam-release-x86_64.AppImage | 91,662,840 | `5d13681717e30c98beca2c8325c761e4c154de8cd41520cc6b7af29b59f6c0cb` |
| trainer-0.1.0-29973372-x86_64.apk | 13,484,944 | `0553957efbdf4fb55c4541a5905fc1fb9cdcec638ba2bfe144dcdf3b49b714df` |
| trainer-0.1.0-29974114-x86_64.apk | 13,624,208 | `3051677b038d6b4884f04e8af7c2413b4374b8a3e745d5290474017d9be91597` |
| trainer-0.1.0-29973372-arm64.apk | 12,870,550 | `71dd6cbcaba6d9e8c80a473427d1083cd79da963a42770a39341c1211fc30cd1` |
| trainer-0.1.0-29974114-arm64.apk | 13,009,814 | `97839264d9b62d049ebb20c17d2d5180ed512f7e3beb2830f1635fe6b253e699` |
| Earlier Practice_Exam-dev-x86_64.AppImage | 88,332,792 | `c5f8b95eb8cf3f6aac3d3d6c71a3eed1713be15129b2869b72adb2634ab55e97` |
| Candidate Practice_Exam-dev-x86_64.AppImage | 88,816,120 | `410594bc6eb8b73d5fbf82d9be942c1551917cc52f8f5d6e37f5ddd83b2dc5ea` |

The hashes matched the manifests. All four APKs verified with certificate SHA-256 `f3a156de1e39957137989acf5b03f959c48ea5000236a46082e85d6c72d0c932`. The earlier bank was `65d0057d41a871e7` and the candidate bank was `15407874464b7f8a`.

I used synthetic learners and isolated desktop profiles. I ran the extracted release AppImages with their WebDriver kits, in the app's WebKit with the minified code. On Android 17 I used the signed x86_64 APKs on the 1080 × 2412 API 37 emulator. Local copies of the Android drivers used the bound device tool for input. The drivers read the document to locate controls and check results. The set controller supplied repeatable question sequences.

## Updates and records

| Check | Result | What happened |
| --- | --- | --- |
| Phone update in place | Holds | The year contained 3,344 answers. All 4,045 lines in 17 files at update were still present byte for byte, with one new device line. No first run. Next up opened the same set and question with the same answer chosen. Check saved it. |
| Crossed-out choice | Does not hold | The strike alone disappeared. The earlier build kept it in a temporary map. See below. |
| Folder after update | Holds | The app read six incoming lines and wrote its own changes without asking for access again. Sync showed 3,350 answers and Up to date. |
| Launcher | Holds | The same four shortcuts were registered. The pinned widget survived, changed from 100 due to 99 with a new skill after an answer, and Start opened a question. |
| Desktop learner and unfinished BC exam | Holds | The old profile opened in the candidate with the same answers, rows, graph, slider at 3 and three pairs fitted to 3x + 1 with r² = 1. After adding 6 + 7 = 13 and saving, the old app reopened all four rows, table and attempt. The learner's records also survived the round trip. |
| Both candidates, two days | Holds | Five answers per device per day. Apart the first day, together the second. Both had the same 29 lines including 20 answers. All 128 strengths and due dates agreed. |
| New phone and earlier desktop | Holds | Three more answers each. Both had the same 36 lines including 26 answers, the same skills and Up to date. No refusals or duplicates despite the different banks. |
| Stop and reopen | Holds | After stopping the app, Continue restored the partial answer, typed lines, ink signs, rows and stored a = 3. The next a + 1 gave 4. |
| Private scratch work | Holds | A separate sync with a distinctive number and a power on the paper left 39 lines in each folder copy. Neither the work nor its storage keys appeared there. |
| Network and manifest | Holds | The permission and receiver lists agreed. There was no INTERNET permission. Thirty socket samples and a trace of 1,143 calls found no app internet socket. |

I advanced the test clocks across two dates and copied changed files between the two replicas of one plain folder. I compared the actual lines and derived skills separately when the bank identifiers differed.

The lost strike can wait. Select one option on 29973372, strike a different one and update with the question open. In that release, `app/src/screens/trainer/set/strike.ts` lines 74–82 kept strikes in memory. Only the old writer could have saved them before the update. The candidate cannot recover an unwritten strike. The candidate already stores strikes with the local question notes. No migration can restore this one.

## Desktop calculator

For graph coordinates I stepped through the points with the graph's keyboard command and read the announced labels. I zoomed out when an extremum was outside the initial view.

| Check | Result | Evidence in the release AppImage |
| --- | --- | --- |
| A. Missing zeros | Holds | All zeros, turns and crossings with y = 2 on ten polynomial graphs agreed with mpmath, including all five previously failing cubics and quartics. The zeros at 1.5321 and ±2 were present. |
| B. Derivatives near poles | Holds | At zero the five derivatives gave 1, −0.25, −1, 2 and −0.25. The rational functions had roots at −0.23607 and 4.2361, −1 and 3, and 0 and 6 respectively. Both derivative orders of 5/(1 − x) had points. |
| C. Integrals using f′ | Holds | All ten lengths and ten distances agreed with mpmath. Sine on [0, π] gave length 3.820197789. The extra polar length for 2 + 2 cos θ was 8. |
| D. Reopen on the next question | Holds | Using k in the Trainer left the earlier results 4 and 56 alone. The new sum gave 7 on its own row. |
| E. Escape in a slider endpoint | Holds | In the exam and Trainer, Escape cancelled the edit to 55, kept the range −10 to 10 and returned focus to the row. The next n went to the calculator. |
| F. Precision at crossings | Holds | The circle crossings included x = ±2.1213 and (−1.4955, 3.7099). The integral crossing was (−2.9713, −0.16950). |
| G. Constant polar radius | Holds | The circle r = 2 met r = 3 + 2 cos θ at (−1, ±1.7321). |
| H. Cardioid pole | Holds | Both a click at the origin and the point list gave (0, 0) at θ = 3.1416 for r = 2 + 2 cos θ. |
| Smoke and launch | Holds | The supplied smoke log reported 47 and 17 passes with no failures. All 14 launch rows passed, including seven release runs across Ubuntu, Debian, Fedora, Alpine, Plasma and paths with spaces and tabs. I read those logs and did not repeat the runs. |

For A I compared the number and coordinates of the points with real roots of the polynomial, its derivative and the polynomial minus 2. For C I integrated √(1 + f′²) and the absolute value of f′ independently at 36 digits of precision, splitting the intervals at derivative zeros. The inputs included sine, cosine, polynomials, x exp(−x) and log(1 + x²).

## Phone calculator and scratch paper

I used touches with gesture navigation, including strokes for handwriting. For a, b and c I checked the signed app itself.

| Check | Result | Evidence |
| --- | --- | --- |
| a. Turn with number keys up | Holds | Eight round trips. Short question and long table, 100% and 130%, each with and without the calculator. The answer field stayed between the bar and the keys and the rows cleared the bar, including on the way back. |
| b. Dot first | Holds | Each of 20 slow sequences of dot, bar and dot made one ÷. |
| c. Hints at 200% | Holds | On paper and calculator, Math and BC, upright and sideways, the flick hints cleared the main signs. |
| N1. Edges | Holds | From both halves of the top row at 5, 15 and 29 dp from either side, no system Back and no stuck key. I included the margin, gaps and the number pad. |
| N2. Duplicate chips | Holds | Twenty taps on a numeric chip gave twenty copies on paper and twenty in the calculator. |
| N3. Answer visibility | Holds | The short and long questions both passed a. |
| N4. Prime | Holds | A sideways flick on the point wrote x′ after x. |
| N5. Integral bounds | Holds | An upward flick opened the bounds. I entered 0, 4 and the integrand. |
| N6. Negative denominator | Holds | The minus sign stayed with 2 below 6. |
| N7. Nested powers | Holds | Both square and cube worked on x inside the exponent of e. |
| N8. Enter mid-line | Holds | With the caret after the first digit in 123, Enter began a fresh line. |
| N9. Stored value | Holds | After three more rows a + 1 still gave 4 for a = 3. |
| N10. Slow strokes | Holds | The strokes of = and + joined even with a pause. See also b. |
| N11. Trig zeros | Holds | In radians sin π and cos(π/2) displayed zero. |
| N12. Fraction spacing | Holds | Consecutive x/2 and x/3 each had a distinct 60 px line with clear space between them. |
| N13. Figure and text | Holds | The figure shrank to 168 px while the words remained visible. |
| Four worked questions | Holds | I wrote out two SAT Math and two Calculus BC solutions, using ink on one and the calculator on two. All four answers were judged right. |
| Fifteen sums in each unit | Holds | Sine, cosine and tangent at 1, 2, 3, 30 and 60 in degrees and radians gave 30 numbers matching mpmath. |
| Large results at 200% | Does not hold | The screen cut off an entire power of ten. See the reproduction above. |
| Every page in light and dark | Holds | I inspected onboarding, placement, level, Practice, question and feedback, Result, Skills, skill, sheet, focus, Progress, Settings, Sync and its guide, packs, starred skills, flags, reset, licenses and one license text. I also looked at all three keyboards. The packs page showed a deliberately invalid pack. Result followed a two-question set. |
| Three-button navigation | Holds | At 200% sideways I could use BC paper and the calculator. The short product 6 × 7 showed 42. |

## Cold starts and limits

I alternated old and new five times. Each turn started with a fresh install. I discarded the initial launch and the first read of the same 4,043-line year, then stopped the app and measured the next launch. Android reported both times. Host load ranged from 4.3 to 11.8. The fully drawn times overlapped.

| Signed x86_64 build | First frame, median (range), ms | Fully drawn, median (range), ms | Fully drawn in run order, ms |
| --- | ---: | ---: | --- |
| 29973372 | 269 (254–366) | 931 (827–1,195) | 878, 827, 1,195, 944, 931 |
| 29974114 | 284 (255–305) | 927 (841–960) | 841, 850, 927, 960, 936 |

I did not run the arm64 APKs, a physical phone, a real Syncthing service, or any personal profile. I checked the four shortcut registrations without launching every shortcut. The restart check used the device tool to stop the app. I did not simulate power loss during a write. These timings describe this shared host and emulator only.
