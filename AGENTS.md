# AGENTS.md

Working rules for AI agents that read, change or document this repository — Claude, Codex, Copilot, Cursor, Gemini and any other assistant. It is the entry point that says **where each rule lives** rather than restating the rules themselves.

## 1. The repository is the single source of truth

The Markdown documents committed in this repository are the **single source of truth (SSOT)** of the project. What the watch face is, which maps it ships, every box and colour, how the sky and character behave, how the goal formula works, how the assets are checked and how a release is made are decided in these files, which travel with the source.

The documents sit on two levels, and only the first one is the source:

- **SSOT — the canonical documents (1.1).** `README.md`, `README_ko.md`, `SPEC.md`, `LICENSES/README.md` and the assets and tools those documents describe. A rule, a version, a coordinate, a colour or a decision is defined here and nowhere else. The watch face is defined by `tools/generate_watchface.py` (the source of the generated `app/src/main/res/raw/watchface.xml`), the layout and artwork under `design/` and `docs/images/`, `tools/check_assets.py` and `app/build.gradle.kts`; when a document and those sources disagree, the document is corrected to match the sources.
- **Derived and guidance documents (1.2).** `AGENTS.md` and the GitHub Wiki. They keep to the SSOT and cite or link it wherever they need one of its rules or values, and they may freely define what it leaves open — how a task is carried out, checklists, working methods — as long as that does not contradict it. They never become the place where a fact owned by the SSOT is decided: when the two disagree, the SSOT is right and the guidance document is corrected.

`AGENTS.md` lies in the root but is guidance, not source. What it carries is where a rule lives and how to follow it, and it points at the SSOT for the rule itself.

### 1.1 SSOT documents

| Repository document | What it is the source of |
| --- | --- |
| `README.md`, `README_ko.md` | English and Korean README: what the watch face is, the six maps and four sky stages, AOD, features, user settings, download, install summary, documentation links, credits |
| `SPEC.md` | The Korean design and requirements source of truth (v1.12): product decisions, 450 × 450 layout with px sizes, the six maps, the four-stage sky, character states and path, the step-goal formula and checkpoints, heart-rate display, the split 36 × 36 weather icons and the 16 × 24 slim 1 px thermometer pill + temperature, Galmuri11-Bold 48/24/12 px type sizes, the 3 px dot map rule (28 colours), 2 px dot character/icon/envelope/weather rule and the 1 px dot thermometer rule, the fixed 9 o'clock notification envelope 44 × 30 with a 24 px red count badge raised to y 188 (width 22–38, `99+` 32), the 32 × 32 hiking boot and checkered goal flag beside the 132 px progress bar, the one-line step counter `5,000/10,000 (50%)` (24 px, 12 px fallback when wider than 280 px) and the empty 6 o'clock Now Bar zone (y > 402), the 74 × 32 battery % pill (24 px from 0% to 100%) and the 12-hour AM/PM (`[AMPM_STATE]` + `ampm_am`/`ampm_pm` string templates), user settings, layers, the 62-item asset list, AOD, performance and memory, accessibility and localisation, licensing, project structure, the QA matrix, build order and definition of done |
| `LICENSES/README.md`, `LICENSES/OFL-1.1-Galmuri.txt` | The third-party licence policy and the Galmuri11-Bold (quiple/galmuri v2.40.4) SIL OFL 1.1 licence text |
| `docs/images/demo-forest.png`, `demo-beach.png`, `demo-snow.png`, `demo-desert.png`, `demo-space.png`, `demo-blossom.png`, `preview-aod-watch.png` | The six 4-stage map demo shots and the AOD preview the READMEs show |
| `design/` | Source artwork and guides: `maps/`, `character/`, `hud/`, the confirmed v4 layout mockup and concept art in `concepts/`, and the coordinate guide `design/guides/guide_450x450.png` |
| `tools/generate_watchface.py` | Generates and validates `app/src/main/res/raw/watchface.xml` from the layout constants, template and WFF expressions; also enforces the circular-safety and font-effect checks |
| `tools/check_assets.py` | The 62-item asset checklist (61 drawables + 1 font): existence, PNG sizes, transparency rules (including AOD ≤ 15% lit pixels), filename rules, the v1.10/v1.11 dot checks (maps `dot3` 3×3 blocks · ≤28 colours, characters/icons/AOD/envelope/weather `dot2` 2×2 blocks, 0/255 alpha — including the 32 × 32 hiking boot ≤10 colours and checkered flag ≤4 colours), the envelope palette/AA check (6 colours, 2 px blocks, alpha 0/255), the 36 × 36 weather palette check and the v1.11 16 × 24 1 px thermometer check (5 colours per tier and the rising mercury column height cold < mild < warm < hot) |
| `tools/pixelate_assets.py` | Converts the maps to the 3 px dot grid (28 colours) and the character frames and map icons to the 2 px dot grid (idempotent), syncs the `aod_character.png` silhouette and builds the 44 × 30 notification envelope sprite (`icon_notification_envelope.png`), the 32 × 32 progress-bar icons (`icon_steps.png` hiking boot, `icon_finish_flag.png` checkered goal flag) and the four 16 × 24 slim 1 px thermometers (`icon_thermometer_{cold,mild,warm,hot}.png`) and the 36 × 36 `weather_fog.png` (18 × 18 logical × 2 px: cloud + three staggered fog lines) |
| `tools/generate_guide.py` | Draws `design/guides/guide_450x450.png` from the same layout constants as `generate_watchface.py` |
| `app/src/main/res/` | Packaged resources: 61 `drawable-nodpi` PNGs, `font/galmuri_11_bold.ttf`, `raw/watchface.xml` (generated), `xml/watch_face_info.xml`, `values/strings.xml` and `values-ko/strings.xml` |
| `app/build.gradle.kts`, `.github/workflows/release-apk.yml` | Version `0.1.8` / `versionCode 9`, signing and the signed-APK release workflow |

