"""Service Watch (서비스 와치) MCP tools.

API Reference: https://docs.e.samsungsdscloud.com/apireference/management/servicewatch/
API Version: 1.2 (CURRENT)
Scp-Api-Version header value: "servicewatch 1.2"

Covers: dashboards, log groups, log streams, alerts, event rules, agent, metrics.
Note: listmetricdata and listmetricinfos are POST methods — excluded from GET-only tools.
"""

from typing import Annotated, Any
from fastmcp import FastMCP

from scp_management_mcp.client import SCPClient, SCPSettings

_API_VERSION = "servicewatch 1.2"
_SERVICE_HOST = "servicewatch"

_REGION_PARAM = Annotated[str, "SCP 리전 (kr-west1, kr-east1, kr-south1, kr-south2, kr-south3)"]


def register_tools(mcp: FastMCP, settings: SCPSettings) -> None:
    """Register all Service Watch GET tools onto the MCP server."""

    # ── Dashboards ───────────────────────────────────────────────

    @mcp.tool()
    async def list_dashboards(
        size: Annotated[int | None, "size (기본값: 20)"] = None,
        page: Annotated[int | None, "page (기본값: 0)"] = None,
        sort: Annotated[str | None, "sort (e.g. name:asc or modified_at:desc)"] = None,
        name: Annotated[str | None, "Dashboard 이름 (e.g. MyProd)"] = None,
        name_like: Annotated[str | None, "Dashboard 이름 와일드카드 검색"] = None,
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Get list of dashboards.

        API: GET /v1/dashboards
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                "/v1/dashboards",
                params={"size": size, "page": page, "sort": sort, "name": name, "name_like": name_like},
                api_version=_API_VERSION,
            )

    @mcp.tool()
    async def show_dashboard(
        dashboard_id: Annotated[str, "Dashboard unique ID (e.g. b48e730a70e74f6aa3d2555000b5c22b)"],
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Show dashboard.

        API: GET /v1/dashboards/{dashboard_id}
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                f"/v1/dashboards/{dashboard_id}",
                api_version=_API_VERSION,
            )

    # ── Log Groups ───────────────────────────────────────────────

    @mcp.tool()
    async def list_log_groups(
        size: Annotated[int | None, "size (기본값: 20)"] = None,
        page: Annotated[int | None, "page (기본값: 0)"] = None,
        sort: Annotated[str | None, "sort (e.g. created_at:desc)"] = None,
        ids: Annotated[str | None, "Log group ID 목록 (콤마 구분, e.g. id1,id2)"] = None,
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Get list of Log groups.

        API: GET /v1/log-groups
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                "/v1/log-groups",
                params={"size": size, "page": page, "sort": sort, "ids": ids},
                api_version=_API_VERSION,
            )

    @mcp.tool()
    async def show_log_group(
        log_group_id: Annotated[str, "Log group ID (e.g. bce52822147744b4afe0187164caa2e8)"],
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Show the Log group.

        API: GET /v1/log-groups/{log_group_id}
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                f"/v1/log-groups/{log_group_id}",
                api_version=_API_VERSION,
            )

    @mcp.tool()
    async def show_log_group_log_stream(
        log_group_id: Annotated[str, "Log group ID (e.g. bce52822147744b4afe0187164caa2e8)"],
        log_stream_id: Annotated[str, "Log stream ID (e.g. b0fc99a46a2c44b8b22739b130853dd8)"],
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Show the Log group log stream.

        API: GET /v1/log-groups/{log_group_id}/log-streams/{log_stream_id}
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                f"/v1/log-groups/{log_group_id}/log-streams/{log_stream_id}",
                api_version=_API_VERSION,
            )

    # ── Alerts ───────────────────────────────────────────────────

    @mcp.tool()
    async def show_alert(
        alert_id: Annotated[str, "Alert ID (e.g. 0ad6da92-634a-4f8c-932e-9d650599ab1e)"],
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Show the Alert.

        API: GET /v1/alerts/{id}
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                f"/v1/alerts/{alert_id}",
                api_version=_API_VERSION,
            )

    # ── Event Rules ──────────────────────────────────────────────

    @mcp.tool()
    async def show_event_rule(
        event_rule_id: Annotated[str, "Event rule ID (e.g. b73f95c698f540dab18860f72fafd03f)"],
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Show the Event rule.

        API: GET /v1/event-rules/{event_rule_id}
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                f"/v1/event-rules/{event_rule_id}",
                api_version=_API_VERSION,
            )

    # ── Agent ────────────────────────────────────────────────────

    @mcp.tool()
    async def show_agent_download_link(
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Show link to agent download.

        API: GET /v1/agents/download-link
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                "/v1/agents/download-link",
                api_version=_API_VERSION,
            )
