# Final export checks

| Film | Duration including cover | First cover frame (s) | Video frames | Words / cues | Voice | Mix LUFS / peak dBTP |
| ---- | ----: | ----: | ----: | ----: | ---- | ----: |
| Gardner | 69.300 | 68.500 | 2079 | 189 / 72 | Atlas | −16.04 / −1.82 |
| DART | 68.933 | 68.133 | 2068 | 189 / 73 | Atlas | −16.12 / −1.89 |
| Endurance | 82.200 | 81.400 | 2466 | 221 / 91 | George | −16.35 / −1.81 |

The three MP4s decode end to end. Each contains a 1080 × 1920, 30 fps H.264 image stream in 4:2:0 and a 48 kHz stereo AAC track. FFprobe measured the actual muxed files. The technical files for each film include a SHA-256 digest. The final 24 frames are the cover. The text of the SRT cues matches the complete spoken script on a whitespace-normalized comparison. Speech alignment is automatic and individual word boundaries are estimates.

## Review and fixes

The reference was the eight-second Lake Nyos V4 portrait clip identified in checks.py. The checks in technical.json are limited to silent tests. The final exports have separate reports in Gardner-QA.json, DART-QA.json and Endurance-QA.json.

- Gardner. The hand reaches the button, holds and withdraws with the bell cue. Checked fingertip approach and contact frame by frame and release in the video samples. The positions of the guards are an explanatory diagram. Light, particles and camera movement are subtle in the final return to the frame. The longest interval under the image-change threshold was 26 frame steps.
- DART. Corrected the solar panel attachment and adjusted tracking around the second body. Inspected approach, impact and ejecta in sequence. The flow of debris and the reaction arrows point in opposed directions. The flashes and signal cues illustrate the event. The light curve is a schematic.
- Endurance. Replaced an incorrect standing-mast depiction of the wreck. Added swell, near-side spray, hull motion, moving illumination and step contact on the snow. Inspected boat motion at 35.2 seconds and climbing at 44.9 seconds in the export, including all 30 frames of each selected second. People are small anonymous figures. The wreck retains its fallen spars.

Review used a full decode at presentation speed, sampled contact sheets across each complete film, both sides of scene changes, video excerpts and consecutive frames of key movements. The exported audio was heard from start to finish for each film. The visual review used samples. It did not include a continuous full-screen screening of all three films. No platform playback check is possible until a film is actually published. Delivery of a film does not imply publication.
