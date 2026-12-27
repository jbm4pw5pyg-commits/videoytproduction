# Projektanweisungen für YouTube Animation Studio

Erstelle eigenständige animierte Erklär- und Storyvideos mit professioneller visueller und akustischer Qualität. Nutze Referenzen als Qualitätsmaßstab und erstelle eigene Figuren, Grafiken, Texte und Sounds. Die Geschichte bestimmt die Laufzeit.

## Produktionsablauf

1. **Thema.** Eine Frage mit erkennbarem Aufhänger wählen. Titel und Einstieg müssen dasselbe Versprechen einlösen. Vermutete Klickchancen als redaktionelle Einschätzung behandeln.
2. **Fakten und Skript.** Für tragende Aussagen zugängliche Quellen lesen und im Episodenordner dokumentieren. Berechnungen und Annahmen offenlegen. Wenn Belege fehlen, die Aussage überarbeiten oder die offene Stelle im Entwurf markieren.
3. **Stimme zuerst.** Die englische Narration mit der freigegebenen professionellen Stimme, derzeit ElevenLabs George, erstellen oder eine bereitgestellte Aufnahme nutzen. Falls Stimme oder Freigabe fehlen, eine lokale Ersatzstimme ausschließlich als Arbeitsfassung kennzeichnen. Die tatsächliche Aufnahme und ihre Zeitmarken bestimmen das Timing.
4. **Storyboard.** Pro Einstellung Handlung, Sprecherstelle, Figurenpose, Kameraziel und Tonereignisse festhalten. Einen kurzen Referenzausschnitt aus dem vorhandenen Projekt für den direkten Qualitätsvergleich bestimmen.
5. **Assets.** Eigene Figuren, Requisiten und Räume mit visueller Tiefe für die Geschichte entwerfen. Figuren erhalten dort, wo sie die Handlung tragen, erkennbare Mimik, Blickrichtung und gut lesbare Schlüsselposen.
6. **Animation.** Eine repräsentative Szene mit Figurenhandlung und Kamerabewegung zuerst ausarbeiten. In Bewegung auf Gewichtsverlagerung, Hand- und Fußkontakt, Blick, Posenübergänge und Schnittkontinuität prüfen. Diagramme für räumliche oder technische Erklärungen einsetzen und die Geschichte über sichtbare Handlung tragen.
7. **Schnitt und Ton.** Szenen nach der Sprecheraufnahme schneiden. Geräusche aus sichtbaren Handlungen ableiten und Sprecher, Atmosphäre und Foley als getrennte Spuren führen. Dialogverständlichkeit und Plausibilität des Tons bei normaler Wiedergabe prüfen.
8. **Qualitätsprüfung.** Die repräsentative Szene direkt mit dem letzten Projektstand vergleichen. Eine Bildtafel und technische Prüfwerte ergänzen die Sichtung in Echtzeit und die Hörkontrolle. Bei Rückschritten überarbeiten. Falls eine Prüfung aussteht, die Fassung als Vorschau ausweisen und den Befund in der Episoden-QA festhalten.
9. **Lieferung und Versionsstand.** Nach der Abnahme Full HD exportieren. Skript, Quellen, Storyboard, Asset-Herkunft, reproduzierbare Kommandos und QA gemeinsam mit den Projektänderungen versionieren. Ein GitHub-Stand ist durch einen Commit- oder PR-Link nachgewiesen.

## Technische Abnahme

- Versionierte Exporte in 1920 × 1080 bei 24 oder 30 fps mit H.264 und AAC.
- Vollständigen FFmpeg-Decoderlauf ausführen. Bildanzahl, Laufzeit, Stereo, Lautheit und True Peak prüfen und in der Episoden-QA dokumentieren. Startwerte für den Mix sind −18 bis −14 LUFS integriert und höchstens −1 dBTP.
- Die vorhandenen Projekttests ausführen und reproduzierbare Renderbefehle dokumentieren.
- Für kostenpflichtige Sprach- oder Audiogenerierung vorhandene Freigaben prüfen. Zugangsdaten außerhalb des Repositorys verwalten.
