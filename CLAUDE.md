# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

SCP (Samsung Cloud Platform) Management API MCP Server — wraps SCP OpenAPI endpoints as FastMCP tools so AI assistants can query SCP Management services.

Covered services (GET only):
- **Logging Audit** — `loggingaudit 1.1`
- **Network Logging** — `network-logging 1.0`
- **Service Watch** — `servicewatch 1.2`
- **Cloud Monitoring** — `cloudmonitoring 1.0`

## Commands

```bash
# Install dependencies
uv sync --all-extras

# Run all tests
uv run pytest

# Run a single test file
uv run pytest tests/test_loggingaudit.py -v

# Run a specific test class or function
uv run pytest tests/test_cloudmonitoring.py::TestGetProductTypeList -v

# Lint
uv run ruff check .

# Start the MCP server (stdio transport)
uv run scp-management-mcp-server
```

## Architecture

```
pyproject.toml              # project config, dependencies, entry point
src/scp_management_mcp/
    server.py               # FastMCP app; calls register_tools() from each module
    client.py               # SCPClient (httpx async) + SCPSettings (pydantic-settings)
    tools/
        loggingaudit.py     # list_logs, show_log, list_trails, show_trail
        network_logging.py  # list_network_logging_configurations, list_network_logging_storages
        servicewatch.py     # list_dashboards, show_dashboard, list_log_groups, show_log_group,
                            #   show_log_group_log_stream, show_alert, show_event_rule, show_agent_download_link
        cloudmonitoring.py  # 14 tools: product types, account products, metrics, address books,
                            #   events, event policies
tests/                      # mirrors tools/ structure; uses respx for HTTP mocking
```

Each tool module exposes a single `register_tools(mcp, settings)` function. `server.py` imports and calls all four, then calls `mcp.run()`.

## Authentication

SCP uses HMAC-SHA256 per-request signing. All logic lives in `client.py`.

**Signature formula** (no projectId):
```
Base64(HmacSHA256(METHOD + encodeURI(url) + timestamp + accessKey + clientType, secretKey))
```

**Required request headers:**
- `Scp-Accesskey` — access key
- `Scp-Timestamp` — current time in milliseconds (Unix epoch)
- `Scp-Signature` — computed HMAC signature
- `Scp-ClientType` — client type string
- `Accept-Language` — e.g. `en-US`
- `Scp-Api-Version` — service-specific version (e.g. `"loggingaudit 1.1"`)
- `Scp-Session-Token` — only included when set in settings

Auth details: https://docs.e.samsungsdscloud.com/apireference/api-common/

## Base URL

Each service has its own base URL:
```
https://{service_host}.{region}.{environment}.samsungsdscloud.com
```

| Service | `service_host` (`_SERVICE_HOST`) |
|---|---|
| Logging Audit | `loggingaudit` |
| Network Logging | `network-logging` |
| Service Watch | `servicewatch` |
| Cloud Monitoring | `cloudmonitoring` |

`environment` is set via `SCP_ENVIRONMENT` env var. `region` defaults to `kr-west1` (override with `SCP_REGION`).

## Adding a New Tool

1. Find the GET endpoint path from the SCP docs (JS SPA — use `curl | grep 'name=description'`).
2. Add an `async def` inside `register_tools()` in the relevant `tools/<service>.py`, decorated with `@mcp.tool()`.
3. Use `Annotated[type, "description"]` for every parameter.
4. Call `client.get(path, params={...}, api_version=_API_VERSION)` — `None` values are filtered automatically.
5. For headers-as-params (e.g. `X-ResourceType`), pass `extra_headers={"Header-Name": value}`.
6. Add a test in `tests/test_<service>.py` — each test file defines its own `mock_scp_api` fixture using `service_base_url(host)` from `conftest.py`.

## Environment Variables

Copy `.env.example` to `.env`:

| Variable | Purpose | Default |
|---|---|---|
| `SCP_ENVIRONMENT` | SCP environment (`e`, `s`, `g`) | `e` |
| `SCP_REGION` | SCP region | `kr-west1` |
| `SCP_ACCESS_KEY` | Access key | — |
| `SCP_ACCESS_SECRET_KEY` | Secret key | — |
| `SCP_CLIENT_TYPE` | Client type string | — |
| `SCP_LANGUAGE` | Accept-Language value | `en-US` |
| `SCP_SESSION_TOKEN` | Optional session token | — |

Priority: env vars > `.env` file > code defaults. `.env` is gitignored.

## Discovering Real API Paths

The SCP docs site is a JS SPA — WebFetch only returns navigation HTML. Use curl:

```bash
# Get all API names for a service
curl -s "https://docs.e.samsungsdscloud.com/apireference/management/loggingaudit/" | grep -o 'id="m-[^"]*"'

# Get actual endpoint path and params for a specific API
curl -s "https://docs.e.samsungsdscloud.com/apireference/management/loggingaudit/apis/listlogs/1.1/" | grep 'name=description' | grep -o 'content="[^"]*"'
```
