# Pixel Quest 워치페이스 제작 사양서

| 항목 | 내용 |
| --- | --- |
| 문서 버전 | 1.1 |
| 작성일 | 2026-12-22 |
| 상태 | 제작 착수 가능 (1단계 가이드·WFF 골격 완료) |
| 플랫폼 | Wear OS, Watch Face Format(WFF) |
| 기준 해상도 | 450 × 450, 원형 디스플레이 |
| 가칭 | Pixel Quest |

> **문서 안내** — 이 문서는 `#mashup-labs` 스레드에 공유된 *Pixel Quest 워치페이스 제작 사양서 v1.0* 전문(1/5~5/5)을 마크다운으로 정리한 정본에, 확정 시안 v4(A안)에 맞춘 v1.1 레이아웃 보정을 반영한 것이다.
> `design/concepts/maps-1-forest-beach-snow.webp`, `maps-2-desert-space-blossom.webp`는 제작 방향을 보여 주는 **컨셉 시안**이며 최종 에셋이 아니다(4절 "AI 생성 시안을 그대로 최종 에셋으로 쓰지 않는다").
> `design/concepts/forest_mockup_v4.png`는 사용자가 확정한 **최종 레이아웃 시안(v4)** 이고, `design/guides/guide_450x450.png`는 v1.1 좌표를 원형 베젤 위에 그린 제작 가이드이다.

### v1.1 변경 사항 (2026-12-22)

확정 시안 **v4**(`design/concepts/forest_mockup_v4.png`, A안)에 맞춰 화면 레이아웃을 다시 설계했다.

- **원형 잘림 수정** — v1.0 좌표는 원형 450 × 450 베젤(중심 225,225 · 반지름 225) 밖으로 나가는 곳이 있었다: 상단 걸음수(`x=62, y=30`), 심박수(`x=292, w=96, y=30`), 하단 진행바(`x=85, y=398, w=280`). v1.1은 3절 표의 모든 HUD·진행바 박스와 화면 고정 요소(천체·깃발·폭죽·출발/도착 영역·캐릭터 경로)의 모서리가 베젤 안쪽 **최소 10px 여유(r ≤ 215)** 에 들어오도록 좌표를 다시 잡았다. 가장 타이트한 3절 박스는 `heart_rate`(모서리 (365, 384) r=211.9 · 여유 13.15px)이다. 함께 고친 것: 폭죽 `160 × 120 @ (272, 92)` → `112 × 88 @ (292, 110)`, 출발 영역 `x 42~118, y 292~372` → `x 58~128, y 288~356`, 진행바 채움 최대 너비 `276` → `148`.
- **A안 하단 게임 HUD** — 상단은 `17:20` 시간 단독 중앙 정렬. 하단 진행바 바로 위 1줄 RPG 상태 바에 좌측 걸음수(`5,000 / 10,000`), 우측 심박수(하트 아이콘 + `72`)를 배치했다.
- **숫자 옆 중복 신발 제거** — 걸음수 숫자 옆 신발 아이콘을 없앴다. 신발 아이콘은 진행바 좌측에 하나만 두고, 진행바 우측에 흰 도착 깃발 아이콘(`icon_finish_flag.png`)을 추가했다.
- 이 좌표는 `tools/generate_watchface.py`(watchface.xml 생성·원형 안전 검증)와 `tools/generate_guide.py`(guide_450x450.png)가 같은 상수로 사용한다.

## 1. 확정된 제품 결정

1. 레트로 픽셀 게임 콘셉트로 제작한다.
2. 맵 테마는 하루 동안 자동으로 바뀌지 않는다.
3. 시간에 따라 하늘색, 태양·달·별만 변한다.
4. 캐릭터는 설정한 목표 걸음수 대비 달성률에 따라 출발지에서 도착지로 이동한다.
5. 설정에서 맵 스킨 6종 중 하나를 고를 수 있다.
6. 설정에서 목표 걸음수를 고를 수 있다. 기본값은 시스템 목표 연동이다.
7. 심박수는 하단 RPG 상태 바 우측에 표시하고, 하트 아이콘의 색으로 구간을 표현한다.
8. v1에는 컴플리케이션 슬롯, 날씨, 알림, 진동, 별도 컴패니언 앱을 넣지 않는다.

### 비목표

