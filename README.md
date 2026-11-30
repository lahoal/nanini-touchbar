# Nanini for the Touch Bar

*[Leer en español](README.es.md)*

Nanini is a fluffy white kitten who lives in the MacBook Pro Touch Bar. It sits there keeping you company: it breathes, looks at you, looks around, flicks an ear and every now and then gives you a slow blink. Depending on what you're doing it puts on glasses, headphones, a beret or a hat, and when you come back to your Mac it waves at you. It's a [BetterTouchTool](https://folivora.ai) plugin, a sibling of [nyan-touchbar](https://github.com/lahoal/nyan-touchbar) with the same engine inside.

![Nanini idling: breathing, looking around and blinking](previews/normal.gif)

*Recorded on a real Touch Bar, going through several moods:*

![Nanini on a real Touch Bar: normal, greeting, music, terminal, design, games, late night and morning](previews/touchbar-real.gif)

What changed in each release: [CHANGELOG.md](CHANGELOG.md).

## The idle

A 12-second loop in the style of JRPG companions: it breathes the whole time, looks at you and blinks, looks to one side (eyes first, then the head), comes back, looks to the other side, flicks an ear and gives you a slow blink, which in cat language means affection. While idle it just sits; the paw only comes out to wave and to tap along with music.

## Moods

| | State | How it's detected |
|---|---|---|
| ![](previews/greeting.gif) | **Hello**: waves its paw for a few seconds | After 5 min without keyboard or mouse, when the display wakes up, or when you tap it 3 times |
| ![](previews/music.gif) | **Music playing**: happy eyes, head bobbing and a paw tapping to the beat | BTT variable `BTTCurrentlyPlaying` |
| ![](previews/terminal.gif) | **Terminal, editor or dev tool in front**: hacker glasses on a matrix background | `apps.json` → `terminal` |
| ![](previews/design.gif) | **Design app**: beret | `apps.json` → `diseno`, or a Penpot, Figma or Canva tab |
| ![](previews/writing.gif) | **Writing or office app**: pencil behind the ear | `apps.json` → `escritura`, or a Google Docs tab |
| ![](previews/chat.gif) | **Chat app**: typing bubble | `apps.json` → `chat` |
| ![](previews/games.gif) | **Game or launcher**: gamepad in its paws | `apps.json` → `juegos` |
| ![](previews/video.gif) | **Watching video**: popcorn | `apps.json` → `video`, or a YouTube, Netflix or Twitch tab |
| ![](previews/microphone.gif) | **Microphone in use**: headset | CoreAudio |
| ![](previews/video-call.gif) | **Camera in use**: headset and tie | CoreMediaIO |
| ![](previews/low-battery.gif) | **Battery ≤ 20 %**: faded background, tired eyes and a red battery icon | IOKit |
| ![](previews/charging.gif) | **Charging**: lightning bolt | IOKit |
| ![](previews/late-night.gif) | **Midnight to 6 AM**: nightcap and zzz | Clock |
| ![](previews/morning.gif) | **7 to 10 AM**: steaming coffee | Clock |
| ![](previews/idle.gif) | **5 min without keyboard or mouse**: falls asleep, in slow motion | `CGEventSource` |
| ![](previews/high-cpu.gif) | **CPU over 70 % for 3 s**: sweat drops and double-speed animation | `host_statistics` |
| ![](previews/hot.gif) | **Hot Mac**: tongue out and heat waves | `ProcessInfo.thermalState` |
| ![](previews/offline.gif) | **No network**: question mark, looking everywhere | `NWPathMonitor` |
| ![](previews/halloween.gif) | **Special dates**: witch hat (Oct 31), Santa hat (Dec 24–25), party hat with confetti (Dec 31 and Jan 1), chupalla (Sep 18–19)¹ | Calendar |

¹ September 18–19 are Chile's national holidays (Fiestas Patrias), and the chupalla is the straw hat of the Chilean huaso.

Accessories stack: with music playing and a terminal in front, Nanini wears the glasses, shows the notes and taps its paw.

![](previews/terminal-music.gif)

When two things want the same spot, a fixed priority decides (the `POSES` and `ZONAS` tables in `generar.py`, copied as-is into the plugin):

- Pose: greeting > asleep (late night or idle) > music > tired > tongue out > puzzled > facing forward (games, video, camera) > idle
- Head: headset > special date > beret > pencil > nightcap
- Paws and sides: gamepad > popcorn > coffee
- Top right: question mark > lightning bolt > battery > zzz > notes > bubble

Head accessories are drawn for each way the head moves (idle, asleep, music, still), so they follow the head as it breathes or turns.

## Media button

The same one as nyan-touchbar: a wide button to the right of the cat whose sky and colors follow the cat's background (blue, matrix green with a terminal, faded on low battery).

- **Tap:** play/pause.
- **Swipe right / left:** next / previous track.
- With no player, the button is a faint outline and tapping it counts as tapping the cat.
- It sends the system media keys, so it controls whatever is playing.
- When the mood changes, a burst of sparkles crosses the panel to the cat's head.

The widget is 106 pt wide: 52 for the cat (a close-up on its face) and 54 for the panel, with a 48 pt button. Its corners are rounded (8 pt) so it blends into the black of the Touch Bar.

## Hide a mood with a triple tap

Tap the cat 3 times in a row and it waves at you. The triple tap also hides the decorative moods currently showing (coffee, popcorn, chat bubble and special dates) until their next occurrence. Another triple tap, with nothing to hide, brings them back. Each tap gives a light trackpad haptic; the triple tap gives a strong one with sparkles. Dismissals are saved in `~/Library/Application Support/Nanini/descartados.json`.

## Which apps trigger each mood

The lists live in `apps.json` (the same ones as nyan-touchbar). To change them, copy the file to `~/Library/Application Support/Nanini/apps.json` and edit it: the plugin reloads it when you save.

- `apps`: exact bundle ID, or a prefix ending in `*` (`com.jetbrains.*`). To find an app's ID: `osascript -e 'id of app "Name"'`.
- `navegadores` and `titulos`: with a browser in front, each word is searched in the active window title.

## Installation

You need BetterTouchTool with Swift plugin support and the Command Line Developer Tools (`xcode-select --install`). Tested on BTT 6.958, macOS 15.7, MacBook Pro M1 (2020).

1. Download `Nanini.swift` from the [latest release](../../releases/latest), or take it from this repo.
2. Copy it to `~/Library/Application Support/BetterTouchTool/Plugins/`. BTT compiles it and asks for confirmation.
3. In BTT → Touch Bar, add a **Plugin** widget and pick **Nanini**. Put it at the top, aligned left.
4. If your preset uses conditional activation groups (e.g. a "Music Playing" one), add the widget to those groups too.
5. After updating the plugin, restart BTT.

It can live side by side with nyan-touchbar: it has its own identifier and its own settings folder.

## Trying the moods

```bash
osascript -e 'tell application "BetterTouchTool" to set_string_variable "nanini_forzar" to "musica,terminal"'
```

Set it back to empty for automatic detection:

```bash
osascript -e 'tell application "BetterTouchTool" to set_string_variable "nanini_forzar" to ""'
```

States: `saludo`, `musica`, `terminal`, `diseno`, `escritura`, `chat`, `juegos`, `video`, `microfono`, `videollamada`, `bateria_baja`, `cargando`, `noche`, `manana`, `inactivo`, `cpu`, `caliente`, `sin_red`, `halloween`, `navidad`, `ano_nuevo`, `fiestas_patrias`. Use `reproductor` to see the panel lit up while paused. Any other value (e.g. `normal`) shows the idle.

## Changing it

- `dibujo.py`: the cat, its poses and accessories, drawn in code (Python 3 + Pillow) on a 52×30 px grid at 2× scale; the media panel on 36×20 at 3×.
- `generar.py`: the rules (poses, families, zones), the sprite strips (96 frames for the cat, 12 for the panel) and the `previews/` images. It embeds everything into `Nanini.swift` from `Nanini.swift.in`. Edit the template or the scripts, never `Nanini.swift` directly:

```bash
python3 generar.py
```

To check a change, `zsh pruebas/correr.sh` builds the plugin the way BTT does and runs the behavior tests; `zsh pruebas/medir-cpu.sh label 60` measures BetterTouchTool's CPU for 60 s.

## Performance

Core Animation plays the frames on its own: each layer gets its sprite strip once and a stepped animation moves the visible window, so the plugin has no per-frame timer. State is checked once per second, and only in the widget that's on screen.

## Credits

Original pixel art and code, based on photos of a real white cat. The code is released under the MIT license.
