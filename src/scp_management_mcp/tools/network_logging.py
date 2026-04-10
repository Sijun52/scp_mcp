"""Network Logging (네트워크 로깅) MCP tools.

API Reference: https://docs.e.samsungsdscloud.com/apireference/management/network-logging/
API Version: 1.0 (CURRENT)
Scp-Api-Version header value: "network-logging 1.0"
"""

from typing import Annotated, Any
from fastmcp import FastMCP

from scp_management_mcp.client import SCPClient, SCPSettings

_API_VERSION = "network-logging 1.0"
_SERVICE_HOST = "network-logging"

_REGION_PARAM = Annotated[str, "SCP 리전 (kr-west1, kr-east1, kr-south1, kr-south2, kr-south3)"]


def register_tools(mcp: FastMCP, settings: SCPSettings) -> None:
    """Register all Network Logging GET tools onto the MCP server."""

    @mcp.tool()
    async def list_network_logging_configurations(
        resource_type: Annotated[str, "리소스 타입 (FIREWALL, SECURITY_GROUP, NAT)"],
        resource_id: Annotated[str | None, "리소스 ID"] = None,
        resource_name: Annotated[str | None, "리소스 이름"] = None,
        with_count: Annotated[str | None, "with count (e.g. true)"] = None,
        limit: Annotated[int | None, "한도 (e.g. 20)"] = None,
        marker: Annotated[str | None, "마커 (pagination cursor)"] = None,
        sort: Annotated[str | None, "정렬 (e.g. created_at:desc)"] = None,
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Network Logging Configuration 목록 조회한다.

        API: GET /v1/network-logging/configurations
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                "/v1/network-logging/configurations",
                params={
                    "resource_type": resource_type,
                    "resource_id": resource_id,
                    "resource_name": resource_name,
                    "with_count": with_count,
                    "limit": limit,
                    "marker": marker,
                    "sort": sort,
                },
                api_version=_API_VERSION,
            )

    @mcp.tool()
    async def list_network_logging_storages(
        resource_type: Annotated[str, "리소스 타입 (FIREWALL, SECURITY_GROUP, NAT)"],
        with_count: Annotated[str | None, "with count (e.g. true)"] = None,
        limit: Annotated[int | None, "한도 (e.g. 20)"] = None,
        marker: Annotated[str | None, "마커 (pagination cursor)"] = None,
        sort: Annotated[str | None, "정렬 (e.g. created_at:desc)"] = None,
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """Network Logging Storage 목록 조회한다.

        API: GET /v1/network-logging/storages
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                "/v1/network-logging/storages",
                params={
                    "resource_type": resource_type,
                    "with_count": with_count,
                    "limit": limit,
                    "marker": marker,
                    "sort": sort,
                },
                api_version=_API_VERSION,
            )
