---
translation_source: docs/loom_introduction.md
translation_date: 2026-12-24
translation_source_hash: e4baf6ad5b6f
---

# openccu-loom stellt sich vor (Beta)

[openccu-loom](https://sukramj.dev/openccu-loom/de/) ist ein Dienst (Daemon), der zwischen deiner Homematic-Zentrale und dem Rest deines Smart Homes sitzt. Er hält die Verbindung zur CCU, kennt deine Geräte und reicht sie weiter: über diese Integration an Home Assistant und auf Wunsch an MQTT, Matter und andere Systeme. Er läuft lokal, ohne Cloud.

```mermaid
flowchart LR
    CCU["CCU / OpenCCU / OpenCCU Lite"] <--> LOOM["openccu-loom"]
    LOOM <--> HA["Home Assistant<br/>Homematic(IP) Local"]
    LOOM <--> UI["Weboberfläche"]
    LOOM <-.optional.-> MORE["MQTT · Matter · InfluxDB<br/>Webhooks · MCP"]
```

Die direkte CCU-Verbindung bleibt erhalten. openccu-loom ist ein zweites Backend, das du je CCU wählst.

!!! warning "Beta: zuerst auf einem Testsystem ausprobieren"
    Beim Entwickler läuft openccu-loom seit Monaten produktiv. In vielen unterschiedlichen Installationen hat es sich aber noch nicht bewährt. Beginne deshalb auf einem Testsystem und erstelle vorher ein CCU-Backup: Der Daemon kann deine CCU auch verändern, zum Beispiel Geräte anlernen oder löschen. Für CCU2/3, OpenCCU und Debmatic bleibt die direkte CCU-Verbindung der empfohlene Weg.

    **Feedback ist ausdrücklich erwünscht**, auch wenn einfach alles funktioniert: [schreib uns in der Diskussion](https://github.com/SukramJ/homematicip_local/discussions/1489).

## Deine Vorteile

### In Home Assistant

| Vorteil | Direkte CCU-Verbindung | Mit openccu-loom |
| --- | --- | --- |
| **CUxD-Werte kommen sofort an** | Abfrage alle 15 Sekunden; schneller nur über CCU-Jack und einen MQTT-Broker | CUxD meldet sie direkt an den eigenen Callback des Daemons. Ohne MQTT-Broker, ohne CCU-Jack |
| **Kein Callback-Port in Home Assistant** | Die CCU muss Home Assistant erreichen können | Home Assistant baut nur ausgehende Verbindungen zum Daemon auf; das hilft bei Docker und getrennten Netzen |
| **Neustarts von Home Assistant berühren die CCU-Verbindung nicht** | Jeder Neustart baut die Verbindung neu auf | Der Daemon hält sie |
| **OpenCCU Lite** | Nicht unterstützt | Unterstützt |
| **Alarmsystem** | — | Das lokale Alarmsystem des Daemons erscheint als Alarmzentrale, sobald du im Daemon Alarmbereiche eingerichtet hast |
| **„Zuletzt gesehen“ je Gerät** | — | Ein Zeitstempel-Sensor (standardmäßig deaktiviert), der Neustarts übersteht |

### Über Home Assistant hinaus

- **Eine Weboberfläche** zum Anlernen, für Gerätekonfiguration, Direktverknüpfungen, Heizungsgruppen, Firmware und mehr. Auch das Konfigurations-Panel der Integration zeigt den Geräte-Editor des Daemons.
- **Mehrere CCUs** in einem Daemon. In Home Assistant hat jede CCU ihren eigenen Eintrag.
- **Optionale Ausgänge**, alle standardmäßig ausgeschaltet: MQTT, Weiterleitung von Messwerten an InfluxDB, Webhooks, ein MCP-Server für KI-Assistenten und eine Matter-Bridge. Die Matter-Bridge ist noch im Alpha-Stadium.

## Ist es etwas für dich?

**openccu-loom lohnt sich, wenn du**

- **OpenCCU Lite** nutzt (nur so lässt es sich anbinden),
- **CUxD** nutzt und dessen Werte ohne Verzögerung und ohne Zusatzsoftware haben möchtest,
- Home Assistant dort betreibst, wo die CCU es nicht erreicht, zum Beispiel in einem Docker-Bridge-Netzwerk,
- **mehrere CCUs** betreibst,
- ein lokales **Alarmsystem** mit deinen Homematic-Sensoren möchtest,
- deine Geräte auch außerhalb von Home Assistant nutzen möchtest.

**Bleib bei der direkten CCU-Verbindung, wenn du**

- eine CCU hast, nur Home Assistant nutzt und damit zufrieden bist,
- Geräte über **CCU-Jack** nutzt: openccu-loom unterstützt CCU-Jack nicht,
- keinen weiteren Dienst betreiben möchtest.

## Was du beachten solltest

- **Ein Dienst mehr.** Er muss installiert und aktualisiert werden. Fällt der Daemon aus, hat Home Assistant keine Verbindung zu deinen Homematic-Geräten.
- **Die Callback-Ports braucht nun der Daemon.** Die CCU muss ihn auf Port 8120 erreichen, für CUxD zusätzlich auf 8129. Für OpenCCU Lite gilt das nicht. Läuft der Daemon auf der CCU selbst, muss kein Callback-Port geöffnet werden; Home Assistant muss den Daemon aber auf Port 8119 erreichen.
- **CUxD muss eingeschaltet werden**, und zwar im Daemon bei den Schnittstellen der CCU; es wird nicht automatisch ausgewählt. Mit OpenCCU Lite steht CUxD nicht zur Verfügung.
- **Einige Optionen gehören dem Daemon** und entfallen in den Optionen der Integration. Siehe [Unterschiede zur direkten CCU-Verbindung](loom.md#differences-from-the-direct-ccu-connection).
- **Schalte im Daemon nicht zusätzlich MQTT-Discovery ein.** Sonst erscheint jedes Gerät doppelt in Home Assistant.

## Loslegen

### 1. Daemon installieren

**Empfohlen: als Add-on direkt auf der CCU installieren** (OpenCCU oder OpenCCU Lite), auch wenn es eine Home-Assistant-App gibt:

- Der Verkehr zwischen CCU und Daemon bleibt auf der CCU. Kein Callback-Port muss über das Netzwerk erreichbar sein.
- Updates und Neustarts von Home Assistant oder dessen Rechner betreffen weder den Daemon noch sein Alarmsystem.
- Auf OpenCCU meldest du dich an der Weboberfläche mit deinem CCU-Konto an, und das Add-on kann sich selbst aktualisieren.

Die anderen Wege sind für Fälle gedacht, in denen das nicht geht, zum Beispiel mit einer CCU2 oder CCU3, oder wenn ein Daemon mehrere CCUs bedient. [Mehr zu Gründen und Ausnahmen](https://sukramj.dev/openccu-loom/de/user/home-assistant/#recommended-run-the-daemon-on-the-ccu).

| Wo | Geeignet für |
| --- | --- |
| **Auf OpenCCU**, als Add-on (empfohlen) | 64-Bit-Systeme (aarch64, x86-64). Nicht auf CCU2, CCU3 oder 32-Bit-Raspberry-Pi |
| **Auf OpenCCU Lite**, als Add-on (empfohlen) | Siehe [openccu-lite anbinden](https://sukramj.dev/openccu-loom/de/admin/openccu-lite/) |
| **Als Home-Assistant-App** (früher Add-on) | Derzeit nur amd64 (x86-64), nicht Raspberry Pi oder andere ARM-Geräte |
| **Als Docker-Container** | Derzeit nur amd64 (x86-64) |
| **Als Programm** auf einem Linux-Rechner | amd64 und arm64, aus den [Releases](https://github.com/SukramJ/openccu-loom/releases) |

Ein Daemon auf einem anderen Rechner kann sich auch mit einer CCU2 oder CCU3 verbinden. Die Schritte stehen unter [Erste Schritte](https://sukramj.dev/openccu-loom/de/getting-started/).

### 2. Auf einem Testsystem ausprobieren

Richte ein zweites Home Assistant ein und verbinde es mit dem Daemon. Die CCU bedient den Daemon und dein produktives, direkt verbundenes Home Assistant gleichzeitig. Beide arbeiten mit denselben echten Geräten: Was du auf dem Testsystem schaltest oder änderst, passiert wirklich.

### 3. Home Assistant verbinden

Füge die Integration hinzu, wähle die Verbindung zu einem openccu-loom-Daemon (Beta) und melde dich an. [openccu-loom-Backend](loom.md#setting-up) erklärt jeden Schritt.

Ist die CCU in diesem Home Assistant bereits eingerichtet, **wechselt der vorhandene Eintrag das Backend**: Geräte, Entitäten, Verlauf, Bereiche und Automationen bleiben erhalten. Genauso kannst du [zurückwechseln](loom.md#switching-backends); dann gibst du die Zugangsdaten der CCU erneut ein.

## Dein Feedback

Am meisten helfen openccu-loom jetzt Rückmeldungen aus anderen Installationen. Schreib bitte in die [Diskussion](https://github.com/SukramJ/homematicip_local/discussions/1489):

- deine Zentrale und ihre Firmware-Version,
- wo der Daemon läuft, und die Versionen von openccu-loom und der Integration,
- welche Schnittstellen du nutzt (HmIP, BidCos, CUxD …) und ungefähr wie viele Geräte,
- was gut läuft, was nicht und was dir fehlt.

Einen reproduzierbaren Fehler melde bitte als [Issue](https://github.com/SukramJ/homematicip_local/issues) mit angehängter Diagnosedatei.

## Weiterführende Links

Die Dokumentation von openccu-loom selbst (Links zu `sukramj.dev/openccu-loom`) gibt es derzeit nur auf Englisch.

| Thema | Seite |
| --- | --- |
| Einrichtung, Anmeldung, Backend-Wechsel | [openccu-loom-Backend](loom.md) |
| Was mit welcher Zentrale geht | [Funktionsmatrix](loom.md#feature-matrix) |
| Probleme mit der Verbindung | [Fehlerbehebung: openccu-loom](troubleshooting/homeassistant_troubleshooting.md#o-openccu-loom-backend) |
| Daemon installieren | [Erste Schritte](https://sukramj.dev/openccu-loom/de/getting-started/) |
| Kombinationen mit Home Assistant | [Den passenden Weg wählen](https://sukramj.dev/openccu-loom/de/user/home-assistant/) |
| Weboberfläche | [Die Weboberfläche nutzen](https://sukramj.dev/openccu-loom/de/user/web-ui/) |
| Alarmsystem | [Handbuch zum Alarmsystem](https://sukramj.dev/openccu-loom/de/alarm-user-guide/) |
| Mehrere CCUs | [Betrieb mit mehreren CCUs](https://sukramj.dev/openccu-loom/de/user/multi-ccu/) |
| OpenCCU Lite | [openccu-lite anbinden](https://sukramj.dev/openccu-loom/de/admin/openccu-lite/) · [Umzug auf openccu-lite](https://sukramj.dev/openccu-loom/de/user/moving-to-openccu-lite/) |
| Matter (Alpha) | [Matter-Bridge](https://sukramj.dev/openccu-loom/de/user/matter/) |
| Probleme mit dem Daemon | [Fehlerbehebung](https://sukramj.dev/openccu-loom/de/admin/troubleshooting/) |
| Quellcode und Releases | [GitHub](https://github.com/SukramJ/openccu-loom) |
