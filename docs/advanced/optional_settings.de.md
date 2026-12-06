---
translation_source: docs/user/advanced/optional_settings.md
translation_date: 2026-11-02
translation_source_hash: 2a5b9e312cf7
---

# Optionale Einstellungen (Experimentelle Funktionen)

## Übersicht

Optionale Einstellungen sind Feature-Flags, mit denen neue, experimentelle Implementierungen in der Homematic(IP) Local Integration getestet werden können. Diese Einstellungen werden über die Home Assistant Integrationsoptionen konfiguriert.

**Wichtig**: Dies sind experimentelle Funktionen. Sie sind standardmäßig nicht aktiviert und sollten nur eingeschaltet werden, wenn die Bereitschaft besteht, Feedback zu geben und mögliche Instabilität in Kauf zu nehmen.

**Aktueller Status**: Alle experimentellen Funktionen haben umfassende Unit- und Integrationstests bestanden. Sie wurden zudem von Entwicklern mit realer Hardware (CCU3, OpenCCU) getestet. Der nächste Schritt sind Feldtests durch Benutzer mit unterschiedlichen Setups, um die Kompatibilität über alle Umgebungen hinweg vor der allgemeinen Veröffentlichung sicherzustellen.

---

## Warum gibt es diese Einstellungen?

### Die Herausforderung

Die Homematic(IP) Local Integration unterstützt eine Vielzahl von Backend-Systemen:

- **CCU3/CCU2** - Originale eQ-3 Homematic-Zentralen
- **OpenCCU** - Community-basierte CCU für Raspberry Pi und andere Plattformen
- **Homegear** - Open-Source Homematic-Backend
- **CCU-Jack** - JSON-RPC-Bridge für CCU
- **debmatic** - Homematic auf Debian-basierten Systemen

Jedes dieser Systeme weist subtile Verhaltensunterschiede auf. Wenn neue, verbesserte Implementierungen von Kernkomponenten entwickelt werden, kann der bestehende Code nicht einfach über Nacht ersetzt werden - dies würde riskieren, Systeme für Tausende von Benutzern zu beeinträchtigen.

### Die Lösung: Opt-In-Tests

Anstatt neuen Code für alle zu erzwingen, werden Feature-Flags verwendet:

1. **Eigene Entscheidung**, ob die neue Implementierung ausprobiert wird
2. **Alter und neuer Code existieren** nebeneinander
3. **Einfaches Zurücksetzen** - die Einstellung einfach deaktivieren, wenn etwas schiefgeht
4. **Das Feedback** hilft, Probleme vor der allgemeinen Veröffentlichung zu identifizieren

Dieser Ansatz ermöglicht es, neue Architekturen gründlich in realen Umgebungen zu testen, bevor sie für alle zum Standard werden.

---

## Zugriff auf optionale Einstellungen

Um experimentelle Funktionen zu aktivieren oder zu deaktivieren:

1. **Einstellungen** -> **Geräte & Dienste** öffnen
2. **Homematic(IP) Local** suchen und anklicken
3. Auf **Konfigurieren** klicken
4. Zur Konfigurationsseite **Erweitert** navigieren
5. Den Abschnitt **Optionale Einstellungen** suchen
6. Die gewünschten Einstellungen aktivieren
7. Home Assistant neu starten, damit die Änderungen wirksam werden

---

## Verfügbare Einstellungen

### Experimentelle Funktionen

#### SYSVAR_VALUE_CHANGE

Empfängt Werte von Systemvariablen von der CCU, sobald sie sich ändern, über die
JSON-RPC-Long-Polling-API der CCU (`ValueChange.subscribe`, `ValueChange.poll`,
`ValueChange.getValues`, `ValueChange.unsubscribe`). Ohne die Einstellung erscheint ein
geänderter Wert erst mit dem nächsten periodischen Systemvariablen-Scan (standardmäßig alle 30 s).

