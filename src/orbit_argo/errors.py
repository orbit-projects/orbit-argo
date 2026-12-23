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
"""Safe errors raised by the Argo CD client."""


class ArgoCDError(Exception):
    """Base error for request, response, and lifecycle failures."""


class ArgoCDAuthenticationError(ArgoCDError):
    """The server rejected the configured identity."""


class ArgoCDNotFoundError(ArgoCDError):
    """The requested Application does not exist or is not visible."""
