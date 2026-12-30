# Pixel Quest 워치페이스 제작 사양서

| 항목 | 내용 |
| --- | --- |
| 문서 버전 | 1.8 |
| 최종 개정일 | 2026-12-30 (최초 작성 2026-12-22) |
| 상태 | 제작 진행 중 (v1.8 — 1안 날씨·온도, 해·달 천체·별 2개 제거, 꾸미기 토글 == "TRUE" 수정) |
| 플랫폼 | Wear OS, Watch Face Format(WFF) |
| 기준 해상도 | 450 × 450, 원형 디스플레이 |
| 앱 이름 | Pixel Quest |

> **문서 안내** — 이 문서는 `#mashup-labs` 스레드에 공유된 *Pixel Quest 워치페이스 제작 사양서 v1.0* 전문(1/5~5/5)을 마크다운으로 정리한 정본에, 확정 시안 v4(A안)에 맞춘 v1.1 레이아웃 보정을 반영한 것이다.
> `design/concepts/maps-1-forest-beach-snow.webp`, `maps-2-desert-space-blossom.webp`는 제작 방향을 보여 주는 **컨셉 시안**이며 최종 에셋이 아니다(4절 "AI 생성 시안을 그대로 최종 에셋으로 쓰지 않는다").
> `design/concepts/forest_mockup_v4.png`는 사용자가 확정한 **최종 레이아웃 시안(v4)** 이고, `design/guides/guide_450x450.png`는 v1.8 좌표를 원형 베젤 위에 그린 제작 가이드이다.

### v1.8 변경 사항 (2026-12-30)

0.1.3 실기기 피드백("심박수표시, 날짜표시가 정상적으로 표현이 안되 실제로 꺼지지 않고 위치가 밀리기만 해" · "날씨온도가 없지?" · "별은 이상하다 빼자")과 날씨 1안 확정("1안이 좋네. 그런데 날씨아이콘이 배치되니까 기존에 햇님이랑 초승달이 어색하거든… 햇님이랑 초승달은 빼는건 어때?")을 반영했다. `versionCode 4 → 5`, `versionName 0.1.3 → 0.1.4`.

- **1안 날씨·온도 (Top-Right Arc)** — 상단 배터리 `<Arc>` 오른쪽에 `weather_pill` `(308, 66, 60 × 28, r 10)`를 둔다. 스타일은 `battery_pct_pill`과 같은 미니 다크 필(`#990F172A` 60% + `#66CBD5E1` 1px 테두리, AOD 숨김)이다. 왼쪽 `%` 필(중심 x 114)의 좌우 대칭 중심 x 336에서 2px 오른쪽(중심 338) — 시간 잉크와의 겹침을 피하기 위한 위치다.
  - `Condition [WEATHER.IS_AVAILABLE]` 안에만 두고 Default는 없다 — 날씨 데이터가 없으면 필·아이콘·온도가 함께 숨는다. `[WEATHER.IS_ERROR]`가 참이어도 `IS_AVAILABLE`이 참인 stale 데이터는 WFF v2 문서대로 그대로 보여 준다.
  - **아이콘** `(311, 70, 20 × 20)` — 10 × 10 논리 픽셀을 2 × 2 블록으로 확대한 안티앨리어싱 없는 픽셀 아트. `[WEATHER.CONDITION]` 0~15를 빠짐없이 매핑하고(아래 표) 맑음·구름 조금은 `[WEATHER.IS_DAY]`로 낮/밤 아이콘을 고른다.
  - **온도** `%d°` (값은 `round([WEATHER.TEMPERATURE])`) `(333, 66, 32 × 28)` CENTER, **20px** 흰색 `#FFFFFF`, 4방향 ±1px `#cc0b1020` 그림자 `PartText` 4장(`battery_pct`와 동일). 4글자가 되는 온도(`-10°` 이하 · `100°` 이상 — 예: `-12°`)는 `Condition [WEATHER.TEMPERATURE] <= -10 || [WEATHER.TEMPERATURE] >= 100`으로 **16px** 같은 상자에 그려 잘리지 않는다(20px `12°`·`-9°` advance 30px, 16px `-12°`·`-99°`·`100°` 32px — 모두 상자 32px 안).
  - **폰트** — `pixel_quest.ttf` 서브셋에 `°`(U+00B0)를 같은 GNU Unifont 15.1.01(`unifont.otf`)에서 추가했다(106 → 108 글리프, 5,424 → 5,468 bytes, OFL 1.1 유지).
  - `ScreenReader` `sr_weather` 추가(한·영: `Weather %1$s, %2$s degrees` / `날씨 %1$s, 섭씨 %2$s도`, 인자 `[WEATHER.CONDITION_NAME]`·온도).
  - 위치 검증 — `12:15` 등 시간 흰 글리프 끝 x=305에서 필 좌단 308까지 **3px**(그림자 끝 x=307과는 0px 겹침), 상단 Arc 테두리 등근 캡 아래 **5.1px**(겹침 0px), 베젤 여유 **11.15px**(최악 모서리 (368, 66) r=213.8 ≤ 215).
- **해·달 천체 제거** — `build_celestial`에서 태양·달(`orbit_part`)을 없애고 별(새벽 40%·밤 100%)과 구름(새벽·낮)만 남겼다. 4단계 하늘 색 밴드는 그대로다. `sun.png`·`moon.png` 삭제, `SUN_ORBIT`·`MOON_ORBIT`·`orbit_part`·궤도 충돌 검사 삭제.
- **별 2개 제거** — 50% 체크포인트 별(`flag_50_star`)과 75% 이상 도착 불빛(`arrival_light`)을 뗐다. `star.png` 삭제. 체크포인트 깃발 3개(회색 `flag_off` → 25/50/75% `flag_on`), 도착 깃발(0~99% `flag_off` · 100% `flag_on`), 100% 폭죽은 유지한다.
- **꾸미기 토글 버그 수정** — `show_date`·`show_heart_rate` Condition을 `[CONFIGURATION.show_date] == "TRUE"` · `[CONFIGURATION.show_heart_rate] == "TRUE"` 비교로 고쳤다. WFF에서 BooleanConfiguration 값은 문자열이라 `"FALSE"`도 비어 있지 않아 참으로 평가됐고, 그래서 끄기에서도 표시가 사라지지 않고 `heart_rate_row`의 `Transform y`(−34)만 적용됐다. `heart_rate_row`의 `Transform`은 이미 `== "TRUE"` 비교식이라 그대로 둔다.
- **에셋 체크리스트 58종**(57 drawables + 1 font) — `star`·`sun`·`moon` 3종 제외, `weather_*.png` 10종 추가. `tools/check_assets.py` · `tools/generate_watchface.py`(날씨 조건 0~15 커버리지·온도 advance·시간 잉크/Arc 충돌 검사)·`tools/generate_guide.py`(v1.8), `design/guides/guide_450x450.png`, `docs/images/demo-*.png` 6장 · `preview-aod-watch.png`, `res/drawable-nodpi/preview.png` 재생성.

