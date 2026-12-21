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


import httpx2
import pytest

from src.actions.whois import WhoisDomainParams, WhoisIPParams
from src.app import app
from src.client import Asset


@pytest.fixture
def results(monkeypatch):
    results = []
    monkeypatch.setattr(app, "_asset", Asset(api_id="fixture-id", api_key="fixture-key"), raising=False)
    monkeypatch.setattr(app.actions_manager, "add_result", results.append)
    return results


@pytest.mark.parametrize(("status", "found"), [("ok", True), ("error", False)])
def test_domain_url_lookup(monkeypatch, results, status, found):
    def get(url, *, timeout):
        assert "//api.myip.ms/example.com/api_id/" in url
        assert timeout == 30
        return httpx2.Response(
            200,
            json={
                "status": status,
                "error_desc": "Invalid IP/Website" if status == "error" else None,
                "dns": [{"ip_address": "192.0.2.1", "countryID": "USA"}, None],
                "extra_vendor_field": True,
            },
        )

    monkeypatch.setattr(httpx2, "get", get)
    action = app.actions_manager.get_action("whois_domain")
    domain = "https://EXAMPLE.com:443/path"
    assert action(WhoisDomainParams(domain=domain)) is True
    (result,) = results
    assert result.get_param() == {"domain": domain}
    assert result.get_summary() == {"found": found}
    assert result.get_message() == f"Found: {found}"
    assert result.get_data()[0]["dns"][0]["countryID"] == "USA"
    assert result.get_data()[0]["dns"][1] is None
    assert result.get_data()[0]["extra_vendor_field"] is True


def test_ipv6_lookup_preserves_vendor_keys_and_numeric_counters(monkeypatch, results):
    ip = "2001:db8::1"

    def get(url, *, timeout):
        assert f"/{ip}/api_id/" in url
        return httpx2.Response(
            200,
            json={
                "status": "ok",
                "statistics": {"total_websites_on_ip_now": 2, "total_dns_on_ip": "3"},
                "owners": {"owner": {"ownerName": "Example", "rangeSize": str(2**64)}},
                "linked_ipv4_address": "192.0.2.1",
            },
        )

    monkeypatch.setattr(httpx2, "get", get)
    action = app.actions_manager.get_action("whois_ip")
    assert action(WhoisIPParams(ip=ip)) is True
    (result,) = results
    assert result.get_summary() == {"found": True}
    (data,) = result.get_data()
    assert data["statistics"]["total_websites_on_ip_now"] == 2
    assert data["statistics"]["total_dns_on_ip"] == 3
    assert data["owners"]["owner"]["ownerName"] == "Example"
    assert data["owners"]["owner"]["rangeSize"] == str(2**64)
    assert data["linked_ipv4_address"] == "192.0.2.1"


def test_invalid_ip_stays_local(monkeypatch, results):
    def get(*args, **kwargs):
        pytest.fail("Invalid IP reached the vendor.")

    monkeypatch.setattr(httpx2, "get", get)
    action = app.actions_manager.get_action("whois_ip")
    assert action(WhoisIPParams(ip="2001:db8:::1")) is False
    (result,) = results
    assert result.get_message() == "Please provide a valid IPV4 or IPV6 address"
    assert result.get_param() == {"ip": "2001:db8:::1"}
    assert result.get_summary() == {"found": False}


@pytest.mark.parametrize(
    ("identifier", "params"),
    [("whois_domain", WhoisDomainParams(domain="example.com")), ("whois_ip", WhoisIPParams(ip="192.0.2.1"))],
)
def test_lookup_preserves_vendor_error_on_failure(monkeypatch, results, identifier, params):
    response = {"status": "error", "query": "test", "error_desc": "Daily Query Limit Exceeded"}
    monkeypatch.setattr(httpx2, "get", lambda *args, **kwargs: httpx2.Response(200, json=response))
    assert app.actions_manager.get_action(identifier)(params) is False
    (result,) = results
    assert result.get_param() == params.model_dump()
    assert result.get_summary() == {"found": False}
    assert result.get_message() == "Myip.ms reported Daily Query Limit Exceeded"
    assert result.get_data()[0]["error_desc"] == response["error_desc"]


@pytest.mark.parametrize("response", [{"status": "error", "error_desc": "Invalid IP/Website"}, {}])
def test_ip_lookup_requires_a_vendor_match(monkeypatch, results, response):
    monkeypatch.setattr(httpx2, "get", lambda *args, **kwargs: httpx2.Response(200, json=response))
    assert app.actions_manager.get_action("whois_ip")(WhoisIPParams(ip="192.0.2.1")) is True
    (result,) = results
    assert result.get_summary() == {"found": False}
    assert result.get_message() == "Found: False"


def test_malformed_nested_output_preserves_failure_details(monkeypatch, results):
    response = {"status": "ok", "dns": [{"countryID": "USA"}, 7]}
    monkeypatch.setattr(httpx2, "get", lambda *args, **kwargs: httpx2.Response(200, json=response))
    domain = "example.com"
    assert app.actions_manager.get_action("whois_domain")(WhoisDomainParams(domain=domain)) is False
    (result,) = results
    assert result.get_param() == {"domain": domain}
    assert result.get_summary() == {"found": False}
    assert result.get_message() == "Myip.ms returned an unexpected domain lookup response."


@pytest.mark.parametrize("exception", [httpx2.ConnectError, httpx2.InvalidURL])
def test_transport_failure_omits_signed_url(monkeypatch, results, exception):
    def get(url, *, timeout):
        assert "/api_key/fixture-key/" in url
        raise exception(f"Request failed for {url}")

    monkeypatch.setattr(httpx2, "get", get)
    assert app.actions_manager.get_action("whois_domain")(WhoisDomainParams(domain="example.com")) is False
    (result,) = results
    assert result.get_message() == "Action failure: Unable to connect to Myip.ms."


@pytest.mark.parametrize(("status", "expected"), [("ok", True), ("error", False), (None, False)])
def test_connectivity_requires_vendor_success(monkeypatch, results, status, expected):
    response = {"status": status, "error_desc": "Invalid API_ID/API_KEY in URL"}
    monkeypatch.setattr(httpx2, "get", lambda *args, **kwargs: httpx2.Response(200, json=response))
    action = app.actions_manager.get_action("test_connectivity")
    assert action() is expected
    (result,) = results
    if not expected:
        assert "Myip.ms did not return a successful WHOIS response." in result.get_message()
