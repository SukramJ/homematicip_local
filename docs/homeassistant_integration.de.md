---
translation_source: docs/homeassistant_integration.md
translation_date: 2027-01-01
translation_source_hash: a7fb3075781d
---

# Homematic(IP) Local for OpenCCU

Dies ist das umfassende Benutzerhandbuch für die **Homematic(IP) Local for OpenCCU** Home Assistant-Integration, die sich entweder direkt mit der CCU (über aiohomematic) oder über einen [openccu-loom](loom.md)-Daemon (Beta) verbindet.

## Schnellstart

- **Installation**: Über den Marketplace (empfohlen) oder manuell
- **Dokumentation**: Dieses Handbuch + [aiohomematic-Dokumentation](https://sukramj.dev/aiohomematic/de/)
- **Probleme**: [GitHub Issues](https://github.com/sukramj/homematicip_local/issues)
- **Diskussionen**: [GitHub Discussions](https://github.com/sukramj/homematicip_local/discussions)

## Auf einen Blick

- Lokale Home Assistant-Integration für Homematic(IP)-Zentralen (CCU2/3, OpenCCU, OpenCCU Lite, Debmatic)
- Keine Cloud erforderlich - vollständig lokale Kommunikation
- Zwei Backends: direkte CCU-Verbindung (XML-RPC für Steuerung und Push-Statusaktualisierungen, JSON-RPC für Namen und Räume) oder das [openccu-loom-Backend (Beta)](loom.md)
- Automatische Erkennung für CCU und kompatible Zentralen unterstützt
- Mindestanforderungen: Home Assistant 2026.11.0+

## Verwandte Integrationen

| Integration                                                                         | Anwendungsfall                             |
| ----------------------------------------------------------------------------------- | ------------------------------------------ |
| **Homematic(IP) Local for OpenCCU**                                                 | Lokale Steuerung über CCU/OpenCCU          |
| [Homematic(IP) Cloud](https://www.home-assistant.io/integrations/homematicip_cloud) | Cloud-Steuerung über Access Point          |
| [Homematic IP Local (HCU)](https://github.com/Ediminator/hacs-homematicip-hcu)      | Lokale Steuerung über HmIP-HCU1            |

---

## Installation

### Marketplace (empfohlen)

Ab Home Assistant 2026.11 den **Marketplace** von Home Assistant verwenden. In älteren Versionen gelten dieselben Schritte in [HACS](https://hacs.xyz).

1. In Home Assistant den **Marketplace** öffnen und die Integrationen durchsuchen
2. Nach "Homematic(IP) Local for OpenCCU" suchen und installieren
3. Home Assistant bei Aufforderung neu starten

### Manuelle Installation

1. `custom_components/homematicip_local` in das Home Assistant-Verzeichnis `config/custom_components` kopieren
2. Home Assistant neu starten

!!! warning "Manuelle Installation unterstützt keine automatischen Updates"

### Aktualisieren und zurück

Ab Version 2.8.0 kann direkt auf die aktuelle Version aktualisiert werden; Versionen dazwischen dürfen übersprungen
werden. Geräte, Entitäten und ihr Verlauf bleiben erhalten.

!!! warning "Der Weg zurück braucht ein Backup"

    Eine ältere Version kennt die Änderungen nicht, die eine neuere an den gespeicherten Daten vornimmt. Vor dem Update
    ein Home-Assistant-Backup anlegen. Für den Weg zurück dieses Backup wiederherstellen; nur die ältere Version zu
    installieren wird nicht unterstützt.

### Die CCU ist beim Start von Home Assistant aus

Es ist nichts zu tun. Die Integration verbindet sich von selbst, sobald die CCU erreichbar ist, egal wie lange das
dauert, und in der Zwischenzeit geht keine Entität verloren.

---

## Voraussetzungen

### Hardware

- CCU2/CCU3
- OpenCCU (ehemals RaspberryMatic)
- [OpenCCU Lite](https://github.com/hobbyquaker/openccu-lite) (CCU-Plattform ohne ReGaHSS; unterstützt über das [openccu-loom-Backend](loom.md))
- Debmatic
- Home Assistant OS/Supervised mit geeigneter App + Kommunikationsgerät

!!! note
    Diese Liste ist abschließend. Zentralen von Drittanbietern, die die CCU-Schnittstellen (XML-RPC, JSON-RPC, ReGa) nachbauen, werden nicht unterstützt, auch wenn sie zu funktionieren scheinen. Issues zu solchen Installationen werden ohne weitere Prüfung geschlossen.

**Minimale CCU-Firmware:**

- CCU2: 2.61.x
- CCU3: 3.61.x

### Backend-Funktionsmatrix {#backend-funktionsmatrix}

Was ein Backend bietet, hängt vom System dahinter ab und vom Weg, auf dem die Integration es erreicht. Die Tabellen werden aus dem Funktionskatalog von [openccu-data](https://github.com/sukramj/openccu-data) erzeugt, derselben Quelle, die die Integration zur Laufzeit liest: Die Diagnosedaten eines Eintrags enthalten die Übersicht seines eigenen Systems (`feature_overview`). **Lieferung** sagt, wie ein Wert zu Home Assistant kommt: vom System gepusht, von der Integration abgefragt oder bei Bedarf geholt.

**Direkte Verbindung** (aiohomematic):

--8<-- "includes/feature_matrix_direct_de.md"

Für Einträge mit dem openccu-loom-Backend siehe die [openccu-loom-Funktionsmatrix](loom.md#feature-matrix).

- **Backup erstellen** nutzt die Backup-Skriptfunktionen von OpenCCU; CCU2/CCU3 und ihre Klone stellen diese nicht bereit. Siehe [CCU-Sicherung](features/backup.de.md).
- **Prüfung auf Systemupdates** und **Systemupdate installieren** sind für die OpenCCU Home Assistant App deaktiviert, da der Supervisor App-Updates verwaltet.

### Firewall und Ports

Die folgenden Ports gelten für die direkte CCU-Verbindung. Ein openccu-loom-Eintrag braucht nur den Port des Daemons (Vorgabe 8119) oder, über eine openccu-lite-Box, deren Webserver (443/80).

| Schnittstelle   | Zweck                      | Standard-Port | TLS-Port |
| --------------- | -------------------------- | ------------- | -------- |
| BidCos-RF       | Klassische Funkgeräte      | 2001          | 42001    |
| HomematicIP     | HmIP Funk- und Drahtgeräte | 2010          | 42010    |
| BidCos-Wired    | Klassische Drahtgeräte     | 2000          | 42000    |
| Virtual Devices | Thermostatgruppen          | 9292          | 49292    |
| JSON-RPC        | Namen und Räume            | 80            | 443      |

!!! note "XML-RPC Callback"
Die Integration startet einen lokalen XML-RPC-Server innerhalb von Home Assistant. Die CCU muss in der Lage sein, sich für Statusaktualisierungen mit diesem Server zu verbinden.

    **Docker-Nutzer**: `network_mode: host` verwenden oder `callback_host` und `callback_port_xml_rpc` in den erweiterten Optionen konfigurieren.

!!! info "Wie Callbacks funktionieren"
Die CCU sendet Geräteereignisse (Tastendruck, Temperaturwechsel usw.) per XML-RPC Callbacks an Home Assistant. Dazu muss die CCU HA auf einem bestimmten Port erreichen können. Wenn diese Verbindung fehlschlägt (Firewall, Docker-Netzwerk, falsche IP), funktionieren Befehle an Geräte weiterhin, aber Statusaktualisierungen kommen nicht mehr an.

### Authentifizierung

- Die Authentifizierung wird **immer** an die Homematic-Zentrale weitergeleitet
- **Empfohlen**: Authentifizierung für die XML-RPC-Kommunikation auf der CCU aktivieren (Einstellungen → Systemsteuerung → Sicherheit → Authentifizierung)
- Das Konto **muss Administratorrechte** haben
- Erlaubte Passwortzeichen: `A-Z`, `a-z`, `0-9` und `.!$():;#-`

!!! warning "Sonderzeichen"
Zeichen wie `ÄäÖöÜüß` funktionieren im CCU WebUI, werden aber von XML-RPC-Servern **nicht unterstützt**.

---

## Konfiguration

### Integration hinzufügen

[Integration hinzufügen](https://my.home-assistant.io/redirect/config_flow_start?domain=homematicip_local){ .md-button .md-button--primary }

Oder manuell:

1. Zu **Einstellungen** → **Geräte & Dienste** navigieren
2. **Integration hinzufügen** klicken
3. Nach "Homematic(IP) Local for OpenCCU" suchen

### Konfigurationsablauf

```
Schritt 0: Backend wählen → Schritt 1: CCU-Verbindung → Zentralen-Erkennung → Schritt 2: TLS & Schnittstellen → Abschluss oder Erweiterte Konfiguration
```

#### Schritt 0: Backend wählen

Beim Hinzufügen der Integration öffnet sich immer das Menü **Backend wählen**:

- **Direkt mit einer CCU verbinden (aiohomematic)** — die folgenden Schritte.
- **Mit einem openccu-loom-Daemon verbinden (Beta)** — siehe [openccu-loom-Backend](loom.md#setting-up).

Eine per Erkennung gefundene CCU überspringt dieses Menü und beginnt bei Schritt 1.

#### Schritt 1: CCU-Verbindung

| Einstellung      | Beschreibung                                        | Beispiel          |
| ---------------- | --------------------------------------------------- | ----------------- |
| **Instanzname**  | Eindeutiger Bezeichner (Kleinbuchstaben, a-z, 0-9)  | `ccu3`            |
| **Host**         | CCU-Hostname oder IP-Adresse                        | `192.168.1.50`    |
| **Benutzername** | Admin-Benutzername (Groß-/Kleinschreibung beachten) | `Admin`           |
| **Passwort**     | Admin-Passwort (Groß-/Kleinschreibung beachten)     | `MySecurePass123` |

!!! warning "Instanzname"
Der Instanzname ist ein eindeutiger Bezeichner für die HA-Installation bei der Kommunikation mit der CCU.

    - Er hat **keinen Bezug** zum Hostnamen der CCU
    - Die **IP-Adresse der CCU** kann jederzeit geändert werden
    - Der **Instanzname darf nach der Einrichtung nicht geändert** werden (Entities werden neu erstellt, Verlauf geht verloren)

    **Beispiel**: Es gibt zwei Home Assistant-Instanzen (Produktion und Test), die mit derselben CCU verbunden sind. Jede benötigt einen eindeutigen Instanznamen, damit die CCU Ereignisse an die richtige Callback-URL weiterleiten kann. Wenn beide denselben Namen verwenden, empfängt nur eine Instanz Ereignisse -- die andere erscheint als getrennt.

#### Automatische Backend-Erkennung

Nach Eingabe der Zugangsdaten erkennt die Integration automatisch:

- Backend-Typ (CCU2, CCU3, OpenCCU, Debmatic)
- Verfügbare Schnittstellen (HmIP-RF, BidCos-RF, BidCos-Wired, Virtual Devices, CUxD, CCU-Jack)
- TLS-Konfiguration

Bevor Benutzername und Passwort gesendet werden, prüft Home Assistant, ob die CCU TLS anbietet. Wenn nicht, weist ein Dialog darauf hin und wartet auf die Bestätigung.

#### Schritt 2: TLS & Schnittstellen

| Einstellung          | Standard     | Beschreibung                                                     |
| -------------------- | ------------ | ---------------------------------------------------------------- |
| **TLS verwenden**    | Auto-erkannt | Ohne TLS wird das Passwort unverschlüsselt gesendet              |
| **TLS verifizieren** | Auto-erkannt | Nur mit gültigem (nicht selbst-signiertem) Zertifikat aktivieren |

**Schnittstellenauswahl:**

| Schnittstelle         | Aktivieren wenn...                           |
| --------------------- | -------------------------------------------- |
| HomematicIP (HmIP-RF) | HomematicIP Funk- oder Drahtgeräte vorhanden |
| Homematic (BidCos-RF) | Klassische Homematic Funkgeräte vorhanden    |
| BidCos-Wired          | Klassische Homematic Drahtgeräte vorhanden   |
| Heizungsgruppen       | Thermostatgruppen in der CCU konfiguriert    |
| CUxD                  | CUxD Add-on installiert                      |
| CCU-Jack              | CCU-Jack-Software installiert                |

---

## Erweiterte Optionen

Zugriff über **Erweiterte Optionen konfigurieren** während der Einrichtung oder **Konfigurieren** nach der Einrichtung.

### Callback-Einstellungen (Docker/Netzwerk)

| Einstellung                                   | Zweck                                                    |
| --------------------------------------------- | -------------------------------------------------------- |
| **Callback Host**                             | IP-Adresse, über die die CCU HA erreicht                 |
| **Callback Port (XML-RPC)**                   | Port für Statusaktualisierungen von der CCU              |
| **Auf allen Netzwerkschnittstellen lauschen** | Öffnet den Callback-Port in jedem Netzwerk dieses Geräts |

!!! warning "Auf allen Netzwerkschnittstellen lauschen"
    Der Callback-Port verlangt keine Anmeldung. Wer das einschaltet, sorgt dafür, dass der Port aus anderen Netzwerken nicht erreichbar ist, zum Beispiel mit einer Firewall.

!!! tip "Docker-Nutzer"
**Empfohlen**: `network_mode: host` verwenden

    **Alternative**: Callback Host auf die IP des Docker-Hosts setzen und Portweiterleitung konfigurieren

### Systemvariablen & Programme

| Einstellung                         | Standard | Beschreibung                                |
| ----------------------------------- | -------- | ------------------------------------------- |
| **Systemvariablen-Scan aktivieren** | `true`   | Systemvariablen von der CCU abrufen         |
| **Systemvariablen-Marker**          | Alle     | Filtern, welche Variablen importiert werden |
| **Programm-Scan aktivieren**        | `true`   | Programme von der CCU abrufen               |
| **Scan-Intervall**                  | 30s      | Abfrageintervall für Änderungen             |

**Marker:**

- **HAHM** - Erstellt beschreibbare Entities (Schalter, Auswahl, Nummer, Text)
- **MQTT** - Aktiviert Push-Updates über MQTT (erfordert CCU-Jack)
- **HX** - Benutzerdefinierter Marker für eigene Filterung
- **INTERNAL** - Schließt CCU-interne Variablen/Programme ein

### MQTT-Integration

| Einstellung         | Standard | Beschreibung                                                      |
| ------------------- | -------- | ----------------------------------------------------------------- |
| **MQTT aktivieren** | `false`  | Für CCU-Jack- und CUxD-Callback-Ereignisse aktivieren             |
| **MQTT-Präfix**     | _(leer)_ | MQTT-Präfix für die CCU-Jack-Bridge; jede CCU braucht ein eigenes |

### Geräteverhalten

| Einstellung                                     | Standard | Beschreibung                                            |
| ----------------------------------------------- | -------- | ------------------------------------------------------- |
| **Sub-Geräte aktivieren**                       | `false`  | Geräte mit mehreren Kanalgruppen aufteilen              |
| **Gruppenkanal für Abdeckungsstatus verwenden** | `true`   | Gruppenkanal für Abdeckungsposition verwenden           |
| **Letzte Helligkeit wiederherstellen**          | `false`  | Leuchten schalten mit letzter Helligkeit statt 100% ein |

### Befehlsdrosselung

Steuert die minimale Verzögerung zwischen aufeinanderfolgenden Gerätebefehlen, die über jede Funkschnittstelle gesendet werden. Dies gewährleistet einen reibungslosen Betrieb und hilft, Paketverluste zu vermeiden, insbesondere bei Massenoperationen wie Automatisierungen, die viele Geräte gleichzeitig steuern (z.B. "alle Lichter aus").

| Einstellung                      | Standard | Bereich     | Beschreibung                                                            |
| -------------------------------- | -------- | ----------- | ----------------------------------------------------------------------- |
| **Befehlsdrosselungs-Intervall** | `0.1`s   | 0.0 - 5.0 s | Minimale Pause zwischen aufeinanderfolgenden Befehlen pro Schnittstelle |

Bei einem positiven Wert werden ausgehende Befehle (`set_value`, `put_paramset`) ratenbegrenzt, sodass mindestens die konfigurierte Anzahl von Sekunden zwischen aufeinanderfolgenden Befehlen auf derselben Funkschnittstelle vergeht. Jede Schnittstelle (HmIP-RF, BidCos-RF usw.) hat eine eigene unabhängige Drosselung. Auf `0.0` setzen, um die Drosselung vollständig zu deaktivieren.

!!! tip "Wann die Drosselung erhöhen"
Falls Befehle gelegentlich verloren gehen, wenn viele Geräte gleichzeitig gesteuert werden (z.B. eine "Gute Nacht"-Szene), das Drosselungsintervall erhöhen. Ein Wert von `0.5`s ist ein guter Ausgangspunkt für die meisten Installationen.

!!! note "Funk-Duty-Cycle"
Jede Homematic-Funkschnittstelle hat ein gesetzliches Limit für die nutzbare Sendezeit (Duty Cycle). Das Senden vieler Befehle in schneller Folge kann dieses Limit vorübergehend erschöpfen, sodass die CCU weitere Befehle ablehnt, bis sich der Duty Cycle erholt hat. Die Drosselung verteilt Befehle über die Zeit, um dieses Limit nicht zu erreichen.

---

## Systemvariablen & Programme

### Entity-Typen nach Variablentyp

| CCU-Typ      | Standard-Entity      | Mit HAHM-Marker          |
| ------------ | -------------------- | ------------------------ |
| Zeichenkette | `sensor` (nur lesen) | `text` (bearbeitbar)     |
| Werteliste   | `sensor` (nur lesen) | `select` (Dropdown)      |
| Zahl         | `sensor` (nur lesen) | `number` (Schieberegler) |
| Logikwert    | `binary_sensor`      | `switch` (umschaltbar)   |
| Alarm        | `binary_sensor`      | `switch` (umschaltbar)   |

### Variablen beschreibbar machen

`HAHM` zum Beschreibungsfeld der Variable in der CCU hinzufügen:

1. In der CCU die Systemvariable bearbeiten
2. Im Feld "Beschreibung" `HAHM` (Großbuchstaben) eintragen
3. Speichern und die Integration in HA neu laden

### Filtern mit Markern

Ohne Marker werden alle Variablen als **deaktivierte** Entities importiert. Mit in den erweiterten Optionen konfigurierten Markern werden nur markierte Variablen als **aktivierte** Entities importiert.

---

## Geräteunterstützung

Geräte werden integriert, indem verfügbare Parameter automatisch erkannt und passende Entities erstellt werden. Für komplexe Geräte (Thermostate, Abdeckungen) bieten benutzerdefinierte Zuordnungen eine bessere Darstellung.

### Deaktivierte Entities

Viele Entities werden anfänglich **deaktiviert** erstellt. Bei Bedarf in den erweiterten Einstellungen der Entity aktivieren.

### Fehlende Geräteunterstützung

Wenn ein neues Gerätemodell keine passenden benutzerdefinierten Entities hat:

1. Sicherstellen, dass das Gerät in der CCU funktioniert
2. Bei [Homematic(IP) Local Issues](https://github.com/sukramj/homematicip_local/issues) melden
3. Geräteexport beifügen (die Action `homematicip_local.export_device_definition` verwenden)

---

## Geräte-Firmware-Updates {#device-firmware-updates}

Jedes Gerät, das die CCU als aktualisierbar meldet, erhält eine **Update**-Entity. Welche Backends das unterstützen, steht in der Backend-Feature-Matrix weiter oben.

### Was die Update-Entity anzeigt

| Feld                             | Geräte an HmIP-RF                                                                                                  | Geräte an BidCos-RF / BidCos-Wired                 |
| -------------------------------- | ------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------- |
| Installierte Version             | Von der CCU gemeldete Firmware-Version                                                                             | Von der CCU gemeldete Firmware-Version             |
| Neueste Version                  | Die verfügbare Firmware, aber nur in den Zuständen `READY_FOR_UPDATE`, `DO_UPDATE_PENDING` und `PERFORMING_UPDATE` | Die verfügbare Firmware, sobald die CCU eine nennt |
| In Bearbeitung                   | In den Zuständen `DO_UPDATE_PENDING` und `PERFORMING_UPDATE`                                                       | Wird nie angezeigt                                 |
| Attribut `firmware_update_state` | Der von der CCU gemeldete Firmware-Zustand                                                                         | Der von der CCU gemeldete Firmware-Zustand         |

In jedem anderen Zustand (zum Beispiel `NEW_FIRMWARE_AVAILABLE` oder `DELIVER_FIRMWARE_IMAGE`) meldet ein Gerät an HmIP-RF seine installierte Version als neueste Version. Home Assistant bietet dann noch kein Update an.

### Ein Update installieren

**Installieren** an der Update-Entity sendet den Installationsbefehl für dieses Gerät an die CCU. Derselbe Befehl steht als Schaltfläche **Aktualisieren** in der Firmware-Tabelle des [Gerätekonfigurations-Panels](features/config_panel.md#firmware) zur Verfügung.

### Wann der Status aktualisiert wird

Firmware-Daten gehören zur Gerätebeschreibung und sind kein Geräteparameter. Sie kommen deshalb nicht mit den regulären Wert-Ereignissen an; die Integration liest sie zu diesen Zeitpunkten erneut von der CCU:

| Auslöser                                           | Wann                                        | Geräte                                                                     |
| -------------------------------------------------- | ------------------------------------------- | -------------------------------------------------------------------------- |
| Update aus Home Assistant gestartet                | 10 Sekunden später, dann 60 Sekunden darauf | Das aktualisierte Gerät                                                    |
| Prüfung auf laufende Updates                       | Alle 5 Minuten                              | Geräte in `READY_FOR_UPDATE`, `DO_UPDATE_PENDING` oder `PERFORMING_UPDATE` |
| Prüfung auf Firmware in Übertragung                | Stündlich                                   | Geräte in `DELIVER_FIRMWARE_IMAGE` oder `LIVE_DELIVER_FIRMWARE_IMAGE`      |
| Allgemeine Prüfung                                 | Alle 6 Stunden                              | Alle aktualisierbaren Geräte                                               |
| CCU meldet eine Firmware-Änderung (`updateDevice`) | Bei Meldung                                 | Das gemeldete Gerät wird neu geladen                                       |
| Manuelle Aktualisierung                            | Bei Bedarf                                  | Siehe unten                                                                |

Die Intervalle sind fest und lassen sich in der Integration nicht einstellen.

Ein Update, das länger dauert als die beiden Abfragen nach dem Start, wird von der 5-Minuten-Prüfung erfasst. Bis dahin kann die Update-Entity das Update noch als ausstehend oder laufend anzeigen, obwohl das Gerät bereits fertig ist.

Sofort aktualisieren:

- [`homematicip_local.update_device_firmware_data`](features/homeassistant_actions.md#homematicip_localupdate_device_firmware_data) aufrufen (alle Geräte).
- `homeassistant.update_entity` für die Update-Entity aufrufen (nur dieses Gerät).
- Im [Gerätekonfigurations-Panel](features/config_panel.md#firmware) auf **Firmware-Daten aktualisieren** klicken.

---

## Neue Geräte hinzufügen (Pairing)

### Anlernmodus

Die Integration stellt Buttons bereit, um den Anlernmodus zu aktivieren:

- **Anlernmodus HmIP-RF aktivieren** - Für HomematicIP-Geräte
- **Anlernmodus BidCos-RF aktivieren** - Für klassische Homematic-Geräte

Dauer-Sensoren zeigen die verbleibende Anlernzeit an.

### Reparatur-Benachrichtigungsprozess

Beim Anlernen eines neuen Geräts:

1. **Gerät** mit der CCU koppeln (über die CCU-Oberfläche)
2. **(Empfohlen) Gerät** in der CCU mit einem aussagekräftigen Namen benennen
3. **HA-Reparaturen prüfen** - Einstellungen → System → Reparaturen
4. **Gerät bestätigen oder benennen** im Reparaturdialog
5. Gerät und Entities werden mit korrekten Namen erstellt

!!! tip "Benennungsstrategie"
Geräte zuerst in der CCU benennen. Die Integration verwendet CCU-Namen, und es entstehen saubere Entity-IDs wie `sensor.wohnzimmer_thermostat_temperatur` statt `sensor.vcu1234567_temperature`.

### Posteingangs-Sensor

Der **Posteingangs**-Sensor zeigt Geräte an, die im CCU-Posteingang warten.

---

## Tastengeräte & Ereignisse

### Warum keine Tasten-Entities?

Physische Tasten haben keinen persistenten Zustand. Tastendrucke werden als **Ereignisse** behandelt, nicht als Entities.

### Tasten in Automatisierungen verwenden

1. Eine Automation erstellen
2. Auslösertyp: **Device**
3. Das Tastengerät auswählen
4. Den Auslöser wählen: "Taste 1 gedrückt", "Taste 2 lang gedrückt" usw.

### Tastenereignisse aktivieren (HomematicIP)

Für HomematicIP-Fernbedienungen (WRC2, WRC6, SPDR, KRC4, HM-PBI-4-FM):

**Option A - Action:**

```yaml
action: homematicip_local.create_central_links
target:
  device_id: YOUR_DEVICE_ID
```

**Option B - CCU-Oberfläche:**

1. CCU → Einstellungen → Geräte
2. "+" neben der Fernbedienung klicken
3. Den Tastenkanal anklicken → "aktivieren"

**Zum Deaktivieren:** `homematicip_local.remove_central_links` verwenden

---

## Ereignisse

Die Integration löst auf dem Home Assistant-Event-Bus Ereignisse aus, auf die Automationen
triggern können:

| Ereignistyp                                      | Wird ausgelöst, wenn                                  |
| ------------------------------------------------ | ----------------------------------------------------- |
| `homematic.keypress`                             | eine Taste an einem Gerät gedrückt wird               |
| `homematic.impulse`                              | ein Gerät einen Impuls meldet                         |
| `homematic.device_error`                         | sich ein `ERROR*`- / `SENSOR_ERROR*`-Parameter ändert |
| `homematic.device_availability`                  | ein Gerät erreichbar oder unerreichbar wird           |
| `homematicip_local.optimistic_rollback`          | ein optimistisch gesetzter Wert zurückgenommen wurde  |
| `homematicip_local.central_state_changed`        | die Zentrale ihren Zustand ändert                     |
| `homematicip_local.interface_connection_changed` | sich eine Schnittstelle verbindet oder trennt         |

!!! note "Servicemeldungen sind keine Ereignisse"
CCU-Servicemeldungen wie `CONFIG_PENDING`, `UPDATE_PENDING` oder `STICKY_UNREACH` werden **nicht**
als Ereignis ausgeliefert. Dafür steht der Hub-Sensor `sensor.<instanz>_hub_service_messages`
bereit.

Die auslösenden Parameter und die vollständigen Nutzdaten aller Ereignisse sind in der
[Ereignis-Referenz](features/homeassistant_events.md) dokumentiert.

---

## Actions-Referenz

Siehe [Actions](features/homeassistant_actions.md) für die vollständige Action-Referenz einschließlich:

- Gerätewert-Operationen (`get_device_value`, `set_device_value`)
- Paramset-Operationen (`get_paramset`, `put_paramset`)
- Zeitplanverwaltung (`set_schedule`, `set_schedule_profile`, `copy_schedule`)
- Sirenensteuerung (`turn_on_siren`, `play_sound`)
- Systemvariablen (`get_variable_value`, `set_variable_value`)
- Und mehr...

---

## CUxD & CCU-Jack

### Kommunikationsmethoden

| Gerätetyp | Standard               | Mit MQTT           |
| --------- | ---------------------- | ------------------ |
| CUxD      | JSON-RPC-Polling (15s) | MQTT-Push (sofort) |
| CCU-Jack  | JSON-RPC-Polling (15s) | MQTT-Push (sofort) |

### MQTT einrichten

**Voraussetzungen:**

1. CCU-Jack auf der CCU installiert
2. HA mit MQTT-Broker verbunden
3. MQTT-Integration in HA konfiguriert

**Konfiguration:**

1. Erweiterte Optionen → MQTT aktivieren: `true`
2. MQTT-Präfix: _(für direkte Verbindung leer lassen)_

!!! note "Support-Richtlinie"
Abweichungen von CUxD/CCU-Jack gegenüber dem Verhalten der Original-Hardware werden **nicht als Fehler betrachtet**. Bei Bedarf HA-Templates zur Anpassung verwenden.

---

## Fehlerbehebung

### Schnell-Checkliste

| Prüfpunkt         | Vorgehensweise                                              |
| ----------------- | ----------------------------------------------------------- |
| HA-Logs geprüft   | Einstellungen → System → Logs → Filter: `homematicip_local` |
| Ports offen       | Mit Ping testen, Telnet auf Port 2010                       |
| CCU erreichbar    | CCU-Weboberfläche aufrufbar                                 |
| Admin-Benutzer    | Benutzer hat Administratorrechte                            |
| Gültiges Passwort | Nur erlaubte Zeichen verwendet                              |

### Docker-Probleme

| Problem                      | Lösung                                    |
| ---------------------------- | ----------------------------------------- |
| Keine Statusaktualisierungen | `callback_host` auf Docker-Host-IP setzen |
| Verbindung verweigert        | `network_mode: host` verwenden            |
| Konflikt mehrerer Instanzen  | Eindeutigen `instance_name` sicherstellen |

### Hilfe erhalten

1. Den [vollständigen Fehlerbehebungsleitfaden](troubleshooting/homeassistant_troubleshooting.md) lesen
2. Bestehende Issues in [Homematic(IP) Local](https://github.com/sukramj/homematicip_local/issues) und, für ältere Meldungen, in [aiohomematic](https://github.com/sukramj/aiohomematic/issues) durchsuchen
3. In den [Diskussionen](https://github.com/sukramj/homematicip_local/discussions) fragen
4. Ein Issue eröffnen mit: HA-Version, Integrationsversion, CCU-Typ/Firmware, Logs, Schritte zur Reproduktion

---

## Häufige Fragen

**F: Entity zeigt "unavailable"**

Die Entity ist möglicherweise deaktiviert. Zu Einstellungen → Entities navigieren → Entity suchen → Aktivieren.

**F: Entity zeigt „unbekannt“**

Die CCU hat noch keinen gültigen Wert dafür, zum Beispiel nach ihrem Neustart oder bei einem Batteriegerät, das sich seitdem nicht gemeldet hat. Mit der nächsten Meldung des Geräts zeigt die Entity den Wert.

**F: Was zeigt eine Entity nach einem Neustart von Home Assistant?**

Bis die CCU einen gültigen Wert liefert, zeigt die Entity ihren letzten bekannten Zustand; das Attribut `value_state` steht so lange auf `restored`. Dieser Zustand kann veraltet sein, auch bei Schlössern, Garagentoren, Kontakten, Meldern, Sirenen und Ventilen. In einer Automation, die darauf nicht reagieren darf, prüfen, ob `value_state` auf `valid` steht. Nach dem ersten gültigen Wert wird der alte Zustand nicht mehr verwendet.

**F: Tastendrucke lösen keine Automation aus**

HomematicIP-Tasten benötigen Central Links. Siehe [Tastenereignisse aktivieren](#tastenereignisse-aktivieren-homematicip).

**F: Neues Gerät zur CCU hinzugefügt, erscheint aber nicht in HA**

Unter **Einstellungen → System → Reparaturen** nach der Gerätebenachrichtigung schauen.

**F: Wie ändere ich einen Gerätenamen?**

| Ziel                    | Methode                                       |
| ----------------------- | --------------------------------------------- |
| Nur in HA ändern        | Einstellungen → Geräte → Name bearbeiten      |
| Von CCU synchronisieren | In CCU umbenennen → Integration neu laden     |
| Entity-ID auch ändern   | Gerät löschen → In CCU umbenennen → Neu laden |

**F: Meine CCU hat viele Systemvariablen, aber ich sehe nur wenige**

Systemvariablen werden als deaktivierte Entities importiert. In Einstellungen → Entities → Deaktivierte anzeigen aktivieren, oder Marker zur automatischen Aktivierung verwenden.

---

## Siehe auch

- [openccu-loom-Backend](loom.md)
- [Actions-Referenz](features/homeassistant_actions.md)
- [Gerätekonfigurations-Panel](features/config_panel.md)
- [Klima-Zeitprogramm-Karte](features/climate_schedule_card.md)
- [Zeitprogramm-Karte](features/schedule_card.md)
- [Status-Karten](features/status_cards.md)
- [Berechnete Klimasensoren](features/calculated_climate_sensors.md)
- [Benennungskonventionen](advanced/homeassistant_naming.md)
- [Fehlerbehebungsleitfaden](troubleshooting/homeassistant_troubleshooting.md)
