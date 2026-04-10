"""Tests for Service Watch MCP tools.

Real API paths from: https://docs.e.samsungsdscloud.com/apireference/management/servicewatch/
"""

import httpx
import pytest
import respx
from fastmcp import FastMCP

from scp_management_mcp.tools import servicewatch
from tests.conftest import service_base_url


@pytest.fixture
def mock_scp_api():
    with respx.mock(base_url=service_base_url("servicewatch"), assert_all_called=False) as mock:
        yield mock


@pytest.fixture
def mcp_with_servicewatch(scp_settings):
    mcp = FastMCP(name="test-servicewatch")
    servicewatch.register_tools(mcp, scp_settings)
    return mcp


class TestListDashboards:
    async def test_returns_dashboards(self, mcp_with_servicewatch, mock_scp_api):
        mock_scp_api.get("/v1/dashboards").mock(
            return_value=httpx.Response(200, json={"dashboards": [], "total": 0})
        )
        result = await mcp_with_servicewatch.call_tool("list_dashboards", {})
        assert result is not None

    async def test_api_version_header_sent(self, mcp_with_servicewatch, mock_scp_api):
        route = mock_scp_api.get("/v1/dashboards").mock(return_value=httpx.Response(200, json={}))
        await mcp_with_servicewatch.call_tool("list_dashboards", {})
        assert route.calls[0].request.headers["Scp-Api-Version"] == "servicewatch 1.2"

    async def test_name_filter_sent(self, mcp_with_servicewatch, mock_scp_api):
        route = mock_scp_api.get("/v1/dashboards").mock(return_value=httpx.Response(200, json={}))
        await mcp_with_servicewatch.call_tool("list_dashboards", {"name": "MyProd"})
        assert b"name=MyProd" in route.calls[0].request.url.query


class TestShowDashboard:
    async def test_returns_dashboard(self, mcp_with_servicewatch, mock_scp_api):
        dash_id = "b48e730a70e74f6aa3d2555000b5c22b"
        mock_scp_api.get(f"/v1/dashboards/{dash_id}").mock(
            return_value=httpx.Response(200, json={"id": dash_id})
        )
        result = await mcp_with_servicewatch.call_tool("show_dashboard", {"dashboard_id": dash_id})
        assert result is not None


class TestListLogGroups:
    async def test_returns_log_groups(self, mcp_with_servicewatch, mock_scp_api):
        mock_scp_api.get("/v1/log-groups").mock(
            return_value=httpx.Response(200, json={"log_groups": [], "total": 0})
        )
        result = await mcp_with_servicewatch.call_tool("list_log_groups", {})
        assert result is not None

    async def test_ids_filter_sent(self, mcp_with_servicewatch, mock_scp_api):
        route = mock_scp_api.get("/v1/log-groups").mock(return_value=httpx.Response(200, json={}))
        await mcp_with_servicewatch.call_tool("list_log_groups", {"ids": "id1,id2"})
        assert b"ids=id1%2Cid2" in route.calls[0].request.url.query or b"ids=id1,id2" in route.calls[0].request.url.query


class TestShowLogGroup:
    async def test_returns_log_group(self, mcp_with_servicewatch, mock_scp_api):
        lg_id = "bce52822147744b4afe0187164caa2e8"
        mock_scp_api.get(f"/v1/log-groups/{lg_id}").mock(
            return_value=httpx.Response(200, json={"id": lg_id})
        )
        result = await mcp_with_servicewatch.call_tool("show_log_group", {"log_group_id": lg_id})
        assert result is not None


class TestShowLogGroupLogStream:
    async def test_returns_log_stream(self, mcp_with_servicewatch, mock_scp_api):
        lg_id = "bce52822147744b4afe0187164caa2e8"
        ls_id = "b0fc99a46a2c44b8b22739b130853dd8"
        mock_scp_api.get(f"/v1/log-groups/{lg_id}/log-streams/{ls_id}").mock(
            return_value=httpx.Response(200, json={"id": ls_id})
        )
        result = await mcp_with_servicewatch.call_tool(
            "show_log_group_log_stream",
            {"log_group_id": lg_id, "log_stream_id": ls_id},
        )
        assert result is not None


class TestShowAlert:
    async def test_returns_alert(self, mcp_with_servicewatch, mock_scp_api):
        alert_id = "0ad6da92-634a-4f8c-932e-9d650599ab1e"
        mock_scp_api.get(f"/v1/alerts/{alert_id}").mock(
            return_value=httpx.Response(200, json={"id": alert_id})
        )
        result = await mcp_with_servicewatch.call_tool("show_alert", {"alert_id": alert_id})
        assert result is not None

    async def test_not_found_raises(self, mcp_with_servicewatch, mock_scp_api):
        mock_scp_api.get("/v1/alerts/nonexistent").mock(
            return_value=httpx.Response(404, json={"message": "Not found"})
        )
        with pytest.raises(Exception):
            await mcp_with_servicewatch.call_tool("show_alert", {"alert_id": "nonexistent"})


class TestShowEventRule:
    async def test_returns_event_rule(self, mcp_with_servicewatch, mock_scp_api):
        rule_id = "b73f95c698f540dab18860f72fafd03f"
        mock_scp_api.get(f"/v1/event-rules/{rule_id}").mock(
            return_value=httpx.Response(200, json={"id": rule_id})
        )
        result = await mcp_with_servicewatch.call_tool("show_event_rule", {"event_rule_id": rule_id})
        assert result is not None


class TestShowAgentDownloadLink:
    async def test_returns_download_link(self, mcp_with_servicewatch, mock_scp_api):
        mock_scp_api.get("/v1/agents/download-link").mock(
            return_value=httpx.Response(200, json={"download_link": "https://example.com/agent.zip"})
        )
        result = await mcp_with_servicewatch.call_tool("show_agent_download_link", {})
        assert result is not None
