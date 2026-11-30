# Reef Bridge Changelog

## 0.15.2

- Gemeinsamer Editor 0.30.1 (Akklimatisierungskurve, in der Bridge nicht aktiv). Keine neuen Lampenbefehle.

## 0.15.1

- Gemeinsamer Editor 0.30.0. Die neue Akklimatisierung aus Home Assistant wird in der Bridge ausgeblendet, weil die Bridge sie nicht ausführt. Keine neuen Lampenbefehle.

## 0.15.0

- Gemeinsamer Aquarium-Editor 0.29.0 mit Designsprache 0.2.0 für HA und Bridge.
- Hell-/Dunkelmodus und einheitliche Installer-Gestaltung. Keine neuen Lampenbefehle.


## [0.14.2] - 2026-11-18

- Kompatibilität mit AiPai Studio 0.28.5: Die automatische Home-Assistant-Erkennung verwendet keine versionsabhängige Zeroconf-Typklasse mehr.

## [0.14.1] - 2026-11-18

- Gemeinsame AiPai-Studio-Reparatur 0.28.4: Der Reef-Bridge-Geräteimport verwendet die aktuelle Home-Assistant-Geräteregistry-Schnittstelle. Bestehende Lampen werden dadurch nicht mehr beim Laden der Sensorplattform blockiert.
- **Configure Wi-Fi** im Browser-Flasher meldet Erfolg erst nach der seriellen `OK WIFI`-Bestätigung der Bridge. Ein falscher USB-Port, eine getrennte Verbindung oder abgelehnte Daten werden nun als Fehler angezeigt.

## [0.14.0] - 2026-11-17

- Der Browser-Flasher enthält jetzt **Configure Wi-Fi**: Nach dem Flashen werden 2,4-GHz-SSID und Passwort über die ausgewählte USB-Seriell-Verbindung direkt in der Bridge gespeichert. Die Zugangsdaten werden hexadezimal kodiert über USB übertragen, nicht auf der Installer-Seite gespeichert oder in eine URL geschrieben. Danach verbindet sich die Bridge selbstständig mit dem Heimnetz.

## [0.13.0] - 2026-11-17

- Die Bridge kündigt den lokalen mDNS-Dienst `_aipai-reefbridge._tcp` mit stabiler Gerätekennung und Firmwareversion an. AiPai Studio in Home Assistant kann sie dadurch automatisch entdecken und mit einem Webinterface-Link als Gerät anlegen.

## [0.12.0] - 2026-11-17

- DNS-Anfragen werden nur verarbeitet, während das Bridge-Setup-Netz aktiv ist. Das beendet die fortlaufende ESP32-Meldung `WiFiUdp.cpp ... parsePacket(): could not receive data: 9` nach der Heim-WLAN-Einrichtung.
- Die Bridge verwaltet bis zu zwölf Lampen statt bisher vier; für reaktionsschnelle Gruppen-Vorschauen sind bis zu acht Lampen pro Bridge empfohlen. Eine Skalierungsanleitung für 30+ Lampen ist dokumentiert.
- Live-Vorschauen aus AiPai Studio bleiben sichtbar und bedienbar, ohne die globale Ladeanimation auszulösen. Bei schnellem Ziehen sendet die Oberfläche nur aktuelle, entprellte Werte.
- Bei einer großen Lampeninstallation enthält der Status- und Diagnoseabruf die letzten acht Ereignisse je Lampe statt 32, damit Weboberfläche und ESP32-Speicher bei zwölf Geräten stabil bleiben.

## [0.11.0] - 2026-11-16

