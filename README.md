<div align="center">

# elnox

### The only AI agent you need.

**Research. Code. Create. Automate.**

<a href="#capabilities">Capabilities</a> ·
<a href="#get-started">Get started</a> ·
<a href="https://github.com/lumesky-nox/elnox-lab">Source</a>

</div>

Give elnox a goal. Put powerful AI to work.

Research a question, build a feature, work through a browser task or delegate a complex project. elnox brings together agents, memory, tools and automation across its supported interfaces.

**Desktop · Web · Terminal · Messaging**

<a id="capabilities"></a>

## ⚡ From idea to execution

| Capability | Put it to work |
| :--- | :--- |
| **Research and code** | Search the web, inspect sources, edit files and run code. Take a task from investigation to a working result. |
| **Memory and skills** | Keep useful context across sessions. Recall earlier work and turn repeatable procedures into skills that improve with use. |
| **Specialist agents** | Create agents with their own roles, models and memory. Delegate independent work in parallel and bring the results together. |
| **Browser tools** | Navigate websites, fill forms and extract information when a supported browser tool is configured. |
| **Scheduled automation** | Run recurring reports, checks and routines. Deliver results to the places you already work. |
| **Voice and vision** | Speak to your agent, transcribe audio, understand images and create visual content. |
| **Models and integrations** | Connect supported cloud or local models. Extend your setup with plugins, skills and MCP servers. |
| **Desktop workspace** | Work with project files, terminal sessions and code review in the full development Desktop interface. The Fenko Desktop preview focuses on chat. |

Choose your models, connect your tools and shape the workspace around your work. Individual capabilities depend on your configuration, providers and platform.

## Start with a goal

> Research this topic, compare the strongest sources and write a clear recommendation.

> Explore this codebase, implement the feature and run the relevant checks.

> Turn this process into a reusable skill and schedule a summary every Monday.

<a id="get-started"></a>

## Get started

Prepare your environment with the [setup guide](CONTRIBUTING.md#development-setup), connect a model provider and open your preferred interface. See [Getting started with elnox](docs/getting-started.md) for the Linux development installer, Fenko profiles and source TUI.

<details>
<summary><strong>📦 Source setup and development commands</strong></summary>

### Get the source

Check the setup guide for prerequisites, including Git and Git LFS, before preparing the environment.

```bash
git clone https://github.com/lumesky-nox/elnox-lab.git
cd elnox-lab
```

### Prepare the environment

Follow the development guide to select a separate development data directory before activating the environment.

For Bash:

```bash
source ./activate
pnpm install --frozen-lockfile
```

For PowerShell:

```powershell
. .\activate.ps1
pnpm install --frozen-lockfile
```

### Open a development interface

Run one of these from the prepared repository root.

Desktop development shell

```bash
pnpm --dir apps/desktop run dev
```

TUI:

```bash
pnpm --dir ui-tui run dev
```

See the [development guide](CONTRIBUTING.md#development-setup) for additional platform requirements and development workflows.

</details>

<details>
<summary><strong>⌨️ Useful conversation commands</strong></summary>

Enter these in a supported chat interface. Availability can vary by interface and session type.

| Command | Purpose |
| :--- | :--- |
| `/help` | View available commands and help. |
| `/new` | Start a fresh regular chat session. |
| `/model` | Inspect or change the conversation model. |
| `/skills` | Browse available skills. |
| `/usage` | Inspect usage information. |
| `/compress` | Summarize the conversation to reduce active context. |
| `/retry` | Retry the last message. |
| `/undo` | Remove the last conversation exchange. This does not reverse external actions. |
| `/stop` | Stop the current turn and its running background work. |

</details>

## Build with us

elnox is open source. Help shape its interface, improve its tools or bring a new workflow to life.

[Contribute](CONTRIBUTING.md) · [Report an issue](https://github.com/lumesky-nox/elnox-lab/issues) · [Explore the source](https://github.com/lumesky-nox/elnox-lab)

## License

elnox by nox perofu is independently maintained and derived from [Hermes Agent v0.23.6](https://github.com/NousResearch/hermes-agent/releases/tag/v0.23.6), created by Nous Research and its contributors. The imported source corresponds to [upstream commit `a6d60eda2a`](https://github.com/NousResearch/hermes-agent/commit/a6d60eda2aa6d0bf59189a79647ca8e35600a141).

This repository carries the [MIT license](LICENSE) and [third-party component notices](docs/internal/first-release-notices/).
