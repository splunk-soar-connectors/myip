# Copyright (c) 2018-2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software distributed under
# the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND,
# either express or implied. See the License for the specific language governing permissions
# and limitations under the License.


from datetime import UTC, datetime
from hashlib import md5
from logging import WARNING, getLogger
from typing import Any
from urllib.parse import quote, quote_plus

import httpx2
from soar_sdk.asset import AssetField, BaseAsset
from soar_sdk.exceptions import ActionFailure


# Myip.ms requires the API key in the request path.
getLogger("httpx2").setLevel(WARNING)


class Asset(BaseAsset):
    base_url: str = AssetField(description="API Base URL", required=True, default="https://api.myip.ms")
    api_id: str = AssetField(description="API ID")
    api_key: str = AssetField(description="API Key", sensitive=True)


def _redact(value: Any, secrets: tuple[str, ...]) -> Any:
    if isinstance(value, str):
        for secret in secrets:
            value = value.replace(secret, "<redacted>")
    elif isinstance(value, dict):
        return {_redact(key, secrets): _redact(item, secrets) for key, item in value.items()}
    elif isinstance(value, list):
        return [_redact(item, secrets) for item in value]
    return value


def lookup(asset: Asset, query: str) -> dict[str, Any]:
    if not query or query in {".", ".."}:
        raise ActionFailure("Please provide an IP address or domain to query.")
    if not asset.api_id or not asset.api_key:
        raise ActionFailure("The Myip.ms API ID and API key are required.")

    timestamp = f"timestamp/{datetime.now(UTC):%Y-%m-%d_%H:%M:%S}"
    endpoint = f"{asset.base_url.rstrip('/')}/{quote(query, safe=':')}/api_id/{asset.api_id}/api_key/{asset.api_key}"
    # The vendor authentication protocol requires MD5 for this request signature.
    signature = md5(f"{endpoint}/{timestamp}".encode()).hexdigest()
    url = f"{endpoint}/signature/{signature}/{timestamp}"
    try:
        response = httpx2.get(url, timeout=30)
    except (httpx2.RequestError, httpx2.InvalidURL):
        raise ActionFailure("Unable to connect to Myip.ms.") from None

    if not response.is_success:
        raise ActionFailure(f"Myip.ms returned HTTP {response.status_code}.")

    if response.status_code == 200 and not response.content and not response.headers.get("Content-Type"):
        return {}

    try:
        data = response.json()
    except ValueError:
        raise ActionFailure("Myip.ms returned an invalid JSON response.") from None

    if not isinstance(data, dict):
        raise ActionFailure("Myip.ms returned a JSON response that was not an object.")

    encoded_key = quote(asset.api_key, safe="")
    secrets = tuple(dict.fromkeys((encoded_key, quote_plus(asset.api_key, safe=""), asset.api_key)))
    return _redact(data, secrets)
