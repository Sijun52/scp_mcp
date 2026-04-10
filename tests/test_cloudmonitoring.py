"""Tests for Cloud Monitoring MCP tools.

Real API paths from: https://docs.e.samsungsdscloud.com/apireference/management/cloudmonitoring/
"""

import httpx
import pytest
import respx
from fastmcp import FastMCP

from scp_management_mcp.tools import cloudmonitoring
from tests.conftest import service_base_url


@pytest.fixture
def mock_scp_api():
    with respx.mock(base_url=service_base_url("cloudmonitoring"), assert_all_called=False) as mock:
        yield mock


@pytest.fixture
def mcp_with_cloudmonitoring(scp_settings):
    mcp = FastMCP(name="test-cloudmonitoring")
    cloudmonitoring.register_tools(mcp, scp_settings)
    return mcp


class TestGetProductTypeList:
    async def test_returns_product_types(self, mcp_with_cloudmonitoring, mock_scp_api):
        mock_scp_api.get("/v1/cloudmonitorings/product/v1/product-types").mock(
            return_value=httpx.Response(200, json={"productTypes": []})
        )
        result = await mcp_with_cloudmonitoring.call_tool("get_product_type_list", {})
        assert result is not None

    async def test_api_version_header_sent(self, mcp_with_cloudmonitoring, mock_scp_api):
        route = mock_scp_api.get("/v1/cloudmonitorings/product/v1/product-types").mock(
            return_value=httpx.Response(200, json={})
        )
        await mcp_with_cloudmonitoring.call_tool("get_product_type_list", {})
        assert route.calls[0].request.headers["Scp-Api-Version"] == "cloudmonitoring 1.0"


class TestGetAccountProductList:
    async def test_x_resource_type_header_sent(self, mcp_with_cloudmonitoring, mock_scp_api):
        route = mock_scp_api.get("/v1/cloudmonitorings/product/v2/accounts/products").mock(
            return_value=httpx.Response(200, json={})
        )
        await mcp_with_cloudmonitoring.call_tool(
            "get_account_product_list",
            {"resource_type": "VM"},
        )
        assert route.calls[0].request.headers["X-ResourceType"] == "VM"


class TestGetAccountMembers:
    async def test_returns_members(self, mcp_with_cloudmonitoring, mock_scp_api):
        mock_scp_api.get("/v1/cloudmonitorings/product/v1/accounts/members").mock(
            return_value=httpx.Response(200, json={"members": []})
        )
        result = await mcp_with_cloudmonitoring.call_tool("get_account_members", {})
        assert result is not None


class TestGetMetricList:
    async def test_returns_metrics(self, mcp_with_cloudmonitoring, mock_scp_api):
        mock_scp_api.get("/v1/cloudmonitorings/product/v2/metrics").mock(
            return_value=httpx.Response(200, json={"metrics": []})
        )
        result = await mcp_with_cloudmonitoring.call_tool("get_metric_list", {})
        assert result is not None

    async def test_product_type_code_sent(self, mcp_with_cloudmonitoring, mock_scp_api):
        route = mock_scp_api.get("/v1/cloudmonitorings/product/v2/metrics").mock(
            return_value=httpx.Response(200, json={})
        )
        await mcp_with_cloudmonitoring.call_tool("get_metric_list", {"product_type_code": "VM"})
        assert b"productTypeCode=VM" in route.calls[0].request.url.query


class TestGetAddressBookList:
    async def test_returns_address_books(self, mcp_with_cloudmonitoring, mock_scp_api):
        mock_scp_api.get("/v1/cloudmonitorings/product/v2/users/addrbooks").mock(
            return_value=httpx.Response(200, json={"addrbooks": []})
        )
        result = await mcp_with_cloudmonitoring.call_tool("get_address_book_list", {})
        assert result is not None


class TestGetAddressBookMemberList:
    async def test_returns_members(self, mcp_with_cloudmonitoring, mock_scp_api):
        addrbook_id = 42
        mock_scp_api.get(f"/v1/cloudmonitorings/product/v2/addrbooks/{addrbook_id}/members").mock(
            return_value=httpx.Response(200, json={"members": []})
        )
        result = await mcp_with_cloudmonitoring.call_tool(
            "get_address_book_member_list",
            {"addrbook_id": addrbook_id},
        )
        assert result is not None


