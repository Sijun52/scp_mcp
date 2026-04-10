"""Logging Audit (로깅 오딧) MCP tools.

API Reference: https://docs.e.samsungsdscloud.com/apireference/management/loggingaudit/
API Version: 1.1 (CURRENT)
Scp-Api-Version header value: "loggingaudit 1.1"
"""

from typing import Annotated, Any
from fastmcp import FastMCP

from scp_management_mcp.client import SCPClient, SCPSettings

_API_VERSION = "loggingaudit 1.1"
_SERVICE_HOST = "loggingaudit"

_REGION_PARAM = Annotated[str, "SCP 리전 (kr-west1, kr-east1, kr-south1, kr-south2, kr-south3)"]


def register_tools(mcp: FastMCP, settings: SCPSettings) -> None:
    """Register all Logging Audit GET tools onto the MCP server."""

    @mcp.tool()
    async def list_logs(
        start_at: Annotated[str, "쿼리 시작 시간 (ISO 8601, e.g. 2025-11-28T08:00:00Z)"],
        end_at: Annotated[str, "쿼리 종료 시간 (ISO 8601, e.g. 2026-02-26T08:00:00Z)"],
        size: Annotated[int | None, "크기 (기본값: 20)"] = None,
        page: Annotated[int | None, "페이지 (기본값: 0)"] = None,
        sort: Annotated[str | None, "정렬 (e.g. created_at:desc)"] = None,
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """로그 목록을 조회한다.

        API: GET /v1/logs
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                "/v1/logs",
                params={"start_at": start_at, "end_at": end_at, "size": size, "page": page, "sort": sort},
                api_version=_API_VERSION,
            )

    @mcp.tool()
    async def show_log(
        logging_id: Annotated[str, "로그 아이디"],
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """로그 상세를 조회한다.

        API: GET /v1/logs/{logging_id}
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                f"/v1/logs/{logging_id}",
                api_version=_API_VERSION,
            )

    @mcp.tool()
    async def list_trails(
        size: Annotated[int | None, "크기 (기본값: 20)"] = None,
        page: Annotated[int | None, "페이지 (기본값: 0)"] = None,
        sort: Annotated[str | None, "정렬 (e.g. created_at:desc)"] = None,
        trail_name: Annotated[str | None, "트레일명"] = None,
        bucket_name: Annotated[str | None, "버킷명"] = None,
        state: Annotated[str | None, "트레일 상태"] = None,
        resource_type: Annotated[str | None, "자원유형"] = None,
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """트레일 목록을 조회한다.

        API: GET /v1/trails
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                "/v1/trails",
                params={
                    "size": size,
                    "page": page,
                    "sort": sort,
                    "trail_name": trail_name,
                    "bucket_name": bucket_name,
                    "state": state,
                    "resource_type": resource_type,
                },
                api_version=_API_VERSION,
            )

    @mcp.tool()
    async def show_trail(
        trail_id: Annotated[str, "트레일 아이디"],
        region: _REGION_PARAM = "kr-west1",
    ) -> Any:
        """트레일 상세를 조회한다.

        API: GET /v1/trails/{trail_id}
        """
        async with SCPClient(settings, _SERVICE_HOST, region) as client:
            return await client.get(
                f"/v1/trails/{trail_id}",
                api_version=_API_VERSION,
            )