- 목표 달성 순간 진동·알림: WFF만으로는 실행 코드가 없어 불가능하므로 v1 범위에서 제외한다.
- 날짜별 연속 달성 기록, 캐릭터 성장, 아이템 수집: 상태 저장이 필요하므로 v1 범위에서 제외한다.
- 실시간 날씨 반영: 데이터와 라이선스 범위가 커지므로 v1 범위에서 제외한다.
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
| 시간 | 105 | 67 | 240 | 76 | 상단 단독 중앙 정렬, 54px, 24시간제 기본 |
| 날짜 | 140 | 130 | 170 | 26 | 설정에서 켠 경우만 시간 아래 표시, 18px |
| AM/PM | 300 | 88 | 44 | 24 | 12시간제일 때만 시간 오른쪽, 16px |
| 맵 전경 | 0 | 0 | 450 | 450 | 하늘 부분 투명 |
| 캐릭터 | 동적 | 동적 | 52 | 64 | 발 기준점 좌표 사용 |
| 걸음수 HUD | 112 | 352 | 170 | 32 | 하단 RPG 상태 바 좌측, 좌측 정렬, 신발 아이콘 없음, 26px |
| 하트 아이콘 | 295 | 350 | 24 | 24 | 5구간 색(회색·파랑·초록·노랑·빨강), `show_heart_rate`로 표시 |
| 심박수 HUD | 321 | 352 | 44 | 32 | 하트 아이콘 오른쪽, 좌측 정렬, `72` 또는 `--`, 26px |
| 진행바 배경 | 149 | 382 | 152 | 20 | 둥근 모서리(반지름 10), 검은 테두리 2px |
| 진행바 채움 | 151 | 384 | 동적 | 16 | 최대 너비 148, 둥근 모서리(반지름 8) |
| 신발 아이콘 | 112 | 380 | 24 | 24 | 진행바 좌측 |
| 도착 깃발 아이콘 | 314 | 380 | 24 | 24 | 진행바 우측, 흰 깃발 |
| 진행률 텍스트 | 190 | 408 | 70 | 24 | 중앙 정렬, 예: `50%`, 20px |

> 위 표(v1.1)의 모든 박스는 원형 베젤(중심 225,225 · 반지름 225) 안쪽 **최소 10px 여유(r ≤ 215)** 를 만족한다. 표에서 가장 타이트한 박스는 `heart_rate`(최악 모서리 (365, 384) · r=211.9 · 여유 13.15px)이다. 수학 검증은 `tools/generate_watchface.py`가, 시각 확인은 `design/guides/guide_450x450.png`가 담당한다.

### HUD 표시 규칙

- 걸음수: 하단 RPG 상태 바 좌측, 좌측 정렬. `5,000 / 10,000` 형식이고 천 단위 구분자를 사용한다. 숫자 옆에 신발 아이콘을 두지 않는다(신발 아이콘은 진행바 좌측에만).
- 심박수: 하단 RPG 상태 바 우측, 좌측 정렬. 하트 아이콘 `(295, 350, 24 × 24)` 오른쪽 `(321, 352, 44 × 32)`에 `72` 형식으로 표시하고, 값이 0이거나 측정 불가이면 `--`로 표시한다.
- 시간: 상단 단독 중앙 정렬 `(105, 67, 240 × 76)`. 기기의 12/24시간 설정을 따르고, 12시간제일 때만 작은 `AM`/`PM`을 시간 오른쪽 `(300, 88, 44 × 24)`에 표시한다.
- 날짜 기본값은 숨김이다. 켜면 시간 아래 `(140, 130, 170 × 26)`에 `12월 22일 화`처럼 짧게 표시한다.
- 진행바: 좌측 신발 아이콘 `(112, 380, 24 × 24)` + 녹색 채움 + 우측 흰 깃발 아이콘 `(314, 380, 24 × 24)`, 그 아래 중앙에 진행률 `50%` `(190, 408, 70 × 24)`.
- HUD 텍스트에는 어두운 외곽선 또는 반투명 검은 그림자(`#CC000000`, 2px 오프셋)를 넣어 밝은 하늘에서도 읽히게 한다.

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
- 특정 게임, 브랜드, 캐릭터를 연상시키는 로고와 상징을 넣지 않는다.
- AI 생성 시안을 그대로 최종 에셋으로 쓰지 않는다. 레이어를 분리해 오리지널 픽셀 아트로 다시 그린다.

