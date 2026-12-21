**Unreleased**

* Migrated Myip to Splunk SOAR SDK 10.1.1. The app requires Splunk SOAR 7.0.0 or later and Python 3.13 or 3.15.
* SDK-generated action metadata supplies standard status, message, and count fields. Test connectivity uses the SDK success message and requires a successful vendor lookup.
* WHOIS service errors such as invalid credentials and exceeded quotas now fail the lookup and include the vendor error reason in the action message. A genuine miss remains a successful action with `found` set to `false`. IP lookups report `found` only when the vendor returns status `ok`.
