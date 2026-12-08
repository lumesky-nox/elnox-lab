# Main audit readiness

## Original review candidate

The proposed tree is `integration/final-complete-source@437c37402e3e0c6f85c50e294e7a0d6319a3cfc2`. It changes 514 paths from main and 315 from development. The current promotion targets are `main@ab23a91c94db9036ee23adf9c9d1e0f4b465730d` and `elnox-development@1527b04536eaa252f440ee302a81bc7f6ce59211`. Both are ancestors of the candidate. The comparisons below show the complete proposed tree delta for each branch.

- [Main comparison](https://github.com/lumesky-nox/elnox-lab/compare/ab23a91c94db9036ee23adf9c9d1e0f4b465730d...437c37402e3e0c6f85c50e294e7a0d6319a3cfc2)
- [Development comparison](https://github.com/lumesky-nox/elnox-lab/compare/1527b04536eaa252f440ee302a81bc7f6ce59211...437c37402e3e0c6f85c50e294e7a0d6319a3cfc2)
- [Staging-only work since consolidation](https://github.com/lumesky-nox/elnox-lab/compare/588e8df14fef9122bb0ac6b976a2ada3e3c951b7...437c37402e3e0c6f85c50e294e7a0d6319a3cfc2)

The clean candidate moves 32 historical top-level narratives out of its current `docs/internal/` tree. It retains runtime and CI fixtures, license notices, the source provenance record, and the machine-readable Desktop asset provenance and its tracing script. The Linux developer guide carries forward the active operational instructions for disposable sessions, installed agents and roster migration. The archive retains the original document bytes.

## Workflow review

- For the archived branch trees, all `push` triggers filter named branches, except the live-provider lane which filters `v*` tags. No `create` trigger was found. The archive namespace avoids that tag pattern. The branch names used for this review do not match the archived push selectors.
- The existing inherited CI entry point can be manually dispatched at a candidate ref. Its workflows use isolated checks, and the default-branch CI comment chain writes only for a repository PR. Deployment, archived release inputs, canary signing, stable admission and Docker registry writes have upstream repository guards. The candidate leaves those guards in place.
- JS autofix previously had a source-changing main-push path. The candidate makes it manual and restricts the privileged job to main. Ordinary JS lint and tests remain in CI.
- Six native packaging or diagnostic selectors add development while preserving their prior engineering branch and path filters. The two engine jobs preserve a corresponding job-level branch allowlist. All existing application/runtime/archive pins remain pinned to their reviewed inputs. Native receipt and acceptance still have their existing selectors. No production gates were relaxed.
- The existing CODEOWNERS paths are kept and assigned to the repository owner, `@lumesky-nox`. The API reported no visible rulesets or protected branches, no environments, disabled repository auto-merge and disabled Pages. It returned HTTP 403 for the Actions permissions endpoint. The owner must check effective organization-level rules, approval requirements, scoped credentials and workflow availability. CODEOWNERS by itself is a review-routing rule.

## Sol High review items

1. Resolve the Windows WFP attribution failure in native receipt acceptance. That job is distinct from the passing Windows x64 diagnostic engine job. Keep installed activation, network confinement and receipt-generation controls gated.
2. Confirm current Desktop product ownership at the HUD, unavailable-method messaging and browser-action refusal, and review native admission against approved application and artwork manifests. The historical chat audit describes an expired approval/clarification lock that the form could acknowledge after the owner timed it out. The recovered fixtures retain the expected owner outcome. Independently verify the current cross-layer behavior before changing it. Keep the archived visual alternatives out of shipping source until approved.
3. Preserve the Intel macOS dependency-closure blocker and qualify the installed ARM64 launcher separately. Hosted results qualify the pinned diagnostic engine, and the current integrated application requires an explicit repin and fresh native pairing evidence before claiming qualification.
4. Review inherited publishing and trusted-automation settings at the point of any future promotion. The promotion comparison must include any subsequent commits to either target and complete independent CI review. Signing, notarization, production identity, credential acceptance, protocol registration, feed mutation and release publication require their own authorization.
5. Verify any inaccessible worker state and confirm the owner has an externally verified private copy of the recovery files before considering branch retirement.

No branch is proposed for immediate deletion. The five Dependabot branches retain open PRs. The four Windows engineering branches and the integration candidate remain in native workflow selectors. The distribution branch remains a diagnostic selector alongside development. Independent audit and branding refs can be evaluated for retirement only after archival references, external backup, active worker dependencies and owner approval are confirmed.

## Continuation review boundary

The revised staging candidate is `b1f32f80f817dba4996a54c69905c76eb15ec556`,
tree `718e2f276360a1b877d3f98d810ad15d81d56389`.
The three follow-up commits are confined to disposable verification and
Desktop test fixtures. The archive still contains the 32 removed narratives
and the exact Desktop audit.
The main-relative health debt and Windows storage layering require Sol High
review, alongside the production qualification gates listed above. Desktop SSH
needs a host that meets the existing short-socket parent contract. The prior
review-only CI was dispatched for `437c37402e3e0c6f85c50e294e7a0d6319a3cfc2`
and cannot establish hosted acceptance of the revised SHA.

- [Revised main comparison](https://github.com/lumesky-nox/elnox-lab/compare/ab23a91c94db9036ee23adf9c9d1e0f4b465730d...b1f32f80f817dba4996a54c69905c76eb15ec556)
- [Revised development comparison](https://github.com/lumesky-nox/elnox-lab/compare/1527b04536eaa252f440ee302a81bc7f6ce59211...b1f32f80f817dba4996a54c69905c76eb15ec556)

After Sol High review, refresh both target refs and confirm ancestry against the
accepted SHA. Review the exact deltas for each target and run required CI on that
revision with `release=false`. Resolve or explicitly disposition remaining guards
under the owner's review policy. Use separate owner-approved PRs under the
effective branch rules, verifying the final promoted tree and shipped workflow
selectors. Keep archival refs and gated activation, signing and publishing
behavior in force. Commission the fresh Astra audit after the approved main
promotion.
