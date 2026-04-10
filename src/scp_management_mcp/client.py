"""SCP HTTP client with HMAC-SHA256 authentication.

Authentication reference: https://docs.e.samsungsdscloud.com/apireference/api-common/

Required headers per request:
  Scp-Accesskey      : Access Key ID
  Scp-Signature      : Base64( HmacSHA256( method + encodedURL + timestamp + accessKey + clientType, secretKey ) )
  Scp-Timestamp      : Unix epoch milliseconds (UTC)
  Scp-ClientType     : Client type string (fixed: "OpenApi")
  Scp-Session-Token  : (Optional) Session token for temporary credentials
  Accept-Language    : Language code — ko-KR or en-US (default: ko-KR)
  Scp-Api-Version    : API microversion (e.g. "sample 1.0"). Omit to use current latest version.

Signature is valid for 15 minutes.

Base URL per service:
  https://{service_host}.{region}.{environment}.samsungsdscloud.com

  environment is configured via SCP_ENVIRONMENT env var (e.g. "e", "s", "g").
  region is passed as a parameter to each tool (default: kr-west1).
"""

import base64
import hashlib
import hmac
import time
from typing import Any
from urllib.parse import quote, urljoin, urlencode

import httpx
from pydantic_settings import BaseSettings

_CLIENT_TYPE = "OpenApi"


class SCPSettings(BaseSettings):
    """SCP API connection settings — loaded from .env file then environment variables."""

    environment: str = "e"          # SCP environment: e (Enterprise), s (Standard), g (Global)
    access_key: str = ""
    access_secret_key: str = ""
    session_token: str = ""         # Optional: temporary credential session token
    language: str = "ko-KR"        # Accept-Language: ko-KR or en-US

    model_config = {
        "env_prefix": "SCP_",
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


def _compute_signature(
    method: str,
    url: str,
    timestamp: str,
    access_key: str,
    access_secret_key: str,
) -> str:
    """Compute HMAC-SHA256 signature for an SCP API request.

    message   = method + encodeURI(url) + timestamp + accessKey + clientType
    signature = Base64( HmacSHA256( message, accessSecretKey ) )
    """
    encoded_url = quote(url, safe=":/?=&%")
    message = method + encoded_url + timestamp + access_key + _CLIENT_TYPE
    digest = hmac.new(
        access_secret_key.encode("utf-8"),
        message.encode("utf-8"),
        hashlib.sha256,
    ).digest()
    return base64.b64encode(digest).decode("utf-8")


class SCPClient:
    """Async HTTP client for the SCP OpenAPI with per-request HMAC-SHA256 signing.

    Each SCP service has its own base URL:
      https://{service_host}.{region}.{environment}.samsungsdscloud.com

    Args:
        settings: SCP connection settings (environment, credentials).
        service_host: Service subdomain (e.g. "loggingaudit", "network-logging").
        region: SCP region (e.g. "kr-west1"). Default: "kr-west1".
    """

    def __init__(self, settings: SCPSettings, service_host: str, region: str = "kr-west1") -> None:
        self.settings = settings
        self._base_url = (
            f"https://{service_host}"
            f".{region}"
            f".{settings.environment}"
            f".samsungsdscloud.com"
        )
        self._client: httpx.AsyncClient | None = None

    async def __aenter__(self) -> "SCPClient":
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            timeout=30.0,
        )
        return self

    async def __aexit__(self, *_: Any) -> None:
        if self._client:
            await self._client.aclose()

    def _auth_headers(self, method: str, path: str, params: dict[str, Any] | None = None) -> dict[str, str]:
        """Build per-request authentication headers."""
        timestamp = str(int(time.time() * 1000))

        # Build the full URL used for signing (base_url + path + query string)
        full_path = path
        if params:
            full_path = f"{path}?{urlencode(params)}"
        full_url = urljoin(self._base_url.rstrip("/"), full_path)

        signature = _compute_signature(
            method=method.upper(),
            url=full_url,
            timestamp=timestamp,
            access_key=self.settings.access_key,
            access_secret_key=self.settings.access_secret_key,
        )

        headers: dict[str, str] = {
            "Content-Type": "application/json",
            "Scp-Accesskey": self.settings.access_key,
            "Scp-Signature": signature,
            "Scp-Timestamp": timestamp,
            "Scp-ClientType": _CLIENT_TYPE,
            "Accept-Language": self.settings.language,
        }

        if self.settings.session_token:
            headers["Scp-Session-Token"] = self.settings.session_token

        return headers

    async def get(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        api_version: str | None = None,
        extra_headers: dict[str, str] | None = None,
    ) -> Any:
        """Execute an authenticated GET request, filtering out None parameter values.

        Args:
            path: API path (e.g. "/v1/logs")
            params: Query parameters; None values are automatically excluded.
            api_version: Optional Scp-Api-Version header value (e.g. "loggingaudit 1.1").
                         Omit to use the latest version supported by the service.
            extra_headers: Additional headers to merge (e.g. {"X-ResourceType": "VM"}).
        """
        if self._client is None:
            raise RuntimeError("SCPClient must be used as an async context manager")
        filtered_params = {k: v for k, v in (params or {}).items() if v is not None}
        headers = self._auth_headers("GET", path, filtered_params)
        if api_version:
            headers["Scp-Api-Version"] = api_version
        if extra_headers:
            headers.update(extra_headers)
        response = await self._client.get(path, params=filtered_params, headers=headers)
        response.raise_for_status()
        return response.json()
