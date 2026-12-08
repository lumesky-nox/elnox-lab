# Python packages

The root `pyproject.toml` declares the base install, feature extras, development groups, and the PEP 517 build backend. It advertises Python `>=3.11,<3.15` for packaging and updates, but base runtime requirements are marked for 3.14 and the installer provisions a pinned runtime. Treat an older interpreter acceptance path as update compatibility. The PM helper has a separate manifest and lock. [Runtime pinning and markers](../../pyproject.toml#L5) · [PM project](../../pm/pyproject.toml) · [PM artifacts](../../pm/lock.json)

| Role | Examples and actual consumers |
|---|---|
| Base distribution | `openai`, `httpx`, `requests`, TLS trust components, `python-dotenv`, YAML/TOML, `rich`, and `pydantic` support SDK transport, HTTP, config and UI. The base also installs narrower feature dependencies. A base declaration is evidence of packaging, and call-site necessity varies by surface. [Declarations](../../pyproject.toml#L19) · [Provider client code](../../agent/chat_completion_helpers.py) · [SSL backend](../../agent/ssl_verify.py) |
| Base with feature scope | `prompt_toolkit` serves the classic CLI, `croniter` cron schedules, `snowballstemmer` the tool index, `firecrawl-anydoc` document-to-Markdown extraction, and `ruamel.yaml.clib` is marker-gated. The local document parser package name does not establish a Firecrawl API call. [Pins and roles](../../pyproject.toml#L59) |
| Extras and side environments | Provider SDKs, web/media services, MCP, ACP, messaging, OAuth and platform groups are selected by capability or target. Self-extras aggregate internal package names. Optional skill-specific requirements can be narrower than application requirements. [Extras](../../pyproject.toml#L235) · [PM environments](../../pm/environments.py) |
| Development and packaging | Pytest and helper tools belong to designated dev/test groups. Setuptools and wheel are build requirements. Installed project scripts are first-party entry points. [Groups](../../pyproject.toml#L580) · [Build and scripts](../../pyproject.toml#L601) |

The inventory records per-manifest requirements including extras, version markers and constraints, plus all versions recorded in [the main uv lock](../../uv.lock) and [the PM uv lock](../../pm/uv.lock). A package may appear multiple times across groups, universes or versions. Resolved transitive entries have **Unverified** necessity until the selected install graph and consuming feature are established. Installation origin and runtime network use are separate fields.

Replacing Nous inference does not by itself remove the Python SDKs used for HTTP, model adapters, token parsing and general config. Removing a feature extra requires identifying its consumers, declared group, and PM repair or onboarding path first.
