# Lake Nyos | Portrait opening, V4

An eight-second English animation study in five shots. The spectator sees the window open, follows the witness's gaze, then discovers where the moving cloud began. This is a separate 9:16 shot design. The V3 landscape cut is preserved.

## Shot and performance notes

| Frames at 30 fps | Action | Sound |
| --- | --- | --- |
| 000–047 | The witness reaches for the brass pull with spread fingers, grips it and opens the shutter. A little recoil stops the slide. Cool light catches the face and wrist. | Sleeve rustle, two brass ticks, wooden slide and stop on “window”. Night air builds. |
| 048–064 | Cut in on “watching”. Her eyes narrow, open wide and track down. The head recoils, the earring follows. | Soft accent on the recoil. |
| 065–132 | Look through the opening. The illustrated gas layer descends through bends in the valley towards the lit houses. | Moving air and a low rumble crest in the pause after “downhill”. |
| 133–165 | Return to the witness on “Now imagine”. She blinks and looks back uphill. | Briefly damp the exterior, two soft thuds. |
| 166–239 | Reveal the disturbed lake, then show its position above the valley. The location settles over the last beat. | Water and a few wing beats. |

**Editorial limits.** The observer is fictional and the terrain is illustrative. The blue mist makes the motion of invisible carbon dioxide legible. The moon, response of the birds and ripples are dramatic details. The first-person invitation to imagine the event comes from the existing episode's opening. See [the episode's research notes](../story.md) for cited accounts, including Kling et al., Science, 1987, https://doi.org/10.1126/science.236.4798.169.

## Rebuild

Run from the root of the studio project. A source archive accompanies the review MP4. It includes the media required for rendering. The public GitHub branch tracks code, design and verification. Keep the two location paintings in `episodes/nyos/short/assets/` and the voice master and timing data in `episodes/nyos/voice/`.

Tested with Python 3.12, NumPy, SciPy, Pillow, GCC 14 with OpenMP, Cairo, librsvg, GObject, Fontconfig, Open Sans ExtraBold, DejaVu Serif and FFmpeg 7.1 with libx264 and AAC on Linux. For a macOS build the compiler must support OpenMP and the Python renderer must find the native libraries.

```bash
python3 -m pip install numpy scipy Pillow
python3 episodes/nyos/short/checks.py
python3 episodes/nyos/short/edit.py --preview -o exports/nyos-v4-360p.mp4
python3 episodes/nyos/short/edit.py -o exports/nyos-v4-portrait.mp4
python3 episodes/nyos/short/checks.py exports/nyos-v4-portrait.mp4
```

Choose unused output names. Each render includes a sibling `.stems` folder. Add `--clean` to omit both open captions and the location title. A phrase-based SRT is provided for editors. The burnt-in version uses the original word timing, with different offsets for the two sentences. The second sentence starts at 4.496 s.

## Editing map and asset manifest

- `actor.py` draws a new vector character. Change the gaze, lids, brow, mouth and head keys here. Shoulder and moving wrist control a fixed-length two-link arm. The ring, scarf and hair respond to head motion.
- `interior.py` builds an animated set around the lamp, wooden frame and shutter. The moving brass pull shares a position track with the grip.
- `land.py` and `mist.cpp` drive the camera, glassy surface, birds, airborne flecks and a 22-layer procedural volumetric effect. The noise seed is fixed. The effect follows an art-directed path, without claiming physical simulation of the disaster.
- `stage.py` extends the existing studio renderer in `render.py`. It composites two original ImageGen background paintings, `room.png` (941 × 1672) and `valley.png` (1054 × 1492), with native output-size vector drawings. The reference video supplied direction for pacing and clarity. No pixels, audio, characters or layouts were extracted from it.
- `audio.py` edits the approved ElevenLabs George take and synthesizes original stereo Foley and ambience. There is no music. Stems contain separate voice, atmosphere and effects before the nonlinear master stage. The fonts and render tools are installed dependencies.
- `edit.py` controls the cut, caption groups, closing location and encode. `checks.py` validates the arm, camera, gaze, captions and rendered media.

## Media identification

| Asset | SHA-256 |
| --- | --- |
| room.png | 5cb3b80426395e381153dbf23c74a2d272dc73aa7ff18d01f5ba4a06f7a2f8eb |
| valley.png | 6f820eb6a794a947ce144003e0ca218c73d171f497c72bda0e2e7dfebead310c |
| george.mp3 | 5abb539215d14c77fcd7c977c2c1d16b6598f57c399712182ec33b5443f23076 |
| alignment.json | 57ef4ba2b8e75064d78a234e31c94f157448fa124726e5fd44a38e37ef6ff587 |