### v1.7 변경 사항 (2026-12-23)

사용자가 0.1.3 실기기 스크린샷(설산 12:11 · 69% · ♥ 81 · 3,984 / 12,000)을 보내며 요청한 **최종 릴리스 전 리다듬기 3건**을 반영했다. `versionCode 4` · `versionName 0.1.3`은 그대로 둔다.

- **배터리 % 가독성** — 18px 초록 숫자 `(90, 64, 48 × 22)`를 **20px** 박스 `(86, 66, 56 × 28)` CENTER로 키우고, 뒤에 미니 반투명 다크 필(`#990F172A` 60% + `#66CBD5E1` 1px 테두리, 반지름 10, AOD 숨김)을 깔았다. 숫자 색은 **21~100% 흰색 `#FFFFFF`**, **≤20%만 밝은 빨강 `#FF9E9E`** 이고, `#cc0b1020` 4방향 ±1px 그림자 PartText 4장이 뒤에 있다. 필은 아크 왼쪽 끝(중심 x 114, 테두리 캡 아래 y 60.9)에서 5.1px 아래에 놓이고, `100%` advance 40px가 필(56px) 좌우 8~10px 여유로 들어간다. 시간 잉크(그림자 포함 `(142,85)~(308,132)`)와 0px 겹침, 베젤 여유 13.81px.
  - 아크 채움 3단계 색(≤20 `#F87171` / 21~50 `#FACC15` / 51~100 `#4ADE80`)은 그대로다.
  - 천체(태양·달) 궤도는 바꾸지 않았다 — 아침 태양(06:08~09:07)·새벽 달(01:51~04:21)이 이 자리 뒤를 지나지만, `battery_pct_pill`이 천체보다 위 레이어(13)라 숫자·글자는 항상 가려지지 않는다(0.1.3의 18px 숫자와 같은 위치).
- **심박수 → 날짜 아래 중앙** — 하단 RPG 상태 바 우측에서 빠져나와 날짜 박스 `(105, 134, 240 × 34)` 바로 아래 중앙(시각 중심 y 184.5)에 왔다. 하트 아이콘 `24 × 24`(원본 스프라이트 크기, 5구간 색 유지) + **24px** 숫자(흰색, 측정 불가 `--`는 `#ffc7ced8`)를 가로 중앙 정렬하고, 뒤에 미니 다크 필(반지름 15, AOD 숨김)을 깐다. 숫자 그림자는 `#cc0b1020` **4방향 ±2px** PartText 4장이다.
  - 2자리 이하(1~99·`--`): 하트 `(199, 174, 24 × 24)` + 숫자 `(226, 167, 26 × 32)` + 필 `(191, 170, 68 × 30)` → 묶음 잉크 199~250(중심 224.5).
  - 3자리(100~, 노랑·빨강 구간): `Condition [HEART_RATE] >= 100`으로 하트 `(195, 174, 24 × 24)` + 숫자 `(220, 167, 38 × 32)` + 필 `(187, 170, 78 × 30)` → 묶음 잉크 195~256(중심 225.5).
  - `show_heart_rate` 토글(기본 TRUE)은 그대로다. **`show_date`가 OFF면** `Group name="heart_rate_row"`의 `<Transform target="y" value="[CONFIGURATION.show_date] == "TRUE" ? 0 : -34">`가 심박수 행을 34px 위로 올려 시간 바로 아래(필 y 136~166)에 붙는다 — 기본값(날짜 숨김)에서도 빈 자리가 생기지 않는다.
  - 경로 0~100% 전 구간에서 캐릭터·알림 말풍선·체크포인트 깃발·도착 불빛·도착 깃발·폭죽·시간·날짜·천체와 픽셀 겹침 0건, 베젤 여유 157px 이상(날짜 ON/OFF 모두).
- **하단 걸음수 단독 중앙** — 심박수가 빠진 `hud_badge_row` `(77, 332, 296 × 44, r 22)` 안에서 `steps`를 `(87, 334, 200 × 40)` 좌측 정렬 → **`(85, 334, 280 × 40)` CENTER 정렬**로 넓혔다. 26px 기준 `99,999 / 20,000` advance 195px(좌우 42.5px 여유), 16자 `123,456 / 20,000`도 208px(좌우 36px 여유)로 잘리지 않는다. 진행바·`hud_badge_pct`는 그대로다.
- `tools/generate_watchface.py` 검증 확장 — 심박수 행(날짜 ON/OFF × 2·3자리)의 글자 advance·시간/날짜 잉크 겹침·베젤 여유·천체 픽셀 충돌 검사, 배터리 % 필의 시간 잉크 겹침 검사. `tools/generate_guide.py` → `design/guides/guide_450x450.png`, `docs/images/*.png`·`preview.png` 재생성.

### v1.6 변경 사항 (2026-12-23)

v0.1.3 작업으로 **상단 `<Arc>` 배터리 게이지(B안)** 와 **캐릭터 머리 위 미니 픽셀 알림 말풍선**을 추가했다.

- **상단 `<Arc>` 배터리 게이지 (B안)** — 중심 `(225, 225)`, `±33°`(10시 54분~1시 6분). 어두운 테두리 `R 204`·`14px` `#960b1020`, 트랙 `R 203.5`·`9px` `#58cbd5e1`(`width=height=407`, `cap="ROUND"`). 채움 아크는 `<Transform target="endAngle">` 값 `-33 + 66 * clamp([BATTERY_PERCENT], 0, 100) / 100.0`(0.6초 `EASE_IN_OUT` 15fps)으로 배터리 잔량만큼 자라고, 3단계 색 Condition으로 나눈다: `≤20%` `#F87171` / `21~50%` `#FACC15` / `51~100%` `#4ADE80`.
- **배터리 % 숫자** — 박스 `(90, 64, 48 × 22)` CENTER, `18px`, 게이지와 같은 3단계 색, 분리 그림자 `PartText` 4장(±1px, `#cc0b1020`). `100%` advance 36px가 상자(48px)에 들어간다. `ScreenReader` `sr_battery`.
- **알림 말풍선** — `res/drawable-nodpi/bubble_notification.png` (`28 × 22`, `#12161D` 외곽선 · `#FDE047` 노란 본체 · `#FEF9C3` 상단 하이라이트 · 중앙 3단 꼬리). `Condition` `[UNREAD_NOTIFICATION_COUNT] > 0` 안에만 두고 Default는 없다 — 0개면 완전히 숨는다.
- **말풍선 동행** — `Group name="notification_bubble"` 초기 박스 `(189, 264, 28 × 22)` + `<Transform target="x" value="FOOT_X - 14">` / `<Transform target="y" value="FOOT_Y - 86">` + `Animation duration=0.6 EASE_IN_OUT fps=15`. 꼬리 끝이 캐릭터 머리 꼭대기 위에 오고, 내부 `PartText` 숫자는 `16px` `#12161D` CENTER(`%d`, `[UNREAD_NOTIFICATION_COUNT]`, 그림자 없음, `ScreenReader` `sr_notifications`). `AOD` 숨김(`Variant mode="AMBIENT" alpha="0"`), scene 최상단 레이어.
- **절대 규칙 유지** — `<Outline>`/`<Shadow>` 태그 0개(분리 그림자 `PartText`만 사용).
- `tools/check_assets.py`에 `bubble_notification.png` 등록(총 51개), `versionCode 3 → 4`, `versionName 0.1.2 → 0.1.3`.

