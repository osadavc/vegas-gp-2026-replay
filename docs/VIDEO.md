# Real footage: the target for the picture
The owner asked for the replay to match real F1 footage as closely as possible. Videos are in `research/video/` (reference only: never copy footage,
frames or audio into `public/`). Do not download more yourself; ask the lead. "2026 onboard race" videos made with a game (F1 26) are not evidence.

| File | What it is | Use it for |
|---|---|---|
| `quali2026_highlights` | Official Las Vegas 2026 qualifying, 8 min | Broadcast cameras, T-cam of many cars, liveries, helmets, walls, gantries |
| `q2026_verstappen_helmet` | Verstappen's helmet camera, one Las Vegas 2026 lap | Driver's-eye view, cockpit, steering wheel, hands, visor |
| `q2026_antonelli_onboard` | Antonelli's full 2026 qualifying lap (1:33.893) from the T-cam | Master reference for the whole lap |
| `race2026_tsn_extended`, `race2026_top10_onboards` | The race, extended cut (16 min) and best onboards (`race2026_highlights` is not available) | How passes happened, broadcast look |
| `race2026_radio_rewind` | Race clips with radio, 17 min | More race angles |
| `f1academy2026_onboard` | Full lap in a slower car, 2026 | Clear view of road and walls |
| `walk_full_track`, `walk_oversteer` | People walking the lap by day (check the year) | Buildings, stands, barriers up close |
| `drone_fpv`, `drone_sphere`, `stand_pg1_views` | Aerial and grandstand views (check the year) | Layout, stands, crowd |

**Shared stills: `research/video/stills/<video>/<second>.jpg` (every second, 1280x720). Use these first; never decode a whole video yourself.**

Tools: `tools/frames.sh <video> <from s> <to s> <every s> <folder>` for stills; `tools/when.py --car 3 --s 1530 --lap 10` gives the race time when a car is
at a place; `tools/compare.sh out.jpg <video> <second> "t=..&cam=..&car=..&ui=0"` stacks the real frame over ours.

How to work: pick the frame, find the same place (`s`) and the same camera, compare, write down every difference, fix the biggest, repeat. Position the camera by
matching known points (barrier posts, gantries, corner shape), not by eye alone. Keep before/after pairs in `shots/compare/`.
