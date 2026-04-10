"""Cloud Monitoring (클라우드 모니터링) MCP tools.

API Reference: https://docs.e.samsungsdscloud.com/apireference/management/cloudmonitoring/
API Version: 1.0 (CURRENT)
Scp-Api-Version header value: "cloudmonitoring 1.0"

Note: getmetricperfdatalist is a POST method — excluded from GET-only tools.
"""

from typing import Annotated, Any
from fastmcp import FastMCP

from scp_management_mcp.client import SCPClient, SCPSettings

_API_VERSION = "cloudmonitoring 1.0"
_SERVICE_HOST = "cloudmonitoring"

_REGION_PARAM = Annotated[str, "SCP 리전 (kr-west1, kr-east1, kr-south1, kr-south2, kr-south3)"]


def register_tools(mcp: FastMCP, settings: SCPSettings) -> None:
    """Register all Cloud Monitoring GET tools onto the MCP server."""

    # ── Product / Resource ────────────────────────────────────────

    @mcp.tool()
    async def get_product_type_list(
        product_category_code: Annotated[str | None, "Product type category code"] = None,
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Search a list of product types supported by monitoring.

        API: GET /v1/cloudmonitorings/product/v1/product-types
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                "/v1/cloudmonitorings/product/v1/product-types",
                params={"productCategoryCode": product_category_code},
                api_version=_API_VERSION,
            )

    @mcp.tool()
    async def get_account_product_list(
        resource_type: Annotated[str, "Resource Type (X-ResourceType header, e.g. VM)"],
        page: Annotated[int | None, "Page Number (기본값: 0)"] = None,
        size: Annotated[int | None, "Page Contents Size (기본값: 10)"] = None,
        sort: Annotated[str | None, "Sorting Field List"] = None,
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Search Resource included in an Account.

        API: GET /v1/cloudmonitorings/product/v2/accounts/products
        Note: resource_type is sent as X-ResourceType header.
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                "/v1/cloudmonitorings/product/v2/accounts/products",
                params={"page": page, "size": size, "sort": sort},
                api_version=_API_VERSION,
                extra_headers={"X-ResourceType": resource_type},
            )

    @mcp.tool()
    async def get_account_members(
        page: Annotated[int | None, "Page Number (기본값: 0)"] = None,
        size: Annotated[int | None, "Page Contents Size (기본값: 10)"] = None,
        sort: Annotated[str | None, "Sorting Field List"] = None,
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Search members included in an Account.

        API: GET /v1/cloudmonitorings/product/v1/accounts/members
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                "/v1/cloudmonitorings/product/v1/accounts/members",
                params={"page": page, "size": size, "sort": sort},
                api_version=_API_VERSION,
            )

    @mcp.tool()
    async def get_metric_list(
        product_type_code: Annotated[str | None, "Product type code (e.g. VM). 미입력 시 전체 목록 조회"] = None,
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """View the list of metrics provided by Monitoring.

        API: GET /v1/cloudmonitorings/product/v2/metrics
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                "/v1/cloudmonitorings/product/v2/metrics",
                params={"productTypeCode": product_type_code},
                api_version=_API_VERSION,
            )

    # ── Address Books ─────────────────────────────────────────────

    @mcp.tool()
    async def get_address_book_list(
        page: Annotated[int | None, "Page Number (기본값: 0)"] = None,
        size: Annotated[int | None, "Page Contents Size (기본값: 10)"] = None,
        sort: Annotated[str | None, "Sorting Field List"] = None,
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Search a list of address books created by user.

        API: GET /v1/cloudmonitorings/product/v2/users/addrbooks
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                "/v1/cloudmonitorings/product/v2/users/addrbooks",
                params={"page": page, "size": size, "sort": sort},
                api_version=_API_VERSION,
            )

    @mcp.tool()
    async def get_address_book_member_list(
        addrbook_id: Annotated[int, "Address book ID"],
        page: Annotated[int | None, "Page Number (기본값: 0)"] = None,
        size: Annotated[int | None, "Page Contents Size (기본값: 10)"] = None,
        sort: Annotated[str | None, "Sorting Field List"] = None,
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Search address book members.

        API: GET /v1/cloudmonitorings/product/v2/addrbooks/{addrbookId}/members
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                f"/v1/cloudmonitorings/product/v2/addrbooks/{addrbook_id}/members",
                params={"page": page, "size": size, "sort": sort},
                api_version=_API_VERSION,
            )

    # ── Events ────────────────────────────────────────────────────

    @mcp.tool()
    async def get_account_event_list(
        event_state: Annotated[str, "Event State (e.g. ALL)"],
        query_start_dt: Annotated[str, "Query Start Date (e.g. 2021-10-23T18:00:00.000Z)"],
        query_end_dt: Annotated[str, "Query End Date (e.g. 2021-10-23T23:59:59.000Z)"],
        page: Annotated[int | None, "Page Number (기본값: 0)"] = None,
        size: Annotated[int | None, "Page Contents Size (기본값: 10)"] = None,
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Search Account Event List.

        API: GET /v1/cloudmonitorings/event/v2/accounts/events
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                "/v1/cloudmonitorings/event/v2/accounts/events",
                params={
                    "eventState": event_state,
                    "queryStartDt": query_start_dt,
                    "queryEndDt": query_end_dt,
                    "page": page,
                    "size": size,
                },
                api_version=_API_VERSION,
            )

    @mcp.tool()
    async def get_product_event_list(
        product_resource_id: Annotated[str, "Product Resource ID (e.g. INSTANCE-c4Hsd27ttDaLw533X4B6Sp)"],
        event_state: Annotated[str, "Event State (e.g. ALL)"],
        query_start_dt: Annotated[str, "Query Start Date (e.g. 2021-10-23T18:00:00.000Z)"],
        query_end_dt: Annotated[str, "Query End Date (e.g. 2021-10-23T23:59:59.000Z)"],
        metric_key: Annotated[str | None, "Metric Key (e.g. system.cpu.system.pct)"] = None,
        page: Annotated[int | None, "Page Number (기본값: 0)"] = None,
        size: Annotated[int | None, "Page Contents Size (기본값: 10)"] = None,
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Search a list of events that occurred on a product resource.

        API: GET /v1/cloudmonitorings/event/v2/events
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                "/v1/cloudmonitorings/event/v2/events",
                params={
                    "productResourceId": product_resource_id,
                    "eventState": event_state,
                    "queryStartDt": query_start_dt,
                    "queryEndDt": query_end_dt,
                    "metricKey": metric_key,
                    "page": page,
                    "size": size,
                },
                api_version=_API_VERSION,
            )

    @mcp.tool()
    async def get_event_detail(
        event_id: Annotated[str, "Event ID"],
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Show Resource Event.

        API: GET /v1/cloudmonitorings/event/v2/events/{eventId}
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                f"/v1/cloudmonitorings/event/v2/events/{event_id}",
                api_version=_API_VERSION,
            )

    @mcp.tool()
    async def get_event_notification_states(
        event_id: Annotated[str, "Event ID"],
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Search Event Notification States.

        API: GET /v1/cloudmonitorings/event/v2/events/{eventId}/notification-states
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                f"/v1/cloudmonitorings/event/v2/events/{event_id}/notification-states",
                api_version=_API_VERSION,
            )

    # ── Event Policies ────────────────────────────────────────────

    @mcp.tool()
    async def get_product_event_policy_list(
        product_resource_id: Annotated[str, "Product Resource ID (e.g. c94607c8-6a15-4e13-84f3-99cb77d478e3)"],
        metric_key: Annotated[str | None, "Metric Key (e.g. system.cpu.system.pct)"] = None,
        page: Annotated[int | None, "Page Number (기본값: 0)"] = None,
        size: Annotated[int | None, "Page Contents Size (기본값: 10)"] = None,
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Search Event Policies.

        API: GET /v1/cloudmonitorings/event/v2/event-policies
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                "/v1/cloudmonitorings/event/v2/event-policies",
                params={
                    "productResourceId": product_resource_id,
                    "metricKey": metric_key,
                    "page": page,
                    "size": size,
                },
                api_version=_API_VERSION,
            )

    @mcp.tool()
    async def get_event_policy_detail(
        event_policy_id: Annotated[int, "Event Policy ID"],
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Show Event Policy.

        API: GET /v1/cloudmonitorings/event/v2/event-policies/{eventPolicyId}
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                f"/v1/cloudmonitorings/event/v2/event-policies/{event_policy_id}",
                api_version=_API_VERSION,
            )

    @mcp.tool()
    async def get_event_policy_histories(
        event_policy_id: Annotated[int, "Event Policy ID"],
        query_start_dt: Annotated[str, "Query Start Date (e.g. 2021-10-23T18:00:00.000Z)"],
        query_end_dt: Annotated[str, "Query End Date (e.g. 2021-10-23T23:59:59.000Z)"],
        page: Annotated[int | None, "Page Number (기본값: 0)"] = None,
        size: Annotated[int | None, "Page Contents Size (기본값: 10)"] = None,
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Search event policy histories.

        API: GET /v1/cloudmonitorings/event/v2/event-policies/{eventPolicyId}/histories
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                f"/v1/cloudmonitorings/event/v2/event-policies/{event_policy_id}/histories",
                params={
                    "queryStartDt": query_start_dt,
                    "queryEndDt": query_end_dt,
                    "page": page,
                    "size": size,
                },
                api_version=_API_VERSION,
            )

    @mcp.tool()
    async def get_event_policy_notification(
        event_policy_id: Annotated[int, "Event Policy ID"],
        page: Annotated[int | None, "Page Number (기본값: 0)"] = None,
        size: Annotated[int | None, "Page Contents Size (기본값: 10)"] = None,
        sort: Annotated[str | None, "Sorting Field List"] = None,
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Search Event Policy Notification.

        API: GET /v1/cloudmonitorings/event/v2/event-policies/{eventPolicyId}/notifications
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                f"/v1/cloudmonitorings/event/v2/event-policies/{event_policy_id}/notifications",
                params={"page": page, "size": size, "sort": sort},
                api_version=_API_VERSION,
            )
