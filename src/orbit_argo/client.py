# Copyright 2026 Orbit Contributors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Bounded async client for Argo CD Application reads and explicit sync requests."""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any
from urllib.parse import quote

import httpx

from orbit_argo.config import ArgoCDConfig
from orbit_argo.errors import ArgoCDAuthenticationError, ArgoCDError, ArgoCDNotFoundError


class ArgoCDClient:
    """Own an HTTP connection pool for a single Argo CD API server.

    The client does not log in, retry requests, or mutate Applications except when
    :meth:`sync_application` is called explicitly. Supply an API token from a secret manager.
    """

    def __init__(self, config: ArgoCDConfig, *, client: httpx.AsyncClient | None = None) -> None:
        self._config = config
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(
            timeout=config.timeout,
            verify=config.verify_tls,
            follow_redirects=False,
        )
        self._closed = False

    async def list_applications(self, *, project: str | None = None) -> list[dict[str, Any]]:
        """List visible Applications, optionally scoped to one Argo CD project."""
        params = {"project": project} if project is not None else None
        result = await self._request("GET", "/applications", params=params)
        items = result.get("items") if isinstance(result, dict) else None
        if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
            raise ArgoCDError("Argo CD returned an invalid Application list")
        return items

    async def get_application(self, name: str, *, project: str | None = None) -> dict[str, Any]:
        """Fetch one Application by name, optionally asserting its project."""
        self._validate_name(name)
        params = {"project": project} if project is not None else None
        result = await self._request("GET", f"/applications/{quote(name, safe='')}", params=params)
        if not isinstance(result, dict):
            raise ArgoCDError("Argo CD returned an invalid Application document")
        return result

    async def sync_application(
        self,
        name: str,
        *,
        project: str | None = None,
        prune: bool = False,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        """Request an Argo CD sync operation for one Application.

        Sync is a deployment-affecting operation. It is never invoked by read methods; callers
        must configure an Argo CD identity with suitable RBAC and choose whether pruning is allowed.
        """
        self._validate_name(name)
        body: dict[str, Any] = {"prune": prune, "dryRun": dry_run}
        if project is not None:
            body["project"] = project
        result = await self._request(
            "POST", f"/applications/{quote(name, safe='')}/sync", json_body=body
        )
        if not isinstance(result, dict):
            raise ArgoCDError("Argo CD returned an invalid sync operation document")
        return result

    async def aclose(self) -> None:
        """Close the owned HTTP client; an injected client remains caller-owned."""
        if self._closed:
            return
        self._closed = True
        if self._owns_client:
            await self._client.aclose()

    async def __aenter__(self) -> ArgoCDClient:
        if self._closed:
            raise ArgoCDError("client is closed")
        return self

    async def __aexit__(self, *_: object) -> None:
        await self.aclose()

    async def _request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, str] | None = None,
        json_body: Mapping[str, object] | None = None,
    ) -> Any:
        if self._closed:
            raise ArgoCDError("client is closed")
        try:
            async with self._client.stream(
                method,
                f"{self._config.api_root}/{path.lstrip('/')}",
                params=params,
                json=json_body,
                timeout=self._config.timeout,
                headers={
                    "Authorization": f"Bearer {self._config.token}",
                    "Accept": "application/json",
                },
            ) as response:
                if response.status_code in {401, 403}:
                    raise ArgoCDAuthenticationError(
                        f"Argo CD rejected the request (HTTP {response.status_code})"
                    )
                if response.status_code == 404:
                    raise ArgoCDNotFoundError("Argo CD Application was not found or is not visible")
                if response.is_error:
                    raise ArgoCDError(f"Argo CD request failed (HTTP {response.status_code})")
                raw = bytearray()
                async for chunk in response.aiter_bytes():
                    if len(raw) + len(chunk) > self._config.max_response_bytes:
                        raise ArgoCDError("Argo CD response exceeded the configured size limit")
                    raw.extend(chunk)
                try:
                    return json.loads(raw)
                except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                    raise ArgoCDError("Argo CD returned invalid JSON") from exc
        except httpx.TimeoutException as exc:
            raise ArgoCDError("Argo CD request timed out") from exc
        except httpx.TransportError as exc:
            raise ArgoCDError("Argo CD transport failed") from exc

    @staticmethod
    def _validate_name(name: str) -> None:
        if not name or len(name) > 253 or "\x00" in name:
            raise ValueError("Application name must contain 1 to 253 characters")
