# The Night a Lake Released a Deadly Cloud

Opening question: How could a quiet lake send a deadly cloud downhill?
The visual style is stylized documentary illustration. The observer at the window is fictional, and the window scene is a dramatization. No graphic deaths are depicted.

| Scene | Narration | Picture and sound |
| --- | --- | --- |
| Window | Imagine opening your window and watching a cloud move downhill. Now imagine it came from a lake. | A hand unlatches and opens a shutter. A faint ground-hugging layer moves between the trees. Interior room tone, a brief latch and wooden hinge. |
| Lake | In August nineteen eighty-six, Lake Nyos in Cameroon released a massive cloud of carbon dioxide. | Pull out above the crater lake. Identify the lake and date. The illustrative layer flows across the low rim. |
| Depth | Carbon dioxide had been building up in the deep water. Under pressure, the gas stayed dissolved. | Follow the lake down through the cross-section. Labels identify dissolved carbon dioxide and deeper water. |
| Gas release | When deep water began to rise, the pressure fell. Bubbles formed. They pulled more water upward, releasing even more gas. | Show bubbles forming during ascent and an accelerating feedback loop. Use an illustrative schematic with a restrained rising rumble. |
| Valley | The gas spread into low ground, where it could displace breathable air. More than seventeen hundred people died. | Trace the valley flow from above and hold the final frame. No imagined victims and no gas-as-smoke claim. |
| Aftermath | Engineers later installed pipes that draw deep water upward and let the gas escape gradually. The lake looks quiet again. This time, someone is watching. | Return to daylight with the degassing pipe in focus. Soft water ambience. |

## Evidence and editorial limits

- Kling et al., *The 1986 Lake Nyos Gas Disaster in Cameroon, West Africa*, Science (1987). Checked the Europe PMC abstract for the date, dissolved carbon dioxide in deep water, asphyxiation and the count of at least 1,700 victims. https://doi.org/10.1126/science.236.4798.169
- Kling et al., *Degassing Lakes Nyos and Monoun: defusing certain disaster*, PNAS (2005). Checked the Europe PMC abstract for high gas pressure at depth and controlled degassing beginning at Nyos in 2001. https://doi.org/10.1073/pnas.0502274102
- The 2025 review, *Carbon capture from controlled degassing of deep meromictic lakes*, describes removing trapped CO₂ through a pipe. https://doi.org/10.1016/j.scitotenv.2025.178547
- The exact trigger of the 1986 release is omitted. The haze overlay and cross-section represent an invisible CO₂ flow and the physical process schematically. They are not scale models.

## Build and media

Use Python 3, FFmpeg and ffprobe, NumPy and SciPy, plus native Cairo, librsvg and GObject. Run `python episodes/nyos/build.py --voice-dir EPISODE_VOICE_DIR -o exports/nyos-v1-review.mp4` from the repository root. The voice directory can hold an aligned George master (`george.mp3` and `alignment.json`) or named narrator takes for each of the six beats. Add `--excerpt` to check the opening, or `--preview` for a lower-resolution render. Source recordings and exported video files are delivered separately.

The arm, shutter, crater illustrations, stylized valley and degassing pipe are original vectors. Effects and background layers are original nonmusical sound generated locally. English narration was generated with the approved ElevenLabs George voice. The edit uses the actual word alignment to choose the six scene boundaries.
