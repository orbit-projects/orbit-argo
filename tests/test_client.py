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
from __future__ import annotations

import json

import httpx
import pytest

from orbit_argo import (
    ArgoCDAuthenticationError,
    ArgoCDClient,
    ArgoCDConfig,
    ArgoCDError,
    ArgoCDNotFoundError,
)


def _client(
    handler: httpx.MockTransport,
    *,
    max_response_bytes: int = 2_097_152,
) -> tuple[ArgoCDClient, httpx.AsyncClient]:
    transport = httpx.AsyncClient(transport=handler)
    config = ArgoCDConfig(
        base_url="https://argo.example.test",
        token="test-token",
        max_response_bytes=max_response_bytes,
    )
    return ArgoCDClient(config, client=transport), transport


def test_config_validates_url_and_hides_token() -> None:
    config = ArgoCDConfig(base_url="https://argo.example.test", token="secret-token")

    assert "secret-token" not in repr(config)
    with pytest.raises(ValueError, match="absolute HTTP"):
        ArgoCDConfig(base_url="argo.example.test", token="secret-token")


@pytest.mark.asyncio
async def test_list_applications_sends_project_and_bearer_token() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        assert request.url.path == "/api/v1/applications"
        assert request.url.params["project"] == "storefront"
        assert request.headers["Authorization"] == "Bearer test-token"
        return httpx.Response(200, json={"items": [{"metadata": {"name": "shop"}}]})

    argo, transport = _client(httpx.MockTransport(handler))
    assert await argo.list_applications(project="storefront") == [{"metadata": {"name": "shop"}}]
    await argo.aclose()
    assert not transport.is_closed
    await transport.aclose()


@pytest.mark.asyncio
async def test_get_application_encodes_name_and_maps_not_found() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/v1/applications/does-not-exist"
        return httpx.Response(404, text="provider details are omitted")

    argo, transport = _client(httpx.MockTransport(handler))
    with pytest.raises(ArgoCDNotFoundError, match="not found or is not visible"):
        await argo.get_application("does-not-exist")
    await transport.aclose()


@pytest.mark.asyncio
async def test_sync_application_is_explicit_and_does_not_enable_pruning() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert request.url.path == "/api/v1/applications/shop/sync"
        assert json.loads(request.content) == {"prune": False, "dryRun": True}
        return httpx.Response(200, json={"phase": "Running"})

    argo, transport = _client(httpx.MockTransport(handler))
    assert await argo.sync_application("shop", dry_run=True) == {"phase": "Running"}
    await transport.aclose()


@pytest.mark.asyncio
async def test_authentication_error_does_not_expose_provider_body() -> None:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(403, text="private server response")

    argo, transport = _client(httpx.MockTransport(handler))
    with pytest.raises(ArgoCDAuthenticationError) as exc_info:
        await argo.list_applications()
    assert "private server response" not in str(exc_info.value)
    await transport.aclose()


@pytest.mark.asyncio
async def test_oversized_response_is_rejected_while_streaming() -> None:
    def handler(_: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=b"x" * 1_025)

    argo, transport = _client(httpx.MockTransport(handler), max_response_bytes=1_024)
    with pytest.raises(ArgoCDError, match="size limit"):
        await argo.list_applications()
    await transport.aclose()


@pytest.mark.asyncio
async def test_invalid_application_name_is_rejected_before_request() -> None:
    argo, transport = _client(httpx.MockTransport(lambda _: httpx.Response(200, json={})))
    with pytest.raises(ValueError, match="Application name"):
        await argo.get_application("")
    await transport.aclose()
