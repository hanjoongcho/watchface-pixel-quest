[한국어](README_ko.md) | **English** | [Spec](SPEC.md)

# 🎮 Pixel Quest — one watch face, six pixel worlds

[![GitHub Release](https://img.shields.io/github/v/release/hanjoongcho/watchface-pixel-quest?sort=semver&label=release)](https://github.com/hanjoongcho/watchface-pixel-quest/releases)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](./LICENSE)
[![Spec](https://img.shields.io/badge/docs-SPEC-blue)](./SPEC.md)

A retro pixel RPG watch face for the **Galaxy Watch 7** in one APK across **six map skins** — **Forest Village**, **Beach Lighthouse**, **Snowy Cabin**, **Desert Oasis**, **Space Base** and **Blossom Village** — picked on the watch in **Customize (꾸미기)**. Built with the **Watch Face Format (WFF) v2** for **Wear OS 5+**, so the watch itself draws it: the APK holds XML, six pixel-art maps, character frames, icons, one font — no executable code at all. Your step goal becomes a journey: on every map the character walks the same road from the lower-left start to the upper-right destination as `steps / goal` rises, past three checkpoint flags and into a burst of confetti at 100%. A four-stage sky changes with the clock — dawn, day, sunset and night — while the map stays put. The HUD shows the time, steps against the goal, heart rate and a progress bar, with an ambient layer that keeps only a dim clock, dotted path, silhouette and progress.

Current version: **0.1.1** (`versionCode 2`).

<p align="center">
  <img src="docs/images/preview-forest-watch.png" width="320" alt="Pixel Quest — Forest Village at 17:20 sunset, 50% and heart rate 72, framed in a Galaxy Watch 7 body">
</p>

## The six maps

<table>
  <tr>
    <td align="center" width="33%">
      <img src="docs/images/preview-forest.png" width="240" alt="Forest Village — 08:16 day"><br>
      <sub><b>Forest Village</b> · 08:16 day · 50%</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/images/preview-beach.png" width="240" alt="Beach Lighthouse — 06:20 dawn"><br>
      <sub><b>Beach Lighthouse</b> · 06:20 dawn · 25%</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/images/preview-snow.png" width="240" alt="Snowy Cabin — 21:30 night"><br>
      <sub><b>Snowy Cabin</b> · 21:30 night · 75%</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <img src="docs/images/preview-desert.png" width="240" alt="Desert Oasis — 18:10 sunset"><br>
      <sub><b>Desert Oasis</b> · 18:10 sunset · 90% · running</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/images/preview-space.png" width="240" alt="Space Base — 23:10 night"><br>
      <sub><b>Space Base</b> · 23:10 night · 40%</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/images/preview-blossom.png" width="240" alt="Blossom Village — 12:30 day"><br>
      <sub><b>Blossom Village</b> · 12:30 day · 100%</sub>
    </td>
  </tr>
  <tr>
    <td align="center" colspan="3">
      <img src="docs/images/preview-aod-watch.png" width="240" alt="Pixel Quest AOD — 17:20, 50%"><br>
      <sub><b>AOD (ambient)</b> · 17:20 · 50%</sub>
    </td>
  </tr>
</table>

- **Forest Village** (`0`, default) — green hills, a wooden bridge over a stream and a red-roofed cabin at the end of the road.
- **Beach Lighthouse** (`1`) — a sandy beach, a wooden pier and a red-and-white lighthouse watching the road.
- **Snowy Cabin** (`2`) — snowy pines, a frozen pond and a log cabin glowing by the path.
- **Desert Oasis** (`3`) — cacti, palms around an oasis pool and a tent camp.
- **Space Base** (`4`) — a purple alien plain of crystals, a rocket pad and a dome base; only the star brightness and planet light change with the hour.
- **Blossom Village** (`5`) — pink cherry trees, a pond and a tiled-roof house.

All six share the same road, checkpoint flags and destination — only the terrain, colours and destination building change.

## Features

- **Journey by steps** — the character moves along the road from `0%` just above the HUD to `100%` at the destination door as your steps approach the goal; the progress bar fills with it and the rounded percentage sits below.
- **Character states** — walking at 6 fps, running at 10 fps once heart rate reaches 120 bpm, celebrating with confetti at 100%, and a still silhouette in ambient mode.
- **Four-stage sky** — dawn 05:30–07:29, day 07:30–16:29, sunset 16:30–19:29 and night 19:30–05:29, with the sun (05:30–19:30) and moon (19:30–05:30) following an orbit kept clear of the clock and the flags.
- **Checkpoints** — flags light up at 25%, 50% and 75%; the gray arrival flag standing in front of the destination building turns red at 100%, with confetti and the celebration animation.
- **HUD** — the time alone at top centre (following the watch's 12/24-hour setting), the heart-rate row (a heart with `72`, or `--`) centred under the date — or right under the clock when the date is off — and a bottom RPG status bar with `5,000 / 10,000` centred on its own. The heart colour marks the heart-rate band: blue 1–59, green 60–99, yellow 100–119, red 120+, grey when unavailable.
- **Top battery gauge** — an `<Arc>` gauge along the top rim (±33°) fills with the battery level; below its left end a `%` figure sits on a small dark pill in white (red at 20% or below).
- **Notification bubble** — when there are unread notifications, a small yellow pixel speech bubble floats over the character's head with the count and follows the character; it stays hidden when there are none.
- **Ambient mode** — black background with only the dotted path, still silhouette, arrival flag, dim clock and progress; lit pixels target 15% or less.
- **Languages** — Korean and English watch strings and TalkBack descriptions.
- **Not in v1** — complication slots, weather, notification content, vibration, a companion app and per-day history.

## User settings

Picked on the watch in **Customize (꾸미기)**, in this order:

| Setting | Options | Default |
| --- | --- | --- |
| Map | Forest Village, Beach Lighthouse, Snowy Cabin, Desert Oasis, Space Base, Blossom Village | Forest Village (`0`) |
| Step goal | System goal (`[STEP_GOAL]`) or 3,000 / 4,000 / 5,000 / 6,000 / 7,000 / 8,000 / 9,000 / 10,000 / 12,000 / 15,000 / 20,000 steps | System goal (`0`) |
| Show heart rate | On / Off | On |
| Show date | On / Off | Off |

## Download

[![Download APK](https://img.shields.io/badge/Download-APK-FF6B35)](https://github.com/hanjoongcho/watchface-pixel-quest/releases/latest)

- The latest APK is [`watchface-pixel-quest-0.1.1.apk`](https://github.com/hanjoongcho/watchface-pixel-quest/releases/download/v0.1.1/watchface-pixel-quest-0.1.1.apk) (1.89 MiB) on [GitHub Releases](https://github.com/hanjoongcho/watchface-pixel-quest/releases/latest). The latest release is [v0.1.1](https://github.com/hanjoongcho/watchface-pixel-quest/releases/tag/v0.1.1); it is also the first official signed release.
- Releases ship as SemVer `v*` tags; pushing a tag makes GitHub Actions build a signed release APK and attach it to the GitHub Release. A release can also be run by hand from **Actions → Release APK → Run workflow**.
- Requirements: a Galaxy Watch 7, or any watch on **Wear OS 5+** (WFF version 2, `minSdk 34`).

## Install on the watch

1. **On the watch**: `Settings → About watch → Software information`, tap **Software version** five times, then `Settings → Developer options → Wireless debugging` → on → **Pair new device** (keep that screen open for the code).
2. **On a PC** on the same Wi-Fi:

   ```bash
   adb pair 192.168.0.42:37251      # pairing IP:port, then the 6-digit code
   adb connect 192.168.0.42:40001   # the IP:port on the wireless debugging screen
   adb install -r watchface-pixel-quest-0.1.1.apk
   ```

3. **On the watch**: long-press the current watch face → swipe to the end → **Add watch face** → **Pixel Quest**, then **Customize** to choose the map, step goal, heart rate and date.

Phone-only install options (a wireless ADB app, or the watch's **Downloaded** list), the pairing and connect ports, and updates work the same way and are described in Octocat's [Watch Installation](https://github.com/hanjoongcho/watchface-octocat/wiki/Watch-Installation) guide.

## Documentation

More detail lives in [`SPEC.md`](SPEC.md) (Korean — the design source of truth) and the `design/` and `docs/` folders: every coordinate, colour and asset size, the WFF v2 XML and its format rules, the check tools and the design guides. This README keeps the overview, download and install.

| Page | What it covers |
| --- | --- |
| [`SPEC.md`](SPEC.md) | Product decisions, the 450 × 450 layout with px sizes, the six maps, the four-stage sky and orbits, character states and path, the step-goal formula and checkpoints, heart-rate bands, user configurations, layers, assets, AOD, memory, accessibility, licensing and the QA matrix |
| [`design/guides/guide_450x450.png`](design/guides/guide_450x450.png) | The v1.7 coordinate guide drawn over the circular bezel (r = 225) and the safe circle (r = 215) |
| [`tools/`](tools/) | `generate_watchface.py` (builds and validates `res/raw/watchface.xml`), `generate_guide.py` and `check_assets.py` |
| [`LICENSES/`](LICENSES/README.md) | Font, icon and library licences — currently GNU Unifont (OFL 1.1) and no third-party assets |

## Build it yourself

```bash
python3 tools/generate_watchface.py     # regenerate res/raw/watchface.xml — never edit the XML by hand
./gradlew assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

Gradle needs JDK 17 and Android SDK `platforms;android-35`.

## Credits

- **Font:** GNU Unifont 15.1.01, SIL Open Font License 1.1 / GPLv2+ with font embedding exception — see [`LICENSES/OFL-1.1-Unifont.txt`](LICENSES/OFL-1.1-Unifont.txt). The copy in the APK is subsetted to the characters the face uses.
- **Pixel art:** all maps, character frames, HUD icons, sun, moon, flags, confetti and AOD silhouettes are original artwork drawn for this repository — no third-party assets.
- **Privacy:** collects no personal data. Steps and heart rate stay on the device and are used only for the display.
- **Code and XML:** GPL-3.0, like the rest of this repository.