### 1.2 Derived and guidance documents

| Document | What it does |
| --- | --- |
| `AGENTS.md` | This file: the map of where each rule lives, and the order to follow before a change (section 4) |
| GitHub Wiki | A reader-facing mirror of `README.md`, `README_ko.md` and `SPEC.md`, kept behind them (section 2) |

## 2. The GitHub Wiki is a mirror, not the source

- The wiki (`watchface-pixel-quest.wiki`) is a separate git repository that only GitHub serves. It is not in a clone, in a release tarball or offline, so it never reaches someone reading the code offline.
- Read it as a reader-facing summary of the repository documents, and expect it to lag behind them. Each wiki page links back to its canonical file in the repository (`blob/main/SPEC.md`, `blob/main/README.md` …).
- When a wiki page and a repository document disagree, the repository document wins and the wiki is corrected — not the other way round.
- Never record a project rule, a coordinate, an ink, a device finding or a release decision **only** on the wiki. Change the repository document first and carry the change to the matching wiki page afterwards, or say in the change that the wiki still needs it.

## 3. Documentation and watch face rules

- `README.md` (English) and `README_ko.md` (Korean) are kept one-to-one. A change to one is made to the other in the same change, with the same sections, links and images in both.
- `SPEC.md` is the Korean design source of truth. Every version of the spec has a dated `### v1.x 변경 사항` entry at the top of `SPEC.md`; a change to a coordinate, asset, behaviour or device rule is recorded there and in the section it touches, not left to be rediscovered from the generator.
- The watch face is a pure **Watch Face Format (WFF) v2** bundle for Wear OS 5+ (`android:hasCode="false"`, `enableKotlin = false`, `minSdk 34`, `compileSdk`/`targetSdk` 35, 450 × 450 circular canvas, package `me.blog.korn123.watchface.pixelquest`). Do not describe it as a normal Android app with Kotlin code or a phone companion.
- **Never edit `app/src/main/res/raw/watchface.xml` by hand.** It is generated by `tools/generate_watchface.py`; change the template, layout constants and expressions in the script and regenerate.
- **Device-derived rules belong to `SPEC.md`; do not restate them as new facts here or on the wiki.** In particular, `<Outline>`/`<Shadow>` children inside `<Font>` are forbidden in this project: on Wear OS 5 they draw the text twice side by side, so shadows are separate `PartText` layers. The full rule, its real-device evidence and verification live in `SPEC.md` §11, §3 and the v1.4/v1.6 change notes, and `tools/generate_watchface.py` fails if either tag appears in the generated XML.
- The asset checklist is **62 items** (61 drawables + `font/galmuri_11_bold.ttf`), all of them original artwork except the subsetted Galmuri11-Bold (v2.40.4, SIL OFL 1.1, 107 code points — `LICENSES/OFL-1.1-Galmuri.txt`). The font file was renamed from `pixel_quest.ttf` in v1.9.1 so Wear OS 5 does not reuse a cached v0.1.4 font. Do not add third-party assets; see `LICENSES/README.md`.
- Text uses only the whole-multiple sizes of Galmuri11-Bold's 12 px cell — 48 px time, 24 px body, 12 px fallback — so glyph edges stay un-antialiased; `tools/generate_watchface.py` fails if any sample text renders with anti-aliased pixels. Maps are 3 px dot assets (`dot3`, 28 colours); character frames and map icons are 2 px dot assets (`dot2`); the notification envelope is a 44 × 30 2 px dot sprite (`dot2`, 6 colours) and the progress-bar boot and checkered flag are 32 × 32 2 px dot sprites (16 × 16 logical + a 2 px `#12161D` outline); the ten weather icons are 36 × 36 2 px dot sprites (16 × 16 logical + a 2 px `#12161D` outline) and the four slim thermometers are 16 × 24 **1 px** dot sprites (alpha 0/255, `#12161D` outline, light glass `#F1F5F9`, grey shade `#CBD5E1`, highlight `#FFFFFF` and one mercury colour per band).
- All generated images (`app/src/main/res/drawable-nodpi/*.png`, `docs/images/*.png`, `design/guides/guide_450x450.png`) are outputs of the tools. Regenerate them rather than hand-editing them.
- The current version is `0.1.8` (`versionCode 9`) in `app/build.gradle.kts`. Do not bump `versionName` / `versionCode` or push a `v*` tag in a docs-only change; a `v*` tag (or **Actions → Release APK → Run workflow**) builds the signed APK and publishes the GitHub Release.
- A docs-only change does not need a Gradle build or CI run; a watch face, layout or asset change does.

