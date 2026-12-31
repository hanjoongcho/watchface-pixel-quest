[한국어](README_ko.md) | **English** | [Spec](SPEC.md) | [Wiki mirror](https://github.com/hanjoongcho/watchface-pixel-quest/wiki)

# 🎮 Pixel Quest — one watch face, six pixel worlds

[![GitHub Release](https://img.shields.io/github/v/release/hanjoongcho/watchface-pixel-quest?sort=semver&label=release)](https://github.com/hanjoongcho/watchface-pixel-quest/releases)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](./LICENSE)
[![Spec](https://img.shields.io/badge/docs-SPEC-blue)](./SPEC.md)

A retro pixel RPG watch face for the **Galaxy Watch 7** in one APK across **six map skins** — **Forest Village**, **Beach Lighthouse**, **Snowy Cabin**, **Desert Oasis**, **Space Base** and **Blossom Village** — picked on the watch in **Customize (꾸미기)**. Built with the **Watch Face Format (WFF) v2** for **Wear OS 5+** — the watch draws it itself from XML, six pixel-art maps, character frames, icons and one font, with no executable code. Your step goal becomes a walk along the same road on every map, and the sky changes through four stages while the map stays put. The six maps are drawn on a true **3 px dot grid** in 28 colours, the character frames, map icons and weather icons on a **2 px dot grid**, the slim thermometers on a **1 px dot grid**, and all text uses **Galmuri11-Bold** in whole multiples of its 12 px cell — 48 px / 24 px, with a 12 px fallback for the rare long value — so the glyph edges have zero anti-aliasing.

Current version: **0.1.8** (`versionCode 9`).

## The six maps

Each map is shown through the four sky stages — **dawn 06:20** (25%), **day 12:15** (50%), **sunset 17:40** (75%) and **night 22:30** (100%), left to right. On every map the character walks the same road from the lower-left start to the upper-right destination as `steps/goal` rises, past three checkpoint flags and into a burst of confetti at 100%. The weather condition icon sits at 12 o'clock between the battery arc and the clock, and the weather pill in the top-right corner shows a four-colour pixel thermometer and the temperature. The demo shots have the date turned on so the full HUD is visible.

### Forest Village (default)

Green hills, a wooden bridge over a stream and a red-roofed cabin at the end of the road.

![Pixel Quest — Forest Village: dawn 06:20, day 12:15, sunset 17:40 and night 22:30](docs/images/demo-forest.png)

### Beach Lighthouse

A sandy beach, a wooden pier and a red-and-white lighthouse watching the road.

![Pixel Quest — Beach Lighthouse: dawn 06:20, day 12:15, sunset 17:40 and night 22:30](docs/images/demo-beach.png)

### Snowy Cabin

Snowy pines, a frozen pond and a log cabin glowing by the path.

![Pixel Quest — Snowy Cabin: dawn 06:20, day 12:15, sunset 17:40 and night 22:30](docs/images/demo-snow.png)

### Desert Oasis

Cacti, palms around an oasis pool and a tent camp.

![Pixel Quest — Desert Oasis: dawn 06:20, day 12:15, sunset 17:40 and night 22:30](docs/images/demo-desert.png)

### Space Base

A purple alien plain of crystals, a rocket pad and a dome base — its starfield backdrop is painted into the map, so it stays night-like in every time stage.

![Pixel Quest — Space Base: dawn 06:20, day 12:15, sunset 17:40 and night 22:30](docs/images/demo-space.png)

### Blossom Village

Pink cherry trees, a pond and a tiled-roof house.

![Pixel Quest — Blossom Village: dawn 06:20, day 12:15, sunset 17:40 and night 22:30](docs/images/demo-blossom.png)

All six share the same road, the three checkpoint flags, the arrival flag in front of the destination door and the same destination — only the terrain, colours and destination building change.

## AOD (Always-On Display)

<p align="center">
  <img src="docs/images/preview-aod-watch.png" width="320" alt="Pixel Quest AOD — 17:20, 50%">
</p>

In ambient mode the watch keeps only the dotted path, the still silhouette, the arrival flag, a dim clock and the progress percentage on a black background — lit pixels target 15% or less. The battery gauge and `%` pill, the split weather icon, the weather pill and thermometer, date, heart-rate row, step counter and notification envelope are hidden.

## Features

- **Journey by steps** — the character moves along the road from `0%` just above the HUD to `100%` at the destination door as your steps approach the goal; the progress bar fills with it and the rounded percentage is shown in brackets on the step-counter line.
- **Character states** — walking at 6 fps, running at 10 fps once heart rate reaches 120 bpm, celebrating with confetti at 100%, and a still silhouette in ambient mode.
- **Four-stage sky** — dawn 05:30–07:29, day 07:30–16:29, sunset 16:30–19:29 and night 19:30–05:29, with stars at dawn (40%) and night and clouds in dawn and day; Space Base keeps its own starfield backdrop.
- **Checkpoints** — flags light up at 25%, 50% and 75%; the gray arrival flag standing in front of the destination building on every map turns red at 100%, with confetti and the celebration animation.
- **HUD** — the time alone at top centre in 48px pixel type (following the watch's 12/24-hour setting, with a small 12px `AM`/`PM` — `오전`/`오후` in Korean — when 12-hour); with the date on, a 24px date in Korean or English sits under the clock; the heart-rate row (a 24px heart with `72`, or `--`) is centred under the date — or right under the clock when the date is off — on a small dark pill. The heart colour marks the heart-rate band: blue 1–59, green 60–99, yellow 100–119, red 120+, grey when unavailable; 3-digit values up to `199` stay at 24px and `200`+ steps down to 12px.
- **Step counter** — the bottom RPG status bar shows steps, goal and progress on one line in 24px type on a dark pill — `5,000/10,000 (50%)` — and the 132 px progress bar sits right below, flanked by two 32 × 32 pixel icons: a green sprout in a brown soil pile at the start and a pink flower with a yellow centre at the end. Both are centred on the bar (centres 395), their ink clears the bar by 9 px on the left and 7 px on the right, and they sit 3 px under the HUD pill. Nothing is drawn under the bar, so the 6 o'clock Now Bar stays clear. A line too wide for the 280 px box at 24px (for example `20,000/20,000 (100%)`) steps down to 12px.
- **Top battery gauge** — an `<Arc>` gauge along the top rim (±33°) fills with the battery level in three colours: red 20% or below, yellow 21–50%, green 51% and above. Below its left end a 24px `%` figure sits on a small dark pill in white (light red at 20% or below); the pill is 74 px wide, so every value from `0%` to `100%` stays at 24px, including `100%`.
- **Weather & temperature** — when the watch has weather data, a 36 × 36 pixel condition icon sits at 12 o'clock between the battery arc and the clock (16 × 16 logical pixels × 2 px dots with a 2 px `#12161D` outline, one for every `[WEATHER.CONDITION]` value 0–15 and day/night-aware for clear and partly cloudy), and a small dark pill at the top right mirrors the battery pill with a 16 × 24 slim four-colour pixel thermometer (1 px dots: a narrow glass tube, a round bulb, a thin central mercury column and tick marks on the right of the glass) and the 24px temperature (`12°`, `24°`, `-9°`; four-character values such as `-12°` or `100°` step down from 24px to 12px to fit). The mercury marks the temperature band — blue 0° or below, green 1–19°, yellow 20–29°, red 30° or above — and the mercury column rises step by step with the band. Hidden when no weather data is available.
- **Dot art & crisp type** — the six maps are drawn as 3×3 pixel blocks with no anti-aliasing (3 px dots, 28 colours); the thirteen character frames (2 px, 16 colours, alpha cut at 128), six map icons (2 px, 29–32 colours), the sprout and flower beside the progress bar (2 px, 32 × 32) and ten weather icons (2 px, 36 × 36) use 2×2 pixel blocks, the four slim thermometers use 1 px dots (16 × 24), and every letter size is a whole multiple of Galmuri11-Bold's 12 px cell, so glyph edges are hard pixels too.
- **Notification envelope** — when there are unread notifications, a fixed 44 × 30 pixel envelope sits at 9 o'clock (2 px dots: `#FFFFFF` body, `#DCE3EC` flap, `#B6C2D1` fold, `#E5484D`/`#B91C1C` seal, `#12161D` outline) with a 24px red count badge raised at its top-right corner (`#12161D` 2 px outline, `#E5484D` fill, `#F87171` top and `#991B1B` bottom 1 px lines, white 24px count — `99+` steps down to 12px — width 22 px for one digit, 24 for `11`, 30 for `x1`, 32 for `1x`/`10`/`99+` and 38 for the other two-digit counts). The badge rests on the envelope's top edge, covering only 4 px of the fold and never the red seal. It keeps clear of the system dot on the left, and it is hidden when there are none and in ambient mode.
- **Ambient mode** — black background with only the dotted path, still silhouette, arrival flag, dim clock and progress; lit pixels target 15% or less.
- **Languages** — Korean and English watch strings, date format and TalkBack descriptions.
- **Not in v1** — complication slots, notification content, vibration, a companion app and per-day history.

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

- The latest APK is [`watchface-pixel-quest-0.1.8.apk`](https://github.com/hanjoongcho/watchface-pixel-quest/releases/download/v0.1.8/watchface-pixel-quest-0.1.8.apk) on [GitHub Releases](https://github.com/hanjoongcho/watchface-pixel-quest/releases/latest). The latest release is [v0.1.8](https://github.com/hanjoongcho/watchface-pixel-quest/releases/tag/v0.1.8); the first official signed release is [v0.1.1](https://github.com/hanjoongcho/watchface-pixel-quest/releases/tag/v0.1.1).
- Releases ship as SemVer `v*` tags; pushing a tag makes GitHub Actions build a signed release APK and attach it to the GitHub Release. A release can also be run by hand from **Actions → Release APK → Run workflow**.
- Requirements: a Galaxy Watch 7, or any watch on **Wear OS 5+** (WFF version 2, `minSdk 34`).

## Install on the watch

1. **On the watch**: `Settings → About watch → Software information`, tap **Software version** five times, then `Settings → Developer options → Wireless debugging` → on → **Pair new device** (keep that screen open for the code).
2. **On a PC** on the same Wi-Fi:

   ```bash
   adb pair 192.168.0.42:37251      # pairing IP:port, then the 6-digit code
   adb connect 192.168.0.42:40001   # the IP:port on the wireless debugging screen
   adb install -r watchface-pixel-quest-0.1.8.apk
   ```

3. **On the watch**: long-press the current watch face → swipe to the end → **Add watch face** → **Pixel Quest**, then **Customize** to choose the map, step goal, heart rate and date.

Phone-only install options (a wireless ADB app, or the watch's **Downloaded** list), the pairing and connect ports, and updates work the same way and are described in Octocat's [Watch Installation](https://github.com/hanjoongcho/watchface-octocat/blob/main/docs/watch-installation.en.md) guide.

## Documentation

More detail lives in [`SPEC.md`](SPEC.md) (Korean — the design source of truth) and the `design/` and `docs/` folders: every coordinate, colour and asset size, the WFF v2 XML and its format rules, the check tools and the design guides. The files in this repository are the source of truth; the [wiki](https://github.com/hanjoongcho/watchface-pixel-quest/wiki) mirrors them for quick reading, and the working rules for AI agents are in [`AGENTS.md`](AGENTS.md). This README keeps the overview, download and install.

| Document | What it covers |
| --- | --- |
| [`SPEC.md`](SPEC.md) | Product decisions, the 450 × 450 layout with px sizes, the six maps, the four-stage sky, character states and path, the step-goal formula and checkpoints, heart-rate bands, weather icons, user configurations, layers, assets, AOD, memory, accessibility, licensing and the QA matrix |
| [`AGENTS.md`](AGENTS.md) | Working rules for AI agents: what is canonical (SSOT), which files are generated, and the checks to run before a change |
| [`design/guides/guide_450x450.png`](design/guides/guide_450x450.png) | The v1.11 coordinate guide drawn over the circular bezel (r = 225) and the safe circle (r = 215) |
| [`tools/`](tools/) | `generate_watchface.py` (builds and validates `res/raw/watchface.xml`), `generate_guide.py`, `check_assets.py` and `pixelate_assets.py` (3 px maps, 2 px characters/icons, the notification envelope and the progress-bar icons) |
| [`LICENSES/`](LICENSES/README.md) | Font, icon and library licences — currently Galmuri11-Bold (SIL OFL 1.1) and no third-party artwork |

## Build it yourself

```bash
python3 tools/generate_watchface.py     # regenerate res/raw/watchface.xml — never edit the XML by hand
./gradlew assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

Gradle needs JDK 17 and Android SDK `platforms;android-35`.

## Credits

- **Font:** Galmuri11-Bold v2.40.4 (© 2019–2025 Lee Minseo, [quiple/galmuri](https://github.com/quiple/galmuri)), SIL Open Font License 1.1 — see [`LICENSES/OFL-1.1-Galmuri.txt`](LICENSES/OFL-1.1-Galmuri.txt). The copy in the APK is subsetted to the 107 code points the face uses (ASCII, `°`, `월화수목금토일`, `오전`, `오후`).
- **Pixel art:** all maps, character frames, HUD icons, weather icons, thermometers, flags, confetti and AOD silhouettes are original artwork drawn for this repository — no third-party assets. `tools/pixelate_assets.py` converts the maps to the 3 px dot grid (28 colours) and the characters and map icons to the 2 px dot grid, and builds the notification envelope, progress-bar sprout and flower, slim thermometer and fog weather icon sprites.
- **Privacy:** collects no personal data. Steps and heart rate stay on the device and are used only for the display.
- **Code and XML:** GPL-3.0, like the rest of this repository.