### v1.5 변경 사항 (2026-12-23)

0.1.2 APK 워치7 실기기 스크린샷(해변 11:31 · 3,587 / 10,000 · ♥ 85 · 36%) 피드백 "날짜요일표시가 너무 작아서 안보여. 그리고 다국어 처리도 필요할듯"을 반영했다.

- **날짜·요일 확대 (18px → 26px)** — 날짜 박스 `(140, 138, 170 × 26)` → **`(105, 134, 240 × 34)`** (중심 225,151 유지, 시간 박스와 같은 가로 범위). 26px에서 `Dec 23, Wed` advance 143px · `12월 23일 (수)` advance 182px가 상자(240px) 양쪽에 29px 이상 여유를 두고 들어간다. 날짜 잉크(그림자 포함)는 영어 `(153,140)~(298,166)` · 한국어 `(135,138)~(314,166)`이며 68px 시간 잉크(그림자 포함 `(142,85)~(308,132)`)와 6px 이상 떨어지고, 원형 베젤 여유 74.4px · 천체 궤도 픽셀 충돌 0건이다.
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
- **천체 궤도 조정** — 68px 시간 잉크(상단 y 85, 잉크+그림자 (142,85)~(308,132))와 겹치지 않게 태양 16:30·19:30과 달 19:30의 y를 56/68 → **46**으로 올렸다(20:30은 48 유지). 24시간 1분 간격으로 태양·달 불투명 픽셀과 시간·날짜·AM/PM 잉크(그림자 포함) 충돌 0건을 `tools/generate_watchface.py`가 검증한다.
- `tools/generate_watchface.py`가 생성 결과에 `<Outline>`/`<Shadow>` 태그가 0개인지, 글자 advance가 상자 폭 안에 들어가는지, 천체 픽셀과 글자 잉크가 안 겹치는지 자동 검증한다.

### v1.3 변경 사항 (2026-12-23)

워치7 실기기 가독성 피드백(걸음수 잘림·HUD 정렬)과 사용자 지시("헷갈리니까 배경지붕자체 깃발은 모두 제거 하고 회색디폴트 달성 시 빨강으로 통일 어때?")를 반영했다.

- **B안 v2 HUD 가독성·정렬** — 걸음수·심박수 줄과 진행률 뒤에 반투명 다크 배지 필(`#990F172A` 60% + `#66CBD5E1` 1px 테두리, AOD 숨김)을 둔다. `hud_badge_row (77, 332, 296 × 44, r 22)` 하나에 걸음수 `(87, 334, 200 × 40)` · 하트 `(292, 343, 24 × 24)` · 심박수 `(324, 334, 44 × 40)`를 같은 시각 중심 y=354에 맞춰 넣고, `hud_badge_pct (194, 406, 62 × 30, r 12)` 안에 진행률 `(190, 409, 70 × 24)`을 정중앙 정렬로 둔다. `20,000 / 20,000`(15자)도 잘리지 않는다.
- **글자 외곽선 + 그림자** — 기존 `*_shadow` 복사본 `PartText`를 없애고 WFF `<Font>`의 `<Shadow>` + `<Outline>`(`#ff0b1020`)으로 통일했다. 시간 54px: 외곽선 3.0px + 그림자 `#b3000000` (2, 2, r 1.0), 걸음수·심박수 26px: 외곽선 2.5px + 그림자, 날짜 18px·진행률 20px·AM/PM 16px: 외곽선 2.0px + 그림자 (1.5, 1.5, r 0.8).
- **상단 시간을 PartText로 전환** — WFF v2 XSD의 `TimeText > Font`에는 `Outline`·`Shadow` 자식이 없어, `PartText`를 `[IS_24_HOUR_MODE]` Condition으로 24시간제(`[HOUR_0_23_Z]:[MINUTE_Z]`)·12시간제(`[HOUR_1_12_Z]:[MINUTE_Z]`) 분기했다. 덕분에 `ScreenReader`(`sr_time`)로 시간 읽기도 붙일 수 있게 됐다(15절).
- **배경 지붕 깃발 제거 + 통일 도착 깃발** — `map_forest.png`·`map_snow.png`(및 설정용 `icon_map_forest.png`·`icon_map_snow.png`)의 건물 지붕에 그려져 있던 정적 깃발을 제거했다(나머지 4개 맵 `beach`·`desert`·`space`·`blossom`에는 원래 깃발이 없어 그대로). 대신 모든 6개 맵 공통의 도착 깃발을 100% 도착 지점 문/입구 바로 옆 `(331, 196, 28 × 36)`(깃대 밑 `(338, 230)`)에 두고, **0~99%는 회색 `flag_off`, 100% 달성 시 빨간 `flag_on` + 폭죽**으로 통일했다. 도착지 불빛도 깃발 바로 위 `(338, 168)`로 옮겼다.
- `versionCode 2 → 3`, `versionName 0.1.1 → 0.1.2`.

### v1.2 변경 사항 (2026-12-23)

워치7 실기기 스크린샷 피드백("캐릭터가 메인루트를 벗어나 있어")을 반영해 경로·깃발·천체 좌표를 고쳤다.

- **캐릭터 경로·체크포인트 깃발을 실제 흙길 위로** — v1.1 경로(`(86,360)` → `(344,186)`)는 `map_forest.png`의 실제 S자 흙길 중심선보다 왼쪽 풀밭/개울 쪽에 있어서 캐릭터와 깃발 3개가 길을 벗어나 보였다. v1.2는 `map_forest.png` 흙길 픽셀을 직접 측정해 0%를 하단 HUD 바로 위 흙길 `(203,350)`, 100%를 통나무집 문 앞 `(318,231)`에 두었다(8절 표·수식 갱신). 체크포인트 깃발 3개는 깃대 밑이 25%·50%·75% 흙길 지점에 바로 서도록 옮겼다.
- **해·달 궤도 이동** — 낮 태양이 `(338,86)`에 고정되어 08:16에 집 지붕의 빨간 깃발과 겹쳤다. 태양(05:30~19:30)과 달(19:30~05:30)은 시간에 따라 하늘 안전 영역(위쪽 띠 + 왼쪽 띠)을 지나는 궤도(`SUN_ORBIT`·`MOON_ORBIT`)로 움직인다. 시계 숫자(`08:16` 등)·날짜·지붕 깃발·다른 맵 건물 실루엣과 겹치지 않는다(5절 갱신).
- `aod_path.png` 점선 길과 `preview.png`, 가이드 이미지도 새 경로 좌표로 다시 그렸다.