> 저장소의 `design/concepts/maps-1-forest-beach-snow.webp`, `design/concepts/maps-2-desert-space-blossom.webp`는 위 규칙을 위한 **컨셉 시안**이며 최종 에셋이 아니다.

## 5. 하늘 변화

하늘은 맵과 분리된 레이어이다. 맵을 바꿔도 하늘 단계는 유지되고, 시간이 바뀌어도 맵은 유지된다.

| 단계 | 시간 | 하늘 밴드 색상 위→아래 | 천체 |
| --- | --- | --- | --- |
| 새벽 | 05:30~07:29 | `#2E3A67`, `#7A6AAE`, `#E58E7A`, `#F7C98B` | 낮은 태양, 옅은 별 |
| 낮 | 07:30~16:29 | `#2F80ED`, `#56CCF2`, `#AEE9FF`, `#E8FBFF` | 높은 태양, 구름 |
| 노을 | 16:30~19:29 | `#3B4371`, `#8E5EA2`, `#E86A92`, `#FFB56B` | 낮은 태양 |
| 밤 | 19:30~05:29 | `#050816`, `#101A3A`, `#1D2B53`, `#2A3A67` | 달, 별 |

### 하늘 구현 규칙

- 하늘은 4개의 가로 밴드로 그려 픽셀 게임 느낌을 유지한다. 부드러운 그라데이션은 쓰지 않는다.
- 각 밴드 높이는 위에서부터 70, 60, 55, 55로 하고, y 240 아래는 맵 전경이 덮는다.
- 태양과 달은 36 × 36 픽셀 아이콘을 사용한다.
  - 새벽 태양 중심: (92, 150)
  - 낮 태양 중심: (356, 104)
  - 노을 태양 중심: (104, 158)
  - 밤 달 중심: (356, 104)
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
| 50% 이상 | 두 번째 깃발이 색상으로 바뀌고 작은 별 표시 |
| 75% 이상 | 세 번째 깃발이 색상으로 바뀌고 도착지 불빛 표시 |
| 100% 이상 | 도착 깃발, 폭죽, 축하 애니메이션 표시 |

체크포인트 깃발 중심 좌표는 (170, 315), (225, 266), (278, 224)이다. 깃발 이미지는 28 × 36이며, 중심 좌표에서 너비와 높이의 절반을 빼서 배치한다.

- 50% 작은 별: `(226, 238)` 20 × 20 (`star.png`).
- 도착지 불빛: `(360, 150)` 20 × 20 (`star.png`), 75% 이상에서 표시.
- 도착 깃발: `(368, 104)` 28 × 36 (`flag_on.png`), 100% 이상에서 표시.

## 8. 캐릭터 경로

캐릭터의 발 기준점은 아래 좌표를 10% 단위로 연결한 꺾은선 경로를 따른다. 모든 맵의 길 중심선은 이 좌표를 지나야 한다.

| 달성률 | 발 기준점 x | 발 기준점 y |
| --- | --- | --- |
| 0% | 86 | 360 |
| 10% | 122 | 344 |
| 20% | 156 | 326 |
| 30% | 184 | 304 |
| 40% | 208 | 284 |
| 50% | 225 | 266 |
| 60% | 244 | 248 |
| 70% | 266 | 232 |
| 80% | 290 | 216 |
| 90% | 316 | 200 |
| 100% | 344 | 186 |

구간 안에서는 선형 보간한다.

