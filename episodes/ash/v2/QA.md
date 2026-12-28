# Flight Nine V2 review

Both complete edits are available for channel review. The channel owner rejected V1. [The main branch quality rules](https://github.com/jbm4pw5pyg-commits/videoytproduction/commit/826703ba15cf4bb8c4a579fcf9306620ee5118d1) preserve the criticism and the Lake Nyos V4 minimum. The new edit has no recorded owner approval yet.

## What changed and what was checked

- Two complete ElevenLabs George readings were auditioned. The second runs unbroken at its original speed. Listening covered the full encoded main mix in overlapping windows, including the electrical effects, loss of power, restart and last line. George remains intelligible through the effects. There is no change of narrator.
- A 34.5 second preview preceded the production render. Corrections included the engine attachments, framing during the glide, pilot placement, arm visibility, gauge placement, titles and engine state timing. The archive compares six events with V1.
- The four inlets face the nose and the exhausts face aft. A projection test checks each engine from seven positions. The same geometry drives the cabin, exterior and approach shots. The blue arcs fade during the loss of power. The rotor decelerates and turns in the passing air.
- The wide flight deck establishes the windscreen, weather, overhead panel, two pilots and controls before the instrument inserts. The warning lamps and needles follow the failures and restarts. The second engine shuts down again. The illustrated panel and cutaway are explanatory approximations. The people and gestures are fictional.
- The cutaway shows deposits building on guide vanes, cooling and breaking free. The approach has extended gear. The main wheels touch first. The last shot follows the passenger's hand from the window to her chest.
- Visual review covered five key frames for each of the 25 shots, both sides of each cut and a separate sequence of all 1,575 frames at thumbnail size. FFmpeg also decoded the film at playback speed. A continuous human viewing with synchronized sound is still outstanding. Treat the full-length export as a preview for that review.

## Technical checks

The studio and earlier episodes passed 28 regression tests. All seven V2 tests passed in the working tree and again in a separate copy of the project. They cover voice identity by file digest, caption coverage, aircraft geometry, engine sequence, reach, wheel contact and motion in each shot. The companion SRT has 29 cues.

Both deliverables decoded in full with FFmpeg error checks. Both are 1080 × 1920 at 30 fps with H.264 video and stereo AAC at 48 kHz. Audio and picture durations match. The Shorts edition adds 18 cover frames. Its cover was checked at 52.8 seconds.

| Export | Seconds | Frames | Integrated LUFS | True peak dBTP |
|---|---:|---:|---:|---:|
| Main | 52.500 | 1575 | −15.93 | −3.66 |
| Shorts | 53.100 | 1593 | −15.89 | −3.66 |

The narration, ambience, Foley and master WAV files all contain signal and stay below full scale. No consecutive reduced frames matched exactly in the main film. The private project archive contains the shot sheets, comparison, checksums, motion sheets and machine-readable measurements. See [production notes](README.md) for sources, scene times and reproduction commands.

## SHA-256

- Flight-Nine-V2.mp4 `246d0bd4cecbbfda13dc4b6de88121266af6427b9f668effee75a2cfce86605b`
- Flight-Nine-V2-Shorts.mp4 `3ed16b6cf333738fd274295e75a18bd65036011f7f56f7a656e3e694087d6f00`
