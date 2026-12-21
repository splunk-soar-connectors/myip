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

from typing import Any

from pydantic import ConfigDict, model_validator
from soar_sdk.action_results import ActionOutput, OutputField


class WhoisOutput(ActionOutput):
    # Keep undocumented vendor fields available to existing playbooks.
    model_config = ConfigDict(extra="allow", coerce_numbers_to_str=True)

    @model_validator(mode="before")
    @classmethod
    def require_object(cls, value: Any) -> dict[str, Any]:
        # The SDK's optional-field validator expects an object.
        if not isinstance(value, dict):
            raise ValueError("Expected a WHOIS JSON object.")
        return value


class Location(WhoisOutput):
    country_id: str | None = OutputField(alias="countryID", example_values=["USA"])
    country_icon: str | None = OutputField(
        alias="countryIcon", cef_types=["url"], example_values=["https://myip.ms/images/devices/16/flags/USA.png"]
    )
    country_name: str | None = OutputField(alias="countryName", example_values=["United States"])


class NameServer(WhoisOutput):
    country_id: str | None = OutputField(alias="countryID", example_values=["USA"])
    country_icon: str | None = OutputField(
        alias="countryIcon", cef_types=["url"], example_values=["https://myip.ms/images/devices/16/flags/USA.png"]
    )
    country_name: str | None = OutputField(alias="countryName", example_values=["USA"])
    ip_address: str | None = OutputField(cef_types=["ip", "ipv6"], example_values=["216.239.32.10"])
    nameserver: str | None = OutputField(example_values=["ns1.google.com"])
    sites: str | None = OutputField(example_values=["709", "710"])
    top_sites: str | None = OutputField(alias="topSites", example_values=["229"])


class IPChange(WhoisOutput):
    date_when_found_that_website_changed_ip: str | None = OutputField(example_values=["27 Dec 2017"])
    date_when_website_was_using_ip: str | None = OutputField(example_values=["27 Dec 2017"])
    host: str | None = OutputField(cef_types=["ip", "ipv6"], example_values=["lga25s62-in-f14.1e100.net"])
    ip_address: str | None = OutputField(cef_types=["ip", "ipv6"], example_values=["172.217.12.174"])


class IPOwner(WhoisOutput):
    address: str | None = OutputField(example_values=["1600 Amphitheatre Parkway, Mountain View, CA, 94043, US"])
    cidr: str | None = OutputField(example_values=["8.8.8.0/24"])
    country_id: str | None = OutputField(alias="countryID", example_values=["USA"])
    country_icon: str | None = OutputField(
        alias="countryIcon", cef_types=["url"], example_values=["https://myip.ms/images/devices/16/flags/USA.png"]
    )
    country_name: str | None = OutputField(alias="countryName", example_values=["USA"])
    link: str | None = OutputField(cef_types=["url"], example_values=["https://myip.ms/view/ip_owners/617"])
    logo: str | None = OutputField(cef_types=["url"], example_values=["https://myip.ms/docs/ip_owners/1/google_inc_logo.png"])
    owner_name: str | None = OutputField(alias="ownerName", example_values=["Google Inc"])
    phone: str | None = OutputField(example_values=["+1-650-253-0000"])
    provider: str | None = None
    ip_range: str | None = OutputField(alias="range", example_values=["8.8.8.0 - 8.8.8.255"])
    range_size: str | None = OutputField(alias="rangeSize", example_values=["256"])
    screenshot: str | None = OutputField(cef_types=["url"], example_values=["https://myip.ms/docs/ip_owners/1/google-inc.png"])
    sites: str | None = OutputField(example_values=["130006"])
    top_sites: str | None = OutputField(alias="topSites", example_values=["1848"])
    website: str | None = OutputField(example_values=["sites.google.com"])


class DomainOwner(IPOwner):
    cidr: str | None = OutputField(example_values=["172.217.0.0/16"])
    ip_range: str | None = OutputField(alias="range", example_values=["172.217.0.0 - 172.217.255.255"])
    range_size: str | None = OutputField(alias="rangeSize", example_values=["65536"])