```
FOOT_X =
  P < 10 ? 86 + 3.6 * P :
  P < 20 ? 122 + 3.4 * (P - 10) :
  P < 30 ? 156 + 2.8 * (P - 20) :
  P < 40 ? 184 + 2.4 * (P - 30) :
  P < 50 ? 208 + 1.7 * (P - 40) :
  P < 60 ? 225 + 1.9 * (P - 50) :
  P < 70 ? 244 + 2.2 * (P - 60) :
  P < 80 ? 266 + 2.4 * (P - 70) :
  P < 90 ? 290 + 2.6 * (P - 80) :
  316 + 2.8 * (P - 90)

FOOT_Y =
  P < 10 ? 360 - 1.6 * P :
  P < 20 ? 344 - 1.8 * (P - 10) :
  P < 30 ? 326 - 2.2 * (P - 20) :
  P < 40 ? 304 - 2.0 * (P - 30) :
  P < 50 ? 284 - 1.8 * (P - 40) :
  P < 60 ? 266 - 1.8 * (P - 50) :
  P < 70 ? 248 - 1.6 * (P - 60) :
  P < 80 ? 232 - 1.6 * (P - 70) :
  P < 90 ? 216 - 1.6 * (P - 80) :
  200 - 1.4 * (P - 90)

CHARACTER_X = FOOT_X - 26
CHARACTER_Y = FOOT_Y - 64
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
- 위치는 하단 RPG 상태 바 우측: 하트 아이콘 `(295, 350, 24 × 24)` + 숫자 박스 `(321, 352, 44 × 32)`. 하트 색만 구간에 따라 바뀌고 숫자는 흰색이다(측정 불가 `--`는 회색).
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

## 11. 레이어 구조

`Scene` 안의 그리기 순서는 아래에서 위 순서로 고정한다(v1.1 생성 파일 `app/src/main/res/raw/watchface.xml` 기준).

1. 검은 배경 (`Scene backgroundColor`)
2. 하늘 밴드 4단계 (시간 조건 · 우주 맵은 맵 이미지의 우주 배경이 덮는다)
3. 별, 구름, 태양, 달 (시간 조건)
4. 선택된 맵 전경 (`ListConfiguration id="map"`)
5. 체크포인트 깃발 3개 (25% / 50% + 별 / 75% 조건, 미달성은 `flag_off`)
6. 도착지 불빛(75% 이상), 도착 깃발과 폭죽(100% 이상)
7. AOD 점선 길 (`aod_path`, 앰비언트 전용 — 캐릭터 실루엣 아래에 그리려고 캐릭터 그룹 바로 앞에 둔다)
8. 캐릭터 그림자 + 캐릭터 애니메이션(걷기/달리기/축하) + AOD 정지 실루엣 — 한 `Group name="character"` 안에서 같은 `Transform x/y`를 쓴다
9. HUD 배경 그림자 (시간·날짜·걸음수·심박수·진행률 텍스트의 2px 반투명 검은 그림자 `#CC000000`)
10. 상단 시간·AM/PM·날짜
11. 하단 RPG 상태 바 — 걸음수(좌) / 하트 아이콘·심박수(우)
12. 진행바(신발 아이콘 · 채움 · 도착 깃발 아이콘)와 진행률 텍스트
13. AOD 전용 텍스트 — 시간·진행률 (`Variant mode="AMBIENT"` 트윈)

맵 선택은 `ListConfiguration` 구조로 구현한다. 하늘 단계, 체크포인트, 캐릭터 상태, 심박수 색은 `Condition`으로 구현한다. 캐릭터 위치와 진행바 너비는 `Transform`으로 구현한다. 앰비언트 숨김/표시는 `Variant mode="AMBIENT"`로 한다.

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
| `flag_off.png`, `flag_on.png` | 28 × 36 | 2 | 체크포인트 |
| `star.png` | 20 × 20 | 1 | 체크포인트와 축하 |
| `sun.png`, `moon.png` | 36 × 36 | 2 | 천체 |
| `cloud.png` | 72 × 28 | 1 | 낮과 새벽 |
| `stars.png` | 450 × 240 | 1 | 투명 배경 |
| `confetti_0.png`~`_5.png` | 112 × 88 | 6 | 목표 달성 (v1.1) |
| `icon_steps.png` | 24 × 24 | 1 | 진행바 좌측 신발 아이콘 (걸음수 숫자 옆에는 두지 않음) |
| `icon_heart_gray.png`, `icon_heart_blue.png`, `icon_heart_green.png`, `icon_heart_yellow.png`, `icon_heart_red.png` | 24 × 24 | 5 | 회색, 파랑, 초록, 노랑, 빨강 |
| `icon_finish_flag.png` | 24 × 24 | 1 | 진행바 우측 흰 도착 깃발 (v1.1) |
| `aod_character.png` | 52 × 64 | 1 | 단색 실루엣 |
| `aod_path.png` | 450 × 450 | 1 | 점선 길과 도착 깃발만 표시 (불투명 픽셀 15% 이하) |
| `preview.png` | 450 × 450 | 1 | `watch_face_info.xml`·매니페스트 피커 미리보기 |

