# Provenance

Official source and local upstream remote: https://github.com/NousResearch/hermes-agent.git

Origin: https://github.com/lumesky-nox/elnox-lab.git

Official latest release and release list checked 2026-12-03. Stable v0.23.6 was published 2026-12-02T05:35:59Z. GitHub reported draft=false and prerelease=false. The preceding canaries were marked prerelease. Release: https://github.com/NousResearch/hermes-agent/releases/tag/v0.23.6

Annotated tag object da946250c0b2007b2a0b04efe51815849fa63ed3 peels to a6d60eda2aa6d0bf59189a79647ca8e35600a141, matching release target_commitish. Tree 2ff79868c0292a25e97655bb836fc5d36c1839a8. The non-shallow fetch includes 80,022 reachable commits. The initial lab main commit is 9870d0a099942880dc60f6b6327f0a7c0e7b101e.

Verify with `git ls-remote origin refs/heads/baseline/hermes-v0.23.6` and `git ls-remote upstream 'refs/tags/v0.23.6*'`. On a fresh clone configure `git remote add upstream https://github.com/NousResearch/hermes-agent.git`. Compare proposed changes against the retained baseline with git diff and git log. Review accumulated upstream releases, usually four to five minor releases, earlier for security fixes. Select individual changes with provenance and regression tests.
