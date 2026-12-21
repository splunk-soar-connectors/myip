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

from pydantic import ValidationError
from soar_sdk.abstract import SOARClient
from soar_sdk.action_results import ActionResult
from soar_sdk.exceptions import ActionFailure
from soar_sdk.params import Param, Params

from ..client import Asset, lookup
from ..outputs import DomainLookupSummary, LookupSummary, WhoisDomainOutput, WhoisIPOutput


_URL_SCHEME = re.compile(r"^[a-z][0-9a-z+.-]*://", re.IGNORECASE)


class WhoisDomainParams(Params):
    domain: str = Param(description="Domain to query", primary=True, cef_types=["domain", "url"])


class WhoisIPParams(Params):
    ip: str = Param(description="IP to query", primary=True, cef_types=["ip", "ipv6"])


def _lookup_failure(params: Params, message: str, output: WhoisDomainOutput | WhoisIPOutput | None = None) -> ActionResult:
    # SDK exceptions omit the original parameters and summary from failed lookups.
    result = ActionResult(status=False, message=message, param=params.model_dump())
    result.set_summary(LookupSummary(found=False).model_dump())
    if output is not None:
        result.add_data(output.model_dump(by_alias=True))
    return result


def _complete_lookup[Summary: LookupSummary](
    params: Params,
    output: WhoisDomainOutput | WhoisIPOutput,
    soar: SOARClient[Summary],
    summary_type: type[Summary],
) -> WhoisDomainOutput | WhoisIPOutput | ActionResult:
    status = (output.status or "").strip().lower()
    error = (output.error_desc or "").strip()
    if status == "error" and error.lower() != "invalid ip/website":
        message = f"Myip.ms reported {error}" if error else "Myip.ms reported a WHOIS error."
        return _lookup_failure(params, message, output)

    found = status == "ok"
    soar.set_summary(summary_type(found=found))
    soar.set_message(f"Found: {found}")
    return output


def whois_domain(params: WhoisDomainParams, asset: Asset, soar: SOARClient[DomainLookupSummary]):
    try:
        domain = (urlsplit(params.domain).hostname or "") if _URL_SCHEME.match(params.domain) else params.domain
    except ValueError:
        return _lookup_failure(params, "Please provide a valid domain or URL.")

    try:
        output = WhoisDomainOutput.model_validate(lookup(asset, domain))
    except ActionFailure as exc:
        return _lookup_failure(params, str(exc))
    except ValidationError:
        return _lookup_failure(params, "Myip.ms returned an unexpected domain lookup response.")

    return _complete_lookup(params, output, soar, DomainLookupSummary)


def whois_ip(params: WhoisIPParams, asset: Asset, soar: SOARClient[LookupSummary]):
    try:
        ip_address(params.ip)
    except ValueError:
        return _lookup_failure(params, "Please provide a valid IPV4 or IPV6 address")

    try:
        output = WhoisIPOutput.model_validate(lookup(asset, params.ip))
    except ActionFailure as exc:
        return _lookup_failure(params, str(exc))
    except ValidationError:
        return _lookup_failure(params, "Myip.ms returned an unexpected IP lookup response.")

    return _complete_lookup(params, output, soar, LookupSummary)
