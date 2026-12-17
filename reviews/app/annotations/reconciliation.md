# Annotation anchors for #84

The integration starts at `522e4c4`. Commit `774f7fa` applies candidate A through `bff90cf`. Commit `71ee18e` incorporates the selected parts of candidate B (`ac054e5`) and the fixes below. Commit `aa6cc30` checks the two coincident clipped ranges after the full paragraph mark is removed. Both candidates used the same package manifest and lockfile. The sole new direct dependency is the ADR 0001 development dependency `jsdom`.

The [Astra verdict](astra-verdict.md) favoured A for its storage and validation guarantees. The [Opus verdict](opus-verdict.md) favoured B because both browsers ended a triple-click beyond the selected stem. Both verdicts are preserved verbatim. The integration keeps A's storage and rendering model and adopts B's clipping rule.

## How the findings were resolved

| Finding | Integration and regression coverage |
| --- | --- |
| Triple-click and drag beyond a passage | Clip to the first endpoint's opted-in scope in document order. If it contributes no nonblank text, try the last endpoint's scope. Ignore intervening scopes. The browser suite covers triple-click, a drag into a heading, a drag into a choice and a backward selection with an empty stem portion. |
| Ineligible content and stale field selections | Only reading passages get a storage key. Directions, explanations and model responses stay read-only. A field or editor endpoint or active text field blocks capture. Both engines exercise a real textarea and contenteditable host. |
| Anchor drift during edits | An overlap targets the earliest affected order. The update API accepts identity, style and note. It never takes the triggering range. The regression selects [5, 7) over [0, 6) and [4, 9) and checks that the first range stays [0, 6). |
| Malformed or stale endpoints | Reject non-integer, reversed, out-of-bounds and split-surrogate boundaries. Check the block paths of both included endpoints before any cut. Tests cover both halves of a key emoji, a valid whole emoji, shorter content, changed block boundaries with identical text, and direct render inputs. The question screen test seeds stale records alongside valid ones. |
| Attempt limits and ownership | Read version 1 payloads. New records get one more than the greatest live order across all owners. The store enforces 400 records across both sections and 250 UTF-16 units per note. Edits and removal still work at capacity. Shared sets and alternate views of a source use the same storage key with independent DOM ids. |
| Overlap cost and appearance | Each covered piece gets a single mark with all covering orders. The earliest record determines its resting style. The active fill can cover all pieces of an edited record. Tests check 159 marks for 80 nested ranges, one mark for 400 coincident ranges, and exact DOM restoration after removal. The edge and underline use DEC-48 and DEC-49 tokens. |
| Reflow and restoration | The fixture sweep tests every reading scope in both packages and checks that read-only scopes reject capture. Browser tests use character positions, double-click a repeated word, drag across painted log rows, remove individual overlaps and remount at the 640×384 effective viewport. A seeded sitting checks navigation and reload on the question screen. |

## Integration points

The [application guide](../../../app/README.md#annotation-anchors-84) documents the API. Only the current interaction holds a DOM element. The engine stores plain records. The gallery deliberately allows new overlapping highlights to exercise independent restoration and removal. The sheet and its controls remain in #85.

The checks live in [model tests](../../../app/src/annotations/index.test.ts), [selection tests](../../../app/src/annotations/selection.test.ts), [fixture tests](../../../app/src/shell/annotations.test.ts) and [Playwright tests](../../../app/e2e/annotations.spec.ts). The browser checks use the development build and the three projects of ADR 0002. They cover effective webview zoom. Desktop-shell testing is separate.

## Local verification

- `pnpm install --offline --frozen-lockfile` and `pnpm check` passed with pnpm 12.29.0. Vitest passed 783 tests in 35 files, including the sweeps of both fixture packages.
- Playwright 1.66.0 ran all three projects in the network-disabled container. Chromium 160.0.8195.19 passed 131 HTTP cases and eight file cases. WebKit 27.2 passed 131 HTTP cases. Both HTTP projects skipped their opt-in seeded failure. There were no failures or flaky tests.
- Each HTTP project passed all seven annotation tests, recorded 24 requirement assertions and produced ten annotation screenshots. The evidence includes `annotations--triple-click.png`, `annotations--stem-clipped.png`, `annotations--overlap-three.png`, `annotations--overlap-removed-200.png` and `annotations--question-reloaded-200.png` under the run's project screenshot directories.
- `make setup && make check` passed. Pytest reported 2,403 passes, 19 skips and one temporary directory cleanup warning. The clean-room guard and repository gates passed. The fixture lint reported three existing option-length warnings in fx-verify.
