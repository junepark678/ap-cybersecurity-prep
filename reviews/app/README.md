# Browser review for [#99][gate]

**Gate open.** Astra and Fable independently reviewed the fixture build at
[`45f41e9`][revision] on 2026-12-19. Both found that wide logs wrap in
Chromium and WebKit. Neither approved a release or a native build.
The dispositions below address [#228][record] for that commit.

| Independent report | SHA-256 of the original Markdown |
|---|---|
| [Astra](astra-45f41e9.md) | `fe554c95b5efa1d1a3e01cf754930e08173d3ad77292850efbbc937f7003482a` |
| [Fable](fable-45f41e9.md) | `4934f5b3f289272090cd9bd3e5020c50c0b56c226ec1944060958a4eaf901874` |

Astra's file is unchanged. Only private path prefixes in Fable's report
were replaced with `<scratch>/` and `<evidence>/`. Screenshot names refer to
the reviewers' evidence. No screenshots or build artifacts are included.

## Coverage and applicability

Fixture run `5587d9c1-7d3c-4eff-b6c1-6332670dcf2b` recorded automated
checks for **311/314 UI IDs**, all 64 decisions, R2 and R11 in both HTTP
engines. A call can still test the wrong behaviour, as DEC-41 shows.
The three IDs below still have **zero** automated calls. Fable found no
signed checks in the reviewed tree. [Astra's separate signed checks](astra-45f41e9.md#signed-manual-checks-for-ids-with-zero-calls)
cover applicability and observable behaviour in both engines on that date.
The gate owner still needs to rule on applicability.

| ID | What Astra checked manually |
|---|---|
| UI-DLG-13 | Under R10 and DEC-25, review Next opens S5. In both sections the dialog uses End Section, disabled until acknowledgment (UI-DLG-14). The original dialog's Next is superseded. |
| UI-MORE-10 | DEC-15 omits Reference and Calculator in both sections. The conditional panel and its movement controls are absent, so its geometry was inapplicable in this run. |
| UI-FOCUS-02 | Under DEC-10 and DEC-21, focus moves to Directions above the scrim and the content below is inert. No underlying ring can be sampled. The specified dimmed colour remains unverified. |

## Dispositions

| Findings | Decision or remaining evidence | Follow-up |
|---|---|---|
| F1 | Hosted jobs failed before any steps ran. Link green `app` and `app-e2e` runs and counts at the commit proposed for acceptance. Local fixture results alone leave this open. | [#99][gate] |
| F2 | The reviewed commit lacks the desktop shell. Require the [ADR 0002 checks][native], including green `desktop-bundle` on Linux, macOS and Windows, Linux smoke, macOS launch and relaunch, the native `Practice Exam` title and owner-mark checks, and the completed checklist on a real Mac. | [#132][desktop], [#133][platforms] |
| A1, F3 | Keep DEC-41. Wide logs and code must scroll inside the block. Prove actual travel, pinned row numbers excluded from selection, copy and highlights, and restored offsets. | [#225][logs] |
| F4 | Preserve the three signed applicability checks above and the raw zeros. No substitute measurements. | [#227][coverage], [#228][record] |
| F5 | Reserve space while the five-minute warning is visible. Keep DEC-24 placement and dismissal, focus, editing position and deadlines. Check pointer access in both split views and the single column. | [#226][warning] |
| A2, F6 | Record direct assertions for the A–E editors (UI-FRQ-01), Cut/Copy/Paste (UI-KEY-21), skipping the break (UI-DEV-01, R17) and confirmed early end (UI-DEV-02, R10). Retain negative checks. | [#227][coverage] |
| F7 | [Lock at expiry][expiry]. The inert notice lasts 600 ms after I and 1500 ms after II. The break runs from the deadline. | [#228][record] |
| F8 | [Update the attempt immediately][saves], including blanks and marks. Ordinary writes share the ADR's 250 ms window. Storage acceptance precedes disk commit. | [#228][record] |
| F9 | Capture Setup with Begin visible and the picker in S8. Align paired device scales where appropriate. Verify R14 numbered form titles against the released catalogue. | [#227][coverage], [#96][release], [#98][sweep] |
| F10 | [Keyboard coverage is partial][annotation]. A pointer or platform text selection must supply the range. Preserve keyboard operation after selection and for saved highlights. No accessibility approval is implied. | [#228][record] |

The fixture run cannot establish the contents or timing of the five released
forms. The reviewers did not establish a complete extended sitting through
Section II. [Packaging][release], [offline sittings][sittings], the
[five-form sweep][sweep] and production launch checks remain separate evidence.
Before acceptance, [#99][gate] requires each finding to be closed or explicitly
deferred on the tracker with a reason.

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
[expiry]: ../../specs/ui/decisions.md#starts-deadlines-and-recovery
[saves]: ../../specs/ui/decisions.md#saving-answers-and-marks
[annotation]: ../../specs/ui/decisions.md#reading-and-annotation
