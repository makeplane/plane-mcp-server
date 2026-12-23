# Plane plugin for Claude

Connects Claude to [Plane](https://plane.so) through the hosted
[Plane MCP server](https://github.com/makeplane/plane-mcp-server). Works in
Claude Code, Claude Cowork and claude.ai.

Ask for work in the terms you already use — "what's blocking the current cycle",
"file a bug in Web for the login redirect", "move everything unstarted to next
sprint" — and Claude reads and writes it in Plane directly.

## What it provides

One MCP server, `plane`, advertising **33 tools** covering **233 operations** —
one tool per Plane resource, each taking an `action` that selects the operation.

| Area | Resources |
|---|---|
| Work | work items, work item types, comments, links, attachments, relations, properties, subscribers, activity, work logs |
| Planning | projects, cycles, modules, milestones, initiatives, states, labels, estimates, views |
| Releases | releases, release tags, release labels |
| Analytics | dashboards, widgets, charts |
| Customers | customers, customer requests, customer properties |
| Workspace | workspace, members, pages, templates, intake, collections |

Work item lists, counts and searches accept **PQL**, Plane's query language:

```
workitem(action="list", project_id=..., pql='state__group = "started" AND priority = "urgent"')
```

The `get_pql_reference` tool serves the full syntax on demand, so Claude can
look up operators and worked examples itself rather than guessing at filters.

## Safeguards

The plugin ships one skill,
[`plane-confirm-changes`](skills/plane-confirm-changes/SKILL.md). Because each
tool spans a whole resource, a tool-level destructive hint cannot separate a
read from a delete, so the skill has Claude confirm at the action level before
it:

- deletes or removes anything (`delete`, `remove_*`, `detach*` on any tool), including
  removals passed as an argument such as `remove_ids`, `detach_ids` or `unlink_ids`;
- changes a member's workspace or project role, or removes them from a project;
- attaches a file with `workitem_attachment upload_from_url`, which the Plane
  server fetches on the caller's behalf.

The skill is instructions only. It runs no scripts and ships no hooks.

## Setup

**Claude Code** — load the plugin from a local checkout:

```bash
claude --plugin-dir ./claude
```

Or validate it first:

```bash
claude plugin validate ./claude --strict
```

**claude.ai and Cowork** — zip the `claude/` folder and upload it at
**Add → Upload plugin** on <https://claude.ai/customize/plugins/yours>. The
Plane server then appears under the plugin's connectors; add it to connect.

On first use Claude opens Plane's OAuth flow in a browser; approve it and pick
your workspace. There is nothing to configure and no API key to paste — the
plugin's only connection setting is an endpoint URL, and it carries no
credentials.

## Network endpoints

| Host | Purpose |
|---|---|
| `mcp.plane.so` | The MCP server itself, and the OAuth authorization, token and registration endpoints |
| `api.plane.so` | Reached by the MCP server, server-side, to serve tool calls. The plugin never contacts it directly |

The plugin runs no code on your machine: it has no hooks, no scripts and no
local server. It reads no files, no environment variables and no credentials.
What it sends is the tool calls Claude makes to `mcp.plane.so`, and nothing goes
to any other service. Authorization lives entirely in the OAuth token the client
obtains and sends; the token is scoped `read` and `write` against the single
workspace approved during sign-in, and can be revoked from Plane at any time.

Plane's handling of the data it receives is covered by its
[privacy policy](https://plane.so/legals/privacy-policy).

## Self-hosted Plane

The hosted endpoint serves Plane Cloud. Self-hosted Commercial Edition includes its
own MCP server: [turn it on](https://developers.plane.so/dev-tools/mcp-server-self-host)
and connect your client to `https://<your-plane-domain>/mcp/http/mcp`. For Community
Edition, see [Quick start](https://github.com/makeplane/plane-mcp-server#quick-start) in the root README.

## License

MIT — see [LICENSE](LICENSE), a copy of the repository's root license.
