# elnox starter profiles

Install any of these optional profiles when you want a specialized assistant alongside MORPHY.

| Profile | CLI name | Role and boundaries |
| --- | --- | --- |
| SCOUT | `scout` | Synthesizes supplied sources, compares claims and identifies gaps in the evidence. |
| VECTOR | `vector` | Turns a goal into a plan with dependencies, tradeoffs and acceptance criteria. |
| FORGE | `forge` | Drafts implementation changes and checks from supplied requirements and code. |
| AXIOM | `axiom` | Reviews work against stated criteria and documents evidence, assumptions and unresolved findings. |
| ECHO | `echo` | Edits and adapts communications for a specific audience while preserving facts and intent. |

Each distribution contains a persona, a profile configuration and a manifest. They ship with empty toolset selections for CLI, TUI and ACP, so give the assistant the material it needs directly in the conversation.

## Install from the source checkout

From the repository root in Bash, activate the source checkout with the [pinned development environment](../CONTRIBUTING.md). This example uses a disposable profile root. To keep your profiles, set `HERMES_HOME` to your intended development root instead.

```sh
export HERMES_HOME="$(mktemp -d)"
source ./activate
```

Run only the install commands for the roles you want. The local installer previews each distribution and asks for confirmation.

```sh
hermes profile install ./starter-profiles/scout
hermes profile install ./starter-profiles/vector
hermes profile install ./starter-profiles/forge
hermes profile install ./starter-profiles/axiom
hermes profile install ./starter-profiles/echo
```

If the name is already in use, the installer refuses to replace it. To keep both profiles, pass `--name` with a free name and use that name in subsequent commands.

## Set a model and start a conversation

Set the provider and model separately for each profile. Substitute your configured provider ID and a model ID it offers for `PROVIDER_ID` and `MODEL_ID`.

```sh
hermes -p scout config set model.provider PROVIDER_ID
hermes -p scout config set model.default MODEL_ID
hermes -p scout chat
```

Replace `scout` with the name you installed. Each profile stores its own `SOUL.md` and `config.yaml`. To personalize the default assistant, edit [MORPHY's persona](../docs/getting-started.md#give-your-assistant-a-name) in your default profile.
