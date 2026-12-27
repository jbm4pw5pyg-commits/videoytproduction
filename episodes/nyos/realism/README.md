# Lake Nyos dimensional reconstruction

This revision replaces the hand-drawn window shot and all exterior scenes with original animated Blender sets. The camera, hinge, materials, lighting, terrain, tree crowns, surface normals and pipe are editable geometry or shaders. Four short shots were ray-traced on CPU in Cycles. The diagram remains explicitly schematic and now shows bubbles appearing, growing and accelerating in sequence.

The location and building are reconstructions for the documentary, not satellite-derived geometry or historical footage. The visible haze illustrates the flow of otherwise invisible CO₂. The original, authorized ElevenLabs George take and original audio mix are kept at their original positions.

## Reproduce from the repository root

Use Blender 4.3, Python 3, FFmpeg with libx264 and drawtext, Cairo/librsvg through the existing renderer, Pillow and NumPy, and the CPU library from the official Open Image Denoise 2.5.1 Linux release. The compiled denoiser isn't bundled.

Set `WORK` to an empty writable directory and `OIDN_LIB` to the absolute path of `libOpenImageDenoise.so.2`. Add the containing directory to `LD_LIBRARY_PATH` when needed. The Nyos production package supplies `episodes/nyos/voice/alignment.json` and the George audio take. Use the existing 46-second review MP4 as `AUDIO_REFERENCE`. Only its audio is used.

```bash
set -euo pipefail
REV=episodes/nyos/realism
for spec in window:149:4 lake:154:8 valley:177:8 day:273:8; do
  IFS=: read -r name frames stride <<< "$spec"
  mkdir -p "$WORK/raw-$name"
  blender -b -t 3 -P "$REV/scene.py" -- --shot "$name" --size 640 \
    --frames "$frames" --stride "$stride" --engine cycles --samples 5 \
    --output "$WORK/raw-$name" --blend "$WORK/$name.blend"
  python "$REV/denoise.py" --library "$OIDN_LIB" \
    --output "$WORK/$name-frames" "$WORK/raw-$name"/*.png
done
python "$REV/atmosphere.py" "$WORK/window-frames" "$WORK/window-atmosphere"
python "$REV/section.py" "$WORK/sections.mp4"
python "$REV/assemble.py" --align episodes/nyos/voice/alignment.json \
  --source "$AUDIO_REFERENCE" --sections "$WORK/sections.mp4" \
  --work "$WORK" --output exports/nyos-v3-3d-review.mp4
```

The Blender reconstruction was sampled at 640 × 360 and upscaled during conform. The window uses one actual render every four output frames. The slower exterior moves use one actual render every eight frames, with motion-compensated interpolation filling the gaps. The diagrams are rendered at native 1920 × 1080/24 fps. For native full-frame sampling, render each Blender shot at 1920 width with stride 1 and ingest that sequence at 24 fps. The low-sample reconstruction remains visibly CG.
