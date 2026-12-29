# Lake Nyos | Full portrait film V5

The 48-second English cut uses the approved V4 opening followed by 17 newly drawn and animated shots. The reference is the approved first eight seconds, including the character's grip, eye direction, reaction, pace, lighting, legible captions and sound perspectives. The quality standard for future episodes is recorded in the repository AGENTS.md.

## Storyboard and edit

| Seconds | Voice cue and action | Sound |
| --- | --- | --- |
| 0–8 | Imagine opening your window. Preserve all five V4 shots through the location reveal. | Original shutter, ambience and George mix. |
| 8–11.60 | August 1986. A moored canoe rocks, the camera finds an expanding disturbance under the moon. | Hull, wing beats, water. |
| 11.60–14.37 | Carbon dioxide release. A burst of aerated water subsides into spreading spray. | Impact and rush into the dive. |
| 14.37–17.77 | Descend past the fish to the deep water and a dissolved CO₂ molecule. | Surface noise gives way to a muffled low bed. |
| 17.77–23.77 | Under pressure. Push in on a molecular symbol, follow the rising parcel and let the compression arrows weaken. | Low pulses and changing flow. |
| 23.77–27.30 | Bubbles form and entrain more water. Follow one bubble into a rising column. | Individual pops accelerate. |
| 27.30–31.20 | Break the surface. The cloud moves through bends in the village path. | Rushing water recedes into wind. |
| 31.20–36.80 | Breathable air. The witness lifts her hand to her face. A lamp goes out as the death toll is spoken. | Sleeve, muted impacts and a falling wick sound. Leave a beat of quiet. |
| 36.80–40.50 | The technician turns a wrench. Cut inside a pipe drawing deep water up. | Ratchet, then concentrated flow. |
| 40.50–45.07 | Controlled venting. Cut from the outlet to the wider lake. | The spray settles into daylight ambience. |
| 45.07–48 | Someone is watching. Both hands raise the binoculars as the technician scans the water. | Fabric and two quiet mechanical clicks. |

The full George recording determines the edit, with a pause after the opening and after the memorial. The diagrams show processes and relative motion. Neither scale nor elapsed time is literal. The scarlet and dark model is a symbol for dissolved CO₂. Real carbon dioxide is invisible. The visible mist, staged witness, lantern, lake topography and technician are illustrations. No actual eyewitness is identified. See [the episode's evidence notes](../story.md) for sources and editorial limits.

## Reproduce

From the project root on Linux, use the [V4 dependencies](../short/README.md) including GCC with OpenMP, Python 3, FFmpeg and ffprobe, NumPy, Pillow, SciPy, librsvg, Cairo, GObject, Fontconfig, Open Sans ExtraBold and DejaVu Serif. The private project archive contains the media, supporting renderer and V4 intro. The GitHub branch tracks code, scripts, cut notes and technical QA. It omits the original voice, finished MP4 and painting files.

```bash
python3 episodes/nyos/short/checks.py
python3 episodes/nyos/film/verify.py
python3 episodes/nyos/film/movie.py --work build/check --frames 275 395 470 545 730 910 960 1045 1130 1190 1260 1410
python3 episodes/nyos/film/movie.py --work build/film -o exports/rebuild.mp4
python3 episodes/nyos/film/verify.py exports/rebuild.mp4 build/qc
```

Choose fresh names for outputs. Render selected shots into the existing work folder with `--shots breath lantern` and use `--finish` with a fresh output name to assemble existing reels. The editor exports an English SRT and separate stereo float WAV tracks for narration, ambience, Foley and the full mix. The opening can also be regenerated using the short renderer.

## Asset manifest

- Original ImageGen location plates in `film/assets` are shore.png, abyss.png, hamlet.png and sun.png. The two original V4 paintings are in `short/assets`. Paintings are backgrounds. The rigged characters, props, fish, waves, molecules, bubbles, apparatus, binoculars and screen typography are drawn or animated separately at output size.
- `bank.cpp` uses the noise field from V4 for the path through the village. `short/actor.py` adds optional wrist rotation for the return to the window. All existing default poses are retained.
- The approved George recording and word alignment live in `nyos/voice`. `mix.py` uses the original recording and synthesized nonmusical sound effects. No additional generation of speech or music. No material from the reference channel is included.
- The source archive includes the opening MP4 and audio/visual inputs. Installed fonts, compiler and system dependencies are external.
