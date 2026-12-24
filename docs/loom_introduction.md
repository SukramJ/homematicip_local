# Introducing openccu-loom (Beta)

[openccu-loom](https://sukramj.dev/openccu-loom/) is a service (daemon) that sits between your Homematic hub and the rest of your smart home. It holds the connection to the CCU, knows your devices, and passes them on: to Home Assistant through this integration, and, if you want, to MQTT, Matter and other systems. It runs locally, without a cloud.

```mermaid
flowchart LR
    CCU["CCU / OpenCCU / OpenCCU Lite"] <--> LOOM["openccu-loom"]
    LOOM <--> HA["Home Assistant<br/>Homematic(IP) Local"]
    LOOM <--> UI["Web interface"]
    LOOM <-.optional.-> MORE["MQTT · Matter · InfluxDB<br/>webhooks · MCP"]
```

The direct CCU connection stays. openccu-loom is a second backend that you choose per CCU.

!!! warning "Beta: try it on a test system first"
    openccu-loom has been running in production at the developer's home for months. It has not yet been proven across many different installations, so start on a test system and make a CCU backup first: the daemon can also change your CCU, for example pair or delete devices. For CCU2/3, OpenCCU and Debmatic the direct CCU connection remains the recommended setup.

    **Feedback is very welcome**, also when everything simply works: [tell us in the discussions](https://github.com/SukramJ/homematicip_local/discussions/categories/announcements).

## What you gain

### In Home Assistant

| Advantage | Direct CCU connection | With openccu-loom |
| --- | --- | --- |
| **CUxD values arrive immediately** | Read every 15 seconds; faster only through CCU-Jack and an MQTT broker | Pushed by CUxD to the daemon's own callback. No MQTT broker, no CCU-Jack |
| **No callback port in Home Assistant** | The CCU must be able to reach Home Assistant | Home Assistant only opens outgoing connections to the daemon, which helps with Docker and separated networks |
| **Home Assistant restarts do not touch the CCU connection** | Every restart sets the connection up again | The daemon keeps it |
| **OpenCCU Lite** | Not supported | Supported |
| **Alarm system** | — | The daemon's local alarm system appears as alarm control panels, once you have set up alarm areas in the daemon |
| **"Last seen" per device** | — | A timestamp sensor (disabled by default) that survives restarts |

### Beyond Home Assistant

- **A web interface** for pairing, device configuration, direct links, heating groups, firmware and more. The integration's configuration panel shows the daemon's device editor as well.
- **Several CCUs** in one daemon. In Home Assistant each CCU is its own entry.
- **Optional outputs**, all off by default: MQTT, forwarding measurements to InfluxDB, webhooks, an MCP server for AI assistants, and a Matter bridge. The Matter bridge is still alpha.

## Is it for you?

**openccu-loom is worth a look if you**

- use **OpenCCU Lite** (it is the only way to connect it),
- use **CUxD** and want its values without delay and without extra software,
- run Home Assistant where the CCU cannot reach it, for example in a Docker bridge network,
- run **several CCUs**,
- want a local **alarm system** based on your Homematic sensors,
- want to use your devices outside Home Assistant too.

**Stay with the direct CCU connection if you**

- have one CCU, use only Home Assistant and are happy with it,
- use **CCU-Jack** devices: openccu-loom does not support CCU-Jack,
- do not want to run another service.

## What to consider

- **One more service.** It has to be installed and updated. When the daemon is down, Home Assistant has no connection to your Homematic devices.
- **The daemon needs the callback ports instead.** The CCU must reach it on port 8120, and on 8129 for CUxD. This does not apply to OpenCCU Lite. If the daemon runs on the CCU itself, no callback port has to be opened; Home Assistant still needs to reach the daemon on port 8119.
- **CUxD has to be enabled** among the CCU's interfaces in the daemon; it is not selected automatically. CUxD is not available with OpenCCU Lite.
- **Some options belong to the daemon** and disappear from the integration's options. See [Differences from the direct CCU connection](loom.md#differences-from-the-direct-ccu-connection).
- **Do not enable MQTT discovery in the daemon as well.** Otherwise every device appears twice in Home Assistant.

## Getting started

### 1. Install the daemon

**Recommended: install it as an add-on directly on the CCU** (OpenCCU or OpenCCU Lite), even though there is a Home Assistant app as well:

- The traffic between CCU and daemon stays on the CCU. No callback port has to be reachable over the network.
- Updates and restarts of Home Assistant or its host do not affect the daemon, nor its alarm system.
- On OpenCCU you sign in to the web interface with your CCU account, and the add-on can update itself.

The other ways are for cases where that is not possible, for example with a CCU2 or CCU3, or when one daemon serves several CCUs. [More on the reasons and exceptions](https://sukramj.dev/openccu-loom/user/home-assistant/#recommended-run-the-daemon-on-the-ccu).

| Where | Suitable for |
| --- | --- |
| **On OpenCCU**, as an add-on (recommended) | 64-bit systems (aarch64, x86-64). Not on a CCU2, CCU3 or 32-bit Raspberry Pi |
| **On OpenCCU Lite**, as an add-on (recommended) | See [Connecting openccu-lite](https://sukramj.dev/openccu-loom/admin/openccu-lite/) |
| **As a Home Assistant app** (formerly add-on) | Currently amd64 (x86-64) only, not Raspberry Pi or other ARM devices |
| **As a Docker container** | Currently amd64 (x86-64) only |
| **As a program** on a Linux computer | amd64 and arm64, from the [releases](https://github.com/SukramJ/openccu-loom/releases) |

A daemon on another machine can also connect to a CCU2 or CCU3. The steps are in [Getting Started](https://sukramj.dev/openccu-loom/getting-started/).

### 2. Try it on a test system

Set up a second Home Assistant and connect it to the daemon. The CCU serves the daemon and your productive, directly connected Home Assistant at the same time. Both work with the same real devices: what you switch or change on the test system really happens.

### 3. Connect Home Assistant

Add the integration, choose **Connect to an openccu-loom daemon (Beta)** and sign in. [openccu-loom Backend](loom.md#setting-up) explains every step.

If the CCU is already set up in that Home Assistant, the existing entry **switches in place**: devices, entities, history, areas and automations are kept. You can [switch back](loom.md#switching-backends) the same way; you then enter the CCU's credentials again.

## Your feedback

Reports from other installations are what openccu-loom needs most now. Please write in the [discussions](https://github.com/SukramJ/homematicip_local/discussions/categories/announcements):

- your hub and its firmware version,
- where the daemon runs, and the versions of openccu-loom and of the integration,
- which interfaces you use (HmIP, BidCos, CUxD …) and roughly how many devices,
- what works well, what does not, and what you miss.

Please report a reproducible bug as an [issue](https://github.com/SukramJ/homematicip_local/issues) with the diagnostics attached.

## Further reading

| Topic | Page |
| --- | --- |
| Setup, sign-in, switching backends | [openccu-loom Backend](loom.md) |
| What works with which hub | [Feature matrix](loom.md#feature-matrix) |
| Problems with the connection | [Troubleshooting: openccu-loom](troubleshooting/homeassistant_troubleshooting.md#o-openccu-loom-backend) |
| Installing the daemon | [Getting Started](https://sukramj.dev/openccu-loom/getting-started/) |
| Ways to combine it with Home Assistant | [Choosing your integration path](https://sukramj.dev/openccu-loom/user/home-assistant/) |
| Web interface | [Using the Web UI](https://sukramj.dev/openccu-loom/user/web-ui/) |
| Alarm system | [Alarm user guide](https://sukramj.dev/openccu-loom/alarm-user-guide/) |
| Several CCUs | [Multi-CCU operations](https://sukramj.dev/openccu-loom/user/multi-ccu/) |
| OpenCCU Lite | [Connecting openccu-lite](https://sukramj.dev/openccu-loom/admin/openccu-lite/) · [Moving to openccu-lite](https://sukramj.dev/openccu-loom/user/moving-to-openccu-lite/) |
| Matter (alpha) | [Matter bridge](https://sukramj.dev/openccu-loom/user/matter/) |
| Problems with the daemon | [Troubleshooting](https://sukramj.dev/openccu-loom/admin/troubleshooting/) |
| Source code and releases | [GitHub](https://github.com/SukramJ/openccu-loom) |
