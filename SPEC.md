# Pixel Quest 워치페이스 제작 사양서

| 항목 | 내용 |
| --- | --- |
| 문서 버전 | 1.12 |
| 최종 개정일 | 2026-12-31 (최초 작성 2026-12-22) |
| 상태 | 제작 진행 중 (v1.12 — Galmuri11-Bold 정수배 글자 48/24/12px · 맵 3px 도트 28색 · 9시 편지봉투 44×30 + 우상단 24px 빨간 배지 · 걸음수 한 줄 `5,000/10,000 (50%)` · 6시 Now Bar 비움 · 하단 32×32 출발 새싹/도착 꽃 · 날씨 아이콘 36×36 분리 + 슬림 도트 온도계 16×24 · 배터리 % 74×32(100%도 24px) · 진행바 132px · 12시간제 AM/PM·오전/오후 · `weather_fog` 구름+안개선 3줄 도트 리디자인) |
| 플랫폼 | Wear OS, Watch Face Format(WFF) |
| 기준 해상도 | 450 × 450, 원형 디스플레이 |
| 앱 이름 | Pixel Quest |

> **문서 안내** — 이 문서는 `#mashup-labs` 스레드에 공유된 *Pixel Quest 워치페이스 제작 사양서 v1.0* 전문(1/5–5/5)을 마크다운으로 정리한 정본에, 확정 시안 v4(A안)에 맞춘 v1.1 레이아웃 보정을 반영한 것이다.
> `design/concepts/maps-1-forest-beach-snow.webp`, `maps-2-desert-space-blossom.webp`는 제작 방향을 보여 주는 **컨셉 시안**이며 최종 에셋이 아니다(4절 "AI 생성 시안을 그대로 최종 에셋으로 쓰지 않는다").
> `design/concepts/forest_mockup_v4.png`는 사용자가 확정한 **최종 레이아웃 시안(v4)** 이고, `design/guides/guide_450x450.png`는 v1.10 좌표를 원형 베젤 위에 그린 제작 가이드이다.

### v1.12 변경 사항 (2026-12-31, v0.1.8 — `weather_fog` 도트 리디자인 · 하단 `새싹 → 꽃` 아이콘)

v0.1.7 실기기 확인 뒤 사용자가 확정한 두 시안 — **`weather_fog.png` 구름 + 어긋난 안개선 3줄 도트 리디자인** · **하단 진행바 좌우 아이콘 `새싹(출발) → 꽃(도착)`** — 을 반영했다. `versionCode 8 → 9` · `versionName 0.1.7 → 0.1.8`.

- **`weather_fog.png` 36×36 (18×18 논리 × 2px 도트 · 5색 · α 0/255 · AA 0px)** — v1.10의 밥그릇/접시 모양 안개 덩어리를 지우고, 12시에 놓인 **구름(`#12161D` 외곽선 + `#FFFFFF` 몸통 + `#DCEBFA` 아래·오른쪽 음영) + 아래 어긋난 얇은 회색 안개선 3줄(2px 두께: `#CBD5E1` · 가운데 `#94A3B8` · `#CBD5E1`)** 로 다시 그렸다(확정 A안). 구름은 행 1..9, 안개선은 행 11(열 2..13) · 13(열 5..16) · 15(열 1..9)다. 팔레트는 v1.10 날씨 팔레트 5색뿐이고 `tools/pixelate_assets.py`의 `build_weather_fog()`가 멱등 생성한다. 다른 `weather_*.png` 9종·온도계·하트·맵·폰트·레이아웃 좌표는 그대로다.
- **하단 진행바 좌우 32×32 아이콘 교체 — 등산화 → 출발 새싹 · 체커보드 깃발 → 도착 꽃** — 리소스 파일명·WFF 참조(`icon_steps` / `icon_finish_flag`), `PartImage` 이름(`shoe_icon` / `finish_flag_icon`), 좌표 `(118, 379, 32×32)` · `(298, 379, 32×32)`, 진행바 `(159, 385, 132×20)`은 그대로 두고 그림만 바꿨다(두 파일 모두 16×16 논리 × 2px 도트 + 8-이웃 자동 `#12161D` 외곽선 2px, α 0/255 · AA 0px, `work/iconmock/sf_art.py`·`sf_build2.py` 확정 시안 그대로).
  - **출발 새싹 `icon_steps.png` (불투명 9색)** — 갈색 흙 더미 3행(`#BE8042` 하이라이트 · `#8C5A2E` 중간 · `#5E381A` 어두움) + 초록 줄기 2px(밝은 `#3AB050` / 어두운 `#1C763E`, 행 5..12) + 좌우 대칭 입체 잎 2장(연두 `#8CE256` → 초록 `#4ABE54` → 진초록 `#208442` 잎맥·음영). 잎 끝이 박스 가로를 가득 채운다(잉크 x 118..149).
  - **도착 꽃 `icon_finish_flag.png` (불투명 15색)** — 같은 흙 더미 + 작은 잎 2장(행 10..11) + 짧은 줄기(행 9..12) + 8장 핑크 꽃잎 3톤(하이라이트 `#FFAACA` · 베이스 `#F67AA8` · 음영·경계 `#C63E7C`) + 노란 꽃술 4×3(`#FFF496` · `#FFD640` · `#D69614`). 잉크 x 298..329로 박스 가로를 가득 채운다.
  - 두 아이콘 모두 잉크가 32px 박스 가로를 채워, 진행바와의 잉크 간격은 **왼쪽 9px · 오른쪽 7px**(v1.11 등산화·깃발은 11px/11px), HUD 필(y 332..375) 아래 잉크 첫 행 y 379로 **3px**, 베젤 여유(잉크) 12.09px / 13.06px다. 진행바·필과 겹침은 0px다.
  - `tools/pixelate_assets.py`에 `_sprout_grid()` · `_flower_grid()`(8-이웃 자동 외곽선)를 추가해 멱등 생성하고, `tools/check_assets.py`의 `dot2` 색 상한을 `icon_steps` 10색(실제 9) · `icon_finish_flag` 16색(실제 15)으로 올렸다. `tools/generate_watchface.py`의 하단 아이콘 간격 검사 기준은 좌우 최소 7px(현재 9px/7px)다.
  - `docs/images/demo-*.png` 6장 · `preview-aod-watch.png` · `res/drawable-nodpi/preview.png` 재생성(검수 시트 `downloads/watchface-pixel-quest/v018-readme-demo-sheet.png`).

### v1.11 변경 사항 (2026-12-31)

v0.1.6(v1.10) 실기기 확인 뒤 사용자가 확정한 네 가지 — **슬림 도트 온도계 4종(참고 이미지 기반)** · **배터리 `100%` 24px 유지** · **하단 진행바 폭 축소(148 → 132px, A안)** · **12시간제 `AM/PM`·`오전/오후` 복구** — 를 반영했다. `versionCode 7 → 8` · `versionName 0.1.6 → 0.1.7`.

- **슬림 도트 온도계 4종 16×24 (v1.10 14×20 2px 도트 대체)** — 사용자 참고 이미지(슬림하고 긴 유리관 + 아래 둥근 구부 + 얇은 중앙 수은 기둥 + 우측 유리 안 눈금 + 밝은 회색/연회색 반사 음영)를 **1px 도트**(α 0/255 · AA 0px)로 그렸다. `icon_thermometer_{cold,mild,warm,hot}.png`, 16×24 px, 팔레트 5색(`#12161D` 외곽선 · `#F1F5F9` 밝은 유리 · `#CBD5E1` 연회색 음영 · `#FFFFFF` 하이라이트 + 그 구간의 수은주 1색: ≤ 0° `#38BDF8` · 1–19° `#4ADE80` · 20–29° `#FACC15` · ≥ 30° `#F87171`).
  - 구조: 위쪽 둥근 캡을 가진 유리관 8px(외곽선 포함 · 안쪽 6px: 하이라이트 `W` 1px + 유리 + 중앙 수은 기둥 2px + 우측 음영 1px) + 둥근 구부 14×10px(행 14..23), 구부 안 8px 원형 수은 방울, 우측 유리 안 눈금 4개(행 2·5·8·11, 열 9..10). v1.10의 14×20 2px 도트(“항아리” 비율)를 대체한다.
  - **수은 기둥 높이도 구간별로 다르다** — 기둥 꼭대기 행이 cold 8(가장 낮게) · mild 6 · warm 3 · hot 1(가장 높게)이고 `tools/check_assets.py`가 단조 증가를 검산한다.
  - 배치 `(309, 73, 16×24)` — 잉크 310..323 · y 73..96, 필(306..373) 안 왼쪽 4px · 위아래 2px 여유, 시간 잉크·`am_pm`·온도 텍스트와 겹침 0px, 베젤 여유 43.05px. 26px 높이도 검토했으나 필 높이 28px에서 위아래 1px밖에 남지 않아 24px 높이를 택했다.
  - 온도 텍스트 박스 `(327, 72, 46×28)` — 중심 x 350(v1.10 349에서 +1px — 온도계 잉크 310..323과 온도를 합친 범위가 필 안에서 가운데 정렬). `24°`·`99°`(advance 44px) 잉크 327..370(온도계와 3px, 필 오른쪽 3px), `12°`·`19°` 330..367, `0°`·`9°` 335..362, `-9°` 329..368, 12px 폴백 `-12°` 337..362 · `-100°` 333..366.
- **배터리 `100%` 24px 유지** — `battery_pct_pill` **`(76, 71, 74×32)` r11**, 텍스트 박스 **`(77, 72, 74×32)`**(중심 (114, 88), 기준선 98). `100%`(advance 66px)도 24px — 잉크 80..145 · y 75..98(필 안 좌우 4px · 위아래 4px 여유), `0%` 93..132 · `69%` 85..140(좌우 9px). `BATTERY_PCT_LONG_SIZE`·`[BATTERY_PERCENT] >= 100` 12px 폴백을 삭제해 0–100% 전 구간 24px 고정이다. 베젤 여유 10.72px, `23:59`·`00:00` 시간 그림자(x 151..299)와 1px 여유(흰 글자와 3px, 겹침 0px), 상단 Arc 테두리와 10px.
- **하단 진행바 폭 축소 (148 → 132px, A안)** — `progress_bg` **`(159, 385, 132×20)`** · `progress_fill` **`(161, 387, 128×16)`**(최대 너비 128, `expr_progress_width()` = `128 * P / 100`, 50% → 64 · 100% → 128). 세로 중심 395 유지, 등산화 (118, 379) 잉크 120..147 · 체커 깃발 (298, 379) 잉크 302..330과 좌우 **11px / 11px**(v1.10 3px/3px), 베젤 여유 33.28px.
- **12시간제 `AM/PM` · `오전/오후` 복구** — WFF 공식 토큰이 아닌 `[AMPM_STRING_SHORT]`(실기기에서 안 뜸)를 삭제하고 `Condition [AMPM_STATE] == 0`(0 = 오전 · 1 = 오후) 분기 + 문자열 리소스 템플릿으로 바꿨다: `![IS_24_HOUR_MODE] && [AMPM_STATE] == 0` → `ampm_am`, `![IS_24_HOUR_MODE]` → `ampm_pm`. 두 Compare 중 어느 것도 맞지 않으면(24시간제) 아무것도 그리지 않는다(Default 없음). 리소스: `values/strings.xml` `ampm_am`=AM · `ampm_pm`=PM, `values-ko/strings.xml` `ampm_am`=오전 · `ampm_pm`=오후(기기 언어로 자동 선택, `date_format`과 같은 방식). 확정 문법은 자리표시자 `%s` 1개와 Parameter 1개를 맞춘 `<Template>%s<Parameter expression="ampm_am" /></Template>`(오후는 `ampm_pm`, `@string/` 접두사 없음 — AOSP `SimpleDigital` 샘플과 같은 형식)이다(v1.11 v2). 좌표 `(303, 115, 44×24)` · 12px START · 4방향 ±1px 그림자 — 잉크 AM 303..321 · PM 303..320 · 오전 303..325 · 오후 303..326(그림자 302..327), y 121..132(그림자 120..133), AA 0px. 12시간제 시간 잉크와 겹침 0px(최소 그림자 3px, `04:12` 기준 흰 글자 12px), 날씨 필(y 71..98) 아래 21px, 날짜와 9px, 온도계·온도·배터리 필과 겹침 0px. `verify_text_layout()`이 네 문자열의 겹침을, `verify_ampm_config()`가 XML 분기·템플릿·두 언어 리소스를 검산한다.
- **버전·도구·문서** — `app/build.gradle.kts` `versionCode 8` · `versionName 0.1.7`. `tools/pixelate_assets.py`(슬림 온도계 16×24 빌더), `tools/check_assets.py`(온도계 16×24 1px 도트·5색·4구간 수은 기둥 높이 검사), `tools/generate_watchface.py`(v1.11 검증: 온도계 16×24·배터리 100% 24px·진행바 132px 좌우 11px·AM/PM 겹침·AMPM 설정), `tools/generate_guide.py`(guide_450x450.png v1.11), `docs/images/demo-*.png` 6장 · `preview-aod-watch.png` · `res/drawable-nodpi/preview.png` 재생성(검수 시트 `downloads/watchface-pixel-quest/v017-readme-demo-sheet.png`), `SPEC.md` v1.11 · `README.md`/`README_ko.md` 1:1 대칭 · 위키 미러 동기화.

### v1.11 v2 수정 (2026-12-31, PR #8 후속 — 실기기 `Error` · 간격 보정)

