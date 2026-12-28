# Midnight

**Could You Survive Your Clone for 60 Seconds?**

## Storyablauf

Eine Minute vor Mitternacht fotografiert Minas Handy sie von selbst, und hinter ihr steht eine Frau mit ihrem Gesicht. Berührt sie Minas Haut rechtzeitig, nimmt sie ihren Platz ein, ohne dass Minas Familie etwas merkt. Die Doppelgängerin bleibt in der Fahrkartensperre hängen, also springt Mina in einen abfahrenden Zug, um sie am Bahnsteig zurückzulassen. Ein zweites Foto verrät, dass die Verfolgerin durch eine andere Tür eingestiegen ist. Am verschlossenen Führerstand windet sich Mina aus ihrem Schuh und überlebt bis Mitternacht, doch am nächsten Abend löst das Handy ihres kleinen Bruders von selbst aus.

## Schnittplan

| Zeit in Sekunden | Handlung | Akustisches Signal |
|---|---|---|
| 0–10,15 | Das Handy löst aus. Die Nachricht bringt Mina dazu, sich umzudrehen. | Auslöser, Vibration |
| 10,15–17,64 | Ein kurzer Vorausblick zeigt, was eine Berührung bedeutet. Rot kennzeichnet die Doppelgängerin. | Rückblendeffekt und leiser Hall |
| 17,64–25,08 | Die Sperre schnappt am Ärmel zu. Mina entdeckt den Zug. | Schritte, mechanischer Anschlag |
| 25,08–31,99 | Sprung über die Schwelle, Türen zu, Zug fährt ab. | Warnsignal, Schiebetür, Fahrtwind |
| 31,99–41,92 | Das zweite Bild zeigt Minas Hinterkopf. Die Rückblende erklärt die zweite Tür. | Vibration, Auslöser, erneuter Türschlag |
| 41,92–48,48 | Fünf Minuten bis zum Halt. Mina erreicht das Ende des Gangs. | Schnellere Schritte und Türriegel |
| 48,48–54,84 | Noch sieben Sekunden. Mina duckt sich, die Hand trifft die Scheibe. | Puls, Glasklang, Sturz |
| 54,84–61,20 | Der Griff erwischt den Schuh. Mina zieht den Fuß heraus und weicht der Hand aus. | Reibung, letzter Herzschlag |
| 61,20–65,29 | Die Hand zerfällt. Mina kann aufatmen. | Signal um Mitternacht und Flüstern |
| 65,29–72,60 | In der nächsten Nacht wiederholt sich der erste Auslöser beim Bruder. | Rückkehr der Bahnhofsatmosphäre, Auslöser |

Der Countdown läuft in den letzten sieben Sekunden der Geschichte in Zeitlupe. Der Schnitt hat 43 Einstellungen. Die englische Aufnahme umfasst 210 Wörter. Die Tonhöhe bleibt bei der Beschleunigung um 9,5 Prozent erhalten. Die Wortmarkierungen sind aus Satzzeiten und einzelnen Pausen angenähert. Die separate Untertiteldatei enthält 25 Abschnitte.

## Produktion und Änderungen

