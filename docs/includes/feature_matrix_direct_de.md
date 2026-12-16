<!-- Erzeugt von script/generate_feature_matrix.py aus openccu-data 2026.12.2. Nicht von Hand bearbeiten. -->

| Bereich | Funktion | Lieferung | CCU | OpenCCU | OpenCCU HA-App | CCU-Jack | Homegear |
| --- | --- | --- | :---: | :---: | :---: | :---: | :---: |
| Hub | Systemvariablen | Abfrage | ✅ | ✅ | ✅ | ❌ | ✅ |
| Hub | Gepushte Systemvariablen-Werte | Push | ❌ | ⚠️ (1) | ⚠️ (1) | ❌ | ❌ |
| Hub | Programme | Abfrage | ✅ | ✅ | ✅ | ❌ | ❌ |
| Hub | Alarmmeldungen | Abfrage | ✅ | ✅ | ✅ | ❌ | ❌ |
| Hub | Geräte-Posteingang | Abfrage | ✅ | ✅ | ✅ | ❌ | ❌ |
| Hub | Servicemeldungen | Abfrage | ✅ | ✅ | ✅ | ❌ | ❌ |
| Hub | Servicemeldungen bestätigen | bei Bedarf | ✅ | ✅ | ✅ | ❌ | ❌ |
| Hub | Servicemeldungen unterdrücken | bei Bedarf | ✅ | ✅ | ✅ | ❌ | ❌ |
| Hub | Prüfung auf Systemupdates | Abfrage | ❌ | ✅ | ❌ | ❌ | ❌ |
| Hub | Systemupdate installieren | bei Bedarf | ❌ | ✅ | ❌ | ❌ | ❌ |
| System | Backup erstellen | bei Bedarf | ❌ | ✅ | ✅ | ❌ | ❌ |
| Geräte | Gerätesteuerung | bei Bedarf | ✅ | ✅ | ✅ | ✅ | ✅ |
| Geräte | Gerätekonfiguration | bei Bedarf | ✅ | ✅ | ✅ | ✅ | ✅ |
| Geräte | Geräte-Firmwareupdate | bei Bedarf | ✅ | ✅ | ✅ | ❌ | ❌ |
| Geräte | Geräte umbenennen | bei Bedarf | ✅ | ✅ | ✅ | ❌ | ❌ |
| Geräte | Gepushte Gerätewerte | Push | ✅ | ✅ | ✅ | ⚠️ (2) | ✅ |
| Geräte | Direktverknüpfungen | bei Bedarf | ✅ | ✅ | ✅ | ❌ | ❌ |
| Geräte | Parametersätze | bei Bedarf | ✅ | ✅ | ✅ | ✅ | ✅ |
| Geräte | Wochenprogramme | bei Bedarf | ✅ | ✅ | ✅ | ✅ | ✅ |
| Räume & Gewerke | Räume und Gewerke | Abfrage | ✅ | ✅ | ✅ | ❌ | ❌ |
| Anlernmodus | Anlernmodus | bei Bedarf | ✅ | ✅ | ✅ | ❌ | ❌ |
| Funk | Verbindungsstatus | Abfrage | ✅ | ✅ | ✅ | ✅ | ✅ |

✅ verfügbar · ❌ nicht verfügbar · ⚠️ verfügbar unter der nummerierten Bedingung. Funktionen, die auf diesem Weg keine Variante bietet, sind nicht aufgeführt.

**Bedingungen:**

1. OpenCCU nightly seit 3.89.14.20261204 (`valuechange`)
2. CCU-Jack-Werte werden standardmäßig gepollt; gepusht nur, wenn die Integration sie per MQTT liefert und CCU-Jack aus dem periodischen Refresh genommen ist (`interfaces_requiring_periodic_refresh`)

**Varianten:**

- **CCU**: CCU2/CCU3, piVCCU, debmatic
- **OpenCCU HA-App**: Systemupdates verwaltet der Home-Assistant-Supervisor
