# Changelog

## v1.0.0 — 2026-11-28

First release. Nanini is a fluffy white kitten for the Touch Bar, built on the engine of [nyan-touchbar](https://github.com/lahoal/nyan-touchbar) v1.3.0.

### The cat

- A sitting companion drawn on a 40×30 px grid at 2× (the full height of the Touch Bar), with a light anime touch: tall eyes without outlines, big pupils, blush, an "ω" mouth and a soft lilac outline.
- Fluffy silhouette: tufts along the flanks, a chest ruff, a thick tail and ear tufts.
- A 12-second JRPG-style idle (96 frames at 125 ms): breathing, blinking, looking left and right, an ear flick and a slow blink.
- A new **greeting** state: the cat waves its paw for 4 seconds when you come back after 5 minutes away or when the display wakes up. The paw is part of the cat's silhouette.
- All of nyan-touchbar's moods, redrawn for the cat: music (with a paw tapping to the beat), terminal, design, writing, chat, games, video, microphone, camera, low battery, charging, late night, morning, idle, high CPU, hot Mac, offline and the special dates.

### Engine changes from nyan-touchbar

- Strips can have any number of frames: the plugin reads it from the strip width. The cat uses 96-frame strips; the media panel and the transient effects keep 12-frame strips at 90 ms.
- The cat has poses (idle, tired, asleep, music, greeting, facing forward, puzzled, tongue out) chosen by priority, and the background is its own layer.
- Head accessories are drawn once per pose family, so they stay on the head as it breathes and turns.
- The pose, zone and family rules are written once in `generar.py` and copied into the plugin, so the README previews and the plugin always agree.
- Removed the speed-up on next/previous: a sitting cat doesn't run.
- Own identifier (`io.github.lahoal.nanini`), BTT variable (`nanini_forzar`) and settings folder (`~/Library/Application Support/Nanini/`), so it can be installed next to nyan-touchbar.

### Verified

- `zsh pruebas/correr.sh`: builds like BTT and passes 78 behavior tests (poses, families, priorities, greeting, panel, frame timings, gestures, triple tap, mood-change burst, paused instances).
- Installed in BTT 6.958 on an M1 MacBook Pro (macOS 15.7) and recorded on the real Touch Bar going through eight moods.
