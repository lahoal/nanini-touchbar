# Changelog

## v1.1.1 — 2026-11-30

- The front paws are no longer always visible. They only come out for a gesture: the wave (greeting, triple tap) and the paw tapping along with music. At rest the close-up shows the chest ruff instead.

## v1.1.0 — 2026-11-29

### Close-up

- The cat is drawn closer, on a 52×30 px grid (was 40×30): a bigger head (radius 11, was 9), 6×6 eyes, a wider blush, and both front paws resting whole at the bottom edge. The haunches are now out of frame; the chest ruff, the shoulders and the tail stay.
- The play/pause button is 20% narrower (48 pt, was 60) and the panel is 54 pt (was 66), so the cat gets 52 pt and the widget stays 106 pt wide.
- Rounded corners (8 pt, continuous curve) on the whole widget, for a gentler edge against the black Touch Bar. The README previews show them on black.
- Accessories, stars and corner icons moved to fit the bigger head and the wider frame (headphones, glasses, tie, controller, sweat, coffee, notes, zzz, chat bubble, battery, bolt, question mark, confetti).

### Greeting

- A triple tap on the cat now makes it wave its paw for 4 seconds. It still hides or brings back the decorative moods as before.
- The greeting now wins over sleeping: if you wake it at night, it waves first and then goes back to sleep.

### Verified

- `zsh pruebas/correr.sh`: 83 tests pass (5 new: triple-tap greeting, greeting over sleep, rounded corners). "Greets when you come back from idle" reads the real idle time, so it fails if the Mac has had more than 5 minutes without input during the run (on v1.0.0 too).
- Installed in BTT and captured on the real Touch Bar: close-up, 48 pt button and rounded corners as in the previews.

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
