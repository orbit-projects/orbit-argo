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
"""Validated Argo CD client configuration."""

from dataclasses import dataclass, field
from urllib.parse import urlsplit


@dataclass(frozen=True, slots=True)
class ArgoCDConfig:
    """Connection settings for one Argo CD API server.

    Use an API token created for a least-privilege service account. ``base_url`` may include a
    reverse-proxy prefix, but must not contain credentials, query parameters, or a fragment.
    """

    base_url: str
    token: str = field(repr=False)
    timeout: float = 10.0
    verify_tls: bool = True
    max_response_bytes: int = 2_097_152

    def __post_init__(self) -> None:
        parsed = urlsplit(self.base_url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError("base_url must be an absolute HTTP(S) URL")
        if parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError("base_url must not contain credentials, query, or fragment")
        if not self.token or any(char in self.token for char in "\r\n"):
            raise ValueError("token must be non-empty and must not contain line breaks")
        if not 0.05 <= self.timeout <= 120:
            raise ValueError("timeout must be between 0.05 and 120 seconds")
        if not 1_024 <= self.max_response_bytes <= 16_777_216:
            raise ValueError("max_response_bytes must be between 1 KiB and 16 MiB")

    @property
    def api_root(self) -> str:
        """Return the base URL with Argo CD's API prefix appended."""
        return f"{self.base_url.rstrip('/')}/api/v1"
