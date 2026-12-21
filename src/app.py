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
from soar_sdk.app import App
from soar_sdk.exceptions import ActionFailure
from soar_sdk.params import Param, Params

from .client import Asset, lookup
from .outputs import DomainLookupSummary, LookupSummary, WhoisDomainOutput, WhoisIPOutput


app = App(
    name="Myip",
    app_type="information",
    logo="logo_myipms.svg",
    logo_dark="logo_myipms_dark.svg",
    product_vendor="Myip.ms",
    product_name="Myip.ms",
    publisher="Splunk",
    appid="d4e6221a-ed51-4c5d-9e5d-eccfed3bcdd4",
    asset_cls=Asset,
)

_URL_SCHEME = re.compile(r"^[a-z][0-9a-z+.-]*://", re.IGNORECASE)


class WhoisDomainParams(Params):
    domain: str = Param(description="Domain to query", primary=True, cef_types=["domain", "url"])


class WhoisIPParams(Params):
    ip: str = Param(description="IP to query", primary=True, cef_types=["ip", "ipv6"])


def _set_found[Summary: LookupSummary](soar: SOARClient[Summary], summary: Summary) -> None:
    soar.set_summary(summary)
    soar.set_message(f"Found: {summary.found}")


def _lookup_failure(params: Params, message: str) -> ActionResult:
    # SDK exceptions omit the original parameters and summary from failed lookups.
    result = ActionResult(status=False, message=message, param=params.model_dump())
    result.set_summary(LookupSummary(found=False).model_dump())
    return result


@app.test_connectivity()
def test_connectivity(asset: Asset) -> None:
    """Validate the asset configuration for connectivity"""
    status = lookup(asset, "myip.ms").get("status")
    if not isinstance(status, str) or status.strip().lower() != "ok":
        raise ActionFailure("Myip.ms did not return a successful WHOIS response.")


@app.action(
    name="whois domain",
    identifier="whois_domain",
    description="Execute whois lookup on the given domain",
    action_type="investigate",
    read_only=True,
    render_as="json",
    output_class=WhoisDomainOutput,
    summary_type=DomainLookupSummary,
)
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

    found = bool(output.status and output.status.strip().lower() == "ok")
    _set_found(soar, DomainLookupSummary(found=found))
    return output


@app.action(
    name="whois ip",
    identifier="whois_ip",
    description="Execute whois lookup on the given IP address",
    action_type="investigate",
    read_only=True,
    render_as="json",
    output_class=WhoisIPOutput,
    summary_type=LookupSummary,
)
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

    _set_found(soar, LookupSummary(found=True))
    return output


if __name__ == "__main__":
    app.cli()
