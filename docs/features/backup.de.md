---
translation_source: docs/features/backup.md
translation_date: 2027-01-01
translation_source_hash: 8ce3052cea4b
---

# CCU-Sicherung

Die Homematic(IP) Local-Integration bietet zwei Sicherungsmechanismen: einen **Backup Agent**, der in das Home Assistant-Sicherungssystem integriert ist, und eine **manuelle Sicherungsschaltfläche** für CCU-Systemsicherungen bei Bedarf.

!!! note "Nur OpenCCU"
CCU-Systemsicherungen sind nur für **OpenCCU** (ehemals RaspberryMatic) verfügbar, einschließlich der OpenCCU Home Assistant App. Auf CCU2, CCU3, Debmatic und piVCCU werden Sicherungsschaltfläche und Backup Agent nicht angeboten. Siehe die [Backend-Funktionsmatrix](../homeassistant_integration.de.md#backend-funktionsmatrix).

---

## Backup Agent

Die Integration registriert einen Backup Agent, der als Sicherungsspeicherort **CCU <Name>** in der Home Assistant-Sicherungsoberfläche erscheint (**Settings** → **System** → **Backups**). Pro CCU-Konfigurationseintrag wird ein Agent registriert, sodass Multi-CCU-Setups separate Agents erhalten.

Der Agent speichert die Home Assistant-Sicherung selbst **nicht**. Wird er als Speicherort ausgewählt, erhält jede Home Assistant-Sicherung zusätzlich eine CCU-Systemsicherung; das Home Assistant-Sicherungsarchiv (`.tar`) bleibt bei den übrigen ausgewählten Speicherorten (lokaler Speicher, Home Assistant Cloud, NAS, …). Es sollte daher immer mindestens einer davon zusätzlich ausgewählt sein.

### Funktionsweise

Wenn eine Home Assistant-Sicherung erstellt und die CCU als Speicherort ausgewählt wird:

1. Der Agent erstellt eine **CCU-Systemsicherung** (`.sbk`-Datei), indem er über ein ReGa-Skript eine vollständige Sicherung von der CCU anfordert
2. Die CCU-Sicherung wird heruntergeladen und im Sicherungsverzeichnis gespeichert
3. Eine **Metadaten-Datei** (`<backup-id>_<entry-id>_meta.json`) hält die HA-Sicherung und den Dateinamen der zugehörigen CCU-Sicherung fest

Das bedeutet, dass jede mit ausgewählter CCU erstellte HA-Sicherung von einer passenden CCU-Systemsicherung begleitet wird, was einen Wiederherstellungspunkt für beide Systeme ergibt.

### Ausfallsicherheit

- **CCU nicht erreichbar oder CCU-Sicherung fehlgeschlagen**: Ist die CCU nicht erreichbar oder schlägt die CCU-Sicherung fehl, wird keine CCU-Sicherung abgelegt und Home Assistant meldet die Sicherung für den Speicherort **CCU <Name>** als fehlgeschlagen. Die übrigen ausgewählten Speicherorte sind davon nicht betroffen und erhalten die HA-Sicherung weiterhin
- **Metadaten-Konsistenz**: Können Metadaten nicht gespeichert werden, wird die bereits erstellte CCU-Sicherung automatisch bereinigt
- **Bereinigung verwaister Dateien**: Beim Laden der Sicherungen entfernt der Agent Metadaten-Dateien ohne zugehörige `.sbk`-Datei automatisch

### Sicherungen verwalten

Die gesamte Sicherungsverwaltung erfolgt über die Standard-Sicherungsoberfläche von Home Assistant:

| Aktion            | Verhalten                                                                                                |
| ----------------- | -------------------------------------------------------------------------------------------------------- |
| **Auflisten**     | Zeigt die HA-Sicherungen an, zu denen eine CCU-Systemsicherung existiert                                 |
| **Herunterladen** | Nicht unterstützt — der Agent hält kein HA-Sicherungsarchiv vor. Download über einen anderen Speicherort |
| **Löschen**       | Entfernt die Metadaten und die zugehörige CCU-`.sbk`-Sicherung. Andere Speicherorte bleiben unberührt    |

---

## Sicherungsschaltfläche

Die Integration erstellt eine **"Sicherung erstellen"**-Taste auf dem CCU-Gerät. Durch Betätigung wird eine eigenständige CCU-Systemsicherung (`.sbk`-Datei) bei Bedarf erstellt — unabhängig vom HA-Sicherungssystem. Administratoren und Automationen können sie verwenden; bei anderen Benutzern lehnt Home Assistant die Betätigung ab.

Die Taste wird nur für OpenCCU-Backends angelegt und ist verfügbar, solange die CCU erreichbar ist. Die resultierende Sicherungsdatei wird im Sicherungsverzeichnis gespeichert.

---

## Sicherungsverzeichnis

Backup Agent, Sicherungsschaltfläche und Sicherungs-Aktion speichern Dateien in:

```
<ha-config>/homematicip_local/backup/
```

Dieses Verzeichnis wird automatisch erstellt, wenn die erste Sicherung durchgeführt wird. Es enthält:

| Dateityp      | Beschreibung                                                 |
| ------------- | ------------------------------------------------------------ |
| `*_meta.json` | Metadaten, die HA-Sicherungen mit CCU-Sicherungen verknüpfen |
| `*.sbk`       | CCU-Systemsicherungen                                        |

Home Assistant-Sicherungsarchive (`.tar`) werden hier nicht abgelegt.

Jede Sicherung ist eine eigene Datei: Gibt es den Namen bereits, erhält die neue Datei eine Nummer (`…_2.sbk`). Nur der Benutzer, unter dem Home Assistant läuft, kann die Dateien lesen. Die Integration entfernt alte Sicherungen nicht von selbst. Jede Home Assistant-Sicherung enthält alle Dateien dieses Verzeichnisses. Nicht mehr benötigte Dateien daher löschen oder verschieben, sonst wachsen die Home Assistant-Sicherungen mit.

---

## CCU-Sicherungs-Aktion

Die Integration stellt außerdem die Aktion `homematicip_local.create_ccu_backup` zur Verwendung in Automationen bereit:

```yaml
action: homematicip_local.create_ccu_backup
data:
  entry_id: "your_config_entry_id"
```

Diese erstellt und lädt eine CCU-Systemsicherung herunter, identisch zum Betätigen der Sicherungsschaltfläche. Die Aktion gibt `success`, `path`, `filename` und `size` der abgelegten Sicherung zurück, siehe [Home Assistant-Aktionen](homeassistant_actions.de.md#homematicip_localcreate_ccu_backup).

---

## Wiederherstellung

### Wann eine Wiederherstellung erforderlich ist

Eine CCU-Wiederherstellung ist erforderlich, wenn:

- Die CCU-Hardware ausgetauscht oder auf Werkseinstellungen zurückgesetzt wurde
- Ein Firmware-Update Geräte- oder Konfigurationsprobleme verursacht hat
- Gerätekopplungen, Programme oder Systemvariablen verloren gegangen sind
- Eine Migration auf eine neue CCU durchgeführt wird

### Wiederherstellung über Home Assistant

Die Home Assistant-Sicherung (`.tar`) wird aus dem Speicherort wiederhergestellt, der sie enthält (lokaler Speicher, Home Assistant Cloud, NAS, …); der CCU-Speicherort steuert nur die CCU-Systemsicherung (`.sbk`) bei. Zur Wiederherstellung:

1. Zu **Settings** -> **System** -> **Backups** navigieren
2. Die gewünschte Sicherung auswählen
3. Dem Home Assistant-Wiederherstellungsassistenten folgen, um die HA-Sicherung aus einem ihrer anderen Speicherorte wiederherzustellen
4. Die zugehörige CCU-Sicherung (`.sbk`-Datei) aus der Kopie nehmen, die vor der Wiederherstellung angelegt wurde, siehe die Warnung unten
5. Die CCU-Sicherung separat über das CCU-WebUI wiederherstellen (siehe unten)

!!! warning "CCU-Sicherungen kopieren, bevor Home Assistant wiederhergestellt wird"

    Das Sicherungsverzeichnis liegt im Konfigurationsverzeichnis, und eine Wiederherstellung ersetzt dieses Verzeichnis durch den Stand der Home Assistant-Sicherung. Home Assistant schreibt sein Archiv, **bevor** die CCU-Sicherung erstellt wird; das Archiv enthält die zugehörige CCU-Sicherung also nicht. Nach der Wiederherstellung fehlen diese und alle späteren CCU-Sicherungen in `<ha-config>/homematicip_local/backup/`. Die `.sbk`-Dateien daher vorher an einen anderen Ort kopieren.

Die Home Assistant-Wiederherstellung stellt die CCU **nicht** automatisch wieder her. Die CCU muss unabhängig über ihre `.sbk`-Datei wiederhergestellt werden.

### Wiederherstellung über das CCU-WebUI

1. Das CCU-WebUI im Browser öffnen (z. B. `http://<ccu-ip>`)
2. Zu **Einstellungen** -> **Sicherheit** -> **Systemsicherung** navigieren
3. Auf **Wiederherstellen** klicken und die `.sbk`-Datei aus dem Sicherungsverzeichnis auswählen
4. Die Wiederherstellung bestätigen und warten, bis die CCU neu gestartet ist
5. Nach dem Neustart die Homematic(IP) Local-Integration in Home Assistant neu starten

### Überprüfung nach der Wiederherstellung

Nach der Wiederherstellung überprüfen, ob das System korrekt funktioniert:

- Sicherstellen, dass alle Geräte in Home Assistant angezeigt werden und aktuelle Zustände aufweisen
- Bestätigen, dass Gerätekopplungen intakt sind (Geräte reagieren auf Befehle)
- Überprüfen, ob CCU-Programme und Systemvariablen im CCU-WebUI vorhanden sind
- Das Integrationsprotokoll auf Verbindungsfehler oder fehlende Geräte prüfen

### Wenn die Wiederherstellung fehlschlägt

- **CCU startet nach der Wiederherstellung nicht**: Einen Werksreset auf der CCU durchführen und dann die Wiederherstellung mit einer anderen `.sbk`-Datei erneut versuchen
- **Geräte fehlen nach der Wiederherstellung**: Die betroffenen Geräte erneut mit der CCU koppeln. Geräte-DataPoints erscheinen automatisch wieder in Home Assistant
- **Integration kann keine Verbindung herstellen**: Die Integration neu starten. Falls sich die CCU-IP-Adresse geändert hat, die Integrationskonfiguration unter **Settings** -> **Devices & Services** aktualisieren
- **Sicherungsdatei beschädigt**: Eine ältere `.sbk`-Datei aus dem Sicherungsverzeichnis verwenden. Regelmäßige Sicherungen (über den Backup Agent oder Automationen) stellen sicher, dass immer eine aktuelle, funktionierende Sicherung verfügbar ist
