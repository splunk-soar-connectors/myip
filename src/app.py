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
from soar_sdk.exceptions import ActionFailure

from .actions import register_actions
from .client import Asset, lookup


def create_myip_app() -> App:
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

    @app.test_connectivity()
    def test_connectivity(asset: Asset) -> None:
        """Validate the asset configuration for connectivity"""
        status = lookup(asset, "myip.ms").get("status")
        if not isinstance(status, str) or status.strip().lower() != "ok":
            raise ActionFailure("Myip.ms did not return a successful WHOIS response.")

    return register_actions(app)


app: App = create_myip_app()


if __name__ == "__main__":
    app.cli()
