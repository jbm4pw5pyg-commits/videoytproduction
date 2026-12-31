# Tägliche Produktion und Kontrolle

Für die Produktion gelten die aktuellen Projektregeln auf main und die Kanalvorgaben des Auftrags. Dieser Ablauf benötigt weder einen zweiten Terminplaner noch einen neuen Apps-Script-Trigger. Alle Listen, IDs und Ergebnisse bleiben privat.

## Vor dem Rendern und kurz vor der Übergabe

- Berliner Kalendertag und Uhrzeit prüfen. Kanal und Organisation mit dem Auftrag abgleichen. Status der Direktannahme aus dem echten Blatt lesen. Vorhandene Themen in Drive, im Uploadplan und im Kanal einschließlich früherer Veröffentlichungen abgleichen. Buffer nur lesend verwenden. Auch direkt im Netzwerk veröffentlichte Beiträge zählen.
- Für `node uploader/daily.cjs < snapshot.json` eine lokale Momentaufnahme erstellen. Felder sind `day` (Berliner Datum YYYY-MM-DD), `now` (aktuelle ISO-Zeit mit Zeitzone), `channel` (geprüfte Buffer-Kanal-ID), `rows` (Uploads!B3:H als UNFORMATTED_VALUE) und `posts` (alle passenden Buffer-Post-Knoten einschließlich geplanter Posts, alle Seiten, auch via network). Erst nach vollständigem Abruf `complete` auf true setzen. Ein Langvideo nur anhand bestätigter Formatangabe mit `confirmedLong` markieren. Bei unklarer Zuordnung zuerst klären, niemals auf Verdacht erneut senden. Beispiele unter `tests/daily.cjs`.
- Ein Short kann sowohl im Plan als auch im Kanal stehen. Jede YouTube-ID nur einmal zählen. „Nur Ablage“ und „Archiv“ belegen keinen Termin. Ein Langvideo zählt separat. Die Kandidatenliste ist eine Vorprüfung. Ein privates oder geplantes Video außerhalb der angeschlossenen Dienste kann unsichtbar sein. Bei konkretem Konflikt oder unklarem Status betroffenen Film zurückhalten und Befund melden. Keine Änderung der drei festen Berliner Zeiten.
- Platz inklusive Bildquellen, Ton, Prüfungen und Dateiteilen abschätzen. Bilder direkt in FFmpeg streamen, keine unkomprimierten Bildsequenzen auf Platte. Bei knappen Ressourcen nacheinander rendern. Tonspur Atlas und Wortausrichtung vorab lokal prüfen. Nach jedem Film Quellen, Sprecheraufnahme, Zeitmarken, Schnitt, Freigabestatus und Prüfergebnisse speichern. Nach Abbruch vorhandene Arbeit und Status prüfen, niemals blind neu beginnen.

## Bessere Einstiege testen

Zwei unterschiedliche 2–3 Sekunden lange Einstiege pro Thema intern als Bewegtbild ausprobieren. Der erste entscheidende Vorgang beginnt im ersten Bild. Nur eine Variante veröffentlichen. Die Version wählen, in der auch ohne Titel, Untertitel oder Ton klar wird, was sich verändert und warum das Folgen hat. Im zweiten Bildzusammenhang den Ort und die Größenverhältnisse auflösen. Titel und Thumbnail müssen das konkrete Ereignis zeigen. Den stärksten belegten Ausgang sichtbar machen.

Drei unterschiedliche Einstiege rotieren nach Berliner Tag und Slot. Ab Tag vier wiederholen. Die Ausgabe von daily.cjs zeigt die Zuordnung. Wenn der Fall einen Typ nicht trägt, dokumentiert abweichen.

| Tag | 10 Uhr | 13 Uhr | 16 Uhr |
| --- | --- | --- | --- |
| 1 | sichtbarer Widerspruch | sichtbare Gefahr | entscheidende Spur |
| 2 | sichtbare Gefahr | entscheidende Spur | sichtbarer Widerspruch |
| 3 | entscheidende Spur | sichtbarer Widerspruch | sichtbare Gefahr |

Im privaten Episodenprotokoll je Video ID, Thema, Einstieg, Laufzeit, Veröffentlichungszeit und tatsächlichen Datenstand festhalten. In folgenden Produktionsläufen beim ersten verfügbaren Messpunkt ab 24 und 72 Stunden Aufrufe, Likes je 1.000 Aufrufe, soweit kostenfrei verfügbar auch „angesehen statt weitergewischt“ und durchschnittlichen Prozentsatz der Wiedergabe erfassen. Bei null Aufrufen keine Quote bilden. Veraltete Werte als solche kennzeichnen. Nur ähnlich alte Werte vergleichen. Nach mehreren Durchläufen die Mediane je Einstieg und Uhrzeit ansehen. Kleine Stichproben und wechselnde Themen erlauben keine Kausalaussage.

## Übergabe

1. Schrift- und tonfreie Bildhandlung über die volle Dauer in beiden Schnittstufen prüfen und den Handlungsverlauf dokumentieren. Auch den Ton kontrollieren. Fehlende Prüfung oder offene Lücke bedeutet Arbeitsfassung. Bestehende Prüffassungen bleiben gesperrt.
2. `python uploader/preflight.py Film.mp4` prüft neben der gleichnamigen JPG die vollständige MP4 einschließlich Cover mit FFprobe und FFmpeg. Gemeldete längere Standzeiten anhand des Schnitts prüfen. Auch ein leerer Befund belegt keine verständliche Handlung. Ein technischer Fehler sperrt die betreffende Freigabe. Die übrigen Filme unabhängig weiterbearbeiten.
3. `prepare.py` und `preflight.py` zusammen verwenden. Für jeden Direktauftrag den ursprünglichen Slot explizit setzen. Geprüfte Clips behalten ihre Zeiten, auch wenn ein anderer ausfällt. Erst nach Freigabe „Bereit“ setzen. Bei einer Sperre „Nur Ablage“ und „Manual“ verwenden. Keine Ersatzposts. Keine Ausgabe erneut an eine bereits abgeschlossene Übergabe anhängen. Nach erneuter Prüfung der tatsächlichen Termine und Prüfsummen Paare.tsv zuletzt übertragen.
4. Eingang über den Plan verfolgen. Der Google-Trigger prüft in Intervallen. „Wartet“ und „Verarbeitung“ sind Zwischenstände. Erst „Geplant“ mit passender ID und Uhrzeit als bestätigt melden. „Öffentlich“ gesondert nachweisen. Beim nächsten Lauf vorherigen Tag abgleichen, Abweichungen zwischen Kanal und Plan zuerst melden. Bei ungeklärtem Status keine Wiederholung. Bei fehlender Verbindung den letzten belegten Stand nennen.

## Lokale Tests

```sh
node uploader/tests/daily.cjs
node uploader/tests/queue.cjs
python uploader/tests/delivery.py
python uploader/tests/desktop.py
python -m unittest discover -s tests
```
Die Tests für den Planer simulieren den Netzwerkverkehr. Sie senden keine Dateien an Google. Für einen privaten Standalone-Export den lokalen Dateipfad als zusätzliches Argument an queue.cjs und quickstart.cjs übergeben. Keine private Konfiguration ins Repository übernehmen.
