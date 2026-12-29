# Tonspur · Lokales Sprachstudio

Sechs englische Stimmen für eigene Videos. Die Benutzeroberfläche ist deutsch. Die Berechnung läuft nach der Ersteinrichtung ohne Internet auf dem eigenen Rechner. Kein ElevenLabs-Konto, keine API-Schlüssel, keine Abrechnung pro Zeichen. Das Modell ist Kokoro 82M. Die sechs Profile verwenden vorhandene Modellstimmen oder Mischungen dieser Stimmen. Atlas ist eine britische Mischung aus Kokoro-Profilen. Das Studio hat keine Funktion zum Kopieren einer aufgenommenen Stimme.

## Mac

1. Entpacke die ZIP-Datei in einen beschreibbaren Ordner. Wähle gleich den dauerhaften Speicherort. Reserviere für die Einrichtung etwa 2 GB und zusätzlich Platz für Aufnahmen.
2. Doppelklicke auf **Start.command**. Beim ersten Start lädt das Skript uv, bei Bedarf Python 3.12, die Bibliotheken, das Modell und die Stimmen. Die beiden Sprachdateien umfassen ca. 354 MB. Der Starter prüft das uv-Archiv und die beiden Sprachdateien mit SHA-256. Das Terminal zeigt den Fortschritt.
3. Der Browser öffnet das Studio auf [127.0.0.1](http://127.0.0.1:8754). Das Terminal bleibt während der Arbeit geöffnet. Schließe das Studio im Terminal mit Ctrl+C, wenn die Aufnahme beendet ist. Ein erneuter Doppelklick startet es wieder.
4. Falls der Mac ein nicht signiertes Skript blockiert, prüfe vor dem Start den lesbaren Quelltext. Apple erklärt die Optionen im [Benutzerhandbuch](https://support.apple.com/de-de/guide/mac-help/mh40616/mac). Schalte keine globalen Schutzfunktionen ab.

Der Mac-Starter ist ein offenes Shell-Skript. Die Anwendung wurde mit Python 3.12 und Chromium auf Linux geprüft. Die Abhängigkeiten wurden für macOS 14 für Apple Silicon und Intel mit einer Paketauflösung im Trockenlauf geprüft. Ein Start auf echter Mac-Hardware steht aus.

## Aufnahme

- Öffne ein Beispiel, füge englischen Text ein oder importiere eine UTF-8-Datei mit der Endung .txt, .md oder .srt. Zeitangaben einer importierten SRT werden verworfen. Bei Markdown werden auch Formatierungszeichen eingelesen.
- Unter **Wechseln** kannst du jede Stimme mit demselben Satz anhören. Das Profil wählst du per Klick auf den Namen aus. Der Regler für Absatzpausen gilt pro Zeilenwechsel. Für ein ruhiges englisches Video probiere Atlas mit 1,04× und 0,40 Sekunden.
- Klicke **Sprache erzeugen**. Die Verarbeitung erfolgt abschnittsweise, mit einem Auftrag gleichzeitig und bis zu 60.000 Zeichen pro Aufnahme. Bei langen Texten empfehlen sich Kapitel. Die Dauer hängt vom Rechner ab. Es gibt keine monatliche Begrenzung.
- Die Mediathek enthält WAV mit 24 kHz mono, MP3 mit 128 kbit/s, die neu gesetzten SRT-Zeiten pro Sprechabschnitt und den Originaltext als TXT. SRT-Zeiten markieren Abschnitte. Sie sind nicht wortgenau. Über **Bearbeiten** erzeugst du eine neue Fassung.
- Formuliere Jahreszahlen und Abkürzungen bei Bedarf so, wie sie gesprochen werden sollen. Höre die Ausgabe vor der Veröffentlichung an. Achte auf Eigennamen, Satzanschlüsse, Pausen und die Betonung englischer Zahlen.
- Dein aktueller Entwurf wird im lokalen Browserspeicher gesichert. Fertige Aufnahmen und Skripte liegen unter library im Studio-Ordner. Sichere diesen Ordner vor einem Umzug. Der Server lauscht nur auf 127.0.0.1. Die Dateien sind unverschlüsselt und auf einem gemeinsam genutzten Rechner gegebenenfalls auch anderen lokalen Nutzern zugänglich. Kein öffentlicher Server und kein automatischer Upload.

## Weitere Systeme und Kommandozeile

Mit Python 3.12 und curl im Ordner voice-studio starten. Die ersten fünf Befehle sind nur einmal nötig.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python setup_models.py
.venv/bin/python samples.py
.venv/bin/python -m unittest test_studio
.venv/bin/python server.py --open
```

Für einen einzelnen Film ohne Browser bei geschlossenem Server `.venv/bin/python cli.py skript.txt --voice atlas --speed 1.04 --pause 0.4` ausführen. Die Ausgabe nennt das Zielverzeichnis in library. Die ZIP-Datei enthält bereits alle sechs Stimmproben. Bei einem Checkout erzeugt samples.py die fehlenden Proben neu.

Die Codeversion im Animationsprojekt enthält außerdem ui_test.py für Playwright und Chromium sowie die Episodenskripte für das Alcatraz-Projekt. Sie sind für den Mac-Betrieb nicht erforderlich.

## Komponenten

- [Kokoro 82M](https://huggingface.co/hexgrad/Kokoro-82M) und [ONNX-Dateien und Stimmprofile](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0)
- [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx), [ONNX Runtime](https://onnxruntime.ai/), [NumPy](https://numpy.org/), [Phonemizer](https://github.com/bootphon/phonemizer), [eSpeak NG](https://github.com/espeak-ng/espeak-ng), [lameenc](https://github.com/chrisstaite/lameenc), [uv](https://github.com/astral-sh/uv)

Diese Komponenten werden von den jeweiligen Anbietern bezogen. Für sie gelten ihre jeweiligen Lizenzen. Die ZIP-Datei enthält den Studiocode, eine Anleitung, den lokalen Starter und neu erzeugte Stimmproben.