class TestGetAccountEventList:
    async def test_returns_events(self, mcp_with_cloudmonitoring, mock_scp_api):
        mock_scp_api.get("/v1/cloudmonitorings/event/v2/accounts/events").mock(
            return_value=httpx.Response(200, json={"events": []})
        )
        result = await mcp_with_cloudmonitoring.call_tool(
            "get_account_event_list",
            {
                "event_state": "ALL",
                "query_start_dt": "2021-10-23T18:00:00.000Z",
                "query_end_dt": "2021-10-23T23:59:59.000Z",
            },
        )
        assert result is not None

    async def test_required_params_sent(self, mcp_with_cloudmonitoring, mock_scp_api):
        route = mock_scp_api.get("/v1/cloudmonitorings/event/v2/accounts/events").mock(
            return_value=httpx.Response(200, json={})
        )
        await mcp_with_cloudmonitoring.call_tool(
            "get_account_event_list",
            {
                "event_state": "ALL",
                "query_start_dt": "2021-10-23T18:00:00.000Z",
                "query_end_dt": "2021-10-23T23:59:59.000Z",
            },
        )
        query = route.calls[0].request.url.query
        assert b"eventState=ALL" in query
        assert b"queryStartDt" in query
        assert b"queryEndDt" in query


class TestGetProductEventList:
    async def test_returns_events(self, mcp_with_cloudmonitoring, mock_scp_api):
        mock_scp_api.get("/v1/cloudmonitorings/event/v2/events").mock(
            return_value=httpx.Response(200, json={"events": []})
        )
        result = await mcp_with_cloudmonitoring.call_tool(
            "get_product_event_list",
            {
                "product_resource_id": "INSTANCE-abc",
                "event_state": "ALL",
                "query_start_dt": "2021-10-23T18:00:00.000Z",
                "query_end_dt": "2021-10-23T23:59:59.000Z",
            },
        )
        assert result is not None


class TestGetEventDetail:
    async def test_returns_event(self, mcp_with_cloudmonitoring, mock_scp_api):
        event_id = "evt-001"
        mock_scp_api.get(f"/v1/cloudmonitorings/event/v2/events/{event_id}").mock(
            return_value=httpx.Response(200, json={"id": event_id})
        )
        result = await mcp_with_cloudmonitoring.call_tool("get_event_detail", {"event_id": event_id})
        assert result is not None


class TestGetEventNotificationStates:
    async def test_returns_states(self, mcp_with_cloudmonitoring, mock_scp_api):
        event_id = "evt-001"
        mock_scp_api.get(f"/v1/cloudmonitorings/event/v2/events/{event_id}/notification-states").mock(
            return_value=httpx.Response(200, json={"states": []})
        )
        result = await mcp_with_cloudmonitoring.call_tool(
            "get_event_notification_states", {"event_id": event_id}
        )
        assert result is not None


class TestGetProductEventPolicyList:
    async def test_returns_policies(self, mcp_with_cloudmonitoring, mock_scp_api):
        mock_scp_api.get("/v1/cloudmonitorings/event/v2/event-policies").mock(
            return_value=httpx.Response(200, json={"policies": []})
        )
        result = await mcp_with_cloudmonitoring.call_tool(
            "get_product_event_policy_list",
            {"product_resource_id": "c94607c8-6a15-4e13-84f3-99cb77d478e3"},
        )
        assert result is not None


class TestGetEventPolicyDetail:
    async def test_returns_policy(self, mcp_with_cloudmonitoring, mock_scp_api):
        policy_id = 7226
        mock_scp_api.get(f"/v1/cloudmonitorings/event/v2/event-policies/{policy_id}").mock(
            return_value=httpx.Response(200, json={"id": policy_id})
        )
        result = await mcp_with_cloudmonitoring.call_tool(
            "get_event_policy_detail", {"event_policy_id": policy_id}
        )
        assert result is not None


class TestGetEventPolicyHistories:
    async def test_returns_histories(self, mcp_with_cloudmonitoring, mock_scp_api):
        policy_id = 7226
        mock_scp_api.get(f"/v1/cloudmonitorings/event/v2/event-policies/{policy_id}/histories").mock(
            return_value=httpx.Response(200, json={"histories": []})
        )
        result = await mcp_with_cloudmonitoring.call_tool(
            "get_event_policy_histories",
            {
                "event_policy_id": policy_id,
                "query_start_dt": "2021-10-23T18:00:00.000Z",
                "query_end_dt": "2021-10-23T23:59:59.000Z",
            },
        )
        assert result is not None


class TestGetEventPolicyNotification:
    async def test_returns_notifications(self, mcp_with_cloudmonitoring, mock_scp_api):
        policy_id = 7226
        mock_scp_api.get(f"/v1/cloudmonitorings/event/v2/event-policies/{policy_id}/notifications").mock(
            return_value=httpx.Response(200, json={"notifications": []})
        )
        result = await mcp_with_cloudmonitoring.call_tool(
            "get_event_policy_notification", {"event_policy_id": policy_id}
        )
        assert result is not None