### v1.1 변경 사항 (2026-12-22)

확정 시안 **v4**(`design/concepts/forest_mockup_v4.png`, A안)에 맞춰 화면 레이아웃을 다시 설계했다.

- **원형 잘림 수정** — v1.0 좌표는 원형 450 × 450 베젤(중심 225,225 · 반지름 225) 밖으로 나가는 곳이 있었다: 상단 걸음수(`x=62, y=30`), 심박수(`x=292, w=96, y=30`), 하단 진행바(`x=85, y=398, w=280`). v1.1은 3절 표의 모든 HUD·진행바 박스와 화면 고정 요소(천체·깃발·폭죽·출발/도착 영역·캐릭터 경로)의 모서리가 베젤 안쪽 **최소 10px 여유(r ≤ 215)** 에 들어오도록 좌표를 다시 잡았다. 가장 타이트한 3절 박스는 `heart_rate`(모서리 (365, 384) r=211.9 · 여유 13.15px)이다. 함께 고친 것: 폭죽 `160 × 120 @ (272, 92)` → `112 × 88 @ (292, 110)`, 출발 영역 `x 42~118, y 292~372` → `x 58~128, y 288~356`, 진행바 채움 최대 너비 `276` → `148`.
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
8. v1에는 컴플리케이션 슬롯, 알림 내용 표시, 진동, 별도 컴패니언 앱을 넣지 않는다(v1.6부터 읽지 않은 알림 **개수 말풍선**을 표시하고, v1.8부터 WFF v2 기본 **날씨·온도**를 표시한다).
9. 상단 우측에 날씨 아이콘·온도를 WFF v2 `[WEATHER.*]`로 표시한다(데이터가 없으면 숨김).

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
| 시간 | 105 | 63 | 240 | 84 | 상단 단독 중앙 정렬, 68px, 24시간제 기본, 4방향 그림자 ±2px |
| 날짜 | 105 | 134 | 240 | 34 | 설정에서 켠 경우만 시간 아래 표시, 26px, `date_format` 리소스로 기기 언어 자동 표기(EN `Dec 23, Wed` / KO `12월 23일 (수)`), 4방향 그림자 ±2px |
| AM/PM | 311 | 88 | 44 | 24 | 12시간제일 때만 시간 오른쪽, 16px, 4방향 그림자 ±1px |
| 맵 전경 | 0 | 0 | 450 | 450 | 하늘 부분 투명 |
| 캐릭터 | 동적 | 동적 | 52 | 64 | 발 기준점 좌표 사용 |
| 걸음수 HUD | 85 | 334 | 280 | 40 | 하단 RPG 상태 바 단독 중앙 정렬(v1.7), 신발 아이콘 없음, 26px, (+2,+2) 그림자 1장 |
| 하트 아이콘 | 199 | 174 | 24 | 24 | 날짜 아래 중앙(v1.7), 5구간 색, `show_heart_rate`로 표시. 3자리(100~)는 `(195, 174)` |
| 심박수 HUD | 226 | 167 | 26 | 32 | 하트 오른쪽, 중앙 정렬(v1.7), `72` 또는 `--`, 24px, 4방향 ±2px 그림자 4장. 3자리(100~)는 `(220, 167, 38 × 32)` |
| HUD 배지 필 | 77 | 332 | 296 | 44 | 반투명 다크 필(`#990F172A` 60%) + 테두리(`#66CBD5E1` 1px), 반지름 22, AOD 숨김 |
| 심박수 배지 필 | 191 | 170 | 68 | 30 | v1.7 — 반투명 다크 필(`#990F172A`) + 테두리(`#66CBD5E1` 1px), 반지름 15, AOD 숨김. 3자리(100~)는 `(187, 170, 78 × 30)`. `show_date` OFF면 y가 34px 위(136)로 올라간다 |
| 진행바 배경 | 149 | 382 | 152 | 20 | 둥근 모서리(반지름 10), 검은 테두리 2px |
| 진행바 채움 | 151 | 384 | 동적 | 16 | 최대 너비 148, 둥근 모서리(반지름 8) |
| 신발 아이콘 | 112 | 380 | 24 | 24 | 진행바 좌측 |
| 도착 깃발 아이콘 | 314 | 380 | 24 | 24 | 진행바 우측, 흰 깃발 |
| 진행률 배지 필 | 194 | 406 | 62 | 30 | 반투명 다크 필(`#990F172A` 60%) + 테두리(`#66CBD5E1` 1px), 반지름 12, AOD 숨김 |
| 진행률 텍스트 | 190 | 409 | 70 | 24 | 중앙 정렬, 예: `50%`, 20px, (+1,+1) 그림자 1장 |
| 배터리 `<Arc>` 게이지 | 중심 225,225 | — | 트랙 407 | 트랙 407 | `<Arc>` 중심선 R 203.5·두께 9px(`cap="ROUND"`), ±33°, 테두리 R 204·두께 14px `#960b1020`, 트랙 `#58cbd5e1`, 채움 3단계(≤20 `#F87171` / 21~50 `#FACC15` / 51~100 `#4ADE80`), AOD 숨김 |
| 배터리 % 숫자 | 86 | 66 | 56 | 28 | v1.7 — CENTER, 20px, 21~100% 흰색 `#FFFFFF` · ≤20% `#FF9E9E`, 4방향 ±1px 그림자 `#cc0b1020`, 뒤에 미니 다크 필(반지름 10, `#990F172A` / `#66CBD5E1`, AOD 숨김) |
| 날씨 미니 필 | 308 | 66 | 60 | 28 | v1.8 1안 — 반투명 다크 필(`#990F172A`) + 테두리(`#66CBD5E1` 1px), 반지름 10, AOD 숨김, `[WEATHER.IS_AVAILABLE]`일 때만 |
| 날씨 아이콘 | 311 | 70 | 20 | 20 | v1.8 — 20 × 20(10 × 10 논리 픽셀 × 2), `[WEATHER.CONDITION]` 0~15 + `[WEATHER.IS_DAY]` |
| 날씨 온도 | 333 | 66 | 32 | 28 | v1.8 — CENTER, `%d°`, 20px(4글자 `-10°` 이하·`100°` 이상은 16px), 4방향 ±1px 그림자 `#cc0b1020`, AOD 숨김 |
| 알림 말풍선 | 동적 | 동적 | 28 | 22 | 캐릭터 머리 위 `(FOOT_X − 14, FOOT_Y − 86)`, `[UNREAD_NOTIFICATION_COUNT] > 0`일 때만, 숫자 16px `#12161D` CENTER, 그림자 없음, AOD 숨김 |

