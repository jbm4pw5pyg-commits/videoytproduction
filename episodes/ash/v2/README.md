# Flight Nine V2 · 52.50 seconds

The first Flight Nine cut was rejected by the channel owner. Its narration switched voices, the illustrated engines appeared to point the wrong way, and a detached instrument graphic failed to establish a believable flight deck. [The channel requirements on main](https://github.com/jbm4pw5pyg-commits/videoytproduction/commit/826703ba15cf4bb8c4a579fcf9306620ee5118d1) record that rejection. The approved visual reference remains the opening of Lake Nyos V4.

## Changes throughout the film

The passenger now sits in an illuminated cabin. Her view uses the same aircraft geometry as the exterior shots. A depth buffer resolves overlap between the hump, wings, pylons and engine pods. The camera moves independently of the airframe. The four turbine axes are defined in aircraft coordinates in metres. The positive x direction points to the nose. The inlet lip is at x + 0.02 and the rear nozzle is at x − 5.91 relative to each engine's mounting origin. The right and left engines use the same mesh and axis. Fan rotation decays into windmilling after a flameout.

Wide and detailed cockpit shots use separate paintings and animated analog dial faces. Two fictional crew members in the front seats, a reaching arm, a live instrument cluster, warning lights and discharges across the windshield connect the detail views to the room. No real person is portrayed. The interior cutaway shows moving gas, ash, stationary guide vanes and downstream rotor blades. Thrust returns with the first engine relight. The touchdown shot tracks the wheels against the runway. Mina returns for the final beat.

## Voice and mix

The English text lives in script.txt. ElevenLabs George, the same standard voice and multilingual v2 model used on the approved Lake Nyos production, narrates all 25 shots. Two recordings were reviewed. The second runs continuously without rearrangement or stretching. The edit adds a 180 ms lead. The time marks in cut.py were set by ear and checked against detected speech pauses. Grouped numerals use a single highlight. The English SRT follows the same edit. Cabin pressure noise, the four decelerations, electrical crackle, plume, rotor noise, relay clicks and landing effects are synthesized separately in mix2.py. There is no music. The previous synthetic voice track is neither required nor mixed in.

## Sequence

| Seconds in | Visual event | Sound cue |
|---|---|---|
| 0.00 | Mina sits up, follows a glint and touches the window molding. | Cabin and sleeve, soft contact |
| 2.76 | The wing and both port engine inlets appear in the passenger view. | Whine and static |
| 4.98 | Cut outside to the starboard outer engine. Light fades and the fan slows. | First surge |
| 6.63 | Both pilots in the flight deck. A hand is over the power levers. | Second power loss |
| 7.74 | Engine instrument needles fall and warnings illuminate. | Final two decelerations |
| 9.36 | The reflected blue glow goes out on Mina’s face. | Wind and low pulse |
| 10.77 | Front three-quarter pass and date. | Exterior air |
| 13.96 | Camera tracks the airframe as it glides. | Wind rises |
| 17.45 | Crew lean toward the windscreen. Electrical discharges cross the view. | Static |
| 20.53 | Column of ash rises over Galunggung. | Rumble and fragments |
| 22.96 | Cloud obscures the approaching aircraft. | Air rush |
| 24.55 | Dust crosses the intake rim as the camera moves in. | Rotor swell |
| 26.22 | Granules glow inside a section of the hot gas passage. | High filtered hiss |
| 27.60 | Deposits narrow the gaps between the vanes. | Flow weakens |
| 30.97 | The aircraft emerges beneath the cloud. | Wind |
| 33.41 | Hot surfaces lose their glow. | Hiss recedes |
| 36.42 | The glassy crust fractures into the moving gas. | Brittle crackle |
| 37.89 | An altimeter in the main panel indicates altitude loss. | Low ticks |
| 40.02 | A hand reaches the levers. | Control contact |
| 41.23 | The first engine spins up. | Rising pitch |
| 42.62 | Four columns of analog instruments recover. | Relay closures |
| 44.17 | The second column drops again. | Whine falls |
| 46.10 | Forward approach with gear down and landing lights on. | Jet pass |
| 47.83 | Main wheel contact, brief spray, then nose lowers. | Tires and touchdown |
| 50.19 | Back to Mina. Her hand moves from the window to her chest. | Cloth and quiet cabin |

## Evidence and limits

- [BBC News interviews](https://news.bbc.co.uk/2/hi/uk_news/magazine/8622099.stm) cover the night of June 24, 1982, the unusual glow, four failures, solidifying deposits and restart, a further engine problem, and the landing. The loss of altitude in that account is 37,000 minus 12,000 feet, or 25,000 feet.
- [Radio New Zealand](https://www.rnz.co.nz/news/national/469560/forty-years-on-passengers-remember-aviation-miracle-after-mt-galunggung-eruption) records passenger and crew accounts of the descent, Galunggung ash and survival.
- [CNN’s explainer](https://edition.cnn.com/2010/TRAVEL/04/15/volcanic.ash.aviation.explainer/index.html) summarizes Airbus guidance on deposits on turbine vanes disturbing gas flow.
- [Flight chronology](https://en.wikipedia.org/wiki/British_Airways_Flight_009) supplies further detail on the blue glow and the later shutdown of engine two.

This is a stylized reconstruction. The crew movements and passenger reaction are staged. Instrument layouts, gauge readings, colored light, internal engine section, livery, flight path, relative timing and geography are illustrative. The blue arcs suggest the reported glow. Air continued moving through the engines. The narration's “quiet” refers to the loss of powered thrust. No procedures are offered for use in flight.

## Reproduction and asset manifest

Use a fresh output directory from the archive root on Linux. Requirements are Python 3, NumPy, Pillow, SciPy, a C++17 compiler, Cairo, librsvg, GObject, FFmpeg and ffprobe with libx264 and AAC, Fontconfig with Open Sans ExtraBold and DejaVu Sans. No online access or new speech generation is needed to reproduce the project from the full handoff. The repository records source and review notes. Audio and images live in the private project archive.

```bash
python episodes/ash/v2/review.py
python episodes/ash/v2/master.py --width 270 -o exports/review.mp4
python episodes/ash/v2/master.py -o exports/Flight-Nine-V2.mp4
python episodes/ash/v2/social.py exports/Flight-Nine-V2.mp4 episodes/ash/v2/cover.jpg
python episodes/ash/v2/review.py exports/Flight-Nine-V2.mp4 qc/base
python episodes/ash/v2/review.py exports/Flight-Nine-V2-Shorts.mp4 qc/mobile 1593
```

- Original V2 work includes aircraft.cpp, the camera, rewritten scene logic, captions, timing, audio edit, regression checks and review. The landscape, 3D noise field and character rig use existing Animation Studio materials. The studio's earlier stage and IK helpers are included.
- The four new environment paintings are original ImageGen outputs. The artwork in the parent assets folder and cover.jpg are the previous original Night Flight paintings and Short cover. Motion is rendered independently using procedural effects, articulated characters, the depth-buffered aircraft and animated mechanical parts.
- george.mp3 is the selected ElevenLabs narration. Sound effects are locally generated. System packages and typefaces are external. No credentials, source download links or service sessions are included.
- Use the ordinary video for a clean ending or the Shorts copy to select the cover around 52.8 seconds. The extra 18 frames are intentional.
