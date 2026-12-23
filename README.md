# Plane MCP Server

A [Model Context Protocol](https://modelcontextprotocol.io) server for
[Plane](https://plane.so). Gives an AI agent tools to read and manage projects,
work items, cycles, modules, releases, customers and more.

> [!IMPORTANT]
> **The local (stdio) transport is deprecated, and v0.3.7 is the last version of
> [`plane-mcp-server`](https://pypi.org/project/plane-mcp-server/) on PyPI.**
> See [Quick start](#quick-start) for what to use instead, and
> [#327](https://github.com/makeplane/plane-mcp-server/issues/327) for the
> announcement.
>
> The server's source code is developed in a private repository. This repository
> holds the client plugins, the documentation and the issue tracker.

- **33 tools**, one per Plane resource, covering 233 operations
- **Remote** — streamable HTTP, hosted by Plane or on your own Plane domain
- **OAuth or access token** authentication

## Quick start

| Your Plane | Use |
|---|---|
| Plane Cloud | The hosted server at `https://mcp.plane.so/http/mcp` |
| Self-hosted Commercial Edition | The MCP server that is included: [turn it on](https://developers.plane.so/dev-tools/mcp-server-self-host), then connect to `https://<your-plane-domain>/mcp/http/mcp` |
| Community Edition | v0.3.7 over [stdio](#stdio--deprecated) for now. The remote server needs a Plane OAuth app, and Community Edition doesn't have OAuth apps |

Add the server's URL to your MCP client and sign in with your Plane account:

```json
{
  "mcpServers": {
    "plane": {
      "url": "https://mcp.plane.so/http/mcp"
    }
  }
}
```

Some clients use a different key or a settings page. See
[Connect a client](https://developers.plane.so/dev-tools/mcp-server#connect-a-client)
in the developer docs.

## In this repository

| Path | Contents |
|---|---|
| [`antigravity/`](antigravity/) | Plane plugin for Antigravity |
| [`claude/`](claude/) | Plane plugin for Claude (Claude Code, Cowork and claude.ai) |
| [`grok/`](grok/) | Plane plugin for Grok Build |
| `README.md` | Usage, configuration and the tool overview |

All three plugins connect to the hosted server at `mcp.plane.so` and sign in with
OAuth; see each plugin's README for setup.

## Transports

The URLs below are for Plane Cloud. On Commercial Edition, replace
`https://mcp.plane.so` with `https://<your-plane-domain>/mcp`.

### HTTP with OAuth

`https://mcp.plane.so/http/mcp`

The OAuth flow is handled on connect; no credentials in your config. For clients
without native remote MCP support, bridge with `mcp-remote`:

```json
{
  "mcpServers": {
    "plane": {
      "command": "npx",
      "args": ["mcp-remote@latest", "https://mcp.plane.so/http/mcp"]
    }
  }
}
```

Requires Node.js 22+.

### HTTP with an access token

`https://mcp.plane.so/http/api-key/mcp`

For CI, scripts and headless agents. Create a token under **Profile Settings →
Personal Access Tokens** or **Workspace Settings → Access Tokens**.

| Header | Value |
|---|---|
| `Authorization` | `Bearer <PAT>` |
| `X-Workspace-slug` | `<workspace-slug>` |

```json
{
  "mcpServers": {
    "plane": {
      "url": "https://mcp.plane.so/http/api-key/mcp",
      "headers": {
        "Authorization": "Bearer <PAT>",
        "X-Workspace-slug": "<workspace-slug>"
      }
    }
  }
}
```

With `mcp-remote`, pass each header as a `--header` argument. It doesn't read a
`headers` key:

```json
{
  "mcpServers": {
    "plane": {
      "command": "npx",
      "args": [
        "mcp-remote@latest",
        "https://mcp.plane.so/http/api-key/mcp",
        "--header",
        "Authorization:${PLANE_AUTH_HEADER}",
        "--header",
        "X-Workspace-slug:${PLANE_WORKSPACE_SLUG}"
      ],
      "env": {
        "PLANE_AUTH_HEADER": "Bearer <PAT>",
        "PLANE_WORKSPACE_SLUG": "<workspace-slug>"
      }
    }
  }
}
```

### stdio — deprecated

Runs v0.3.7 from PyPI as a subprocess of your MCP client. v0.3.7 stays available,
but it won't get new features or fixes. Use it for Community Edition only.

```json
{
  "mcpServers": {
    "plane": {
      "command": "uvx",
      "args": ["plane-mcp-server", "stdio"],
      "env": {
        "PLANE_API_KEY": "<your-api-key>",
        "PLANE_WORKSPACE_SLUG": "<your-workspace-slug>",
        "PLANE_BASE_URL": "https://plane.example.com"
      }
    }
  }
}
```

Requires Python 3.11+ and [`uv`](https://docs.astral.sh/uv/).

### SSE — deprecated

`https://mcp.plane.so/sse` is maintained for backward compatibility only. Use an
HTTP transport instead.

## Tools

The server advertises 33 tools, one per resource. Each takes an `action`
parameter that selects the operation:

```python
workitem(action="create", project_id=..., name="Fix login")
workitem(action="list", project_id=..., pql='state__group = "started"')
cycle(action="archive", project_id=..., cycle_id=...)
```

Every tool's description lists its actions with their required and optional
parameters, so the catalogue is self-documenting at call time.

**→ [Full tool and action reference](https://developers.plane.so/dev-tools/mcp-server-tools)**
in the [Plane developer docs](https://developers.plane.so/dev-tools/mcp-server).

Some resources exist at both project and workspace scope. The idiom is uniform:
supply `project_id` for the project's own set, omit it for the workspace's.

### Querying work items

List, count and search accept **PQL**, Plane's query language:

```python
workitem(action="list", project_id=..., pql='state__group = "started" AND priority = "urgent"')
workitem(action="count", pql='assignees__id = "<member id>"', group_by="state_id")
```

Call `get_pql_reference` for the full syntax, operators and worked examples.

### Epics

There are no epic tools. An epic is a work item whose type is named "Epic":

1. `workitem_type resolve` with `project_id` and `name="Epic"` → `id` is the `type_id`.
2. `workitem create` with that `type_id`.
3. `workitem list` with `pql='type = "<type id>"'`.

### Upgrading from the per-operation tools

Earlier releases exposed one tool per API operation. **Existing integrations keep
working**: 169 of those 177 names still resolve to the consolidated tool, so a
saved prompt or script calling `create_work_item` or `list_cycles` needs no
change. They are no longer advertised, and they keep the parameter names they
shipped with (`work_item_id`, not `workitem_id`).

Seven names chose between two operations with a parameter
(`manage_project_archive(archive=False)`), which one tool-and-action pair cannot
reproduce; calling one tells you its replacement. `get_pql_reference` is
unchanged.

## Configuration

### Authentication

| Variable | Required for | Purpose |
|---|---|---|
| `PLANE_API_KEY` | stdio | API key |
| `PLANE_WORKSPACE_SLUG` | stdio | Target workspace |
| `PLANE_BASE_URL` | optional | Plane API URL (default `https://api.plane.so`) |

The remote transports carry credentials in the connection — the OAuth flow or the
PAT headers — and need none of these.

### Outbound proxy for attachment uploads

`HTTP_PROXY` / `HTTPS_PROXY` / `NO_PROXY` (and their lowercase forms) are honored
for the attachment-upload-from-URL fetch (`upload_from_url`). When a proxy
applies to a given request, **the proxy — not this server — is that request's
SSRF control**: the server does not pin or validate the target's resolved
address itself, since the proxy connects to and resolves the target
independently. Scope `NO_PROXY` and proxy egress policy accordingly.

### Running the HTTP server yourself

Commercial Edition includes the server. To run it on its own host, use the
`makeplane/plane-mcp-server` image. Both are described in
[Self-host the MCP server](https://developers.plane.so/dev-tools/mcp-server-self-host).

From v4.2.0, the image has the same version as Plane. Use the tag that matches
your Plane version, not `stable`, which can be newer than your Plane. Changes are
listed in the [Plane changelog](https://plane.so/changelog).

The server listens on port 8211:

| Route | Authentication |
|---|---|
| `/http/mcp` | OAuth |
| `/http/api-key/mcp` | Personal access token headers |
| `/sse` | OAuth (deprecated) |

| Variable | Purpose |
|---|---|
| `PLANE_INTERNAL_BASE_URL` | Internal URL for server-to-server calls, preferred over `PLANE_BASE_URL` |
| `REDIS_URL` | OAuth token storage as one connection URL (`redis://` or `rediss://` for TLS); wins over host/port |
| `REDIS_HOST` / `REDIS_PORT` | OAuth token storage; falls back to in-memory |
| `PLANE_OAUTH_PROVIDER_*` | OAuth client credentials and base URL |
| `MCP_PATH_PREFIX` | Path prefix for the HTTP routes, when mounted behind a proxy — `/plane` serves `/plane/http/mcp` |

### OAuth redirect URIs

The OAuth transports validate each client's redirect URI against an allowlist.
Common clients (Cursor, VS Code, Claude.ai, ChatGPT connectors, localhost) are
allowed by default.

To onboard a new client without a release, append patterns:

```bash
export PLANE_OAUTH_ALLOWED_REDIRECT_URIS="https://newclient.com/cb,https://other.app/oauth/*"
```

`*` matches any port, path segment or subdomain. Keep the host pinned and
wildcard only the port or path.

### Logging

Structured JSON. Each tool call logs its name, duration, status and — when
available — an opaque user id and the workspace slug.

```bash
export LOG_USER_INFO=true    # also log the display name (PII); default false
export LOG_PAYLOADS=false    # keep request payloads out of logs; default true
```

Only the OAuth and PAT transports carry a display name; stdio is unaffected.

## Issues and contributing

The server's source is not in this repository, so code changes to the server
cannot be submitted here. You can still:

- **Report a bug or request a feature** in
  [issues](https://github.com/makeplane/plane-mcp-server/issues).
- **Open a pull request** against the plugins or the documentation in this
  repository.
- **Report a vulnerability** privately, as described in
  [SECURITY.md](SECURITY.md).

See [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Migrating from the Node.js server

`@makeplane/plane-mcp-server` (Node.js) is deprecated and unmaintained. The
remote server replaces it: connect as shown in [Quick start](#quick-start).

On Community Edition, use the [stdio](#stdio--deprecated) configuration and rename
the environment variables:

| Node.js | Python |
|---|---|
| `PLANE_API_KEY` | `PLANE_API_KEY` |
| `PLANE_API_HOST_URL` | `PLANE_BASE_URL` |
| `PLANE_WORKSPACE_SLUG` | `PLANE_WORKSPACE_SLUG` |

## License

The plugins and documentation in this repository are MIT licensed — see
[LICENSE](LICENSE). Each release of `plane-mcp-server` on PyPI carries its own
license terms in its package metadata. From v4.2.0, the Docker image is covered by
the [Plane Commercial License](https://plane.so/legals/eula).