## 4. Before you commit a change

1. Read the document that owns the area you are touching — `README.md`/`README_ko.md` for the overview, `SPEC.md` for the layout, maps, sky, character, goal, heart-rate, settings, layers, assets, AOD and QA rules.
2. **Documentation-only change:** keep `README.md` and `README_ko.md` in step, check that every relative link and image path resolves, and keep the version literals (`0.1.8` / `versionCode 9`) consistent. No Gradle build is needed.
3. **Watch face, layout or asset change:** edit `tools/generate_watchface.py` (never `watchface.xml`), run `python3 tools/generate_watchface.py`, then `python3 tools/check_assets.py --strict` and confirm 62 ready with 0 errors, run `python3 tools/pixelate_assets.py` when maps, character frames or map icons are replaced, and run `python3 tools/generate_guide.py` when the layout or artwork changed. Confirm the generated XML contains no `<Outline>`/`<Shadow>` (the generator fails otherwise) and stays inside the circular bezel.
4. When the change alters a rule or coordinate, update `SPEC.md` (a new dated `### v1.x 변경 사항` entry and the affected section) in the same change.
5. When the change alters something a wiki page summarises, mirror it on the matching wiki page (`https://github.com/hanjoongcho/watchface-pixel-quest/blob/main/...`) in the same round.
6. Keep the documentation links in `README.md` and `README_ko.md` pointing at the repository files (`SPEC.md`, `design/guides/guide_450x450.png`, `tools/`, `LICENSES/README.md`) — the wiki is the mirror, not the link target.
