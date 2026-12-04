<p align="center"><img src="assets/reef-studio-logo.png" width="180" alt="AiPai Studio"></p>

# AiPai Studio

Unter **Lampen-Updates** lassen sich die beim Hersteller hinterlegte Version und die neueste Modellversion manuell je Lampe prüfen. Die tatsächlich installierte Version ist bisher nicht lokal belegbar. Die Installation bleibt wegen fehlender Firmware-Authentifizierung und Erfolgskontrolle gesperrt. [Umfang und Grenzen der Firmwareübersicht](docs/lamp-firmware.md).

Die A8-SE-Tastenbeleuchtung lässt sich lokal über den HA-Schalter **Tastenbeleuchtung** oder im Studio unter **Kanalpegel → Tastenbeleuchtung ein/aus** bedienen, auch für Gruppen. [Details, Befehlsnachweis und Grenzen](docs/pilotlamp.md).

### Diagnose bei abweichenden Lichtzeiten

Im Studio unter **Diagnose → Diagnose herunterladen** wird eine JSON-Datei mit allen Lampen, gespeicherten Programmen, Lampenuhr, Zeitzone, nativen Schaltzeiten und Ereignissen gespeichert. Der Download funktioniert auch ohne Zwischenablage. Der Verlauf beginnt beim Laden der Integration bzw. beim Bridge-Neustart; vor einem Neustart exportieren. Die Datei enthält Lampennamen und Seriennummern und ist für die persönliche Fehlersuche bestimmt. Home Assistants native Diagnosedatei enthält ebenfalls Studio-Zustand und Ereignisse.

Nach dem Update ein Tagesprogramm bzw. eine Gruppe erneut mit **Auf Lampe speichern & aktivieren** übertragen. Die Hersteller-App belegt, dass `00–00` den separaten Ein-/Ausschalt-Timer deaktiviert; der zuvor verwendete Endwert 23 war eine echte Abschaltung um 23 Uhr. AiPai Studio speichert jetzt die vollständige, über Mitternacht laufende Kurve, deaktiviert den Zusatz-Timer und prüft Kurve, Timer und Uhr durch Rücklesen. Stundenkurven können minutengenau geplante Knicke nur angenähert wiedergeben; die Live-Vorschau nutzt das Originalprofil. [APK-Protokollerkenntnisse](docs/apk-protocol-findings.md).

Lokale Home-Assistant-Integration für AIPAI Aquarium-LEDs, einschließlich A7,
A8SE, A8SE II MAX und verwandter Doseen-Controller. AiPai Studio steuert die
Lampen direkt im lokalen Netzwerk über ihre HTTP-Schnittstelle.

