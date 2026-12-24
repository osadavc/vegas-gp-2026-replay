# The sound of the race

Each of the 21 starters has a separate engine in `src/audio/vegas.worklet.js`. The audio clock drives the cars between picture updates. A click or key press enables audio. The volume, crowd and radio options live in the player bar. M mutes the replay.

## Engine recordings and race timing

The replay uses the [Las Vegas onboards](https://www.youtube.com/watch?v=AEPr1TWEKhw), [Bahrain practice starts](https://www.youtube.com/watch?v=LJ7YwlN15gs) and [Spa trackside recordings](https://www.youtube.com/watch?v=CBNo1GQA8JI) already in the local research folder. No video soundtrack runs under the replay.

1. `track_rpm.py` finds the revs heard in each source. `align.py` matches the Vegas sections to a car and race time. `orders.py` measures how the engine changes with throttle and RPM.
2. `bank.py` resamples short sections by crank angle. It aligns the firing harmonics, retains variation around them and reconstructs diffuse noise with fresh phases. Overlapping 32-cycle windows form a circular texture covering 128 firing cycles. Each engine has separate coast and drive textures at several rev ranges. The worklet interpolates between them at a common crank angle.
3. `drive.py` estimates gear ratios from steady parts of each car's feed. It bridges gear changes with road speed and measured slip. During braking, a stale gear reading can be corrected when the revs and road speed fit a lower gear. The shift timing includes a 70 ms correction measured against the onboards. Pedals and wheel speed are stored at 10 Hz, gear changes at individual timestamps. The original visual telemetry is unchanged.
4. The motor reads its texture at the resulting RPM. Wind, road rumble and transmission noise follow road speed. The throttle position controls how hard an upshift cuts the exhaust. The change in revs controls the downshift blip.
5. Speed, braking and the rate of turn determine tyre scrub. The car's lateral position and the kerb map determine when a tyre rides the painted edge. Sparks, slides and dust have independent levels and can overlap. Tyre slip and wheel contact are estimates from the replay data.

**Limits.** These are resynthesized sounds. The index of exterior recordings by engine family is an estimate. Seven teams have their own onboard material. Williams uses the Mercedes mic, Cadillac uses Ferrari and Racing Bulls uses Red Bull. Aston Martin uses Alpine as a substitute because there is no clean Honda source here. Low revs have less reference material than the straights. Shift timing between feed samples, the strength of the surface sounds and the mix are estimates.

## Listening positions

The audio thread keeps separate rolling exhaust and air buffers for each car. For each listener it estimates where the car was when the sound left it, reads the delayed signal and applies distance filtering, direction, ground reflection and differences in arrival time and level between ears. Early stereo reflections and a diffuse tail approximate the street walls. Small picture timing corrections are spread over time to avoid pitch jumps.

TV crossfades between trackside microphones with a quiet feed from the featured car. Chase blends the exhaust with that car's onboard mic. Helmet, nose and rear positions change the filtering or wind level. Each onboard channel also receives the exhaust reflected from its side of the street, delayed according to the distance to the barrier in `track.json`. The rear camera swaps sides. Helicopter and map use a virtual mic behind and above the featured car. Engine audio fades down at 4×. The race is quiet at 8× and 16×. Radio plays up to 1× and one-shot effects up to 2×.

## Other sounds

| Sound | Source | Treatment |
|---|---|---|
| Cheering | Roman Kurochkin, Tbilisi stadium, archive.org `aporee_56023_64048` | Looped stands and a separate crowd reaction near lead changes and incidents |
| Talking crowd | D. D. Teoli Jr., archive.org `CrowdTalkingLoudlyD.D.TeoliJr.` | Loop |
| Pit crew | Maciej Janasik, Poznan tyre shop, archive.org `aporee_18693_21699` | Jack latches, pneumatic release and separate wheel, hub and wrench cues at each corner |
| Fireworks | New Year in Lisbon, archive.org `aporee_51753_59116` | A short report per shell and a longer tail for bigger bursts, filtered and delayed by distance |
| Bodywork and barrier | Existing impact effects from OpenAI Sound | Placed at the two collisions and the wall contacts of Pérez and Russell |
| Car off the jacks | Poznan tyre shop and the existing Sound barrier recording | Layered drop with separate front and rear timing |
| Radio | 16 Formula 1 messages in `public/audio/radio.json` | Streamed from Formula 1, requires internet |

## Rebuild and listen

The generated files are in `public/audio`. A normal build needs no raw recordings, Python or downloading. To regenerate from the local research files, run these commands from the project root.

```sh
uv run --with numpy python data/scripts/audio/drive.py
uv run --with numpy --with scipy python data/scripts/audio/bank.py
uv run --with numpy --with scipy python data/scripts/audio/sounds.py --detail
```

The first command uses the ignored OpenF1 feeds in `data/raw` and the tracked revs. The second also needs the local 48 kHz stereo WAVs named `race_onboards`, `pstart_bahrain26` and `track_spa26b` under `research/audio/wav`. The binary layout is in `motors.json` and `src/audio/race.ts`. Each row in `motors.bin` contains 128 × 256 little-endian signed 16-bit samples with a scale of 4096. `tables.py` supplies the wind and exhaust noise spectra in `engine.json`. `sounds.py` trims the crowd, wheel guns and fireworks.

The third command uses ffmpeg, the workshop, stadium and Lisbon recordings under `research/audio/free` and the checked-in `barrier.m4a`. It rebuilds the seven short mono WAVs and the crowd reaction. Omit `--detail` to rebuild the older ambience, wheel guns and fireworks as well.

- Run `node data/scripts/audio/check.mjs` with the local server running. The test meters the Chrome mix through launch, mute, a pit stop, seeks, pause, fast-forward and finish. It disables external radio.
- Run `bun data/scripts/audio/render.ts /tmp/seat.wav 20 12 inside:3` for an offline engine render, or `bun data/scripts/audio/render.ts /tmp/pass.wav 475 9 beside:3:12` for a trackside pass. Add `solo` to isolate the selected car.
- Run `uv run --with numpy --with scipy python data/scripts/audio/compare.py` with the local WAVs to compare 24 sections of real onboards to the same driver and race time. These recordings also inform the engine bank. The comparison checks timing and spectral balance on known clips.
