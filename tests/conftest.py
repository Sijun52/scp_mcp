"""Shared pytest fixtures for SCP Management MCP Server tests."""

import pytest

from scp_management_mcp.client import SCPSettings

TEST_ENVIRONMENT = "test"
TEST_REGION = "kr-west1"  # default region used in tests
TEST_ACCESS_KEY = "test-access-key"
TEST_ACCESS_SECRET_KEY = "test-access-secret-key"


def service_base_url(service_host: str, region: str = TEST_REGION) -> str:
    """Return the base URL for a given service host in the test environment."""
    return f"https://{service_host}.{region}.{TEST_ENVIRONMENT}.samsungsdscloud.com"


@pytest.fixture
def scp_settings() -> SCPSettings:
    """Return SCPSettings pointing to the test environment."""
    return SCPSettings(
        environment=TEST_ENVIRONMENT,
        access_key=TEST_ACCESS_KEY,
        access_secret_key=TEST_ACCESS_SECRET_KEY,
    )
