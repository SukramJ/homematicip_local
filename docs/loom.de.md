---
translation_source: docs/loom.md
translation_date: 2026-12-31
translation_source_hash: 6fb558b0f68d
---

# openccu-loom-Backend (Beta)

Homematic(IP) Local for OpenCCU spricht über eines von zwei Backends mit deiner Homematic-Zentrale:

| Backend | Verbindet sich mit | Gedacht für |
| --- | --- | --- |
| **Direkte CCU-Verbindung** (aiohomematic) | der CCU selbst (XML-RPC, JSON-RPC) | CCU2/3, OpenCCU, Debmatic — der empfohlene Weg |
| **openccu-loom** (Beta) | einem [openccu-loom](https://sukramj.dev/openccu-loom/)-Daemon, der die CCU-Verbindung übernimmt | [OpenCCU Lite](https://github.com/hobbyquaker/openccu-lite) und alle, die den Daemon bereits betreiben |

!!! warning "Beta"
    Das openccu-loom-Backend läuft beim Entwickler seit Monaten produktiv, aber noch nicht in vielen unterschiedlichen Installationen. Probiere es zuerst auf einem Testsystem aus; Feedback ist ausdrücklich erwünscht. [openccu-loom stellt sich vor](loom_introduction.md) zeigt die Vorteile und für wen es sich lohnt. Die direkte CCU-Verbindung bleibt der empfohlene Weg. Jede Stelle in den Einrichtungsdialogen, die zum Loom-Backend führt, ist mit „Beta“ gekennzeichnet.

Mit openccu-loom verwaltet der Daemon die Schnittstellen, die Callbacks, die Systemvariablen-Marker und das Einlesen. Home Assistant braucht weder einen Callback-Port noch XML-RPC-Zugriff auf die CCU — es spricht über HTTP(S) und einen WebSocket mit dem Daemon.

---

## Einrichtung {#setting-up}

### Schritt 0: Backend wählen

**Einstellungen** → **Geräte & Dienste** → **Integration hinzufügen** → „Homematic(IP) Local for OpenCCU“ öffnet immer das Menü **Backend wählen**:

- **Direkt mit einer CCU verbinden (aiohomematic)** — weiter mit der [CCU-Einrichtung](homeassistant_integration.md#konfigurationsablauf).
- **Mit einem openccu-loom-Daemon verbinden (Beta)** — weiter unten.

Erkennungskarten überspringen dieses Menü: Eine per SSDP gefundene CCU führt direkt in die CCU-Einrichtung, ein per mDNS angekündigter Daemon direkt auf seine Anmeldeseite.

### Den Daemon finden

Nach der Wahl von openccu-loom sucht Home Assistant drei Sekunden lang im lokalen Netz nach Daemons:

- **Keiner gefunden** → das manuelle Formular (nächster Abschnitt).
- **Einer oder mehrere gefunden** → **Daemon auswählen**, eine Liste von Einträgen `<Name> (<Host>:<Port>)` plus **Manuelle Eingabe**.

Ein Daemon, der sich nicht per mDNS ankündigen kann — etwa wenn Home Assistant in einem Docker-Bridge-Netz läuft —, wird über das manuelle Formular eingerichtet.

### Manuelles Formular

| Feld | Vorgabe | Bedeutung |
| --- | --- | --- |
| **Name der Integrations-Instanz** | — | Name des Eintrags. Muss eindeutig sein. |
| **Daemon-Hostname/IP** | — | Der Host des Daemons — oder der openccu-lite-Box, auf der er läuft. |
| **Daemon-Port** | leer = 8119 | Über eine openccu-lite-Box nicht verwendet: Dort gilt der Port des Box-Webservers (443 mit TLS, 80 ohne). |
| **TLS verwenden (HTTPS/WSS)** | an | Siehe unten. |
| **TLS-Zertifikat prüfen** | an | Für ein selbstsigniertes Zertifikat ausschalten. |
| **Untergeräte-Entitäten erstellen** | an | Teilt Geräte mit mehreren Kanalgruppen in ein Hauptgerät mit Untergeräten auf. |

**HTTPS zuerst.** Beim Absenden fragt Home Assistant zwei Stellen gleichzeitig, welche Anmeldung sie annehmen: den Daemon auf seinem Port und den Webserver einer openccu-lite-Box auf demselben Host (443, ohne TLS 80). Die Antwort des Daemons hat Vorrang; die der Box zählt nur, wenn der Port des Daemons nicht geantwortet hat.

- **TLS verwenden an** → nur HTTPS wird versucht.
- **TLS verwenden aus** → erst HTTPS, dann unverschlüsseltes HTTP. Das Schema, das geantwortet hat, wird im Eintrag gespeichert.

Ab Werk spricht der Daemon unverschlüsseltes HTTP auf Port 8119. Bleibt **TLS verwenden** eingeschaltet, antwortet ein solcher Daemon nicht und das Formular meldet *Verbindung zur CCU … nicht möglich* — TLS ausschalten und erneut absenden. Ohne TLS verlangt die Anmeldeseite, **Diese Verbindung ohne Verschlüsselung verwenden** zu bestätigen; bis dahin wird kein Token gesendet und keine Kopplung gestartet.

Ein Zertifikat, dem Home Assistant nicht vertraut, führt nie zu unverschlüsseltem HTTP, und die Anfrage wird nicht ohne Prüfung wiederholt. Das Formular weist darauf hin; für ein selbstsigniertes Zertifikat des eigenen Systems **TLS-Zertifikat prüfen** ausschalten. Ein über seine Erkennungskarte eingerichteter oder aus der Netzwerksuche gewählter Daemon prüft das Zertifikat; schlägt das fehl, öffnet sich das manuelle Formular mit der eingetragenen Adresse. Danach lässt er sich unter **Konfigurieren → Daemon-Verbindung** ändern.

### Anmelden

Die nächste Seite — **Am OpenCCU-Loom-Daemon anmelden (Beta)** — zeigt nur die Anmeldewege, die der Daemon anbietet. Ein Daemon, der nicht sagt, was er anbietet (ältere Daemons), bekommt alle Felder, dazu den Schalter **Über eine openccu-lite-Box** — einschalten, wenn der Host eine Box ist. Ein Eintrag hält genau eine Anmeldeinformation.

| Weg | So geht's |
| --- | --- |
| **API-Bearer-Token** | Ein Token einfügen, das in der Weboberfläche des Daemons unter **Einstellungen → API-Tokens** angelegt wurde. |
| **Mit dem Daemon koppeln** | Haken setzen und absenden. Home Assistant zeigt einen sechsstelligen Code; ihn in der Weboberfläche des Daemons unter **Einstellungen → API-Tokens** eintippen. Die Anfrage läuft nach fünf Minuten ab. |
| **openccu-lite-Box-Token** | Nur wenn der Daemon auf einer openccu-lite-Box läuft (openccu-lite 1.0.0-dev.36 oder neuer). Ein API-Token der Box mit dem Scope `addon:openccu-loom` (oder Vollzugriff) einfügen, angelegt auf der Token-Seite der Box. |
| **Mit der Box koppeln** | Das Box-Token leer lassen. Home Assistant zeigt einen Code; der Administrator der Box vergleicht ihn auf der Statusseite der Box und bestätigt die Anfrage. Läuft nach fünf Minuten ab. |

Über eine openccu-lite-Box ist das Box-Token die **einzige** Anmeldeinformation: Der Host ist die Box, TLS bezieht sich auf den Webserver der Box, und das API-Token bleibt leer.

!!! info "Operator- und Admin-Tokens"
    Gekoppelte Tokens — vom Daemon wie von der Box — haben **Operator**-Rechte. Das reicht für die Gerätesteuerung. Eine CCU-Sicherung erstellen, ein Systemupdate installieren, den Cache leeren, eine Sitzung aufzeichnen und ein Gerät löschen erfordern ein **Admin**-Token. Bei einem Eintrag, der sich direkt mit dem Daemon verbindet: in der Weboberfläche des Daemons anlegen (**Einstellungen → API-Tokens**) und in den [Verbindungseinstellungen](#changing-the-connection) des Eintrags einfügen. Ein Eintrag über eine openccu-lite-Box hat kein Feld für ein API-Token — das Box-Token ist seine einzige Anmeldeinformation: auf der Token-Seite der Box ein Box-API-Token mit **Vollzugriff** anlegen und in den Verbindungseinstellungen als Box-Token des Eintrags einfügen. Ohne Admin-Rechte schlagen diese Aktionen mit einem entsprechenden Hinweis fehl; beim Löschen eines Geräts steht der Hinweis im Log von Home Assistant.

Nach der Anmeldung fragt Home Assistant den Daemon nach den CCUs, die er bedient.

### CCU auswählen

- **Eine CCU** → der Eintrag wird sofort angelegt.
- **Mehrere CCUs** → **CCU auswählen** listet sie als `<Name> (<Seriennummer>)`.

Der Eintrag ist an die **Seriennummer** der CCU gebunden:

- Diese CCU hat bereits einen openccu-loom-Eintrag → *Eintrag mit der Seriennummer … ist bereits konfiguriert*.
- Diese CCU hat bereits einen Eintrag mit direkter CCU-Verbindung → nach deiner Bestätigung wechselt der bestehende Eintrag das Backend an Ort und Stelle ([siehe unten](#switching-backends)).
- Sonst wird ein neuer Eintrag angelegt. Sein Titel ist der Instanzname aus dem manuellen Formular oder der CCU-Name, den der Daemon meldet; trägt schon ein anderer Eintrag diesen Namen, kommt eine Zahl hinzu.

---

## Automatische Erkennung

Ein Daemon kündigt sich per mDNS an (`_openccu-loom._tcp`). Home Assistant zeigt dann eine Erkennungskarte mit dem Titel `<Name>/<Host> (openccu-loom Beta)`; beim Öffnen zeigt sie Name und Adresse und wartet auf deine Bestätigung, denn eine solche Meldung kann jeder im Netzwerk senden. Erst dann fragt Home Assistant den Daemon, und die Anmeldeseite folgt.

Höchstens zehn gefundene Daemons warten gleichzeitig; weitere erscheinen, sobald du einige eingerichtet oder ignoriert hast.

Die Karte erscheint **nicht**, wenn jede CCU, die der Daemon ankündigt, schon einen openccu-loom-Eintrag hat. Eine CCU, die nur mit direkter CCU-Verbindung eingerichtet ist, lässt die Karte stehen — über diese Karte wechselt man sie zu openccu-loom.

### „OpenCCU-Loom umgezogen?“ {#openccu-loom-moved}

Ein Eintrag folgt einem Daemon nie von selbst an eine neue Adresse. Kündigt sich ein Daemon, der die CCU des Eintrags bedient, unter einem anderen Host oder Port an, erscheint eine Erkennungskarte `<Name>/<neuer Host> (openccu-loom Beta)` — sie sieht aus wie die Karte eines neuen Daemons. Beim Öffnen zeigt sie den Dialog **OpenCCU-Loom umgezogen?**:

> Ein Daemon für {serial} meldet sich unter {new}. Der Eintrag {name} spricht mit {old}.
> Stelle nur um, wenn du den Daemon selbst dorthin verlegt hast: Das Anmelde-Token des Eintrags wird an die neue Adresse gesendet.

Bestätigen übernimmt Host und Port und lädt den Eintrag neu. Hast du den Daemon nicht verlegt, die Karte ignorieren. Ein Eintrag, der die Installations-ID seines Daemons kennt, ignoriert Ankündigungen eines anderen Daemons für dieselbe CCU. Bedient dieser andere Daemon nur CCUs, die schon eingerichtet sind, erscheint für ihn gar keine Karte.

---

## Backend wechseln {#switching-backends}

Wird eine CCU eingerichtet, die schon mit dem **anderen** Backend konfiguriert ist, wechselt der bestehende Eintrag an Ort und Stelle. Der Dialog **Vorhandenen Eintrag umstellen?** zeigt vorher die alte und die neue Adresse; bis zur Bestätigung bleibt der Eintrag, wie er ist. Der Dialog endet mit *Backend für die bereits konfigurierte CCU gewechselt. Der bestehende Eintrag behält Einstellungen, Entitäten und Verlauf.*

| | Direkte CCU → openccu-loom | openccu-loom → direkte CCU |
| --- | --- | --- |
| **Wie** | Die openccu-loom-Einrichtung (manuelles Formular oder Erkennungskarte) für diese CCU durchlaufen | Die Einrichtung mit direkter CCU-Verbindung („Direkt mit einer CCU verbinden“) für diese CCU bis zum Ende durchlaufen |
| **Bleibt** | Eintrag, Instanzname, Geräte mit Bereichen und Automationen, Entitäten und Verlauf, erweiterte Einstellungen (eine vorhandene Untergeräte-Einstellung hat Vorrang vor dem Formular) | Eintrag, Instanzname, Geräte, Entitäten und Verlauf; erweiterte Einstellungen werden zusammengeführt, die Werte aus dieser Einrichtung haben Vorrang |
| **Entfällt** | CCU-Benutzername und -Passwort | Daemon-Token und Box-Token |
| **Du gibst ein** | Die Anmeldung am Daemon | CCU-Host, Benutzername, Passwort und die Schnittstellenauswahl |

Ein Eintrag hält immer nur die Anmeldedaten seines aktuellen Backends. Wer zurückwechselt, meldet sich an diesem Backend neu an.

---

## Einen Eintrag ändern

### Optionen

**Konfigurieren** bietet an einem openccu-loom-Eintrag:

| Menüpunkt | Inhalt |
| --- | --- |
| **Daemon-Verbindung** | Host, Port, TLS, Zertifikatsprüfung und die Anmeldeinformation des Eintrags — das Box-Token bei einem Eintrag über eine openccu-lite-Box, sonst das API-Token. Das Feld der Anmeldeinformation ist zuerst leer; bleibt es leer, gilt die gespeicherte weiter. Ein Wechsel zwischen Box und direkter Verbindung ist hier nicht möglich. |
| **Erweiterte Einstellungen** | Systembenachrichtigungen und Untergeräte — die übrigen erweiterten Optionen gehören dem Daemon. |
| **Zeitplan-Bearbeitung** | Nicht-Administratoren das Bearbeiten von Zeitplänen erlauben. |

### Verbindung ändern {#changing-the-connection}

**Daemon-Verbindung** in den Optionen und **Neu konfigurieren** am Eintrag nutzen dasselbe Formular. Bevor etwas gespeichert wird, verbindet sich Home Assistant mit den neuen Werten zum Daemon. Ein falscher Host, Port oder ein falsches Token wird im Formular mit *Verbindung zur CCU … nicht möglich* oder *Authentifizierung bei CCU … fehlgeschlagen* beantwortet (der Text spricht von der CCU, gemeint ist der Daemon); gespeichert wird erst, wenn der Daemon die Verbindung annimmt. Bedient der Daemon andere CCUs als die dieses Eintrags, fragt der Dialog **Andere CCU?** nach, bevor sich der Eintrag ändert. Diese Formulare nutzen den TLS-Schalter genau wie eingestellt — ein Ausweichen von HTTPS auf HTTP gibt es hier nicht.

### Erneut anmelden {#signing-in-again}

Lehnt der Daemon beim Start die Anmeldeinformation des Eintrags ab, startet Home Assistant eine **erneute Authentifizierung**:

- **Erneut am OpenCCU-Loom-Daemon anmelden** — ein neues API-Token einfügen oder erneut koppeln. Ein eingefügtes oder gekoppeltes Token wird vor dem Speichern am Daemon geprüft.
- **Mit der openccu-lite-Box koppeln** — für einen Eintrag über eine Box: absenden und den Administrator der Box die Anfrage bestätigen lassen.

---

## Funktionsmatrix {#feature-matrix}

Was der Daemon bietet, hängt vom System dahinter ab und bei einer openccu-lite-Box von den Scopes des Tokens. Die Tabelle wird aus dem Funktionskatalog von [openccu-data](https://github.com/sukramj/openccu-data) erzeugt; der Daemon meldet dieselben Zustände für sein eigenes System, und die Diagnosedaten eines Eintrags enthalten sie (`feature_overview`). Für die direkte Verbindung siehe die [Backend-Funktionsmatrix](homeassistant_integration.md#backend-funktionsmatrix).

--8<-- "includes/feature_matrix_loom_de.md"

## Unterschiede zur direkten CCU-Verbindung {#differences-from-the-direct-ccu-connection}

### Optionen nur bei direkter CCU-Verbindung

Der Daemon verwaltet Schnittstellen, Callbacks, Marker und das Einlesen; diese Optionen gibt es deshalb nur bei einem Eintrag mit direkter CCU-Verbindung:

- Callback-Host und -Port, Lauschen auf allen IPs
- MQTT (CUxD / CCU-Jack)
- Befehlswiederholungen und Befehlsdrosselung
- UN-IGNORE-Parameter
- Konfigurations-Panel deaktivieren
- letzte Lichthelligkeit wiederherstellen, Status von Rollladen-Gruppenkanälen
- optionale Einstellungen (experimentelle Funktionen)
- die Optionsseiten **Schnittstellenkonfiguration** und **Programme & Systemvariablen**

### Untergeräte

Untergeräte sind bei einem neuen openccu-loom-Eintrag standardmäßig **an**, bei einem neuen Eintrag mit direkter CCU-Verbindung **aus**.

### Alarmzentrale

Die Plattform `alarm_control_panel` gibt es nur beim openccu-loom-Backend. Alle Alarmzentralen des Daemons teilen sich ein Gerät, „OpenCCU-Loom Alarm“; jede Zentrale ist eine Entität daran und bekommt eine Schaltfläche zum Zurücksetzen der Bewegung.

### Gerätekonfigurations-Panel

Bei einem openccu-loom-Eintrag zeigt das [Konfigurations-Panel](features/config_panel.md) den **eigenen Geräte-Editor des Daemons** statt seiner eigenen Seiten für Geräte- und Kanalkonfiguration, Änderungsverlauf, Direktverknüpfungen und die Geräteliste der Zeitpläne; die Integration lehnt ihre eigenen Befehle für diese Seiten dort ab. Bei einem Daemon ohne Editor-Komponente bleibt der Editor für diesen Eintrag aus. Der Editor läuft in deinem Browser mit deinen Rechten, deshalb lädt ihn die Integration nur mit einer gültigen Signatur eines openccu-loom-Releases; dafür ist openccu-loom 0.131.0 oder neuer nötig.

Der Link **Besuchen** auf einer Geräteseite führt zum Gerät in der Weboberfläche des Daemons. Er nutzt die öffentliche Adresse, die der Daemon meldet; ohne sie wird er aus der Verbindungsadresse abgeleitet und kann hinter einem Proxy falsch sein.

### Systemvariablen und Programme ohne Hub

Auf openccu-lite ohne sein Logic-Add-on bedient der Daemon keinen Hub. Die Entitäten der Systemvariablen und Programme bleiben dann unter ihren Schlüsseln registriert, statt entfernt zu werden; sie werden wieder aufgenommen, sobald das Add-on läuft — bleiben sie nicht verfügbar, den Eintrag neu laden.

---

## Siehe auch

- [Fehlerbehebung: openccu-loom](troubleshooting/homeassistant_troubleshooting.md#o-openccu-loom-backend)
- [OpenCCU-Loom-Dokumentation](https://sukramj.dev/openccu-loom/)
- [Benutzerhandbuch](homeassistant_integration.md)
