# You vs You

Could You Survive Being Hunted by Yourself? is an original English-language animated thought experiment. The main film runs 45.2 seconds. It introduces a series direction requested by the channel owner. Start with an impossible personal challenge, give the viewer a rule and let a recognizable habit decide the outcome. The characters, actions and outcome are fictional. The episode makes no claim about real tracking ability or actual hotel security.

## Storyboard

| Time in seconds | Action | Sound |
|---|---|---|
| 0–2.62 | Mina and her double at a door. The red coat identifies the hunter. | Air rush and impact |
| 2.62–7.54 | The original takes off with a day to spare. Her memories transfer to the double. | Shoes, heartbeat, scan |
| 7.54–11.74 | The rooftop hiding place fails. | Wind, reveal |
| 11.74–17.87 | A coin decides the train direction. | Coin ring, train hiss |
| 17.87–22.16 | A random key reveals room 42. A long hallway establishes the scale. | Key rattle |
| 22.16–28.63 | The clone enters the hotel. She gets one guess before midnight. | Footfalls and clock |
| 28.63–35.30 | The original looks through the peephole. The double passes and stops. | Clock and pulse |
| 35.30–41.88 | Four knocks from the hall. Two reflexive taps answer from the room. | Left taps, spoken question, right taps |
| 41.88–45.20 | The double identifies room 42. Mina covers her face. | Reveal, voice, final impact |

## Production

The camera, limbs, inverse kinematics, face rig and typography build on the channel's Flight Nine and Lake Nyos work. The locations and cover were made with ImageGen for this episode. The two environment sheets are drawn as separate locations with the camera framing a single panel at a time. Character, prop and contact animation uses editable SVG geometry. The cover is a separate illustration based on a frame of the animation. No clips, artwork, recordings or music from the reference channels were used.

The private project bundle includes the selected ElevenLabs George recording, the image assets and the local studio dependencies. One delivered recording cost 676 credits. The edit inserts two silent gaps in existing pauses for the knock exchange. The narration is otherwise continuous. Effects and room sound are generated locally in sound.py. No music. No credentials in the archive. The GitHub branch records the production notes and checks. All episode files are in the private project archive.

## Reproduction from the project archive

Use Linux with Python 3, Pillow, NumPy, SciPy, Cairo, librsvg, GObject, fontconfig, Open Sans ExtraBold and FFmpeg with libx264 and AAC. Start in the extracted project root. Use a fresh destination for each render.

```bash
cd episodes/hunt
python review.py
python sound.py output
python film.py output 1080
python social.py output/You-vs-You.mp4 cover.png
python review.py output/You-vs-You.mp4
python review.py output/You-vs-You-Shorts.mp4
```

The two complete versions share the same animation. For the Shorts version select the frame at 45.5 seconds in the mobile app to use the poster. The ordinary export ends on the character. The SRT provides optional grouped English captions in addition to the word highlighting in the artwork.
# You vs You · Review

Full-length preview pending continuous human playback. The fictional Short includes 23 shots. The edit uses stylized two-dimensional movement and deliberately exaggerated reactions. The walk cycles and hand contact are illustrative. No channel owner approval recorded.

The 36.67 second test edit informed the visual and sound revisions. Raised the titles, changed the foreground hand at the key reveal, extended the coat below the peephole insert and softened footsteps to distinguish them from the knock exchange. The spoken track and the whole final AAC mix were heard in overlapping windows. The review included the reference sheet from Lake Nyos, five frames per shot from the finished export, both sides of each cut and the cover at 45.5 seconds.

35 earlier tests and five episode tests passed. The subtitle check uses frame positions to account for the highlight anticipating the spoken word, including the short article before 24-hour. Both MP4 files decoded fully with FFmpeg error checks. No adjacent frames in the story were identical at the review resolution.

| Version | Frames | Duration | Integrated loudness | True peak |
|---|---:|---:|---:|---:|
| Clean ending | 1356 | 45.2 s | −15.92 LUFS | −2.40 dBTP |
| With cover | 1374 | 45.8 s | −15.88 LUFS | −2.40 dBTP |

Both files contain 1080 × 1920 H.264 at 30 fps and 48 kHz stereo AAC. Durations match. Measurements and shot contact sheets are in the private source archive.
