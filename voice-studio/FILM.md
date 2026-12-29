# Alcatraz · 7:12 · Atlas

The companion branch contains the existing Alcatraz project. This edition replaces the speaker throughout. A single Atlas voice reads all 102 narration blocks, including the 61 previously unvoiced inserts. No previous voice stem enters the new mix. The independent Short stays unchanged. No publishing or service credit charges are part of this edit.

Run from voice-studio with Python 3.12, the project dependencies including SciPy, the existing film assets and stems, FFmpeg and ffprobe. The episode code lives under episodes/rock on the Alcatraz branch. Restore the earlier extended MP4, sound effects, original score and room tone before mixing. See the accompanying episode README for source provenance.

```sh
.venv/bin/python alcatraz.py
.venv/bin/python mix_film.py
```

Recordings are cached by scene index in .takes. Use a fresh cache when changing language, script, timings, model or style. The film edit uses the source frame plan, matching text and phrase boundaries. It permits small timing adjustments using separate phrase starts, pitch-preserving tempo fit and audio fades. The regular import in the studio does not recreate a locked film timeline.

The export in exports/Alcatraz-Atlas passed full decoding with H.264 video copied from the original edit, 12,960 frames at 30 fps, 1920 × 1080 and 48 kHz stereo AAC. Integrated loudness was −16.02 LUFS with true peak −4.77 dBTP. The maximum pause between clips was 2.144 seconds. Full spoken copy matches the prior transcript with time labels removed. Audio was spot checked including the intro, vents, fast phrases and resolution. A real-time screening of all scenes was not performed. The graphics and their baked captions retain their original timing. A new SRT follows the voice by passage.
