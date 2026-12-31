# Documentary Shorts · 31 December 2026

Three separate animated reconstructions. The common studio code uses Cairo and librsvg in a 540 × 960 layout, rendered at 2×. The project contains the narration text, shot timing, aligned word intervals, Foley, motion and cover logic. Each artwork sheet has six original ImageGen paintings in a three by two atlas, rendered through the plate camera. They are illustrative reconstructions, not documentary photographs. There is no footage of a real person. The private studio source archive contains the full-resolution sheets and recorded Atlas voice stems. SHA-256 checksums identify these sources.

## Sources and shot map

The numbered blocks refer to the script arrays in stories.json, starting at 1. Read before narration on 31 December. Comparing the locomotive chase, Copiapó, Tacoma and the wartime decoy unit led to three cases with different mechanisms and well documented reversals. The decoy unit was not used. All moving diagrams are explanatory. They do not reconstruct exact geometry, precise vehicle speeds, the appearance of an individual or missing footage.

### Lok

1–3. Reverse chase, station breakfast, date, detachment, General and three boxcars. See the [American Battlefield Trust narrative](https://www.battlefields.org/learn/articles/great-locomotive-chase), Big Shanty through the passage north. The [New Georgia Encyclopedia](https://www.georgiaencyclopedia.org/articles/history-archaeology/andrews-raid/) describes the planned disruption of supply links. The opening is a look ahead. The rail corridor and footsteps establish distance.

4–8. The same Trust account describes the platform car and engine changes, three southbound trains at Kingston, torn rail, encounter with the southbound Texas, and the freight cars left at Adairsville. The main shot changes from a halt at a station to rolling stock, damage, and a reverse chase. The station cut is a compressed illustration of the delay.

9–10. See the Trust paragraph beginning with the shortage of time for stops and the account of the last fuel north of Ringgold. The encyclopedia records the capture of the raiders and the limited disruption. The dial illustrates loss of steam without assigning a measured reading. The date of complete restoration is not asserted.

### Mine

1–3. [Encyclopaedia Britannica](https://www.britannica.com/event/Chile-mine-rescue-of-2010), opening account and accident chronology. An August 5 collapse in northern Chile left 33 trapped about 700 m below ground. The opening reveals the message on Aug 22 and cuts to the small bore.

4–7. Britannica describes rationing, water from radiators, old maps, the search and narrow supply lines. The note wording and attachment are cross-checked against the [rescue account and its contemporary references](https://en.wikipedia.org/wiki/2010_Copiap%C3%B3_mining_accident#Search_and_rescue). The lettering is typeset for readability. Its size, tape and placement are illustrative.

8–11. The Oct 9 opening, rescuer sent down before the miners were lifted, the last shift supervisor and the 69-day outcome follow the drilling and evacuation sequence in Britannica. The cutaway narrows the visual field to the bore, then shows successive directions of capsule travel before returning to camp.

### Bruecke

1–3. The [Washington State Department of Transportation timeline](https://wsdot.wa.gov/tnbhistory/bridge-timeline.htm), 1940 entries on the July opening, Farquharson’s 54-foot model and proposed deflectors. Cut between laboratory, roadway and drawing. The design overlay is a schematic.

4–7. Same timeline, Nov 7 entries from 9:30 through 10:07, including 42 mph and tilt up to 45 degrees. The [engineering account](https://wsdot.wa.gov/tnbhistory/bridges-failure.htm) explains the transition from vertical motion to self-excited torsional flutter. The deck is a set of independently projected cross sections. The air stream is a qualitative diagram, not a measured flow field.

8–10. [WSDOT’s Tubby history](https://wsdot.wa.gov/tnbhistory/tubby-trivia.htm) records the failed rescue, bite and sole fatality. Return to the broken span using the timeline entry for 11:02, when a 600-foot section fell. The close-up is an anonymous animal reconstruction. No human casualties or conversations are invented.

## Reproduction from studio root

Use the project's voice-studio setup with the Atlas profile. The render host requires Python 3.11+, NumPy, SciPy, Pillow, PocketSphinx 5, FFmpeg, librsvg, Cairo and the Open Sans and DejaVu fonts. The first step can be skipped if the supplied WAVs and boundary records are present. Restore the art folder from the private source archive before rendering. The legacy Stage initializer expects the room and valley assets. The private archive includes them. None is used as a background in this set.

    python3 -m unittest discover -s tests
    cd episodes/dec31
    ../../voice-studio/.venv/bin/python voice.py
    for i in 0 1 2; do python3 align.py "$i"; done
    python3 sound.py
    for i in 0 1 2; do python3 film.py "$i" test; done
    for n in Lok Mine Bruecke; do bash check.sh "$n"; done
    for i in 0 1 2; do python3 film.py "$i"; done
    for n in Lok Mine Bruecke; do bash qa.sh "$n"; bash screen.sh "$n"; done
    python3 audit.py

The render produces one matching JPG, SRT and H.264/AAC MP4 per short under exports/Dec31. The 24-frame cover is part of the measured running time. No recorded music or external speech service was used.
