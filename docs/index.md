# Homematic(IP) Local for OpenCCU

Homematic(IP) Local for OpenCCU is a custom [integration](https://www.home-assistant.io/getting-started/concepts-terminology/#integrations) for Home Assistant. It connects Homematic and HomematicIP devices locally, without a cloud, through one of two backends:

- **Direct CCU connection** (via [aiohomematic](https://sukramj.dev/aiohomematic/)) to CCU2/3, OpenCCU and Debmatic.
- **openccu-loom (Beta)**, a daemon that owns the CCU connection; required for OpenCCU Lite. See [OpenCCU-Loom](https://sukramj.dev/openccu-loom/).

## Where to start

| Topic | Page |
| --- | --- |
| Installation, setup and options | [User Guide](homeassistant_integration.md) |
| What openccu-loom is and who it is for | [Introducing openccu-loom](loom_introduction.md) |
| Supported devices | [Device Support](device_support.md) |
| Actions and events | [Actions](features/homeassistant_actions.md) · [Events](features/homeassistant_events.md) |
| Device configuration in Home Assistant | [Device Configuration Panel](features/config_panel.md) |
| Something does not work | [Troubleshooting](troubleshooting/homeassistant_troubleshooting.md) · [FAQ](faq.md) |

The integration's source, issues and changelog are on [GitHub](https://github.com/sukramj/homematicip_local).
