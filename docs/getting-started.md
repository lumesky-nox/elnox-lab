# Getting started with elnox

elnox by nox perofu is based on Hermes Agent v0.23.6. Fenko is the permanent home assistant. The inherited providers, plugin interfaces, and profile and session formats retain their existing identifiers.

## Install into a Linux development prefix

From a trusted checkout, choose an unused absolute directory under an existing private parent and run the installer as its owner. Replace the example path with your prefix.

```sh
scripts/install-elnox --prefix /absolute/private/elnox
/absolute/private/elnox/bin/elnox status
/absolute/private/elnox/bin/elnox agent list
/absolute/private/elnox/bin/elnox agent --help
```

The installer provisions four agents in this order.

| Agent | Profile | Responsibility |
| --- | --- | --- |
| Fenko | `fenko` | Permanent home assistant and orchestrator |
| scout | `scout` | Research specialist |
| echo | `echo` | Coding, implementation, and debugging |
| null | `null` | Complex reasoning, system architecture, and project planning |

Repeating setup preserves your changes. Use [agent management](internal/BOOTSTRAP_OWNERSHIP.md#installed-agent-management) to edit model, provider, tools or personality. Select a specialist for one invocation with `elnox -p scout status` or the corresponding text command. scout's Quick and Deep settings are stored independently in its profile config. They are configuration slots for future mode dispatch.

For a previously provisioned Linux development prefix, close its launchers and use the [offline roster migration](internal/BOOTSTRAP_OWNERSHIP.md#offline-roster-migration).

## Try the disposable elnox commands on Linux

From the source checkout, use CPython 3.11 or later to run the disposable package fixture.

```sh
python3 -B docs/internal/fixtures/packaged_bootstrap.py cli --product-command -- --help
python3 -B docs/internal/fixtures/packaged_bootstrap.py cli --product-command -- status --profile worker
python3 -B docs/internal/fixtures/packaged_bootstrap.py acp --product-command -- --version
```

Each invocation stages the corresponding `elnox` or `elnox-acp` executable in a temporary directory and verifies its installation receipt before displaying help, version or status. The basic fixture supplies the `default` and `worker` profiles. To inspect the one-time provisioning fixture, run:

```sh
python3 -B docs/internal/fixtures/packaged_bootstrap.py cli --product-command --default-agents -- status
python3 -B docs/internal/fixtures/packaged_bootstrap.py cli --product-command --default-agents -- status --profile scout
```

The one-time provisioning fixture shows Fenko as home and verifies explicit specialist selection in the isolated package.

The separate [Linux session fixture](internal/BOOTSTRAP_OWNERSHIP.md#disposable-linux-text-sessions) also supports `elnox tui`, `elnox chat --prompt 'text'` and `elnox-acp session` with a mock loopback provider. It uses disposable session state. For source development with your own model, use the next section.

## Run the TUI from source

Use a disposable development profile and the pinned Python, Node and pnpm versions from the [contributor instructions](../CONTRIBUTING.md). In Bash, set the profile before activating the source checkout. The inherited source commands retain their command names during the transition.

```sh
export HERMES_HOME="$(mktemp -d)"
source ./activate
pnpm install --frozen-lockfile
pnpm --dir ui-tui run build
hermes --tui
```

Use `/help` in the TUI to see available commands. Model-backed conversations require a configured provider. Follow your provider's normal setup instructions.

## Optional starter profiles

The source profile installer also offers opt-in starter distributions with sample personas and independent model settings. The standalone source distributions include additional research, reasoning and review personas. The [starter profile guide](../starter-profiles/README.md) covers each role and the local installation commands.

## Customize Fenko

Edit Fenko's `SOUL.md` through `elnox agent read fenko soul` and the digest-checked write command above, or use the profile path from `elnox status`. Start a new conversation to load the revised persona. Existing conversations keep their original records. Fenko remains the permanent home profile when you change its personality, model or other settings.

The source and its notices trace to [Hermes Agent](https://github.com/NousResearch/hermes-agent/releases/tag/v0.23.6). The [root license](../LICENSE) and component notices apply.
