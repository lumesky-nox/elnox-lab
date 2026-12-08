<div align="center">

# elnox

### The only AI agent you need.

**Research. Code. Create. Automate.**

<a href="#capabilities">Capabilities</a> ·
<a href="#get-started">Get started</a> ·
<a href="https://github.com/lumesky-nox/elnox-lab">Source</a>

</div>

Give elnox a goal. Put powerful AI to work.

Research a question, build a feature, work through a browser task or delegate a complex project. elnox brings agents, memory, tools and automation into one workspace, with your conversations, files and progress always within reach.

**Desktop · Web · Terminal · Messaging**

<a id="capabilities"></a>

## ⚡ From idea to execution

| Capability | Put it to work |
| :--- | :--- |
| **Research and code** | Search the web, inspect sources, edit files and run code. Take a task from investigation to a working result. |
| **Memory and skills** | Keep useful context across sessions. Recall earlier work and turn repeatable procedures into skills that improve with use. |
| **Specialist agents** | Create agents with their own roles, models and memory. Delegate independent work in parallel and bring the results together. |
| **Browser and desktop tools** | Navigate websites, fill forms, extract information and interact with applications. |
| **Scheduled automation** | Run recurring reports, checks and routines. Deliver results to the places you already work. |
| **Voice and vision** | Speak to your agent, transcribe audio, understand images and create visual content. |
| **Models and integrations** | Connect supported cloud or local models. Extend your setup with plugins, skills and MCP servers. |
| **A complete workspace** | Keep projects, files, previews, terminals, code review and agent activity beside the conversation. |

Choose your models, connect your tools and shape the workspace around your work. Individual capabilities depend on your configuration, providers and platform.

## Start with a goal

> Research this topic, compare the strongest sources and write a clear recommendation.

> Explore this codebase, implement the feature and run the relevant checks.

> Turn this process into a reusable skill and schedule a summary every Monday.

<a id="get-started"></a>

## Get started

Prepare your environment with the [setup guide](CONTRIBUTING.md#development-setup), connect a model provider and open your preferred interface.

<details>
<summary><strong>📦 Source setup and development commands</strong></summary>

### Get the source

The current development branch is used below. Check the setup guide for prerequisites, including Git and Git LFS, before preparing the environment.

```bash
git clone --branch elnox-development https://github.com/lumesky-nox/elnox-lab.git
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

Desktop:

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

[MIT](LICENSE). Copyright and attribution notices are included in the license file.
