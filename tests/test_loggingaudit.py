"""Tests for Logging Audit MCP tools.

Real API paths from: https://docs.e.samsungsdscloud.com/apireference/management/loggingaudit/
"""

import httpx
import pytest
import respx
from fastmcp import FastMCP

from scp_management_mcp.tools import loggingaudit
from tests.conftest import service_base_url


@pytest.fixture
def mock_scp_api():
    with respx.mock(base_url=service_base_url("loggingaudit"), assert_all_called=False) as mock:
        yield mock


@pytest.fixture
def mcp_with_loggingaudit(scp_settings):
    mcp = FastMCP(name="test-loggingaudit")
    loggingaudit.register_tools(mcp, scp_settings)
    return mcp


class TestListLogs:
    async def test_returns_logs(self, mcp_with_loggingaudit, mock_scp_api):
        expected = {"logs": [{"id": "log-001", "created_at": "2025-12-01T00:00:00Z"}], "total": 1}
        mock_scp_api.get("/v1/logs").mock(return_value=httpx.Response(200, json=expected))

        result = await mcp_with_loggingaudit.call_tool(
            "list_logs",
            {"start_at": "2025-11-28T08:00:00Z", "end_at": "2026-02-26T08:00:00Z"},
        )
        assert result is not None

    async def test_api_version_header_sent(self, mcp_with_loggingaudit, mock_scp_api):
        route = mock_scp_api.get("/v1/logs").mock(return_value=httpx.Response(200, json={}))

        await mcp_with_loggingaudit.call_tool(
            "list_logs",
            {"start_at": "2025-11-28T08:00:00Z", "end_at": "2026-02-26T08:00:00Z"},
        )
        assert route.calls[0].request.headers["Scp-Api-Version"] == "loggingaudit 1.1"

    async def test_required_time_params_sent(self, mcp_with_loggingaudit, mock_scp_api):
        route = mock_scp_api.get("/v1/logs").mock(return_value=httpx.Response(200, json={}))

        await mcp_with_loggingaudit.call_tool(
            "list_logs",
            {"start_at": "2025-11-28T08:00:00Z", "end_at": "2026-02-26T08:00:00Z", "size": 10, "page": 0},
        )
        query = route.calls[0].request.url.query
        assert b"start_at" in query
        assert b"end_at" in query

    async def test_http_error_propagates(self, mcp_with_loggingaudit, mock_scp_api):
        mock_scp_api.get("/v1/logs").mock(return_value=httpx.Response(401, json={"message": "Unauthorized"}))

        with pytest.raises(Exception):
            await mcp_with_loggingaudit.call_tool(
                "list_logs",
                {"start_at": "2025-11-28T08:00:00Z", "end_at": "2026-02-26T08:00:00Z"},
            )


class TestShowLog:
    async def test_returns_log_detail(self, mcp_with_loggingaudit, mock_scp_api):
        log_id = "log-001"
        mock_scp_api.get(f"/v1/logs/{log_id}").mock(
            return_value=httpx.Response(200, json={"id": log_id})
        )
        result = await mcp_with_loggingaudit.call_tool("show_log", {"logging_id": log_id})
        assert result is not None


class TestListTrails:
    async def test_returns_trails(self, mcp_with_loggingaudit, mock_scp_api):
        mock_scp_api.get("/v1/trails").mock(
            return_value=httpx.Response(200, json={"trails": [], "total": 0})
        )
        result = await mcp_with_loggingaudit.call_tool("list_trails", {})
        assert result is not None

    async def test_optional_filters_sent(self, mcp_with_loggingaudit, mock_scp_api):
        route = mock_scp_api.get("/v1/trails").mock(return_value=httpx.Response(200, json={}))

        await mcp_with_loggingaudit.call_tool(
            "list_trails",
            {"trail_name": "my-trail", "state": "ACTIVE"},
        )
        query = route.calls[0].request.url.query
        assert b"trail_name=my-trail" in query
        assert b"state=ACTIVE" in query


class TestShowTrail:
    async def test_returns_trail_detail(self, mcp_with_loggingaudit, mock_scp_api):
        trail_id = "trail-001"
        mock_scp_api.get(f"/v1/trails/{trail_id}").mock(
            return_value=httpx.Response(200, json={"id": trail_id})
        )
        result = await mcp_with_loggingaudit.call_tool("show_trail", {"trail_id": trail_id})
        assert result is not None
