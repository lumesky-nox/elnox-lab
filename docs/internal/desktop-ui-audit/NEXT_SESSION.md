# Desktop audit handoff

Audit work is on `audit/desktop-feature-visibility`. The product source remains `elnox-development` at audited commit `1527b04536eaa252f440ee302a81bc7f6ce59211`, imported from Hermes v0.23.6. The installed Windows version is unverified. The separate upstream inspection uses `d85f64a01f32d04c2219d0e5d1cb71918575dfe2` on public upstream main.

## Completed

- [Technical audit](DESKTOP_UI_AUDIT.md) traces the inherited shell and the distinct owned Desktop entry points.
- [Feature matrix](FEATURE_VISIBILITY_MATRIX.md) covers 13 registered route IDs, dynamic routes, 168 feature families and their visibility gates. [Settings reference](SETTINGS_REFERENCE.md) indexes 106 curated config keys and 47 renderer manifest fields.
- [State coverage](UI_STATE_COVERAGE.md) tracks 52 families and 321 named state variants. Two sandboxed Linux Fenko stills were retrieved and verified from native CI.
- [Windows guide](WINDOWS_UI_SHOWCASE_GUIDE.md) describes read-only installed identification, a disposable inherited full-shell path, and a restricted loopback provider. The provider passed HTTP smoke checks.
- [Adaptation plan](ELNOX_UI_ADAPTATION_PLAN.md) maps the protected roster and preserves provider/ownership boundaries. [Upstream comparison](UPSTREAM_DESKTOP_COMPARISON.md) treats newer main features independently.
- Focused UI tests passed 346 tests across 33 files. Inventory IDs, 13 built-in routes, file references and document links were checked against the pin.

## Pending verification

Run the Windows walkthrough on a disposable Windows account or VM with Electron sandboxing working. Identify the installed app version separately, then capture Advanced layout, normal/wide/narrow widths, both themes and remaining states in the visual ledger. The current Windows owned probe and the optional inherited full-shell dev showcase have separate acceptance. Keep the audit branch independent of `elnox-development`, Alt 2 and the Windows canonical-worker branch. Start any redesign only under its own assignment.

## Resume

```sh
git fetch origin audit/desktop-feature-visibility elnox-development
git switch audit/desktop-feature-visibility
git status -sb
git log -3 --oneline
```

Use [the screenshot checklist](WINDOWS_UI_SHOWCASE_GUIDE.md#screenshot-checklist) and [the test record](TEST_RESULTS.md) for a capture session. Read entries marked source, existing test or native before comparing screens.