- **Backend:** benötigt eine CCU, deren `system.listMethods` alle vier `ValueChange.*`-Methoden
  aufführt. Stand 2026-12-04 sind sie nur in OpenCCU-Nightly-Builds enthalten
  (ReGaHss R1.00.0388.0279), in keinem OpenCCU-Release; andere Backends wurden nicht geprüft.
  Fehlt eine Methode, wird einmal eine INFO-Meldung geloggt und Systemvariablen werden nur
  durch den periodischen Scan gelesen, genau wie ohne die Einstellung.
- **Voraussetzungen:** der Systemvariablen-Scan muss aktiviert sein, und mindestens eine
  Schnittstelle muss den XML-RPC-Callback nutzen (z. B. HmIP-RF oder BidCos-RF); eine
  Installation nur mit CUxD oder CCU-Jack startet die Funktion nicht.
- **Umfang:** nur Werte bestehender Systemvariablen. Gerätedatenpunkte und Programme sind
  nicht betroffen. Neue, umbenannte und gelöschte Systemvariablen findet weiterhin der
  periodische Scan, der weiterläuft (standardmäßig alle 30 s); ein Wert einer unbekannten Systemvariable
  löst einen zusätzlichen Scan aus (höchstens einen alle 10 s).
- **Client-Limit:** eine CCU bedient insgesamt höchstens 16 ValueChange-Clients (gemessen mit ReGaHss R1.00.0388.0279), über alle
  Sitzungen und Anwendungen hinweg. Ist keiner frei, wird eine WARNING geloggt und der
  nächste Versuch folgt nach 300 s; solange hält der periodische Scan die Werte aktuell.
- **Fehler:** eine fehlgeschlagene Abfrage loggt eine WARNING pro Störungsphase und wird
  nach 5 s wiederholt, mit Verdopplung bis 300 s; nach der ersten erfolgreichen Abfrage folgt eine INFO-Meldung. Nach jedem Fehler werden alle Werte einmal neu gelesen, sodass
  sie wieder aktuell sind.
- **Nach einem CCU-Firmware-Update:** die Liste der unterstützten Methoden wird einmal pro
  Start gelesen. Nach dem Update der CCU die Integration neu laden, damit neu hinzugekommene
  Methoden erkannt werden.
- **Experimentelle API:** die CCU-API ist noch in keinem Release enthalten und kann sich
  noch ändern.

### Entwickler-/Debugging-Einstellungen

Die folgenden Einstellungen sind **nicht für normale Benutzer gedacht**. Sie dienen ausschließlich zu Debugging-Zwecken und sollten nur aktiviert werden, wenn ein Entwickler dies zur Diagnose eines Problems ausdrücklich anfordert.

| Einstellung                     | Zweck                                                                   |
| ------------------------------- | ----------------------------------------------------------------------- |
| **SR_RECORD_SYSTEM_INIT**       | Zeichnet die gesamte Kommunikation während des Starts für Debugging auf |
| **SR_DISABLE_RANDOMIZE_OUTPUT** | Macht aufgezeichnete Daten deterministisch für die Testerstellung       |

**Diese Einstellungen nicht aktivieren, es sei denn, ein Entwickler fordert dazu auf.** Sie erzeugen zusätzliche Daten, können die Leistung beeinträchtigen und bieten im Normalbetrieb keinen Vorteil.

---

## Wer sollte diese Einstellungen verwenden?

| Wenn man...                                                            | Empfehlung                                     |
| ---------------------------------------------------------------------- | ---------------------------------------------- |
| Ein normaler Benutzer ist, der einfach möchte, dass alles funktioniert | Alle Einstellungen auf Standard belassen       |
| Neugierig auf neue Funktionen ist, aber Stabilität benötigt            | Auf die allgemeine Veröffentlichung warten     |
| Bereit ist zu testen und Probleme zu melden                            | Eine Einstellung nach der anderen ausprobieren |
| Ein spezifisches Problem hat, das ein Entwickler debuggen möchte       | Nur die angeforderte Einstellung aktivieren    |

---

## Feedback geben