> Dieses Projekt ist ein unabhängiges, MIT-lizenziertes Derivat von
> [`markosharknz1/ha-aipai-light`](https://github.com/markosharknz1/ha-aipai-light).
> Es ist weder mit AIPAI noch mit Doseen verbunden.

## Funktionen

**[AIPAI Reef Bridge für ESP32](reef-bridge/README.md)** – experimentelle Standalone-Firmware mit demselben AiPai-Studio-Editor, Bibliotheken und Gruppen für bis zu zwölf Lampen (für schnelle Gruppen-Vorschauen bis acht empfohlen). Für 30+ Lampen werden mehrere Bridges empfohlen. USB-/Browser-Installer für macOS und Windows sowie optionale Home-Assistant-Anbindung mit lokalem Fallback. Beide Varianten verwenden eine gemeinsame Oberfläche; CI prüft zusammengehörige Versionen. Bibliotheksdaten zwischen HA und Bridge werden nicht automatisch abgeglichen.

Reef Bridge 0.15.2 wird von AiPai Studio 0.30.1 im selben Netz automatisch erkannt und als Home-Assistant-Gerät inklusive Direktlink zum Bridge-Webinterface angeboten.

Eine konkrete Planung für 1–36 Lampen steht unter [Reef Bridge: Größe und Skalierung](docs/reef-bridge-scaling.md).

- AiPai Studio als native Home-Assistant-Seitenleiste
- Mehrere Tagesprogramme mit jeweils 2–48 Stützpunkten
- Ausfallsichere Tagesprogramme im persistenten 24-Stunden-Speicher der Lampe
- Lineare Rampen für Sonnenauf- und -untergang
- Szenen für Blaulicht, Fotos, Wartung oder Notbetrieb mit zeitgesteuerter Rückkehr zum Tagesprogramm
- Mehrere Lampen in synchronisierten Gruppen
- Lokale Steuerung ohne Cloud, MQTT-Broker oder ESP-Flash
- Pro Lampe auswählbares sechs- oder achtkanaliges Profil
- Eigene IANA-Zeitzone je Lampe mit Sommerzeitkorrektur
- Live-Anzeige der Tageskurve, Sollwerte und gemeldeten Kanalpegel

## Einblick in AiPai Studio

| Tagesprogramm und Live-Pegel | Szenenbibliothek und Schnellwechsel |
| --- | --- |
| ![Tagesprogramm mit Spektralkurve und sechs Kanalpegeln](docs/screenshots/reef-studio-dashboard.png) | ![Szenenbibliothek mit Fotoszene, Blaulicht und Wartungslicht](docs/screenshots/reef-studio-scenes.png) |

*Die Screenshots zeigen Beispieldaten; Lampenname, Kanalwerte und Programme stammen nicht aus einem echten Aquarium.*

## Unterstützte Kanalprofile

| Profil | Kanäle |
| --- | --- |
| A7 SIII / A8SE v1 | White, Blue, Red, Green, Royal Blue, Purple |
| A8SE II MAX / MAX Pro | White, Blue, Red, Green, Royal Blue, Purple, UV, Warm White |

Die Firmwarekennung allein ist nicht immer zuverlässig. Die tatsächliche Kanalbelegung wird deshalb beim Einrichten in den Optionen gewählt.

## Installation über HACS

1. HACS öffnen und über das Drei-Punkte-Menü **Custom repositories** wählen.
2. Die URL dieses Repositories hinzufügen und als Typ **Integration** wählen.
3. **AiPai Studio** herunterladen und Home Assistant neu starten.
4. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach **AiPai Studio** suchen.
5. **Search network** auswählen und die gefundene Lampe hinzufügen.
6. In den Integrationsoptionen **Local control**, das Kanalprofil und die gewünschte Zeitzone einstellen.

Danach erscheint **AiPai Studio** für Administratoren in der Seitenleiste.

AiPai Studio legt außerdem eine native Entität **AiPai Studio update** an. Sie
prüft veröffentlichte GitHub-Releases alle 30 Minuten und zeigt verfügbare
Versionen unter **Einstellungen → System → Updates** an. Der Download selbst
erfolgt weiterhin über HACS. HACS aktualisiert seine Repository-Informationen
eigenständig nach seinem Zeitplan; eine Integration kann diesen HACS-Refresh
nicht erzwingen.

## Installation ohne HACS

Den Ordner `custom_components/aipai_light` nach `/config/custom_components/aipai_light` kopieren und Home Assistant neu starten.

## AiPai Studio verwenden

### Tagesprogramme

Ein Programm besteht aus Zeitpunkten und den Prozentwerten aller Kanäle. Zwischen zwei Punkten verläuft der Übergang linear. Der Rampen-Assistent erzeugt aus Sonnenaufgang, Hochrampe, Sonnenuntergang und Runterrampe direkt ein vollständiges Programm. **Auf Lampe speichern & aktivieren** tastet den Verlauf auf die 24 Stundenpunkte der Firmware ab, speichert diese dauerhaft und schaltet den lampeneigenen Automatikmodus ein. Die Firmware interpoliert zwischen den Stundenwerten; das Programm läuft daher auch bei HA-, Internet- oder MQTT-Ausfall weiter. Programme und Szenen liegen in einer gemeinsamen Bibliothek und sind an jeder eingerichteten Lampe verfügbar.

Nach einem Update aus einer älteren Version werden zuvor von HA ausgeführte Profile einmalig im **Sicheren Startmodus** gehalten: AiPai Studio liest den Zustand, sendet aber beim HA-Neustart keine Lichtwerte. Das gewünschte Programm anschließend einmal auswählen und auf der Lampe aktivieren. Danach erscheint der Modus **Auf Lampe gespeichert**. Änderungen an diesem aktiven Profil werden beim Speichern erneut auf die erreichbare Lampe übertragen.

### Akklimatisierung

Unter den Kanalpegeln senkt **Akklimatisierung** das laufende Tagesprogramm einer Lampe oder Gruppe sofort um einen Prozentsatz und fährt es in gleichmäßigen Tagesschritten auf die gespeicherten Werte zurück, etwa nach neuen Korallen. Beispiel: Ein Programm mit 50&nbsp;% Spitze, *Reduzieren um 20&nbsp;%* und *14 Tage* läuft heute mit 40&nbsp;% und erreicht nach 14 Tagen wieder 50&nbsp;%. Die Reduzierung ist relativ zum Programm, alle Kanäle und Zeitpunkte werden gleich skaliert. Der Tagesverlauf zeigt dabei die tatsächlich laufende Kurve durchgezogen und das Programm gestrichelt.

Das Programm in der Bibliothek bleibt unverändert. Home Assistant speichert jeden Tag die skalierte 24-Stunden-Kurve auf der Lampe; fällt HA aus, behält die Lampe den Stand des Vortags. Die Akklimatisierung übersteht HA-Neustarts, holt verpasste Tage (Lampe offline, Szene aktiv) innerhalb einer Stunde nach und kann jederzeit beendet werden. Dann wird sofort wieder das volle Programm gespeichert. Szenen und Vorschauen werden nicht skaliert. Die Reef Bridge bietet die Funktion nicht an.

### Szenen

Szenen speichern ein festes Spektrum. Sie können für 1 bis 60 Minuten gestartet oder im manuellen Modus dauerhaft gehalten werden. Nach Ablauf beziehungsweise nach dem Beenden übernimmt wieder das aktive Tagesprogramm oder der vorherige Lampenmodus.

### Gruppen

Eine Gruppe kann eine oder mehrere Lampen enthalten. Gruppeneinträge starten Programme oder Szenen auf allen Mitgliedern. Bei gemischten 6-/8-Kanal-Gruppen sind alle acht Kanäle einstellbar. UV und Warm White wirken ausschließlich auf Lampen mit diesen Kanälen; Sechskanal-Lampen erhalten nur die ersten sechs Werte. Das gilt für Programme, Szenen und die zeitlich begrenzte Uhrzeit-Vorschau in HA und Reef Bridge.

## Entwicklung und Releases

Die Integration wird mit Python 3.13+ und Node.js geprüft:

```bash
python3 tools/validate_release.py
python3 -m compileall -q custom_components/aipai_light
node --check custom_components/aipai_light/panel/reef-studio.js
```

Für eine Veröffentlichung:

1. `version` in `custom_components/aipai_light/manifest.json` erhöhen.
2. Einen gleichlautenden Eintrag in [CHANGELOG.md](CHANGELOG.md) ergänzen.
3. Nach dem Push auf `main` prüft der Release-Workflow die Version und erstellt automatisch den GitHub-Tag sowie die GitHub Release.

HACS erkennt die neue Release und bietet Anwendern ein Update an.

## Lokale Schnittstelle

Die Integration liest `GET /?read=config` und sendet temporäre Kanalwerte über `GET /?<kanal>=<wert>`. Tagesprogramme werden nach einer erneuten Prüfung von Seriennummer und Protokollformat über `saveconfig` als 24 Stundenkurven in der Lampe gespeichert. Die Hilfsprogramme im Ordner `tools/` unterstützen die Diagnose im lokalen Netz.

## Lizenz

MIT. Die ursprünglichen Copyright-Hinweise in [LICENSE](LICENSE) bleiben Teil des Derivats.

## Projektseite

Fehlerberichte und Funktionswünsche bitte über das
[GitHub-Repository](https://github.com/xsiimonox/aipai-reef-studio) einreichen.

## Aquarium Design 0.29.0

Diese Version verwendet die gemeinsame Aquarium-Designsprache 0.2.0 mit Hell-/Dunkelmodus, türkisem Akzent, einheitlichen Karten und mindestens 44 Pixel hohen Standardbedienelementen. Die Gestaltung ist im Paket enthalten; kein Zugriff auf eine zentrale Website ist erforderlich. Vorhandene Gerätefunktionen und Freigabegrenzen gelten weiter. Nach dem Update Home Assistant vollständig neu starten und die Ansicht neu laden. ESP-Oberflächen benötigen die zugehörige neue Firmware; ein HA-Update flasht keinen ESP automatisch.
