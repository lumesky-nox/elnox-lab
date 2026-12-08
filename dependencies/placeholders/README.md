# Phase 2 Nous removals and destination registry

Application baseline `1e0ada7498205649d7ef2ec266dde30617b595f1`. The Phase 2 continuation ends at `ce9d6d62c382b4db636e78a97170c9e8e352b1be` on `elnox-development`. The audit branch keeps its original upstream dependency assessment and adds this implementation record.

The [CSV registry](placeholders.csv) preserves 217 original records and adds 16 continuation status records. It includes 188 public placeholder locations, comprising 187 link replacements and one new installer information link. The remaining 29 records cover removed, disabled and deferred services. Each record pins the application path and line to a commit. The deleted diagnostics client is cited at the baseline because it has no file in the application tree.

| Start here | What it covers |
|---|---|
| [Source change ledger](source-change-ledger.md) | Exact file, component, change, reason and impact, with a per-hunk [CSV](source-change-ledger.csv) for all three commits |
| [Nous change log](nous-changes.md) | Actual changes, preserved behavior and outstanding shared paths |
| [Documentation](documentation.md) | Public link placeholders and removal of automatic web lookup |
| [Plugins](plugins.md) | Catalog, defaults, managed tools and the Skills Hub |
| [Distribution](distribution.md) | Bootstrap, update, package mirror and publication changes |
| [Services](services.md) | Accounts, Cloud, credentials, diagnostics and remaining dependencies |
| [Decisions needed](decisions-needed.md) | Inputs for a future phase |

Verification consisted of static searches, reference review and Git diff inspection. Existing tests were left untouched. No tests, builds, compilation, linters, type checks, installs or application launches were performed. Runtime behavior and compatibility with saved Nous profiles remain unverified.
