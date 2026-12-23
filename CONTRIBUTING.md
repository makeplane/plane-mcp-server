# Contributing to Plane MCP Server

Thank you for showing an interest in contributing to Plane MCP Server! All kinds of contributions are valuable to us.

## What lives where

The server's source code is developed in a private repository and is no longer hosted here. v0.3.7 is the last version of the [`plane-mcp-server`](https://pypi.org/project/plane-mcp-server/) package on PyPI.

This repository holds:

- the client plugins ([`antigravity/`](antigravity/), [`claude/`](claude/), [`grok/`](grok/))
- the documentation ([README.md](README.md))
- the issue tracker

So code changes to the server itself cannot be submitted as pull requests here. Bug reports and feature requests are still very welcome, and are how changes to the server get started.

## Submitting an issue

Before submitting a new issue, please search the [issues](https://github.com/makeplane/plane-mcp-server/issues) tab. Maybe an issue or discussion already exists and might inform you of workarounds. Otherwise, you can give new information.

While we want to fix all the [issues](https://github.com/makeplane/plane-mcp-server/issues), before fixing a bug we need to be able to reproduce and confirm it. Please provide us with a minimal reproduction scenario. Having a live, reproducible scenario gives us the information without asking questions back & forth with additional questions like:

- Plane edition and version. For stdio, also the `plane-mcp-server` version, Python version and OS
- MCP client being used (Claude Desktop, etc.)
- Transport method (HTTP, SSE, stdio)
- A use-case that fails

Without said minimal reproduction, we won't be able to investigate all [issues](https://github.com/makeplane/plane-mcp-server/issues), and the issue might not be resolved.

You can open a new issue with this [issue form](https://github.com/makeplane/plane-mcp-server/issues/new).

### Naming conventions for issues

When opening a new issue, please use a clear and concise title that follows this format:

- For bugs: `Bug: [short description]`
- For features: `Feature: [short description]`
- For improvements: `Improvement: [short description]`
- For documentation: `Docs: [short description]`

**Examples:**

- `Bug: OAuth token refresh fails with Redis backend`
- `Feature: Add support for custom fields in work items`
- `Improvement: Better error messages for missing environment variables`
- `Docs: Clarify PAT token setup for HTTP transport`

This helps us triage and manage issues more efficiently.

## Missing a Feature?

If a feature is missing, you can _request_ a new one [here](https://github.com/makeplane/plane-mcp-server/issues/new). Describe the Plane resource or operation you need and the workflow it would unblock.

## Pull requests

Pull requests are welcome for what this repository contains:

- **Plugins** — fixes and improvements to an existing plugin, or a plugin for a new MCP client. Follow the layout of the existing plugin directories, and include a README covering setup and the network endpoints the plugin contacts.
- **Documentation** — corrections and clarifications to the README files.

Keep each pull request focused on one change, and describe how you checked it — for a plugin, the client and version you installed it in.

## Ways to contribute

- Try the Plane MCP Server with different MCP clients and give feedback
- Help with open [issues](https://github.com/makeplane/plane-mcp-server/issues) or [create your own](https://github.com/makeplane/plane-mcp-server/issues/new)
- Improve the plugins and the documentation
- Report bugs
- Propose features

## Need help? Questions and suggestions

Questions, suggestions, and thoughts are most welcome. We can also be reached on our [community forum](https://forum.plane.so).
