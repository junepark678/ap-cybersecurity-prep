# Desktop yes, phone yes

Acceptance on 28 December 2026 for #720, #718 and #721. The desktop stays at `1b40e4145`. The signed phone build 29974210 from `7cea8cfea` fixes the missing exponent in 29974114.

## The power of ten stays in view

At 200% text, 29974114 showed only the beginning of the answer to `1/3^15` on the upright phone. In 29974210 I could read **6.969171938 × 10⁻⁸** and the angle unit together. With a minus sign in front, the sign and the last digit of the exponent were both visible.

I checked the active row over the question, on scratch paper and above the number pad, upright and sideways, at 100%, 115%, 130% and 200%. I compared the digits and measured the result, exponent and unit against the row and screen edges. I also inspected screenshots. `10^20/7` gave 1.428571429 × 10¹⁹ and `123456789*987654321` gave 1.219326311 × 10¹⁷. As I typed the product one key at a time, the result moved below the expression once and stayed there.

Tapping the decimal for one third showed the whole fraction. The stored value of `a = 1/3^15` fit its strip. The short calculations `6*7` and `0.9/3*2` still showed 42 and 0.6 beside the expression.

## Files checked

The desktop and the first phone build (29974114) came from `1b40e41459cbbb723a10bd79fddff0d25a395589`. Phone build 29974210 came from `7cea8cfeab89247afaf93e5e8114ad2c4d9a9bf2`. Only four phone calculator and paper files changed under `app/src` between those builds. The previous phone release came from `1f576958fbcccfd658b25a486bb960ce0da90ae0` and the earlier desktop from `6f029caab3c93f67a7d58218e2ae83327e22b17d`.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| Earlier Practice_Exam-release-x86_64.AppImage | 91,609,592 | `daa9ed465b9511ec3a880ba771c1df9cc8a85b3bd5cd1c24829dfcffd38076bf` |
| Candidate Practice_Exam-release-x86_64.AppImage | 91,662,840 | `5d13681717e30c98beca2c8325c761e4c154de8cd41520cc6b7af29b59f6c0cb` |
| trainer-0.1.0-29973372-x86_64.apk | 13,484,944 | `0553957efbdf4fb55c4541a5905fc1fb9cdcec638ba2bfe144dcdf3b49b714df` |
| trainer-0.1.0-29974114-x86_64.apk | 13,624,208 | `3051677b038d6b4884f04e8af7c2413b4374b8a3e745d5290474017d9be91597` |
| trainer-0.1.0-29974210-x86_64.apk | 13,628,304 | `7b292995a6c19f18bb842c3604669a2ccab380f3daf52b3d46b4471e46c91920` |
| trainer-0.1.0-29973372-arm64.apk | 12,870,550 | `71dd6cbcaba6d9e8c80a473427d1083cd79da963a42770a39341c1211fc30cd1` |
| trainer-0.1.0-29974114-arm64.apk | 13,009,814 | `97839264d9b62d049ebb20c17d2d5180ed512f7e3beb2830f1635fe6b253e699` |
| trainer-0.1.0-29974210-arm64.apk | 13,013,910 | `aef69c829aa9de72b2100ceaa3e7dc1b1f6bd581d184ec9a588ce5059f0a08d6` |
| Earlier Practice_Exam-dev-x86_64.AppImage | 88,332,792 | `c5f8b95eb8cf3f6aac3d3d6c71a3eed1713be15129b2869b72adb2634ab55e97` |
| Candidate Practice_Exam-dev-x86_64.AppImage | 88,816,120 | `410594bc6eb8b73d5fbf82d9be942c1551917cc52f8f5d6e37f5ddd83b2dc5ea` |

The hashes matched the manifests. All six APKs had the same permissions and verified with certificate SHA-256 `f3a156de1e39957137989acf5b03f959c48ea5000236a46082e85d6c72d0c932`. The earlier bank was `65d0057d41a871e7`. Both calculator builds used `15407874464b7f8a`.

I used synthetic learners and isolated desktop profiles. I ran the extracted release AppImages with their WebDriver kits, in the app's WebKit with the minified code. On Android 17 I used the signed x86_64 APKs on the 1080 × 2412 API 37 emulator. Local copies of the Android drivers used the bound device tool for input. The drivers read the document to locate controls and check results. The set controller supplied repeatable question sequences.

## Updates and records

I installed 29974210 over 29973372 and separately over 29974114 with a typed answer waiting to be checked. Each learner had 3,344 saved answers. All 4,046 lines in the 14 log files survived byte for byte in each update. Each record gained one line. Both updates reopened the same set and question with the typed answer. From 29974114 both lines on the paper and both calculator rows came back too.

The table below records the first acceptance with phone build 29974114. I did not repeat the folder, launcher, desktop, sync or network tests on 29974210.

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

The table records the signed 29974114 tests with gesture navigation, except for the row marked 29974210. I used touches, including strokes for handwriting.

On 29974210 at 100% and 200%, the fifth filled row and its caret stayed above the keys. Enter kept the last three completed rows. With 7 above, `ans + 1` gave 8. The angle button switched to degrees and back. One third changed to a fraction and back. I turned the phone both ways with the calculator open, with and without the number pad. Tapping the vertex of the graph of x² showed (0, 0).

At both sizes ten quick taps on a number chip wrote ten copies on the paper. A tall Calculus formula shrank to fit the strip upright and sideways. At 200% sideways the formula measured 38 CSS pixels high in a strip just over 39 pixels high.

I worked one SAT Math and one Calculus BC question with paper and calculator on 29974210. Both final answers were judged right. The app also rejected an intermediate value I submitted on the Math question. It accepted the answer carried over from 29974114 on a separate Math question.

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
| Large results, 29974210 | Holds | At all four text sizes the full result and unit fit in both orientations and all three positions. |
| Every page in light and dark | Holds | I inspected onboarding, placement, level, Practice, question and feedback, Result, Skills, skill, sheet, focus, Progress, Settings, Sync and its guide, packs, starred skills, flags, reset, licenses and one license text. I also looked at all three keyboards. The packs page showed a deliberately invalid pack. Result followed a two-question set. |
| Three-button navigation | Holds | At 200% sideways I could use BC paper and the calculator. The short product 6 × 7 showed 42. |

## Cold starts and limits

I alternated 29973372 and 29974210 five times. Each turn started with a fresh install. I discarded the initial launch and the first read of the same 4,043-line year, then stopped the app and measured the next launch. Android reported both times. Host load ranged from 4.3 to 7.7. The fully drawn times overlapped.

| Signed x86_64 build | First frame, median (range), ms | Fully drawn, median (range), ms | Fully drawn in run order, ms |
| --- | ---: | ---: | --- |
| 29973372 | 294 (259–318) | 908 (881–934) | 917, 908, 881, 900, 934 |
| 29974210 | 302 (261–315) | 909 (845–941) | 845, 940, 909, 941, 905 |

I did not run the arm64 APKs, a physical phone, a real Syncthing service, or any personal profile. I checked the four shortcut registrations without launching every shortcut. The restart check used the device tool to stop the app. I did not simulate power loss during a write. These timings describe this shared host and emulator only.
