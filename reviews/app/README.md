# Browser review for [#99][gate]

## Final acceptance at `rc-1`

**Accepted.** Fable and Astra each reviewed release candidate `rc-1` independently and accepted it: [Fable](fable-rc1.md) and [Astra](astra-rc1.md). The candidate is product commit [`b06755f`][rc1], recorded in `release/CANDIDATE.md`. Neither review leaves a finding open.

- **Requirements:** all 314 UI requirement IDs are covered. 311 are asserted in both HTTP engines. The other 3 are recorded manual checks under the [orchestrator rulings][rulings] (F4).
- **Decisions:** all 64 are covered, including R2, R10, R11 and R17.
- **`app` at `rc-1`:** 1,561 of 1,561 unit tests and 15 of 15 Node tests passed.
- **`app-e2e` at `rc-1`:** `chromium-http` and `webkit-http` each had 609 passed and 5 skipped; `chromium-file` had 8 passed; no test failed or was flaky.
- **Desktop:** the Linux launch matrix passed 14 of 14 rows (318 checks), and the smoke run passed 46 of 46 checks.
- **Sweep:** both reviewers re-ran the five-exam release sweep at `rc-1`: 1,610 of 1,610 rows.
- **Rulings:** keyboard coverage for Annotate is partial, as specified (F10). Following the Linux-only scope, Linux evidence stands in for the Windows and macOS checks (F1/F2).

The sections below record the earlier review history.


**Gate open.** The [merged browser recheck](browser-66061ed.md) covers
[`66061ed`][merge] after [#225][logs], [#226][warning], [#227][coverage],
[#228][record], [#235][recheck] and [#243][marks]. The offline fixture run
on its second parent `92d2779` passed 1,202 cases with 10 expected skips
and no failures or retries. Both commits have identical app, UI spec and
fixture trees.

Both HTTP engines passed the wide log, five-minute warning, saved highlight
and character picker regressions. Each asserted **311/314 UI IDs**, all 64
decisions and R2, R10, R11 and R17. See the [finding dispositions](browser-66061ed.md#findings)
and [per-ID counts](browser-66061ed.md#assertions-by-id). The results carry
no release, native or accessibility approval.

## Outstanding checks

- **F1 and F2.** Link green hosted `app` and `app-e2e` jobs and counts at the
  proposed acceptance commit. For [#132][desktop] and [#133][platforms],
  obtain the [ADR 0002 evidence][native] for all three `desktop-bundle` jobs,
  Linux smoke, Windows smoke per its rollout rule, macOS launch and relaunch,
  the native `Practice Exam` title, owner marks and the real-Mac checklist.
  The [Linux focus probe](browser-66061ed.md#linux-focus-probe) covers only
  saved highlights in a separate development build.
- **F4 and F10.** The gate owner still needs to decide [applicability](#applicability)
  and record the [partial keyboard coverage][annotation]. The app has no
  reading caret to start a selection with keys alone.
- **F9 and release coverage.** Verify R14 numbered titles with the released
  catalogue. [Packaging][release], [offline sittings][sittings], a full
  extended sitting through Section II, the [five-form sweep][sweep] and
  production launch checks still need release evidence.
- **Tracker.** Before acceptance, [#99][gate] requires closure or explicit
  deferral with a reason for each finding. This evidence records no such
  tracker action.

## Applicability

UI-DLG-13, UI-MORE-10 and UI-FOCUS-02 each have zero automated calls in
both HTTP engines. [Astra's signed manual checks](astra-45f41e9.md#signed-manual-checks-for-ids-with-zero-calls)
at `45f41e9` and the scoped recheck at `3b77008` support these observations.
They leave the automated denominator and the three zeros unchanged.

| ID | What Astra checked manually |
|---|---|
| UI-DLG-13 | Under R10 and DEC-25, review Next opens S5. In both sections the dialog uses End Section, disabled until acknowledgment (UI-DLG-14). The original dialog's Next is superseded. |
| UI-MORE-10 | DEC-15 omits Reference and Calculator in both sections. The conditional panel and its movement controls are absent, so its geometry was inapplicable in this run. |
| UI-FOCUS-02 | Under DEC-10 and DEC-21, focus moves to Directions above the scrim and the content below is inert. No underlying ring can be sampled. The specified dimmed colour remains unverified. |

## Original independent reviews

Astra and Fable independently reviewed [`45f41e9`][revision] on 2026-12-19.
Both found that wide logs wrapped. Fixture run
`5587d9c1-7d3c-4eff-b6c1-6332670dcf2b` recorded 311/314 UI IDs, 64
decisions, R2 and R11. The original DEC-41 check asserted wrapping.
The reports and their verdicts remain as recorded for [#228][record].

| Independent report | SHA-256 of the original Markdown |
|---|---|
| [Astra](astra-45f41e9.md) | `fe554c95b5efa1d1a3e01cf754930e08173d3ad77292850efbbc937f7003482a` |
| [Fable](fable-45f41e9.md) | `4934f5b3f289272090cd9bd3e5020c50c0b56c226ec1944060958a4eaf901874` |

Astra's file is unchanged. Only private path prefixes in Fable's report
were replaced with `<scratch>/` and `<evidence>/`. Screenshot names refer to
the reviewers' evidence. No screenshots or build artifacts are included.

[merge]: https://github.com/junepark678/ap-cybersecurity-prep/commit/66061edc79e47fdfaa538ceef14e896c3ed98fc8
[recheck]: https://github.com/junepark678/ap-cybersecurity-prep/pull/235
[marks]: https://github.com/junepark678/ap-cybersecurity-prep/pull/243
[revision]: https://github.com/junepark678/ap-cybersecurity-prep/commit/45f41e9b1de4423b2bd7ddb111c68dd4eb406223
[gate]: https://github.com/junepark678/ap-cybersecurity-prep/issues/99
[record]: https://github.com/junepark678/ap-cybersecurity-prep/issues/228
[logs]: https://github.com/junepark678/ap-cybersecurity-prep/issues/225
[warning]: https://github.com/junepark678/ap-cybersecurity-prep/issues/226
[coverage]: https://github.com/junepark678/ap-cybersecurity-prep/issues/227
[release]: https://github.com/junepark678/ap-cybersecurity-prep/issues/96
[sittings]: https://github.com/junepark678/ap-cybersecurity-prep/issues/97
[sweep]: https://github.com/junepark678/ap-cybersecurity-prep/issues/98
[desktop]: https://github.com/junepark678/ap-cybersecurity-prep/issues/132
[platforms]: https://github.com/junepark678/ap-cybersecurity-prep/issues/133
[native]: ../../docs/decisions/0002-tauri-desktop-shell.md#7-testing
[annotation]: ../../specs/ui/decisions.md#reading-and-annotation
[rc1]: https://github.com/junepark678/ap-cybersecurity-prep/commit/b06755f29361850a8ab27b9c5cc7943c43bd2cab
[rulings]: https://github.com/junepark678/ap-cybersecurity-prep/issues/99#issuecomment-7879018489