- Automatische Update-Prüfung bei jedem Öffnen des Webinterfaces sowie ein manueller „Updates prüfen“-Button.
- Verfügbare Bridge-Firmware kann direkt per OTA installiert werden. Die Bridge prüft eine feste HTTPS-Vertrauenskette, Manifestversion, exakte Dateigröße und die beim Release erzeugte SHA-256-Prüfsumme, bevor sie die neue Boot-Partition aktiviert und neu startet.
- WLAN, Lampen, Gruppen, Programme und Szenen bleiben beim OTA-Update erhalten; der USB-Installer bleibt als Wiederherstellungsweg verfügbar.
- Die Bridge meldet sich per DHCP mit dem Hostnamen `ReefBridge`, damit sie im Router eindeutig benannt erscheint; mDNS bleibt unter `reefbridge.local` erreichbar.

## [0.10.2] - 2026-11-16

- AiPai Studio zeigt die gespeicherte lokale IP-Adresse jeder Bridge-Lampe in der Auswahl und im Erreichbarkeitsstatus an.

## [0.10.1] - 2026-11-16

- Die irrtümliche Modellbezeichnung „A7N mini“ wurde zu „A7 S3 Mini“ korrigiert. Das Modell wird als 6-Kanal-Lampe erkannt.

## [0.10.0] - 2026-11-16

- Geführte Übernahme einer fabrikneuen AIPAI-Lampe direkt im Bridge-Webinterface: Lampen-Hotspot suchen, optionales Hotspot-Passwort eingeben, gespeichertes Heim-WLAN übertragen sowie IP und Seriennummer automatisch übernehmen.
- Vor der WLAN-Übertragung prüft die Bridge die bestätigte Lampen-Gateway-Adresse und eine plausible lokale AIPAI-Konfiguration. Das Lampen-Hotspot-Passwort bleibt flüchtig und wird nicht gespeichert oder protokolliert.
- Das Bridge-Setup verwendet jetzt `192.168.8.1`, damit es während der Übernahme nicht mit dem AIPAI-Lampen-Hotspot auf `192.168.4.1` kollidiert. Der Einrichtungsmodus endet automatisch nach zehn Minuten.
- Der Browser-Installer schreibt Updates in getrennte ESP32-Bereiche und erhält bei deaktiviertem „Erase device“ WLAN und AiPai-Studio-Daten. Das zusammengeführte Factory-Abbild bleibt für Terminal-Neuinstallationen verfügbar.

## [0.9.0] - 2026-11-16

- Native Lampenprogramme deaktivieren den separaten Ein-/Ausschalt-Timer mit `00–00` und unterstützen Licht nach 23 Uhr sowie den Kurvenübergang über Mitternacht. Der frühere Wert `00–23` konnte Lampen real um 23 Uhr abschalten.
- Neuer Gruppenbefehl `turnoffset`: gespeichertes Profil nach einem physischen Ausschalten fortsetzen oder ausgeschaltet bleiben. Der Status ist optimistisch, da die Lampe diese Einstellung nicht zurückmeldet.
- Diagnose kennzeichnet alte, noch aktive Zusatz-Schalttimer und erklärt die Korrektur durch erneutes Speichern.

## [0.8.1] - 2026-11-16

- Gemeinsamer „Updates prüfen“-Button für alle Lampen, kompakte Versionszeilen mit aufklappbaren Details. Vorhandene Resultate innerhalb der einminütigen Abfragesperre bleiben erhalten. Die Firmwareinstallation bleibt gesperrt.

## [0.8.0] - 2026-11-16

- Gemeinsames Menü „Lampen-Updates“ mit manueller Herstellerabfrage je Lampe. Antwortgröße und Gerätekennung werden geprüft; keine automatischen Herstellerabfragen.
- Firmwareinstallation ist in Oberfläche und Backend gesperrt, bis authentifizierte Firmware und lokale Versionskontrolle belegt sind. Keine Updatebefehle an Lampen, keine Gruppeninstallation.

## [0.7.0] - 2026-11-16

- PilotLamp/Tastenbeleuchtung lokal im gemeinsamen Studio ein-/ausschalten, auch für Lampengruppen. Lampenidentität wird vor dem dedizierten `mculed`-Befehl geprüft. Keine Änderung am Lichtprofil; Status zeigt nur die letzte gesendete Einstellung.

