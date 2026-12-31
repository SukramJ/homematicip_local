<!-- Erzeugt von script/generate_feature_matrix.py aus openccu-data 2026.12.14. Nicht von Hand bearbeiten. -->

| Bereich | Funktion | Lieferung | CCU | OpenCCU | OpenCCU HA-App | OpenCCU Lite |
| --- | --- | --- | :---: | :---: | :---: | :---: |
| Hub | Systemvariablen | Abfrage | ✅ | ✅ | ✅ | ⚠️ (1) |
| Hub | Gepushte Systemvariablen-Werte | Push | ❌ | ⚠️ (2) | ⚠️ (2) | ❌ |
| Hub | Gespeicherte Änderungszeit von Systemvariablen | Abfrage | ✅ | ✅ | ✅ | ❌ |
| Hub | Programme | Abfrage | ✅ | ✅ | ✅ | ⚠️ (1) |
| Hub | Alarmmeldungen | Abfrage | ✅ | ✅ | ✅ | ❌ |
| Hub | Geräte-Posteingang | Abfrage | ✅ | ✅ | ✅ | ❌ |
| Hub | Servicemeldungen | Abfrage | ✅ | ✅ | ✅ | ⚠️ (3) |
| Hub | Servicemeldungen bestätigen | bei Bedarf | ✅ | ✅ | ✅ | ❌ |
| Hub | Servicemeldungen unterdrücken | bei Bedarf | ✅ | ✅ | ✅ | ⚠️ (4) |
| Hub | Prüfung auf Systemupdates | Abfrage | ❌ | ✅ | ✅ | ⚠️ (3) |
| Hub | Systemupdate installieren | bei Bedarf | ❌ | ✅ | ❌ | ⚠️ (5) |
| System | Backup erstellen | bei Bedarf | ❌ | ✅ | ✅ | ⚠️ (6) |
| System | Backup wiederherstellen | bei Bedarf | ❌ | ✅ | ✅ | ⚠️ (5) |
| System | Neustart | bei Bedarf | ✅ | ✅ | ✅ | ⚠️ (5) |
| System | Herunterfahren | bei Bedarf | ✅ | ✅ | ✅ | ⚠️ (5) |
| System | Recovery-Modus | bei Bedarf | ❌ | ✅ | ✅ | ⚠️ (5) |
| System | Abgesicherter Modus | bei Bedarf | ✅ | ✅ | ✅ | ❌ |
| System | Standort der Zentrale | bei Bedarf | ✅ | ✅ | ✅ | ❌ |
| System | Anmeldung mit Konten der Zentrale | bei Bedarf | ✅ | ✅ | ✅ | ✅ |
| Geräte | Gerätesteuerung | bei Bedarf | ✅ | ✅ | ✅ | ⚠️ (7) |
| Geräte | Gerätekonfiguration | bei Bedarf | ✅ | ✅ | ✅ | ⚠️ (8) |
| Geräte | Geräteverwaltung | bei Bedarf | ✅ | ✅ | ✅ | ⚠️ (4) |
| Geräte | Geräte-Firmwareupdate | bei Bedarf | ✅ | ✅ | ✅ | ⚠️ (4) |
| Geräte | Geräte-Firmwaredateien | bei Bedarf | ✅ | ✅ | ✅ | ❌ |
| Geräte | Kommunikationstest | bei Bedarf | ✅ | ✅ | ✅ | ❌ |
| Geräte | Geräte umbenennen | bei Bedarf | ✅ | ✅ | ✅ | ⚠️ (9) |
| Geräte | Gepushte Gerätewerte | Push | ✅ | ✅ | ✅ | ⚠️ (10) |
| Geräte | Direktverknüpfungen | bei Bedarf | ✅ | ✅ | ✅ | ⚠️ (8) |
| Geräte | Parametersätze | bei Bedarf | ✅ | ✅ | ✅ | ⚠️ (8) |
| Geräte | Wochenprogramme | bei Bedarf | ✅ | ✅ | ✅ | ⚠️ (8) |
| Räume & Gewerke | Räume und Gewerke | Abfrage | ✅ | ✅ | ✅ | ⚠️ (11) |
| Räume & Gewerke | Räume und Gewerke zuordnen | bei Bedarf | ✅ | ✅ | ✅ | ⚠️ (9) |
| Räume & Gewerke | Räume und Gewerke bearbeiten | bei Bedarf | ✅ | ✅ | ✅ | ⚠️ (9) |
| Räume & Gewerke | Verschachtelte Räume und Gewerke | bei Bedarf | ❌ | ❌ | ❌ | ⚠️ (9) |
| Heizungsgruppen | Heizungsgruppen | Abfrage | ✅ | ✅ | ✅ | ⚠️ (3) |
| Heizungsgruppen | Heizungsgruppen bearbeiten | bei Bedarf | ✅ | ✅ | ✅ | ⚠️ (12) |
| Anlernmodus | Anlernmodus | bei Bedarf | ✅ | ✅ | ✅ | ⚠️ (8) |
| Anlernmodus | Lokaler Anlernmodus | bei Bedarf | ✅ | ✅ | ✅ | ⚠️ (4) |
| Funk | Funk-Duty-Cycle | Abfrage | ✅ | ✅ | ✅ | ⚠️ (10) |
| Funk | Verbindungsstatus | Abfrage | ✅ | ✅ | ✅ | ⚠️ (10) |
| openccu-loom | Alarmanlage | Push | ⚠️ (13) | ⚠️ (13) | ⚠️ (13) | ⚠️ (13) |
| openccu-loom | Matter-Bridge | Push | ⚠️ (14) | ⚠️ (14) | ⚠️ (14) | ⚠️ (14) |
| openccu-loom | MQTT | Push | ⚠️ (15) | ⚠️ (15) | ⚠️ (15) | ⚠️ (15) |
| openccu-loom | Messwert-Weiterleitung | Push | ⚠️ (16) | ⚠️ (16) | ⚠️ (16) | ⚠️ (16) |
| openccu-loom | MCP-Server | bei Bedarf | ⚠️ (17) | ⚠️ (17) | ⚠️ (17) | ⚠️ (17) |
| openccu-loom | Eingehende Webhooks | bei Bedarf | ⚠️ (18) | ⚠️ (18) | ⚠️ (18) | ⚠️ (18) |

