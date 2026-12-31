# YouTube-Ablage und Uploadplaner

## Schreibtisch auf dem Mac

Einmal Google Drive für Desktop mit dem richtigen Google-Konto verbinden. Die Zip-Datei lokal entpacken und den gesamten Ordner zusammenlassen. Die Datei Einrichten.command öffnen und im Finder den Ordner Google Drive → Meine Ablage → YouTube auswählen. Falls macOS Rückfragen stellt, den angezeigten Quellcode prüfen und Zugriff auf den ausgewählten Ordner, den Schreibtisch und die Finder-Steuerung erlauben. Die Systemschutzfunktionen können aktiviert bleiben.

Die erste Synchronisierung liest das Archiv und setzt auch die Alcatraz-Teile wieder zusammen. Unter Filme → YouTube liegt die lokale Kopie. Nur die jüngste Produktion erhält Verknüpfungen auf dem Schreibtisch. Sie verweisen auf die geprüften lokalen MP4- und JPG-Dateien. Der Helfer setzt beide in eine freie Zeile auf der rechten Bildschirmhälfte, wenn Finder das zulässt. Bei aktivierten Stapeln oder automatischer Sortierung kann Finder die Positionen überschreiben. Für feste Positionen auf dem Schreibtisch Stapel deaktivieren und unter Sortieren nach die Option Ohne wählen. Bei Drag-and-drop-Problemen im Browser die Originale aus Filme → YouTube ziehen.

Alle 45 Sekunden und bei der Anmeldung prüft der Benutzerprozess local.youtube.paare die Ablage. Ist der Mac aus, läuft die Produktion in der Cloud weiter. Die Anzeige folgt beim nächsten Start nach der Synchronisierung. Ein neues Startsignal entfernt ausschließlich protokollierte Verknüpfungen mit unverändertem Ziel. Bei Kollisionen wird z. B. Lok-2 verwendet. Bei einer fehlerhaften Prüfsumme erscheint das Paar erst nach erfolgreicher Synchronisierung. Ausschalten.command beendet den Dienst und entfernt die verwalteten Verknüpfungen. Lokale und Cloud-Originale bleiben erhalten. Hinweise stehen unter ~/Library/Application Support/YouTubePaare/Hinweise.log. Die lokale Kopie benötigt Festplattenspeicher.

## Cloud-Planer

1. Im Web die private Tabelle YouTube Plan öffnen. Über Erweiterungen → Apps Script den Inhalt von Code.gs durch den Text aus Uploadplaner.txt ersetzen und speichern. Die ausgelieferte Textdatei enthält die Kanal-ID. Bei Nutzung des GitHub-Quelltexts den Platzhalter selbst ersetzen.
2. Links unter Dienste über das Plus die YouTube Data API v3 als YouTube hinzufügen. Bei einem eigenen Cloud-Projekt die API auch dort aktivieren. Bei einem Standardprojekt verwaltet Apps Script die Dienstaktivierung.
3. Im Skripteditor oben **setupDirekt** auswählen und einmal ausführen. Das zum Kanal gehörende Konto auswählen, Berechtigungen prüfen und genehmigen. Das Skript benötigt Zugriff auf Drive, die Tabelle, YouTube, Zeittrigger und die Übertragung an die Google-APIs. Es speichert keine Passwörter oder Zugriffstoken. Die Tabelle privat lassen und neu laden. Bei falschem Kanal bricht die Einrichtung ab.
4. Die Kopfzeile zeigt nach der Einrichtung „Direktannahme aktiv“. Nur neue, freigegebene Shorts aus danach angelegten Produktionsordnern werden automatisch für den jeweiligen Tag um 10:00, 13:00 und 16:00 Uhr Berliner Zeit eingeplant. Sommer- und Winterzeit werden berücksichtigt. Die sieben bestehenden Archiv- und Prüffassungen bleiben gesperrt.
5. „Geplant“ mit Video-ID bestätigt einen YouTube-Termin. „Wartet“ und „Verarbeitung“ sind Zwischenstände. Unter YouTube → Direktannahme beenden kannst du die Übernahme weiterer Aufträge stoppen. Bereits wartende Zeilen separat pausieren. Die Funktion setup richtet nur den manuellen Betrieb ein. Für manuell freigegebene Filme in Spalte E mindestens 30 Minuten Vorlauf einplanen.

Das Skript prüft alle fünf Minuten. Es überträgt zunächst privat, prüft Kanal, Verarbeitung, Titel und Termin und liest die Video-ID zurück. Ein bestätigter Termin ist noch kein Beleg für eine öffentliche Veröffentlichung. Die Spalte Status wird nach dem Termin erneut geprüft. Bei einer Störung oder einem abgelaufenen Termin in YouTube Studio prüfen. Es gibt keinen blinden Upload-Wiederholungsversuch. Bei aktiver Übertragung oder bestätigtem Termin brauchen Änderungen einschließlich Abbruch YouTube Studio. Das Ausschalten des Triggers entfernt keine bereits an YouTube übermittelten Termine.

Google kann Uploads aus nicht geprüften API-Projekten auf privat beschränken. Die Tageskontingente, Kanallimits und die Ausführungszeit von Apps Script gelten weiter. Ein großer Film kann das Zeitlimit einer Ausführung überschreiten. Die Übertragung nutzt 8-MiB-Blöcke innerhalb eines Durchlaufs. Shorts enthalten das Cover im Bildstrom. In der YouTube-App kann ein Bild daraus gewählt werden. Separate JPGs lädt das Skript nur für Langvideos hoch.

## Übergabe der Produktion

Python 3.11 oder neuer. Unter YouTube einen eindeutigen Unterordner in Berliner Zeit anlegen. Beim Start zuerst Start.txt synchronisieren. Bei Übergabe MP4 und JPEG identisch benennen. In der JSON-Liste stehen name, format (Short oder Lang), title, caption und tags als Zeichenketten. Nur nach Freigabe und unabhängiger Prüfung auf Doppelposts ist state Bereit zulässig. Die Voreinstellung Nur Ablage sperrt die Veröffentlichung.

    python3 uploader/prepare.py 'exports/YouTube/2027-01-01 001500'
    python3 uploader/prepare.py 'exports/YouTube/2027-01-01 001500' --stories episodes/example/stories.json --from-dir exports/example

Lade unter 98 MiB die ganze MP4 hoch, bei aufgeteilten Videos ausschließlich die nummerierten Teile und das ungeteilte JPG. Überprüfe alle Dateien, übertrage Plan.json, danach als Abschluss Paare.tsv. Für Direktaufträge setzt der Erzeuger zusätzlich route auf Direct, channel auf die geprüfte ID und slot auf 1, 2 oder 3. prepare.py erzeugt daraus den UTC-Termin mit Z und prüft einen bereits gesetzten at-Wert gegen den Berliner Termin. Ohne direkte Freigabe oder bei einem Buffer-Auftrag bleibt der Planer gesperrt. Es gibt keine automatische Veröffentlichung für bereits vorhandene Dateien.

Lokaler Test mit python3 uploader/tests/desktop.py und node uploader/tests/queue.cjs. Der erste Test erzeugt gezielt eine fehlgeschlagene Prüfsumme. Die Google-Nachbildungen testen die Statuslogik ohne Netzaufruf. Die Ausführung auf einem echten Mac und die Kanalautorisierung sind separate Prüfungen.