v0.1.7 첫 빌드(PR #8)를 워치7(Wear OS 5)에서 확인한 뒤 사용자가 `🆗`로 확정한 다섯 가지를 반영했다.

- **`am_pm` `"Error"` 수정 — 확정 WFF v2 문법** — 기존 `<Template>ampm_am<Parameter expression="[AMPM_STATE]" /></Template>`(자리표시자 없는 리소스 문자열 + 인자 1개)은 Wear OS 5 렌더러가 `"Error"`로 그렸다. 공식 문법 **`<Template>%s<Parameter expression="ampm_am" /></Template>`**(오후는 `ampm_pm`)로 바꿨다 — 자리표시자 `%s` 1개 ↔ Parameter 1개, Parameter 식에 문자열 리소스 이름을 `@string/` 접두사 없이 그대로 쓴다(AOSP `SimpleDigital` 샘플과 같은 형식). `Condition [AMPM_STATE] == 0` 분기와 리소스 값(`values/strings.xml` `AM`/`PM`, `values-ko/strings.xml` `오전`/`오후`)은 그대로다. `verify_ampm_config()`가 `%s` 템플릿 + Parameter `ampm_am`/`ampm_pm` · `@string/` 없음 · 두 언어 리소스 값을 검산한다.
- **`am_pm` 위치 `(311, 100, 44×24)` → `(303, 115, 44×24)`** — 시간 우측 하단 기준선 정렬. 흰 글자 잉크 y 121..132로 시간 흰 글자 하단 y 132와 같은 기준선이고(그림자 포함 302..327 × 120..133), x를 −8px 당겨 `04:12` 기준 시간 흰 글자(우단 291) ↔ `오후` 흰 글자(좌단 303) 간격이 20 → **12px**(그림자 17 → 9px)가 됐다. 12시간제 `01:00`–`12:59` 720개 전 시각과 겹침 **0px**(가장 넓은 `02:00`–`02:59` 흰 글자 297과 6px, 그림자 299와 3px). 날씨 필(y 71..98) 아래 그림자 잉크 상단 120 → 21px, 날짜와 9px.
- **시간 ↔ 날짜 간격 확대** — `date` `(106, 133, 240×34)` → **`(106, 139, 240×34)`**(+6px). 시간 흰 글자 하단 132 ↔ 날짜 흰 글자 상단 144로 **6 → 12px**(그림자 2 → 8px). 날짜 잉크는 EN `Dec 23, Wed` 흰 글자 142..308 × 144..170(그림자 140..310 × 142..172), KO `12월 23일 (수)` 141..309 × 144..166(그림자 139..311 × 142..168), AA 0px.
- **심박 행 균형** — `hr_badge` `(187, 170, 80×30)` → **`(187, 178, 80×30)`**(+8px), `heart_icon` `(195, 174)` → `(195, 182)`, `heart_rate` `(221, 171)` → `(221, 179)`(기준선 196 → 204, 중심 x 243 · `88` 잉크 225..259 · `100`–`199` 220..263 · 200–255 12px 폴백 그대로, 모두 필 안). 한국어 날짜 흰 글자 하단 166 ↔ 필 상단 178로 **10 → 12px**, 영문(쉼표 꼬리) 8px(그림자 6px) — 위 12px(시간↔날짜)·아래 12px(날짜↔심박 필)로 대칭이다. 캐릭터 0–100%(0.5% 간격 201점 × 걷기·달리기 8프레임)와 겹침 **0px**, 최단 간격 9px(80% 걷기, 발 (284, 255)).
- **`show_date == "FALSE"` `Transform y` −34 → −42** — 날짜를 끄면 심박 필이 178 − 42 = **136**으로 올라가 v1.11 그대로(y 136..165), 시간 그림자(y ..134)와 2px · 겹침 0px.
- **문서·이미지** — `SPEC.md` · 위키 미러, `docs/images/demo-*.png` 6장 · `preview-aod-watch.png` · `res/drawable-nodpi/preview.png` · `design/guides/guide_450x450.png` 재생성(검수 시트 `downloads/watchface-pixel-quest/v017-v2-readme-demo-sheet.png`), 디버그 APK `watchface-pixel-quest-0.1.7-v2-debug.apk`.

### v1.10 변경 사항 (2026-12-31)

v0.1.5 실기기 확인 뒤 사용자가 확정한 두 가지 — **9시 방향 고정 편지봉투 + 우상단 빨간 배지(1안)** · **6시 Now Bar 회피: 걸음수 필에 진행률 합치기(`①`)** — 를 반영했다. `versionCode 6 → 7` · `versionName 0.1.5 → 0.1.6`.

- **9시 방향 고정 편지봉투 + 우상단 빨간 배지 (확정 1안, 캐릭터 머리 위 말풍선 삭제)**
  - `bubble_notification.png`(50×39 흰색 타원형 말풍선)을 삭제하고 `icon_notification_envelope.png` **38×26**을 넣었다 — 2px 도트 19×13 격자, 6색(`#FFFFFF` 몸통 · `#DCE3EC` 접힌 덮개 · `#B6C2D1` V 접힘선 · `#E5484D` 빨간 실링 · `#B91C1C` 실링 음영 · `#12161D` 외곽선), 알파 0/255(AA 0px). `tools/pixelate_assets.py`가 생성하고 `tools/check_assets.py`가 2×2 블록 정렬·6색·AA 0%를 검사한다. 에셋 체크리스트는 58종(57 drawables + 1 font) 그대로다.
  - **편지봉투**는 `Transform` 없는 고정 좌표 **`(22, 212, 38×26)`** 다 — Wear OS 시스템 주황 점(x 0..18, y 218..234) 좌우 3px 여유로 회피하고, 베젤 여유 21.58px이며, 시간·날짜·심박·걸음수·진행바·배터리·날씨·캐릭터(0–100% 전 구간)와 겹침 0px다. 캐릭터를 따라다니던 `Group name="notification_bubble"`과 `FOOT_X−35`/`FOOT_Y−100` Transform·꼬리 정렬 검증은 삭제했다.
  - **우상단 빨간 배지** — 높이 16 (y 203..218), 오른쪽 끝 x 66 고정, 왼쪽 x = 66 − 폭. 폭은 확정 시안(`build_badge`)과 같은 규칙으로 WFF 식 `expr_notify_badge_width()`가 정한다: `1`→14 · `2–9`→15 · `11`→16 · `x1`→19 · `1x`→20 · 그 외 두 자리→23 · `99+`→32 (예: `12` 20×16 · `99` 23×16). `PartDraw > RoundRectangle`(반지름 3 + 2px Stroke 중심선 = 바깥 반지름 4, 외곽 2px `#12161D` · 채움 `#E5484D` — Stroke가 경로 가운데에 그려지므로 1px 안으로 넣어 x = 67−폭, 폭−2) + 상단 1px `#F87171`(y 205) · 하단 1px `#991B1B`(y 216) Rectangle(폭−6, x = 69−폭)을 `<Transform target="x">`·`<Transform target="width">`로 폭에 맞춘다. 숫자는 흰색 `#FFFFFF` Galmuri11-Bold **12px** CENTER(박스 `(66−폭, 203, 폭×16)`, 기준선 216 → 잉크 y 205..215 = 배지 안 y 2..12, AA 0px, 채움 밖 0px)이고 100개 이상(`[UNREAD_NOTIFICATION_COUNT] > 99`)은 정적 문자열 **`99+`**(폭 32)다.
  - `Condition [UNREAD_NOTIFICATION_COUNT] > 0` 안에만 두고 Default는 없다. 편지봉투·배지·숫자 모두 `Variant mode="AMBIENT" alpha="0"`으로 **AOD에서 숨긴다**. 레이어는 캐릭터 다음 · HUD(배지 필·시간·날짜·HR) 아래다.
- **6시 Now Bar 비움 — 걸음수 한 줄에 진행률 합치기 (`①`)**
  - 하단 **`progress_text`(진행률 텍스트)와 `hud_badge_pct`(진행률 필)를 삭제**했다. 인터랙티브 모드에서 `y > 402`(진행바 아래)에 그리는 요소가 하나도 없다(가장 아래 요소는 진행바 좌우 아이콘 `shoe_icon`·`finish_flag` y 380..404, 진행바 y 382..402). `tools/generate_watchface.py`가 y ≥ 402에서 시작하는 인터랙티브 박스가 없는지 검사한다.
  - `steps` 텍스트(박스 `(86, 333, 280×40)`, `hud_badge_row` `(77, 332, 296×44, r 22)` 안)를 **`[STEP_COUNT]/[STEP_GOAL] ([PROGRESS]%)`** 한 줄로 통합했다 — 템플릿 `%s/%s (%d%%)`(슬래시 양옆 공백 없음), 예: `1,117/6,000 (19%)` · `5,000/10,000 (50%)` · `10,000/10,000 (100%)`. 진행률은 `round(P)`(clamp 0–100)를 그대로 쓴다.
  - **12px 폴백 조건의 정확화** — 24px advance는 숫자 `1` 10px · 다른 숫자 16px · 쉼표 10px · `/` 14px · `%` 24px · 공백·괄호 10px다. 고정부 `/`(14)+` (`(20)+`%)`(34)=68px에 숫자 폭 3개를 더한 advance를 WFF 식 `expr_steps_overflow()`가 계산해 **280px을 넘을 때만** 12px 폴백을 고른다(글자 수·`1` 의 개수·설정 프리셋 상수 폭 74/84/90·시스템 목표 `[STEP_GOAL]` 폭·`floor`/`%` 자리 추출 사용). `tools/generate_watchface.py`의 `verify_v110_expressions()`가 이 식을 Python으로 평가해 43,142개 표본(프리셋 11종 × 걸음수 0–30,000, 시스템 목표 11종 × 0–60,000 + 큰 값)에서 실제 Galmuri11-Bold 24px advance와 100% 일치함을 검산한다.
  - 실측 예: `1,117/6,000 (19%)` 224px · `3,899/20,000 (19%)` 258px · `5,000/10,000 (50%)` 258px · `9,999/10,000 (100%)` 268px · `10,000/10,000 (100%)` 278px → **24px**(278px ≤ 280px — 슬래시 양옆 공백을 뺀 뒤 100%가 24px에 남는다) / `20,000/20,000 (100%)` 290px · `25,000/20,000 (125%)` 290px · `99,999/20,000 (100%)` 290px · `123,456/20,000 (100%)` 300px · `1,234,567/20,000 (100%)` 326px → **12px** (145–163px, 상자 280px 안). 표시상 P는 0–100으로 clamp되어 `25,000/20,000`은 `(100%)`로 표시되지만 폭 검증 표본에는 `25,000/20,000 (125%)` 290px도 포함했다. 잉크(그림자 포함)는 `5,000/10,000 (50%)`가 필 안 좌우 20·18px · 위아래 9·7px, 24px 최장(advance 278px)이 좌우 10·8px · 위아래 9·7px 여유이고 AA 0px다.
  - **슬래시 양옆 공백 제거** — 템플릿을 `%s / %s (%d%%)`에서 `%s/%s (%d%%)`로 바꿔 ` / ` 좌우 공백 2개(각 10px)를 없앴다. 고정부가 88px → 68px로 줄어 `10,000/10,000 (100%)`(advance 278px)가 280px 안에 남아 **24px 유지**되고, 12px 폴백은 `20,000/20,000 (100%)`·`99,999/20,000 (100%)`(290px) 같은 더 긴 줄에만 발동한다.
  - `ScreenReader` `sr_steps`는 `Steps %1$s of %2$s (%3$s%%)` / `걸음수 %1$s / %2$s (%3$s%%)`로 진행률 인자를 더했다.
  - **AOD**: 인터랙티브 진행률 텍스트·필은 없어지고, 어두운 회색 24px `50%`가 같은 자리 `(191, 410, 70×24)`의 **AOD 전용** `progress_ambient`(인터랙티브 `alpha="0"`, `Variant AMBIENT alpha="255"`)로만 남는다. AOD에는 Now Bar가 없으므로 이 자리는 AOD에서만 그린다.
- **버전·도구·문서** — `app/build.gradle.kts` `versionCode 7` · `versionName 0.1.6`. `tools/generate_watchface.py`(v1.10 검증: 편지봉투·배지 폭/잉크/AOD·6시 Now Bar 공백·`steps` 한 줄 advance/12px 폴백/필 내부, WFF 식 평가기 내장), `tools/check_assets.py`(편지봉투 2px 도트·6색 검사), `tools/pixelate_assets.py`(편지봉투 38×26 빌더), `tools/generate_guide.py`(guide_450x450.png v1.10), `docs/images/demo-*.png` 6장 · `preview-aod-watch.png` · `res/drawable-nodpi/preview.png` 재생성(검수 시트 `downloads/watchface-pixel-quest/v016-readme-demo-sheet.png`), `SPEC.md` v1.10 · `README.md`/`README_ko.md` 1:1 대칭 · `AGENTS.md` · 위키 미러 동기화.

#### v1.10 추가 — 날씨·온도계 분리(B안, 2026-12-31)

PR #7(v0.1.6) 검수에서 사용자가 고른 **B안** — "온도 표시 왼쪽에 있던 날씨 아이콘을 큼지막하게 12시 하단 여유 공간에 배치하고 온도 표시 왼쪽 아이콘은 온도계로 바꾸자" — 을 반영했다. `versionCode 7` · `versionName 0.1.6`은 그대로다.

- **분리 날씨 아이콘 36×36 — 12시 아크와 시간 사이 `(207, 41)`**: 중심 `(225, 59)`, 16×16 논리 픽셀 × 2px 도트 + 1 논리 셀(2px) `#12161D` 외곽선 = 18×18 논리 = **36×36 px**(α 0/255 · AA 0px). 상단 배터리 `<Arc>` 테두리 하단(y 28)과 **12px**, 시간 잉크(그림자 포함 상단 y 86)와 **10px** 여유, 필·날짜·구름·캐릭터와 겹침 0px. `[WEATHER.IS_AVAILABLE]`일 때만, AOD에서는 숨긴다.
  - 기존 `weather_*.png` 10종(20×20)을 모두 36×36으로 다시 그렸다 — 4종(sunny·clear_night·rain·snow)은 시안의 16×16 미니 스프라이트 그대로, 나머지 6종(partly_day·partly_night·cloudy·fog·thunderstorm·windy)은 같은 팔레트·2px 도트 규칙으로 새로 그렸다. 팔레트는 v1.8 날씨 색 + `#12161D` 외곽선뿐이다. `[WEATHER.CONDITION]` 0–15 + `[WEATHER.IS_DAY]` 매핑은 그대로다.
- **우상단 `weather_pill` `(306, 71, 68×28, r 11)` — 4색 도트 온도계 아이콘 14×20**:
  - 새 에셋 4종 `icon_thermometer_cold`(≤ 0° `#38BDF8`) · `icon_thermometer_mild`(1–19° `#4ADE80`) · `icon_thermometer_warm`(20–29° `#FACC15`) · `icon_thermometer_hot`(≥ 30° `#F87171`) — 7×10 논리 픽셀 × 2px = **14×20 px**, `#12161D` 외곽선 + `#F1F5F9` 유리, α 0/255 · AA 0px. 모양은 같고 수은주 색만 구간별로 바꾼다.
  - 배치 `(311, 75, 14×20)` + `Condition round([WEATHER.TEMPERATURE])` 4구간 분기(`<= 0` cold · `1..19` mild · `20..29` warm · else hot — `verify_weather_thermo()`가 −60–100° 정수 전 구간을 검산한다).
  - 온도 텍스트 박스 `(326, 72, 46×28)` — 중심 x **349**(v1.9 351에서 −2px). 24px `%d°` 유지, `-10°` 이하·`100°` 이상은 12px 폴백. 시안의 `(312, 75)`·중심 x 348은 두 자리 `24°`·`99°`(advance 44px, 그림자 포함 잉크 325..368)가 온도계(312..325)와 3px 겹쳐서, 온도계를 1px 왼쪽(311..324)으로 · 온도 글자를 1px 오른쪽(중심 349)으로 옮겼다 — `24°`·`99°` 잉크 326..369와 온도계 사이 1px, 필 안 좌우 5·4px 여유, 겹침 0px.
  - `[WEATHER.IS_AVAILABLE]`일 때만, AOD에서는 숨긴다.
- **도구·문서·프리뷰** — `tools/check_assets.py`(에셋 62종 = 61 drawables + 1 font: 날씨 10종 36×36 `check_weather()` 2px 도트·날씨 팔레트·AA 0 검사, 온도계 4종 14×20 `check_thermometer()` 구간 수은주 색 검사), `tools/generate_watchface.py`(분리 아이콘 36×36·온도계 14×20 검증: 아크 12px·시간 10px·겹침 0px, 온도계↔온도 간격, 온도계 구간 161건 검산), `tools/generate_guide.py`(guide_450x450.png), `docs/images/demo-*.png` 6장 · `preview-aod-watch.png` · `res/drawable-nodpi/preview.png` 재생성(검수 시트 `downloads/watchface-pixel-quest/v016-readme-demo-sheet.png` — 날씨 아이콘 10종 ×3 + 온도계 4색 ×6 + 필 컷 ×3 + 12시 아이콘 컷 ×3), `SPEC.md` v1.10 · `README.md`/`README_ko.md` 1:1 대칭 · `AGENTS.md` · 위키 미러 동기화.

#### v1.10 추가 — 편지봉투 44×30 · 24px 배지 · 하단 32×32 아이콘(A안, 2026-12-31)

PR #7(v0.1.6) 검수에서 사용자가 고른 시안 — 편지봉투를 키우고 빨간 배지를 24px로 올리며, 하단 진행바 좌우를 **32×32 등산화(출발)·체커보드 골인 깃발(도착)(A안)** 로 바꾸고 HUD 필과 띄우는 것 — 을 반영했다. `versionCode 7` · `versionName 0.1.6`은 그대로다.

- **편지봉투 `44×30` — 고정 좌표 `(22, 210)`**: `icon_notification_envelope.png`를 2px 도트 22×15 격자(6색 동일: `#FFFFFF` 몸통 · `#DCE3EC` 접힌 덮개 · `#B6C2D1` V 접힘선 · `#E5484D` 빨간 실링 · `#B91C1C` 실링 음영 · `#12161D` 외곽선, α 0/255·AA 0px)로 다시 그렸다. 세로 중심은 y 225 그대로다(v1.10 최초 38×26 `(22, 212)` → 44×30 `(22, 210)`). 시스템 주황 점(x 0..18, y 218..234)과 3px 여유(겹침 0px), 베젤 여유 21.45px, 시간·날짜·심박·걸음수·진행바·배터리·날씨·구름·캐릭터(0–100%)와 겹침 0px다.
- **우상단 빨간 배지 24px — `y 188`, 높이 28, 반지름 6**:
  - 최초 시안 y 200은 봉투 상단 V접힘을 크게 가려 **y 188로 올렸다**. 배지 하단(y 215)이 봉투 상단 테두리(y 210..211)에 걸쳐 **V접힘을 4px만 덮고**(겹치는 봉투 픽셀 204px = V접힘 130px · 외곽선 73px · 몸통 1px) **빨간 실링(y 228..233)은 덮지 않는다(0px)**. 베젤 여유 24.56px.
  - 숫자는 흰색 `#FFFFFF` **Galmuri11-Bold 24px** CENTER(박스 `(66−폭+1, 189, 폭×28)` — Galmuri 잉크가 왼쪽으로 2px 치우쳐 가로 +1px, 세로도 +1px 보정, AA 0px, 채움 밖 0px). 100개 이상(`[UNREAD_NOTIFICATION_COUNT] > 99`)만 **12px `99+`**(정적 문자열, 잉크 x 38..61 · y 196..206).
  - 폭은 실측 24px 잉크 폭 + 좌우 4px(최소 22), `99+`는 12px `99+` 잉크 24 + 8 = 32다 — **한 자리 22 · `11` 24 · `x1` 30 · `1x`/`10` 32 · 그 외 두 자리 38 · `99+` 32**. WFF 식 `expr_notify_badge_width()`는 `[UNREAD_NOTIFICATION_COUNT] < 10 ? 22 : < 100 ? (8 + (floor(x / 10) == 1 ? 10 : 16) + (x % 10 == 1 ? 6 : 14)) : 32`이고 `verify_v110_expressions()`가 1–99 + 100·120·198 전수(102건)에서 규칙값·실측 잉크 폭과 각각 일치함을 검산한다.
  - 배지 `RoundRectangle` 반지름 5 + 2px Stroke = 바깥 반지름 6(외곽 2px `#12161D` · 채움 `#E5484D`, x = 67−폭 · 폭−2 · 높이 26 · y 189) + 상단 1px `#F87171`(y 190) · 하단 1px `#991B1B`(y 213) Rectangle(폭−6, x = 69−폭). `Condition [UNREAD_NOTIFICATION_COUNT] > 0`, AOD 숨김.
- **하단 진행바 32×32 아이콘(A안) — 등산화 → 체커보드 골인 깃발**:
  - `icon_steps.png` 갈색·초록 가죽 등산화(16×16 논리 × 2px + `#12161D` 외곽 2px, 10색, α 0/255·AA 0px) · `icon_finish_flag.png` 흑백 체커보드 골인 깃발(16×16 논리 × 2px + `#12161D` 외곽 2px, 4색, α 0/255·AA 0px). v1.1의 24×24 신발·흰 깃발을 대체한다. `tools/pixelate_assets.py`가 생성하고 `tools/check_assets.py`의 `dot2`(2×2 블록·α 0/255·≤10/4색)가 검사한다.
  - **HUD 필과 띄우기**: 아이콘과 진행바를 3px 내렸다 — `shoe_icon (118, 379, 32×32)` · `finish_flag (298, 379, 32×32)` · `progress_bg (151, 385, 148×20)` · `progress_fill (153, 387, 144×16, 최대 너비 144)`. 아이콘 잉크 상단은 y 381(등산화)·379(깃발)이라 HUD 필(y 332..375) 아래 **5px·3px** 여유(박스 기준 4px·2px), 진행바는 필 아래 **9px**. 세로 중심은 아이콘·진행바 모두 **395**로 같고, 아이콘 잉크와 진행바 좌우 간격은 양쪽 **3px**(등산화는 밑창이 둥근 진행바 끝에 닿지 않아 4.39px)다. 베젤 여유는 `shoe_icon` **10.42px**(최악 모서리 (118, 411)) · `finish_flag` **11.41px**(330, 411) — 아이콘을 더 내리면(y 380+) 베젤 10px를 깬다.
  - 진행바 내부 최대 너비가 148 → **144**가 되어 `expr_progress_width()` = `144 * P / 100`(50% → 72, 100% → 144)이다. 등산화·깃발 y 379 · 진행바 y 385로 `box[1] < 402`는 그대로이고, 6시 Now Bar(y > 402)에서 시작하는 인터랙티브 요소는 없다.
- **도구·문서·프리뷰** — `tools/pixelate_assets.py`(편지봉투 44×30·등산화·체커 깃발 32×32 빌더), `tools/check_assets.py`(62종: 편지봉투 44×30 `check_envelope()`, `icon_steps`·`icon_finish_flag` 32×32 `dot2`), `tools/generate_watchface.py`(24px 배지 폭·잉크·실링 겹침 0px·봉투/배지 겹침 수치, 하단 아이콘 `verify_hud_icons()` — 크기·α·겹침 0px·간격·중심 정렬), `tools/generate_guide.py`(guide_450x450.png), `docs/images/demo-*.png` 6장 · `preview-aod-watch.png` · `res/drawable-nodpi/preview.png` 재생성(검수 시트 `downloads/watchface-pixel-quest/v016-readme-demo-sheet.png` — 봉투 44×30 + 24px 배지 확대컷 4장 + 하단 32×32 아이콘 확대컷·스프라이트 ×6), `SPEC.md` v1.10 · `README.md`/`README_ko.md` 1:1 대칭 · `AGENTS.md` · 위키 미러 동기화.

### v1.9.1 변경 사항 (2026-12-31)

v0.1.5(PR #6) 검수에서 사용자가 확정한 **배경 맵 3px 도트 28색(B안)** · **클래식 타원형 흰색 알림 말풍선 50×39(3안)** · **Wear OS 폰트 캐시 방지 리네임**을 반영했다. `versionName 0.1.5` · `versionCode 6`은 그대로다.

- **배경 맵 3px 도트 28색 (B안)** — 맵 6종 `map_*.png`를 v0.1.4 원본(`4df6af7af`, 450×450)에서 **150×150 평균 다운샘플 → Median-Cut 28색 → ×3 NEAREST**(450×450)로 다시 만들었다. v1.9의 2px 맵을 다시 다운샘플하지 않는다(이중 열화 금지). 6종 모두 28색이고 3×3 블록이 같은 RGBA·알파 0/255다(불투명 셀: 숲 13,377 · 해변 13,075 · 설산 13,389 · 사막 12,989 · 우주 22,500 · 벚꽃 13,760 — 숲·해변·설산·사막·벚꽃은 하늘 투명, 우주는 배경 포함). `tools/pixelate_assets.py`의 맵 규칙(`MAP_BLOCK = 3`, `MAP_COLORS = 28`)과 `tools/check_assets.py`의 `dot3`(3×3 블록 정렬·알파 0/255·≤28색)로 검증한다. 캐릭터 13종(2px·15–16색)과 맵 아이콘 6종(2px·29–32색)은 v1.9 그대로다.
- **알림 말풍선 — 확정 3안: 클래식 타원형(오벌) 흰색 말풍선 50×39** — `bubble_notification.png`를 1px 도트 격자(초타원 power 2.4, AA 0%)로 그렸다: `#FFFFFF` 내부 + 하단 2px 음영 `#DCE3EC` + 2px 외곽선 `#12161D` + 우하단 대각선 꼬리(본체 50×34 아래 5행, 흰색 내부 1,106px · 음영 92px · 외곽선 267px · 투명 485px). 색은 `#FFFFFF`·`#DCE3EC`·`#12161D` 3색뿐이고 알파는 0/255다(AA 0px).
  - `Group name="notification_bubble"` 초기 박스 **(168, 250, 50×39)**, `<Transform x>` = **FOOT_X − 35** · `<Transform y>` = **FOOT_Y − 100** (0.6초 `EASE_IN_OUT` 15fps). 꼬리 마지막 행(32..37열) 중심 x 34.5가 캐릭터 머리 중심 x(FOOT_X − 0.5)에 정렬되고, 꼬리 끝 아래 1px이 캐릭터 머리 첫 불투명 행(FOOT_Y − 60) 위에 온다 — 경로 0–100% 전 구간에서 말풍선–캐릭터 픽셀 겹침 0px다.
  - 숫자는 `#12161D` Galmuri11-Bold **24px** CENTER(박스 `(2, 3, 48×30)`, 기준선 28, 그림자 없음): `1` 잉크 x 21..26 · `12` 13..36 · `99` 10..39, y 6..27 — 모두 말풍선 내부(흰색+음영) 안으로 밖 0px · AA 0px. 100개 이상(`[UNREAD_NOTIFICATION_COUNT] > 99`)은 **`99+` 12px 폴백**(박스 `(0, 2, 50×30)`, 기준선 22, 잉크 x 13..36 · y 11..21, advance 25px, 밖 0px · AA 0px).
  - **레이어 순서**: 캐릭터 바로 위 · HUD(배지 필·시간·날짜·HR) 아래다(v1.6의 "scene 최상단"에서 변경). 경로 중반 67–86%에서 말풍선 박스가 HR 배지 필과, 날짜 ON일 때 71–100%에서 날짜 글자와 겹치지만 말풍선이 뒤에 깔리므로 HR 숫자(`105` 등)와 날짜가 가려지지 않는다(겹쳐도 HUD가 항상 위). AOD에서는 `Variant mode="AMBIENT" alpha="0"`으로 숨긴다.
- **폰트 파일 리네임 — `res/font/pixel_quest.ttf` → `res/font/galmuri_11_bold.ttf`** — Wear OS 5 워치7 실기기에서 v0.1.4 → v0.1.5 덮어쓰기 설치 때 `res/font/pixel_quest.ttf` 경로가 같아 이전 Unifont가 캐시로 남아 보이는 현상을 겪었다. 파일명·WFF `<Font family="galmuri_11_bold">`(101곳)·`tools/check_assets.py`·문서 참조를 함께 바꿨다. `.github/workflows/release-apk.yml`의 패키지 검사 항목(`font/pixel_quest` → `font/galmuri_11_bold`)은 Pickle GitHub App에 `workflows` 권한이 없어 푸시하지 못했고, 수정본을 `downloads/watchface-pixel-quest/watchface-pixel-quest-release-apk.yml`에 두어 사용자가 저장소에 올린다. 폰트 내용은 Galmuri11-Bold v2.40.4 서브셋 그대로(107 코드포인트, 10,356 bytes)다.
- **도구·문서·프리뷰** — `tools/pixelate_assets.py`(맵 3px·28색 + 말풍선 50×39 빌더), `tools/check_assets.py`(58/58 OK · 맵 `dot3` · 말풍선 3색 AA 0%), `tools/generate_watchface.py`(WFF v2 XSD 통과 · `<Outline>/<Shadow>` 0개 · 말풍선 숫자 4종 내부 밖 0px · AA 0px · 꼬리 정렬 검증), `tools/generate_guide.py`(guide_450x450.png), `docs/images/demo-*.png` 6장 · `preview-aod-watch.png` · `res/drawable-nodpi/preview.png` 재생성(검수 시트 `downloads/watchface-pixel-quest/v015-v2-readme-demo-sheet.png`), `SPEC.md` v1.9.1 · `README.md`/`README_ko.md` 1:1 대칭 · `AGENTS.md` · 위키 미러 현행화.

### v1.9 변경 사항 (2026-12-31)

사용자가 2px 도트 배경 위 폰트 비교 3종(A 현재 Unifont · B `Galmuri11-Bold` · C Neo둥근모) 중 **`B: Galmuri11-Bold (가장 굵고 또렷, AA 0%)`** 를 확정해, 폰트 교체·정수배 글자 크기·확대 필·2px 도트 에셋을 한 번에 반영했다. `versionCode 5 → 6`, `versionName 0.1.4 → 0.1.5`.

- **폰트 교체 — Galmuri11-Bold v2.40.4 (SIL OFL 1.1)** — `app/src/main/res/font/pixel_quest.ttf`를 `quiple/galmuri` v2.40.4의 `Galmuri11-Bold.ttf`(© 2019–2025 Lee Minseo, quiple@quiple.dev) 서브셋으로 교체했다. 코드포인트 **107자**(ASCII `0x20–0x7E` 95자 + NBSP + `°` U+00B0 + 한글 `월화수목금토일오전후` 10자 — v0.1.4 Unifont 서브셋과 같은 범위), **10,356 bytes**, `fontTools.subset`으로 잘라 name 테이블에 원 저작권·OFL 1.1 표시와 `Pixel Quest subset of Galmuri11 Bold v2.40.4` 설명을 남겼다. 라이선스 원문은 `LICENSES/OFL-1.1-Galmuri.txt`(Unifont 라이선스 파일은 삭제).
  - Galmuri11-Bold는 **네이티브 12px 격자**(unitsPerEm 1200)라 글자 크기를 **정수배 48px(4×12) · 24px(2×12) · 12px(1×12 폴백)** 만 쓴다 — 16·18·20px 같은 비정수배는 글자 가장자리 픽셀의 최대 38%가 반투명(안티앨리어싱)해진다. 정수배 크기에서는 **AA 0.0%**(`generate_watchface.py`가 모든 샘플 문자열의 반투명 픽셀 0을 검증).
  - 글자 폭이 비례폭이다(60px 기준 `1` 25px · 다른 숫자 40px · `:` 25px · `%` 60px · `°` 30px): 24px에서 `1` 10px · 다른 숫자 16px · `:` 10px · `%` 24px · `°` 12px · `-` 12px · `,`·`(`·`)`·공백 10px · `/` 14px.
- **시간 48px (4×12px)** — v0.1.4의 68px를 48px로 낮췄다. 시안 B의 60px는 `12:15`(advance 155px)만 들어가고, 24시간 1,440분 중 237분(16.5%)만 확대 필 사이(164px)에 들어가 `19:30`·`12:59`는 날씨 필과 2–3px, `23:59`·`00:00`(advance 185px, 잉크 180px)은 배터리 필과 최대 9px·날씨 필과 최대 11px 겹쳤다. 48px에서는 1,440분 전부 흰 글자 x 153..297 · 그림자 포함 x 151..299 · 최대 advance 148px로 들어가 **배터리 필과 11px · 날씨 필과 7px 여유(겹침 0px)** 이고, 시각에 따라 크기가 튀지 않는다.
  - 시간 박스 **`(107, 76, 240 × 72)`** — WFF CENTER 정렬 기준선 y 132, 잉크 y 86..134(그림자 포함). 날짜 잉크(그림자 포함 y 142..172, v1.11 v2)와 8px(흰 글자 12px), Arc 테두리와 0px 겹침.
- **24px 글자 (2×12px)** — 날짜 `(106, 139, 240 × 34)`(EN `Dec 23, Wed` advance 168px · KO `12월 23일 (수)` 170px), 걸음수 `(86, 333, 280 × 40)`(`5,000 / 10,000` 192px · `99,999 / 20,000` 214px · `123,456 / 20,000` 224px · `1,234,567 / 20,000` 250px ≤ 280px), 진행률 `(191, 410, 70 × 24)`(`50%` 56px), 배터리 % `(81, 70, 62 × 32)`(`69%` 56px), 날씨 온도 `(328, 72, 46 × 28)`(`12°` 38px · `24°`·`99°` 44px · `-9°` 40px), 심박수 `(221, 179, 44 × 30)`(`88` 32px · `100`·`139`·`199` 42px).
- **12px 폴백 (1×12px, AA 0)** — 24px로 상자·필을 넘는 드문 값만 12px로 줄인다.
  - **긴 온도** `Condition round([WEATHER.TEMPERATURE]) <= -10 || round([WEATHER.TEMPERATURE]) >= 100`: `-10°` 25px · `-11°` 22px · `-12°` 25px · `-99°` 28px · `-100°` 33px · `100°` 27px · `999°` 30px — 모두 온도 상자 46px 안. 조건을 반올림 값으로 비교하므로 `-9.6°`가 `-10°`로 표시되면서 24px로 남아 잘리는 경우가 없다(18px는 AA 8px, 16px는 AA 64px가 생겨 제외).
  - **배터리 `100%`** — 24px advance 66px > 필 62px → `[BATTERY_PERCENT] >= 100`에서 12px(advance 33px, 잉크 96..128).
  - **진행률 `100%`** — 같은 이유(66px > 필 62px)로 `round(P) >= 100`에서 12px(advance 33px, 잉크 210..242). AOD 진행률 텍스트(필 없음)는 24px 유지 — 「100%」 advance 66px ≤ 상자 70px.
  - **심박수 `200`–`255`** — 24px 3자리 advance 48px > 상자 44px → `[HEART_RATE] >= 200`(빨강 구간)에서 12px(advance 24px, 잉크 229..256). `100`–`199`는 24px 그대로다.
  - **AM/PM** 12px — 박스 `(303, 115, 44 × 24)` START 정렬(`AM` 19px · `PM` 18px · `오전`·`오후` 24px), 흰 글자 잉크 x 303..326 · y 121..132(그림자 302..327 × 120..133). 시간 흰 글자 하단 y 132와 같은 기준선, `04:12` 기준 시간 흰 글자와 12px(그림자 9px), 12시간제 전 시각 겹침 0px, 확대된 날씨 필(y 71..98) 아래 21px(16px는 AA 70px라 제외).
  - **알림 말풍선 숫자** 12px — 박스 `(0, 1, 28 × 18)`, 잉크 y 4..15, `999` advance 24px ≤ 28px, 말풍선 불투명 픽셀 안에 들어간다.
- **확대 필 좌표**
  - `battery_pct_pill` **`(80, 69, 62 × 32)` r 11** — 텍스트 박스 `(81, 70, 62 × 32)`, `69%` 잉크(그림자 포함) 83..139 · y 73..97, 필 안 좌우 3px 여유. 베젤 여유 12.02px.
  - `weather_pill` **`(306, 71, 68 × 28)` r 11** — 아이콘 **`(308, 75, 20 × 20)`**(시안 B의 310에서 −2px 보정: 두 자리 양수 `24°`·`99°`의 advance 44px가 들어가도록), 온도 박스 `(328, 72, 46 × 28)` 중심 x 351. `12°` 잉크 332..367(아이콘과 3px), `24°` 329..370(아이콘과 1px), 12px 폴백 `-12°` 339..363(10px) — 모두 필(306..373) 안, 아이콘·Arc·시간과 겹침 0px. 베젤 여유 10.72px(최악 모서리 (374, 71) r=214.3 — 모든 고정 박스 중 가장 타이트하지만 ≥ 10px).
  - `hr_badge` **`(187, 178, 80 × 30)` r 15** + 하트 **`(195, 182, 24 × 24)`** — 시안 B의 78×30에서 오른쪽 +2px 보정(3자리 `100`–`199`의 ±2px 그림자가 둥근 모서리 밖으로 나가지 않게). 2자리·3자리가 같은 필·하트·숫자 박스 `(221, 179, 44 × 30)`(중심 x 243, 기준선 204)를 쓴다: `88` 잉크(그림자 포함) 225..259(하트와 6px), `100`–`199` 220..263(하트와 1px), 모두 필 안. 한국어 날짜 잉크(그림자 포함 최대 y 168)와 10px(흰 글자 12px), 날짜 OFF(y −42)에서는 시간 잉크(y 최대 134)와 2px 여유. 베젤 여유 161.97px.
- **2px 도트 에셋 (`tools/pixelate_assets.py`, 멱등)** — 맵·캐릭터·맵 아이콘을 모든 2×2 블록이 같은 RGBA·알파 0/255인 진짜 2px 도트로 통일했다(안티앨리어싱 0).
  - 맵 6종 `map_*.png` 450×450: 225×225 평균 다운샘플 → **Median-Cut 36색** → ×2 NEAREST. (46k–77k색 → 36색, 불투명 셀 29,376–50,625개.)
  - 캐릭터 13종 `character_*.png` 52×64: 26×32 평균 다운샘플 → **Median-Cut 16색**(celebrate_3은 15색) → 알파 평균 128 이상 255·미만 0 이진화 → ×2 NEAREST.
  - 맵 아이콘 6종 `icon_map_*.png` 96×96: 48×48 → **Median-Cut 29–32색** → ×2 NEAREST.
  - `aod_character.png`는 새 `character_idle`의 2px 불투명 실루엣을 1색 `#8A93A6`으로 다시 그렸다. `character_shadow.png`·깃발·구름·별·폭죽·HUD 아이콘·날씨 아이콘(이미 2×2 논리 픽셀)·말풍선은 그대로다.
  - 길·깃발·다리·집 좌표는 2×2 블록 경계 다운샘플이라 그대로 유지된다. `tools/check_assets.py`에 `dot2` 검증(2×2 블록 정렬·알파 이진화·색 상한: 맵 ≤36 · 캐릭터 ≤16 · 맵 아이콘 ≤32 · AOD 실루엣 1색)을 추가했다.
- **도구·문서·프리뷰** — `tools/generate_watchface.py`(v1.9: 24시간 1,440분 전부 + 12시간제 12시 문자열의 시간 잉크·advance·필 겹침, 날짜·걸음수·심박수·진행률·배터리·날씨·AM/PM·알림 숫자의 모든 가능한 값에 대해 advance ≤ 상자·잉크 ⊆ 필·아이콘 겹침 0px·AA 0px 검사), `tools/generate_guide.py`(v1.9), `design/guides/guide_450x450.png`, `docs/images/demo-*.png` 6장 · `preview-aod-watch.png`, `app/src/main/res/drawable-nodpi/preview.png` 재생성(검수 시트 `downloads/watchface-pixel-quest/v015-readme-demo-sheet.png`), `SPEC.md` v1.9 · `README.md`/`README_ko.md` 1:1 대칭 · `AGENTS.md` 현행화.

### v1.8 변경 사항 (2026-12-30)

0.1.3 실기기 피드백("심박수표시, 날짜표시가 정상적으로 표현이 안되 실제로 꺼지지 않고 위치가 밀리기만 해" · "날씨온도가 없지?" · "별은 이상하다 빼자")과 날씨 1안 확정("1안이 좋네. 그런데 날씨아이콘이 배치되니까 기존에 햇님이랑 초승달이 어색하거든… 햇님이랑 초승달은 빼는건 어때?")을 반영했다. `versionCode 4 → 5`, `versionName 0.1.3 → 0.1.4`.

- **1안 날씨·온도 (Top-Right Arc)** — 상단 배터리 `<Arc>` 오른쪽에 `weather_pill` `(308, 66, 60 × 28, r 10)`를 둔다. 스타일은 `battery_pct_pill`과 같은 미니 다크 필(`#990F172A` 60% + `#66CBD5E1` 1px 테두리, AOD 숨김)이다. 왼쪽 `%` 필(중심 x 114)의 좌우 대칭 중심 x 336에서 2px 오른쪽(중심 338) — 시간 잉크와의 겹침을 피하기 위한 위치다.
  - `Condition [WEATHER.IS_AVAILABLE]` 안에만 두고 Default는 없다 — 날씨 데이터가 없으면 필·아이콘·온도가 함께 숨는다. `[WEATHER.IS_ERROR]`가 참이어도 `IS_AVAILABLE`이 참인 stale 데이터는 WFF v2 문서대로 그대로 보여 준다.
  - **아이콘** `(311, 70, 20 × 20)` — 10 × 10 논리 픽셀을 2 × 2 블록으로 확대한 안티앨리어싱 없는 픽셀 아트. `[WEATHER.CONDITION]` 0–15를 빠짐없이 매핑하고(아래 표) 맑음·구름 조금은 `[WEATHER.IS_DAY]`로 낮/밤 아이콘을 고른다.
  - **온도** `%d°` (값은 `round([WEATHER.TEMPERATURE])`) `(333, 66, 32 × 28)` CENTER, **20px** 흰색 `#FFFFFF`, 4방향 ±1px `#cc0b1020` 그림자 `PartText` 4장(`battery_pct`와 동일). 4글자가 되는 온도(`-10°` 이하 · `100°` 이상 — 예: `-12°`)는 `Condition [WEATHER.TEMPERATURE] <= -10 || [WEATHER.TEMPERATURE] >= 100`으로 **16px** 같은 상자에 그려 잘리지 않는다(20px `12°`·`-9°` advance 30px, 16px `-12°`·`-99°`·`100°` 32px — 모두 상자 32px 안).
  - **폰트** — `pixel_quest.ttf` 서브셋에 `°`(U+00B0)를 같은 GNU Unifont 15.1.01(`unifont.otf`)에서 추가했다(106 → 108 글리프, 5,424 → 5,468 bytes, OFL 1.1 유지).
  - `ScreenReader` `sr_weather` 추가(한·영: `Weather %1$s, %2$s degrees` / `날씨 %1$s, 섭씨 %2$s도`, 인자 `[WEATHER.CONDITION_NAME]`·온도).
  - 위치 검증 — `12:15` 등 시간 흰 글리프 끝 x=305에서 필 좌단 308까지 **3px**(그림자 끝 x=307과는 0px 겹침), 상단 Arc 테두리 등근 캡 아래 **5.1px**(겹침 0px), 베젤 여유 **11.15px**(최악 모서리 (368, 66) r=213.8 ≤ 215).
- **해·달 천체 제거** — `build_celestial`에서 태양·달(`orbit_part`)을 없애고 별(새벽 40%·밤 100%)과 구름(새벽·낮)만 남겼다. 4단계 하늘 색 밴드는 그대로다. `sun.png`·`moon.png` 삭제, `SUN_ORBIT`·`MOON_ORBIT`·`orbit_part`·궤도 충돌 검사 삭제.
- **별 2개 제거** — 50% 체크포인트 별(`flag_50_star`)과 75% 이상 도착 불빛(`arrival_light`)을 뗐다. `star.png` 삭제. 체크포인트 깃발 3개(회색 `flag_off` → 25/50/75% `flag_on`), 도착 깃발(0–99% `flag_off` · 100% `flag_on`), 100% 폭죽은 유지한다.
- **꾸미기 토글 버그 수정** — `show_date`·`show_heart_rate` Condition을 `[CONFIGURATION.show_date] == "TRUE"` · `[CONFIGURATION.show_heart_rate] == "TRUE"` 비교로 고쳤다. WFF에서 BooleanConfiguration 값은 문자열이라 `"FALSE"`도 비어 있지 않아 참으로 평가됐고, 그래서 끄기에서도 표시가 사라지지 않고 `heart_rate_row`의 `Transform y`(−34)만 적용됐다. `heart_rate_row`의 `Transform`은 이미 `== "TRUE"` 비교식이라 그대로 둔다.
- **에셋 체크리스트 58종**(57 drawables + 1 font) — `star`·`sun`·`moon` 3종 제외, `weather_*.png` 10종 추가. `tools/check_assets.py` · `tools/generate_watchface.py`(날씨 조건 0–15 커버리지·온도 advance·시간 잉크/Arc 충돌 검사)·`tools/generate_guide.py`(v1.8), `design/guides/guide_450x450.png`, `docs/images/demo-*.png` 6장 · `preview-aod-watch.png`, `res/drawable-nodpi/preview.png` 재생성.

### v1.7 변경 사항 (2026-12-23)

사용자가 0.1.3 실기기 스크린샷(설산 12:11 · 69% · ♥ 81 · 3,984 / 12,000)을 보내며 요청한 **최종 릴리스 전 리다듬기 3건**을 반영했다. `versionCode 4` · `versionName 0.1.3`은 그대로 둔다.

- **배터리 % 가독성** — 18px 초록 숫자 `(90, 64, 48 × 22)`를 **20px** 박스 `(86, 66, 56 × 28)` CENTER로 키우고, 뒤에 미니 반투명 다크 필(`#990F172A` 60% + `#66CBD5E1` 1px 테두리, 반지름 10, AOD 숨김)을 깔았다. 숫자 색은 **21–100% 흰색 `#FFFFFF`**, **≤20%만 밝은 빨강 `#FF9E9E`** 이고, `#cc0b1020` 4방향 ±1px 그림자 PartText 4장이 뒤에 있다. 필은 아크 왼쪽 끝(중심 x 114, 테두리 캡 아래 y 60.9)에서 5.1px 아래에 놓이고, `100%` advance 40px가 필(56px) 좌우 8–10px 여유로 들어간다. 시간 잉크(그림자 포함 `(142,85–(308,132)`)와 0px 겹침, 베젤 여유 13.81px.
  - 아크 채움 3단계 색(≤20 `#F87171` / 21–50 `#FACC15` / 51–100 `#4ADE80`)은 그대로다.
  - 천체(태양·달) 궤도는 바꾸지 않았다 — 아침 태양(06:08–09:07)·새벽 달(01:51–04:21)이 이 자리 뒤를 지나지만, `battery_pct_pill`이 천체보다 위 레이어(13)라 숫자·글자는 항상 가려지지 않는다(0.1.3의 18px 숫자와 같은 위치).
- **심박수 → 날짜 아래 중앙** — 하단 RPG 상태 바 우측에서 빠져나와 날짜 박스 `(105, 134, 240 × 34)` 바로 아래 중앙(시각 중심 y 184.5)에 왔다. 하트 아이콘 `24 × 24`(원본 스프라이트 크기, 5구간 색 유지) + **24px** 숫자(흰색, 측정 불가 `--`는 `#ffc7ced8`)를 가로 중앙 정렬하고, 뒤에 미니 다크 필(반지름 15, AOD 숨김)을 깐다. 숫자 그림자는 `#cc0b1020` **4방향 ±2px** PartText 4장이다.
  - 2자리 이하(1–99·`--`): 하트 `(199, 174, 24 × 24)` + 숫자 `(226, 167, 26 × 32)` + 필 `(191, 170, 68 × 30)` → 묶음 잉크 199–250(중심 224.5).
  - 3자리(100–, 노랑·빨강 구간): `Condition [HEART_RATE] >= 100`으로 하트 `(195, 174, 24 × 24)` + 숫자 `(220, 167, 38 × 32)` + 필 `(187, 170, 78 × 30)` → 묶음 잉크 195–256(중심 225.5).
  - `show_heart_rate` 토글(기본 TRUE)은 그대로다. **`show_date`가 OFF면** `Group name="heart_rate_row"`의 `<Transform target="y" value="[CONFIGURATION.show_date] == "TRUE" ? 0 : -34">`가 심박수 행을 34px 위로 올려 시간 바로 아래(필 y 136–166)에 붙는다 — 기본값(날짜 숨김)에서도 빈 자리가 생기지 않는다.
  - 경로 0–100% 전 구간에서 캐릭터·알림 말풍선·체크포인트 깃발·도착 불빛·도착 깃발·폭죽·시간·날짜·천체와 픽셀 겹침 0건, 베젤 여유 157px 이상(날짜 ON/OFF 모두).
- **하단 걸음수 단독 중앙** — 심박수가 빠진 `hud_badge_row` `(77, 332, 296 × 44, r 22)` 안에서 `steps`를 `(87, 334, 200 × 40)` 좌측 정렬 → **`(85, 334, 280 × 40)` CENTER 정렬**로 넓혔다. 26px 기준 `99,999 / 20,000` advance 195px(좌우 42.5px 여유), 16자 `123,456 / 20,000`도 208px(좌우 36px 여유)로 잘리지 않는다. 진행바·`hud_badge_pct`는 그대로다.
- `tools/generate_watchface.py` 검증 확장 — 심박수 행(날짜 ON/OFF × 2·3자리)의 글자 advance·시간/날짜 잉크 겹침·베젤 여유·천체 픽셀 충돌 검사, 배터리 % 필의 시간 잉크 겹침 검사. `tools/generate_guide.py` → `design/guides/guide_450x450.png`, `docs/images/*.png`·`preview.png` 재생성.

### v1.6 변경 사항 (2026-12-23)

v0.1.3 작업으로 **상단 `<Arc>` 배터리 게이지(B안)** 와 **캐릭터 머리 위 미니 픽셀 알림 말풍선**을 추가했다.

- **상단 `<Arc>` 배터리 게이지 (B안)** — 중심 `(225, 225)`, `±33°`(10시 54분–1시 6분). 어두운 테두리 `R 204`·`14px` `#960b1020`, 트랙 `R 203.5`·`9px` `#58cbd5e1`(`width=height=407`, `cap="ROUND"`). 채움 아크는 `<Transform target="endAngle">` 값 `-33 + 66 * clamp([BATTERY_PERCENT], 0, 100) / 100.0`(0.6초 `EASE_IN_OUT` 15fps)으로 배터리 잔량만큼 자라고, 3단계 색 Condition으로 나눈다: `≤20%` `#F87171` / `21–50%` `#FACC15` / `51–100%` `#4ADE80`.
- **배터리 % 숫자** — 박스 `(90, 64, 48 × 22)` CENTER, `18px`, 게이지와 같은 3단계 색, 분리 그림자 `PartText` 4장(±1px, `#cc0b1020`). `100%` advance 36px가 상자(48px)에 들어간다. `ScreenReader` `sr_battery`.
- **알림 말풍선** — `res/drawable-nodpi/bubble_notification.png` (`28 × 22`, `#12161D` 외곽선 · `#FDE047` 노란 본체 · `#FEF9C3` 상단 하이라이트 · 중앙 3단 꼬리). `Condition` `[UNREAD_NOTIFICATION_COUNT] > 0` 안에만 두고 Default는 없다 — 0개면 완전히 숨는다.
- **말풍선 동행** — `Group name="notification_bubble"` 초기 박스 `(189, 264, 28 × 22)` + `<Transform target="x" value="FOOT_X - 14">` / `<Transform target="y" value="FOOT_Y - 86">` + `Animation duration=0.6 EASE_IN_OUT fps=15`. 꼬리 끝이 캐릭터 머리 꼭대기 위에 오고, 내부 `PartText` 숫자는 `16px` `#12161D` CENTER(`%d`, `[UNREAD_NOTIFICATION_COUNT]`, 그림자 없음, `ScreenReader` `sr_notifications`). `AOD` 숨김(`Variant mode="AMBIENT" alpha="0"`), scene 최상단 레이어.
- **절대 규칙 유지** — `<Outline>`/`<Shadow>` 태그 0개(분리 그림자 `PartText`만 사용).
- `tools/check_assets.py`에 `bubble_notification.png` 등록(총 51개), `versionCode 3 → 4`, `versionName 0.1.2 → 0.1.3`.

### v1.5 변경 사항 (2026-12-23)

0.1.2 APK 워치7 실기기 스크린샷(해변 11:31 · 3,587 / 10,000 · ♥ 85 · 36%) 피드백 "날짜요일표시가 너무 작아서 안보여. 그리고 다국어 처리도 필요할듯"을 반영했다.

- **날짜·요일 확대 (18px → 26px)** — 날짜 박스 `(140, 138, 170 × 26)` → **`(105, 134, 240 × 34)`** (중심 225,151 유지, 시간 박스와 같은 가로 범위). 26px에서 `Dec 23, Wed` advance 143px · `12월 23일 (수)` advance 182px가 상자(240px) 양쪽에 29px 이상 여유를 두고 들어간다. 날짜 잉크(그림자 포함)는 영어 `(153,140–(298,166)` · 한국어 `(135,138–(314,166)`이며 68px 시간 잉크(그림자 포함 `(142,85–(308,132)`)와 6px 이상 떨어지고, 원형 베젤 여유 74.4px · 천체 궤도 픽셀 충돌 0건이다.
- **한국어/영어 자동 표기** — WFF `<Template>`의 형식 문자열을 `res/values/strings.xml`의 **`date_format`** 리소스 이름으로 넘기고, Android 리소스 한정자로 기기 언어를 고른다.
  - `res/values/strings.xml`(영어 기본): `%1$s %2$d, %3$s` → `Dec 23, Wed`
  - `res/values-ko/strings.xml`(한국어): `%1$s %2$d일 (%3$s)` → `12월 23일 (수)`
  - 인자는 `[MONTH_S]`, `[DAY]`, `[DAY_OF_WEEK_S]`. `<Localization>`을 고정하지 않아 기기 로케일을 따른다(한국어 기기 `12월`·`수`, 영어 기기 `Dec`·`Wed`).
  - 0.1.2의 `[LANGUAGE_CODE] == "ko"` Condition 분기는 Wear OS 5 실기기에서 `Dec 23, Wed`만 나와 제거했다.
- **폰트** — `pixel_quest.ttf`(Unifont 15.1.01 서브셋, 5,424 bytes)에 한글 글리프 `월 일 화 수 목 금 토`가 이미 있어 폰트 변경 없이 `12월 23일 (수)`가 깨지지 않는다(렌더 검수 완료).
- `tools/generate_watchface.py`의 글자 advance·잉크 충돌 검증을 26px 기준 두 언어 문구(`Dec 23, Wed`, `12월 23일 (수)`)로 갱신했다.
- `design/guides/guide_450x450.png` 재생성(날짜 박스·26px 표기), `docs/images/*.png`·`preview.png` 동기화 재생성(기본 날짜 숨김 상태라 그림은 동일).

### v1.4 변경 사항 (2026-12-23)

0.1.2 APK 워치7 실기기 스크린샷(해변 11:13 · 3,587 / 10,000 · ♥ 88 · 36%) 피드백을 반영했다.

- **글자 가로 2중 출력 버그 수정** — Wear OS 5 WFF 엔진은 `<Font>` 안에 `<Outline>`·`<Shadow>` 자식을 겹치지 않고 가로로 나란히 두 번 그렸다(`11:1311:1…` · `3,587 / 10,0003…` · `36%36%` · `88` 좌우 중복). `<Outline>`·`<Shadow>` 태그를 **전부 제거(0개)**하고, 0.1.0·0.1.1에서 정상 동작한 별도 `PartText` 그림자 레이어로 바꿨다.
  - 시간·날짜·AM/PM: `#cc0b1020` 그림자 `PartText`를 `(-2,0)` · `(2,0)` · `(0,-2)` · `(0,2)` 4방향(AM/PM은 ±1px)에 깐 뒤 맨 위에 흰 `#ffffffff` 본문 `PartText` 1장.
  - 하단 다크 필 위 걸음수·심박수: 같은 `PartText`를 `(+2,+2)`에 1장, 진행률: `(+1,+1)`에 1장. 그림자 레이어는 모두 `Variant mode="AMBIENT" alpha="0"`으로 AOD에서 숨긴다.
- **상단 시간 확대** — 54px → **68px**. 박스 `(105, 67, 240 × 76)` → `(105, 63, 240 × 84)` (중심 225,105 유지). 68px `23:59` advance 170px가 상자 양쪽에 35px씩 여유를 두고 들어간다.
- **날짜·AM/PM 재배치** — 날짜 `(140, 130, 170 × 26)` → `(140, 138, 170 × 26)`(중심 y 151, 8px 아래), AM/PM `(300, 88, 44 × 24)` → `(311, 88, 44 × 24)`(커진 시간 잉크 오른쪽 끝 306 밖, 그림자 포함 308 밖).
- **천체 궤도 조정** — 68px 시간 잉크(상단 y 85, 잉크+그림자 (142,85–(308,132))와 겹치지 않게 태양 16:30·19:30과 달 19:30의 y를 56/68 → **46**으로 올렸다(20:30은 48 유지). 24시간 1분 간격으로 태양·달 불투명 픽셀과 시간·날짜·AM/PM 잉크(그림자 포함) 충돌 0건을 `tools/generate_watchface.py`가 검증한다.
- `tools/generate_watchface.py`가 생성 결과에 `<Outline>`/`<Shadow>` 태그가 0개인지, 글자 advance가 상자 폭 안에 들어가는지, 천체 픽셀과 글자 잉크가 안 겹치는지 자동 검증한다.

### v1.3 변경 사항 (2026-12-23)

워치7 실기기 가독성 피드백(걸음수 잘림·HUD 정렬)과 사용자 지시("헷갈리니까 배경지붕자체 깃발은 모두 제거 하고 회색디폴트 달성 시 빨강으로 통일 어때?")를 반영했다.

- **B안 v2 HUD 가독성·정렬** — 걸음수·심박수 줄과 진행률 뒤에 반투명 다크 배지 필(`#990F172A` 60% + `#66CBD5E1` 1px 테두리, AOD 숨김)을 둔다. `hud_badge_row (77, 332, 296 × 44, r 22)` 하나에 걸음수 `(87, 334, 200 × 40)` · 하트 `(292, 343, 24 × 24)` · 심박수 `(324, 334, 44 × 40)`를 같은 시각 중심 y=354에 맞춰 넣고, `hud_badge_pct (194, 406, 62 × 30, r 12)` 안에 진행률 `(190, 409, 70 × 24)`을 정중앙 정렬로 둔다. `20,000 / 20,000`(15자)도 잘리지 않는다.
- **글자 외곽선 + 그림자** — 기존 `*_shadow` 복사본 `PartText`를 없애고 WFF `<Font>`의 `<Shadow>` + `<Outline>`(`#ff0b1020`)으로 통일했다. 시간 54px: 외곽선 3.0px + 그림자 `#b3000000` (2, 2, r 1.0), 걸음수·심박수 26px: 외곽선 2.5px + 그림자, 날짜 18px·진행률 20px·AM/PM 16px: 외곽선 2.0px + 그림자 (1.5, 1.5, r 0.8).
- **상단 시간을 PartText로 전환** — WFF v2 XSD의 `TimeText > Font`에는 `Outline`·`Shadow` 자식이 없어, `PartText`를 `[IS_24_HOUR_MODE]` Condition으로 24시간제(`[HOUR_0_23_Z]:[MINUTE_Z]`)·12시간제(`[HOUR_1_12_Z]:[MINUTE_Z]`) 분기했다. 덕분에 `ScreenReader`(`sr_time`)로 시간 읽기도 붙일 수 있게 됐다(15절).
- **배경 지붕 깃발 제거 + 통일 도착 깃발** — `map_forest.png`·`map_snow.png`(및 설정용 `icon_map_forest.png`·`icon_map_snow.png`)의 건물 지붕에 그려져 있던 정적 깃발을 제거했다(나머지 4개 맵 `beach`·`desert`·`space`·`blossom`에는 원래 깃발이 없어 그대로). 대신 모든 6개 맵 공통의 도착 깃발을 100% 도착 지점 문/입구 바로 옆 `(331, 196, 28 × 36)`(깃대 밑 `(338, 230)`)에 두고, **0–99%는 회색 `flag_off`, 100% 달성 시 빨간 `flag_on` + 폭죽**으로 통일했다. 도착지 불빛도 깃발 바로 위 `(338, 168)`로 옮겼다.
- `versionCode 2 → 3`, `versionName 0.1.1 → 0.1.2`.

### v1.2 변경 사항 (2026-12-23)

워치7 실기기 스크린샷 피드백("캐릭터가 메인루트를 벗어나 있어")을 반영해 경로·깃발·천체 좌표를 고쳤다.

- **캐릭터 경로·체크포인트 깃발을 실제 흙길 위로** — v1.1 경로(`(86,360)` → `(344,186)`)는 `map_forest.png`의 실제 S자 흙길 중심선보다 왼쪽 풀밭/개울 쪽에 있어서 캐릭터와 깃발 3개가 길을 벗어나 보였다. v1.2는 `map_forest.png` 흙길 픽셀을 직접 측정해 0%를 하단 HUD 바로 위 흙길 `(203,350)`, 100%를 통나무집 문 앞 `(318,231)`에 두었다(8절 표·수식 갱신). 체크포인트 깃발 3개는 깃대 밑이 25%·50%·75% 흙길 지점에 바로 서도록 옮겼다.
- **해·달 궤도 이동** — 낮 태양이 `(338,86)`에 고정되어 08:16에 집 지붕의 빨간 깃발과 겹쳤다. 태양(05:30–19:30)과 달(19:30–05:30)은 시간에 따라 하늘 안전 영역(위쪽 띠 + 왼쪽 띠)을 지나는 궤도(`SUN_ORBIT`·`MOON_ORBIT`)로 움직인다. 시계 숫자(`08:16` 등)·날짜·지붕 깃발·다른 맵 건물 실루엣과 겹치지 않는다(5절 갱신).
- `aod_path.png` 점선 길과 `preview.png`, 가이드 이미지도 새 경로 좌표로 다시 그렸다.

### v1.1 변경 사항 (2026-12-22)

확정 시안 **v4**(`design/concepts/forest_mockup_v4.png`, A안)에 맞춰 화면 레이아웃을 다시 설계했다.

- **원형 잘림 수정** — v1.0 좌표는 원형 450 × 450 베젤(중심 225,225 · 반지름 225) 밖으로 나가는 곳이 있었다: 상단 걸음수(`x=62, y=30`), 심박수(`x=292, w=96, y=30`), 하단 진행바(`x=85, y=398, w=280`). v1.1은 3절 표의 모든 HUD·진행바 박스와 화면 고정 요소(천체·깃발·폭죽·출발/도착 영역·캐릭터 경로)의 모서리가 베젤 안쪽 **최소 10px 여유(r ≤ 215)** 에 들어오도록 좌표를 다시 잡았다. 가장 타이트한 3절 박스는 `heart_rate`(모서리 (365, 384) r=211.9 · 여유 13.15px)이다. 함께 고친 것: 폭죽 `160 × 120 @ (272, 92)` → `112 × 88 @ (292, 110)`, 출발 영역 `x 42–118, y 292–372` → `x 58–128, y 288–356`, 진행바 채움 최대 너비 `276` → `148`.
- **A안 하단 게임 HUD** — 상단은 `17:20` 시간 단독 중앙 정렬. 하단 진행바 바로 위 1줄 RPG 상태 바에 좌측 걸음수(`5,000 / 10,000`), 우측 심박수(하트 아이콘 + `72`)를 배치했다.
- **숫자 옆 중복 신발 제거** — 걸음수 숫자 옆 신발 아이콘을 없앴다. 신발 아이콘은 진행바 좌측에 하나만 두고, 진행바 우측에 흰 도착 깃발 아이콘(`icon_finish_flag.png`)을 추가했다.
- 이 좌표는 `tools/generate_watchface.py`(watchface.xml 생성·원형 안전 검증)와 `tools/generate_guide.py`(guide_450x450.png)가 같은 상수로 사용한다.

## 1. 확정된 제품 결정

1. 레트로 픽셀 게임 콘셉트로 제작한다.
2. 맵 테마는 하루 동안 자동으로 바뀌지 않는다.
3. 시간에 따라 하늘색과 구름·별만 변한다(v1.8: 해·달 천체 제거).
4. 캐릭터는 설정한 목표 걸음수 대비 달성률에 따라 출발지에서 도착지로 이동한다.
5. 설정에서 맵 스킨 6종 중 하나를 고를 수 있다.
6. 설정에서 목표 걸음수를 고를 수 있다. 기본값은 시스템 목표 연동이다.
7. 심박수는 날짜(또는 날짜를 끄면 시간) 아래 중앙에 표시하고, 하트 아이콘의 색으로 구간을 표현한다.
8. v1에는 컴플리케이션 슬롯, 알림 내용 표시, 진동, 별도 컴패니언 앱을 넣지 않는다(v1.6부터 읽지 않은 알림 개수를 보여 주고, v1.10부터 **9시 방향 고정 편지봉투 + 우상단 빨간 배지**로 표시하며, v1.8부터 WFF v2 기본 **날씨·온도**를 표시한다).
9. 날씨는 WFF v2 `[WEATHER.*]`로 표시한다 — 12시 아크와 시간 사이의 36×36 조건 아이콘과, 우상단 미니 필의 슬림 도트 온도계 16×24(1px 도트, 수은 기둥 높이도 구간별) + 온도(데이터가 없으면 모두 숨김, v1.10 B안 · v1.11 슬림 온도계).
10. 글자는 Galmuri11-Bold(SIL OFL 1.1) 정수배 크기만 쓴다 — 시간 48px · 본문 24px · 드문 긴 값 12px, AA 0%(v1.9). 맵은 3px 도트 28색(v1.9.1), 캐릭터·맵 아이콘·편지봉투·날씨 아이콘은 2px 도트(v1.9·v1.10), 슬림 온도계는 1px 도트(16×24, v1.11). 하단 진행률은 걸음수 한 줄에 합치고 6시 Now Bar(y > 402)를 비운다(v1.10). 배터리 %는 0–100% 전 구간 24px이고 12시간제 AM/PM·오전/오후를 보여 준다(v1.11).

### 비목표

- 목표 달성 순간 진동·알림: WFF만으로는 실행 코드가 없어 불가능하므로 v1 범위에서 제외한다.
- 날짜별 연속 달성 기록, 캐릭터 성장, 아이템 수집: 상태 저장이 필요하므로 v1 범위에서 제외한다.
- 시간별·일별 날씨 예보, 별도 날씨 제공자·라이선스 연동: WFF v2가 제공하는 현재 날씨·온도만 표시한다.
- 임의 숫자 목표 입력: WFF 표준 설정 UI는 목록 선택 방식이므로 프리셋으로 제공한다.

## 2. 핵심 경험

사용자가 시계를 볼 때마다 다음 세 가지를 즉시 파악할 수 있어야 한다.

1. 현재 시간
2. 오늘 목표까지 얼마나 왔는지
3. 캐릭터가 도착지에 얼마나 가까워졌는지

캐릭터 위치가 주 정보이고, 진행바와 숫자는 보조 정보이다. 맵이 달라도 길의 좌표, 캐릭터 위치 계산, HUD 위치는 동일하게 유지한다.

## 3. 화면 레이아웃

좌표계는 450 × 450이며 원점은 좌상단이다. 모든 맵과 캐릭터 좌표는 이 좌표계를 기준으로 제작한다. 다른 해상도에서는 WFF 스케일링에 맡기되, 원형 안전 영역을 벗어나는 텍스트를 만들지 않는다.

| 요소 | x | y | 너비 | 높이 | 비고 |
| --- | --- | --- | --- | --- | --- |
| 시간 | 107 | 76 | 240 | 72 | v1.9 상단 단독 중앙 정렬, 48px(4×12, Galmuri11-Bold), 24시간제 기본, 4방향 그림자 ±2px |
| 날짜 | 106 | 139 | 240 | 34 | v1.9 설정에서 켠 경우만 시간 아래 표시, 24px, `date_format` 리소스로 기기 언어 자동 표기(EN `Dec 23, Wed` / KO `12월 23일 (수)`), 4방향 그림자 ±2px — v1.11 v2: y 133 → 139(+6px, 시간↔날짜 흰 글자 12px) |
| AM/PM | 303 | 115 | 44 | 24 | v1.11 12시간제일 때만 시간 우측 하단(기준선 y 132 정렬), 12px START, 4방향 그림자 ±1px, 잉크 y 121..132 + 그림자 302..327 × 120..133 — Condition `![IS_24_HOUR_MODE] && [AMPM_STATE] == 0` → `ampm_am` · `![IS_24_HOUR_MODE]` → `ampm_pm`, `<Template>%s<Parameter expression="ampm_am"/></Template>`(영문 AM/PM · 한국어 오전/오후) — v1.11 v2: (311, 100) → (303, 115) |
| 맵 전경 | 0 | 0 | 450 | 450 | 하늘 부분 투명 |
| 캐릭터 | 동적 | 동적 | 52 | 64 | 발 기준점 좌표 사용 |
| 걸음수 HUD | 86 | 333 | 280 | 40 | v1.10 하단 RPG 상태 바 단독 중앙 정렬, `5,000/10,000 (50%)` 한 줄(진행률 통합), 신발 아이콘 없음, 24px(2×12) · 280px 상자를 넘을 때만 12px 폴백, (+2,+2) 그림자 1장 |
| 하트 아이콘 | 195 | 182 | 24 | 24 | v1.9 날짜 아래 중앙, 5구간 색, `show_heart_rate`로 표시 (2·3자리 공용) — v1.11 v2: y 174 → 182 |
| 심박수 HUD | 221 | 179 | 44 | 30 | v1.9 하트 오른쪽, CENTER 정렬(중심 x 243 · 기준선 y 204), `72` 또는 `--`, 24px(200–255는 12px 폴백), 4방향 ±2px 그림자 4장 — v1.11 v2: y 171 → 179 |
| HUD 배지 필 | 77 | 332 | 296 | 44 | 반투명 다크 필(`#990F172A` 60%) + 테두리(`#66CBD5E1` 1px), 반지름 22, AOD 숨김 |
| 심박수 배지 필 | 187 | 178 | 80 | 30 | v1.9 — 반투명 다크 필(`#990F172A`) + 테두리(`#66CBD5E1` 1px), 반지름 15, AOD 숨김, 2·3자리 공용(시안 B 78×30에서 +2px). `show_date` OFF면 y가 42px 위(136)로 올라간다 — v1.11 v2: y 170 → 178(+8px) |
| 진행바 배경 | 159 | 385 | 132 | 20 | v1.11 폭 축소(148 → 132px, A안) — HUD 필 아래 9px, 둥근 모서리(반지름 10), 검은 테두리 2px, 세로 중심 395, 아이콘 잉크와 좌우 9px/7px(v1.12 새싹·꽃), 베젤 여유 33.28px |
| 진행바 채움 | 161 | 387 | 동적 | 16 | 최대 너비 128(`128 * P / 100`, v1.11), 둥근 모서리(반지름 8) |
| 출발 새싹 아이콘 | 118 | 379 | 32 | 32 | v1.12 갱신 — 진행바 좌측 출발, `icon_steps.png` 새싹(16×16 논리 × 2px + `#12161D` 외곽 2px · 불투명 9색 · AA 0%), 잉크 x 118..149 · y 379..410, HUD 필 아래 3px, 진행바와 9px, 베젤 여유(잉크) 12.09px(박스 10.42px) |
| 도착 꽃 아이콘 | 298 | 379 | 32 | 32 | v1.12 갱신 — 진행바 우측 도착, `icon_finish_flag.png` 꽃(16×16 논리 × 2px + `#12161D` 외곽 2px · 불투명 15색 · AA 0%), 잉크 x 298..329 · y 379..410, HUD 필 아래 3px, 진행바와 7px, 베젤 여유(잉크) 13.06px(박스 11.41px) |
| AOD 진행률 (전용) | 191 | 410 | 70 | 24 | v1.10 AOD 전용 24px `50%` (`progress_ambient`) — 인터랙티브 `alpha="0"` · `Variant AMBIENT alpha="255"` · `100%`까지 24px(advance 66px ≤ 70px) · AOD에는 Now Bar가 없다 |
| 배터리 `<Arc>` 게이지 | 중심 225,225 | — | 트랙 407 | 트랙 407 | `<Arc>` 중심선 R 203.5·두께 9px(`cap="ROUND"`), ±33°, 테두리 R 204·두께 14px `#960b1020`, 트랙 `#58cbd5e1`, 채움 3단계(≤20 `#F87171` / 21–50 `#FACC15` / 51–100 `#4ADE80`), AOD 숨김 |
| 배터리 % 숫자 | 77 | 72 | 74 | 32 | v1.11 — CENTER(중심 (114, 88) · 기준선 98), 0–100% 전 구간 24px(12px 폴백 삭제), 21–100% 흰색 `#FFFFFF` · ≤20% `#FF9E9E`, 4방향 ±1px 그림자 `#cc0b1020`, 뒤에 미니 다크 필 `(76, 71, 74 × 32)`(반지름 11, `#990F172A` / `#66CBD5E1`, AOD 숨김) — `100%` 잉크 80..145(필 안 좌우 4px), 베젤 여유 10.72px |
| 날씨 미니 필 | 306 | 71 | 68 | 28 | v1.10 1안 — 반투명 다크 필(`#990F172A`) + 테두리(`#66CBD5E1` 1px), 반지름 11, AOD 숨김, `[WEATHER.IS_AVAILABLE]`일 때만 |
| 분리 날씨 아이콘 | 207 | 41 | 36 | 36 | v1.10 추가(B안) — 12시 아크와 시간 사이, 16 × 16 논리 픽셀 × 2px + 1 논리 셀(2px) `#12161D` 외곽선 = 36 × 36, `[WEATHER.CONDITION]` 0–15 + `[WEATHER.IS_DAY]`, AOD 숨김 |
| 온도계 아이콘 | 309 | 73 | 16 | 24 | v1.11 슬림 도트 온도계(1px 도트 · `#12161D` 외곽선 · 슬림 유리관 8px + 둥근 구부 14×10 + 얇은 중앙 수은 기둥 2px + 우측 눈금 + 반사 음영 4색, 수은주 1색), `round([WEATHER.TEMPERATURE])` 4구간 분기 + 구간별 수은 기둥 높이(cold 8 → mild 6 → warm 3 → hot 1), AOD 숨김 |
| 날씨 온도 | 327 | 72 | 46 | 28 | v1.11 — CENTER(중심 x 350 · 기준선 y 96), `%d°`, 24px(4글자 `-10°` 이하·`100°` 이상은 12px 폴백), 4방향 ±1px 그림자 `#cc0b1020`, AOD 숨김 — `24°`·`99°` 잉크 327..370(온도계와 3px, 필 오른쪽 3px) |
| 알림 편지봉투 | 22 | 210 | 44 | 30 | v1.10 확정 1안 — 9시 방향 고정 좌표(Transform 없음), `icon_notification_envelope.png` (2px 도트 22×15 · 6색 · AA 0%), `[UNREAD_NOTIFICATION_COUNT] > 0`일 때만, AOD 숨김 |
| 알림 배지 | 66−폭 | 188 | 폭 | 28 | v1.10 갱신 — 편지봉투 우상단 빨간 배지 24px(반지름 6), 오른쪽 끝 x 66 고정, 폭 `1`·한 자리 22 / `11` 24 / `x1` 30 / `1x`·`10` 32 / 그 외 두 자리 38 / `99+` 32 (WFF 식), 외곽 2px `#12161D` · 채움 `#E5484D` · 상단 1px `#F87171`(y 190) · 하단 1px `#991B1B`(y 213) · 흰 숫자 Galmuri11-Bold 24px CENTER(`99+`만 12px 폴백), 하단이 봉투 상단 테두리에 걸쳐 V접힘 4px만 덮고 실링 0px, AOD 숨김 |

> 위 표(v1.11)의 모든 박스는 원형 베젤(중심 225,225 · 반지름 225) 안쪽 **최소 10px 여유(r ≤ 215)** 를 만족한다. 가장 타이트한 박스는 `shoe_icon` `(118, 379, 32 × 32)`(최악 모서리 (118, 411) · r=214.6 · **여유 10.42px**)이고, `weather_pill` `(306, 71, 68 × 28)` 10.72px · `battery_pct_pill` `(76, 71, 74 × 32)` 10.72px · `goal_zone` 10.76px · `finish_flag` `(298, 379, 32 × 32)` 11.41px · `weather_temp` `(327, 72, 46 × 28)` 12.13px · `confetti` 12.24px · `start_zone` 12.75px · `aod_pct` 12.92px · `hud_badge_row` 13.56px다. `weather_icon` `(207, 41, 36 × 36)` 40.12px · `weather_thermo` `(309, 73, 16 × 24)` 43.05px, `hr_badge` `(187, 178, 80 × 30)` 여유 161.97px(날짜 OFF `(187, 136, 80 × 30)` 126.59px), 시간 박스 `(107, 76, 240 × 72)` 32.43px, 날짜 `(106, 139, 240 × 34)` 76.55px, AM/PM `(303, 115, 44 × 24)` 60.73px, `steps` 20.59px, `progress_bg` `(159, 385, 132 × 20)` 33.28px, 알림 편지봉투 `(22, 210, 44 × 30)` 21.45px, 배지 최대 박스 `(28, 188, 38 × 28)` 24.56px다. 배터리 게이지는 테두리 바깥 반지름 211(여유 14px)이다. 수학 검증은 `tools/generate_watchface.py`가, 시각 확인은 `design/guides/guide_450x450.png`가 담당한다.

### HUD 표시 규칙

- 걸음수: 하단 RPG 상태 바 단독 중앙 정렬. v1.10부터 **`[STEP_COUNT]/[STEP_GOAL] ([PROGRESS]%)` 한 줄**이고 예는 `5,000/10,000 (50%)`이며 천 단위 구분자를 사용한다. 숫자 옆에 신발 아이콘을 두지 않는다(신발 아이콘은 진행바 좌측에만). `hud_badge_row` 필(77–373, 332–376) 안의 `(86, 333, 280 × 40)` 상자에 24px(CENTER)로 그리고, 24px advance가 상자 280px을 넘을 때만 12px 폴백 — `tools/generate_watchface.py`의 `expr_steps_overflow()`가 고정부 68px(`/` 14 + ` (` 20 + `%)` 34) + 숫자 폭 3개(걸음수·목표·진행률, `1` 10px / 다른 숫자 16px / 쉼표 10px)를 계산해 280px 초과일 때만 12px를 고른다. 실측 — 24px: `1,117/6,000 (19%)` 224px · `3,899/20,000 (19%)` 258px · `5,000/10,000 (50%)` 258px · `9,999/10,000 (100%)` 268px · `10,000/10,000 (100%)` 278px / 12px 폴백: `20,000/20,000 (100%)` 290px · `25,000/20,000 (125%)` 290px · `99,999/20,000 (100%)` 290px · `123,456/20,000 (100%)` 300px · `1,234,567/20,000 (100%)` 326px(폴백 145–163px). `5,000/10,000 (50%)` 잉크(그림자 포함)는 필 안 좌우 20·18px · 위아래 9·7px, 24px 최장(advance 278px)은 좌우 10·8px · 위아래 9·7px 여유이고 AA 0px다.
- 심박수: 날짜 아래 중앙. 하트 아이콘 `(195, 182, 24 × 24)` + 숫자 박스 `(221, 179, 44 × 30)`(중심 x 243, 기준선 204) + 미니 다크 필 `(187, 178, 80 × 30, r 15)` 하나로 2자리·3자리를 모두 그린다 — `88` 잉크(그림자 포함) 225..259(하트와 6px, 필 오른쪽 6px), `100`–`199` 220..263(하트와 1px, 필 오른쪽 2px). 값이 0이거나 측정 불가이면 `--`(회색 하트). 200–255는 24px 3자리 advance 48px가 상자 44px를 넘어 `[HEART_RATE] >= 200`에서 12px(잉크 229..256)로 줄인다. `show_date`가 OFF면 심박수 행 전체가 42px 위로 올라가 시간 아래(필 y 136–165)에 놓인다(시간 잉크와 2px 여유). 하트 아이콘 불투명 픽셀 중심과 숫자 잉크 중심(y 193)을 맞췄다. 캐릭터 0–100%와 겹침 0px(최단 9px, 80% 걷기).
- 시간: 상단 단독 중앙 정렬 `(107, 76, 240 × 72)`, 48px(4×12px). 기기의 12/24시간 설정(`[IS_24_HOUR_MODE]`)을 따르고, 12시간제일 때만 작은 AM/PM 12px를 시간 우측 하단 `(303, 115, 44 × 24)` START 정렬(흰 글자 잉크 y 121..132 — 시간 흰 글자 하단 132와 같은 기준선)로 표시한다 — `Condition [AMPM_STATE] == 0`(0 = 오전)이면 `ampm_am`, 아니면 `ampm_pm`(영문 AM/PM · 한국어 오전/오후)을 `<Template>%s<Parameter expression="…"/></Template>`로 읽는다(v1.11 v2 — 기존 `ampm_am` + `[AMPM_STATE]` 인자 형식은 실기기에서 `"Error"`). `04:12` 기준 시간 흰 글자와 12px(그림자 9px), 12시간제 전 시각 겹침 0px(최소 그림자 3px). v1.10의 `[AMPM_STRING_SHORT]`는 실기기에서 뜨지 않아 삭제했다. 24시간 1,440분 전부 흰 글자 x 153..297 · 그림자 포함 151..299로 확대 필(배터리 76..149 · 날씨 306..373)과 겹치지 않는다.
- 날짜 기본값은 숨김이다. 켜면 시간 아래 `(106, 139, 240 × 34)`에 24px로 기기 언어에 맞춰 `Dec 23, Wed`(영어, advance 168px, 흰 글자 142..308 × 144..170 · 잉크+그림자 140..310 × 142..172) 또는 `12월 23일 (수)`(한국어, 170px, 흰 글자 141..309 × 144..166 · 그림자 139..311 × 142..168)를 표시한다 — 시간 흰 글자 하단 132와 12px(그림자 8px), 심박수 행은 그 아래 필 y 178로 내려간다(한국어 흰 글자 12px · 영문 8px, 그림자 6px 여유). 표시 형식은 `res/values/strings.xml`(영어 기본 `%1$s %2$d, %3$s`)과 `res/values-ko/strings.xml`(한국어 `%1$s %2$d일 (%3$s)`)의 `date_format` 리소스가 정하고, 인자는 `[MONTH_S]`·`[DAY]`·`[DAY_OF_WEEK_S]`를 쓴다.
- HUD 텍스트는 흰 글씨(`#ffffffff`) 뒤에 그림자 `PartText`를 깔아 밝은 하늘·어두운 필 어디서나 읽히게 한다. `<Font>`의 `<Outline>`·`<Shadow>` 자식은 쓰지 않는다(Wear OS 5에서 글자를 가로로 두 번 그리는 버그). 시간·날짜·AM/PM·심박수(±2px)는 `#cc0b1020` 그림자를 4방향에 4장(AM/PM·배터리 %는 ±1px), 걸음수는 `(+2,+2)` 1장이며 모두 AOD에서 숨긴다.
- 진행바: 좌측 출발 새싹 아이콘 `(118, 379, 32 × 32)` + 녹색 채움(최대 128×16) + 우측 도착 꽃 아이콘 `(298, 379, 32 × 32)`(둘 다 잉크 y 379..410, 진행바 `(159, 385, 132×20)` y 385..404, 세로 중심 395). 아이콘과 진행바는 3px 내려 HUD 필(y 332..375)과의 간격을 3px(잉크 첫 행 y 379)·진행바 9px로 띄웠고, v1.11에서 진행바를 148 → 132px로 줄였다. v1.12 새싹·꽃은 잉크가 32px 박스를 가로로 가득 채워 진행바와의 잉크 간격이 **왼쪽 9px · 오른쪽 7px**다(겹침 0px, v1.11 등산화·깃발은 11px/11px). v1.10에서 그 아래 진행률 필(`hud_badge_pct`)과 텍스트(`progress_text`)를 삭제해 **6시 Now Bar(y > 402)에서 시작하는 인터랙티브 요소가 없다**. 진행률 숫자는 어두운 회색 24px `50%`가 같은 자리 `(191, 410, 70 × 24)`의 **AOD 전용** `progress_ambient`(`alpha="0"` 인터랙티브 · `Variant AMBIENT alpha="255"`)로만 남는다(필 없음, `100%` advance 66px ≤ 70px — 24px 유지).
- 배터리: 상단 외곽 `<Arc>` 게이지(중심 225,225 · ±33°)가 `[BATTERY_PERCENT]`만큼 `#F87171`(≤20%) / `#FACC15`(21–50%) / `#4ADE80`(51–100%)로 차고, 아크 왼쪽 끝 아래 미니 다크 필 `(76, 71, 74 × 32, r 11)` 위 텍스트 박스 `(77, 72, 74 × 32)`에 `24px` `%` 숫자가 놓인다(21–100% 흰색, ≤20%만 밝은 빨강 `#FF9E9E`). v1.11에서 필을 62 → 74px로 넓혀 **0–100% 전 구간 24px**이다 — `69%` 잉크 85..140 · `100%` 잉크 80..145 · y 75..98(필 안 좌우 4px · 위아래 4px 여유), 12px 폴백 없음. `23:59`·`00:00` 시간 그림자(x 151..299)와 1px 여유(겹침 0px). AOD에서는 숨긴다.
- 날씨: `[WEATHER.IS_AVAILABLE]`이 참일 때만 아래 둘을 보여 준다(v1.10 추가 B안 — 날씨·온도계 분리). 데이터가 없으면 날씨 아이콘·필·온도계·온도가 모두 숨는다. `[WEATHER.IS_ERROR]` 참이어도 `IS_AVAILABLE`이 참인 stale 데이터는 그대로 보여 준다. AOD에서는 숨긴다.
  - **분리 날씨 아이콘** `(207, 41, 36 × 36)` — 12시 아크와 시간 사이, 중심 `(225, 59)`. 16×16 논리 픽셀 × 2px 도트 + 2px `#12161D` 외곽선. 아크 테두리 하단(y 28)과 12px · 시간 잉크(그림자 포함 상단 y 86)와 10px 여유, 필·온도계·온도 상자와 겹침 0px.
  - **우상단 미니 다크 필** `(306, 71, 68 × 28, r 11)` 안 왼쪽에 v1.11 슬림 도트 온도계 `(309, 73, 16 × 24)`(1px 도트 · 필 왼쪽 4px · 위아래 2px), 오른쪽에 온도 `(327, 72, 46 × 28)`(중심 x 350) 24px — `24°`·`99°` 잉크 327..370 · `12°`·`19°` 330..367 · `-9°` 329..368 · `0°`·`9°` 335..362, 네 글자가 되는 온도(`round([WEATHER.TEMPERATURE]) <= -10 || >= 100` — `-10°`·`-11°`·`-12°`·`-99°`·`-100°`·`100°`·`999°`)는 12px(잉크 333..366)로 줄인다. 온도계 잉크(310..323)와 두 자리 24°·99° 잉크 사이 3px, 최장 잉크와 필 오른쪽 끝 사이 3px, 겹침 0px. 온도계 수은주 색은 `round([WEATHER.TEMPERATURE])` 4구간 — ≤ 0° `icon_thermometer_cold` `#38BDF8` · 1–19° `icon_thermometer_mild` `#4ADE80` · 20–29° `icon_thermometer_warm` `#FACC15` · ≥ 30° `icon_thermometer_hot` `#F87171` — 이고 수은 기둥 높이도 구간별로 높아진다.
- 알림: `[UNREAD_NOTIFICATION_COUNT] > 0`일 때만 9시 방향 고정 자리 `(22, 210, 44 × 30)`에 2px 도트 편지봉투(22×15 · 6색 · AA 0%)가 뜨고, 그 우상단 위로 올린 빨간 배지 24px(높이 28 · y 188..215 · 반지름 6 · 오른쪽 끝 x 66 고정 · 왼쪽 x = 66 − 폭)가 붙는다. 배지 폭은 WFF 식 `expr_notify_badge_width()`로 한 자리 22 · `11` 24 · `x1` 30 · `1x`/`10` 32 · 그 외 두 자리 38 · `99+` 32다(`12` 32×28 · `99` 38×28). 배지는 외곽 2px `#12161D` · 채움 `#E5484D` · 상단 1px `#F87171`(y 190) · 하단 1px `#991B1B`(y 213)이고, 숫자는 흰색 Galmuri11-Bold 24px(CENTER, 박스 `(66−폭+1, 189, 폭×28)`, 잉크 y 191..212, AA 0px, 채움 밖 0px)이다. 100개 이상(`[UNREAD_NOTIFICATION_COUNT] > 99`)은 정적 문자열 `99+` 12px(폭 32 · 잉크 y 196..206)다. 배지 하단(y 215)은 봉투 상단 테두리(y 210..211)에 걸쳐 V접힘을 4px만 덮고 빨간 실링(y 228..233)은 덮지 않는다(실링 겹침 0px). 편지봉투와 배지는 Wear OS 시스템 주황 점(x 0..18, y 218..234)을 피해 3px 여유를 두고, 시간·날짜·심박·걸음수·진행바·배터리·날씨·구름·캐릭터와 겹침 0px다. 0개면 완전히 숨고 AOD에서도 숨긴다(v1.10에서 캐릭터 머리 위 50×39 말풍선은 삭제).
- HUD 텍스트에는 글자 외곽선(`#ff0b1020`)과 반투명 검은 그림자가 들어간다(위 규칙). WFF `<Font>`의 `<Shadow>`·`<Outline>` 자식은 쓰지 않고 별도 `PartText` 그림자 레이어로 그린다.

### 날씨 아이콘 매핑 (v1.8 · v1.10 아이콘 36×36)

WFF v2 `[WEATHER.CONDITION]` enum 0–15를 빠짐없이 매핑한다. 맑음·구름 조금은 `[WEATHER.IS_DAY]`로 낮/밤 아이콘을 고르고, 나머지는 조건 하나당 아이콘 하나다. v1.10부터 모든 아이콘은 36×36(16×16 논리 픽셀 × 2px + 2px `#12161D` 외곽선 · α 0/255 · AA 0px)이다.

| `[WEATHER.CONDITION]` | 이름 | 아이콘 리소스 |
| --- | --- | --- |
| `1` CLEAR · `8` SUNNY | 맑음 | 낮 `weather_sunny` / 밤 `weather_clear_night` |
| `14` PARTLY_CLOUDY | 구름 조금 | 낮 `weather_partly_day` / 밤 `weather_partly_night` |
| `2` CLOUDY | 구름 | `weather_cloudy` |
| `3` FOG · `13` MIST | 안개 | `weather_fog` |
| `4` HEAVY_RAIN · `6` RAIN · `12` LIGHT_RAIN | 비 | `weather_rain` |
| `5` HEAVY_SNOW · `7` SNOW · `10` SLEET · `11` LIGHT_SNOW | 눈 | `weather_snow` |
| `9` THUNDERSTORM | 번개 | `weather_thunderstorm` |
| `15` WINDY | 바람 | `weather_windy` |
| `0` UNKNOWN_VALUE (및 범위 밖 Default) | 알 수 없음 | `weather_cloudy` |

## 4. 맵 스킨 6종

모든 맵은 같은 길 형태와 같은 도착점 좌표를 공유한다. 출발지는 좌하단, 도착지는 우상단이다. 맵마다 지형, 색, 도착 건물만 다르다.

| ID | 설정값 | 이름 | 출발지 | 중간 지점 | 도착지 | 대표 색 |
| --- | --- | --- | --- | --- | --- | --- |
| forest | `0` | 숲 마을 | 마을 표지판 | 나무다리와 개울 | 숲속 오두막 | 초록, 갈색, 하늘색 |
| beach | `1` | 해변 등대 | 모래사장 | 나무 부두 | 등대 | 청록, 모래색, 빨강 |
| snow | `2` | 설산 오두막 | 눈길 입구 | 얼어붙은 연못 | 통나무집 | 흰색, 파랑, 주황 불빛 |
| desert | `3` | 사막 오아시스 | 선인장 길 | 오아시스 | 천막 캠프 | 황금색, 청록, 갈색 |
| space | `4` | 우주 기지 | 로켓 착륙장 | 분화구 길 | 돔 기지 | 보라, 청록, 분홍 |
| blossom | `5` | 벚꽃 마을 | 벚꽃길 입구 | 연못과 돌길 | 정자형 집 | 분홍, 초록, 갈색 |

### 맵 제작 규칙

- 맵 전경 이미지는 450 × 450 PNG이며 하늘 영역은 투명하게 비운다. v1.9.1부터 **3px 도트 28색(B안)**: v0.1.4 원본(450×450)에서 150×150 평균 다운샘플 → Median-Cut 28색 → ×3 NEAREST(3×3 블록 동일 색·알파 0/255)로 `tools/pixelate_assets.py`가 만든다. 길·깃발·다리·집 좌표는 3×3 블록 경계에서 다운샘플한다.
- 길은 모든 맵에서 같은 중심선을 따라 그린다. 길의 재질만 흙길, 모래길, 눈길, 돌길 등으로 바꾼다.
- 도착 건물은 대략 x 318–418, y 132–238 영역 안에 둔다(최악 모서리 (418, 132) r=214.2 · 여유 10.76px).
- 출발 표지판 또는 출발 오브젝트는 대략 x 58–128, y 288–356 영역 안에 둔다(v1.1 원형 안전 보정: v1.0의 x 42–118, y 292–372는 베젤 밖으로 나갔다).
- 체크포인트 깃발 위치는 모든 맵에서 동일하다.
- **배경 맵에 정적 깃발을 그리지 않는다.** 건물 지붕·옥상 등에 깃발을 그려 넣으면 워치페이스의 도착 깃발(0–99% 회색 · 100% 빨강)과 헷갈린다. 도착 깃발은 6개 맵 공통의 WFF 오버레이 `flag_off`/`flag_on` 하나만 둔다.
- 특정 게임, 브랜드, 캐릭터를 연상시키는 로고와 상징을 넣지 않는다.
- AI 생성 시안을 그대로 최종 에셋으로 쓰지 않는다. 레이어를 분리해 오리지널 픽셀 아트로 다시 그린다.

> 저장소의 `design/concepts/maps-1-forest-beach-snow.webp`, `design/concepts/maps-2-desert-space-blossom.webp`는 위 규칙을 위한 **컨셉 시안**이며 최종 에셋이 아니다.

## 5. 하늘 변화

하늘은 맵과 분리된 레이어이다. 맵을 바꿔도 하늘 단계는 유지되고, 시간이 바뀌어도 맵은 유지된다.

| 단계 | 시간 | 하늘 밴드 색상 위→아래 | 장식 (v1.8) |
| --- | --- | --- | --- |
| 새벽 | 05:30–07:29 | `#2E3A67`, `#7A6AAE`, `#E58E7A`, `#F7C98B` | 옅은 별(40%), 구름 |
| 낮 | 07:30–16:29 | `#2F80ED`, `#56CCF2`, `#AEE9FF`, `#E8FBFF` | 구름 |
| 노을 | 16:30–19:29 | `#3B4371`, `#8E5EA2`, `#E86A92`, `#FFB56B` | 없음 |
| 밤 | 19:30–05:29 | `#050816`, `#101A3A`, `#1D2B53`, `#2A3A67` | 별(100%) |

### 하늘 구현 규칙

- 하늘은 4개의 가로 밴드로 그려 픽셀 게임 느낌을 유지한다. 부드러운 그라데이션은 쓰지 않는다.
- 각 밴드 높이는 위에서부터 70, 60, 55, 55로 하고, y 240 아래는 맵 전경이 덮는다.
- **v1.8: 해·달 천체를 제거했다.** 날씨 아이콘이 상단 우측에 들어오고 밤하늘 색이 이미 바뀌므로 하늘에는 별과 구름만 둔다(`sun.png`·`moon.png`·`SUN_ORBIT`·`MOON_ORBIT` 삭제).
- 별은 밤에만 선명하게, 새벽에는 40% 투명도로 표시한다. 낮과 노을에는 숨긴다.
- 구름은 낮과 새벽에만 표시한다. 구름 이동 애니메이션은 배터리 절약을 위해 넣지 않는다. 구름 위치는 (70, 104)와 (296, 124), 크기 72 × 28이다.
- 우주 맵은 예외이다. 하늘 밴드 대신 어두운 우주 배경을 유지하고, 시간 단계에 따라 별 밝기와 행성 빛만 바꾼다.
- v1은 고정 시간표로 동작한다. 일출·일몰 연동은 v2 검토 항목이다.

## 6. 캐릭터

### 외형

- 크기: 52 × 64
- 갈색 머리, 청록 재킷, 갈색 배낭, 어두운 바지와 신발
- 이동 중에는 오른쪽 위를 향한 3/4 뒷모습
- 도착 시에는 정면을 보고 한 손을 흔드는 모습
- 외곽선은 짙은 갈색 또는 검은색 2픽셀
- v1.9: 13프레임 모두 **2px 도트**(26×32 평균 다운샘플 → Median-Cut 16색 · 알파 평균 128 기준 0/255 이진화 → ×2 NEAREST, `tools/pixelate_assets.py`). AOD 실루엣 `aod_character.png`은 `character_idle`의 2px 불투명 실루엣을 1색 `#8A93A6`으로 복사한다.

### 애니메이션 상태

| 상태 | 조건 | 프레임 | 속도 | 반복 |
| --- | --- | --- | --- | --- |
| 걷기 | 달성률 100% 미만, 심박수 120 미만 또는 측정 불가 | 4 | 6fps | 반복 |
| 달리기 | 달성률 100% 미만, 심박수 120 이상 | 4 | 10fps | 반복 |
| 축하 | 달성률 100% 이상 | 4 | 6fps | 반복 |
| AOD | 앰비언트 모드 | 1 | 정지 | 없음 |

- WFF는 최근 걸음 증가 이벤트를 직접 알려주지 않으므로, 인터랙티브 모드에서는 제자리 걷기 애니메이션을 기본으로 한다.
- 캐릭터 위치는 걸음수가 바뀔 때 이동한다. 위치 변화에는 0.6초 `EASE_IN_OUT`, 15fps 변환 애니메이션을 적용해 갑자기 튀지 않게 한다.
- 목표 달성 시 도착지 위에 폭죽 또는 별가루 애니메이션을 표시한다. 크기는 112 × 88, 위치는 x 292, y 110이다(v1.1: v1.0의 160 × 120, x 272, y 92는 원형 베젤 밖으로 나갔음 · 최악 모서리 (404, 110) r=212.8 · 여유 12.24px).
- 모든 애니메이션에는 썸네일 이미지를 지정한다.

## 7. 목표 걸음수와 진행률

### 설정 옵션

| 설정값 | 표시 이름 | 실제 목표 |
| --- | --- | --- |
| `0` | 시스템 목표 | `[STEP_GOAL]` |
| `1` | 3,000보 | 3000 |
| `2` | 4,000보 | 4000 |
| `3` | 5,000보 | 5000 |
| `4` | 6,000보 | 6000 |
| `5` | 7,000보 | 7000 |
| `6` | 8,000보 | 8000 |
| `7` | 9,000보 | 9000 |
| `8` | 10,000보 | 10000 |
| `9` | 12,000보 | 12000 |
| `10` | 15,000보 | 15000 |
| `11` | 20,000보 | 20000 |

기본값은 `0` 시스템 목표이다. 사용자가 프리셋을 고르면 시스템 목표와 무관하게 그 값을 사용한다.

### 계산식

아래 이름은 제작용 매크로이다. 최종 `watchface.xml`을 만들 때 생성 스크립트가 각 사용 위치에 실제 식으로 펼쳐 넣는다. 손으로 긴 식을 복사해 수정하지 않는다.

```
GOAL =
  [CONFIGURATION.step_goal] == "0" ? [STEP_GOAL] :
  [CONFIGURATION.step_goal] == "1" ? 3000 :
  [CONFIGURATION.step_goal] == "2" ? 4000 :
  [CONFIGURATION.step_goal] == "3" ? 5000 :
  [CONFIGURATION.step_goal] == "4" ? 6000 :
  [CONFIGURATION.step_goal] == "5" ? 7000 :
  [CONFIGURATION.step_goal] == "6" ? 8000 :
  [CONFIGURATION.step_goal] == "7" ? 9000 :
  [CONFIGURATION.step_goal] == "8" ? 10000 :
  [CONFIGURATION.step_goal] == "9" ? 12000 :
  [CONFIGURATION.step_goal] == "10" ? 15000 :
  20000

P = clamp([STEP_COUNT] * 100.0 / GOAL, 0, 100)
```

- `P`는 0–100 사이의 실수 달성률이다.
- 캐릭터 위치와 진행바는 반올림하지 않은 `P`를 사용해 조금씩 움직이게 한다.
- 화면의 진행률 숫자는 `round(P)`를 사용한다.
- `[STEP_PERCENT]`는 시스템 목표 기준의 정수값이므로 프리셋 목표와 맞지 않는다. 따라서 v1에서는 위 계산식을 사용한다.
- 목표를 초과해도 캐릭터는 도착지에 머문다. 걸음수 숫자는 실제 값을 계속 표시한다.
- 자정이 지나 걸음수가 초기화되면 캐릭터는 출발지로 돌아간다. 별도 저장 상태는 없다.
- 목표 설정을 하루 중간에 바꾸면 현재 걸음수를 새 목표 기준으로 다시 계산해 즉시 위치를 갱신한다.

### 체크포인트

| 달성률 | 표시 |
| --- | --- |
| 25% 이상 | 첫 번째 깃발이 회색에서 색상으로 바뀜 |
| 50% 이상 | 두 번째 깃발이 색상으로 바뀜 (v1.8: 작은 별 제거) |
| 75% 이상 | 세 번째 깃발이 색상으로 바뀜 (v1.8: 도착지 불빛 제거) |
| 100% 이상 | 도착 깃발이 회색에서 빨간색으로 바뀌고, 폭죽과 축하 애니메이션 표시 |
| 0–99% | 도착 깃발은 건물 앞·길 끝에 회색(`flag_off`)으로 항상 서 있다 |

체크포인트 깃발 중심 좌표는 (256, 303), (305, 278), (297, 243)이다. 깃발 이미지는 28 × 36이며, 중심 좌표에서 너비와 높이의 절반을 빼서 배치한다. 깃대 밑은 각각 25%·50%·75% 흙길 지점 `(249,319)`·`(298,294)`·`(290,259)`에 서고, 깃발은 캐릭터 뒤 레이어에 그려 캐릭터가 앞을 지나간다.

- ~~50% 작은 별~~ · ~~도착지 불빛~~: v1.8에서 제거했다(`flag_50_star`·`arrival_light`·`star.png` 삭제).
- 도착 깃발: `(331, 196)` 28 × 36 — 모든 6개 맵 공통의 100% 문/입구 바로 옆 자리. 깃대 밑은 `(338, 230)`로 100% 발끝 `(318, 231)`과 같은 높이다. 0–99%는 회색 `flag_off`, 100% 이상에서 빨간 `flag_on`으로 바뀌며 폭죽이 터진다.
- v1.3: `map_forest.png`·`map_snow.png` 지붕의 정적 깃발을 제거하고, 도착 깃발을 지붕 위 `(368, 104)`에서 위 자리로 옮겼다(`(338, 232)` 아래 풀밭 → `(331, 196)` 문 옆으로 정렬).

## 8. 캐릭터 경로

캐릭터의 발 기준점은 아래 좌표를 10% 단위로 연결한 꺾은선 경로를 따른다(v1.2: `map_forest.png`의 흙길 중심선을 픽셀 단위로 측정). 모든 맵의 길 중심선은 이 좌표를 지나야 한다. 0%는 하단 HUD(y≥352) 바로 위 흙길, 100%는 도착 건물 문 앞이다.

| 달성률 | 발 기준점 x | 발 기준점 y |
| --- | --- | --- |
| 0% | 203 | 350 |
| 10% | 221 | 337 |
| 20% | 240 | 325 |
| 30% | 258 | 313 |
| 40% | 279 | 304 |
| 50% | 298 | 294 |
| 60% | 310 | 277 |
| 70% | 296 | 262 |
| 80% | 284 | 255 |
| 90% | 303 | 246 |
| 100% | 318 | 231 |

구간 안에서는 선형 보간한다.

```
FOOT_X =
  P < 10 ? 203 + 1.8 * P :
  P < 20 ? 221 + 1.9 * (P - 10) :
  P < 30 ? 240 + 1.8 * (P - 20) :
  P < 40 ? 258 + 2.1 * (P - 30) :
  P < 50 ? 279 + 1.9 * (P - 40) :
  P < 60 ? 298 + 1.2 * (P - 50) :
  P < 70 ? 310 - 1.4 * (P - 60) :
  P < 80 ? 296 - 1.2 * (P - 70) :
  P < 90 ? 284 + 1.9 * (P - 80) :
  303 + 1.5 * (P - 90)

FOOT_Y =
  P < 10 ? 350 - 1.3 * P :
  P < 20 ? 337 - 1.2 * (P - 10) :
  P < 30 ? 325 - 1.2 * (P - 20) :
  P < 40 ? 313 - 0.9 * (P - 30) :
  P < 50 ? 304 - 1.0 * (P - 40) :
  P < 60 ? 294 - 1.7 * (P - 50) :
  P < 70 ? 277 - 1.5 * (P - 60) :
  P < 80 ? 262 - 0.7 * (P - 70) :
  P < 90 ? 255 - 0.9 * (P - 80) :
  246 - 1.5 * (P - 90)

CHARACTER_X = FOOT_X - 26
CHARACTER_Y = FOOT_Y - 64
```

v1.10부터 알림 편지봉투 + 배지는 캐릭터를 따라다니지 않는 **9시 방향 고정 좌표** `(22, 210, 44×30)` · 배지 y 188 · 오른쪽 끝 x 66이다(v1.6–v1.9.1의 `BUBBLE_X`·`BUBBLE_Y`·`Group name="notification_bubble"` Transform은 삭제).

진행바 채움 너비는 다음과 같다(v1.11: 진행바 내부 최대 너비 128 = 132 − 2 × 2 테두리).

```
PROGRESS_WIDTH = 128 * P / 100
```

## 9. 심박수 표시

| 심박수 | 하트 색 | 캐릭터 상태 |
| --- | --- | --- |
| 0 또는 측정 불가 | 회색, 숫자 `--` | 걷기 |
| 1–59 | 파랑 | 걷기 |
| 60–99 | 초록 | 걷기 |
| 100–119 | 노랑 | 걷기 |
| 120 이상 | 빨강 | 달리기 |

- 심박수 숫자는 `round([HEART_RATE])`로 표시한다.
- 위치는 날짜 아래 중앙(v1.9): 하트 아이콘 `(195, 182, 24 × 24)` + 24px 숫자 박스 `(221, 179, 44 × 30)`(중심 x 243, 기준선 204) + 미니 다크 필 `(187, 178, 80 × 30, r 15)` 하나로 2자리·3자리를 모두 그린다(`88` 잉크+그림자 225..259 · `100`–`199` 220..263, 모두 필 안). 200–255는 `[HEART_RATE] >= 200`에서 12px(잉크 229..256) 폴백. 날짜 OFF이면 `Group name="heart_rate_row"`의 `Transform target="y"`가 −42만큼 올려 시간 바로 아래(y 136–165)에 붙는다(v1.11 v2). 하트 색만 구간에 따라 바뀌고 숫자는 흰색이다(측정 불가 `--`는 회색 `#ffc7ced8`).
- 경계값 근처에서 색이 자주 바뀌는 것은 허용한다. v1에서는 히스테리시스를 구현하지 않는다.
- 심박수 표시는 건강 진단이 아니며, 구간 이름이나 경고 문구를 넣지 않는다.
- 설정에서 심박수 HUD를 끌 수 있다. 기본값은 켜짐이다.

## 10. 사용자 설정

설정 순서는 맵, 목표 걸음수, 심박수 표시, 날짜 표시 순으로 한다.

```xml
<UserConfigurations>
    <ListConfiguration id="map" displayName="map_label"
        screenReaderText="map_label" defaultValue="0">
        <ListOption id="0" displayName="map_forest_label"
            screenReaderText="map_forest_label" icon="icon_map_forest" />
        <ListOption id="1" displayName="map_beach_label"
            screenReaderText="map_beach_label" icon="icon_map_beach" />
        <ListOption id="2" displayName="map_snow_label"
            screenReaderText="map_snow_label" icon="icon_map_snow" />
        <ListOption id="3" displayName="map_desert_label"
            screenReaderText="map_desert_label" icon="icon_map_desert" />
        <ListOption id="4" displayName="map_space_label"
            screenReaderText="map_space_label" icon="icon_map_space" />
        <ListOption id="5" displayName="map_blossom_label"
            screenReaderText="map_blossom_label" icon="icon_map_blossom" />
    </ListConfiguration>

<ListConfiguration id="step_goal" displayName="step_goal_label"
    screenReaderText="step_goal_label" defaultValue="0">
    <ListOption id="0" displayName="goal_system_label"
        screenReaderText="goal_system_label" />
    <ListOption id="1" displayName="goal_3000_label"
        screenReaderText="goal_3000_label" />
    <ListOption id="2" displayName="goal_4000_label"
        screenReaderText="goal_4000_label" />
    <ListOption id="3" displayName="goal_5000_label"
        screenReaderText="goal_5000_label" />
    <ListOption id="4" displayName="goal_6000_label"
        screenReaderText="goal_6000_label" />
    <ListOption id="5" displayName="goal_7000_label"
        screenReaderText="goal_7000_label" />
    <ListOption id="6" displayName="goal_8000_label"
        screenReaderText="goal_8000_label" />
    <ListOption id="7" displayName="goal_9000_label"
        screenReaderText="goal_9000_label" />
    <ListOption id="8" displayName="goal_10000_label"
        screenReaderText="goal_10000_label" />
    <ListOption id="9" displayName="goal_12000_label"
        screenReaderText="goal_12000_label" />
    <ListOption id="10" displayName="goal_15000_label"
        screenReaderText="goal_15000_label" />
    <ListOption id="11" displayName="goal_20000_label"
        screenReaderText="goal_20000_label" />
</ListConfiguration>

<BooleanConfiguration id="show_heart_rate"
    displayName="show_heart_rate_label"
    screenReaderText="show_heart_rate_label" defaultValue="TRUE" />
<BooleanConfiguration id="show_date"
    displayName="show_date_label"
    screenReaderText="show_date_label" defaultValue="FALSE" />
</UserConfigurations>
```

v1.8: `show_heart_rate`·`show_date` Condition은 `[CONFIGURATION.show_date] == "TRUE"`, `[CONFIGURATION.show_heart_rate] == "TRUE"` 비교식을 쓴다. WFF에서 BooleanConfiguration 값은 문자열로 평가되고 `"FALSE"`도 비어 있지 않아 참이므로, 비교 없이 변수만 쓰면 끄기에서도 표시가 사라지지 않고 `heart_rate_row` Transform(y −34)만 적용됐다(0.1.3 실기기 피드백).

## 11. 레이어 구조

`Scene` 안의 그리기 순서는 아래에서 위 순서로 고정한다(v1.1 생성 파일 `app/src/main/res/raw/watchface.xml` 기준).

1. 검은 배경 (`Scene backgroundColor`)
2. 하늘 밴드 4단계 (시간 조건 · 우주 맵은 맵 이미지의 우주 배경이 덮는다)
3. 별, 구름 (시간 조건, v1.8: 해·달 천체 제거)
4. 선택된 맵 전경 (`ListConfiguration id="map"`)
5. 체크포인트 깃발 3개 (25% / 50% / 75% 조건, 미달성은 `flag_off`, v1.8: 50% 별 없음)
6. 도착 깃발(0–99% `flag_off` · 100% 이상 `flag_on`과 폭죽, v1.8: 75% 불빛 없음)
7. AOD 점선 길 (`aod_path`, 앰비언트 전용 — 캐릭터 실루엣 아래에 그리려고 캐릭터 그룹 바로 앞에 둔다)
8. 캐릭터 그림자 + 캐릭터 애니메이션(걷기/달리기/축하) + AOD 정지 실루엣 — 한 `Group name="character"` 안에서 같은 `Transform x/y`를 쓴다
9. 9시 방향 알림 편지봉투 44×30 + 우상단 24px 빨간 배지 (v1.10 확정 1안) — `Condition [UNREAD_NOTIFICATION_COUNT] > 0` 안에 편지봉투 `PartImage` `(22, 210, 44×30, Transform 없음)`, 배지 `PartDraw`(RoundRectangle 반지름 5 + 2px Stroke, 외곽 `#12161D`·`#E5484D`, 상단 `#F87171`(y 190)·하단 `#991B1B`(y 213) 1px Rectangle — `Transform target="x"`·`target="width"`로 폭 22/24/30/32/38/32, y 188), 흰 숫자 24px `PartText`(박스 `(66−폭+1, 189, 폭×28)`, `99+`만 12px 정적 문자열). **캐릭터 다음 · HUD 아래** 레이어, AOD 숨김
10. HUD 배지 필 (`hud_badge_row` 하나만 — v1.10에서 `hud_badge_pct` 삭제, `PartDraw > RoundRectangle` 반투명 다크 필, AOD 숨김)
11. 상단 시간·AM/PM·날짜 (`PartText` 48px/12px/24px, 12/24시간 Condition 분기, `ScreenReader`, 날짜 `Template`은 `date_format` 문자열 리소스로 언어 자동 선택 · v1.11 AM/PM은 `Condition [AMPM_STATE] == 0` 분기 + `<Template>%s<Parameter expression="ampm_am"/></Template>` / `ampm_pm` — v1.11 v2)
12. 하단 RPG 상태 바 — 걸음수+진행률 한 줄 24px(v1.10 `(86, 333, 280 × 40)` `5,000/10,000 (50%)`, 24px advance > 280px이면 12px 폴백)과 날짜 아래 중앙 심박수 행(`Group name="heart_rate_row"` + `Transform target="y"`, 하트 아이콘 `(195, 182)` + 24px 숫자(200–255는 12px) + 미니 다크 필 `(187, 178, 80 × 30)` — v1.11 v2) 
13. 진행바(좌측 출발 새싹 `icon_steps (118, 379, 32×32)` · 채움 · 우측 도착 꽃 `icon_finish_flag (298, 379, 32×32)`, 진행바 `(159, 385, 132×20)` · 채움 최대 128×16) — v1.10: 인터랙티브 진행률 필·텍스트 없음(6시 Now Bar 비움)
14. AOD 전용 텍스트 — 시간(`time_*_ambient`)과 진행률 `progress_ambient`(`(191, 410, 70 × 24)` 24px, 인터랙티브 `alpha="0"`, `Variant mode="AMBIENT" alpha="255"` 트윈)
15. 상단 `<Arc>` 배터리 게이지 (v1.6) — `battery_arc_base`(테두리·트랙) + `battery_pct_pill`(v1.11 `(76, 71, 74 × 32)` r11 % 미니 필) + 3단계 Condition(채움 `<Arc>`·24px % 숫자 — 0–100% 전 구간 24px, 12px 폴백 없음), AOD 숨김
16. 날씨·온도 (v1.10 추가 B안 · v1.11 슬림 온도계) — `Condition [WEATHER.IS_AVAILABLE]` 안에 `weather_pill`(306, 71, 68×28, r11) + `[WEATHER.CONDITION]` 0–15 분리 날씨 아이콘 Condition(낮/밤 `[WEATHER.IS_DAY]`, `(207, 41, 36×36)`) + 온도계 Condition(`round([WEATHER.TEMPERATURE])` 4구간, `(309, 73, 16×24)` 1px 도트 슬림 도트 온도계) + 온도 Condition(24px / `round()` 기준 `-10` 이하·`100` 이상은 12px, `(327, 72, 46×28)`, 4방향 ±1px 그림자 4장, `ScreenReader sr_weather`), AOD 숨김

맵 선택은 `ListConfiguration` 구조로 구현한다. 하늘 단계, 체크포인트, 캐릭터 상태, 심박수 색, 12/24시간 분기, 12시간제 AM/PM(`[AMPM_STATE] == 0` — v1.11), 배터리 3단계 색, 알림 유무·배지 폭·`99+`(`[UNREAD_NOTIFICATION_COUNT] > 0` · `floor`/`%` 자리 추출·`> 99`), 날씨 유무·조건(`[WEATHER.CONDITION]` 0–15)·낮/밤(`[WEATHER.IS_DAY]`)·온도계 색 구간(`round([WEATHER.TEMPERATURE])` 4구간)·온도 길이(`round([WEATHER.TEMPERATURE]) <= -10 || >= 100`), `show_date`·`show_heart_rate`의 `== "TRUE"`, 12px 폴백(`[HEART_RATE] >= 200` · `steps_overflow` — `5,000/10,000 (50%)` 한 줄 24px advance > 280 px · v1.11에서 배터리 `[BATTERY_PERCENT] >= 100` 폴백은 삭제) 분기는 `Condition`으로 구현한다. 캐릭터 위치, 진행바 너비, 배터리 채움 각도(`Transform target="endAngle"`), 알림 배지의 x·폭(`Transform target="x"`·`target="width"`)은 `Transform`으로 구현한다. 앰비언트 숨김/표시는 `Variant mode="AMBIENT"`로 한다.

글자 외곽선·그림자는 WFF `<Font>`의 `<Outline>`·`<Shadow>` 자식 대신, 같은 글자를 offset만큼 민 별도 `PartText` 그림자 레이어 여러 장으로 그린다(뒤에 그림자 레이어 → 맨 위 흰 본문 1장). Wear OS 5 엔진이 `<Font>` 안의 `<Outline>`·`<Shadow>`를 만나면 글자를 겹치지 않고 가로로 두 번 그리는 버그(0.1.2 실기기 확인) 때문에 `<Outline>`/`<Shadow>` 태그는 `watchface.xml` 전체에 0개여야 한다. WFF v2 XSD의 `TimeText > Font`에도 이 자식들이 없어, 상단 시간은 `PartText`로 만든다.

캐릭터 그룹의 변환 예시는 다음과 같다. `CHARACTER_X`와 `CHARACTER_Y`는 생성 스크립트가 실제 식으로 펼친다.

```xml
<Group name="character" x="60" y="296" width="52" height="64">
    <Transform target="x" value="CHARACTER_X">
        <Animation duration="0.6" interpolation="EASE_IN_OUT" fps="15" />
    </Transform>
    <Transform target="y" value="CHARACTER_Y">
        <Animation duration="0.6" interpolation="EASE_IN_OUT" fps="15" />
    </Transform>
    <!-- 그림자, 상태별 PartAnimatedImage(걷기/달리기/축하), AOD 실루엣 -->
</Group>
```

## 12. 에셋 목록

모든 픽셀 아트는 정수 배율로 확대하고, 보간으로 흐려지지 않게 nearest-neighbor 방식으로 내보낸다.

**v1.10 도트 규칙(맵 3px · 캐릭터/아이콘/편지봉투 2px)** — `tools/pixelate_assets.py`가 맵 6종(450×450 ← 원본 150×150 평균 다운샘플 → Median-Cut **28색** → ×3 NEAREST), 캐릭터 13종(52×64 ← 26×32 → **16색**(celebrate_3은 15색) · 알파 평균 128 기준 0/255 이진화 → ×2), 맵 아이콘 6종(96×96 ← 48×48 → **29–32색** → ×2)을 만들고, `aod_character.png`은 `character_idle`의 2px 실루엣을 1색 `#8A93A6`으로 복사한다. 맵은 모든 3×3 블록이, 캐릭터·맵 아이콘·AOD 실루엣·편지봉투는 모든 2×2 블록이 같은 RGBA 값이고 알파는 0/255뿐이다(안티앨리어싱 0). v1.10 알림 편지봉투는 2px 도트 22×15 직접 작성 스프라이트(44×30, 6색 `#FFFFFF`·`#DCE3EC`·`#B6C2D1`·`#E5484D`·`#B91C1C`·`#12161D`, 알파 0/255)를 같은 도구가 생성하고(v1.9.1의 50×39 오벌 말풍선은 삭제), 하단 진행바 좌우 아이콘 2종도 16×16 논리 × 2px 직접 작성 스프라이트(32×32, α 0/255)로 같은 도구가 생성한다 — v1.12 출발 새싹 9색 · 도착 꽃 15색. 날씨 아이콘 10종은 v1.10에서 36×36(16×16 논리 × 2px + 1 논리 셀 `#12161D` 외곽선)으로 그렸고(모든 2×2 블록이 같은 RGBA·알파 0/255, `tools/check_assets.py`의 `check_weather()`가 날씨 팔레트 18색만 검사), v1.11 슬림 도트 온도계 4종은 16×24 **1px 도트**(α 0/255) 직접 작성 스프라이트를 `tools/pixelate_assets.py`가 생성한다 — `#12161D` 외곽선 · `#F1F5F9` 유리 · `#CBD5E1` 음영 · `#FFFFFF` 하이라이트 + 그 구간 수은주 1색이고, `check_thermometer()`가 크기·α 이진값·팔레트를, 수은 기둥 꼭대기 행의 단조 증가(cold 8 → mild 6 → warm 3 → hot 1)를 검사한다. 이미 목표 도트이고 색 수가 목표 이하인 파일은 그대로 두므로 두 번 실행해도 결과가 같다(멱등). 깃발·구름·별·폭죽·HUD 아이콘·그림자는 v1.4/v1.8 에셋 그대로다.

| 파일명 | 크기 | 수량 | 비고 |
| --- | --- | --- | --- |
| `map_forest.png` | 450 × 450 | 1 | 하늘 투명 · v1.9.1 3px 도트 28색 |
| `map_beach.png` | 450 × 450 | 1 | 하늘 투명 · v1.9.1 3px 도트 28색 |
| `map_snow.png` | 450 × 450 | 1 | 하늘 투명 · v1.9.1 3px 도트 28색 |
| `map_desert.png` | 450 × 450 | 1 | 하늘 투명 · v1.9.1 3px 도트 28색 |
| `map_space.png` | 450 × 450 | 1 | 우주 배경 포함 가능 · v1.9.1 3px 도트 28색 |
| `map_blossom.png` | 450 × 450 | 1 | 하늘 투명 · v1.9.1 3px 도트 28색 |
| `icon_map_*.png` | 96 × 96 | 6 | 설정 화면용 축소본 · v1.9 2px 도트 29–32색 |
| `character_walk_0.png`–`_3.png` | 52 × 64 | 4 | 걷기 · v1.9 2px 도트 16색 |
| `character_run_0.png`–`_3.png` | 52 × 64 | 4 | 달리기 · v1.9 2px 도트 16색 |
| `character_celebrate_0.png`–`_3.png` | 52 × 64 | 4 | 축하 · v1.9 2px 도트 15–16색 |
| `character_idle.png` | 52 × 64 | 1 | 썸네일과 AOD · v1.9 2px 도트 16색 |
| `character_shadow.png` | 44 × 12 | 1 | 반투명 타원 |
| `flag_off.png`, `flag_on.png` | 28 × 36 | 2 | 체크포인트·도착 깃발 |
| `cloud.png` | 72 × 28 | 1 | 낮과 새벽 |
| `stars.png` | 450 × 240 | 1 | 투명 배경 |
| `weather_sunny.png`, `weather_clear_night.png`, `weather_partly_day.png`, `weather_partly_night.png`, `weather_cloudy.png`, `weather_fog.png`, `weather_rain.png`, `weather_snow.png`, `weather_thunderstorm.png`, `weather_windy.png` | 36 × 36 | 10 | v1.10 날씨 아이콘 (16 × 16 논리 픽셀 × 2px + 1 논리 셀 `#12161D` 외곽선, α 0/255·AA 0px, `[WEATHER.CONDITION]` 0–15 + `[WEATHER.IS_DAY]`) |
| `icon_thermometer_cold.png`, `icon_thermometer_mild.png`, `icon_thermometer_warm.png`, `icon_thermometer_hot.png` | 16 × 24 | 4 | v1.11 슬림 도트 온도계 (1px 도트, `#12161D` 외곽선 · `#F1F5F9` 유리 · `#CBD5E1` 음영 · `#FFFFFF` 하이라이트) — 수은주 ≤ 0° `#38BDF8` · 1–19° `#4ADE80` · 20–29° `#FACC15` · ≥ 30° `#F87171`, 수은 기둥 꼭대기 행 cold 8 · mild 6 · warm 3 · hot 1 |
| `confetti_0.png`–`_5.png` | 112 × 88 | 6 | 목표 달성 (v1.1) |
| `icon_steps.png` | 32 × 32 | 1 | v1.12 갱신 — 진행바 좌측 출발 새싹 (16×16 논리 × 2px + `#12161D` 외곽 2px · 불투명 9색 · AA 0%, 걸음수 숫자 옆에는 두지 않음) |
| `icon_heart_gray.png`, `icon_heart_blue.png`, `icon_heart_green.png`, `icon_heart_yellow.png`, `icon_heart_red.png` | 24 × 24 | 5 | 회색, 파랑, 초록, 노랑, 빨강 |
| `icon_finish_flag.png` | 32 × 32 | 1 | v1.12 갱신 — 진행바 우측 도착 꽃 (16×16 논리 × 2px + `#12161D` 외곽 2px · 불투명 15색 · AA 0%) |
| `aod_character.png` | 52 × 64 | 1 | 단색 실루엣 `#8A93A6` — v1.9 `character_idle` 2px 실루엣 |
| `aod_path.png` | 450 × 450 | 1 | 점선 길과 도착 깃발만 표시 (불투명 픽셀 15% 이하) |
| `icon_notification_envelope.png` | 44 × 30 | 1 | 9시 방향 고정 알림 편지봉투 (v1.10 확정 1안 — 2px 도트 22×15 · AA 0% · 6색: `#FFFFFF` 몸통 · `#DCE3EC` 접힌 덮개 · `#B6C2D1` V 접힘선 · `#E5484D` 빨간 실링 · `#B91C1C` 실링 음영 · `#12161D` 외곽선) |
| `preview.png` | 450 × 450 | 1 | `watch_face_info.xml`·매니페스트 피커 미리보기 |

폰트는 숫자 가독성이 좋은 픽셀 폰트(`res/font/galmuri_11_bold.ttf`, WFF family `galmuri_11_bold` — v1.9.1 리네임, Wear OS 폰트 캐시 방지)를 사용한다. v1.9부터 **Galmuri11-Bold v2.40.4**(`quiple/galmuri`, © 2019–2025 Lee Minseo, SIL Open Font License 1.1) 서브셋으로 ASCII(`0x20–0x7E`)·NBSP·`°`(U+00B0)·한글 `월화수목금토일오전후`를 담는다(**107 코드포인트, 10,356 bytes**). 네이티브 12px 격자의 정수배(48/24/12px)만 쓴다. 배포 전에 폰트 라이선스 원문을 확인하고 라이선스 파일(`LICENSES/OFL-1.1-Galmuri.txt`)을 저장소에 포함한다. 한국어 설정 문자열은 시스템 폰트로 표시해도 된다.

에셋 체크리스트(61 drawables + 1 font = 62종)와 크기·투명 영역·파일명 규칙, v1.10 도트 규칙(맵 3px 3×3 블록·≤28색, 캐릭터·맵 아이콘·AOD 실루엣·편지봉투·날씨 아이콘 2px 2×2 블록, 모두 알파 0/255), 편지봉투 6색·AA 0%, 날씨 팔레트·v1.11 슬림 온도계 16×24의 5색과 4구간 수은 기둥 높이는 `tools/check_assets.py`로 검사한다.

## 13. AOD(앰비언트 모드)

- 배경은 검은색으로 바꾼다.
- 맵 전경, 하늘, 구름, 폭죽, 애니메이션은 숨긴다.
- 시간, 진행률, 점선 길, 도착 깃발, 정지한 캐릭터 실루엣만 표시한다.
- 캐릭터 위치는 인터랙티브 모드와 같은 좌표를 사용한다(`Group name="character"`의 같은 `Transform x/y` 안에 있는 `aod_character` 실루엣).
- 걸음수와 심박수는 숨긴다(HUD 배지 필도 함께 숨긴다). 진행률 숫자(24px 어두운 회색 `#ff8a93a6`, `(191, 410, 70 × 24)`의 AOD 전용 `progress_ambient`)와 시간(48px 어두운 회색)은 유지한다. v1.10에서 인터랙티브 진행률 필·텍스트를 삭제했으므로 AOD의 `50%`는 `alpha="0"` 인터랙티브 · `Variant AMBIENT alpha="255"` 트윈 하나로만 그린다. 진행바와 `y > 402` 영역은 AOD에서도 그리지 않는다(AOD에는 Now Bar가 없다).
- 상단 `<Arc>` 배터리 게이지와 % 숫자·미니 필(v1.6·v1.7), 상단 우측 날씨 필·아이콘·온도(v1.8), 9시 방향 알림 편지봉투·빨간 배지(v1.10), 날짜 아래 심박수 행과 그 미니 필(v1.7)은 `Variant mode="AMBIENT" alpha="0"`으로 숨긴다.
- 켜진 픽셀 비율은 15% 이하를 목표로 한다.
- AOD에서 인터랙티브 모드로 돌아올 때 캐릭터 위치가 튀지 않아야 한다.

## 14. 성능과 메모리

Wear OS 품질 기준은 앰비언트 모드 10MB, 인터랙티브 모드 100MB 이하이다.

예상 메모리 사용량은 다음과 같다.

| 항목 | 계산 | 예상 |
| --- | --- | --- |
| 맵 6종 | 6 × 450 × 450 × 4바이트 | 약 4.86MB |
| 캐릭터 프레임 13장 | 13 × 52 × 64 × 4바이트 | 약 0.17MB |
| 폭죽 6장 | 6 × 112 × 88 × 4바이트 | 약 0.24MB |
| 기타 아이콘과 별 | 합산 | 약 0.60MB |
| 합계 | 폰트 제외 | 약 5.9MB |

- 설정 조합에 따라 시스템이 여러 맵을 함께 계산하더라도 인터랙티브 한도 안에 들어간다.
- AOD에서는 맵 이미지를 숨기고 단색 에셋만 사용한다.
- 초 단위 데이터 소스는 사용하지 않는다. 시간은 분 단위, 걸음수와 심박수는 시스템 갱신 주기를 따른다.
- 애니메이션은 6–10fps로 제한한다. 변환 애니메이션은 15fps를 넘기지 않는다.
- 배포 전 WFF validator와 memory footprint evaluator를 모두 통과해야 한다.

## 15. 접근성과 현지화

- 모든 설정 항목에 `screenReaderText`를 지정한다.
- 시간, 걸음수, 심박수, 진행률, 배터리, 날씨에 화면 읽기용 설명을 제공한다. 걸음수·심박수·진행률·시간·배터리·날씨·알림 모두 `ScreenReader` 요소(`sr_time`·`sr_steps`·`sr_heart_rate`·`sr_heart_rate_none`·`sr_progress`·`sr_battery`·`sr_weather`·`sr_notifications`)로 읽는다. v1.3에서 시간을 `DigitalClock`/`TimeText` 대신 `PartText`(12/24시간 Condition 분기)로 바꾸면서 `ScreenReader`를 붙일 수 있게 됐고, v1.8 `sr_weather`는 `[WEATHER.CONDITION_NAME]`과 온도를 인자로 읽는다. v1.10부터 `sr_steps`는 걸음수·목표·진행률 세 인자를 읽는다(`Steps %1$s of %2$s (%3$s%%)` / `걸음수 %1$s / %2$s (%3$s%%)`).
- 색만으로 상태를 구분하지 않는다. 체크포인트는 깃발 색(회색/빨강)으로, 날씨는 아이콘과 온도 숫자를 함께 표시하고, 목표 달성은 폭죽과 100% 숫자를 함께 표시한다.
- 한국어와 영어를 기본 지원한다. 날짜는 `date_format` 문자열 리소스(values/values-ko)와 `[MONTH_S]`·`[DAY_OF_WEEK_S]`의 기기 로케일 표기로 자동 전환된다(영어 `Dec 23, Wed` / 한국어 `12월 23일 (수)`).
- 숫자 천 단위 구분자는 기기 로케일을 따른다.
- 12시간제와 24시간제는 기기 설정을 따른다.

## 16. 라이선스와 배포 조건

- 캐릭터, 맵, 아이콘은 오리지널 에셋으로 제작한다.
- 유명 게임의 캐릭터, 맵, UI, 효과음을 복제하지 않는다.
- 폰트, 아이콘, 라이브러리 라이선스를 저장소의 `LICENSES/` 폴더에 보관한다.
- **폰트** — `Galmuri11-Bold` v2.40.4 (`https://github.com/quiple/galmuri`, Copyright (c) 2019–2025 Lee Minseo (quiple@quiple.dev)), SIL Open Font License 1.1. 앱에 넣는 `galmuri_11_bold.ttf`는 107자 서브셋이며 라이선스 원문·저작권 표시를 `LICENSES/OFL-1.1-Galmuri.txt`와 폰트 name 테이블에 싣는다.
- Android, Wear OS, Galaxy Watch 로고를 스토어 이미지와 설명에 무단으로 사용하지 않는다.
- 앱 이름에 특정 게임명을 넣지 않는다. `Pixel Quest`는 앱 이름이며, 상표 문제가 확인되면 이름을 바꾸기 전에 상표 검색을 한다.
- 개인정보를 수집하지 않는다. 걸음수와 심박수는 기기 안에서 표시 목적으로만 사용한다.

## 17. 프로젝트 구조

```
pixel-quest-watchface/
  app/
    src/main/
      AndroidManifest.xml
      res/
        raw/
          watchface.xml
        drawable-nodpi/
          map_forest.png
          map_beach.png
          map_snow.png
          map_desert.png
          map_space.png
          map_blossom.png
          character_walk_0.png
          ...
        values/
          strings.xml
        values-ko/
          strings.xml
        xml/
          watch_face_info.xml
  tools/
    generate_watchface.py
    generate_guide.py
    check_assets.py
    pixelate_assets.py
  design/
    maps/
    character/
    hud/
    concepts/
      forest_mockup_v4.png       (사용자가 확정한 최종 레이아웃 시안 v4)
    guides/
      guide_450x450.png          (v1.11 좌표 가이드: 원형 베젤·안전 여유 검증)
  docs/
    images/                        README 데모샷(맵 6종 × 하늘 4단계 6장)와 AOD 미리보기
  LICENSES/
    README.md
    OFL-1.1-Galmuri.txt
  README.md
  README_ko.md
  SPEC.md
  AGENTS.md
```

> 저장소 이름은 `watchface-pixel-quest`(저장소 루트는 `watchface-pixel-quest/`)이며, 이 밖에 컨셉 시안 2장(`maps-1-forest-beach-snow.webp`, `maps-2-desert-space-blossom.webp`)을 `design/concepts/`에 둔다.

### 생성 스크립트 규칙

- `tools/generate_watchface.py`가 `GOAL`, `P`, `FOOT_X`, `FOOT_Y`, `CHARACTER_X`, `CHARACTER_Y`, `PROGRESS_WIDTH` 매크로를 실제 WFF 식으로 펼친다.
- 생성된 `watchface.xml`은 직접 수정하지 않는다. 수정은 템플릿과 생성 스크립트에서 한다.
- `tools/generate_watchface.py`는 같은 3절 v1.1 좌표로 모든 고정 박스의 원형 안전 여유(≥ 10px)를 수학적으로 검증한다(실패 시 exit 1).
- `tools/generate_guide.py`는 같은 좌표로 `design/guides/guide_450x450.png`를 다시 그린다.
- `tools/check_assets.py`는 필수 에셋 존재 여부, 이미지 크기, 투명 영역, 파일명 규칙과 v1.10/v1.11 도트·편지봉투·온도계 검사(맵 `dot3` 3×3 블록·≤28색, 캐릭터·맵 아이콘·AOD 실루엣 `dot2` 2×2 블록, 알파 0/255, 편지봉투 2px 블록·6색 AA 0%, 날씨 아이콘 팔레트, v1.11 슬림 온도계 16×24 1px 도트·5색·수은 기둥 높이 단조 증가)를 검사한다(1단계처럼 미제작 에셋이 있을 때는 pending 경고, 기존 파일 위반은 오류).
- `tools/pixelate_assets.py`는 맵을 3px·28색 도트로, 캐릭터·맵 아이콘을 2px 도트로 변환하고 `aod_character.png` 실루엣을 동기화하며, 알림 편지봉투 44×30 · 출발 새싹 · 도착 꽃 32×32 스프라이트를 생성한다(멱등).
- 빌드 전에 에셋 검사, XML 생성, WFF validator, memory footprint evaluator를 순서대로 실행한다.

## 18. QA 매트릭스

### 시간과 하늘

| 입력 시간 | 기대 결과 |
| --- | --- |
| 05:29 | 밤 하늘, 별 |
| 05:30 | 새벽 하늘(옅은 별·구름), 해·달 천체 없음 |
| 07:29 | 새벽 하늘 유지 |
| 07:30 | 낮 하늘, 구름 |
| 12:00 | 낮 하늘, 구름 (천체 없음) |
| 16:29 | 낮 하늘 유지 |
| 16:30 | 노을 하늘 |
| 19:29 | 노을 하늘 유지 |
| 19:30 | 밤 하늘, 별 |
| 00:00 | 밤 하늘, 걸음수 초기화 후 출발지 |

### 걸음수와 목표

| 조건 | 기대 결과 |
| --- | --- |
| 0보 | 캐릭터 출발지, 진행률 0% |
| 목표의 25% | 첫 깃발 활성화 |
| 목표의 50% | 캐릭터가 경로 중간점, 진행바 절반, 두 번째 깃발 활성화(별 없음) |
| 목표의 75% | 세 번째 깃발 활성화(도착지 불빛 없음) |
| 목표 - 1보 | 축하 애니메이션 없음 |
| 목표 달성 | 캐릭터 도착, 폭죽과 축하 애니메이션 |
| 목표 초과 | 캐릭터 도착지 유지, 걸음수 실제 값 표시 |
| 하루 중간 목표 변경 | 새 목표 기준으로 위치 즉시 재계산 |
| 맵 변경 | 캐릭터 위치와 진행률 유지, 맵만 교체 |
| 시스템 목표 변경 | 시스템 목표 선택 시 위치 재계산 |

### 심박수와 설정

| 조건 | 기대 결과 |
| --- | --- |
| 심박수 0 | `--`, 회색 하트, 걷기 |
| 심박수 59 | 파랑 하트 |
| 심박수 60 | 초록 하트 |
| 심박수 100 | 노랑 하트 |
| 심박수 120 | 빨강 하트, 달리기 |
| 심박수 표시 끄기 | 하트 아이콘·심박수 숫자·미니 필이 완전히 숨는다(0.1.3에서는 `"FALSE"`도 참으로 평가돼 값만 −34px 이동하고 남아 있었다) |
| 날짜 표시 켜기 | 시간 아래 `(106, 139, 240 × 34)`에 24px 날짜 표시(시간 흰 글자와 12px · 그림자 8px), 기기 언어에 맞춰 `Dec 23, Wed` / `12월 23일 (수)`, 심박수 행은 그 아래(필 y 178–207)로 내려가고 겹침 없음(한국어 흰 글자 12px · 영문 8px) |
| 날짜 표시 끄기(기본) | 날짜가 완전히 숨고, 심박수 행이 42px 위로 올라가 시간 바로 아래(필 y 136–165)에 붙는다 |
| 심박수 100·139·199 | 노랑·빨강 하트 + 24px 3자리 숫자(잉크 222..261, 그림자 220..263) — 2자리와 같은 필 `(187, 178, 80 × 30)`·하트 `(195, 182)`·숫자 박스 `(221, 179, 44 × 30)` 안, 하트와 1px(그림자 기준) 이상 |
| 심박수 200·255 | 빨강 하트 + 12px 3자리 숫자(잉크 229..256, `[HEART_RATE] >= 200` 폴백) |

### 날씨와 온도 (v1.8 · v1.10 날씨·온도계 분리 · v1.11 슬림 온도계)

| 조건 | 기대 결과 |
| --- | --- |
| `[WEATHER.IS_AVAILABLE]` 거짓 (데이터 없음) | 분리 날씨 아이콘·날씨 필·온도계·온도가 모두 숨는다(Default 없음) |
| `IS_AVAILABLE` 참 + `IS_ERROR` 참 (stale) | 있는 날씨 데이터를 그대로 표시한다 |
| `CONDITION` 1 CLEAR · 8 SUNNY, 낮 | 12시 자리 36×36 태양 아이콘 `weather_sunny` + 온도 (예: `12°`) |
| `CONDITION` 1 · 8, 밤 (`IS_DAY` 거짓) | 달+별 아이콘 `weather_clear_night` |
| `CONDITION` 14 PARTLY_CLOUDY, 낮 / 밤 | `weather_partly_day` / `weather_partly_night` |
| `CONDITION` 2 CLOUDY · 0 UNKNOWN_VALUE | 구름 아이콘 `weather_cloudy` |
| `CONDITION` 3 FOG · 13 MIST | 안개 `weather_fog` |
| `CONDITION` 4 HEAVY_RAIN · 6 RAIN · 12 LIGHT_RAIN | 비 `weather_rain` |
| `CONDITION` 5 HEAVY_SNOW · 7 SNOW · 10 SLEET · 11 LIGHT_SNOW | 눈 `weather_snow` |
| `CONDITION` 9 THUNDERSTORM | 번개 `weather_thunderstorm` |
| `CONDITION` 15 WINDY | 바람 `weather_windy` |
| 온도 `≤ 0°` (예: `0°` · `-9°` · `-12°`) | 온도계 `icon_thermometer_cold` — 수은주 `#38BDF8` |
| 온도 `1–19°` (예: `1°` · `12°` · `19°`) | 온도계 `icon_thermometer_mild` — 수은주 `#4ADE80` |
| 온도 `20–29°` (예: `20°` · `24°` · `29°`) | 온도계 `icon_thermometer_warm` — 수은주 `#FACC15` |
| 온도 `≥ 30°` (예: `30°` · `32°` · `99°`) | 온도계 `icon_thermometer_hot` — 수은주 `#F87171` |
| 온도 `0°` · `9°` · `12°` · `19°` · `-9°` | 24px `%d°`, 상자 (327, 72, 46 × 28) 안(advance 28–40px, 잉크 329..368 등) |
| 온도 `24°` · `99°` (두 자리 양수) | 24px `%d°`(advance 44px, 잉크 327..370) — 온도계 잉크(310..323)와 3px 간격, 필 오른쪽 끝(373)과 3px |
| 온도 `-10°` · `-11°` · `-12°` · `-99°` · `-100°` · `100°` · `999°` | `round([WEATHER.TEMPERATURE])` 기준 12px 폴백(advance 25–33px, 잉크 333..366 등, 온도계와 10px 이상) — 46px 상자에 잘리지 않는다 |
| 분리 아이콘 위치 | (207, 41, 36 × 36) — 아크 테두리 하단(y 28)과 12px · 시간 잉크(그림자 포함 상단 y 86)와 10px · 필·온도계·날짜·구름·캐릭터와 겹침 0px · 베젤 여유 40.12px |
| 필 위치 | 필 (306, 71, 68 × 28): 48px 시간 잉크(그림자 포함 최대 x 299)와 7px · Arc 캡과 겹침 0px · 베젤 여유 10.72px |
| AOD | 분리 날씨 아이콘·날씨 필·온도계·온도 모두 숨김 |

### 배터리와 알림 (v1.6)

| 조건 | 기대 결과 |
| --- | --- |
| 배터리 18% | 상단 `<Arc>` 게이지가 18%만큼 `#F87171`로 차고, 왼쪽 미니 필 위 `18%` 숫자는 밝은 빨강 `#FF9E9E` |
| 배터리 40% | 게이지는 `#FACC15`(21–50% 노랑), 미니 필 위 `40%` 숫자는 흰색 `#FFFFFF` |
| 배터리 84% | 게이지는 `#4ADE80`(51–100% 초록), 미니 필 위 `84%` 숫자는 흰색 `#FFFFFF` |
| 배터리 0% | 게이지는 빈 상태(테두리·트랙만), 숫자 `0%`(24px)는 `#FF9E9E` |
| 배터리 100% | 게이지는 가득 참, 숫자 `100%`는 24px 유지(advance 66px ≤ 필 74px, 잉크 80..145 · 필 안 좌우 4px) — v1.11 12px 폴백 삭제 |
| 읽지 않은 알림 `1`·`12`·`99` | 9시 편지봉투 `(22, 210, 44×30)` 우상단 24px 빨간 배지(y 188) — `1` 22×28 · `12` 32×28 · `99` 38×28, 흰 숫자 24px(잉크 y 191..212, 채움 밖 0px · AA 0px), 편지봉투와 같은 고정 위치·실링 겹침 0px |
| 읽지 않은 알림 `100` 이상 | `[UNREAD_NOTIFICATION_COUNT] > 99`에서 정적 문자열 `99+`(배지 폭 32, 잉크 x 38..61 · y 205..215, 채움 밖 0px · AA 0px) |
| 시스템 주황 점·다른 요소 겹침 | 편지봉투·배지는 시스템 주황 점(x 0..18, y 218..234)과 3px 여유, 시간·날짜·심박·걸음수·진행바·배터리·날씨·캐릭터(0–100%)와 겹침 0px |
| 읽지 않은 알림 0개 | 편지봉투·배지가 완전히 숨겨짐(흔적 없음) |
| AOD | 배터리 게이지·% 숫자·알림 편지봉투·배지 모두 숨김 |

### 걸음수 한 줄과 6시 Now Bar (v1.10)

| 조건 | 기대 결과 |
| --- | --- |
| `1,117/6,000 (19%)` · `5,000/10,000 (50%)` · `3,899/20,000 (19%)` · `9,999/10,000 (100%)` · `10,000/10,000 (100%)` | 24px 한 줄(advance 224 / 258 / 258 / 268 / 278px ≤ 280px), 잉크가 `hud_badge_row` 필 안(최장 좌우 10·8px · 위아래 9·7px 여유) |
| `20,000/20,000 (100%)` · `25,000/20,000 (125%)` · `99,999/20,000 (100%)` · `123,456/20,000 (100%)` · `1,234,567/20,000 (100%)` | 24px advance 290 / 290 / 290 / 300 / 326px > 280px → `expr_steps_overflow()`가 12px 폴백(145–163px) |
| 6시 Now Bar (y > 402) | 인터랙티브 모드에서 y ≥ 402로 시작하는 요소가 없다(진행률 필 `hud_badge_pct`·텍스트 `progress_text` 삭제 — 가장 아래에서 시작하는 요소는 진행바 아이콘 y 379..410, 진행바는 y 385..404) |
| AOD | 어두운 회색 24px `50%` (`progress_ambient`, `(191, 410, 70 × 24)`)만 유지 — 인터랙티브 `alpha="0"` |
| 화면 읽기 | `sr_steps`가 `Steps 5,000 of 10,000 (50%)` / `걸음수 5,000 / 10,000 (50%%)`로 세 인자를 읽는다 |

### 글자 크기와 도트 아트 (v1.9.1 · v1.10)

| 조건 | 기대 결과 |
| --- | --- |
| 시간 `12:15` · `19:30` · `17:40` · `06:20` · `22:30` | 48px(4×12px, AA 0) — 흰 글자 153..297 · 그림자 포함 151..299, 배터리 필과 3px(그림자와 1px) · 날씨 필과 7px |
| 시간 `23:59` · `00:00` (가장 넓은 5글자) | 48px advance 148px · 잉크 x 153..297, 확대 필·Arc와 겹침 0px |
| 12시간제 `12:59` + `AM`/`PM`/`오전`/`오후` | 시간 잉크 오른쪽 끝 297(그림자 299) · AM/PM 흰 글자 303..326 · 그림자 302..327 · y 121..132(그림자 120..133), 겹침 0px · 가장 넓은 `02:00`–`02:59`와 6px(그림자 3px) · `12:59`와 12px(그림자 9px) · `04:12`와 12px (v1.11 `[AMPM_STATE] == 0` → `<Template>%s<Parameter expression="ampm_am"/></Template>` / 기본 `ampm_pm`, v1.11 v2) |
| 날짜 `Dec 23, Wed` / `12월 23일 (수)` | 24px advance 168 / 170px · 잉크+그림자 x 140..310 / 139..311 · y 142..172 / 142..168 (흰 글자 144..170 / 144..166) |
| 걸음수 한 줄 `5,000/10,000 (50%)` · `10,000/10,000 (100%)` · `20,000/20,000 (100%)` | 24px advance 258 / 278px / 12px 폴백 advance 145px — 잘림 없음(상자 280px) |
| 글자 AA | 모든 샘플 문자열 0px (48/24/12px 정수배만 사용) |
| 3px 도트 맵 | 맵 6종 3×3 블록 동일 RGBA·알파 0/255·각 28색 (`tools/check_assets.py` `dot3`) |
| 2px 도트 | 캐릭터 13종·맵 아이콘 6종·AOD 실루엣·편지봉투의 모든 2×2 블록 동일 RGBA, 알파 0/255 (`tools/check_assets.py` `dot2`) |
| 편지봉투 | 44×30 2px 도트 22×15 · AA 0%, `#FFFFFF`·`#DCE3EC`·`#B6C2D1`·`#E5484D`·`#B91C1C`·`#12161D` 6색, 배지 숫자 `1`·`12`·`99`·`99+` 채움 밖 0px |
| 하단 진행바 아이콘 | 32×32 2px 도트 16×16 · AA 0%, 출발 새싹 9색 · 도착 꽃 15색, 잉크 y 379..410(HUD 필 아래 3px), 진행바와 좌우 9px/7px·겹침 0px, 베젤 여유(잉크) 12.09/13.06px |
| 하단 진행바 (v1.12) | `progress_bg (159, 385, 132×20)` · `progress_fill (161, 387, 128×16)` — 출발 새싹·도착 꽃 잉크와 좌우 9px/7px, 세로 중심 395, 베젤 여유 33.28px |
| 배터리 % 필 (v1.11) | `battery_pct_pill (76, 71, 74×32)` r11 · 텍스트 `(77, 72, 74×32)` — 0–100% 전 구간 24px, `100%` 잉크 80..145(필 안 4/4/4/4px), 베젤 여유 10.72px, `23:59`/`00:00` 시간 그림자와 1px |
| 슬림 도트 온도계 (v1.11) | 4종 16×24 1px 도트 · α 0/255 · 5색 · `(309, 73)` — 잉크 310..323 · y 73..96, 구간별 기둥 꼭대기 행 cold 8 → mild 6 → warm 3 → hot 1, 온도계↔온도 3px, 겹침 0px |

### 기기와 모드

- 원형 디스플레이에서 HUD·진행바·폭죽·도착 깃발이 잘리지 않는다(3절 v1.1 표의 모든 박스 모서리 r ≤ 215 · 베젤 대비 여유 ≥ 10px).
- 작은 화면에서도 시간과 진행률을 읽을 수 있다.
- AOD 켜진 픽셀 비율이 15% 이하이다.
- AOD와 인터랙티브 모드 전환 시 캐릭터 위치가 유지된다.
- 설정 화면에서 맵 6종과 목표 12종을 모두 고를 수 있다.
- WFF validator 오류가 없다.
- memory footprint evaluator 기준 앰비언트 10MB, 인터랙티브 100MB 이하이다.

## 19. 제작 순서

1. 길 중심선과 HUD 안전 영역을 그린 450 × 450 가이드 이미지를 만든다. — **v1.1 완료** (`design/guides/guide_450x450.png` + `tools/generate_watchface.py` WFF 골격)
2. 숲 마을 맵 1종과 캐릭터 걷기 애니메이션을 완성한다.
3. 하늘 4단계와 시간 조건을 구현한다.
4. 목표 설정, 진행률 계산, 캐릭터 이동, 진행바를 구현한다.
5. 실제 워치에서 걸음수, 시스템 목표, 심박수, AOD를 검증한다.
6. 나머지 맵 5종을 같은 가이드에 맞춰 제작한다.
7. 체크포인트, 폭죽, 축하 애니메이션, 설정 아이콘을 완성한다.
8. 한국어·영어 문자열과 접근성 설명을 넣는다.
9. validator, 메모리 평가, QA 매트릭스를 통과시킨다.
10. 스토어용 스크린샷은 맵 6종과 낮·노을·밤 상태를 각각 보여준다.

## 20. 완료 정의

아래 조건을 모두 만족하면 v1 제작 완료로 본다.

- 맵 6종을 설정에서 선택할 수 있다.
- 목표 걸음수를 시스템 목표와 프리셋 11종 중에서 선택할 수 있다.
- 캐릭터가 목표 달성률에 따라 출발지에서 도착지까지 이동한다.
- 맵은 고정되고 하늘색만 시간에 따라 변한다.
- 시간, 걸음수, 목표, 진행률, 심박수가 정확히 표시된다.
- 목표 달성 시 축하 상태가 표시된다.
- AOD가 동작하고 켜진 픽셀 비율과 메모리 기준을 만족한다.
- 실제 Wear OS 기기에서 QA 매트릭스를 통과한다.
- 에셋과 폰트 라이선스가 문서화되어 있다.

## 21. 참고 문서

- Watch Face Format 개요: <https://developer.android.com/training/wearables/wff>
- 사용자 설정: <https://developer.android.com/training/wearables/wff/personalization/user-configurations>
- 표현식: <https://developer.android.com/training/wearables/wff/expressions>
- 날씨 데이터(WFF v2): <https://developer.android.com/training/wearables/wff/weather>
- 동적 외형과 Transform: <https://developer.android.com/training/wearables/wff/transform>
- 폰트 Galmuri11-Bold v2.40.4 (SIL OFL 1.1): <https://github.com/quiple/galmuri>
- 데이터 소스: <https://developer.android.com/reference/wear-os/wff/common/attributes/source-type>
- 메모리 최적화: <https://developer.android.com/training/wearables/wff/memory-usage>
- 앰비언트 모드: <https://developer.android.com/training/wearables/wff/ambient>
- Wear OS 앱 품질: <https://developer.android.com/docs/quality-guidelines/wear-app-quality>
