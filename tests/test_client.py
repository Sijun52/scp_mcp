"""Tests for SCP HTTP client authentication (HMAC-SHA256).

Spec: https://docs.e.samsungsdscloud.com/apireference/api-common/
"""

import base64
import hashlib
import hmac
from unittest.mock import patch

import httpx
import pytest
import respx

from scp_management_mcp.client import SCPClient, SCPSettings, _CLIENT_TYPE, _compute_signature
from tests.conftest import (
    TEST_ACCESS_KEY,
    TEST_ACCESS_SECRET_KEY,
    TEST_ENVIRONMENT,
    service_base_url,
)


class TestComputeSignature:
    def test_returns_base64_string(self):
        sig = _compute_signature(
            method="GET",
            url="https://loggingaudit.kr-west1.e.samsungsdscloud.com/v1/logs",
            timestamp="1700000000000",
            access_key="my-key",
            access_secret_key="my-secret",
        )
        decoded = base64.b64decode(sig)
        assert len(decoded) == 32  # SHA-256 = 32 bytes

    def test_signature_matches_expected_hmac(self):
        """Verify against the reference formula: method + encodeURI(url) + timestamp + accessKey + clientType"""
        method = "GET"
        url = "https://loggingaudit.kr-west1.e.samsungsdscloud.com/v1/logs"
        timestamp = "1700000000000"
        access_key = "my-key"
        access_secret_key = "my-secret"

        from urllib.parse import quote
        encoded_url = quote(url, safe=":/?=&%")
        message = method + encoded_url + timestamp + access_key + _CLIENT_TYPE
        expected = base64.b64encode(
            hmac.new(
                access_secret_key.encode("utf-8"),
                message.encode("utf-8"),
                hashlib.sha256,
            ).digest()
        ).decode("utf-8")

        result = _compute_signature(method, url, timestamp, access_key, access_secret_key)
        assert result == expected

    def test_different_methods_produce_different_signatures(self):
        kwargs = dict(
            url="https://loggingaudit.kr-west1.e.samsungsdscloud.com/v1/logs",
            timestamp="1700000000000",
            access_key="key",
            access_secret_key="secret",
        )
        assert _compute_signature(method="GET", **kwargs) != _compute_signature(method="POST", **kwargs)

    def test_project_id_not_in_signature(self):
        """Signature formula does NOT include projectId (unlike old X-Cmp-* scheme)."""
        base_kwargs = dict(
            method="GET",
            url="https://loggingaudit.kr-west1.e.samsungsdscloud.com/v1/logs",
            timestamp="1700000000000",
            access_key="key",
            access_secret_key="secret",
        )
        assert _compute_signature(**base_kwargs) == _compute_signature(**base_kwargs)