> 위 표(v1.8)의 모든 박스는 원형 베젤(중심 225,225 · 반지름 225) 안쪽 **최소 10px 여유(r ≤ 215)** 를 만족한다. 표에서 가장 타이트한 3절 박스는 `shoe_icon`·`finish_flag`(최악 모서리 (112, 404)·(338, 404) · r=211.7 · 여유 13.32px)이고, v1.7 `battery_pct_pill` `(86, 66, 56 × 28)`은 최악 모서리 (86, 66) r=211.2 · 여유 13.81px, v1.8 `weather_pill` `(308, 66, 60 × 28)`은 최악 모서리 (368, 66) r=213.8 · **여유 11.15px**(`weather_temp` 13.15px), `hud_badge_row` 여유 13.56px, `steps` `(85, 334, 280 × 40)`는 최악 모서리 (85, 374) r=204.5 · 여유 20.55px다. 심박수 행은 `hr_badge_wide` 여유 156.99px(날짜 ON) · 127.42px(날짜 OFF)로 여유가 크다. 확대된 시간 박스 `(105, 63, 240 × 84)`는 여유 23.43px, 날짜 `(105, 134, 240 × 34)`는 여유 74.42px, AM/PM `(311, 88, 44 × 24)`는 여유 36px 이상이다. 배터리 게이지는 테두리 바깥 반지름 211(여유 14px), 알림 말풍선은 경로 전 구간 최소 여유 91.40px(100% 지점)다(화면 고정 요소까지 포함하면 `goal_zone` 여유 10.76px). 수학 검증은 `tools/generate_watchface.py`가, 시각 확인은 `design/guides/guide_450x450.png`가 담당한다.

### HUD 표시 규칙

- 걸음수: 하단 RPG 상태 바 단독 중앙 정렬(v1.7). `5,000 / 10,000` 형식이고 천 단위 구분자를 사용한다. 숫자 옆에 신발 아이콘을 두지 않는다(신발 아이콘은 진행바 좌측에만). `hud_badge_row` 필(77~373, 332~376) 안의 `(85, 334, 280 × 40)` 상자에 CENTER 정렬이고, `99,999 / 20,000`(15자, 195px)도 좌우 42.5px 여유로 잘리지 않는다.
- 심박수: 날짜 아래 중앙(v1.7). 하트 아이콘과 24px 숫자를 묶어 가로 중심을 x=225에 맞춘다 — 2자리 이하는 하트 `(199, 174)` + 숫자 `(226, 167, 26 × 32)` + 필 `(191, 170, 68 × 30)`, 3자리(100~)는 하트 `(195, 174)` + 숫자 `(220, 167, 38 × 32)` + 필 `(187, 170, 78 × 30)`. 값이 0이거나 측정 불가이면 `--`(회색 하트). `show_date`가 OFF면 심박수 행 전체가 34px 위로 올라가 시간 아래(필 y 136~166)에 놓인다. 하트 아이콘 불투명 픽셀 중심과 숫자 잉크 중심(y≈184.5)을 맞췄다.
- 시간: 상단 단독 중앙 정렬 `(105, 63, 240 × 84)`, 68px. 기기의 12/24시간 설정(`[IS_24_HOUR_MODE]`)을 따르고, 12시간제일 때만 작은 `AM`/`PM`을 시간 오른쪽 `(311, 88, 44 × 24)`에 표시한다.
- 날짜 기본값은 숨김이다. 켜면 시간 아래 `(105, 134, 240 × 34)`에 26px로 기기 언어에 맞춰 `Dec 23, Wed`(영어) 또는 `12월 23일 (수)`(한국어)를 표시하고, 심박수 행은 그 아래(y 170)로 내려간다. 표시 형식은 `res/values/strings.xml`(영어 기본 `%1$s %2$d, %3$s`)과 `res/values-ko/strings.xml`(한국어 `%1$s %2$d일 (%3$s)`)의 `date_format` 리소스가 정하고, 인자는 `[MONTH_S]`·`[DAY]`·`[DAY_OF_WEEK_S]`를 쓴다.
- HUD 텍스트는 흰 글씨(`#ffffffff`) 뒤에 그림자 `PartText`를 깔아 밝은 하늘·어두운 필 어디서나 읽히게 한다. `<Font>`의 `<Outline>`·`<Shadow>` 자식은 쓰지 않는다(Wear OS 5에서 글자를 가로로 두 번 그리는 버그). 시간·날짜·AM/PM·심박수(±2px)는 `#cc0b1020` 그림자를 4방향에 4장(AM/PM·배터리 %는 ±1px), 걸음수는 `(+2,+2)` 1장, 진행률은 `(+1,+1)` 1장이며 모두 AOD에서 숨긴다.
- 진행바: 좌측 신발 아이콘 `(112, 380, 24 × 24)` + 녹색 채움 + 우측 흰 깃발 아이콘 `(314, 380, 24 × 24)`, 그 아래 중앙에 진행률 `50%` `(190, 409, 70 × 24)` — `hud_badge_pct` 필 중심 (225, 421)에 정중앙.
- 배터리: 상단 외곽 `<Arc>` 게이지(중심 225,225 · ±33°)가 `[BATTERY_PERCENT]`만큼 `#F87171`(≤20%) / `#FACC15`(21~50%) / `#4ADE80`(51~100%)로 차고, 아크 왼쪽 끝 아래 `(86, 66, 56 × 28)` 미니 다크 필 위에 `20px` `84%` 숫자가 놓인다(21~100% 흰색, ≤20%만 밝은 빨강 `#FF9E9E`). AOD에서는 숨긴다.
- 날씨: `[WEATHER.IS_AVAILABLE]`이 참일 때만 상단 오른쪽 `(308, 66, 60 × 28)` 미니 다크 필 위에 `20 × 20` 날씨 아이콘과 `20px` 온도(`12°`, 4글자는 16px)가 놓인다. 데이터가 없으면 필·아이콘·온도가 모두 숨는다. `[WEATHER.IS_ERROR]` 참이어도 `IS_AVAILABLE`이 참인 stale 데이터는 그대로 보여 준다. AOD에서는 숨긴다.
- 알림: `[UNREAD_NOTIFICATION_COUNT] > 0`일 때만 캐릭터 머리 위에 `28 × 22` 노란 픽셀 말풍선이 떠서 `16px` 숫자로 개수를 보여주고, 캐릭터와 같은 꺾은선 경로(`FOOT_X − 14`, `FOOT_Y − 86`)를 0.6초 `EASE_IN_OUT` 15fps로 따라간다. 0개면 완전히 숨는다. AOD에서는 숨긴다.
- HUD 텍스트에는 글자 외곽선(`#ff0b1020`)과 반투명 검은 그림자가 들어간다(위 규칙). WFF `<Font>`의 `<Shadow>`·`<Outline>` 자식은 쓰지 않고 별도 `PartText` 그림자 레이어로 그린다.

### 날씨 아이콘 매핑 (v1.8)

