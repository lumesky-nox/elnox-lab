# Desktop audit verification

Pinned elnox source `1527b04536eaa252f440ee302a81bc7f6ce59211`. Renderer tests used Linux, Node 26, Vitest 4.1.12, the pinned workspace dependencies and an isolated test HOME.

| Check | Result | Scope |
| --- | --- | --- |
| Focused Vitest UI pass 1 | 136 passed across 18 files | Interface mode, tool view, status bar, route and mount registration, Settings subpages and search, plugin registry/loader, Inbox, profile, model picker, boot and approval overlays, cron, owned entry |
| Focused Vitest UI pass 2 | 111 passed across 10 files | Mermaid render cache, zoom, preview pane/vault/browser consent, attachments, queue, session actions, Kanban and Radio |
| Focused Vitest UI pass 3 | 99 passed across 5 files | Markdown and artifact handling, prose safety, overflow, reasoning |
| Audit-only provider | Passed model enumeration, JSON reply, compatible SSE stream, slow-stream disconnect, malformed request, unsupported model and unknown route | Numeric loopback, fixed seeded output, no tool calls or writes |
| Reference consistency | Passed | 168 unique feature IDs, 13 registered route constants, 52 state rows and 321 named variants, source paths, document links and Git whitespace |
| Hosted Linux owned Desktop | Passed on implementation `b46839a236d2d3807393f5bf1c4b0ddc9cb573b3` | Real sandboxed Electron, mock inference, first reply, orderly restart, restored conversation and follow-up. Relevant Desktop/runtime source unchanged at audit pin. |
| Hosted Windows owned Desktop | Passed on the same implementation | Real sandboxed startup probe, contention, shutdown and restart. Full Fenko chat and the inherited showcase were outside this native proof. |
| Fresh Chromium on project Cloud host | Host prerequisite unavailable | Chromium refused the SUID helper and the unprivileged namespace check failed because the UID map was read-only. No sandbox override was used. |

The DOM test runs emitted React act and test-localStorage warnings. All selected test files passed. [Native Linux](https://github.com/lumesky-nox/elnox-lab/actions/runs/47368817424/job/145165851527) · [Native Windows](https://github.com/lumesky-nox/elnox-lab/actions/runs/47368817507)

## Reconstruct the focused test selection

From `apps/desktop` after installing the pinned workspace dependencies, run `pnpm exec vitest run --project ui` with the file lists below. These checks assert rendering and behavior in the DOM tests. Use the capture guide for native screenshots.

**Pass 1**

```text
src/store/interface-mode.test.ts
src/store/tool-view.test.ts
src/store/statusbar-prefs.test.ts
src/app/routes.test.ts
src/app/routes.titlebar-clusters.test.ts
src/app/contrib/surfaces.app-routes.test.tsx
src/app/settings/subpages.test.ts
src/app/settings/settings-search.test.ts
src/app/settings/appearance-settings.extra-slot.test.tsx
src/contrib/runtime-loader.test.ts
src/app/inbox/index.test.ts
src/components/model-picker.test.tsx
src/components/boot-failure-overlay.test.tsx
src/elnox-entry.test.tsx
src/app/cron/index.test.tsx
src/app/profiles/index.test.tsx
src/components/prompt-overlays.test.tsx
src/contrib/registry.test.ts
```

**Pass 2**

```text
src/components/assistant-ui/embeds/mermaid-render-cache.test.ts
src/components/ui/zoomable-fit.test.tsx
src/app/chat/right-rail/preview-pane.test.tsx
src/app/chat/right-rail/preview-vault-picker.test.tsx
src/app/chat/right-rail/real-profile-consent-dialog.test.tsx
src/app/chat/composer/attachments.test.tsx
src/app/chat/composer/queue-panel.test.tsx
src/app/chat/session-tile-actions.test.ts
src/contrib/kanban-card-badges.test.ts
src/contrib/radio-plugin.test.ts
```

**Pass 3**

```text
src/components/assistant-ui/markdown-text.test.ts
src/components/assistant-ui/markdown-text.artifacts.test.tsx
src/components/assistant-ui/markdown-text.prose-safety.test.tsx
src/components/assistant-ui/markdown-text.overflow.test.tsx
src/components/assistant-ui/markdown-text.reasoning.test.tsx
```