폰트는 숫자 가독성이 좋은 픽셀 폰트(`res/font/pixel_quest.ttf`, WFF family `pixel_quest`)를 사용한다. 배포 전에 폰트 라이선스 원문을 확인하고 라이선스 파일을 저장소에 포함한다. 한국어 설정 문자열은 시스템 폰트로 표시해도 된다.

에셋 체크리스트와 크기·투명 영역·파일명 규칙은 `tools/check_assets.py`로 검사한다.

## 13. AOD(앰비언트 모드)

- 배경은 검은색으로 바꾼다.
- 맵 전경, 하늘, 구름, 폭죽, 애니메이션은 숨긴다.
- 시간, 진행률, 점선 길, 도착 깃발, 정지한 캐릭터 실루엣만 표시한다.
- 캐릭터 위치는 인터랙티브 모드와 같은 좌표를 사용한다(`Group name="character"`의 같은 `Transform x/y` 안에 있는 `aod_character` 실루엣).
- 걸음수와 심박수는 숨긴다. 진행률 숫자는 유지한다.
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
- 시간, 걸음수, 심박수, 진행률에 화면 읽기용 설명을 제공한다. 걸음수·심박수·진행률은 `ScreenReader` 요소(`sr_steps`·`sr_heart_rate`·`sr_heart_rate_none`·`sr_progress`), 시간은 시스템 `DigitalClock`/`TimeText`가 그대로 읽는다(WFF v2 XSD에서 `AnalogClock`·`DigitalClock`에는 `ScreenReader` 자식이 없다).
- 색만으로 상태를 구분하지 않는다. 체크포인트는 깃발 색과 별 표시를 함께 사용하고, 목표 달성은 폭죽과 100% 숫자를 함께 표시한다.
- 한국어와 영어를 기본 지원한다.
- 숫자 천 단위 구분자는 기기 로케일을 따른다.
- 12시간제와 24시간제는 기기 설정을 따른다.

## 16. 라이선스와 배포 조건

- 캐릭터, 맵, 아이콘은 오리지널 에셋으로 제작한다.
- 유명 게임의 캐릭터, 맵, UI, 효과음을 복제하지 않는다.
- 폰트, 아이콘, 라이브러리 라이선스를 저장소의 `LICENSES/` 폴더에 보관한다.
- Android, Wear OS, Galaxy Watch 로고를 스토어 이미지와 설명에 무단으로 사용하지 않는다.
- 앱 이름에 특정 게임명을 넣지 않는다. `Pixel Quest`는 가칭이며 배포 전 상표 검색을 한다.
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
      guide_450x450.png          (v1.1 좌표 가이드: 원형 베젤·안전 여유 검증)
  LICENSES/
  README.md
  SPEC.md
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
| 05:29 | 밤 하늘, 달과 별 |
| 05:30 | 새벽 하늘, 낮은 태양 |
| 07:29 | 새벽 하늘 유지 |
| 07:30 | 낮 하늘, 높은 태양과 구름 |
| 16:29 | 낮 하늘 유지 |
| 16:30 | 노을 하늘 |
| 19:29 | 노을 하늘 유지 |
| 19:30 | 밤 하늘 |
| 00:00 | 밤 하늘, 걸음수 초기화 후 출발지 |

### 걸음수와 목표

| 조건 | 기대 결과 |
| --- | --- |
| 0보 | 캐릭터 출발지, 진행률 0% |
| 목표의 25% | 첫 깃발 활성화 |
| 목표의 50% | 캐릭터가 경로 중간점, 진행바 절반 |
| 목표의 75% | 세 번째 깃발과 도착지 불빛 활성화 |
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
| 심박수 표시 끄기 | 하트 아이콘·심박수 숫자 숨김, 걸음수·진행바 유지 |
| 날짜 표시 켜기 | 시간 아래 `(140, 130)` 날짜 표시, 시간·상태 바와 겹침 없음 |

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
- 동적 외형과 Transform: <https://developer.android.com/training/wearables/wff/transform>
- 데이터 소스: <https://developer.android.com/reference/wear-os/wff/common/attributes/source-type>
- 메모리 최적화: <https://developer.android.com/training/wearables/wff/memory-usage>
- 앰비언트 모드: <https://developer.android.com/training/wearables/wff/ambient>
- Wear OS 앱 품질: <https://developer.android.com/docs/quality-guidelines/wear-app-quality>
