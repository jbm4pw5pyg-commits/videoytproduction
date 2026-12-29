# Alcatraz, 1962 — The Fourth Man

English animated reconstruction. Two cuts from the same original narrator performance. This folder contains the episode scripts for YouTube Animation Studio. The main video runs 127 seconds and the portrait Short runs 43.5 seconds, including the cover after 42.6 s. Nothing here schedules a post.

## What the sources establish

- [FBI, Alcatraz Escape](https://www.fbi.gov/history/cases-and-criminals/alcatraz-escape), opening paragraphs on the 12 June 1962 bed check and the image caption beginning “Profile of the dummy head found in Morris’ cell”. The rolled head and broken nose happened when a guard pushed the dummy. The fake head in the illustration is a newly designed prop.
- [FBI San Francisco, announcement on decoy heads](https://www.fbi.gov/contact-us/field-offices/sanfrancisco/news/press-releases/fbi-presents-national-park-service-with-3d-printed-copies-of-escape-from-alcatraz-decoy-heads), second paragraph and the last photo caption. Human hair from the barbershop floor, materials and the damaged nose. The broom illustrates where the clippings came from. The exact collection method is unknown.
- [Federal Bureau of Prisons, Alcatraz](https://www.bop.gov/about/history/alcatraz.jsp), entry for June 11, 1962. Names of the three missing men, West still inside, false sections, steel doors, pipes, rooftop opening, search, photographs of the Anglins and the official “missing and presumed drowned” status. The photograph shown on screen is an illustration of an anonymous pair. The precise content of the recovered photographs is not implied.
- FBI, “As the days went by” through the paragraph on the ceiling. West provided information. Planning began in December. Vacuum motor, workshop, lookout, more than fifty raincoats, life preservers, 6 × 14 ft raft, stitching and heat sealing. 14 × 0.3048 = 4.2672 metres.
- FBI, “West, though” and the following paragraph. His grille was not completely removed. The other three reached the roof. The prison bureau describes the descent by a drainpipe and the FBI mentions a smokestack. The film cuts from the roof to the shore and leaves that part unspecified.
- FBI, “Within two days”, caption on the paddle, “Missing in action” and the final handover paragraph. Rubber-wrapped letters, other objects, 17 years of investigation and transfer to the U.S. Marshals on 31 December 1979. The FBI doubted their survival. Equipment was recovered but the men were never conclusively located. A successful crossing is unconfirmed.

## Storyboard and sound cues

Times use the original George take in seconds. The film starts that take at 0.15 s. For individually timed phrases see edit.py. The camera, contact poses, shot boundaries and cut-specific caption positions are in film.py. The short uses 0–9.43, 13.10–32.33, 87.18–95.82 and 119.31–124.44 with its own camera framing, score segment, mix and end cover.

| Range | Action and framing | Sound |
|---|---|---|
| 0–9.43 | Bed detail through bars. Fingers push the plaster prop, insert at floor level, broken tip and debris. | Cuff, cloth, drop, dry impact and chips at 7.61. Music dips before impact. |
| 9.43–16.08 | Island, date and three heads in a visual comparison. | Surf and three accents. |
| 16.08–20.85 | Move to hair, cut to barber floor and sweep. | Three bristle passes. |
| 20.85–30.34 | Names in sequence. Three doors clear and the fourth stays shut. | Paper, stamp and metal. |
| 30.34–35.53 | Figure behind the rail, West's account as evidence. | Room air, paper and file stamp. |
| 35.53–42.12 | Travel to the low vent, reverse angle inside the pipe chase. | Air and low transitions. |
| 42.12–50.88 | Diagram traces the connection, both locks close. Camera tilts toward overhead pipes and climber. | Latches, low beat and grips. |
| 50.88–62 | Loose panel, vacuum motor, light behind bars, panel returns. | Grit, drill motor, footsteps and scrape. |
| 62–72.32 | Push through the loft. Lookout turns towards the gallery. Reverse to the bay. | Draft gives way to water. |
| 72.32–83.03 | Coats arrive, stitch advances along seam, pipe sealing, vest and raft dimension. | Cloth, needle taps, heat hiss. |
| 83.03–89.88 | Night marker. Opening in one cell and grille resisting removal in West's. | Night swell, scraping and rattling. |
| 89.88–95.82 | Climb with independent contact phases. Roof opening and cliff face. | Rung contacts, creak and water. |
| 95.82–108.30 | Search boat moves bow first. Packet, illustrative photograph, paddle. | Engine, spray, gull, paper. |
| 108.30–119.31 | Empty water, years change to 1979 and status is stamped. | Score recedes, ticks and stamps. |
| 119.31–126.85 | Return to island. Open water resolves into a source card. | Gull, surf, music release and fade. |

## Media and credits

The work environment contains the original inputs at episodes/rock. Keep the binary masters there. Git tracks text, code and hashes only. Restore those inputs from the work environment before reproducing on another computer.

- Image generation produced the original background atlases assets/first.png, second.png and third.png, plus two transparent prop sheets assets/props.png and misc.png. Stage plates and rigid objects are layered with new vector characters, custom light, FX, camera, cutaway and typography. People are anonymous stand-ins. No newsreel, original evidence photographs or film footage are included.
- George’s source file george.mp3 is the single English ElevenLabs George take from the connected account. Both cuts use it. No voice clone or replacement narrator. The private usage ledger is kept separately.
- score.wav is an original dark instrumental phonk cue from Sound. No commercial recording or trending status is claimed. Synthesized wind, water, foley and movement cues are in mixdown.py. Generated media remain subject to the applicable provider and plan terms.
- Reuse the studio renderer and its portrait helpers from episodes/nyos/short. Python 3, Pillow, NumPy, SciPy, librsvg, libcairo, GObject, Nimbus Sans Narrow, DejaVu Sans/Mono, ffmpeg and ffprobe are required.

## Local reproduction

From the repository root, with the original inputs restored, run the following. The commands reuse the audio locally without any paid call.

```bash
python -m unittest discover -s tests
cd episodes/rock
mkdir -p ../../exports/Alcatraz
sha256sum -c inputs.sha256
python edit.py
OPENBLAS_NUM_THREADS=1 python mixdown.py
python check.py
python film.py 0 .8 pilot
ffmpeg -v error -y -i pilot.mp4 -i test.wav -c:v copy -c:a aac -b:a 192k preview.mp4
bash make.sh
python validate.py Short Alcatraz
```

See QA.md and the per-cut JSON reports for checks on the delivered masters.
