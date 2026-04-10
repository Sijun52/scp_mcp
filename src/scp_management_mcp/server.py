"""SCP Management MCP Server entry point.

Registers tools for the following SCP Management APIs:
- Logging Audit (로깅 오딧)
- Network Logging (네트워크 로깅)
- Service Watch (서비스 와치)
- Cloud Monitoring (클라우드 모니터링)
"""

import sys
from loguru import logger
from fastmcp import FastMCP

from scp_management_mcp.client import SCPSettings
from scp_management_mcp.tools import loggingaudit, network_logging, servicewatch, cloudmonitoring

# Configure logging to stderr only (stdout is reserved for MCP stdio transport)
logger.remove()
logger.add(sys.stderr, level="WARNING")

mcp = FastMCP(
    name="scp-management-mcp-server",
    instructions=(
        "Provides read-only access to Samsung Cloud Platform (SCP) Management APIs. "
        "Available services: Logging Audit, Network Logging, Service Watch, Cloud Monitoring. "
        "Set SCP_ACCESS_KEY_ID, SCP_SECRET_ACCESS_KEY, SCP_PROJECT_ID, and SCP_BASE_URL "
        "environment variables before use."
    ),
)

_settings = SCPSettings()

loggingaudit.register_tools(mcp, _settings)
network_logging.register_tools(mcp, _settings)
servicewatch.register_tools(mcp, _settings)
cloudmonitoring.register_tools(mcp, _settings)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