WFF v2 `[WEATHER.CONDITION]` enum 0~15를 빠짐없이 매핑한다. 맑음·구름 조금은 `[WEATHER.IS_DAY]`로 낮/밤 아이콘을 고르고, 나머지는 조건 하나당 아이콘 하나다.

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

- 맵 전경 이미지는 450 × 450 PNG이며 하늘 영역은 투명하게 비운다.
- 길은 모든 맵에서 같은 중심선을 따라 그린다. 길의 재질만 흙길, 모래길, 눈길, 돌길 등으로 바꾼다.
- 도착 건물은 대략 x 318~418, y 132~238 영역 안에 둔다(최악 모서리 (418, 132) r=214.2 · 여유 10.76px).
- 출발 표지판 또는 출발 오브젝트는 대략 x 58~128, y 288~356 영역 안에 둔다(v1.1 원형 안전 보정: v1.0의 x 42~118, y 292~372는 베젤 밖으로 나갔다).
- 체크포인트 깃발 위치는 모든 맵에서 동일하다.
- **배경 맵에 정적 깃발을 그리지 않는다.** 건물 지붕·옥상 등에 깃발을 그려 넣으면 워치페이스의 도착 깃발(0~99% 회색 · 100% 빨강)과 헷갈린다. 도착 깃발은 6개 맵 공통의 WFF 오버레이 `flag_off`/`flag_on` 하나만 둔다.
- 특정 게임, 브랜드, 캐릭터를 연상시키는 로고와 상징을 넣지 않는다.
- AI 생성 시안을 그대로 최종 에셋으로 쓰지 않는다. 레이어를 분리해 오리지널 픽셀 아트로 다시 그린다.

> 저장소의 `design/concepts/maps-1-forest-beach-snow.webp`, `design/concepts/maps-2-desert-space-blossom.webp`는 위 규칙을 위한 **컨셉 시안**이며 최종 에셋이 아니다.

## 5. 하늘 변화

하늘은 맵과 분리된 레이어이다. 맵을 바꿔도 하늘 단계는 유지되고, 시간이 바뀌어도 맵은 유지된다.

| 단계 | 시간 | 하늘 밴드 색상 위→아래 | 장식 (v1.8) |
| --- | --- | --- | --- |
| 새벽 | 05:30~07:29 | `#2E3A67`, `#7A6AAE`, `#E58E7A`, `#F7C98B` | 옅은 별(40%), 구름 |
| 낮 | 07:30~16:29 | `#2F80ED`, `#56CCF2`, `#AEE9FF`, `#E8FBFF` | 구름 |
| 노을 | 16:30~19:29 | `#3B4371`, `#8E5EA2`, `#E86A92`, `#FFB56B` | 없음 |
| 밤 | 19:30~05:29 | `#050816`, `#101A3A`, `#1D2B53`, `#2A3A67` | 별(100%) |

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

- `P`는 0~100 사이의 실수 달성률이다.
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
| 0~99% | 도착 깃발은 건물 앞·길 끝에 회색(`flag_off`)으로 항상 서 있다 |

체크포인트 깃발 중심 좌표는 (256, 303), (305, 278), (297, 243)이다. 깃발 이미지는 28 × 36이며, 중심 좌표에서 너비와 높이의 절반을 빼서 배치한다. 깃대 밑은 각각 25%·50%·75% 흙길 지점 `(249,319)`·`(298,294)`·`(290,259)`에 서고, 깃발은 캐릭터 뒤 레이어에 그려 캐릭터가 앞을 지나간다.

- ~~50% 작은 별~~ · ~~도착지 불빛~~: v1.8에서 제거했다(`flag_50_star`·`arrival_light`·`star.png` 삭제).
- 도착 깃발: `(331, 196)` 28 × 36 — 모든 6개 맵 공통의 100% 문/입구 바로 옆 자리. 깃대 밑은 `(338, 230)`로 100% 발끝 `(318, 231)`과 같은 높이다. 0~99%는 회색 `flag_off`, 100% 이상에서 빨간 `flag_on`으로 바뀌며 폭죽이 터진다.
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

알림 말풍선(v1.6)도 캐릭터와 같은 발 기준점을 따른다.

```
BUBBLE_X = FOOT_X - 14      # 초기값 189 (0% 지점)
BUBBLE_Y = FOOT_Y - 86      # 초기값 264 (0% 지점)
```

진행바 채움 너비는 다음과 같다(v1.1: 진행바 내부 최대 너비 148 = 152 − 2 × 2 테두리).

```
PROGRESS_WIDTH = 148 * P / 100
```

## 9. 심박수 표시

| 심박수 | 하트 색 | 캐릭터 상태 |
| --- | --- | --- |
| 0 또는 측정 불가 | 회색, 숫자 `--` | 걷기 |
| 1~59 | 파랑 | 걷기 |
| 60~99 | 초록 | 걷기 |
| 100~119 | 노랑 | 걷기 |
| 120 이상 | 빨강 | 달리기 |

- 심박수 숫자는 `round([HEART_RATE])`로 표시한다.
- 위치는 날짜 아래 중앙(v1.7): 하트 아이콘 `24 × 24` + 24px 숫자. 날짜 ON이면 하트 `(199, 174)` + 숫자 `(226, 167, 26 × 32)`(3자리는 하트 `(195, 174)` + 숫자 `(220, 167, 38 × 32)`), 뒤에 미니 다크 필(반지름 15). 날짜 OFF이면 `Group name="heart_rate_row"`의 `Transform target="y"`가 -34만큼 올려 시간 바로 아래(y 136~166)에 붙는다. 하트 색만 구간에 따라 바뀌고 숫자는 흰색이다(측정 불가 `--`는 회색 `#ffc7ced8`).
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
6. 도착 깃발(0~99% `flag_off` · 100% 이상 `flag_on`과 폭죽, v1.8: 75% 불빛 없음)
7. AOD 점선 길 (`aod_path`, 앰비언트 전용 — 캐릭터 실루엣 아래에 그리려고 캐릭터 그룹 바로 앞에 둔다)
8. 캐릭터 그림자 + 캐릭터 애니메이션(걷기/달리기/축하) + AOD 정지 실루엣 — 한 `Group name="character"` 안에서 같은 `Transform x/y`를 쓴다
9. HUD 배지 필 (`hud_badge_row`·`hud_badge_pct`, `PartDraw > RoundRectangle` 반투명 다크 필, AOD 숨김)
10. 상단 시간·AM/PM·날짜 (`PartText`, 12/24시간 Condition 분기, `ScreenReader`, 날짜 `Template`은 `date_format` 문자열 리소스로 언어 자동 선택)
11. 하단 RPG 상태 바 — 걸음수 단독 중앙(v1.7)과 날짜 아래 중앙 심박수 행(`Group name="heart_rate_row"` + `Transform target="y"`, 하트 아이콘 + 24px 숫자 + 미니 다크 필)
12. 진행바(신발 아이콘 · 채움 · 도착 깃발 아이콘)와 진행률 텍스트
13. AOD 전용 텍스트 — 시간·진행률 (`Variant mode="AMBIENT"` 트윈)
14. 상단 `<Arc>` 배터리 게이지 (v1.6) — `battery_arc_base`(테두리·트랙) + `battery_pct_pill`(v1.7 % 미니 필) + 3단계 Condition(채움 `<Arc>`·20px % 숫자), AOD 숨김
15. 상단 우측 날씨·온도 (v1.8 1안) — `Condition [WEATHER.IS_AVAILABLE]` 안 `weather_pill`(60×28, r10) + `[WEATHER.CONDITION]` 0~15 아이콘 Condition(낮/밤 `[WEATHER.IS_DAY]`) + 온도 Condition(20px / 4글자 16px, 4방향 ±1px 그림자 4장, `ScreenReader sr_weather`), AOD 숨김
16. 캐릭터 머리 위 알림 말풍선 (v1.6) — `Condition [UNREAD_NOTIFICATION_COUNT] > 0` 안 `Group name="notification_bubble"`, scene 최상단, AOD 숨김

