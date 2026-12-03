# Handoff for Main — resume on GPT-6.2 Astra Medium

**Decision complete.** On `lumesky-nox/elnox-lab`, branch `development`, the final architecture and fixture commit is **`df96cc933ee8bae5578ff9e6f8bb636a2b24c1f7`**. The preceding selector checkpoint is `bc054ff14e17ab711d7aace79f21d1e6d4b4a991`. The immediate successor of the architecture commit records this handoff. To obtain this handoff's own full commit SHA even after subsequent work:

```sh
git fetch origin development
git log --reverse --format=%H df96cc933ee8bae5578ff9e6f8bb636a2b24c1f7..origin/development -- docs/internal/NEXT_SESSION.md | head -1
git ls-remote origin refs/heads/development
git status -sb
```

Read [the selected architecture](COINSTALL_ARCHITECTURE.md), [coexistence evidence](COEXISTENCE_EVIDENCE.md), [blockers](BLOCKERS.md), [test commands and outcomes](TEST_RESULTS.md) and [owner actions](OWNER_ACTIONS.md). High review was authorized and completed. Main can continue on Medium, with at most two concurrent subagents. All fixture runs ended. The committed fixtures synthesize their inputs. No prior worker's temporary files are needed.

## What was recovered

At takeover the branch was `73ef5d0b`. The preserved Hermes v0.23.6 source is `a6d60eda2aa6d0bf59189a79647ca8e35600a141`. Alt 1 recovered service-name aliases, the idle catalog request, and focused Python/JS evidence. Alt 2 recovered the two earlier Electron failures on a normally owned filesystem, completed lint/typecheck and catalog/release work, and verified a connected TUI. Main consolidated tool and replay coverage, the ACP handshake, icon/locale evidence and a terminal renderer result. The renderer had 14,810 passes and two failures in one file across 1,703 files; its isolated unchanged four-test retry passed. Keep both results. These scoped historical batches overlap. Do not rerun the renderer, re-audit the catalog or sum overlapping batch counts for this task.

## What the owner-authorized review decided

- Select product identity at build/bootstrap. Resolve installation, principal, root, profile and private runtime together, including early recovery, desktop, ACP and restarted services. The resolver must survive a scrubbed environment and reject a foreign or overlapping root. Preserve plugin and provider contracts.
- Independently provision each product's grant. Preserve supplying-store provenance through refresh, keep profile/root/shared reconciliation within one product and project validated selectors last when spawning trusted helpers. Keep the cross-product exclusion for exclusive messaging resources separate from private gateway host records, tokens and credentials.
- Apply positive ownership checks to registration, attach, stop, profile removal, update and uninstall. Distinct launcher argv matters even with clean directories. Tie updates to the owning steward, trusted channel and installed receipt; retain user data by default. Preserve licensing, authorship and provider infrastructure.
- Five committed fixture programs cover inherited process/SCM classifiers, concurrent synthetic OAuth rotation and reconciliation, 28 service lifecycle orderings on modeled OS stores, four two-process external lease scenarios, and signed mock manifests with interrupted pointer-switch recovery. They did not install an elnox binary or register native services.

## First task and remaining risks

1. **Startup inventory completed on Medium.** Read [BOOTSTRAP_OWNERSHIP.md](BOOTSTRAP_OWNERSHIP.md) before implementing. It traces the requested entries and defines inputs, outputs and zero-side-effect acceptance cases. The next production step, once authorized, is the read-only resolver in isolation. Keep recovery, registration and credential writers disconnected during that slice. Six synthetic desktop-path precedence checks passed; see TEST_RESULTS.md.
2. Verify path aliases, hard links, privileged scope changes, legacy installations and denial or replacement between inspection and mutation. Prove receipt binding and lock publication/recovery under crashes and simultaneous starts. Failure after a provider accepts a rotating grant can require fresh login; the fixture does not guarantee upstream will issue independent concurrent grants. Keep automatic welcome claiming disabled for an elnox implementation unless eligibility can be preserved without accessing Hermes credentials.
3. Exercise the complete native acceptance matrix in COINSTALL_ARCHITECTURE.md on disposable Linux, Windows and macOS hosts. Include the unmodified peer's uninstall/update in the reverse direction, reboot, service manager effective state, same external token and conflicting ports. Test stale/malformed external locks and legacy reader compatibility before enabling that adapter. The current fixture results do not certify an installed side-by-side pair.
4. Keep separate release gates for publisher and package IDs, signing/feed ownership, provider permission, and actual artifact notices. No live accounts, real registrations, public rebrand, publishing, or changes to the reserved release repository are authorized. Continue to verify future checkpoints against origin/development.