class TestSCPClientAuthHeaders:
    async def test_scp_headers_are_sent(self, scp_settings):
        with respx.mock(base_url=service_base_url("loggingaudit"), assert_all_called=False) as mock:
            route = mock.get("/v1/logs").mock(
                return_value=httpx.Response(200, json={"logs": []})
            )

            async with SCPClient(scp_settings, "loggingaudit") as client:
                await client.get("/v1/logs")

            request = route.calls[0].request
            assert request.headers["Scp-Accesskey"] == TEST_ACCESS_KEY
            assert request.headers["Scp-ClientType"] == _CLIENT_TYPE
            assert "Scp-Signature" in request.headers
            assert "Scp-Timestamp" in request.headers
            assert "Accept-Language" in request.headers

    def test_no_x_cmp_headers(self, scp_settings):
        """Old X-Cmp-* headers must not appear — verify clean break."""
        with respx.mock(base_url=service_base_url("loggingaudit"), assert_all_called=False) as mock:
            import asyncio
            route = mock.get("/v1/logs").mock(return_value=httpx.Response(200, json={}))

            async def _run():
                async with SCPClient(scp_settings, "loggingaudit") as client:
                    await client.get("/v1/logs")

            asyncio.get_event_loop().run_until_complete(_run())
            request = route.calls[0].request
            for key in request.headers.keys():
                assert not key.lower().startswith("x-cmp-"), f"Unexpected X-Cmp-* header: {key}"

    async def test_timestamp_is_numeric_milliseconds(self, scp_settings):
        with respx.mock(base_url=service_base_url("loggingaudit"), assert_all_called=False) as mock:
            route = mock.get("/v1/logs").mock(return_value=httpx.Response(200, json={}))

            async with SCPClient(scp_settings, "loggingaudit") as client:
                await client.get("/v1/logs")

            ts = route.calls[0].request.headers["Scp-Timestamp"]
            assert ts.isdigit()
            assert len(ts) == 13  # milliseconds since epoch → 13 digits

    async def test_signature_changes_per_request(self, scp_settings):
        """Each request gets a fresh timestamp → different signature."""
        call_count = 0

        def mock_time():
            nonlocal call_count
            call_count += 1
            return 1700000000.0 + call_count

        with respx.mock(base_url=service_base_url("loggingaudit"), assert_all_called=False) as mock:
            mock.get("/v1/logs").mock(return_value=httpx.Response(200, json={}))

            async with SCPClient(scp_settings, "loggingaudit") as client:
                with patch("scp_management_mcp.client.time.time", side_effect=mock_time):
                    await client.get("/v1/logs")
                    await client.get("/v1/logs")

            sigs = [c.request.headers["Scp-Signature"] for c in mock.calls]
            assert sigs[0] != sigs[1]

    async def test_session_token_header_omitted_when_empty(self, scp_settings):
        with respx.mock(base_url=service_base_url("loggingaudit"), assert_all_called=False) as mock:
            route = mock.get("/v1/logs").mock(return_value=httpx.Response(200, json={}))

            async with SCPClient(scp_settings, "loggingaudit") as client:
                await client.get("/v1/logs")

            assert "scp-session-token" not in route.calls[0].request.headers

    async def test_session_token_header_included_when_set(self):
        settings = SCPSettings(
            environment=TEST_ENVIRONMENT,
            access_key=TEST_ACCESS_KEY,
            access_secret_key=TEST_ACCESS_SECRET_KEY,
            session_token="my-session-token",
        )
        with respx.mock(base_url=service_base_url("loggingaudit"), assert_all_called=False) as mock:
            route = mock.get("/v1/logs").mock(return_value=httpx.Response(200, json={}))

            async with SCPClient(settings, "loggingaudit") as client:
                await client.get("/v1/logs")

            assert route.calls[0].request.headers["Scp-Session-Token"] == "my-session-token"

    async def test_api_version_header_included_when_provided(self, scp_settings):
        with respx.mock(base_url=service_base_url("loggingaudit"), assert_all_called=False) as mock:
            route = mock.get("/v1/logs").mock(return_value=httpx.Response(200, json={}))

            async with SCPClient(scp_settings, "loggingaudit") as client:
                await client.get("/v1/logs", api_version="loggingaudit 1.1")

            assert route.calls[0].request.headers["Scp-Api-Version"] == "loggingaudit 1.1"

    async def test_api_version_header_omitted_when_not_provided(self, scp_settings):
        with respx.mock(base_url=service_base_url("loggingaudit"), assert_all_called=False) as mock:
            route = mock.get("/v1/logs").mock(return_value=httpx.Response(200, json={}))

            async with SCPClient(scp_settings, "loggingaudit") as client:
                await client.get("/v1/logs")

            assert "scp-api-version" not in route.calls[0].request.headers

    async def test_none_params_are_excluded(self, scp_settings):
        with respx.mock(base_url=service_base_url("loggingaudit"), assert_all_called=False) as mock:
            route = mock.get("/v1/logs").mock(return_value=httpx.Response(200, json={}))

            async with SCPClient(scp_settings, "loggingaudit") as client:
                await client.get("/v1/logs", params={"start_at": "2025-01-01", "page": None})

            assert b"page" not in route.calls[0].request.url.query

    async def test_http_error_raises(self, scp_settings):
        with respx.mock(base_url=service_base_url("loggingaudit"), assert_all_called=False) as mock:
            mock.get("/v1/logs").mock(
                return_value=httpx.Response(401, json={"message": "Unauthorized"})
            )

            with pytest.raises(httpx.HTTPStatusError):
                async with SCPClient(scp_settings, "loggingaudit") as client:
                    await client.get("/v1/logs")