class ParentOwner(IPOwner):
    address: str | None = OutputField(example_values=["1025 Eldorado Blvd. Broomfield, CO, 80021, US"])
    cidr: str | None = OutputField(example_values=["8.0.0.0/8"])
    link: str | None = OutputField(cef_types=["url"], example_values=["https://myip.ms/view/ip_owners/99"])
    logo: str | None = OutputField(cef_types=["url"], example_values=["https://myip.ms/docs/ip_owners/level_3_communications_inc_logo.png"])
    owner_name: str | None = OutputField(alias="ownerName", example_values=["Level 3 Communications, Inc"])
    phone: str | None = OutputField(example_values=["+1-877-453-8353, +1-303-414-5000"])
    ip_range: str | None = OutputField(alias="range", example_values=["8.0.0.0 - 8.255.255.255"])
    range_size: str | None = OutputField(alias="rangeSize", example_values=["16777216"])
    screenshot: str | None = OutputField(cef_types=["url"], example_values=["https://myip.ms/docs/ip_owners/level3com.jpg"])
    sites: str | None = OutputField(example_values=["5774"])
    top_sites: str | None = OutputField(alias="topSites", example_values=["167"])
    website: str | None = OutputField(example_values=["www.level3.com"])


class Popularity(WhoisOutput):
    image: str | None = OutputField(cef_types=["url"], example_values=["https://myip.ms/images/popularity/rating10.png"])
    rank: str | None = OutputField(example_values=["1"])
    rank_website: str | None = OutputField(alias="rankWebsite", example_values=["google.com"])
    text: str | None = OutputField(example_values=["655,000,000 visitors per day"])
    visitors: str | None = OutputField(example_values=["655000000"])


class TopHost(WhoisOutput):
    country_id: str | None = OutputField(alias="countryID")
    country_name: str | None = OutputField(alias="countryName")
    ip_address: str | None = None
    sites: str | None = OutputField(example_values=["44474", "44470"])
    text: str | None = OutputField(
        example_values=["44,474 sites use XXX.1e100.net as IP Reverse DNS", "44,470 sites use XXX.1e100.net as IP Reverse DNS"]
    )
    top_host_name: str | None = OutputField(alias="topHostName", cef_types=["host name"], example_values=["1e100.net"])


class Browser(WhoisOutput):
    browser: str | None = OutputField(example_values=["Firefox 10"])
    browser_icon: str | None = OutputField(alias="browserIcon", cef_types=["url"], example_values=["https://myip.ms/images/browsers/0/6.png"])


class DNSOnIP(WhoisOutput):
    nameserver: str | None = OutputField(cef_types=["ip", "ipv6"], example_values=["google-public-dns-a.google.com"])
    sites: str | None = OutputField(example_values=["50"])
    top_sites: str | None = OutputField(alias="topSites", example_values=["3"])


class IPBlacklist(WhoisOutput):
    blacklist: str | None = OutputField(example_values=["yes"])
    latest_site_visit_date: str | None = OutputField(example_values=["29 Oct 2016"])
    latest_thread: str | None = OutputField(example_values=["Fake Google Bot"])


class OSOnIP(WhoisOutput):
    os: str | None = OutputField(example_values=["GNU/Linux x64"])
    os_icon: str | None = OutputField(alias="osIcon", cef_types=["url"], example_values=["https://myip.ms/images/os/0/5.png"])


class Statistics(WhoisOutput):
    total_browsers_on_ip: int | None = OutputField(example_values=[11])
    total_dns_on_ip: int | None = OutputField(example_values=[14])
    total_not_working_websites_on_ip: int | None = OutputField(example_values=[98])
    total_os_on_ip: int | None = OutputField(example_values=[8])
    total_useragents_on_ip: int | None = OutputField(example_values=[11])
    total_websites_on_ip_before: int | None = OutputField(example_values=[635])
    total_websites_on_ip_now: int | None = OutputField(example_values=[343])


class UserAgent(WhoisOutput):
    browser: str | None = OutputField(example_values=["Firefox 48"])
    browser_icon: str | None = OutputField(alias="browserIcon", cef_types=["url"], example_values=["https://myip.ms/images/browsers/6/2669.png"])
    latest_site_visit_date: str | None = OutputField(example_values=["10 Dec 2017"])
    os: str | None = OutputField(example_values=["Windows 10 x64 Edition"])
    os_icon: str | None = OutputField(alias="osIcon", cef_types=["url"], example_values=["https://myip.ms/images/os/7/2874.png"])
    useragent: str | None = OutputField(example_values=["Mozilla/5.0 (Windows NT 10.0; WOW64; rv:48.0) Gecko/20100101 Firefox/48.0"])