맵 선택은 `ListConfiguration` 구조로 구현한다. 하늘 단계, 체크포인트, 캐릭터 상태, 심박수 색, 12/24시간 분기, 배터리 3단계 색, 알림 유무, 날씨 유무·조건(`[WEATHER.CONDITION]` 0~15)·낮/밤(`[WEATHER.IS_DAY]`)·온도 길이(`<= -10 || >= 100`), `show_date`·`show_heart_rate`의 `== "TRUE"` 분기는 `Condition`으로 구현한다. 캐릭터·알림 말풍선 위치, 진행바 너비, 배터리 채움 각도(`Transform target="endAngle"`)는 `Transform`으로 구현한다. 앰비언트 숨김/표시는 `Variant mode="AMBIENT"`로 한다.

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

| 파일명 | 크기 | 수량 | 비고 |
| --- | --- | --- | --- |
| `map_forest.png` | 450 × 450 | 1 | 하늘 투명 |
| `map_beach.png` | 450 × 450 | 1 | 하늘 투명 |
| `map_snow.png` | 450 × 450 | 1 | 하늘 투명 |
| `map_desert.png` | 450 × 450 | 1 | 하늘 투명 |
| `map_space.png` | 450 × 450 | 1 | 우주 배경 포함 가능 |
| `map_blossom.png` | 450 × 450 | 1 | 하늘 투명 |
| `icon_map_*.png` | 96 × 96 | 6 | 설정 화면용 축소본 |
| `character_walk_0.png`~`_3.png` | 52 × 64 | 4 | 걷기 |
| `character_run_0.png`~`_3.png` | 52 × 64 | 4 | 달리기 |
| `character_celebrate_0.png`~`_3.png` | 52 × 64 | 4 | 축하 |
| `character_idle.png` | 52 × 64 | 1 | 썸네일과 AOD |
| `character_shadow.png` | 44 × 12 | 1 | 반투명 타원 |
| `flag_off.png`, `flag_on.png` | 28 × 36 | 2 | 체크포인트·도착 깃발 |
| `cloud.png` | 72 × 28 | 1 | 낮과 새벽 |
| `stars.png` | 450 × 240 | 1 | 투명 배경 |
| `weather_sunny.png`, `weather_clear_night.png`, `weather_partly_day.png`, `weather_partly_night.png`, `weather_cloudy.png`, `weather_fog.png`, `weather_rain.png`, `weather_snow.png`, `weather_thunderstorm.png`, `weather_windy.png` | 20 × 20 | 10 | v1.8 날씨 아이콘 (10 × 10 논리 픽셀 × 2, 안티앨리어싱 없음, `[WEATHER.CONDITION]` 0~15 + `[WEATHER.IS_DAY]`) |
| `confetti_0.png`~`_5.png` | 112 × 88 | 6 | 목표 달성 (v1.1) |
| `icon_steps.png` | 24 × 24 | 1 | 진행바 좌측 신발 아이콘 (걸음수 숫자 옆에는 두지 않음) |
| `icon_heart_gray.png`, `icon_heart_blue.png`, `icon_heart_green.png`, `icon_heart_yellow.png`, `icon_heart_red.png` | 24 × 24 | 5 | 회색, 파랑, 초록, 노랑, 빨강 |
| `icon_finish_flag.png` | 24 × 24 | 1 | 진행바 우측 흰 도착 깃발 (v1.1) |
| `aod_character.png` | 52 × 64 | 1 | 단색 실루엣 |
| `aod_path.png` | 450 × 450 | 1 | 점선 길과 도착 깃발만 표시 (불투명 픽셀 15% 이하) |
| `bubble_notification.png` | 28 × 22 | 1 | 캐릭터 머리 위 알림 말풍선 (v1.6 — `#12161D` 외곽선 · `#FDE047` 본체 · `#FEF9C3` 하이라이트) |
| `preview.png` | 450 × 450 | 1 | `watch_face_info.xml`·매니페스트 피커 미리보기 |

폰트는 숫자 가독성이 좋은 픽셀 폰트(`res/font/pixel_quest.ttf`, WFF family `pixel_quest`)를 사용한다. GNU Unifont 15.1.01 서브셋(OFL 1.1)으로 ASCII·한글 요일 `월 일 화 수 목 금 토`·`°`(U+00B0)를 담는다(108 글리프, 5,468 bytes). 배포 전에 폰트 라이선스 원문을 확인하고 라이선스 파일을 저장소에 포함한다. 한국어 설정 문자열은 시스템 폰트로 표시해도 된다.

에셋 체크리스트(57 drawables + 1 font = 58종)와 크기·투명 영역·파일명 규칙은 `tools/check_assets.py`로 검사한다.

## 13. AOD(앰비언트 모드)

- 배경은 검은색으로 바꾼다.
- 맵 전경, 하늘, 구름, 폭죽, 애니메이션은 숨긴다.
- 시간, 진행률, 점선 길, 도착 깃발, 정지한 캐릭터 실루엣만 표시한다.
- 캐릭터 위치는 인터랙티브 모드와 같은 좌표를 사용한다(`Group name="character"`의 같은 `Transform x/y` 안에 있는 `aod_character` 실루엣).
- 걸음수와 심박수는 숨긴다(HUD 배지 필도 함께 숨긴다). 진행률 숫자는 유지한다.
- 상단 `<Arc>` 배터리 게이지와 % 숫자·미니 필(v1.6·v1.7), 상단 우측 날씨 필·아이콘·온도(v1.8), 캐릭터 머리 위 알림 말풍선(v1.6), 날짜 아래 심박수 행과 그 미니 필(v1.7)은 `Variant mode="AMBIENT" alpha="0"`으로 숨긴다.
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
- 애니메이션은 6~10fps로 제한한다. 변환 애니메이션은 15fps를 넘기지 않는다.
- 배포 전 WFF validator와 memory footprint evaluator를 모두 통과해야 한다.