Die erste Hotelgeschichte und die frühere Zugfassung mit einem hilfsbereiten Fahrgast entfielen. Der abfahrende Zug ist ein Fluchtweg, weil sich seine Türen schließen. Der gegriffene Schuh zahlt die anfangs erklärte Regel aus. Für neue Produktionen beginnt der Chat vor Aufnahme und Animation mit einer kurzen deutschen Inhaltsangabe. Diese Vorgabe steht in [AGENTS.md auf main](https://github.com/jbm4pw5pyg-commits/videoytproduction/commit/531cdb45fb0d754dc6a4d4343c393664e2405b92).

Die Figuren sind stilisierte 2D-Zeichnungen. In der Seitenansicht sind Schrittlänge und Bodenbewegung gekoppelt. Beim Einsteigen sieht die Kamera die Figur von hinten, im Mittelgang läuft sie auf die Kamera zu. Die beiden Perspektiven verwenden eigene Posen für Knie, Ellenbogen und Schuhe. Die Anzeige für den nächsten Halt sitzt über der Verfolgerin. Während des Sturzes und des zweiten Griffs wechseln die Untertitel nach oben. Der Bruder trägt einen Kapuzenpullover und hält das Telefon mit einzeln gezeichneten Fingern.

Die gewünschte George-Aufnahme für die längere Geschichte scheiterte bei ElevenLabs an der Auslastung. Diese vollständige Vorschaufassung nutzt eine englische Stimme von Sound. Die beiden früheren George-Aufnahmen zur verworfenen Zuggeschichte kommen darin nicht vor. Die separate Dokumentation der Medien im privaten Projektarchiv steht in ASSETS.md.

## Erneut bauen

Das private Projektarchiv enthält die erforderlichen Quelldateien, Skripte und Medien. Die GitHub-Notiz dokumentiert den Ablauf. Getestet unter Linux mit Python 3.12, FFmpeg mit libx264 und ffprobe, Cairo, librsvg, GObject, Fontconfig und Open Sans ExtraBold. Im entpackten Hauptverzeichnis ausführen. Für jeden weiteren Export ein neues Zielverzeichnis wählen.

```bash
cd episodes/hunt/final
python -m pip install -r requirements.txt
python review.py
python sound.py ../../../exports/rebuild
python film.py ../../../exports/rebuild 1080
python social.py ../../../exports/rebuild/Midnight.mp4 cover.png
python review.py ../../../exports/rebuild/Midnight.mp4
python review.py ../../../exports/rebuild/Midnight-Shorts.mp4
```

sound.py erzeugt die getrennten Spuren voice.wav, room.wav und effects.wav sowie mix.wav. Die Fassung mit dem Zusatz Shorts enthält am Ende 18 zusätzliche Bilder für die Coverauswahl. Der normale Film endet direkt nach der letzten Szene. Titel und Beschreibung liegen in YouTube.txt. Der Nachbau braucht keine neuen Sprachaufnahmen.

## Technische Prüfung und offene Abnahme

| Version | Bilder | Dauer | Lautheit | Spitzenpegel |
|---|---:|---:|---:|---:|
| Film | 2178 | 72.6 s | -15.93 LUFS | -4.68 dBTP |
| Mit Cover | 2196 | 73.2 s | -15.93 LUFS | -4.68 dBTP |

Beide MP4-Dateien haben 1080 × 1920 Pixel, 30 Bilder pro Sekunde, H.264 und AAC-Stereo mit 48 kHz. Die Dekodierung aller Bilder und der Tonspur verlief in beiden Fällen fehlerfrei. Im Filmteil waren bei einer Prüfgröße von 108 × 192 Pixeln keine direkt aufeinanderfolgenden Bilder identisch. Die 18 Schlussbilder der Shorts-Fassung zeigen absichtlich das Cover.

Die 40 bestehenden Prüfungen und sieben neue Episodentests bestanden. Die neuen Tests kontrollieren unter anderem vollständigen Untertiteltext, Hervorhebungen, Abstand der Füße zum Boden, die Reichweite des Arms an der Sperre, den Zeitpunkt ausgewählter Geräusche und Bewegung in jeder Einstellung. Die Schritte in der Seitenansicht sind aus der Verschiebung des Bodens berechnet. Die Perspektive im Gang und der Griff am Schuh bleiben stilisiert.

Die Prüfung begann mit einem 32,27 Sekunden langen Probeschnitt. Zum Vergleich dienten die Bildfolge des freigegebenen Lake-Nyos-V4-Einstiegs und die ältere Hotelversion. In der Überarbeitung wurden Laufposen, Bewegungsrichtung beim Einstieg, Raumaufteilung im Zug, die Hand am Schuh und die letzte Handyszene korrigiert. Die Prüfung umfasst Bildfolgen und Schnittgrenzen sowie das Abhören der englischen Tonspur in überlappenden Abschnitten. Eine durchgehende menschliche Sichtung bei normaler Geschwindigkeit und die Freigabe der Ersatzstimme stehen aus. Die Fassung bleibt bis dahin eine vollständige Vorschau.
