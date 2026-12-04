# Desktop audit checkpoint

Worktree branch `audit/desktop-feature-visibility`. Primary elnox source is `1527b04536eaa252f440ee302a81bc7f6ce59211` with verified Hermes v0.23.6 lineage. The user corrected the scope to this exact lab baseline and requested a separate read-only comparison to upstream main. The pinned upstream comparison is `d85f64a01f32d04c2219d0e5d1cb71918575dfe2`.

Completed at the first checkpoint. App entry, route, preference and capability inventory. Focused UI test run passed 136 tests across 18 files. Work in progress. Collect visual-state coverage, Windows walkthrough, adaptation plan and upstream comparison into this folder. Existing Linux CI has two screenshot artifacts, but redirect access to the artifact store from the Cloud host returned Forbidden. The sandboxed local Chromium trial failed on the host's sandbox configuration. Use source-linked fixtures plus checked hosted proof if local capture remains blocked.

Do not move product, platform, gateway or UI branches during the audit. Continue here only. Read [technical audit](DESKTOP_UI_AUDIT.md) and [matrix](FEATURE_VISIBILITY_MATRIX.md).
