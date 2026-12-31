# Security policy

## Supported versions

Only the latest release of Homematic(IP) Local for OpenCCU receives fixes.

## Reporting a security problem

Report it privately through GitHub:
<https://github.com/SukramJ/homematicip_local/security/advisories/new>.
Do not open a public issue. Include the version of the integration and of Home
Assistant, the backend (CCU or openccu-loom) and the steps or the data that
reproduce it. Remove addresses, names, codes and credentials of your own system
first; diagnostics and logs can contain them.

## Scope

In scope is what the integration lets a Home Assistant user, a CCU, an
openccu-loom daemon or a device on the network do beyond their rights, how it
keeps credentials, and what its panel shows and runs in the browser. The
workflows of this repository are in scope too.

Problems of the libraries belong to their repositories:
[aiohomematic](https://github.com/SukramJ/aiohomematic),
[aiohomematic-config](https://github.com/SukramJ/aiohomematic-config),
[openccu-data](https://github.com/SukramJ/openccu-data) and
[openccu-loom-client](https://github.com/SukramJ/openccu-loom-client). If you are
not sure, report it here.
