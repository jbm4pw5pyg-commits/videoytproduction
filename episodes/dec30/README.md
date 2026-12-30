# Three true stories · 30 December 2026

The [museum heist](Gardner.md), [asteroid experiment](DART.md) and [Antarctic expedition](Endurance.md) have separate spoken scripts, shot plans, source locations and upload copy. Follow the links in each timed section to check the claim. The other story considered was the [Voyager 1 recovery](https://science.nasa.gov/missions/voyager-program/voyager-1/voyager-1-returning-science-data-from-all-four-instruments/). We chose one space story to keep the three settings distinct.

## Editorial choices

- In Boston the empty frames are the central question. The FBI page and the interview have the same publisher. The museum security director explains the 1994 decision in the interview. The positions at the desk are schematic. No culprit is named.
- In the DART story, distinguish the minimum required change, the first public estimate and the settled change. JPL reports 32 min 42 s immediately after the impact and 33 min 15 s after several weeks. The plot illustrates the measurement principle. Its curve, sizes, distances, orbit speed and lighting are illustrative.
- The survival claim covers the 28 men on Endurance. The star refers to the ship’s previous name, Polaris. The vehicle, route and underwater lighting are reconstructions. The search diagram represents an approximate offset.

## Source assets

Seven new illustrated sheets came from ImageGen. The local production checkout contains the sheets and the generated PNG plates. Use art.sha256 to verify the original files. The index ranges below match plates.sh.

| Sheet | Plates | Use |
| --- | --- | --- |
| plates.png | 0–1 | Empty frame, asteroid |
| objects.png | 2–4 | Stern detail, bell and spare insert |
| ice.png | 5–7 | Ship, ice camp and island coast |
| route.png | 8–10 | Sea, mountain and station |
| deep.png | 11–13 | Hull detail, seabed and wreck |
| boston.png | 14–16 | Facade, desk, restraints |
| gallery.png | 17–19 | Courtyard, frames, observatory |

The scripts animate original props, people, environmental motion and lighting with the studio renderer and [Lake Nyos V4 stage](https://github.com/jbm4pw5pyg-commits/videoytproduction/tree/bb3abd724266be870822fecf9abb00bf0824445c/episodes/nyos/short). The local Tonspur Atlas narrator reads Gardner and DART. Endurance uses the original George take recorded before the voice preference changed. Keep the existing take for this edit. The audio code mixes voice, synthesized ambience and Foley as separate buses, ducks effects and normalizes the final output. No library music is embedded.

The public code branch contains the scripts, timings, evidence, renderer, asset manifest and checks. Original art, audio recordings, generated media, service identifiers and the credit ledger remain in the production workspace. A checkout of the public branch alone will need the seven sheets, the reference clip and the original Endurance recording to rebuild the complete set.

## Rebuild in a separate working copy

Start in episodes/dec30 with FFmpeg and ffprobe, ImageMagick 7, a C++17 compiler, Cairo, librsvg, Open Sans ExtraBold and DejaVu Serif Bold. Use Python with NumPy, Pillow, SciPy and PocketSphinx 5.0.4. Set up [Tonspur](../../voice-studio/README.md) once. The existing recording goes at george.mp3 and the reference at ../../exports/nyos-v4-portrait-review.mp4. For pictures alone, the recorded word timings are already included. The full rebuild writes to ../../exports/Dec30.

```bash
bash plates.sh
g++ -std=c++17 -O3 -shared -fPIC water.cpp -o water.so
python production.py cover
python production.py test
python checks.py
../../voice-studio/.venv/bin/python local.py
for i in 0 1 2; do python align.py "$i"; done
python plan.py
python endurance.py proof 32 47.7
bash contacts.sh
python endurance.py
python gardner.py
python dart.py
python sound.py 2 0 1
for i in 2 0 1; do python audit.py "$i"; done
for name in Gardner DART Endurance; do python review.py "$name"; done
python verify_delivery.py
```

The timing files correspond to the current voices. For a new take, refit the paragraph boundaries, shot changes, effect cues and end frames. Test movies and all hidden video files are intermediate material. Only use the muxed MP4 with its matching QA digest. The code never publishes or requests another paid recording.
