# Decisions

## Preserve both starting points during the original import

The owner-created main commit contains README.md. The imported Hermes release has unrelated ancestry. Keep main intact, branch baseline/hermes-v0.23.6 at the exact upstream commit, and base development on the latter. This preserves both histories without a forced update. Inherited workflows deploy or build on main and match release tags. Pushing an ordinary dedicated branch avoids those triggers.

The owner later replaced the lab branches with a clean snapshot history. The import preserved the full tree and README attribution links to the original upstream history. See UPSTREAM.md.

## Product and installation ownership

Adopt a build-bound product identity and shared resolver for elnox. Bind credential writes to their supplying store and lifecycle mutations to an installed receipt plus independently verified runtime/OS state. Preserve upstream contracts and historical data. Future implementation and native acceptance must follow [COINSTALL_ARCHITECTURE.md](COINSTALL_ARCHITECTURE.md).