## [0.6.0] - 2026-11-15

- Gemeinsame Studio-Ladeanimation und Eingabesperre für Lampenbefehle, Gruppen und Live-Vorschauen. Auch Einrichtung, WLAN-Speicherung und Backup-Import sperren weitere Aktionen bis zur Antwort.

## [0.5.1] - 2026-11-11

- Im autonomen Betrieb werden zurückgelesene Lampenuhren auf Abweichungen über zwei Minuten geprüft und mit mindestens 60 Sekunden Abstand korrigiert. Uhrkorrekturen und Fehler werden protokolliert.

## [0.5.0] - 2026-11-11

- Gemeinsamer Studio-Diagnose-Download für alle Lampen, mit Zeitstempeln und bis zu 32 begrenzten Ereignissen pro Lampe (nur aktuelle Sitzung).
- Rücklesen und Vergleich gespeicherter Tageskurven und Schaltzeiten; alte native Schaltzeiten werden auf 00–23 Uhr gesetzt. Licht nach 23 Uhr benötigt bis zur Firmware-Verifikation externe Zeitplansteuerung.

## [0.4.0] - 2026-11-08

- Die gemeinsam mit Home Assistant verwendete Oberfläche heißt jetzt durchgängig **AiPai Studio**.
- Browser-Titel, Dokumentation, Versionsanzeige und Screenshots wurden gemeinsam aktualisiert; technische URLs bleiben kompatibel.

## [0.3.0] - 2026-11-08

- Tagesprogramme werden standardmäßig als 24 Stundenpunkte dauerhaft in jeder ausgewählten Lampe gespeichert und dort im Automatikmodus ausgeführt.
- Bridge-Neustarts sind schreibgeschützt: ältere Bridge-Programme werden nicht ungefragt wieder in den manuellen Modus übernommen.
- Lampenuhr wird beim Speichern, nach Wiederverbindung und alle sechs Stunden synchronisiert. Temporäre Szenen und Vorschauen kehren zum gespeicherten Lampenprogramm zurück.
- Gemeinsamer Editor mit HA 0.22.0.

## [0.2.2] - 2026-11-07

- Gesamtintensität skaliert das komplette Tagesprogramm statt nur des ausgewählten Zeitpunkts.
- Zeitpunkte können mitsamt allen Kanalwerten dupliziert und anschließend auf eine neue Uhrzeit gelegt werden. Gemeinsamer Editor mit HA 0.21.3.

## [0.2.1] - 2026-11-07

- Gemischte Gruppen bieten alle acht Kanäle. UV und Warm White wirken nur auf MAX-Lampen; Sechskanal-Lampen erhalten ausschließlich ihre sechs Werte. Gemeinsamer Editor mit HA 0.21.2.

## [0.2.0] - 2026-11-07

- Gemeinsamer AiPai-Studio-Editor mit Home Assistant; keine zweite Designkopie.
- Programme und Szenen mit Kopieren, Bearbeiten, Gesamtintensität, Rampen-Assistent und Tageskurve.
- Bis zu vier Lampen, gemeinsame Bibliothek (bis 32 Programme / 32 Szenen innerhalb des Speicherlimits), bis 16 Gruppen, einzelne Zeitzonen und Kanalprofile.
- Vorschau 1–60 Minuten mit Countdown/Abbruch, Szenen, dauerhafter manueller Modus und HA-Lease mit Rückkehr zum lokalen Tagesprofil.
- Lokaler Dateispeicher mit temporärer Datei vor Übernahme, vollständiges Backup/Import. Bisherige 0.1-Konfiguration wird beim ersten Start übernommen.
- Firmware und Studio-Version werden getrennt angezeigt und in CI geprüft.

## [0.1.2] - 2026-11-07

- Tokenfreier Zugriff und Captive Portal im Setup-WLAN.

## [0.1.1] - 2026-11-07

- Automatische Firmware-Update-Suche.