✅ verfügbar · ❌ nicht verfügbar · ⚠️ verfügbar unter der nummerierten Bedingung. Funktionen, die auf diesem Weg keine Variante bietet, sind nicht aufgeführt.

**Bedingungen:**

1. Logic-Add-on läuft (`Logic`) und Token-Scope `rpc:operate`
2. OpenCCU ab 3.89.16.20261223 (`valuechange`)
3. Token-Scope `system:read`
4. Token-Scope `rpc:admin`
5. Token-Scope `power`
6. Token-Scope `backup`
7. Token-Scope `rpc:operate`
8. Token-Scope `rpc:configure`
9. Token-Scope `meta:write`
10. Token-Scope `rpc:read`
11. Token-Scope `meta:read`
12. Token-Scope `system:write`
13. in der loom-Konfiguration aktiviert (`alarm.v1`)
14. in der loom-Konfiguration aktiviert (`matter.bridge.v1`)
15. in der loom-Konfiguration aktiviert (`mqtt.discovery.v1`)
16. in der loom-Konfiguration aktiviert (`measurements.v1`)
17. in der loom-Konfiguration aktiviert (`mcp.v1`)
18. in der loom-Konfiguration aktiviert (`webhook.inbound.v1`)

**Varianten:**

- **CCU**: CCU2/CCU3, piVCCU, debmatic
- **OpenCCU HA-App**: Systemupdates verwaltet der Home-Assistant-Supervisor
