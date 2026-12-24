---
translation_source: docs/index.md
translation_date: 2026-12-24
translation_source_hash: 8cb73f737c02
---

# Homematic(IP) Local for OpenCCU

Homematic(IP) Local for OpenCCU ist eine benutzerdefinierte [Integration](https://www.home-assistant.io/getting-started/concepts-terminology/#integrations) für Home Assistant. Sie bindet Homematic- und HomematicIP-Geräte lokal und ohne Cloud an, über eines von zwei Backends:

- **Direkte CCU-Verbindung** (über [aiohomematic](https://sukramj.dev/aiohomematic/de/)) zu CCU2/3, OpenCCU und Debmatic.
- **openccu-loom (Beta)**, ein Dienst, der die Verbindung zur CCU übernimmt; erforderlich für OpenCCU Lite. Siehe [OpenCCU-Loom](https://sukramj.dev/openccu-loom/).

## Einstieg

| Thema | Seite |
| --- | --- |
| Installation, Einrichtung und Optionen | [Benutzerhandbuch](homeassistant_integration.md) |
| Was openccu-loom ist und für wen es sich lohnt | [openccu-loom stellt sich vor](loom_introduction.md) |
| Unterstützte Geräte | [Geräteunterstützung](device_support.md) |
| Aktionen und Ereignisse | [Aktionen](features/homeassistant_actions.md) · [Ereignisse](features/homeassistant_events.md) |
| Gerätekonfiguration in Home Assistant | [Gerätekonfigurations-Panel](features/config_panel.md) |
| Etwas funktioniert nicht | [Fehlerbehebung](troubleshooting/homeassistant_troubleshooting.md) · [FAQ](faq.md) |

Quellcode, Issues und Changelog der Integration liegen auf [GitHub](https://github.com/sukramj/homematicip_local).
