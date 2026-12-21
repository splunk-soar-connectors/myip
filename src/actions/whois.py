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


import re
from ipaddress import ip_address
from urllib.parse import urlsplit

from soar_sdk.abstract import SOARClient
from soar_sdk.exceptions import ActionFailure
from soar_sdk.params import Param, Params

from ..client import Asset, lookup
from ..outputs import DomainLookupSummary, LookupSummary, WhoisDomainOutput, WhoisIPOutput


_URL_SCHEME = re.compile(r"^[a-z][0-9a-z+.-]*://", re.IGNORECASE)


class WhoisDomainParams(Params):
    domain: str = Param(description="Domain to query", primary=True, cef_types=["domain", "url"])


class WhoisIPParams(Params):
    ip: str = Param(description="IP to query", primary=True, cef_types=["ip", "ipv6"])


def _set_lookup_summary[Summary: LookupSummary](
    output: WhoisDomainOutput | WhoisIPOutput,
    soar: SOARClient[Summary],
    summary_type: type[Summary],
) -> None:
    data = output.model_dump()
    raw_status = data.get("status")
    raw_error = data.get("error_desc")
    status = raw_status.strip().lower() if isinstance(raw_status, str) else ""
    error = raw_error.strip() if isinstance(raw_error, str) else ""
    if status == "error" and error.lower() != "invalid ip/website":
        message = f"Myip.ms reported {error}" if error else "Myip.ms reported a WHOIS error."
        raise ActionFailure(message)

    found = status == "ok"
    soar.set_summary(summary_type(found=found))
    soar.set_message(f"Found: {found}")


def whois_domain(params: WhoisDomainParams, asset: Asset, soar: SOARClient[DomainLookupSummary]) -> WhoisDomainOutput:
    try:
        domain = (urlsplit(params.domain).hostname or "") if _URL_SCHEME.match(params.domain) else params.domain
    except ValueError:
        raise ActionFailure("Please provide a valid domain or URL.") from None

    response = lookup(asset, domain)
    try:
        output = WhoisDomainOutput.model_validate(response)
    except TypeError:
        raise ActionFailure("Myip.ms returned an unexpected domain lookup response.") from None

    _set_lookup_summary(output, soar, DomainLookupSummary)
    return output


def whois_ip(params: WhoisIPParams, asset: Asset, soar: SOARClient[LookupSummary]) -> WhoisIPOutput:
    try:
        ip_address(params.ip)
    except ValueError:
        raise ActionFailure("Please provide a valid IPV4 or IPV6 address") from None

    response = lookup(asset, params.ip)
    try:
        output = WhoisIPOutput.model_validate(response)
    except TypeError:
        raise ActionFailure("Myip.ms returned an unexpected IP lookup response.") from None

    _set_lookup_summary(output, soar, LookupSummary)
    return output
