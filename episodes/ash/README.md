# Flight Nine | 52-second vertical short

A passenger sees the engines glow. When all four lose thrust, the sound of the cabin changes. Our point of view moves from the cabin into the cockpit and down to the volcano. The engine cutaway shows why a restart became possible. We return to the same window on the ground.

## Editorial notes and sources

The 108-word original narration is in script.json. The script times were targets. The final edit in studio.py uses the recorded speech and hand-marked word attacks, with numerals grouped for small screens. At 16.12 s the camera crosses to the flight deck. The narrator changes during this transition. The fictional adult passenger represents the audience. No character depicts an actual individual. The references were read for facts only.

- [BBC News, When volcanic ash stopped a Jumbo at 37,000ft](https://news.bbc.co.uk/2/hi/uk_news/magazine/8622099.stm). Confirms date, flight number, glow, static discharge, quadruple loss of thrust, glide, ash solidifying and breaking off, and safe landing after a further engine problem. The height lost in the account is 37,000 − 12,000 = 25,000 ft. The timed altimeter is a compressed illustration.
- [Radio New Zealand, passenger and crew recollections](https://www.rnz.co.nz/news/national/469560/forty-years-on-passengers-remember-aviation-miracle-after-mt-galunggung-eruption). Confirms the 747, night flight, approximate starting altitude, Mt Galunggung, engine restart attempts and survival. Account estimates roughly a quarter of an hour without thrust. Time is condensed throughout the film.
- [CNN, Explainer on volcanic ash and aircraft](https://edition.cnn.com/2010/TRAVEL/04/15/volcanic.ash.aviation.explainer/index.html). Describes Airbus guidance on molten material sticking to turbine vanes and disturbing gas flow. This is a simplified mechanism. Erosion and other damage also occurred.
- [Additional incident chronology](https://en.wikipedia.org/wiki/British_Airways_Flight_009). Describes passengers observing a blue glow, the restart sequence and the subsequent shutdown of engine two. The BBC confirms the glow as seen from the cockpit. Passenger counts differ between sources and are omitted.

The front windows, flight instruments, engine controls and airframe markings are stylized. The blue streaks visualize the light and static effects. The cockpit display conveys relative power only. The airborne volcano shot is a cutaway to the source of the ash. The aircraft did not have to fly directly above the crater. Aircraft attitude, distances, moving particles, the ash layer, the hot gas path and the timing of events are illustrative. This is an animation for general audiences.

## Shot and Foley sheet

| In, seconds | Voice and action | Camera and sound |
|---|---|---|
| 0.00 | You’re 37,000 feet up. Mina turns from her lap and braces her hand at the window. | Push in as her eyes move. Fabric and two quiet contacts. |
| 2.40 | Engines glow blue. | Look past her toward the wing. Static and whine increase. |
| 4.60 | One cuts out. | Engine detail, rotor slows, low thud at 5.42. |
| 6.24 | Then another. | Pull back from instrument two to four falling pairs of needles. Relay taps. |
| 8.55 | All four. | Close on eyes. Glance up, recoil and turn back. Low pulse. |
| 10.63 | June 1982. | Nose approaching over the ocean. Slipstream. |
| 12.68 | Flight Nine became a glider. | Lateral pass revealing airframe. Wind moves across the stereo field. |
| 16.12 | The crew couldn’t see. | Move through the cockpit toward static on the glass. Softer crackle. |
| 19.66 | Volcanic ash. | Pull back and follow the erupting column. Rumble and fragments. |
| 22.92 | Inside the engines. | Follow dust into a turning fan. Rising whine. |
| 24.34 | The ash melted. | Track particles past spinning blades. Heated rush. |
| 25.46 | Stuck to the turbine vanes. | Fixed vanes collect deposits. Flow trails fade. Sputter. |
| 28.93 | Glided out of the cloud. | Side view passes through the lower edge. Noise recedes. |
| 31.73 | The engines cooled. | Move in on the cold, dark crust. Air hiss. |
| 34.83 | Broke away. | Follow fragments as they come loose. Small brittle clicks. |
| 36.42 | Losing 25,000 feet. | Dial insert. Descending spindle. |
| 38.90 | One engine restarted. | Intake rotation ramps up. Relight and jet whine. |
| 40.68 | Then the others. | Pull back to four gauges. Relay closures. |
| 42.12 | One shut down again. | Isolate the second gauge. Whine falls. |
| 44.48 | Three were enough. | Gear down, landing lights, nose levels out. Approaching aircraft. |
| 46.54 | Landed in Jakarta. | Track touchdown, tire puff, strut compression and wheel rotation. |
| 49.70 | Everyone survived. | Back in the cabin. Hand to chest, eyes close, shoulders settle. Fabric. |

## Build

Start from the project root using Linux, Python 3, C++17, FFmpeg and ffprobe with libx264 and AAC, Fontconfig with Open Sans ExtraBold and DejaVu Sans, NumPy, Pillow, SciPy, librsvg, GObject and Cairo. The private project archive contains the episode folder including three paintings, cover JPEG, voice WAV and the minimal existing studio dependencies. The GitHub branch tracks code, production notes and checks. Copy the media from the archive before reproducing from GitHub. All inputs are local at render time. No API credentials, downloads or paid calls are needed.

```bash
python episodes/ash/qa.py
python episodes/ash/movie.py -o exports/review.mp4 --width 270
python episodes/ash/movie.py -o exports/Flight-Nine.mp4
python episodes/ash/qa.py exports/Flight-Nine.mp4 build/qc
python episodes/ash/publish.py exports/Flight-Nine.mp4 episodes/ash/cover.jpg
python episodes/ash/qa.py exports/Flight-Nine-Shorts.mp4 build/qc-cover 1578
```

Choose new file names on a repeat run. The ordinary master is 52.00 s. The second version adds 18 frames at the end for mobile cover selection around 52.3 s. The separate English subtitles are optional because the picture already has word highlights. Each render includes individual narration, ambience, Foley and master WAV files. The opening is animated from the first frame.

## Asset provenance

The original camera and IK helpers are from the project's Nyos V4 stage and actor modules. The new character, hand poses, airframe, flight deck, effects, gas-path animation, captions and cut script were drawn or programmed for this episode. The C++ layer reuses the studio's noise generator. Three original ImageGen paintings in assets depict the cruise altitude, volcano and airfield. The cover uses references from this episode. They are separate from the moving character, objects and effects. The original spoken track was generated in Sound. The supplied take changes voice between acts, timed with the move from the cabin to the flight deck. No ElevenLabs credits used. All ambience and effects were synthesized for this episode in mix.py. No music, original broadcast recordings, reference-channel clips or outside artwork are included. Installed fonts and system software remain external.
