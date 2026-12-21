**Unreleased**

* Migrated Myip to Splunk SOAR SDK 10.1.1. The app requires Splunk SOAR 7.0.0 or later and Python 3.13 or 3.15.
* The `whois ip` manifest now declares `statistics.total_not_working_websites_on_ip`, `statistics.total_websites_on_ip_before`, and `statistics.total_websites_on_ip_now` as numeric, matching the vendor's integer values.
* SDK-generated action metadata supplies standard status, message, and count fields. Optional WHOIS fields absent from the vendor response can appear as null. Test connectivity uses the SDK success message and requires a successful vendor lookup.
* WHOIS service errors such as invalid credentials and exceeded quotas now fail the lookup and retain the vendor error data. A genuine miss remains a successful action with `found` set to `false`. IP lookups report `found` only when the vendor returns status `ok`.
