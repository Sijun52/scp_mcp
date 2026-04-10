"""Tests for Network Logging MCP tools.

Real API paths from: https://docs.e.samsungsdscloud.com/apireference/management/network-logging/
"""

import httpx
import pytest
import respx
from fastmcp import FastMCP

from scp_management_mcp.tools import network_logging
from tests.conftest import service_base_url


@pytest.fixture
def mock_scp_api():
    with respx.mock(base_url=service_base_url("network-logging"), assert_all_called=False) as mock:
        yield mock


@pytest.fixture
def mcp_with_network_logging(scp_settings):
    mcp = FastMCP(name="test-network-logging")
    network_logging.register_tools(mcp, scp_settings)
    return mcp


class TestListNetworkLoggingConfigurations:
    async def test_returns_configurations(self, mcp_with_network_logging, mock_scp_api):
        expected = {"configurations": [], "count": 0}
        mock_scp_api.get("/v1/network-logging/configurations").mock(
            return_value=httpx.Response(200, json=expected)
        )
        result = await mcp_with_network_logging.call_tool(
            "list_network_logging_configurations",
            {"resource_type": "FIREWALL"},
        )
        assert result is not None

    async def test_required_resource_type_sent(self, mcp_with_network_logging, mock_scp_api):
        route = mock_scp_api.get("/v1/network-logging/configurations").mock(
            return_value=httpx.Response(200, json={})
        )
        await mcp_with_network_logging.call_tool(
            "list_network_logging_configurations",
            {"resource_type": "SECURITY_GROUP"},
        )
        assert b"resource_type=SECURITY_GROUP" in route.calls[0].request.url.query

    async def test_api_version_header_sent(self, mcp_with_network_logging, mock_scp_api):
        route = mock_scp_api.get("/v1/network-logging/configurations").mock(
            return_value=httpx.Response(200, json={})
        )
        await mcp_with_network_logging.call_tool(
            "list_network_logging_configurations",
            {"resource_type": "NAT"},
        )
        assert route.calls[0].request.headers["Scp-Api-Version"] == "network-logging 1.0"

    async def test_optional_params_sent(self, mcp_with_network_logging, mock_scp_api):
        route = mock_scp_api.get("/v1/network-logging/configurations").mock(
            return_value=httpx.Response(200, json={})
        )
        await mcp_with_network_logging.call_tool(
            "list_network_logging_configurations",
            {"resource_type": "FIREWALL", "resource_name": "my-fw", "limit": 20},
        )
        query = route.calls[0].request.url.query
        assert b"resource_name=my-fw" in query
        assert b"limit=20" in query

    async def test_http_error_propagates(self, mcp_with_network_logging, mock_scp_api):
        mock_scp_api.get("/v1/network-logging/configurations").mock(
            return_value=httpx.Response(403, json={"message": "Forbidden"})
        )
        with pytest.raises(Exception):
            await mcp_with_network_logging.call_tool(
                "list_network_logging_configurations",
                {"resource_type": "FIREWALL"},
            )


class TestListNetworkLoggingStorages:
    async def test_returns_storages(self, mcp_with_network_logging, mock_scp_api):
        mock_scp_api.get("/v1/network-logging/storages").mock(
            return_value=httpx.Response(200, json={"storages": [], "count": 0})
        )
        result = await mcp_with_network_logging.call_tool(
            "list_network_logging_storages",
            {"resource_type": "NAT"},
        )
        assert result is not None

    async def test_required_resource_type_sent(self, mcp_with_network_logging, mock_scp_api):
        route = mock_scp_api.get("/v1/network-logging/storages").mock(
            return_value=httpx.Response(200, json={})
        )
        await mcp_with_network_logging.call_tool(
            "list_network_logging_storages",
            {"resource_type": "FIREWALL"},
        )
        assert b"resource_type=FIREWALL" in route.calls[0].request.url.query
