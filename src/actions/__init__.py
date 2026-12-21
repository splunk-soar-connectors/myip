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


from soar_sdk.app import App

from ..outputs import DomainLookupSummary, LookupSummary, WhoisDomainOutput, WhoisIPOutput
from .whois import whois_domain, whois_ip


def register_actions(app: App) -> App:
    app.register_action(
        action=whois_domain,
        description="Execute whois lookup on the given domain",
        action_type="investigate",
        read_only=True,
        render_as="json",
        output_class=WhoisDomainOutput,
        summary_type=DomainLookupSummary,
    )
    app.register_action(
        action=whois_ip,
        description="Execute whois lookup on the given IP address",
        action_type="investigate",
        read_only=True,
        render_as="json",
        output_class=WhoisIPOutput,
        summary_type=LookupSummary,
    )
    return app