class InactiveWebsite(WhoisOutput):
    date_when_website_was_using_ip: str | None = OutputField(example_values=["10 Jun 2017"])
    image: str | None = OutputField(cef_types=["url"], example_values=["https://myip.ms/images/popularity/rating4.png"])
    rank: str | None = OutputField(example_values=["228287"])
    text: str | None = OutputField(example_values=["3,720 visitors per day on 10 Jun 2017"])
    visitors: int | None = OutputField(example_values=[3720])
    website: str | None = OutputField(example_values=["qqwuhan.com"])


class PreviousWebsite(WhoisOutput):
    date_when_found_that_website_changed_ip: str | None = OutputField(example_values=["10 Mar 2013"])
    date_when_website_was_using_ip: str | None = OutputField(example_values=["13 Feb 2013"])
    image: str | None = OutputField(cef_types=["url"], example_values=["https://myip.ms/images/popularity/rating1.png"])
    rank: str | None = OutputField(example_values=["967398"])
    text: str | None = OutputField(example_values=["332 visitors per day on 13 Feb 2013"])
    visitors: int | None = OutputField(example_values=[332])
    website: str | None = OutputField(example_values=["test.com"])


class CurrentWebsite(WhoisOutput):
    image: str | None = OutputField(cef_types=["url"], example_values=["https://myip.ms/images/popularity/rating5.png"])
    rank: str | None = OutputField(example_values=["57227"])
    text: str | None = OutputField(example_values=["9,130 visitors per day"])
    visitors: str | None = OutputField(example_values=["9130"])
    website: str | None = OutputField(example_values=["www.myp2pch.net"])


class DomainOwners(WhoisOutput):
    owner: DomainOwner | None = None


class IPOwners(WhoisOutput):
    owner: IPOwner | None = None
    parent_owner: ParentOwner | None = None


class ReverseDNS(WhoisOutput):
    host: str | None = OutputField(example_values=["iad23s61-in-f4.1e100.net"])
    top_host: TopHost | None = OutputField(alias="topHost")


class WhoisDomainOutput(WhoisOutput):
    dns: list[NameServer | None] | None = None
    ip_change_history: list[IPChange | None] | None = None
    location: Location | None = None
    owners: DomainOwners | None = None
    popularity: Popularity | None = None
    reverse_dns: ReverseDNS | None = None
    error_desc: str | None = OutputField(example_values=["Invalid IP/Website"])
    ip_address: str | None = OutputField(cef_types=["ip", "ipv6"], example_values=["172.217.13.238"])
    ipv6_address: str | None = OutputField(example_values=["2607:f8b0:4004:809::200e"])
    query: str | None = OutputField(example_values=["google.com", "www.mydomaindoesnotexist.com"])
    status: str | None = OutputField(example_values=["ok", "error"])
    website: str | None = OutputField(example_values=["google.com"])


class WhoisIPOutput(WhoisOutput):
    browsers_on_ip: list[Browser | None] | None = None
    dns_on_ip: list[DNSOnIP | None] | None = None
    ip_blacklist: IPBlacklist | None = None
    location: Location | None = None
    not_working_websites_on_ip: list[InactiveWebsite | None] | None = None
    os_on_ip: list[OSOnIP | None] | None = None
    owners: IPOwners | None = None
    statistics: Statistics | None = None
    useragents_on_ip: list[UserAgent | None] | None = None
    websites_on_ip_before: list[PreviousWebsite | None] | None = None
    websites_on_ip_now: list[CurrentWebsite | None] | None = None
    error_desc: str | None = None
    crawlerbot_use_ip: str | None = OutputField(example_values=["yes"])
    ip_address: str | None = OutputField(cef_types=["ip", "ipv6"], example_values=["8.8.8.8"])
    query: str | None = OutputField(cef_types=["ip", "ipv6"], example_values=["8.8.8.8"])
    status: str | None = OutputField(example_values=["ok"])


class LookupSummary(ActionOutput):
    found: bool


class DomainLookupSummary(LookupSummary):
    found: bool = OutputField(column_name="Found")