## 15. 접근성과 현지화

- 모든 설정 항목에 `screenReaderText`를 지정한다.
- 시간, 걸음수, 심박수, 진행률, 배터리, 날씨에 화면 읽기용 설명을 제공한다. 걸음수·심박수·진행률·시간·배터리·날씨·알림 모두 `ScreenReader` 요소(`sr_time`·`sr_steps`·`sr_heart_rate`·`sr_heart_rate_none`·`sr_progress`·`sr_battery`·`sr_weather`·`sr_notifications`)로 읽는다. v1.3에서 시간을 `DigitalClock`/`TimeText` 대신 `PartText`(12/24시간 Condition 분기)로 바꾸면서 `ScreenReader`를 붙일 수 있게 됐고, v1.8 `sr_weather`는 `[WEATHER.CONDITION_NAME]`과 온도를 인자로 읽는다.
- 색만으로 상태를 구분하지 않는다. 체크포인트는 깃발 색(회색/빨강)으로, 날씨는 아이콘과 온도 숫자를 함께 표시하고, 목표 달성은 폭죽과 100% 숫자를 함께 표시한다.
- 한국어와 영어를 기본 지원한다. 날짜는 `date_format` 문자열 리소스(values/values-ko)와 `[MONTH_S]`·`[DAY_OF_WEEK_S]`의 기기 로케일 표기로 자동 전환된다(영어 `Dec 23, Wed` / 한국어 `12월 23일 (수)`).
- 숫자 천 단위 구분자는 기기 로케일을 따른다.
- 12시간제와 24시간제는 기기 설정을 따른다.

## 16. 라이선스와 배포 조건

- 캐릭터, 맵, 아이콘은 오리지널 에셋으로 제작한다.
- 유명 게임의 캐릭터, 맵, UI, 효과음을 복제하지 않는다.
- 폰트, 아이콘, 라이브러리 라이선스를 저장소의 `LICENSES/` 폴더에 보관한다.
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
  design/
    maps/
    character/
    hud/
    concepts/
      forest_mockup_v4.png       (사용자가 확정한 최종 레이아웃 시안 v4)
    guides/
      guide_450x450.png          (v1.8 좌표 가이드: 원형 베젤·안전 여유 검증)
  docs/
    images/                        README 데모샷(맵 6종 × 하늘 4단계 6장)와 AOD 미리보기
  LICENSES/
    README.md
    OFL-1.1-Unifont.txt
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
- `tools/check_assets.py`는 필수 에셋 존재 여부, 이미지 크기, 투명 영역, 파일명 규칙을 검사한다(1단계처럼 미제작 에셋이 있을 때는 pending 경고, 기존 파일 위반은 오류).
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
| 날짜 표시 켜기 | 시간 아래 `(105, 134, 240 × 34)`에 26px 날짜 표시, 기기 언어에 맞춰 `Dec 23, Wed` / `12월 23일 (수)`, 심박수 행은 그 아래(y 170~200)로 내려가고 겹침 없음 |
| 날짜 표시 끄기(기본) | 날짜가 완전히 숨고, 심박수 행이 34px 위로 올라가 시간 바로 아래(필 y 136~166)에 붙는다 |
| 심박수 100·139 | 노랑·빨강 하트 + 3자리 숫자 넓은 레이아웃(하트 195, 숫자 220), 묶음 중심 x 225 |

### 날씨와 온도 (v1.8)

| 조건 | 기대 결과 |
| --- | --- |
| `[WEATHER.IS_AVAILABLE]` 거짓 (데이터 없음) | 날씨 필·아이콘·온도가 모두 숨는다(Default 없음) |
| `IS_AVAILABLE` 참 + `IS_ERROR` 참 (stale) | 있는 날씨 데이터를 그대로 표시한다 |
| `CONDITION` 1 CLEAR · 8 SUNNY, 낮 | 태양 아이콘 `weather_sunny` + 온도 (예: `12°`) |
| `CONDITION` 1 · 8, 밤 (`IS_DAY` 거짓) | 달+별 아이콘 `weather_clear_night` |
| `CONDITION` 14 PARTLY_CLOUDY, 낮 / 밤 | `weather_partly_day` / `weather_partly_night` |
| `CONDITION` 2 CLOUDY · 0 UNKNOWN_VALUE | 구름 아이콘 `weather_cloudy` |
| `CONDITION` 3 FOG · 13 MIST | 안개 `weather_fog` |
| `CONDITION` 4 HEAVY_RAIN · 6 RAIN · 12 LIGHT_RAIN | 비 `weather_rain` |
| `CONDITION` 5 HEAVY_SNOW · 7 SNOW · 10 SLEET · 11 LIGHT_SNOW | 눈 `weather_snow` |
| `CONDITION` 9 THUNDERSTORM | 번개 `weather_thunderstorm` |
| `CONDITION` 15 WINDY | 바람 `weather_windy` |
| 온도 `12°` · `-9°` · `0°` | 20px `%d°`, 상자 (333, 66, 32 × 28) 안(advance 20~30px) |
| 온도 `-12°` · `-99°` · `100°` | 16px `%d°`(advance 32px) — 32px 상자에 맞춰 잘리지 않는다 |
| 위치 | 필 좌단 308: 시간 흰 글리프 끝 305에서 3px(그림자 307과 겹침 0px) · Arc 캡 아래 5.1px · 베젤 여유 11.15px |
| AOD | 날씨 필·아이콘·온도 모두 숨김 |

### 배터리와 알림 (v1.6)

| 조건 | 기대 결과 |
| --- | --- |
| 배터리 18% | 상단 `<Arc>` 게이지가 18%만큼 `#F87171`로 차고, 왼쪽 미니 필 위 `18%` 숫자는 밝은 빨강 `#FF9E9E` |
| 배터리 40% | 게이지는 `#FACC15`(21~50% 노랑), 미니 필 위 `40%` 숫자는 흰색 `#FFFFFF` |
| 배터리 84% | 게이지는 `#4ADE80`(51~100% 초록), 미니 필 위 `84%` 숫자는 흰색 `#FFFFFF` |
| 배터리 0% | 게이지는 빈 상태(테두리·트랙만), 숫자 `0%`는 `#FF9E9E` |
| 읽지 않은 알림 3개 | 캐릭터 머리 위 노란 말풍선에 `3`, 캐릭터와 함께 이동 |
| 읽지 않은 알림 0개 | 말풍선이 완전히 숨겨짐(흔적 없음) |
| AOD | 배터리 게이지·% 숫자·알림 말풍선 모두 숨김 |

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
- 데이터 소스: <https://developer.android.com/reference/wear-os/wff/common/attributes/source-type>
- 메모리 최적화: <https://developer.android.com/training/wearables/wff/memory-usage>
- 앰비언트 모드: <https://developer.android.com/training/wearables/wff/ambient>
- Wear OS 앱 품질: <https://developer.android.com/docs/quality-guidelines/wear-app-quality>