Beim Testen einer experimentellen Funktion ist das Feedback unschätzbar wertvoll. Folgende Informationen sind am hilfreichsten:

**[Warum sind Diagnosen und Protokolle so wichtig?](https://sukramj.dev/aiohomematic/de/contributor/testing/debug_data_importance/)** - Detaillierte Erklärung, welche Daten benötigt werden und warum.

### Was funktioniert hat

- "Interface Client funktioniert einwandfrei mit OpenCCU 3.x"

### Was nicht funktioniert hat

Bitte Folgendes angeben:

1. **Welche Einstellung** aktiviert wurde
2. **Der Backend-Typ** (CCU3, OpenCCU, Homegear usw.)
3. **Was passiert ist** (Fehlermeldungen, unerwartetes Verhalten)
4. **Home Assistant-Protokolle** mit aktivierter Debug-Protokollierung (siehe unten)

### Debug-Protokollierung aktivieren

**Option 1: Über die Home Assistant UI**

1. **Einstellungen** -> **Geräte & Dienste** öffnen
2. **Homematic(IP) Local** suchen und anklicken
3. Auf **Debug-Protokollierung aktivieren** klicken
4. Das Problem reproduzieren
5. Auf **Debug-Protokollierung deaktivieren** klicken - die Protokolldatei wird automatisch heruntergeladen

**Option 2: Über configuration.yaml**

```yaml
logger:
  logs:
    aiohomematic: debug
```

Nach dem Hinzufügen Home Assistant neu starten und die Protokolle unter **Einstellungen** -> **System** -> **Protokolle** prüfen.

### Wo melden

- **GitHub Issues**: https://github.com/sukramj/homematicip_local/issues
- Beim Melden den Tag `experimental-feature` verwenden

---

## Risiken und Empfehlungen

### Vor dem Aktivieren einer experimentellen Einstellung

1. **Eine Sicherung** der CCU erstellen
2. **Die aktuelle Konfiguration notieren**, für den Fall einer notwendigen Rücksetzung
3. **Debug-Protokollierung aktivieren**, damit Daten verfügbar sind, falls etwas schiefgeht

### Nach dem Aktivieren

1. **Home Assistant neu starten**, damit die Einstellung wirksam wird
2. **Die Geräte testen** - prüfen, ob Schalter, Sensoren, Thermostate korrekt reagieren
3. **24-48 Stunden überwachen**, bevor die Einstellung als stabil betrachtet wird

### Wenn etwas schiefgeht

1. **Die experimentelle Einstellung deaktivieren** in den Integrationsoptionen
2. **Home Assistant neu starten**
3. **Das Problem melden** mit den Protokollen

Der Vorteil von Feature-Flags ist, dass das Zurücksetzen immer nur einen Klick entfernt ist.

---

## Fahrplan

| Einstellung                      | Aktueller Status    | Zukunft                                                 |
| -------------------------------- | ------------------- | ------------------------------------------------------- |
| Interface Client                 | Test                | Wird zum Standard, wenn die Tests erfolgreich verlaufen |
| Debugging-Einstellungen (SR\_\*) | Entwicklerwerkzeuge | Bleiben dauerhaft Opt-in                                |

Sobald eine experimentelle Funktion über verschiedene Backend-Typen hinweg gründlich getestet wurde und positives Feedback erhält, wird sie zur Standardimplementierung befördert. Zu diesem Zeitpunkt wird die alte Implementierung als veraltet markiert und schließlich entfernt.

---

## Zusammenfassung

- **Experimentelle Einstellungen** ermöglichen eine Vorschau auf kommende Verbesserungen
- **Das Feedback** beeinflusst direkt, ob Funktionen veröffentlicht werden
- **Einfaches Zurücksetzen**, wenn etwas schiefgeht
- **Nicht für jeden** - nur aktivieren, wenn die Bereitschaft besteht, Probleme zu melden
- **Debugging-Einstellungen** sind Entwicklerwerkzeuge, keine Benutzerfunktionen

Vielen Dank für die Mithilfe bei der Verbesserung von Homematic(IP) Local!
