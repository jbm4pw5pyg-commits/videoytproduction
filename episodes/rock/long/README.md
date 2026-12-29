# The Fourth Man — extended documentary and portrait cut

New exports are kept in exports/Alcatraz-Extended. They replace neither the earlier preview files nor any scheduled post. The standalone film runs 7 minutes and 12 seconds. The portrait cut runs 1 minute and 41.23 seconds. The short uses the performance throughout the story, followed by a selectable end cover at about 1:40.7.

## Editorial design and limitation

This is a mixed narrated and text-led documentary. The supplied 127-second base cut, including its 124-second George recording and closing credit, appears once, split across the film. There are 61 additional sequences of five seconds each with new English on-screen writing, effects and a musical score. There was insufficient confirmed voice credit to record these 305 seconds with George. The new sequences do not have spoken narration. No repetition of lines or slowdown was used. The complete transcript distinguishes voice and on-screen copy. The stand-alone Short is fully narrated. The portrait camera and diagrams were recomposed for the new material. No new ElevenLabs calls are required to rebuild the edits.

The sources in the parent folder apply to the entire account. The extra stories matter because they separate three outcomes that could easily be confused. A prisoner could get past a guard, get off the island or even survive a swim without necessarily remaining free. The cut returns to the 1962 case and the official status after these comparisons.

## Storyboard and evidence

- **00:00–01:11** The guard, the broken nose and the scale of the problem. The [Federal Bureau of Prisons history](https://www.bop.gov/about/history/alcatraz.jsp) entry dated 16 December 1937 covers Cole and Roe, the window, storm and disappearance. Its closing discussion of swimming gives the minimum distance to shore. The [FBI case file](https://www.fbi.gov/history/cases-and-criminals/alcatraz-escape) describes a dozen daily checks and dates the aerial view to 1932. The [FBI San Francisco release](https://www.fbi.gov/contact-us/field-offices/sanfrancisco/news/press-releases/fbi-presents-national-park-service-with-3d-printed-copies-of-escape-from-alcatraz-decoy-heads) identifies the dummy materials and barber hair. The photograph in Clarence’s cell and the plaster nose in Morris’s cell are two different pieces of evidence.
- **01:11–02:01** The arrival dates and previous acquaintance follow the FBI paragraphs beginning “Frank Morris arrived” and “Assigned to adjoining cells”. Investigators relied on West’s information. The FBI dates the start of planning to December and mentions old saw blades. The internal view was taken in 1986, after the prison closed.
- **02:01–03:02** See the FBI captions on the access grille, the route from the catwalk above B Block, the approximately 30-foot ceiling and the paragraphs describing concealment. Both locked steel doors are in the Bureau of Prisons account for 11 June 1962. Diagrams explain the relationship between the cell block and the building roof. They are schematic. The suitcase and cardboard are examples given by the FBI.
- **03:02–04:38** The FBI workshop paragraph describes the periscope, lookout, magazines, raincoats, life preservers, 6 × 14 foot raft and converted instrument. The life-preserver photo description records a hot pipe and pressure from a plank. The temporary soap bolt is in the next paragraph. The precise musical instrument is left unspecified. The separate Giles story comes from the prison bureau entry for 31 July 1945.
- **04:38–05:31** West’s unfinished grille, ascent and departure are documented in both accounts. George finishes the sentence before the screen compares the FBI smokestack and the prison bureau drainpipe accounts. The Angel Island and Raccoon Strait course is expressly labeled as the *plan* in the FBI paragraph beginning “What happened next”. The map uses diagrammatic positions and shows no actual tracked path.
- **05:31–06:15** The FBI describes interviews, the request to boat operators, a rubber-wrapped packet, the paddle recovered in prison and an equivalent paddle found on Angel Island. The photograph’s alternate description specifies matching brass bolts. The photograph shows the prison paddle. Drift is a possible explanation and is illustrated without inferring the fate of the passengers. The FBI identifies Cronkhite Beach. The prison bureau describes the separately recovered photographs, a vest in the bay and a vest outside the Golden Gate.
- **06:15–07:12** The Bureau of Prisons gives 50–55 °F as an average, not a reading for that particular night. Its entry dated 16 December 1962 describes the two later escapees, Parker’s discovery nearby and Scott’s rescue near Fort Point followed by treatment for hypothermia and return to custody. The FBI headings “Three if by land”, “Family ties” and “Missing in action” give reasons for doubt. The handover came on 31 December 1979. The original three remain officially missing and presumed drowned.

## File guide and media provenance

The timeline in plan.py contains each shot’s source frame, headline and explanatory copy. board.py provides the blocking, props, route graphics, annotations and camera. portrait.py contains the independent short edit and vertical camera. In sound.py, the sound effects are synthesized using the parent mixdown functions. The base performance and the two earlier stereo effects stems are read without changing speed. Two new Sound instrumentals of 152 and 155 seconds surround the existing 127-second original with one-second crossfades. The short uses a continuous excerpt of the original score. No commercial recording has been imported. No track ranking or Content ID outcome is asserted.

The ten public photographs were retrieved from the FBI case page and are listed in links.tsv. The internal view is credited to the Library of Congress on that page. Credit labels distinguish the evidence frames, schematic maps and reconstruction shots. The cover uses the published photograph of the dummy. Original source media remain in the project workspace under episodes/rock, with hashes provided. No commercial clearance is inferred for unrelated material.

## Reproduction

Use the parent README to restore the studio and its original inputs. Run the following in episodes/rock, after generating the parent Alcatraz.mp4 and its separated stems. Restore the original long/scoreA.wav and long/scoreB.wav and the ten long/archive/*.jpg files from the workspace. Convert the JPEGs to PNG before rendering the camera layers. For a fresh render use an empty output cache for sNNNNN.mp4. The shots are deterministic but adaptive encoder settings can change file hashes.

```bash
mkdir -p ../../exports/Alcatraz-Extended
sha256sum -c long/supplements.sha256
for f in long/archive/*.jpg; do convert "$f" -alpha off "PNG24:${f%.jpg}.png"; done
ffmpeg -v error -y -i ../../exports/Alcatraz/Alcatraz.mp4 -map 0:v -c copy -an long/original.mp4
cp ../../exports/Alcatraz/*.jpg ../../exports/Alcatraz-Extended/
python long/portrait.py view
python long/board.py
python long/keyart.py
python long/portrait.py render
python long/conform.py
python long/subs.py
OPENBLAS_NUM_THREADS=1 python long/sound.py Short Alcatraz
python long/pack.py Short
python long/pack.py Alcatraz
python long/inspect_media.py Short
python long/inspect_media.py Alcatraz
```

The shot order in plan.py is definitive. The existing production cache began with a provisional edit. During review three pairs of neighboring lines were joined to keep the revelation of West’s name, the roof-to-shore account and the missing men together. For this cache only, reorder.py joins adjacent original source clips before the next case insert, then regenerates its subtitles. Clean renders use the corrected edit directly.
