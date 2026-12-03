# Why the upstream repository appears during execution

| Trigger | Evidence at v0.23.6 | Effect |
|---|---|---|
| Product help or a negative capability answer | agent/system_prompt.py:784–795, skills/autonomous-ai-agents/hermes-agent/SKILL.md:31–41 | When the skill viewer and help skill are available the prompt points the model toward the skill. The local skill explicitly asks for a live repository or official docs check and names the docs index. Any model-selected fetch can add latency and retrieved text to context. There is no network request in that instruction itself. |
| Model picker cold cache | hermes_cli/model_catalog.py:25–42,143–160,250–285 | Requests a versioned-schema manifest from the docs site with a raw GitHub fallback. Default TTL 20 minutes, request timeout 8 seconds, failure backoff 300 seconds. A stale disk copy can serve immediately while a thread refreshes. This is catalog data, outside model conversation history in the path inspected. |
| Local-model picker | hermes_cli/web_routers/local_models.py:684, hermes_cli/local_runtime/catalog.py:311–319,374–405 | Starts a background refresh of model sizing and availability data from main. A six-hour gate limits attempts. Failure preserves the packaged/current catalog. |
| Skill lookup or installation missing in local bundle | tools/skills_hub_official.py:35–52,112–119,157–205 | Uses GitHubSource to read the upstream optional-skills tree and selected contents. Some local entries deliberately refer to a separate maintainer's repository. Rebranding every reference could disconnect these sources. |
| CLI update on an independently hosted checkout | hermes_cli/update_cmd_git.py:289–298,378–489 | Reads Git remote metadata, can offer to fetch and fast-forward from upstream/main and push the synchronized fork. Local URL classification is independent of GitHub's fork flag. A separate elnox update policy needs fixture-remote tests before exposing this action. |
| Installer selects source | scripts/install.sh:23,692–737,752–857 | Chooses source and ref before provisioning. Stable release probes and Git requests belong to installation. |

Offline reproduction on the detached baseline: replaced urllib.request.urlopen in hermes_cli.local_runtime.catalog with a mock returning the tracked catalog.json bytes. Invoked refresh_catalog() twice in one interpreter. The first call loaded five entries; the second returned False. The mock observed exactly one request for the raw upstream main catalog with zero network traffic. This verifies a concrete non-conversational trigger. The owner's original session trace and actual model token/latency measurements are unavailable. To diagnose an individual occurrence, correlate the requesting component and URL with a redacted timestamp and tool call.

The existing lab can carry elnox-specific help and versioned catalogs. Documentation for inherited features may still refer to identified upstream sources. Provision a public documentation or update endpoint only once it has published, tested resources. No additional repository is needed for the offline reproduction.

Local checks also explain apparent self-inspection. approval/detection/self_repo_guard.py:73–76 locates the executing checkout and :444–478 consults local Git alias configuration when analyzing a terminal operation. This does not fetch remote source. In a detached baseline clone the version banner compared HEAD with the lab's unrelated origin/main and suggested an update. See BASELINE_EXECUTION.md. The CLI output alone is unreliable evidence of a newer release.

## A gateway can request the catalog without an open picker

`gateway/run_startup.py:_start_spawn_background_watchers` starts `_model_catalog_refresh_watcher` among the supervised tasks. The watcher in `gateway/run_watchers.py:446` waits 30 seconds at startup, then calls `refresh_catalogs` in a worker thread and waits for the configured interval (normally 20 minutes). `hermes_cli/model_catalog.py:292` checks the enable flag before forcing a refresh. The raw GitHub fallback remains in the default fallback list even if the primary URL changes. The OpenRouter list and, for eligible accounts, Nous recommendations have separate refresh functions. This periodic trigger can coincide with an unrelated conversation.

One iteration of the release watcher ran in three disposable profiles. A mock replaced the initial and interval sleeps, stopping the watcher at the second sleep. The real manifest parser, cache writer and worker-thread dispatch ran. The URL opener returned checked-in `website/static/api/model-catalog.json` bytes, or raised URLError for the simulated primary failure. Provider list functions, account lookup and secret lookup were mocked with no account. The cache contents matched the tracked manifest in both successful cases.

| Catalog configuration | Ordered URL requests intercepted | OpenRouter / Nous refresh calls intercepted | Cache written |
| --- | --- | --- | --- |
| Enabled, healthy primary | Docs manifest | 1 / 0 | Yes |
| Enabled, primary unavailable | Docs manifest, then raw GitHub main manifest | 1 / 0 | Yes |
| Disabled | None | 0 / 0 | No |

The probe completed with local socket permission for asyncio. The ordinary sandbox run timed out during the thread/event-loop handoff. No remote response or model output was used. A rebrand that changes only the primary catalog hostname can still fetch the upstream manifest when the new primary fails. Make the ownership of both endpoints explicit.

## Behavior after the major rebrand

The canonical prompt checks at `6df424d430` verified that elnox still points to the upstream docs for inherited features and that the skill-enabled prompt uses the existing `hermes-agent` skill identifier. The text now asks the model to check which commands its elnox build supports. The capability gate and network-capable callers retain their existing source paths. The receipt-checked `elnox` and `elnox-acp` fixture commands only invoke local admission and status code. No model-selected upstream fetch was exercised during the rebrand verification.

For the owner's original observation, distinguish a model tool event with a URL or Git search command, a catalog request by the gateway process, and a Git ref lookup by the banner or updater. Match an event timestamp, process, destination and any tool-call ID. Omit tokens, query contents, private prompts and session identifiers from public records. Timing alone cannot attribute the request.
