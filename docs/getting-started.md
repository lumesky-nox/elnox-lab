# Getting started with elnox

elnox by nox perofu is based on Hermes Agent v0.23.6. MORPHY is the default home assistant. The inherited providers, plugin interfaces, and profile and session formats retain their existing identifiers.

## Install into a Linux development prefix

From a trusted checkout, choose an unused absolute directory under an existing private parent and run the installer as its owner. Replace the example path with your prefix.

```sh
scripts/install-elnox --prefix /absolute/private/elnox
/absolute/private/elnox/bin/elnox status
/absolute/private/elnox/bin/elnox agent list
/absolute/private/elnox/bin/elnox agent --help
```

The installer supplies MORPHY, ECHO, SCOUT and FORGE on first setup. Repeating setup preserves your agent changes. Use [agent management](internal/BOOTSTRAP_OWNERSHIP.md#installed-agent-management) to choose the main agent and edit a profile's model, provider, tool settings or SOUL. This source installation exposes the verified management and admission commands. For model-backed development or the mock-session launcher, use the sections below.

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

It stages MORPHY, ECHO, SCOUT and FORGE in an isolated layout. MORPHY is initially selected and Hermes' reserved `default` profile remains available. Production installation and SCOUT mode behavior are separate milestones.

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

The source profile installer also offers opt-in starter distributions with sample personas and independent model settings. VECTOR and AXIOM remain available through this route. The [starter profile guide](../starter-profiles/README.md) covers each role and the local installation commands.

## Give your assistant a name

Open `SOUL.md` in the active development profile and replace MORPHY in the first sentence with your chosen name. Keep any instructions you want the assistant to follow. Start a new conversation to load the revised persona. Existing conversations keep their original records.

To change the default profile label shown by clients that display it, use the inherited command `hermes profile rename default "Your label"` inside that same development environment. The profile label and the persona in `SOUL.md` are separately editable.

The source and its notices trace to [Hermes Agent](https://github.com/NousResearch/hermes-agent/releases/tag/v0.23.6). The [root license](../LICENSE) and component notices apply.
