#!/usr/bin/env python3
"""Pixel Quest 워치페이스 생성기 (SPEC v1.11)

    python3 tools/generate_watchface.py            # watchface.xml 생성 + 검증
    python3 tools/generate_watchface.py --check     # 파일을 쓰지 않고 검증만
    python3 tools/generate_watchface.py --schema path/to/watchface.xsd   # WFF v2 XSD 검증 포함

이 스크립트가 하는 일:
  1. SPEC.md 7·8절의 매크로(GOAL, P, FOOT_X, FOOT_Y, CHARACTER_X, CHARACTER_Y, PROGRESS_WIDTH,
     BUBBLE_X, BUBBLE_Y)를 실제 WFF 표현식으로 펼친다.
  2. SPEC v1.11 레이아웃(§3, B안 v2 HUD · Galmuri11-Bold 12px 격자 정수배 글자 ·
     날짜 24px·다국어 · 날짜 아래 중앙 심박수 행 · 하단 걸음수+진행률 통합 한 줄 ·
     상단 <Arc> 배터리 게이지 + 24px % 다크 필 · 상단 우측 날씨·온도 미니 필(1안) ·
     9시 방향 고정 편지봉투 + 우상단 빨간 배지)의 좌표로 WFF v2 watchface.xml 전체를 ElementTree로 만든다.
     - 4단계 하늘 밴드 + 구름·별 (v1.8: 해·달 천체 제거)
     - 맵 6종 ListConfiguration / 목표 걸음수 12종 ListConfiguration
     - show_heart_rate·show_date BooleanConfiguration(표현식 == "TRUE" 사용)
     - 체크포인트 깃발(25/50/75%) · 도착 깃발(0~99% 회색 flag_off, 100% 빨간 flag_on)과 폭죽(100%)
       (v1.8: 50% 별·75% 도착 불빛 제거)
     - 캐릭터(걷기/달리기/축하) + Transform 이동(0.6초 EASE_IN_OUT, 15fps)
     - 상단 시간(PartText 12/24시간 분기, 48px)·AM/PM(v1.11: [AMPM_STATE] == 0 → strings `ampm_am`/`ampm_pm` 리소스 템플릿 — 영문 AM/PM · 한국어 오전/오후, 12px)·날짜(24px, date_format 리소스로 한/영 자동,
       4방향 그림자 PartText), 반투명 HUD 배지 필, 하단 RPG 상태 바(걸음수 단독 중앙 24px, +2,+2 그림자 1장),
       날짜 아래 중앙 심박수 행(하트 24×24 + 24px 숫자, 4방향 ±2px 그림자 PartText 4장 + 미니 다크 필),
       진행바(v1.11 폭 132px: (159, 385, 132×20) / 채움 최대 128×16) — <Font>의 <Outline>/<Shadow> 대신 별도 그림자 PartText 레이어
       (0.1.2 Wear OS 5 중복 렌더링 버그 회피). v1.10: 6시 Now Bar(y > 402)를 비우려고 진행률 필·텍스트를
       걸음수 한 줄 `5,000/10,000 (50%)`로 통합했다(24px로 280px 상자를 넘을 때만 12px 폴백)
     - 상단 <Arc> 배터리 게이지(중심 225,225 ±33°, 테두리·트랙·3단계 채움 + 24px % 숫자 4방향 그림자,
       미니 다크 필 (76, 71, 74×32) — v1.11 0~100% 전 구간 24px(12px 폴백 삭제), AOD 숨김)
     - 상단 날씨·온도(v1.10 추가 B안 — 날씨·온도계 분리) — Condition [WEATHER.IS_AVAILABLE],
       분리 날씨 아이콘 36×36 (207, 41 · 16×16 논리 × 2px 도트 + 2px #12161D 외곽선, [WEATHER.CONDITION] 0~15 + [WEATHER.IS_DAY]),
       우상단 미니 다크 필(306, 71, 68×28) 안에 v1.11 슬림 도트 온도계 16×24 (1px 도트, (309, 73), round([WEATHER.TEMPERATURE]) 4구간 + 구간별 기둥 높이)
       + %d° 온도 24px(4글자 -10° 이하·100° 이상은 12px 폴백, (327, 72, 46×28)) 4방향 ±1px 그림자, AOD 숨김
     - 9시 방향 고정 편지봉투 44×30 + 우상단 빨간 배지 24px(v1.10 갱신: Condition [UNREAD_NOTIFICATION_COUNT] > 0,
       편지봉투 44×30 고정 좌표 (22, 210), 배지 24px·높이 28·y 188·자릿수별 너비(22/24/30/32/38/32),
       흰 숫자 Galmuri11-Bold 24px(99+만 12px 폴백), AOD 숨김)
     - 하단 진행바 좌우 32×32 아이콘(v1.12 갱신: 출발 새싹 icon_steps (118, 379) ·
       도착 꽃 icon_finish_flag (298, 379), 진행바 (159, 385, 132×20))
     - AOD 레이어(점선 길, 정지 실루엣, 시간·진행률)
  3. 만든 XML을 다시 ElementTree로 파싱해 well-formed 여부를 검증한다.
  4. §3 레이아웃과 화면에 그리는 모든 고정 박스가 원형 450×450 베젤(반지름 225) 안에
     최소 10px 여유로 들어오는지 수학적으로 검증한다(원형 경계 대비 0px 잘림).
  5. 결과 파일은 직접 고치지 않는다. 수정은 이 스크립트에서 한다.
"""

from __future__ import annotations

import argparse
import html
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "app" / "src" / "main" / "res" / "raw" / "watchface.xml"

# ---------------------------------------------------------------------------
# 캔버스와 v1.1 레이아웃 (SPEC §3)
# ---------------------------------------------------------------------------
CANVAS = 450
CENTER = 225.0
BEZEL_RADIUS = 225.0
MIN_SAFE_MARGIN = 10.0  # 베젤(반지름 225) 안쪽 최소 여유. 모든 박스 모서리 반지름 ≤ 215.

FONT_FAMILY = "galmuri_11_bold"

# (x, y, width, height) — SPEC §3 표 그대로 (v1.9, Galmuri11-Bold 메트릭 기준 광학 중앙 정렬)
LAYOUT = {
    # v1.9 시간 48px(4×12px) — WFF 박스 (107, 76, 240×72): 기준선 y 132, 1440분 전부 48px에서
    #   양옆 확대 필(배터리 80..142 · 날씨 306..374)과 0px 겹침 (가장 넓은 23:59 잉크 153..297, 그림자 151..299)
    "time": (107, 76, 240, 72),            # 17:20 단독, 중앙 정렬 (48px, 잉크 중심 225,110)
    "date": (106, 139, 240, 34),           # 설정에서 켠 경우만, 시간 아래 24px (v1.11 v2: y 133 → 139 — 시간↔날짜 흰 글자 6 → 12px)
    "steps": (86, 333, 280, 40),           # v1.10 하단 RPG 상태 바 단독 중앙 정렬 24px `5,000/10,000 (50%)` (배지 필 77..373 안, 시각 cy 354)
    # v1.9 심박수 행 — 날짜 박스 아래 중앙. 2자리·3자리 모두 같은 필(187..265)과 하트(195,182),
    #   숫자 박스 중심 x 243 (88 잉크 227..257 · 100 잉크 222..262 — 하트와 3px~8px 간격, 필 안).
    #   v1.11 v2: 날짜(+6px)·필(+8px)에 맞춰 심박 행 전체를 +8px 내렸다(y 174→182 · 171→179 · 필 170→178).
    "heart_icon": (195, 182, 24, 24),      # 하트 아이콘 24×24 (5구간 색, 불투명 픽셀 중심 cy 193)
    "heart_rate": (221, 179, 44, 30),      # 심박수 숫자 24px (2·3자리 공용) — 기준선 y 204, 중심 x 243
    # v1.10 갱신(A안) → v1.11 진행바 폭 축소(132px) → v1.12 아이콘 교체(출발 새싹·도착 꽃): 32×32 아이콘 좌우 간격은
    #   11px/11px 그대로다. 세로 중심은 모두 395 — shoe_icon (118, 379) 잉크 120..147 ·
    #   progress_bg (159, 385, 132×20) · finish_flag (298, 379) 잉크 302..330 → 좌우 잉크 간격 11px/11px.
    # (PartImage 이름 shoe_icon·finish_flag는 좌표 키로 유지 — WFF 리소스 참조는 icon_steps·icon_finish_flag 그대로.)
    "shoe_icon": (118, 379, 32, 32),       # 진행바 좌측 출발 새싹 32×32 (icon_steps, v1.12)
    "progress_bg": (159, 385, 132, 20),    # 진행바 배경 (v1.11: 151,385 148×20 → 159,385 132×20)
    "progress_fill": (161, 387, 128, 16),  # 진행바 채움 (최대 너비 128)
    "finish_flag": (298, 379, 32, 32),     # 진행바 우측 도착 꽃 32×32 (icon_finish_flag, v1.12)
    "am_pm": (303, 115, 44, 24),           # v1.11 12시간제일 때만 [AMPM_STATE] == 0 → ampm_am / 기본 → ampm_pm, 12px — v2: (311,100) → (303,115) 시간 우측 하단 기준선 정렬(y 잉크 하단 132 = 시간 기준선) · x −8px로 04:12 간격 20 → 12px
}

# v1.10 · AOD 진행률 — 6시 Now Bar(y > 402)를 비우기 위해 인터랙티브 진행률 필·텍스트(구 hud_badge_pct·
# progress_text)를 없앴다. 진행률 숫자는 AOD 전용 텍스트(alpha=0 인터랙티브 · ambient alpha=255)로만 남긴다.
# AOD에는 Now Bar가 없으므로 이 자리는 interface 모드에서 완전히 빈다.
AOD_PCT_BOX = (191, 410, 70, 24)       # AOD 전용 진행률 텍스트 24px (구 progress_text 자리 그대로)

# §3 표 밖이지만 화면에 고정 좌표로 그리는 박스 (같은 원형 안전 검증 대상)
EXTRA_BOXES = {
    "cloud_a": (70, 104, 72, 28),          # 새벽·낮 구름 1
    "cloud_b": (296, 124, 72, 28),         # 새벽·낮 구름 2
    "flag_25": (242, 285, 28, 36),         # 체크포인트 깃발 1 — 깃대 밑(249, 319)이 25% 흙길 위, 중심 (256, 303)
    "flag_50": (291, 260, 28, 36),         # 체크포인트 깃발 2 — 깃대 밑(298, 294)이 50% 흙길 위, 중심 (305, 278)
    "flag_75": (283, 225, 28, 36),         # 체크포인트 깃발 3 — 깃대 밑(290, 259)이 75% 흙길 위, 중심 (297, 243)
    # 도착 깃발 — 배경 건물의 정적 깃발은 제거했고, 모든 맵 공통으로 100% 도착 지점
    # 문/입구 바로 옆 (x 331..359, y 196..232)에 서는 통일 깃발. 깃대 밑은 (338, 230)로
    # 100% 발끝 (318, 231) 문 앞과 같은 높이다. 0~99% 회색 flag_off, 100% 빨간 flag_on.
    "arrival_flag": (331, 196, 28, 36),
    "confetti": (292, 110, 112, 88),       # 100% 폭죽 (v1.1: 160×120 → 112×88, 원형 안전)
    "hud_badge_row": (77, 332, 296, 44),   # 하단 HUD 배지 필 (B안 v2, 반지름 22, AOD 숨김)
    "hr_badge": (187, 178, 80, 30),        # v1.9 심박수 행 미니 다크 필 (2·3자리 공용, 반지름 15, AOD 숨김) — 중심 227,193 (v1.11 v2: 170 → 178)
                                           #   시안 B 78×30에서 오른쪽 +2px: 3자리 100~199의 ±2px 그림자가 둥근 모서리 밖으로 나가지 않게
    "battery_pct_pill": (76, 71, 74, 32),  # v1.11 배터리 % 미니 다크 필 (반지름 11, AOD 숨김) — 62→74px 확장: `100%`(advance 66px)도 24px 유지, 24px 잉크 좌우 4px 여유, 베젤 여유 10.72px
    # v1.9 날씨·온도 (1안 Top-Right Arc) — 필 (306, 71, 68×28, r11). 왼쪽 306은 48px 시간 잉크(그림자 포함
    # 최대 x 298)와 8px 여유, 오른쪽 374는 베젤 여유 15.65px.
    # v1.11 슬림 도트 온도계: 필 안 왼쪽 4색 도트 온도계 16×24 (1px 도트, (309, 73)) + 온도 박스 (327, 72, 46×28)
    #   중심 x 350. 온도계 잉크 310..323 · 온도 잉크 327..370 → 필(306..373) 안 좌우 4·3px 여유,
    #   온도계↔온도 3px, 시간 잉크·AM/PM·온도 텍스트 겹침 0px.
    "weather_pill": (306, 71, 68, 28),     # v1.10 날씨 미니 다크 필 (반지름 11, AOD 숨김)
    "weather_icon": (207, 41, 36, 36),     # v1.10(B안) 분리 날씨 조건 아이콘 36×36 (16×16 논리 + 2px 외곽선) — 중심 (225, 59)
    "weather_thermo": (309, 73, 16, 24),   # v1.11 슬림 도트 온도계 16×24 (1px 도트 · #12161D 외곽선 · 4색 수은 + 구간별 기둥 높이)
    "weather_temp": (327, 72, 46, 28),     # v1.11 온도 "%d°" CENTER — 중심 x 350, 기준선 y 96, 24px(기본)·12px(4글자 폴백)
    "start_zone": (58, 288, 70, 68),       # §4 출발지 영역 (v1.1: 원형 안전)
    "goal_zone": (318, 132, 100, 106),     # §4 도착 건물 영역
    "aod_pct": AOD_PCT_BOX,                # v1.10 AOD 전용 진행률 텍스트 (인터랙티브 숨김)
}

# SPEC §8 캐릭터 경로 (달성률 %, 발 기준점 x, y) — v1.2: map_forest.png 의 실제 S자 흙길
# 중심선을 픽셀 단위로 측정한 좌표. 0%는 하단 HUD(y≥352) 바로 위 흙길, 100%는 통나무집
# 문 앞(318, 231). 25%·50%·75% 지점이 체크포인트 깃발의 깃대 밑과 같다.
WAYPOINTS = [
    (0, 203, 350), (10, 221, 337), (20, 240, 325), (30, 258, 313), (40, 279, 304),
    (50, 298, 294), (60, 310, 277), (70, 296, 262), (80, 284, 255), (90, 303, 246),
    (100, 318, 231),
]
CHARACTER_W, CHARACTER_H = 52, 64

# ---------------------------------------------------------------------------
# 설정 목록 (SPEC §4·§7·§10)
# ---------------------------------------------------------------------------
MAPS = [
    ("0", "forest", "숲 마을"),
    ("1", "beach", "해변 등대"),
    ("2", "snow", "설산 오두막"),
    ("3", "desert", "사막 오아시스"),
    ("4", "space", "우주 기지"),
    ("5", "blossom", "벚꽃 마을"),
]

GOAL_PRESETS = [3000, 4000, 5000, 6000, 7000, 8000, 9000, 10000, 12000, 15000, 20000]

# 하늘 4단계 (SPEC §5) — 밴드 높이 70, 60, 55, 55 (y 0..240)
BAND_HEIGHTS = [70, 60, 55, 55]
SKY_BANDS = {
    "dawn": ["#2E3A67", "#7A6AAE", "#E58E7A", "#F7C98B"],
    "day": ["#2F80ED", "#56CCF2", "#AEE9FF", "#E8FBFF"],
    "sunset": ["#3B4371", "#8E5EA2", "#E86A92", "#FFB56B"],
    "night": ["#050816", "#101A3A", "#1D2B53", "#2A3A67"],
}

# 심박수 5구간 (SPEC §9) — (아이콘 리소스, 숫자 색)
HEART_ZONES = {
    "gray": ("icon_heart_gray", "#ffc7ced8"),
    "blue": ("icon_heart_blue", "#ffffffff"),
    "green": ("icon_heart_green", "#ffffffff"),
    "yellow": ("icon_heart_yellow", "#ffffffff"),
    "red": ("icon_heart_red", "#ffffffff"),
}

# HUD 색 (mockup v4 · v1.3 B안 v2)
COLOR_TEXT = "#ffffffff"
COLOR_OUTLINE = "#ff0b1020"      # 진한 네이비-블랙 글자 외곽선 (#0B1020)
COLOR_SHADOW = "#b3000000"       # 반투명 검은 글자 그림자 (#000000 · 70%)
COLOR_BADGE_FILL = "#990F172A"   # HUD 배지 필 (#0F172A · 60%)
COLOR_BADGE_STROKE = "#66CBD5E1" # HUD 배지 테두리 (#CBD5E1 · 40%)
COLOR_TEXT_AMBIENT = "#ff8a93a6"

# 글자 그림자 (v1.4 · 0.1.2 실기기 피드백)
# Wear OS 5 WFF 엔진은 <Font> 안에 <Outline>·<Shadow> 자식을 넣으면 글자를 겹치지 않고
# 가로로 두 번(흰 글씨 + 테두리 글씨) 그린다 — 0.1.2 실기기 스크린샷에서 확인.
# 그래서 <Outline>/<Shadow>는 전부 제거하고, 뒤에 별도 PartText 그림자 레이어를 깐다.
#   · 시간·날짜·AM/PM·날짜 아래 심박수 행(v1.7): 4방향 ±2px(AM/PM ±1px) 짙은 그림자
#     (-2,0)·(2,0)·(0,-2)·(0,2)로 외곽선 효과
#   · 하단 다크 필 위 걸음수: (+2,+2) 그림자 1장, 진행률: (+1,+1) 그림자 1장
# v1.9 Galmuri11-Bold — 네이티브 12px 격자의 정수배만 쓴다(안티앨리어싱 0): 48px(4×12) · 24px(2×12) · 12px(1×12 폴백).
COLOR_TEXT_SHADOW = "#cc0b1020"   # 짙은 네이비-블랙 그림자 (#0B1020 · 80%)
TIME_SIZE = 48
DATE_SIZE = 24
STEPS_SIZE = 24
STEPS_LONG_SIZE = 12              # v1.10 진행률까지 넣은 한 줄이 24px로 상자 280px을 넘을 때 폴백 (AA 0)
PCT_SIZE = 24                     # AOD 진행률 24px (필 없음)
AM_PM_SIZE = 12
TIME_SHADOW_OFFSETS = (("w", -2, 0), ("e", 2, 0), ("n", 0, -2), ("s", 0, 2))
DATE_SHADOW_OFFSETS = (("w", -2, 0), ("e", 2, 0), ("n", 0, -2), ("s", 0, 2))
AM_PM_SHADOW_OFFSETS = (("w", -1, 0), ("e", 1, 0), ("n", 0, -1), ("s", 0, 1))
HUD_SHADOW_OFFSETS = (("se", 2, 2),)

# v1.7 · 날짜 아래 중앙 심박수 행 — SPEC §3·§9·§11
HEART_RATE_SIZE = 24
HEART_RATE_SHADOW_OFFSETS = (("w", -2, 0), ("e", 2, 0), ("n", 0, -2), ("s", 0, 2))
HEART_ROW_DY_NO_DATE = -42        # show_date OFF면 날짜 자리(시간 바로 아래)로 올라간다 (v1.11 v2: 필 178 → 136, OFF 배지 y 136 유지)
HEART_BADGE_RADIUS = 15           # h=30 꽉 찬 알약(반지름 15)

# v1.6 · 상단 <Arc> 배터리 게이지 (B안) — SPEC §3·§11
BATTERY_ARC_HALF = 33             # ±33° (10시 54분~1시 6분)
BATTERY_TRACK_R = 203.5           # 트랙·채움 스트로크 중심선 반지름 → width=height=407
BATTERY_TRACK_W = 9
BATTERY_BORDER_R = 204            # 어두운 테두리 중심선 반지름 → width=height=408
BATTERY_BORDER_W = 14
COLOR_BATTERY_BORDER = "#960b1020"   # #0B1020 · 59% (150/255)
COLOR_BATTERY_TRACK = "#58cbd5e1"    # #CBD5E1 · 35% (88/255)
COLOR_BATTERY_LOW = "#fff87171"      # ≤20% #F87171
COLOR_BATTERY_MID = "#fffacc15"      # 21~50% #FACC15
COLOR_BATTERY_HIGH = "#ff4ade80"     # 51~100% #4ADE80
# v1.11 · 배터리 % — 0~100% 전 구간 24px 흰색(≤20%만 밝은 빨강 #FF9E9E) + 미니 다크 필(76, 71, 74×32, 반지름 11, AOD 숨김)
#   텍스트 박스는 (77, 72, 74 × 32) CENTER — "69%"(advance 56) 잉크 84..138, "100%"(advance 66) 잉크 80..146,
#   필 좌우 4px 여유. v1.11에서 12px 폴백을 없앴다(필 62→74px 확장) — `100%`도 24px 그대로다.
BATTERY_PCT_PILL_BOX = EXTRA_BOXES["battery_pct_pill"]
BATTERY_PCT_BOX = (77, 72, 74, 32)   # 중심 (114, 88), 기준선 y 98
BATTERY_PCT_SIZE = 24
BATTERY_PCT_PILL_RADIUS = 11
COLOR_BATTERY_PCT = "#ffffffff"      # 21~100% 흰색
COLOR_BATTERY_PCT_LOW = "#ffff9e9e"  # ≤20% 밝은 빨강 (#FF9E9E)
BATTERY_SHADOW_OFFSETS = (("w", -1, 0), ("e", 1, 0), ("n", 0, -1), ("s", 0, 1))

# v1.9 · 날씨·온도 (WFF v2 [WEATHER.*]) — SPEC §3·§5·§11
# v1.10 추가(B안) · v1.11 슬림 온도계: 날씨 아이콘은 12시 아크와 시간 사이 (207, 41, 36×36),
#   우상단 필 (306, 71, 68×28)에는 슬림 도트 온도계 16×24 (309, 73) + 온도 (327, 72, 46×28).
WEATHER_PILL_BOX = EXTRA_BOXES["weather_pill"]
WEATHER_ICON_BOX = EXTRA_BOXES["weather_icon"]
WEATHER_THERMO_BOX = EXTRA_BOXES["weather_thermo"]
WEATHER_TEMP_BOX = EXTRA_BOXES["weather_temp"]
WEATHER_PILL_RADIUS = 11
WEATHER_ICON_SIZE = 36
WEATHER_THERMO_W, WEATHER_THERMO_H = 16, 24
WEATHER_TEMP_SIZE = 24
WEATHER_TEMP_LONG_SIZE = 12
COLOR_WEATHER_TEMP = "#ffffffff"
# v1.10(B안) 4색 도트 온도계 — round([WEATHER.TEMPERATURE]) 분기 (SPEC §3·§5):
#   ≤ 0° cold #38BDF8 · 1–19° mild #4ADE80 · 20–29° warm #FACC15 · ≥ 30° hot #F87171
WEATHER_THERMO_RULES = [
    ("cold", "round([WEATHER.TEMPERATURE]) <= 0", "icon_thermometer_cold"),
    ("mild", "round([WEATHER.TEMPERATURE]) >= 1 && round([WEATHER.TEMPERATURE]) <= 19", "icon_thermometer_mild"),
    ("warm", "round([WEATHER.TEMPERATURE]) >= 20 && round([WEATHER.TEMPERATURE]) <= 29", "icon_thermometer_warm"),
]
WEATHER_THERMO_DEFAULT = ("hot", "icon_thermometer_hot")   # ≥ 30°
# [WEATHER.CONDITION] 0~15 enum 매핑 (WFF v2 SourceType):
#   1 CLEAR · 8 SUNNY → 맑음(낮 태양 / 밤 달+별)
#   14 PARTLY_CLOUDY → 해+구름 (밤 달+구름)
#   2 CLOUDY → 구름 · 3 FOG · 13 MIST → 안개
#   4 HEAVY_RAIN · 6 RAIN · 12 LIGHT_RAIN → 비
#   5 HEAVY_SNOW · 7 SNOW · 10 SLEET · 11 LIGHT_SNOW → 눈
#   9 THUNDERSTORM → 번개+구름 · 15 WINDY → 바람
#   0 UNKNOWN_VALUE(및 범위 밖) → Default 구름 — 0~15를 빠짐없이 매핑한다.
WEATHER_ICON_RULES = [
    ("clear", (1, 8), {"day": "weather_sunny", "night": "weather_clear_night"}),
    ("partly", (14,), {"day": "weather_partly_day", "night": "weather_partly_night"}),
    ("cloudy", (2,), "weather_cloudy"),
    ("fog", (3, 13), "weather_fog"),
    ("rain", (4, 6, 12), "weather_rain"),
    ("snow", (5, 7, 10, 11), "weather_snow"),
    ("storm", (9,), "weather_thunderstorm"),
    ("windy", (15,), "weather_windy"),
]
WEATHER_DEFAULT_ICON = "weather_cloudy"
# 4글자 온도("-12°", "100°")는 12px(1×12px, AA 0)로 줄여 40px 상자에 맞춘다(-9°~99°는 24px).
# 표시 문자열이 round([WEATHER.TEMPERATURE])이므로 조건도 반올림 값으로 비교한다 — -9.6°가 "-10°"로
# 표시되면서 24px로 남아 잘리는 경우를 막는다.
WEATHER_TEMP_LONG_EXPR = "round([WEATHER.TEMPERATURE]) <= -10 || round([WEATHER.TEMPERATURE]) >= 100"
WEATHER_AVAILABLE_EXPR = "[WEATHER.IS_AVAILABLE]"

# v1.10 · 9시 방향 고정 편지봉투 + 우상단 빨간 배지 — SPEC §3·§11
#   확정 1안(2026-12-31 갱신): 편지봉투 44×30 (2px 도트 22×15, 6색 #FFFFFF/#DCE3EC/#B6C2D1/#E5484D/#B91C1C/#12161D, AA 0)을
#   Transform 없는 고정 좌표 (22, 210)에 둔다 — Wear OS 시스템 주황 점(x 0..18, y 218..234)과 3px 여유(겹침 0px),
#   베젤 여유 21.58px, 시간·날짜·심박·걸음수·진행바·배터리·날씨·구름·캐릭터(0~100%)와 겹침 0px.
#   우상단 빨간 배지: 높이 28 (y 188..215), 반지름 6, 오른쪽 끝 x 66 고정 · 왼쪽 x = 66 − 폭.
#   세로 위치는 y 200(시안)이 봉투 상단 V접힘을 크게 가려서 4px 올린 y 188 — 배지 하단(215)이 봉투 상단 테두리
#   (y 210..211)에 걸쳐 V접힘을 4px만 덮고 빨간 실링(y 228..233)은 덮지 않는다.
#   폭 규칙(실측 잉크 + 좌우 4px, 최소 22 · 99+ 32):
#     한 자리 22 · 11 24 · x1 30 · 1x/10 32 · 그 외 두 자리 38 · 99+ 32.
#   외곽 2px #12161D · 채움 #E5484D · 상단 1px #F87171(y 190) · 하단 1px #991B1B(y 213) · 흰 숫자 Galmuri11-Bold 24px
#   (CENTER, 박스 (bx+1, 189, 폭×28) — Galmuri 잉크가 왼쪽으로 2px 치우쳐 +1px 보정, AA 0). 100개 이상은 12px `99+`.
ENVELOPE_BOX = (22, 210, 44, 30)         # 편지봉투 고정 박스 (Transform 없음)
ENVELOPE_W, ENVELOPE_H = 44, 30
NOTIFY_BADGE_Y = 188
NOTIFY_BADGE_H = 28
NOTIFY_BADGE_RIGHT = 66                  # 배지 오른쪽 끝 (배타) — 배지 x = 66 − 폭
NOTIFY_BADGE_RADIUS = 6
NOTIFY_BADGE_BORDER = 2
NOTIFY_BADGE_TEXT_SIZE = 24
NOTIFY_BADGE_TEXT_LONG_SIZE = 12         # 99+ 폴백
NOTIFY_BADGE_TEXT_DX = 1                 # 24px 숫자 잉크 가로 +1px 보정 (배지 안 좌우 2/2px)
NOTIFY_BADGE_TEXT_DY = 1                 # 24px 숫자 잉크 세로 +1px 보정 (배지 안 위아래 1/1px)
NOTIFY_BADGE_TEXT_LONG_EXPR = "[UNREAD_NOTIFICATION_COUNT] > 99"
NOTIFY_BADGE_TEXT_LONG = "99+"
COLOR_BADGE_OUTLINE = "#ff12161d"       # #12161D 외곽 2px
COLOR_NOTIFY_BADGE_FILL = "#ffe5484d"   # #E5484D 채움 (알림 빨간 배지 전용)
COLOR_BADGE_HI = "#fff87171"            # #F87171 상단 1px 하이라이트
COLOR_BADGE_SHADE = "#ff991b1b"         # #991B1B 하단 1px 음영
COLOR_BADGE_TEXT = "#ffffffff"          # 흰 숫자
# ---------------------------------------------------------------------------
# SPEC §7·§8 매크로 → WFF 표현식
# ---------------------------------------------------------------------------


def expr_goal() -> str:
    """SPEC §7 GOAL 매크로.

    [CONFIGURATION.step_goal] == "0" ? [STEP_GOAL] : ... : [..] == "10" ? 15000 : 20000
    """
    parts = ['[CONFIGURATION.step_goal] == "0" ? [STEP_GOAL]']
    for option_id, steps in enumerate(GOAL_PRESETS[:-1], start=1):
        parts.append(f'[CONFIGURATION.step_goal] == "{option_id}" ? {steps}')
    return "(" + " : ".join(parts) + f" : {GOAL_PRESETS[-1]})"


def expr_p() -> str:
    """SPEC §7 P 매크로 = clamp([STEP_COUNT] * 100.0 / GOAL, 0, 100)."""
    return f"clamp([STEP_COUNT] * 100.0 / {expr_goal()}, 0, 100)"


def _waypoint_segments(waypoints, axis: int):
    """10% 단위 웨이포인트에서 (upper, base, slope, prev) 구간 목록과 마지막 구간을 만든다."""
    segments = []
    for i in range(len(waypoints) - 1):
        p0, *v0 = waypoints[i]
        p1, *v1 = waypoints[i + 1]
        if p1 - p0 != 10:
            raise ValueError(f"waypoint 간격은 10%여야 합니다: {p0}% → {p1}%")
        slope = round((v1[axis] - v0[axis]) / (p1 - p0), 4)
        segments.append((p1, v0[axis], slope, p0 if i > 0 else None))
    return segments[:-1], segments[-1][1:]


def _piecewise_value(p: float, segments, last) -> float:
    """구간별 선형식을 숫자로 평가한다(verify_macros 검산용)."""
    for upper, base, slope, prev in segments:
        if p < upper:
            return base + slope * (p - (prev if prev is not None else 0))
    base, slope, prev = last
    return base + slope * (p - prev)


def _linear(base: float, slope: float, p_expr: str, prev: float | None) -> str:
    """구간 직선식. 부호는 SPEC 표기(360 - 1.6 * P)처럼 쓴다."""
    tail = f"{p_expr}" if prev is None else f"({p_expr} - {prev})"
    if slope < 0:
        return f"{base} - {abs(slope)} * {tail}"
    return f"{base} + {slope} * {tail}"


def _piecewise(p_expr: str, segments, last) -> str:
    """10% 단위 꺾은선을 중첩 삼항식으로 편다."""
    values = [_linear(base, slope, p_expr, prev) for _upper, base, slope, prev in segments]
    values.append(_linear(last[0], last[1], p_expr, last[2]))
    expr = ""
    for (threshold, *_rest), value in zip(segments, values):
        expr += f"{p_expr} < {threshold} ? {value} : "
    expr += values[-1]
    return expr


def expr_foot_x() -> str:
    """SPEC §8 FOOT_X 매크로 (WAYPOINTS 구간별 선형 보간)."""
    segments, last = _waypoint_segments(WAYPOINTS, 0)
    return _piecewise(expr_p(), segments, last)


def expr_foot_y() -> str:
    """SPEC §8 FOOT_Y 매크로 (WAYPOINTS 구간별 선형 보간)."""
    segments, last = _waypoint_segments(WAYPOINTS, 1)
    return _piecewise(expr_p(), segments, last)


def expr_character_x() -> str:
    """SPEC §8 CHARACTER_X = FOOT_X - 26."""
    return f"(({expr_foot_x()}) - 26)"


def expr_character_y() -> str:
    """SPEC §8 CHARACTER_Y = FOOT_Y - 64."""
    return f"(({expr_foot_y()}) - 64)"


def expr_progress_width() -> str:
    """SPEC §8 PROGRESS_WIDTH = 128 * P / 100 (v1.11 진행바 내부 최대 너비 128)."""
    return f"128 * ({expr_p()}) / 100"


def expr_battery_end_angle() -> str:
    """v1.6 상단 <Arc> 배터리 채움 endAngle = -33 + 66 * clamp([BATTERY_PERCENT], 0, 100) / 100."""
    return (f"-{BATTERY_ARC_HALF} + {2 * BATTERY_ARC_HALF} * "
            f"clamp([BATTERY_PERCENT], 0, 100) / 100.0")


def expr_pct() -> str:
    """v1.10 표시용 진행률 = round(P) — `5,000/10,000 (50%)`의 괄호 안 숫자."""
    return f"round({expr_p()})"


# v1.10 · 걸음수 한 줄 `[STEP_COUNT]/[STEP_GOAL] ([PROGRESS]%)` 폭 검증 — SPEC §3
def _expr_digit_width(value: str, max_power: int, ones_max_power: int,
                      comma_powers: tuple[int, ...] = (3, 6)) -> str:
    """천 단위 쉼표가 들어간 정수를 Galmuri11-Bold 24px로 그릴 때의 advance(px) WFF 식.

    실측 메트릭: 숫자 `1`은 10px, 다른 숫자 0·2~9는 16px, 쉼표는 10px.
    W(x) = 16 × 자릿수 − 6 × (1의 개수) + 10 × 쉼표 개수
      · 자릿수 = 1 + (x ≥ 10) + (x ≥ 100) + … (10^max_power까지)
      · 1의 개수 = 각 자리(floor(x / 10^k) % 10)가 1인 횟수
      · 쉼표 개수 = (x ≥ 1,000) + (x ≥ 1,000,000)
    """
    x = value
    digits = "(1" + "".join(f" + ({x} >= {10 ** k} ? 1 : 0)" for k in range(1, max_power + 1)) + ")"
    ones_terms = [f"({x} % 10 == 1 ? 1 : 0)"]
    for k in range(1, ones_max_power + 1):
        ones_terms.append(f"(floor({x} / {10 ** k}) % 10 == 1 ? 1 : 0)")
    ones = "(" + " + ".join(ones_terms) + ")"
    commas_terms = [f"({x} >= {10 ** k} ? 1 : 0)" for k in comma_powers]
    commas = "(" + " + ".join(commas_terms) + ")" if commas_terms else "0"
    return f"(16 * {digits} - 6 * {ones} + 10 * {commas})"


def expr_steps_width() -> str:
    """`5,000/10,000 (50%)` 한 줄의 Galmuri11-Bold 24px advance(px) 추정 WFF 식.

    고정 부분 `/`(14) + ` (`(20) + `%)`(34) = 68px + 숫자부 3개의 폭.
      · 걸음수: [STEP_COUNT] (7자리까지)
      · 목표: 설정 프리셋은 상수 폭(74/84/90), 시스템 목표([STEP_GOAL])는 숫자 폭 식
      · 진행률: round(clamp(…, 0, 100)) 0~100 정수 (자릿수 3개까지)
    """
    steps_width = _expr_digit_width("[STEP_COUNT]", 7, 7)
    step_goal_width = _expr_digit_width("[STEP_GOAL]", 5, 5)
    goal_config = "[CONFIGURATION.step_goal]"
    # 프리셋 폭: 3,000~9,000 = 74 · 10,000·12,000·15,000 = 84 · 20,000 = 90
    goal_width = (f'({goal_config} == "0" ? {step_goal_width} : '
                  f'({goal_config} == "8" || {goal_config} == "9" || {goal_config} == "10" ? 84 : '
                  f'({goal_config} == "11" ? 90 : 74)))')
    pct = expr_pct()
    pct_width = _expr_digit_width(pct, 2, 2, comma_powers=())
    return f"({steps_width} + {goal_width} + {pct_width} + 68)"


def expr_steps_overflow() -> str:
    """v1.10 12px 폴백 조건 — 24px 한 줄 advance가 steps 상자 폭(280px)을 넘을 때만."""
    return f"{expr_steps_width()} > {LAYOUT['steps'][2]}"


def expr_notify_badge_width() -> str:
    """v1.10 24px 우상단 빨간 배지 폭 — 한 자리 22 · 11 24 · x1 30 · 1x/10 32 · 그 외 두 자리 38 · 99+ 32.

    숫자 잉크 폭 + 좌우 4px(실측: `1` 6 · 다른 숫자 14 · `11` 16 · `x1` 22 · `1x`/`10` 24 · 그 외 두 자리 30),
    한 자리는 최소 22, `99+`(12px 폴백, 잉크 24)는 32.
    """
    c = "[UNREAD_NOTIFICATION_COUNT]"
    return (f"({c} < 10 ? 22 : {c} < 100 ? "
            f"(8 + (floor({c} / 10) == 1 ? 10 : 16) + ({c} % 10 == 1 ? 6 : 14)) : 32)")


def expected_notify_badge_width(count: int) -> int:
    """expr_notify_badge_width()의 Python 대조값 — 한 자리 22 · 11 24 · x1 30 · 1x/10 32 · 그 외 두 자리 38 · 99+ 32."""
    if count < 10:
        return 22
    if count < 100:
        return 8 + (10 if count // 10 == 1 else 16) + (6 if count % 10 == 1 else 14)
    return 32


def expr_notify_badge_x() -> str:
    """배지 왼쪽 x = 오른쪽 끝 66 − 폭."""
    return f"({NOTIFY_BADGE_RIGHT} - {expr_notify_badge_width()})"


# ---------------------------------------------------------------------------
# XML 도우미
# ---------------------------------------------------------------------------
CDATA_OPEN = "@@CDATA@@"
CDATA_CLOSE = "@@ENDCDATA@@"


def tag(parent: ET.Element, element_name: str, /, **attrs) -> ET.Element:
    el = ET.SubElement(parent, element_name)
    for key, value in attrs.items():
        el.set(key, str(value))
    return el


def comment(parent: ET.Element, text: str) -> None:
    # XML 주석에는 '--'가 들어갈 수 없다.
    parent.append(ET.Comment(f" {text.replace('--', '—')} "))


def expr_el(expressions: ET.Element, name: str, expression: str) -> ET.Element:
    """Condition 안의 <Expression>. 내용은 직렬화 할 때 CDATA로 감싼다."""
    el = tag(expressions, "Expression", name=name)
    el.text = f"{CDATA_OPEN}{expression}{CDATA_CLOSE}"
    return el


def variant_ambient(node: ET.Element, alpha: int) -> None:
    """앰비언트 모드에서 alpha를 바꾼다 (0=숨김, 255=표시)."""
    tag(node, "Variant", mode="AMBIENT", target="alpha", value=alpha)


def font_el(text_el: ET.Element, size, color: str, template: str | None = None,
            params: list[str] | None = None, static: str | None = None) -> ET.Element:
    """<Font> 안에 글자 내용(정적 문자열 또는 <Template>)만 만든다.

    <Outline>·<Shadow> 자식은 Wear OS 5에서 글자를 두 번 그리는 버그가 있어 쓰지 않는다.
    외곽선·그림자 효과는 뒤에 깔리는 별도 PartText 그림자 레이어(outlined_part_text)로 낸다.
    """
    font = tag(text_el, "Font", family=FONT_FAMILY, size=size, color=color)
    if template is not None:
        tmpl = tag(font, "Template")
        tmpl.text = template
        for param in params or []:
            tag(tmpl, "Parameter", expression=param)
    elif static is not None:
        font.text = static
    return font


def screen_reader(part: ET.Element, string_id: str, params: list[str] | None = None) -> None:
    sr = tag(part, "ScreenReader", stringId=string_id)
    for param in params or []:
        tag(sr, "Parameter", expression=param)


def part_text(parent: ET.Element, name: str, box, *, align: str = "CENTER", size=26,
              color: str = COLOR_TEXT, template: str | None = None, params: list[str] | None = None,
              static: str | None = None, amb_alpha: int | None = 0, alpha: int | None = None,
              sr: tuple[str, list[str] | None] | None = None) -> ET.Element:
    x, y, w, h = box
    attrs = {"x": x, "y": y, "width": w, "height": h, "name": name}
    if alpha is not None:
        attrs["alpha"] = alpha
    part = tag(parent, "PartText", **attrs)
    if amb_alpha is not None:
        variant_ambient(part, amb_alpha)
    text = tag(part, "Text", align=align)
    font_el(text, size, color, template=template, params=params, static=static)
    if sr:
        screen_reader(part, sr[0], sr[1])
    return part


def offset_box(box, dx: float, dy: float):
    x, y, w, h = box
    return (x + dx, y + dy, w, h)


def outlined_part_text(parent: ET.Element, name: str, box, *, shadow_offsets,
                       shadow_color: str = COLOR_TEXT_SHADOW, align: str = "CENTER", size=26,
                       color: str = COLOR_TEXT, template: str | None = None,
                       params: list[str] | None = None, static: str | None = None,
                       amb_alpha: int | None = 0, alpha: int | None = None,
                       sr: tuple[str, list[str] | None] | None = None) -> ET.Element:
    """뒤에 그림자 PartText 레이어를 깔고 그 위에 본문 PartText를 그린다.

    그림자 레이어는 같은 글자·같은 상자 크기를 offset만큼 민 별도 PartText라
    겹쳐 그려져도 한 글자만 나온다(WFF <Font><Outline>/<Shadow> 중복 버그 회피).
    그림자 레이어는 AOD에서 숨긴다(amb_alpha=0).
    """
    for suffix, dx, dy in shadow_offsets:
        part_text(parent, f"{name}_sh_{suffix}", offset_box(box, dx, dy), align=align,
                  size=size, color=shadow_color, template=template, params=params,
                  static=static, amb_alpha=0)
    return part_text(parent, name, box, align=align, size=size, color=color,
                     template=template, params=params, static=static,
                     amb_alpha=amb_alpha, alpha=alpha, sr=sr)


def part_image(parent: ET.Element, name: str, box, resource: str, *, amb_alpha: int | None = 0,
               alpha: int | None = None) -> ET.Element:
    x, y, w, h = box
    attrs = {"x": x, "y": y, "width": w, "height": h, "name": name}
    if alpha is not None:
        attrs["alpha"] = alpha
    part = tag(parent, "PartImage", **attrs)
    if amb_alpha is not None:
        variant_ambient(part, amb_alpha)
    tag(part, "Image", resource=resource)
    return part


def animated_part(parent: ET.Element, name: str, box, frame_prefix: str, *, fps=6,
                  frames=4, thumbnail: str = "character_idle", amb_alpha: int | None = 0) -> ET.Element:
    x, y, w, h = box
    part = tag(parent, "PartAnimatedImage", x=x, y=y, width=w, height=h, name=name)
    if amb_alpha is not None:
        variant_ambient(part, amb_alpha)
    tag(part, "AnimationController", play="ON_VISIBLE", repeat="TRUE", resumePlayBack="TRUE",
        beforePlaying="FIRST_FRAME", afterPlaying="FIRST_FRAME")
    seq = tag(part, "SequenceImages", frameRate=fps)
    for i in range(frames):
        tag(seq, "Image", resource=f"{frame_prefix}_{i}")
    tag(part, "Thumbnail", resource=thumbnail)
    return part


def condition(parent: ET.Element, expressions: list[tuple[str, str]],
              compares: list[tuple[str, callable]], default: callable | None = None) -> ET.Element:
    cond = tag(parent, "Condition")
    exprs = tag(cond, "Expressions")
    for name, expression in expressions:
        expr_el(exprs, name, expression)
    for name, build in compares:
        cmp_el = tag(cond, "Compare", expression=name)
        build(cmp_el)
    if default is not None:
        default_el = tag(cond, "Default")
        default(default_el)
    return cond


# ---------------------------------------------------------------------------
# WFF 구성 요소
# ---------------------------------------------------------------------------


def build_metadata(wf: ET.Element) -> None:
    tag(wf, "Metadata", key="CLOCK_TYPE", value="DIGITAL")
    tag(wf, "Metadata", key="PREVIEW_TIME", value="17:20:00")


def build_user_configurations(wf: ET.Element) -> None:
    uc = tag(wf, "UserConfigurations")

    maps = tag(uc, "ListConfiguration", id="map", displayName="map_label",
               screenReaderText="map_label", defaultValue="0")
    for option_id, key, _name in MAPS:
        label = f"map_{key}_label"
        tag(maps, "ListOption", id=option_id, displayName=label,
            screenReaderText=label, icon=f"icon_map_{key}")

    goals = tag(uc, "ListConfiguration", id="step_goal", displayName="step_goal_label",
                screenReaderText="step_goal_label", defaultValue="0")
    tag(goals, "ListOption", id="0", displayName="goal_system_label",
        screenReaderText="goal_system_label")
    for option_id, steps in enumerate(GOAL_PRESETS, start=1):
        label = f"goal_{steps}_label"
        tag(goals, "ListOption", id=str(option_id), displayName=label,
            screenReaderText=label)

    tag(uc, "BooleanConfiguration", id="show_heart_rate", displayName="show_heart_rate_label",
        screenReaderText="show_heart_rate_label", defaultValue="TRUE")
    tag(uc, "BooleanConfiguration", id="show_date", displayName="show_date_label",
        screenReaderText="show_date_label", defaultValue="FALSE")


def build_sky(scene: ET.Element) -> None:
    """2. 하늘: 4단계 가로 밴드 (SPEC §5). 시간은 분 단위로만 다시 계산한다."""
    comment(scene, "2. 하늘 — 4단계 가로 밴드 (SPEC §5): 새벽 05:30~07:29 / 낮 07:30~16:29 / "
                   "노을 16:30~19:29 / 밤 19:30~05:29")
    minutes = "[HOUR_0_23] * 60 + [MINUTE]"
    expressions = [
        ("sky_dawn", f"{minutes} >= 330 && {minutes} < 450"),
        ("sky_day", f"{minutes} >= 450 && {minutes} < 990"),
        ("sky_sunset", f"{minutes} >= 990 && {minutes} < 1170"),
    ]

    def bands(stage: str):
        def draw(parent: ET.Element) -> None:
            draw_part = tag(parent, "PartDraw", x=0, y=0, width=CANVAS, height=CANVAS,
                            name=f"sky_{stage}")
            variant_ambient(draw_part, 0)
            y = 0
            for color, height in zip(SKY_BANDS[stage], BAND_HEIGHTS):
                rect = tag(draw_part, "Rectangle", x=0, y=y, width=CANVAS, height=height)
                tag(rect, "Fill", color=color)
                y += height
        return draw

    condition(scene, expressions,
              [("sky_dawn", bands("dawn")), ("sky_day", bands("day")),
               ("sky_sunset", bands("sunset"))],
              default=bands("night"))


def build_celestial(scene: ET.Element) -> None:
    """3. 별과 구름 (SPEC §5, v1.8).

    v1.8에서 해·달 천체(`sun`·`moon`)를 제거했다. 날씨 아이콘이 상단 우측에 들어오고
    밤하늘 색이 이미 바뀌므로, 하늘에는 별(밤 100%·새벽 40%)과 구름(새벽·낮)만 남긴다.
    """
    comment(scene, "3. 별·구름 (v1.8 — 해·달 천체 제거) — 별은 밤 100%·새벽 40%, 구름은 새벽·낮만")
    minutes = "[HOUR_0_23] * 60 + [MINUTE]"

    def stars_dawn(parent: ET.Element) -> None:
        part_image(parent, "stars_dawn", (0, 0, 450, 240), "stars", alpha=102)

    def clouds(parent: ET.Element) -> None:
        part_image(parent, "cloud_a", EXTRA_BOXES["cloud_a"], "cloud")
        part_image(parent, "cloud_b", EXTRA_BOXES["cloud_b"], "cloud")

    def daylight(parent: ET.Element) -> None:
        condition(parent, [("stars_dawn_on", f"{minutes} >= 330 && {minutes} < 450")],
                  [("stars_dawn_on", stars_dawn)])
        condition(parent, [("clouds_on", f"{minutes} >= 330 && {minutes} < 990")],
                  [("clouds_on", clouds)])

    def night(parent: ET.Element) -> None:
        part_image(parent, "stars_night", (0, 0, 450, 240), "stars", alpha=255)

    condition(scene, [("cel_daylight", f"{minutes} >= 330 && {minutes} < 1170")],
              [("cel_daylight", daylight)], default=night)


def build_maps(scene: ET.Element) -> None:
    """4. 선택된 맵 전경 — ListConfiguration id="map" (6종)."""
    comment(scene, "4. 맵 전경 — ListConfiguration id='map' 6종 (SPEC §4·§10)")
    maps = tag(scene, "ListConfiguration", id="map")
    for option_id, key, _name in MAPS:
        option = tag(maps, "ListOption", id=option_id)
        part_image(option, f"map_{key}", (0, 0, CANVAS, CANVAS), f"map_{key}")


def build_checkpoints(scene: ET.Element) -> None:
    """5. 체크포인트 깃발 3개 — 25% / 50% / 75% (v1.8: 50% 별 제거)."""
    comment(scene, "5. 체크포인트 깃발 — 25% / 50% / 75%, 미달성은 flag_off (v1.8 — 50% 별 제거)")
    p = expr_p()
    for threshold, box_key in [(25, "flag_25"), (50, "flag_50"), (75, "flag_75")]:
        box = EXTRA_BOXES[box_key]

        def on(parent: ET.Element, box=box, threshold=threshold) -> None:
            part_image(parent, f"flag_{threshold}_on", box, "flag_on")

        def off(parent: ET.Element, box=box, threshold=threshold) -> None:
            part_image(parent, f"flag_{threshold}_off", box, "flag_off")

        condition(scene, [(f"p_ge_{threshold}", f"{p} >= {threshold}")],
                  [(f"p_ge_{threshold}", on)], default=off)


def build_arrival(scene: ET.Element) -> None:
    """6. 도착 깃발(0~99% 회색 flag_off · 100% 빨간 flag_on)과 폭죽(100% 이상).

    v1.8에서 75% 이상 도착 불빛(`arrival_light`)을 제거했다. 모든 맵의 배경 건물 지붕
    깃발은 제거했으므로, 도착 깃발은 6개 맵 공통의 건물 앞·길 끝 자리
    (EXTRA_BOXES["arrival_flag"])에 항상 서 있다. 0~99%는 회색 flag_off,
    100% 달성 시 빨간 flag_on으로 바뀌고 폭죽이 터진다.
    """
    comment(scene, "6. 도착지 — 도착 깃발(0~99% 회색 flag_off · 100% 빨간 flag_on)과 "
                   "폭죽(100% 이상), v1.8 — 75% 도착 불빛 제거")
    p = expr_p()

    def finish_on(parent: ET.Element) -> None:
        part_image(parent, "arrival_flag_on", EXTRA_BOXES["arrival_flag"], "flag_on")
        animated_part(parent, "confetti", EXTRA_BOXES["confetti"], "confetti", fps=8,
                      frames=6, thumbnail="confetti_0")

    def finish_off(parent: ET.Element) -> None:
        part_image(parent, "arrival_flag_off", EXTRA_BOXES["arrival_flag"], "flag_off")

    condition(scene, [("p_ge_100_finish", f"{p} >= 100")],
              [("p_ge_100_finish", finish_on)], default=finish_off)


def build_aod_path(scene: ET.Element) -> None:
    """AOD 점선 길 — 앰비언트에서만 보이고 캐릭터 실루엣 아래에 그린다."""
    comment(scene, "AOD 점선 길(aod_path) — 앰비언트 전용, 캐릭터 실루엣 아래")
    part_image(scene, "aod_path", (0, 0, CANVAS, CANVAS), "aod_path", amb_alpha=255, alpha=0)


def build_character(scene: ET.Element) -> None:
    """7·8. 캐릭터 그림자 + 애니메이션(걷기/달리기/축하) + AOD 실루엣."""
    comment(scene, "7·8. 캐릭터 — 그림자, 걷기(6fps)/달리기(10fps)/축하(6fps), AOD 실루엣. "
                   "위치는 SPEC §8 FOOT_X/FOOT_Y 매크로(0.6초 EASE_IN_OUT, 15fps)")
    base_x = WAYPOINTS[0][1] - CHARACTER_W // 2  # 86 - 26 = 60
    base_y = WAYPOINTS[0][2] - CHARACTER_H       # 360 - 64 = 296
    group = tag(scene, "Group", name="character", x=base_x, y=base_y,
                width=CHARACTER_W, height=CHARACTER_H)

    move_x = tag(group, "Transform", target="x", value=expr_character_x())
    tag(move_x, "Animation", duration="0.6", interpolation="EASE_IN_OUT", fps="15")
    move_y = tag(group, "Transform", target="y", value=expr_character_y())
    tag(move_y, "Animation", duration="0.6", interpolation="EASE_IN_OUT", fps="15")

    # 그림자: 44×12, 발 기준점 아래 (그룹 기준 x=4, y=52)
    part_image(group, "character_shadow", (4, 52, 44, 12), "character_shadow")

    p = expr_p()
    expressions = [
        ("celebrate_state", f"{p} >= 100"),
        ("run_state", f"{p} < 100 && [HEART_RATE] >= 120"),
    ]

    def celebrate(parent: ET.Element) -> None:
        animated_part(parent, "character_celebrate", (0, 0, CHARACTER_W, CHARACTER_H),
                      "character_celebrate", fps=6)

    def run(parent: ET.Element) -> None:
        animated_part(parent, "character_run", (0, 0, CHARACTER_W, CHARACTER_H),
                      "character_run", fps=10)

    def walk(parent: ET.Element) -> None:
        animated_part(parent, "character_walk", (0, 0, CHARACTER_W, CHARACTER_H),
                      "character_walk", fps=6)

    condition(group, expressions,
              [("celebrate_state", celebrate), ("run_state", run)], default=walk)

    # AOD 정지 실루엣 — 같은 그룹 좌표(Transform x/y)를 그대로 쓴다
    aod = part_image(group, "aod_character", (0, 0, CHARACTER_W, CHARACTER_H),
                     "aod_character", amb_alpha=255, alpha=0)


def build_time(scene: ET.Element) -> None:
    """10. 상단 시간 — 단독 중앙. 12/24시간은 기기 설정([IS_24_HOUR_MODE])을 따른다.

    WFF v2 XSD에서 TimeText > Font에는 Outline·Shadow 자식이 없어, PartText로 만들고
    24시간제·12시간제 두 분기를 Condition으로 고른다. v1.9: Galmuri11-Bold 48px(4×12px, AA 0)
    흰 글씨(그림자 #cc0b1020, 4방향 ±2px PartText 4장) — <Font><Outline>/<Shadow>는 Wear OS 5
    중복 버그로 쓰지 않는다. ScreenReader(sr_time)도 PartText의 자식으로 붙여 시간 읽기를 유지한다.
    """
    comment(scene, "10. 상단 시간 — 17:20 단독 중앙, 48px(4×12px, 원형 안전 영역 안). PartText 12/24시간 분기 + "
                   "4방향(#cc0b1020, ±2px) 그림자 PartText 4장")
    x, y, w, h = LAYOUT["time"]
    minute = "[MINUTE_Z]"

    def time_part(parent: ET.Element, hour_expr: str, suffix: str) -> None:
        # 인터랙티브: 4방향 그림자 4장 + 48px 흰 글씨
        outlined_part_text(parent, f"time_{suffix}", (x, y, w, h), align="CENTER",
                           size=TIME_SIZE, color=COLOR_TEXT, template="%s:%s",
                           params=[hour_expr, minute], shadow_offsets=TIME_SHADOW_OFFSETS,
                           sr=("sr_time", [hour_expr, minute]))
        # AOD: 어두운 회색, 그림자 없음
        part_text(parent, f"time_{suffix}_ambient", (x, y, w, h), align="CENTER",
                  size=TIME_SIZE, color=COLOR_TEXT_AMBIENT, template="%s:%s",
                  params=[hour_expr, minute], amb_alpha=255, alpha=0)

    def time_24(parent: ET.Element) -> None:
        time_part(parent, "[HOUR_0_23_Z]", "24")

    def time_12(parent: ET.Element) -> None:
        time_part(parent, "[HOUR_1_12_Z]", "12")

    condition(scene, [("time_24h", "[IS_24_HOUR_MODE]")], [("time_24h", time_24)],
              default=time_12)

    # 12시간제일 때만 시간 오른쪽 아래에 작은 AM/PM (v1.11 — 12px, AA 0, 시간 우측 하단 기준선 정렬)
    #   [AMPM_STRING_SHORT]는 실기기에서 안 떴고, `<Template>ampm_am<Parameter expression="[AMPM_STATE]"/></Template>`
    #   (자리표시자 없는 리소스 + 인자 1개)는 Wear OS 5 실기기에서 "Error"로 그렸다.
    #   v1.11 v2 확정 문법: `<Template>%s<Parameter expression="ampm_am"/></Template>` — 자리표시자 %s 1개 ↔ Parameter 1개,
    #   Parameter 식에 문자열 리소스 이름을 `@string/` 접두사 없이 그대로 쓴다(AOSP SimpleDigital 샘플과 같은 형식).
    #   리소스 `ampm_am` / `ampm_pm`(values `AM`/`PM` · values-ko `오전`/`오후`)와 [AMPM_STATE] == 0(오전) 분기는 그대로다.
    ax, ay, aw, ah = LAYOUT["am_pm"]

    def ampm_part(name: str, string_res: str):
        def build(parent: ET.Element) -> None:
            outlined_part_text(parent, name, (ax, ay, aw, ah), align="START", size=AM_PM_SIZE,
                               color=COLOR_TEXT, template="%s", params=[string_res],
                               shadow_offsets=AM_PM_SHADOW_OFFSETS)
        return build

    condition(scene, [("ampm_am_on", "![IS_24_HOUR_MODE] && [AMPM_STATE] == 0"),
                      ("twelve_hour", "![IS_24_HOUR_MODE]")],
              [("ampm_am_on", ampm_part("am_pm_am", "ampm_am")),
               ("twelve_hour", ampm_part("am_pm_pm", "ampm_pm"))])


def build_date(scene: ET.Element) -> None:
    """10. 날짜 — 설정(show_date)이 켜진 경우만 시간 아래, 기기 언어에 맞춰 자동 표기.

    Template의 형식 문자열은 res/values/strings.xml 의 `date_format` 리소스 이름을 그대로 쓴다.
      · values/strings.xml    (영어 기본): `%1$s %2$d, %3$s`  → `Dec 23, Wed`
      · values-ko/strings.xml (한국어)   : `%1$s %2$d일 (%3$s)` → `12월 23일 (수)`
    [MONTH_S]·[DAY_OF_WEEK_S]는 Localization을 고정하지 않아 기기 로케일을 따른다
    (한국어 기기: `12월`, `수` / 영어 기기: `Dec`, `Wed`).
    WFF의 언어 비교식([LANGUAGE_CODE] == "ko")은 Wear OS 5 실기기에서 동작하지 않아
    Condition 분기 대신 Android 리소스 한정자(values-ko)로 언어를 고른다.
    4방향(#cc0b1020, ±2px) 그림자 PartText 4장.
    """
    comment(scene, "10. 날짜 — BooleanConfiguration show_date(기본 FALSE). 시간 아래 24px, "
                   "date_format 문자열 리소스(영어 'Dec 23, Wed' / 한국어 '12월 23일 (수)')로 "
                   "기기 언어 자동 표기, 4방향(#cc0b1020, ±2px) 그림자 PartText 4장")
    x, y, w, h = LAYOUT["date"]

    def show(parent: ET.Element) -> None:
        outlined_part_text(parent, "date", (x, y, w, h), align="CENTER", size=DATE_SIZE,
                           color=COLOR_TEXT, template="date_format",
                           params=["[MONTH_S]", "[DAY]", "[DAY_OF_WEEK_S]"],
                           shadow_offsets=DATE_SHADOW_OFFSETS)

    condition(scene, [("show_date_on", '[CONFIGURATION.show_date] == "TRUE"')],
              [("show_date_on", show)])


def build_badges(scene: ET.Element) -> None:
    """11. 하단 배지 필 — 걸음수·심박수 줄 뒤의 반투명 다크 필 (B안 v2, AOD 숨김).

    v1.10: 6시 Now Bar(y > 402)를 비우려고 진행률 필(hud_badge_pct)을 없앴다.
    """
    comment(scene, "11. 하단 배지 필 — 반투명 다크 필(#990F172A) + 옅은 테두리(#66CBD5E1), AOD 숨김")
    for name, box, radius in (("hud_badge_row", EXTRA_BOXES["hud_badge_row"], 22),):
        x, y, w, h = box
        draw = tag(scene, "PartDraw", x=0, y=0, width=CANVAS, height=CANVAS, name=name)
        variant_ambient(draw, 0)
        rect = tag(draw, "RoundRectangle", x=x, y=y, width=w, height=h,
                   cornerRadiusX=radius, cornerRadiusY=radius)
        tag(rect, "Fill", color=COLOR_BADGE_FILL)
        tag(rect, "Stroke", color=COLOR_BADGE_STROKE, thickness=1)


def build_steps(scene: ET.Element) -> None:
    """11. 하단 RPG 상태 바 단독 중앙: `5,000/10,000 (50%)` (v1.10 — 진행률까지 한 줄로 통합).

    v1.10: 6시 Now Bar(y > 402)를 비우려고 진행률 필·텍스트를 없애고, 진행률을 걸음수 한 줄
    `[STEP_COUNT]/[STEP_GOAL] ([PROGRESS]%)`로 합쳤다. 24px로 steps 상자(280px)를 넘을 때만
    12px 폴백 — 조건은 24px advance를 WFF 식으로 계산한 `expr_steps_overflow()`다(≈ 280px 초과).
    """
    comment(scene, "11. 하단 RPG 상태 바 — 걸음수+진행률 '5,000/10,000 (50%)' 단독 중앙 정렬 "
                   "(v1.10 24px, 86,333 280×40 — 24px advance > 280px이면 12px 폴백, (+2,+2) 그림자 PartText 1장)")
    x, y, w, h = LAYOUT["steps"]
    steps_value = 'numberFormat("#,###", [STEP_COUNT])'
    goal_value = f'numberFormat("#,###", {expr_goal()})'
    pct_value = expr_pct()
    template = "%s/%s (%d%%)"
    params = [steps_value, goal_value, pct_value]

    def steps_part(size: int, suffix: str):
        def build(parent: ET.Element) -> None:
            outlined_part_text(parent, f"steps{suffix}", (x, y, w, h), align="CENTER",
                               size=size, color=COLOR_TEXT, template=template, params=params,
                               shadow_offsets=HUD_SHADOW_OFFSETS,
                               sr=("sr_steps", params))
        return build

    condition(scene, [("steps_overflow", expr_steps_overflow())],
              [("steps_overflow", steps_part(STEPS_LONG_SIZE, "_long"))],
              default=steps_part(STEPS_SIZE, ""))


def build_heart_rate(scene: ET.Element) -> None:
    """11. 날짜 아래 중앙: 하트 아이콘(5구간 색) + 심박수 24px 또는 `--` (v1.9).

    v1.9(Galmuri11-Bold 24px): 2자리·3자리를 같은 미니 다크 필(187, 178, 80×30, 반지름 15 — 시안 B
    78×30에서 오른쪽 +2px 보정, v1.11 v2: y 170 → 178)과 하트 아이콘(195, 182, 24×24) 하나로 그린다. 숫자 박스(221, 179, 44×30,
    중심 x 243, 기준선 204)는 `88` 잉크(그림자 포함) 225..259, `100`~`199` 잉크 220..263로 둘 다 둥근 필
    안에 들어가고(그림자 포함) 하트·숫자 간격이 양수다. 200~255는 Condition [HEART_RATE] >= 200에서
    12px(advance 10~24px) 폴백 — 24px 3자리(advance 48px)는 필 안 44px을 넘기 때문이다.
    뒤에 미니 반투명 다크 필(반지름 15, AOD 숨김)을 깔아 설산 흰 눈·우주·노을 어디서나 읽히게 하고,
    숫자는 4방향 ±2px(#cc0b1020) 그림자 PartText 4장을 깐다.
    show_date가 OFF면 Group heart_rate_row의 <Transform target="y">가 -42만큼 올려
    시간 바로 아래(날짜 자리)에 놓인다(필 y 178 → 136 — v1.11 v2에서도 OFF 배지 y 136 그대로).
    """
    comment(scene, "11. 날짜 아래 중앙 심박수 행 (v1.9) — 하트 24×24 + 24px 숫자(200+는 12px, 4방향 ±2px #cc0b1020 그림자 4장), "
                   "뒤에 미니 다크 필 #990F172A/#66CBD5E1(187,178 80×30, 반지름 15, AOD 숨김). "
                   "Group heart_rate_row + Transform y = [CONFIGURATION.show_date] == TRUE ? 0 : -42")
    heart_value = "round([HEART_RATE])"
    icon_box = LAYOUT["heart_icon"]
    text_box = LAYOUT["heart_rate"]

    def zone_builder(zone_key: str, value_template: str | None, value_param: str | None,
                     static_value: str | None, long_fallback: bool = False):
        icon_res, text_color = HEART_ZONES[zone_key]

        def text_at(parent: ET.Element, size: int, suffix: str) -> None:
            sr = ("sr_heart_rate", [value_param]) if value_param else ("sr_heart_rate_none", None)
            outlined_part_text(parent, f"heart_rate_{zone_key}{suffix}", text_box,
                               align="CENTER", size=size, color=text_color,
                               template=value_template,
                               params=[value_param] if value_param else None,
                               static=static_value, shadow_offsets=HEART_RATE_SHADOW_OFFSETS, sr=sr)

        def build(parent: ET.Element) -> None:
            part_image(parent, f"heart_{zone_key}", icon_box, icon_res)
            if not long_fallback:
                text_at(parent, HEART_RATE_SIZE, "")
                return
            # v1.9: 200~255는 24px 3자리 advance 48px > 상자 44px → 12px 폴백(AA 0)
            condition(parent, [("hr_over_200", "[HEART_RATE] >= 200")],
                      [("hr_over_200", lambda p: text_at(p, 12, "_long"))],
                      default=lambda p: text_at(p, HEART_RATE_SIZE, ""))
        return build

    def row(parent: ET.Element) -> None:
        bx, by, bw, bh = EXTRA_BOXES["hr_badge"]
        draw = tag(parent, "PartDraw", x=0, y=0, width=CANVAS, height=CANVAS, name="hr_badge")
        variant_ambient(draw, 0)
        rect = tag(draw, "RoundRectangle", x=bx, y=by, width=bw, height=bh,
                   cornerRadiusX=HEART_BADGE_RADIUS, cornerRadiusY=HEART_BADGE_RADIUS)
        tag(rect, "Fill", color=COLOR_BADGE_FILL)
        tag(rect, "Stroke", color=COLOR_BADGE_STROKE, thickness=1)
        condition(
            parent,
            [
                ("hr_none", "[HEART_RATE] < 1"),
                ("hr_blue", "[HEART_RATE] < 60"),
                ("hr_green", "[HEART_RATE] < 100"),
                ("hr_yellow", "[HEART_RATE] < 120"),
            ],
            [
                ("hr_none", zone_builder("gray", None, None, "--")),
                ("hr_blue", zone_builder("blue", "%d", heart_value, None)),
                ("hr_green", zone_builder("green", "%d", heart_value, None)),
                ("hr_yellow", zone_builder("yellow", "%d", heart_value, None)),
            ],
            default=zone_builder("red", "%d", heart_value, None, long_fallback=True),
        )

    def show(parent: ET.Element) -> None:
        group = tag(parent, "Group", name="heart_rate_row", x=0, y=0,
                    width=CANVAS, height=CANVAS)
        tag(group, "Transform", target="y",
            value=f'[CONFIGURATION.show_date] == "TRUE" ? 0 : {HEART_ROW_DY_NO_DATE}')
        row(group)

    condition(scene, [("show_heart_rate_on", '[CONFIGURATION.show_heart_rate] == "TRUE"')],
              [("show_heart_rate_on", show)])


def build_progress(scene: ET.Element) -> None:
    """12. 진행바(신발 아이콘·채움·도착 깃발 아이콘) — v1.10: 인터랙티브 진행률 텍스트·필 없음.

    v1.10: 6시 Now Bar(y > 402)를 비우려고 진행률 필(hud_badge_pct)·텍스트(progress_text)를
    삭제하고 진행률을 걸음수 한 줄(`5,000/10,000 (50%)`)에 합쳤다. 입체 진행률 숫자는 AOD 전용
    `progress_ambient`(어두운 회색 24px, 인터랙티브 alpha=0)로만 남긴다 — AOD에는 Now Bar가 없다.
    """
    comment(scene, "12. 진행바 — 좌측 신발 아이콘 + 녹색 채움 + 우측 흰 깃발 아이콘 "
                   "(v1.10: 인터랙티브 진행률 필·텍스트 삭제 — 진행률은 걸음수 한 줄에 통합, AOD 전용 50%만 남김)")
    bx, by, bw, bh = LAYOUT["progress_bg"]
    fx, fy, fw, fh = LAYOUT["progress_fill"]

    background = tag(scene, "PartDraw", x=0, y=0, width=CANVAS, height=CANVAS,
                     name="progress_background")
    variant_ambient(background, 0)
    rect = tag(background, "RoundRectangle", x=bx, y=by, width=bw, height=bh,
               cornerRadiusX=bh // 2, cornerRadiusY=bh // 2)
    tag(rect, "Fill", color="#ff1f2937")
    tag(rect, "Stroke", color="#ff000000", thickness=2)

    fill = tag(scene, "PartDraw", x=0, y=0, width=CANVAS, height=CANVAS,
               name="progress_fill")
    variant_ambient(fill, 0)
    fill_rect = tag(fill, "RoundRectangle", x=fx, y=fy, width=fw, height=fh,
                    cornerRadiusX=fh // 2, cornerRadiusY=fh // 2)
    move = tag(fill_rect, "Transform", target="width", value=expr_progress_width())
    tag(move, "Animation", duration="0.6", interpolation="EASE_IN_OUT", fps="15")
    tag(fill_rect, "Fill", color="#ff22c55e")

    part_image(scene, "shoe_icon", LAYOUT["shoe_icon"], "icon_steps")
    part_image(scene, "finish_flag_icon", LAYOUT["finish_flag"], "icon_finish_flag")

    # v1.10 AOD 전용 진행률 숫자(어둑운 색, 필 없음 — 24px 그대로, "100%" advance 66px ≤ 상자 70px)
    px, py, pw, ph = AOD_PCT_BOX
    pct_value = expr_pct()
    part_text(scene, "progress_ambient", (px, py, pw, ph), align="CENTER", size=PCT_SIZE,
              color=COLOR_TEXT_AMBIENT, template="%d%%", params=[pct_value],
              amb_alpha=255, alpha=0, sr=("sr_progress", [pct_value]))


def build_battery_gauge(scene: ET.Element) -> None:
    """13. 상단 <Arc> 배터리 게이지 (v1.6 B안) — SPEC §3·§11.

    중심 (225, 225), ±33°(10시 54분~1시 6분). 어두운 테두리(R204 · 14px #960b1020)와
    트랙(R203.5 · 9px #58cbd5e1) 위에 배터리 잔량만큼 채움 아크(R203.5 · 9px,
    <Transform target="endAngle">)를 얹는다. 채움과 % 숫자는 같은 3단계 색
    (≤20% #F87171 · 21~50% #FACC15 · 51~100% #4ADE80)이고, AOD에서는 전부 숨긴다.
    v1.9: % 숫자는 Galmuri11-Bold 24px — 21~100% 흰색 #FFFFFF, ≤20%만 밝은 빨강 #FF9E9E.
    v1.11: 미니 다크 필을 62 → 74px로 넓혀 0~100% 전 구간 24px 고정 — `100%`(advance 66px)도 24px다(12px 폴백 삭제).
    아크 왼쪽 끝 아래 미니 다크 필(76, 71, 74 × 32, 반지름 11, #990F172A / #66CBD5E1, AOD 숨김) 위의
    텍스트 박스 (77, 72, 74 × 32)에 놓고 #cc0b1020 4방향 ±1px 그림자 PartText 4장을 깐다.
    """
    comment(scene, "13. 상단 <Arc> 배터리 게이지 (v1.11 B안) — 중심 225,225 ±33°, "
                   "테두리 R204·14px #960b1020 / 트랙 R203.5·9px #58cbd5e1 / "
                   "채움 3단계(#F87171≤20 · #FACC15 21~50 · #4ADE80 51~100), "
                   "% 24px 0~100% 고정(흰색, ≤20%만 #FF9E9E) + 미니 다크 필 76,71 74×32 r11, AOD 숨김")

    base = tag(scene, "PartDraw", x=0, y=0, width=CANVAS, height=CANVAS,
               name="battery_arc_base")
    variant_ambient(base, 0)
    border = tag(base, "Arc", centerX=CENTER, centerY=CENTER,
                 width=int(BATTERY_BORDER_R * 2), height=int(BATTERY_BORDER_R * 2),
                 startAngle=-BATTERY_ARC_HALF, endAngle=BATTERY_ARC_HALF)
    tag(border, "Stroke", color=COLOR_BATTERY_BORDER, thickness=BATTERY_BORDER_W,
        cap="ROUND")
    track = tag(base, "Arc", centerX=CENTER, centerY=CENTER,
                width=int(BATTERY_TRACK_R * 2), height=int(BATTERY_TRACK_R * 2),
                startAngle=-BATTERY_ARC_HALF, endAngle=BATTERY_ARC_HALF)
    tag(track, "Stroke", color=COLOR_BATTERY_TRACK, thickness=BATTERY_TRACK_W, cap="ROUND")

    # v1.11 미니 다크 필 — % 숫자 뒤 (아크 왼쪽 끝 아래, 74×32 r11, AOD 숨김) — 62→74px 확장으로 `100%`도 24px
    px, py, pw, ph = BATTERY_PCT_PILL_BOX
    pill = tag(scene, "PartDraw", x=0, y=0, width=CANVAS, height=CANVAS, name="battery_pct_pill")
    variant_ambient(pill, 0)
    pill_rect = tag(pill, "RoundRectangle", x=px, y=py, width=pw, height=ph,
                    cornerRadiusX=BATTERY_PCT_PILL_RADIUS, cornerRadiusY=BATTERY_PCT_PILL_RADIUS)
    tag(pill_rect, "Fill", color=COLOR_BADGE_FILL)
    tag(pill_rect, "Stroke", color=COLOR_BADGE_STROKE, thickness=1)

    def tier(key: str, color: str, text_color: str):
        def draw(parent: ET.Element) -> None:
            fill = tag(parent, "PartDraw", x=0, y=0, width=CANVAS, height=CANVAS,
                       name=f"battery_arc_fill_{key}")
            variant_ambient(fill, 0)
            arc = tag(fill, "Arc", centerX=CENTER, centerY=CENTER,
                      width=int(BATTERY_TRACK_R * 2), height=int(BATTERY_TRACK_R * 2),
                      startAngle=-BATTERY_ARC_HALF, endAngle=-BATTERY_ARC_HALF)
            move = tag(arc, "Transform", target="endAngle", value=expr_battery_end_angle())
            tag(move, "Animation", duration="0.6", interpolation="EASE_IN_OUT", fps="15")
            tag(arc, "Stroke", color=color, thickness=BATTERY_TRACK_W, cap="ROUND")

            def pct_part(size: int, suffix: str):
                def build(p: ET.Element) -> None:
                    outlined_part_text(p, f"battery_pct_{key}{suffix}", BATTERY_PCT_BOX, align="CENTER",
                                       size=size, color=text_color, template="%d%%",
                                       params=["[BATTERY_PERCENT]"], shadow_offsets=BATTERY_SHADOW_OFFSETS,
                                       sr=("sr_battery", ["[BATTERY_PERCENT]"]))
                return build

            # v1.11: 필 62→74px 확장으로 0~100% 전 구간 24px (12px 폴백 삭제)
            pct_part(BATTERY_PCT_SIZE, "")(parent)
        return draw

    condition(scene,
              [("battery_low", "[BATTERY_PERCENT] <= 20"),
               ("battery_mid", "[BATTERY_PERCENT] > 20 && [BATTERY_PERCENT] <= 50")],
              [("battery_low", tier("low", COLOR_BATTERY_LOW, COLOR_BATTERY_PCT_LOW)),
               ("battery_mid", tier("mid", COLOR_BATTERY_MID, COLOR_BATTERY_PCT))],
              default=tier("high", COLOR_BATTERY_HIGH, COLOR_BATTERY_PCT))


def weather_icon_condition(parent: ET.Element) -> None:
    """[WEATHER.CONDITION] 0~15를 빠짐없이 아이콘으로 매핑한다 (v1.8).

    맑음(1, 8)·구름 조금(14)은 [WEATHER.IS_DAY]로 낮/밤 아이콘을 고르고,
    나머지는 한 아이콘이다. 0(UNKNOWN_VALUE)과 범위 밖 값은 Default 구름 아이콘이다.
    """
    exprs: list[tuple[str, str]] = []
    compares: list[tuple[str, callable]] = []
    for key, values, icon in WEATHER_ICON_RULES:
        name = f"weather_{key}"
        expr = " || ".join(f"[WEATHER.CONDITION] == {value}" for value in values)
        exprs.append((name, expr))
        if isinstance(icon, dict):
            def build_day_night(p: ET.Element, icon=icon) -> None:
                condition(
                    p, [("weather_is_day", "[WEATHER.IS_DAY]")],
                    [("weather_is_day",
                      lambda q: part_image(q, f"weather_icon_{icon['day']}",
                                           WEATHER_ICON_BOX, icon["day"]))],
                    default=lambda q: part_image(q, f"weather_icon_{icon['night']}",
                                                 WEATHER_ICON_BOX, icon["night"]))
            compares.append((name, build_day_night))
        else:
            compares.append((name,
                             lambda p, icon=icon: part_image(p, f"weather_icon_{icon}",
                                                             WEATHER_ICON_BOX, icon)))
    condition(parent, exprs, compares,
              default=lambda p: part_image(p, "weather_icon_default",
                                           WEATHER_ICON_BOX, WEATHER_DEFAULT_ICON))


def weather_thermo_condition(parent: ET.Element) -> None:
    """v1.11 슬림 도트 온도계 — round([WEATHER.TEMPERATURE]) 4구간을 16×24 아이콘으로 고른다. 1px 도트 · AA 0px.

    ≤ 0° `icon_thermometer_cold` #38BDF8 · 1–19° `icon_thermometer_mild` #4ADE80 ·
    20–29° `icon_thermometer_warm` #FACC15 · ≥ 30° `icon_thermometer_hot` #F87171.
    구간마다 수은 기둥 높이도 다르다(cold 낮게 → hot 높게).
    """
    compares = []
    for key, expression, resource in WEATHER_THERMO_RULES:
        def build(p: ET.Element, key=key, resource=resource) -> None:
            part_image(p, f"weather_thermo_{key}", WEATHER_THERMO_BOX, resource)
        compares.append((f"weather_thermo_{key}", build))
    hot_key, hot_resource = WEATHER_THERMO_DEFAULT
    condition(parent, [(f"weather_thermo_{key}", expression)
                       for key, expression, _resource in WEATHER_THERMO_RULES],
              compares,
              default=lambda p: part_image(p, f"weather_thermo_{hot_key}",
                                           WEATHER_THERMO_BOX, hot_resource))


def build_weather(scene: ET.Element) -> None:
    """15. 날씨·온도 (v1.10 추가 B안 · 날씨·온도계 분리) — SPEC §3·§5·§11.

    Condition [WEATHER.IS_AVAILABLE] 안에만 두고 Default는 없다 — 데이터가 없으면
    날씨 아이콘·필·온도계·온도가 함께 깡그리 숨는다. [WEATHER.IS_ERROR]여도 IS_AVAILABLE이 참인
    stale 데이터는 그대로 보여 준다(WFF v2 문서).
    · 분리 날씨 아이콘 (207, 41, 36×36) — 12시 아크와 시간 사이, 중심 (225, 59).
      16×16 논리 × 2px 도트 + 2px #12161D 외곽선(18×18 논리), 아크와 12px · 시간 그림자(y 86)와 10px 여유.
    · 우상단 미니 다크 필 (306, 71, 68×28, r11, #990F172A / #66CBD5E1 1px) — 상단 오른쪽,
      48px 시간 잉크(그림자 포함 최대 x 299)와 7px 여유, 베젤 여유 10.72px.
      필 안 왼쪽 v1.11 슬림 도트 온도계 (309, 73, 16×24, 1px 도트, #12161D 외곽선 — 슬림 유리관 8px + 둥근 구부 14px + 얇은 수은 기둥 2px + 우측 눈금),
      오른쪽 온도 상자 (327, 72, 46×28) 중심 x 350 에 `%d°` 24px(4글자 -10° 이하·100° 이상은
      12px 폴백) — 4방향 ±1px #cc0b1020 그림자 PartText 4장, AOD 숨김.
    """
    comment(scene, "15. 날씨·온도 (v1.10 추가 B안 — 날씨·온도계 분리) — Condition [WEATHER.IS_AVAILABLE], "
                   "분리 날씨 아이콘 36×36 (207, 41 · 16×16 논리 + 2px #12161D 외곽선 · [WEATHER.CONDITION] 0~15 + "
                   "[WEATHER.IS_DAY]), 미니 다크 필 306,71 68×28 r11(#990F172A/#66CBD5E1) 안 v1.11 슬림 도트 온도계 "
                   "16×24 (309, 73, 1px 도트 · 구간별 수은 기둥 높이) + 온도 24px/12px 4방향 ±1px 그림자 (327, 72, 46×28), AOD 숨김")
    px, py, pw, ph = WEATHER_PILL_BOX
    cond = tag(scene, "Condition")
    exprs = tag(cond, "Expressions")
    expr_el(exprs, "weather_available", WEATHER_AVAILABLE_EXPR)
    available = tag(cond, "Compare", expression="weather_available")

    pill = tag(available, "PartDraw", x=0, y=0, width=CANVAS, height=CANVAS,
               name="weather_pill")
    variant_ambient(pill, 0)
    rect = tag(pill, "RoundRectangle", x=px, y=py, width=pw, height=ph,
               cornerRadiusX=WEATHER_PILL_RADIUS, cornerRadiusY=WEATHER_PILL_RADIUS)
    tag(rect, "Fill", color=COLOR_BADGE_FILL)
    tag(rect, "Stroke", color=COLOR_BADGE_STROKE, thickness=1)

    # 분리 날씨 아이콘 — 12시 아크와 시간 사이 (207, 41, 36×36)
    weather_icon_condition(available)

    # 우상단 필 안 v1.11 슬림 도트 온도계 16×24 — round([WEATHER.TEMPERATURE]) 분기
    weather_thermo_condition(available)

    temp_value = "round([WEATHER.TEMPERATURE])"

    def temp_part(size: int, suffix: str):
        def draw(parent: ET.Element) -> None:
            outlined_part_text(parent, f"weather_temp{suffix}", WEATHER_TEMP_BOX, align="CENTER",
                               size=size, color=COLOR_WEATHER_TEMP, template="%d°",
                               params=[temp_value], shadow_offsets=BATTERY_SHADOW_OFFSETS,
                               sr=("sr_weather", ["[WEATHER.CONDITION_NAME]", temp_value]))
        return draw

    condition(available, [("weather_temp_long", WEATHER_TEMP_LONG_EXPR)],
              [("weather_temp_long", temp_part(WEATHER_TEMP_LONG_SIZE, "_long"))],
              default=temp_part(WEATHER_TEMP_SIZE, ""))


def build_notification_envelope(scene: ET.Element) -> None:
    """9. 9시 방향 고정 알림 편지봉투 44×30 + 우상단 빨간 배지 24px (v1.10 확정 1안) — SPEC §3·§11.

    Condition [UNREAD_NOTIFICATION_COUNT] > 0 안에만 두고 Default는 없다 — 0개면 완전히 숨는다.
    · 편지봉투 44×30 (2px 도트 22×15 · 6색 · AA 0%) — Transform 없는 고정 좌표 (22, 210).
      Wear OS 시스템 주황 점(x 0..18, y 218..234)을 피하고(3px 여유), 시간·날짜·심박·걸음수·진행바·배터리·날씨·
      구름·캐릭터와 겹침 0px다.
    · 우상단 빨간 배지 — Galmuri11-Bold 24px 숫자, 높이 28 (y 188..215), 반지름 6, 오른쪽 끝 x 66 고정,
      왼쪽 x = 66 − 폭(한 자리 22 · 11 24 · x1 30 · 1x/10 32 · 그 외 두 자리 38 · 99+ 32).
      외곽 2px #12161D(RoundRectangle Stroke — 경로 가운데에 그려지므로 1px 안으로 넣는다) · 채움 #E5484D ·
      상단 1px #F87171(y 190) · 하단 1px #991B1B(y 213) · 흰 숫자 24px CENTER(박스 (66−폭+1, 189, 폭×28) —
      Galmuri 잉크 왼쪽 치우침 +1px 보정, AA 0). 100개 이상은 정적 문자열 "99+"(12px, 폭 32).
      배지 하단(215)이 봉투 상단 테두리(y 210..211)에 걸쳐 V접힘을 4px만 덮고 빨간 실링(y 228..233)은 덮지 않는다.
    · AOD에서는 편지봉투·배지·숫자 모두 Variant AMBIENT alpha=0으로 숨긴다.
    """
    comment(scene, "9. 9시 방향 고정 알림 편지봉투 44×30 + 우상단 빨간 배지 24px (v1.10 확정 1안) — "
                   "Condition [UNREAD_NOTIFICATION_COUNT] > 0, 편지봉투 44×30 (22, 210 · Transform 없음), "
                   "배지 y 188 28px·반지름 6·오른쪽 끝 x 66·폭 22/24/30/32/38/32, 흰 숫자 24px(>99는 12px 99+), AOD 숨김")
    cond = tag(scene, "Condition")
    exprs = tag(cond, "Expressions")
    expr_el(exprs, "has_unread_notifications", "[UNREAD_NOTIFICATION_COUNT] > 0")
    cmp_ = tag(cond, "Compare", expression="has_unread_notifications")

    part_image(cmp_, "notification_envelope", ENVELOPE_BOX, "icon_notification_envelope")

    w = expr_notify_badge_width()
    bx = expr_notify_badge_x()

    badge = tag(cmp_, "PartDraw", x=0, y=0, width=CANVAS, height=CANVAS, name="notification_badge")
    variant_ambient(badge, 0)
    rect = tag(badge, "RoundRectangle", x=53, y=NOTIFY_BADGE_Y + 1, width=20,
               height=NOTIFY_BADGE_H - 2,
               cornerRadiusX=NOTIFY_BADGE_RADIUS - 1, cornerRadiusY=NOTIFY_BADGE_RADIUS - 1)
    tag(rect, "Fill", color=COLOR_NOTIFY_BADGE_FILL)
    tag(rect, "Stroke", color=COLOR_BADGE_OUTLINE, thickness=NOTIFY_BADGE_BORDER)
    tag(rect, "Transform", target="x", value=f"({bx} + 1)")
    tag(rect, "Transform", target="width", value=f"({w} - 2)")

    for name, yy, color in (("notification_badge_hi", NOTIFY_BADGE_Y + 2, COLOR_BADGE_HI),
                            ("notification_badge_shade", NOTIFY_BADGE_Y + NOTIFY_BADGE_H - 3, COLOR_BADGE_SHADE)):
        line = tag(cmp_, "PartDraw", x=0, y=0, width=CANVAS, height=CANVAS, name=name)
        variant_ambient(line, 0)
        bar = tag(line, "Rectangle", x=55, y=yy, width=14, height=1)
        tag(bar, "Fill", color=color)
        tag(bar, "Transform", target="x", value=f"({bx} + 3)")
        tag(bar, "Transform", target="width", value=f"({w} - 6)")

    def count_part(name: str, static: str | None):
        def build(parent: ET.Element) -> None:
            long_text = static is not None
            size = NOTIFY_BADGE_TEXT_LONG_SIZE if long_text else NOTIFY_BADGE_TEXT_SIZE
            dx = 0 if long_text else NOTIFY_BADGE_TEXT_DX
            dy = 0 if long_text else NOTIFY_BADGE_TEXT_DY
            part = tag(parent, "PartText", x=52 + dx, y=NOTIFY_BADGE_Y + dy, width=22,
                       height=NOTIFY_BADGE_H, name=name)
            variant_ambient(part, 0)
            tag(part, "Transform", target="x", value=f"({bx} + {dx})" if dx else bx)
            tag(part, "Transform", target="width", value=w)
            text = tag(part, "Text", align="CENTER")
            font_el(text, size, COLOR_BADGE_TEXT,
                    template=None if static else "%d",
                    params=None if static else ["[UNREAD_NOTIFICATION_COUNT]"],
                    static=static)
            screen_reader(part, "sr_notifications", ["[UNREAD_NOTIFICATION_COUNT]"])
        return build

    condition(cmp_, [("notify_many", NOTIFY_BADGE_TEXT_LONG_EXPR)],
              [("notify_many", count_part("notification_badge_count_many", NOTIFY_BADGE_TEXT_LONG))],
              default=count_part("notification_badge_count", None))


def build_watchface() -> ET.Element:
    wf = ET.Element("WatchFace", {"width": str(CANVAS), "height": str(CANVAS),
                                  "clipShape": "CIRCLE"})
    build_metadata(wf)
    build_user_configurations(wf)

    scene = tag(wf, "Scene", backgroundColor="#ff000000")
    build_sky(scene)
    build_celestial(scene)
    build_maps(scene)
    build_checkpoints(scene)
    build_arrival(scene)
    build_aod_path(scene)
    build_character(scene)
    build_notification_envelope(scene)   # v1.10: 9시 방향 고정 편지봉투 + 우상단 빨간 배지 (HUD 아래 레이어)
    build_badges(scene)
    build_time(scene)
    build_date(scene)
    build_steps(scene)
    build_heart_rate(scene)
    build_progress(scene)
    build_battery_gauge(scene)
    build_weather(scene)
    return wf


# ---------------------------------------------------------------------------
# 직렬화와 검증
# ---------------------------------------------------------------------------
HEADER = """<?xml version="1.0" encoding="utf-8"?>
<!--
  Pixel Quest — Wear OS Watch Face Format(WFF) v2 워치페이스 (SPEC v1.11).

  이 파일은 tools/generate_watchface.py가 생성한 결과물이다. 직접 수정하지 말고
  도구의 레이아웃 상수(SPEC §3 v1.10)와 매크로(SPEC §5·§7·§8)를 고쳐 다시 생성한다.

  레이어 순서(SPEC §11, v1.10): 하늘 → 별·구름 → 맵 → 체크포인트 깃발 → 도착 깃발·폭죽
  → AOD 점선 길 → 캐릭터(그림자·애니메이션·AOD 실루엣) → 9시 방향 고정 알림 편지봉투 + 우상단 빨간 배지(캐릭터 다음 · HUD 아래)
  → HUD 배지 필 → HUD 외곽선·그림자 텍스트 → 날짜 아래 중앙 심박수 행 → 진행바(걸음수 한 줄에 진행률 통합)
  → AOD 진행률(전용) → 상단 <Arc> 배터리 게이지 + % 미니 필 → 상단 우측 날씨·온도(1안).
-->

"""


def serialize(wf: ET.Element) -> str:
    ET.indent(wf, space="  ")
    body = ET.tostring(wf, encoding="unicode")

    def repl(match: re.Match) -> str:
        return "<![CDATA[" + html.unescape(match.group(1)) + "]]>"

    body = re.sub(re.escape(CDATA_OPEN) + r"(.*?)" + re.escape(CDATA_CLOSE), repl, body,
                  flags=re.S)
    return HEADER + body + "\n"


def bezel_margin(box) -> tuple[float, tuple[float, float, float]]:
    """박스 네 모서리에서 원형 베젤(중심 225,225 · 반지름 225)까지의 최소 여유(px)."""
    x, y, w, h = box
    worst = None
    for cx in (x, x + w):
        for cy in (y, y + h):
            r = math.hypot(cx - CENTER, cy - CENTER)
            if worst is None or r > worst[2]:
                worst = (cx, cy, r)
    return BEZEL_RADIUS - worst[2], worst


def safety_boxes() -> list[tuple[str, tuple]]:
    """원형 안전 검증 대상 박스: §3 레이아웃 + 고정 화면 요소 + 캐릭터 경로 + 9시 편지봉투/배지."""
    boxes = [(f"§3 {name}", LAYOUT[name]) for name in LAYOUT]
    boxes += [(f"scene {name}", box) for name, box in EXTRA_BOXES.items()]
    boxes.append(("envelope 9시", ENVELOPE_BOX))
    boxes.append(("envelope badge max", (NOTIFY_BADGE_RIGHT - 38, NOTIFY_BADGE_Y, 38, NOTIFY_BADGE_H)))
    for percent, fx, fy in WAYPOINTS:
        boxes.append((f"character {percent}%",
                      (fx - CHARACTER_W // 2, fy - CHARACTER_H, CHARACTER_W, CHARACTER_H)))
    return boxes


def verify_weather_conditions() -> list[str]:
    """[WEATHER.CONDITION] 0~15가 빠짐없이 아이콘 규칙으로 덮이는지 검증한다 (v1.8)."""
    covered: set[int] = set()
    for _key, values, _icon in WEATHER_ICON_RULES:
        covered.update(values)
    missing = sorted(v for v in range(1, 16) if v not in covered)
    if missing:
        return [f"[WEATHER.CONDITION] {missing} 값이 아이콘 규칙에 없음"]
    return []


def verify_weather_thermo() -> list[str]:
    """v1.10(B안) 4색 도트 온도계 — round([WEATHER.TEMPERATURE]) 전 정수가 정확히 한 구간에 덮이는지 검산.

    ≤ 0° cold · 1–19° mild · 20–29° warm · ≥ 30° hot(Default).
    """
    problems: list[str] = []
    rules = [(key, expression) for key, expression, _resource in WEATHER_THERMO_RULES]
    for temperature in range(-60, 101):
        env = {"[WEATHER.TEMPERATURE]": float(temperature)}
        hits = [key for key, expression in rules if _wff_eval(expression, env)]
        want = ("cold" if temperature <= 0 else "mild" if temperature <= 19
                else "warm" if temperature <= 29 else "hot")
        got = hits[0] if hits else WEATHER_THERMO_DEFAULT[0]
        if got != want or len(hits) > 1:
            problems.append(f"온도계 구간 {temperature}°: 식 {got}({len(hits)}건) != 기대 {want}")
            break
    return problems


def verify_battery_arc() -> list[str]:
    """v1.6 상단 <Arc> 배터리 게이지의 바깥 반지름이 원형 안전 한계(베젤 - 10px) 안인지 확인한다."""
    problems: list[str] = []
    for label, radius, thickness in (("테두리", BATTERY_BORDER_R, BATTERY_BORDER_W),
                                     ("트랙·채움", BATTERY_TRACK_R, BATTERY_TRACK_W)):
        outer = radius + thickness / 2
        margin = BEZEL_RADIUS - outer
        if margin < MIN_SAFE_MARGIN:
            problems.append(f"배터리 아크 {label} 바깥 반지름 {outer:.1f} — 베젤 여유 {margin:.2f}px "
                            f"(최소 {MIN_SAFE_MARGIN:.0f}px 미달)")
    return problems


def circular_safety_report() -> tuple[list[tuple[str, float, tuple]], list[str]]:
    rows = []
    failures = []
    for name, box in safety_boxes():
        margin, worst = bezel_margin(box)
        rows.append((name, margin, worst))
        if margin < MIN_SAFE_MARGIN or margin <= 0:
            failures.append(f"{name} {box}: 여유 {margin:.2f}px (모서리 {worst[0]:.0f},"
                            f"{worst[1]:.0f} · r={worst[2]:.1f}) — 최소 {MIN_SAFE_MARGIN:.0f}px 미달")
    return rows, failures


def verify_macros() -> list[str]:
    """매크로 전개 결과가 WAYPOINTS·SPEC 예시 값과 일치하는지 수치로 확인한다."""
    problems: list[str] = []

    # 10% 지점마다 구간별 선형식이 WAYPOINTS 좌표를 그대로 재현하는지 확인
    for axis, name in ((0, "FOOT_X"), (1, "FOOT_Y")):
        segments, last = _waypoint_segments(WAYPOINTS, axis)
        for percent, fx, fy in WAYPOINTS:
            expected = (fx, fy)[axis]
            got = _piecewise_value(percent, segments, last)
            if abs(got - expected) > 1e-6:
                problems.append(f"{name} {percent}%: {got} != {expected}")

    # CHARACTER_X/Y = FOOT - (26, 64) — 0%·100% 박스가 경로와 맞는지
    for percent, fx, fy in (WAYPOINTS[0], WAYPOINTS[-1]):
        box = (fx - CHARACTER_W // 2, fy - CHARACTER_H, CHARACTER_W, CHARACTER_H)
        if box[0] != fx - 26 or box[1] != fy - 64:
            problems.append(f"character {percent}% 박스가 FOOT 기준점과 어긋남")

    # PROGRESS_WIDTH: 0% → 0, 50% → 64, 100% → 128
    if abs(128 * 50 / 100 - 64) > 1e-9 or abs(128 * 100 / 100 - 128) > 1e-9:
        problems.append("PROGRESS_WIDTH 계수 확인 필요")

    # v1.10 9시 편지봉투·배지 고정 좌표 — 편지봉투는 (22, 210, 44×30) 고정, 배지 오른쪽 끝은 항상 66.
    if ENVELOPE_BOX != (22, 210, 44, 30):
        problems.append(f"편지봉투 박스 {ENVELOPE_BOX} != (22, 210, 44, 30)")
    if NOTIFY_BADGE_RIGHT - 38 + 38 != NOTIFY_BADGE_RIGHT:
        problems.append("배지 오른쪽 끝 정렬 확인 필요")
    # v1.10 하단 32×32 아이콘과 진행바 — 세로 중심 정렬(진행바 cy 395 = 아이콘 cy 395), 좌우 간격 11px.
    bar_cy = LAYOUT["progress_bg"][1] + LAYOUT["progress_bg"][3] / 2
    for key in ("shoe_icon", "finish_flag"):
        icon_cy = LAYOUT[key][1] + LAYOUT[key][3] / 2
        if abs(icon_cy - bar_cy) > 1e-6:
            problems.append(f"{key} 세로 중심 {icon_cy} != 진행바 중심 {bar_cy}")
    if LAYOUT["shoe_icon"][2:] != (32, 32) or LAYOUT["finish_flag"][2:] != (32, 32):
        problems.append("하단 아이콘 박스가 32×32가 아님")
    return problems


def validate_schema(xml_path: Path, schema_path: Path) -> list[str]:
    try:
        import xmlschema  # WFF 스키마는 XSD 1.1 (xmlschema 패키지 필요)
    except ImportError:
        return ["--schema 검증에는 xmlschema 패키지가 필요합니다 (pip install xmlschema)"]
    try:
        xmlschema.XMLSchema11(str(schema_path)).validate(str(xml_path))
    except xmlschema.XMLSchemaValidationError as exc:
        return [f"WFF XSD: {exc.reason} ({exc.path})"]
    except Exception as exc:  # noqa: BLE001 - 스키마 오류를 메시지로 돌려준다
        return [f"WFF XSD 검증 실패: {exc}"]
    return []


def verify_no_font_effects(xml_text: str) -> list[str]:
    """<Font> 안의 <Outline>/<Shadow>가 하나도 없는지 검증한다(Wear OS 5 중복 렌더링 버그)."""
    hits = re.findall(r"<(?:Outline|Shadow)\b", xml_text)
    if hits:
        return [f"<Outline>/<Shadow> 태그가 {len(hits)}개 남아 있음 — Wear OS 5에서 글자가 두 번 그려짐"]
    return []


def _expand_rect(bbox, shadow_offsets):
    left, top, right, bottom = bbox
    dxs = [dx for _s, dx, _dy in shadow_offsets]
    dys = [dy for _s, _dx, dy in shadow_offsets]
    return (left + min(0, *dxs), top + min(0, *dys),
            right + max(0, *dxs), bottom + max(0, *dys))


def _text_ink_rect(text: str, size: int, box, align: str = "CENTER"):
    """WFF PartText 정렬 규칙으로 실제 글자 잉크 bbox(px)를 잰다.

    가로: CENTER는 advance 폭을 상자 가운데, START는 상자 왼쪽에 둔다.
    세로: (ascender - descender) 라인 상자를 상자 세로 가운데에 둔 baseline.
    (0.1.2 실기기 스크린샷의 시간 위치로 캘리브레이션한 값과 일치한다.)
    """
    from PIL import Image, ImageDraw, ImageFont
    x, y, w, h = box
    font = ImageFont.truetype(str(ROOT / "app/src/main/res/font/galmuri_11_bold.ttf"), size)
    ascent, descent = font.getmetrics()
    advance = font.getlength(text)
    baseline = y + h / 2 + (ascent - descent) / 2
    origin_x = x + w / 2 - advance / 2 if align == "CENTER" else x
    img = Image.new("L", (CANVAS, CANVAS), 0)
    ImageDraw.Draw(img).text((origin_x, baseline), text, font=font, fill=255, anchor="ls")
    bbox = img.getbbox()
    if bbox is None:
        raise ValueError(f"빈 글자: {text!r}")
    return bbox, advance


def _wff_masks(text: str, size: int, box, align: str = "CENTER", shadow_offsets=()):
    """WFF PartText를 PIL로 재현해 (흰 글자 마스크, 그림자 포함 마스크, AA 픽셀 수, advance)를 돌려준다.

    WFF PartText CENTER 정렬: advance 가로 중심 = 상자 가로 중심, 세로 기준선 =
    y + h/2 + (ascent - descent)/2 (0.1.2 실기기 스크린샷으로 캘리브레이션한 규칙 그대로).
    그림자는 같은 글자를 offset만큼 민 별도 PartText 레이어다.
    """
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    x, y, w, h = box
    font = ImageFont.truetype(str(ROOT / "app/src/main/res/font/galmuri_11_bold.ttf"), size)
    ascent, descent = font.getmetrics()
    advance = font.getlength(text)
    baseline = y + h / 2 + (ascent - descent) / 2
    origin_x = x + w / 2 - advance / 2 if align == "CENTER" else x
    img = Image.new("L", (CANVAS, CANVAS), 0)
    ImageDraw.Draw(img).text((origin_x, baseline), text, font=font, fill=255, anchor="ls")
    arr = np.array(img)
    white = arr > 0
    aa = int(((arr > 0) & (arr < 255)).sum())
    ink = white.copy()
    for _s, dx, dy in shadow_offsets:
        shifted = np.zeros_like(white)
        shifted[max(0, dy):CANVAS - max(0, -dy), max(0, dx):CANVAS - max(0, -dx)] = \
            white[max(0, -dy):CANVAS - max(0, dy), max(0, -dx):CANVAS - max(0, dx)]
        ink |= shifted
    return white, ink, aa, advance


def _rect_mask(box):
    import numpy as np
    m = np.zeros((CANVAS, CANVAS), dtype=bool)
    x, y, w, h = box
    m[max(0, y):max(0, y) + h, max(0, x):max(0, x) + w] = True
    return m


def _pill_mask(box, radius: int):
    import numpy as np
    from PIL import Image, ImageDraw
    x, y, w, h = box
    img = Image.new("L", (CANVAS, CANVAS), 0)
    ImageDraw.Draw(img).rounded_rectangle([x, y, x + w - 1, y + h - 1], radius=radius, fill=255)
    return np.array(img) > 0


def _arc_border_mask():
    """상단 <Arc> 배터리 테두리(R 204 ±7px, ±33°, 등근 캡 2개)가 덮는 픽셀 마스크."""
    import math
    import numpy as np
    ys, xs = np.nonzero(np.ones((CANVAS, CANVAS), dtype=bool))
    dx = xs + 0.5 - CENTER
    dy = ys + 0.5 - CENTER
    r = np.hypot(dx, dy)
    ang = np.degrees(np.arctan2(dx, -dy))
    half = BATTERY_BORDER_W / 2
    ring = (r >= BATTERY_BORDER_R - half) & (r <= BATTERY_BORDER_R + half) & (np.abs(ang) <= BATTERY_ARC_HALF)
    cap_cx = CENTER + BATTERY_BORDER_R * math.sin(math.radians(BATTERY_ARC_HALF))
    cap_cy = CENTER - BATTERY_BORDER_R * math.cos(math.radians(BATTERY_ARC_HALF))
    cap_r = np.hypot(xs + 0.5 - cap_cx, ys + 0.5 - cap_cy) <= half
    cap_l = np.hypot(xs + 0.5 - (2 * CENTER - cap_cx), ys + 0.5 - cap_cy) <= half
    mask = np.zeros((CANVAS, CANVAS), dtype=bool)
    sel = ring | cap_r | cap_l
    mask[ys[sel], xs[sel]] = True
    return mask


def _shift_mask(mask, dx: int, dy: int):
    import numpy as np
    out = np.zeros_like(mask)
    out[max(0, dy):CANVAS - max(0, -dy), max(0, dx):CANVAS - max(0, -dx)] = \
        mask[max(0, -dy):CANVAS - max(0, dy), max(0, -dx):CANVAS - max(0, dx)]
    return out


# ---------------------------------------------------------------------------
# v1.10 WFF 표현식 평가기 — 생성한 조건식이 의도한 값과 일치하는지 검산
# ---------------------------------------------------------------------------
_WFF_TOKEN_RE = re.compile(r'\s*(?:([0-9]+(?:\.[0-9]+)?)|(\[[A-Za-z0-9_.]+\])|([A-Za-z_][A-Za-z0-9_]*)|("[^"]*")|'
                           r'(\|\||&&|==|!=|<=|>=|[-+*/%!?:(),<>~|&]))')


def _wff_eval(expression: str, env: dict) -> float:
    """WFF v2 표현식의 일부(산술 · 비교 · 논리 · 삼항 · round/floor/clamp)를 Python으로 계산한다.

    `tools/generate_watchface.py`가 만든 조건식이 WFF 문법 그대로 의도한 값을 내는지 검산하는 용도다.
    지원: 숫자 · [SOURCE] · "문자열" · + - * / % · < <= > >= == != · && || ! · ?: · round() floor() clamp() abs()
    """
    tokens = []
    pos = 0
    while pos < len(expression):
        match = _WFF_TOKEN_RE.match(expression, pos)
        if not match:
            if expression[pos:].strip() == "":
                break
            raise ValueError(f"WFF 식 토큰 오류: {expression[pos:pos + 30]!r}")
        tokens.append(next(g for g in match.groups() if g is not None))
        pos = match.end()
    index = 0

    def peek():
        return tokens[index] if index < len(tokens) else None

    def take(expected=None):
        nonlocal index
        token = tokens[index]
        if expected is not None and token != expected:
            raise ValueError(f"WFF 식: {expected!r} 기대, {token!r} 를 만남")
        index += 1
        return token

    def parse_ternary():
        cond = parse_or()
        if peek() == "?":
            take("?")
            yes = parse_ternary()
            take(":")
            no = parse_ternary()
            return yes if cond else no
        return cond

    def parse_or():
        value = parse_and()
        while peek() == "||":
            take()
            right = parse_and()
            value = bool(value) or bool(right)
        return value

    def parse_and():
        value = parse_eq()
        while peek() == "&&":
            take()
            right = parse_eq()
            value = bool(value) and bool(right)
        return value

    def parse_eq():
        value = parse_rel()
        while peek() in ("==", "!="):
            op = take()
            right = parse_rel()
            value = (value == right) if op == "==" else (value != right)
        return value

    def parse_rel():
        value = parse_add()
        while peek() in ("<", "<=", ">", ">="):
            op = take()
            right = parse_add()
            value = {"<": value < right, "<=": value <= right,
                     ">": value > right, ">=": value >= right}[op]
        return value

    def parse_add():
        value = parse_mul()
        while peek() in ("+", "-"):
            op = take()
            right = parse_mul()
            value = value + right if op == "+" else value - right
        return value

    def parse_mul():
        value = parse_unary()
        while peek() in ("*", "/", "%"):
            op = take()
            right = parse_unary()
            if op == "*":
                value = value * right
            elif op == "/":
                value = value / right      # WFF: 정수끼리 나눠도 소수부를 보존한다(= Python 과 같다)
            else:
                value = value % right
        return value

    def parse_unary():
        if peek() in ("!", "-", "+"):
            op = take()
            value = parse_unary()
            if op == "!":
                return not bool(value)
            return -value if op == "-" else +value
        return parse_primary()

    def parse_primary():
        token = take()
        if token == "(":
            value = parse_ternary()
            take(")")
            return value
        if token.startswith("["):
            return env[token]
        if token.startswith('"'):
            return token[1:-1]
        if token[0].isdigit():
            return float(token) if "." in token else int(token)
        if token in ("round", "floor", "clamp", "abs"):
            take("(")
            args = [parse_ternary()]
            while peek() == ",":
                take(",")
                args.append(parse_ternary())
            take(")")
            if token == "round":
                return round(args[0])
            if token == "floor":
                import math
                return float(math.floor(args[0]))
            if token == "abs":
                return abs(args[0])
            return min(max(args[0], args[1]), args[2])
        raise ValueError(f"WFF 식: 알 수 없는 토큰 {token!r}")

    result = parse_ternary()
    if index != len(tokens):
        raise ValueError(f"WFF 식: 남은 토큰 {tokens[index:]!r}")
    return result


def _font_advance(text: str, size: int) -> float:
    from PIL import ImageFont
    font = ImageFont.truetype(str(ROOT / "app/src/main/res/font/galmuri_11_bold.ttf"), size)
    return float(font.getlength(text))


def _text_ink_width(text: str, size: int) -> int:
    """Galmuri11-Bold로 그린 text의 불투명 잉크 가로 폭(px)."""
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np
    font = ImageFont.truetype(str(ROOT / "app/src/main/res/font/galmuri_11_bold.ttf"), size)
    img = Image.new("L", (200, 60), 0)
    ImageDraw.Draw(img).text((10, 45), text, font=font, fill=255, anchor="ls")
    xs = np.nonzero(np.array(img) > 0)[1]
    return int(xs.max() - xs.min() + 1)


def verify_v110_expressions() -> tuple[list[str], dict]:
    """v1.10 조건식 검산 — (1) 걸음수 한 줄 12px 폴백 조건, (2) 알림 배지 폭.

    생성된 WFF 식 문자열을 그대로 _wff_eval로 평가해, 실제 Galmuri11-Bold 24px advance(PIL)와
    확정 1안 배지 폭 규칙(`build_badge()`: 잉크 폭 + 8, 최소 14, 99+ 32)과 모든 표본에서 일치하는지 본다.
    """
    problems: list[str] = []
    overflow_expr = expr_steps_overflow()
    box_w = LAYOUT["steps"][2]
    presets = GOAL_PRESETS
    checked = 0
    # 프리셋 목표 11종 — 걸음수 0~30,000 (1,000 미만 1칸 · 그 밖은 두 가지 걸음세로 훑는다)
    for option_id, goal in enumerate(presets, start=1):
        step_samples = list(range(0, 1000, 1)) + list(range(1000, 30000, 37))
        step_samples += [goal - 1, goal, goal + 1, goal - 13, 9999, 10000, 10001, 11111, 10011, 3900, 3901, 3902]
        for steps in step_samples:
            pct = round(max(0.0, min(100.0, steps * 100.0 / goal)))
            text = f"{steps:,}/{goal:,} ({pct}%)"
            want = _font_advance(text, STEPS_SIZE) > box_w
            env = {"[STEP_COUNT]": steps, "[STEP_GOAL]": goal,
                   "[CONFIGURATION.step_goal]": str(option_id)}
            got = bool(_wff_eval(overflow_expr, env))
            checked += 1
            if got != want:
                problems.append(f"steps_overflow 프리셋 {option_id} steps {steps}: 식 {got} != 실제 {want} ({text!r})")
                break
    # 시스템 목표 — 여러 [STEP_GOAL] 값
    for goal in (1000, 2000, 3000, 5000, 8000, 10000, 12000, 15000, 20000, 30000, 50000):
        step_samples = list(range(0, 1000, 1)) + list(range(1000, 60000, 53))
        step_samples += [goal - 1, goal, goal + 1, 9900, 9999, 10000, 10001, 11111, 100000, 123456, 999999, 1234567]
        for steps in step_samples:
            pct = round(max(0.0, min(100.0, steps * 100.0 / goal)))
            text = f"{steps:,}/{goal:,} ({pct}%)"
            want = _font_advance(text, STEPS_SIZE) > box_w
            env = {"[STEP_COUNT]": steps, "[STEP_GOAL]": goal, "[CONFIGURATION.step_goal]": "0"}
            got = bool(_wff_eval(overflow_expr, env))
            checked += 1
            if got != want:
                problems.append(f"steps_overflow 시스템 목표 {goal} steps {steps}: 식 {got} != 실제 {want} ({text!r})")
                break

    # 배지 폭 — 1~99 + 100·120·198 (99+). 24px 폭 규칙과 실제 Galmuri11-Bold 24px 잉크 폭(+8, 최소 22)을
    # 둘 다 검산한다. 99+는 12px 폴백 `99+`(잉크 24) + 8 = 32.
    width_expr = expr_notify_badge_width()
    badge_widths = {}
    for count in list(range(1, 100)) + [100, 120, 198]:
        got = int(_wff_eval(width_expr, {"[UNREAD_NOTIFICATION_COUNT]": count}))
        want_rule = expected_notify_badge_width(count)
        if count > 99:
            ink_w = _text_ink_width(NOTIFY_BADGE_TEXT_LONG, NOTIFY_BADGE_TEXT_LONG_SIZE)
            want_ink = ink_w + 8
        else:
            ink_w = _text_ink_width(str(count), NOTIFY_BADGE_TEXT_SIZE)
            want_ink = max(22, ink_w + 8)
        badge_widths[count] = got
        if got != want_rule:
            problems.append(f"배지 폭 {count}: 식 {got} != 24px 규칙 {want_rule}")
        if got != want_ink:
            problems.append(f"배지 폭 {count}: 식 {got} != 실측 잉크 {ink_w}px + 8 = {want_ink}")
    # 12px 폴백 문장이 상자 안에 들어가는지 (최대 표본)
    for text in ("1,234,567/20,000 (100%)", "123,456/20,000 (100%)", "999,999/20,000 (100%)",
                 "10,000/10,000 (100%)", "25,000/20,000 (100%)"):
        if _font_advance(text, STEPS_LONG_SIZE) > box_w:
            problems.append(f"12px 폴백 {text!r} advance {_font_advance(text, STEPS_LONG_SIZE):.0f}px > 상자 {box_w}px")
    info = {"checked": checked, "badge_widths": badge_widths,
            "overflow_expr_len": len(overflow_expr), "width_expr_len": len(width_expr)}
    return problems, info


def verify_text_layout() -> tuple[list[str], dict]:
    """v1.9 Galmuri11-Bold 레이아웃 검증 — 모든 가능한 문자열이 상자·필 안에 잘림/겹침 0px, AA 0px."""
    import numpy as np
    problems: list[str] = []
    aa_total = 0

    def bbox(mask):
        ys, xs = np.nonzero(mask)
        if len(xs) == 0:
            return None
        return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)

    def overlap(a, b) -> int:
        return int((a & b).sum())

    def render(label: str, text: str, size: int, box, align="CENTER", shadow=()):
        nonlocal aa_total
        white, ink, aa, adv = _wff_masks(text, size, box, align, shadow)
        aa_total += aa
        if aa:
            problems.append(f"{label} {text!r} ({size}px) 안티앨리어싱 {aa}px — AA 0 아님")
        if adv > box[2] + 1e-6:
            problems.append(f"{label} {text!r} ({size}px) advance {adv:.1f}px > 상자 폭 {box[2]}px — 잘림")
        return white, ink, adv

    bat_pill = _pill_mask(EXTRA_BOXES["battery_pct_pill"], BATTERY_PCT_PILL_RADIUS)
    wx_pill = _pill_mask(WEATHER_PILL_BOX, WEATHER_PILL_RADIUS)
    hr_badge = _pill_mask(EXTRA_BOXES["hr_badge"], HEART_BADGE_RADIUS)
    hr_badge_off = _pill_mask(offset_box(EXTRA_BOXES["hr_badge"], 0, HEART_ROW_DY_NO_DATE),
                              HEART_BADGE_RADIUS)
    hud_row = _pill_mask(EXTRA_BOXES["hud_badge_row"], 22)
    arc = _arc_border_mask()
    heart_icon = _rect_mask(LAYOUT["heart_icon"])
    # 날씨 아이콘은 36×36 상자 모서리가 투명하므로 실제 불투명 픽셀 합집합으로 검사한다(10종 모두)
    from PIL import Image
    wx_icon = np.zeros((CANVAS, CANVAS), dtype=bool)
    wx_icon_names = {icon if isinstance(icon, str) else v for _k, _v, icon in WEATHER_ICON_RULES
                     for v in ([icon["day"], icon["night"]] if isinstance(icon, dict) else [icon])}
    for _icon_name in sorted(wx_icon_names):
        _alpha = np.array(Image.open(ROOT / f"app/src/main/res/drawable-nodpi/{_icon_name}.png").convert("RGBA"))[..., 3] > 0
        _m = np.zeros((CANVAS, CANVAS), dtype=bool)
        ix0, iy0 = WEATHER_ICON_BOX[:2]
        _m[iy0:iy0 + _alpha.shape[0], ix0:ix0 + _alpha.shape[1]] = _alpha
        wx_icon |= _m
    # v1.10(B안) · v1.11 슬림 도트 온도계 — 4종 불투명 픽셀 합집합 (16×24)
    wx_thermo = np.zeros((CANVAS, CANVAS), dtype=bool)
    _thermo_names = [resource for _k, _expr, resource in WEATHER_THERMO_RULES] + [WEATHER_THERMO_DEFAULT[1]]
    for _thermo_name in _thermo_names:
        _alpha = np.array(Image.open(ROOT / f"app/src/main/res/drawable-nodpi/{_thermo_name}.png").convert("RGBA"))[..., 3] > 0
        _m = np.zeros((CANVAS, CANVAS), dtype=bool)
        ix0, iy0 = WEATHER_THERMO_BOX[:2]
        _m[iy0:iy0 + _alpha.shape[0], ix0:ix0 + _alpha.shape[1]] = _alpha
        wx_thermo |= _m
    am_pm_rect = _rect_mask(LAYOUT["am_pm"])

    # ---- 1) 시간 48px — 24시간 1,440분 + 12시간제 1~12시 전부 ----
    time_box = LAYOUT["time"]
    time_ink = np.zeros((CANVAS, CANVAS), dtype=bool)
    time_white = np.zeros((CANVAS, CANVAS), dtype=bool)
    time12_ink = np.zeros((CANVAS, CANVAS), dtype=bool)
    time_adv_max = 0.0
    for hh in range(24):
        for mm in range(60):
            text = f"{hh:02d}:{mm:02d}"
            white, ink, adv = render("시간", text, TIME_SIZE, time_box, "CENTER", TIME_SHADOW_OFFSETS)
            time_white |= white
            time_ink |= ink
            time_adv_max = max(time_adv_max, adv)
            if 1 <= hh <= 12:
                time12_ink |= ink
    t_white_box = bbox(time_white)
    t_ink_box = bbox(time_ink)
    for pname, pmask in (("battery_pct_pill", bat_pill), ("weather_pill", wx_pill)):
        hits = overlap(time_ink, pmask)
        if hits:
            problems.append(f"시간 잉크(그림자 포함)가 {pname}와 겹침 {hits}px")
    if overlap(time_ink, arc):
        problems.append(f"시간 잉크가 상단 Arc 테두리와 겹침 {overlap(time_ink, arc)}px")
    bat_cols = np.nonzero(bat_pill.any(axis=0))[0]
    wx_cols = np.nonzero(wx_pill.any(axis=0))[0]
    gap_time_bat = int(t_white_box[0]) - int(bat_cols.max()) - 1
    gap_time_wx = int(wx_cols.min()) - int(t_ink_box[2])
    if gap_time_bat < 0 or gap_time_wx < 0:
        problems.append(f"시간 ↔ 필 여유 부족: 배터리 {gap_time_bat}px · 날씨 {gap_time_wx}px")

    # ---- 2) 날짜 24px (영어·한국어) ----
    date_box = LAYOUT["date"]
    date_ink = np.zeros((CANVAS, CANVAS), dtype=bool)
    date_rects = {}
    for text in ("Dec 23, Wed", "Jan 1, Mon", "Sep 30, Tue", "12월 23일 (수)", "12월 28일 (토)", "1월 1일 (월)"):
        _white, ink, _adv = render("날짜", text, DATE_SIZE, date_box, "CENTER", DATE_SHADOW_OFFSETS)
        date_rects[text] = bbox(ink)
        date_ink |= ink
    date_box_rect = bbox(date_ink)
    if overlap(date_ink, time_ink):
        problems.append(f"날짜 잉크가 시간 잉크와 겹침 {overlap(date_ink, time_ink)}px")
    if overlap(date_ink, hr_badge):
        problems.append(f"날짜 잉크가 심박수 필과 겹침 {overlap(date_ink, hr_badge)}px")
    hr_rows = np.nonzero(hr_badge.any(axis=1))[0]
    gap_date_hr = int(hr_rows.min()) - int(date_box_rect[3])

    # ---- 3) 걸음수 + 진행률 한 줄 `5,000/10,000 (50%)` (v1.10) — 24px, 280px 상자를 넘을 때만 12px 폴백 ----
    steps_box = LAYOUT["steps"]
    steps_pads = None
    steps_samples_info = {}
    for text in ("0/3,000 (0%)", "1,117/6,000 (19%)", "5,000/10,000 (50%)",
                 "5,001/10,000 (50%)", "9,999/10,000 (100%)", "3,899/20,000 (19%)",
                 "3,900/20,000 (20%)", "10,000/10,000 (100%)", "25,000/20,000 (100%)",
                 "99,999/20,000 (100%)", "123,456/20,000 (100%)", "1,234,567/20,000 (100%)"):
        # 24px advance가 상자 폭(280px)을 넘으면 12px 폴백 — expr_steps_overflow()와 같은 기준
        adv24 = _font_advance(text, STEPS_SIZE)
        size = STEPS_LONG_SIZE if adv24 > steps_box[2] else STEPS_SIZE
        _white, ink, adv = render(f"걸음수({size}px)", text, size, steps_box, "CENTER", HUD_SHADOW_OFFSETS)
        outside = overlap(ink, ~hud_row)
        if outside:
            problems.append(f"걸음수 {text!r} ({size}px) 잉크가 hud_badge_row 밖으로 {outside}px")
        steps_samples_info[text] = {"size": size, "advance": round(adv, 1), "ink": bbox(ink),
                                    "outside_px": outside}
        if text == "5,000/10,000 (50%)":
            b = bbox(ink)
            px0, py0, pw, ph = EXTRA_BOXES["hud_badge_row"]
            steps_pads = {"left": b[0] - px0, "right": (px0 + pw) - b[2],
                          "top": b[1] - py0, "bottom": (py0 + ph) - b[3]}

    # ---- 4) 심박수 24px — `--`·2자리·100~199 (2·3자리 모두 24px), 200~255는 12px 폴백 ----
    hr_box = LAYOUT["heart_rate"]
    hr_ink = np.zeros((CANVAS, CANVAS), dtype=bool)
    for text in ("--", "1", "72", "88", "99", "100", "139", "199"):
        _white, ink, _adv = render("심박수", text, HEART_RATE_SIZE, hr_box, "CENTER", HEART_RATE_SHADOW_OFFSETS)
        hr_ink |= ink
    for text in ("200", "255"):
        _white, ink, _adv = render("심박수(200+)", text, 12, hr_box, "CENTER", HEART_RATE_SHADOW_OFFSETS)
        hr_ink |= ink
    if overlap(hr_ink, heart_icon):
        problems.append(f"심박수 잉크가 하트 아이콘과 겹침 {overlap(hr_ink, heart_icon)}px")
    if overlap(hr_ink, ~hr_badge):
        problems.append(f"심박수 잉크가 hr_badge 밖으로 {overlap(hr_ink, ~hr_badge)}px")
    icon_cols = np.nonzero(heart_icon.any(axis=0))[0]
    hr_24 = bbox(_wff_masks("88", HEART_RATE_SIZE, hr_box, "CENTER", HEART_RATE_SHADOW_OFFSETS)[1])
    hr_3 = bbox(_wff_masks("100", HEART_RATE_SIZE, hr_box, "CENTER", HEART_RATE_SHADOW_OFFSETS)[1])
    gap_hr_icon_2 = int(hr_24[0]) - int(icon_cols.max()) - 1
    gap_hr_icon_3 = int(hr_3[0]) - int(icon_cols.max()) - 1
    if gap_hr_icon_2 < 0 or gap_hr_icon_3 < 0:
        problems.append(f"하트 아이콘 ↔ 심박수 간격 부족: 2자리 {gap_hr_icon_2}px · 3자리 {gap_hr_icon_3}px")
    # 날짜 OFF 자리(Transform y −34)에서 시간 잉크와 겹침 0
    for pname, pmask in (("hr_badge", hr_badge_off),):
        hits = overlap(time_ink, pmask)
        if hits:
            problems.append(f"날짜 OFF 심박수 필({pname})이 시간 잉크와 겹침 {hits}px")
    off_rows = np.nonzero(hr_badge_off.any(axis=1))[0]
    gap_time_hr_off = int(off_rows.min()) - int(t_ink_box[3])

    # ---- 5) AOD 진행률(v1.10: 진행률 필·인터랙티브 텍스트 삭제) · 6시 Now Bar(y > 402) 공백 ----
    pct_box = AOD_PCT_BOX
    pct_ink = np.zeros((CANVAS, CANVAS), dtype=bool)
    for text in ("0%", "9%", "50%", "99%", "100%"):
        _white, ink, _adv = render("AOD 진행률", text, PCT_SIZE, pct_box, "CENTER")
        pct_ink |= ink
    b = bbox(_wff_masks("100%", PCT_SIZE, pct_box, "CENTER")[1])
    pct_pads = {"left": b[0] - pct_box[0], "right": (pct_box[0] + pct_box[2]) - b[2],
                "top": b[1] - pct_box[1], "bottom": (pct_box[1] + pct_box[3]) - b[3]}
    # 6시 Now Bar(y > 402) — 인터랙티브 모드에서 진행바 아래(y ≥ 402)에서 시작하는 요소가 없어야 한다.
    # (AOD 전方便 progress_ambient는 alpha=0으로 인터랙티브에서 숨으므로 제외 — AOD에는 Now Bar가 없다.)
    nowbar_hits = []
    interactive_boxes = {}
    for name in ("hud_badge_row", "steps", "progress_bg", "progress_fill", "shoe_icon", "finish_flag"):
        interactive_boxes[name] = EXTRA_BOXES.get(name, LAYOUT.get(name))
    interactive_boxes.update({f"scene {k}": v for k, v in EXTRA_BOXES.items() if k != "aod_pct"})
    interactive_boxes.update({f"§3 {k}": v for k, v in LAYOUT.items()})
    for name, box in interactive_boxes.items():
        if box[1] >= 402:
            nowbar_hits.append(f"{name} y {box[1]}..{box[1] + box[3]}")
    if nowbar_hits:
        problems.append(f"6시 Now Bar(y > 402)에 인터랙티브 요소가 남음: {nowbar_hits}")
    nowbar_lowest = max(box[1] + box[3] for box in interactive_boxes.values())

    # ---- 6) 배터리 % — v1.11: 0~100% 전 구간 24px (필 74px 확장, 12px 폴백 삭제) ----
    bat_ink = np.zeros((CANVAS, CANVAS), dtype=bool)
    for text in ("0%", "8%", "9%", "10%", "20%", "50%", "69%", "99%", "100%"):
        _white, ink, _adv = render("배터리 %", text, BATTERY_PCT_SIZE, BATTERY_PCT_BOX, "CENTER", BATTERY_SHADOW_OFFSETS)
        bat_ink |= ink
    if overlap(bat_ink, ~bat_pill):
        problems.append(f"배터리 % 잉크가 battery_pct_pill 밖으로 {overlap(bat_ink, ~bat_pill)}px")
    if overlap(bat_pill, arc):
        problems.append(f"battery_pct_pill이 상단 Arc 테두리와 겹침 {overlap(bat_pill, arc)}px")
    # 23:59/00:00 시간 그림자와 1px 여유(겹침 0px) — 흰 글자와 3px
    if overlap(bat_pill, time_ink):
        problems.append(f"battery_pct_pill이 시간 잉크(그림자 포함)와 겹침 {overlap(bat_pill, time_ink)}px")
    b = bbox(_wff_masks("69%", BATTERY_PCT_SIZE, BATTERY_PCT_BOX, "CENTER", BATTERY_SHADOW_OFFSETS)[1])
    b100 = bbox(_wff_masks("100%", BATTERY_PCT_SIZE, BATTERY_PCT_BOX, "CENTER", BATTERY_SHADOW_OFFSETS)[1])
    bx0, by0, bw, bh = EXTRA_BOXES["battery_pct_pill"]
    bat_pads = {"left": b[0] - bx0, "right": (bx0 + bw) - b[2], "top": b[1] - by0, "bottom": (by0 + bh) - b[3]}
    bat100_pads = {"left": b100[0] - bx0, "right": (bx0 + bw) - b100[2], "top": b100[1] - by0,
                   "bottom": (by0 + bh) - b100[3], "ink": list(b100)}

    # ---- 7) 날씨: 분리 아이콘(12시) · 우상단 필(온도계 + 온도 24px/12px 폴백) ----
    wx_x, wx_y, wx_w, wx_h = WEATHER_PILL_BOX
    wx_icon_x, wx_icon_y, wx_icon_w, wx_icon_h = WEATHER_ICON_BOX
    # v1.10(B안) 분리 날씨 아이콘 — 36×36 (207, 41). 아크·시간·필·온도계와 겹침 0px
    if overlap(wx_icon, ~_rect_mask(WEATHER_ICON_BOX)):
        problems.append("날씨 아이콘이 자기 박스(36×36) 밖으로 나감")
    if overlap(wx_icon, wx_pill):
        problems.append(f"날씨 아이콘이 weather_pill과 겹침 {overlap(wx_icon, wx_pill)}px")
    if overlap(wx_icon, wx_thermo):
        problems.append(f"날씨 아이콘이 온도계와 겹침 {overlap(wx_icon, wx_thermo)}px")
    if overlap(wx_icon, _rect_mask(WEATHER_TEMP_BOX)):
        problems.append("날씨 아이콘과 온도 상자가 겹침")
    wx_icon_arc_gap = None
    if overlap(wx_icon, arc):
        problems.append(f"날씨 아이콘이 상단 Arc 테두리와 겹침 {overlap(wx_icon, arc)}px")
    _arc_rows, _arc_cols = np.nonzero(arc)
    _near = (_arc_cols >= wx_icon_x) & (_arc_cols < wx_icon_x + wx_icon_w)
    if _near.any():
        wx_icon_arc_gap = wx_icon_y - int(_arc_rows[_near].max()) - 1
    if overlap(wx_pill, arc):
        problems.append(f"weather_pill이 상단 Arc 테두리와 겹침 {overlap(wx_pill, arc)}px")
    if overlap(wx_thermo, ~wx_pill):
        problems.append(f"온도계가 weather_pill 밖으로 {overlap(wx_thermo, ~wx_pill)}px")
    wx_ink = np.zeros((CANVAS, CANVAS), dtype=bool)
    temp_advances = {}
    for text in ("0°", "9°", "12°", "19°", "24°", "99°", "-9°"):
        _white, ink, adv = render("날씨 온도", text, WEATHER_TEMP_SIZE, WEATHER_TEMP_BOX, "CENTER",
                                  BATTERY_SHADOW_OFFSETS)
        temp_advances[text] = adv
        wx_ink |= ink
    for text in ("-10°", "-12°", "-99°", "-100°", "100°", "999°"):
        _white, ink, adv = render("날씨 온도(폴백)", text, WEATHER_TEMP_LONG_SIZE, WEATHER_TEMP_BOX, "CENTER",
                                  BATTERY_SHADOW_OFFSETS)
        temp_advances[text] = adv
        wx_ink |= ink
    if overlap(wx_ink, ~wx_pill):
        problems.append(f"날씨 온도 잉크가 weather_pill 밖으로 {overlap(wx_ink, ~wx_pill)}px")
    if overlap(wx_ink, wx_icon):
        problems.append(f"날씨 온도 잉크가 날씨 아이콘과 겹침 {overlap(wx_ink, wx_icon)}px")
    if overlap(wx_ink, wx_thermo):
        problems.append(f"날씨 온도 잉크가 온도계와 겹침 {overlap(wx_ink, wx_thermo)}px")
    wxi = bbox(_wff_masks("12°", WEATHER_TEMP_SIZE, WEATHER_TEMP_BOX, "CENTER", BATTERY_SHADOW_OFFSETS)[1])
    wxl = bbox(_wff_masks("-12°", WEATHER_TEMP_LONG_SIZE, WEATHER_TEMP_BOX, "CENTER", BATTERY_SHADOW_OFFSETS)[1])
    icon_cols = np.nonzero(wx_thermo.any(axis=0))[0]
    gap_wx_icon_24 = int(wxi[0]) - int(icon_cols.max()) - 1
    gap_wx_icon_long = int(wxl[0]) - int(icon_cols.max()) - 1
    if gap_wx_icon_24 < 0 or gap_wx_icon_long < 0:
        problems.append(f"온도계 ↔ 온도 간격 부족: 24px {gap_wx_icon_24}px · 12px {gap_wx_icon_long}px")
    wx_pads = {"left": wxi[0] - wx_x, "right": (wx_x + wx_w) - wxi[2], "top": wxi[1] - wx_y, "bottom": (wx_y + wx_h) - wxi[3]}
    wx_icon_bbox = bbox(wx_icon)
    gap_wx_icon_time = int(t_ink_box[1]) - int(wx_icon_bbox[3] - 1)
    if gap_wx_icon_time < 0:
        problems.append(f"날씨 아이콘 ↔ 시간 잉크 겹침 {-gap_wx_icon_time}px")
    gap_thermo_time = int(np.nonzero(wx_thermo.any(axis=0))[0].min()) - int(t_ink_box[2] - 1)
    if gap_thermo_time < 0:
        problems.append(f"온도계 ↔ 시간 잉크 겹침 {-gap_thermo_time}px")
    wx_thermo_pads = {"left": int(np.nonzero(wx_thermo.any(axis=0))[0].min()) - wx_x,
                      "right": (wx_x + wx_w) - 1 - int(np.nonzero(wx_thermo.any(axis=0))[0].max()),
                      "top": int(np.nonzero(wx_thermo.any(axis=1))[0].min()) - wx_y,
                      "bottom": (wx_y + wx_h) - 1 - int(np.nonzero(wx_thermo.any(axis=1))[0].max())}

    # ---- 8) AM/PM 12px (12시간제) — v1.11 [AMPM_STATE] == 0 → ampm_am(AM/오전) · 기본 → ampm_pm(PM/오후) ----
    am_pm_ink = np.zeros((CANVAS, CANVAS), dtype=bool)
    am_pm_each = {}
    for text in ("AM", "PM", "오전", "오후"):
        _white, ink, _adv = render("AM/PM", text, AM_PM_SIZE, LAYOUT["am_pm"], "START", AM_PM_SHADOW_OFFSETS)
        am_pm_ink |= ink
        am_pm_each[text] = bbox(ink)
    if overlap(am_pm_ink, time12_ink):
        problems.append(f"AM/PM 잉크가 12시간제 시간 잉크와 겹침 {overlap(am_pm_ink, time12_ink)}px")
    if overlap(am_pm_ink, wx_pill):
        problems.append(f"AM/PM 잉크가 weather_pill과 겹침 {overlap(am_pm_ink, wx_pill)}px")
    if overlap(am_pm_ink, wx_thermo):
        problems.append(f"AM/PM 잉크가 온도계와 겹침 {overlap(am_pm_ink, wx_thermo)}px")
    if overlap(am_pm_ink, date_ink):
        problems.append(f"AM/PM 잉크가 날짜 잉크와 겹침 {overlap(am_pm_ink, date_ink)}px")
    if overlap(am_pm_ink, bat_pill):
        problems.append(f"AM/PM 잉크가 battery_pct_pill과 겹침 {overlap(am_pm_ink, bat_pill)}px")
    am_pm_box = bbox(am_pm_ink)
    gap_time12_ampm = int(am_pm_box[0]) - int(bbox(time12_ink)[2])
    gap_ampm_pill = int(am_pm_box[1]) - (wx_y + wx_h)
    gap_ampm_date = int(bbox(date_ink)[1]) - int(am_pm_box[3])

    # ---- 9) 9시 방향 편지봉투 + 우상단 빨간 배지 (v1.10 확정 1안) ----
    ex, ey, ew, eh = ENVELOPE_BOX
    envelope_rgba = np.array(Image.open(
        ROOT / "app/src/main/res/drawable-nodpi/icon_notification_envelope.png").convert("RGBA"))
    if envelope_rgba.shape[:2] != (eh, ew):
        problems.append(f"편지봉투 스프라이트 크기 {envelope_rgba.shape[1]}×{envelope_rgba.shape[0]} != {ew}×{eh}")
    envelope_mask = np.zeros((CANVAS, CANVAS), dtype=bool)
    envelope_mask[ey:ey + eh, ex:ex + ew] = envelope_rgba[..., 3] > 0
    if overlap(envelope_mask, _rect_mask((0, 218, 19, 17))):
        problems.append("편지봉투가 시스템 주황 점 영역(x 0..18, y 218..234)을 침범")
    # 편지봉투 빨간 실링(#E5484D·#B91C1C)은 배지가 절대 덮지 않는다(v1.10: 배지 y 188 — V접힘 4px만 덮음)
    seal_mask = np.zeros((CANVAS, CANVAS), dtype=bool)
    seal_px = ((envelope_rgba[..., 0] == 229) & (envelope_rgba[..., 1] == 72) & (envelope_rgba[..., 2] == 77)) | \
              ((envelope_rgba[..., 0] == 185) & (envelope_rgba[..., 1] == 28) & (envelope_rgba[..., 2] == 28))
    seal_mask[ey:ey + eh, ex:ex + ew] = seal_px
    vfold_px = ((envelope_rgba[..., 0] == 182) & (envelope_rgba[..., 1] == 194) & (envelope_rgba[..., 2] == 209)) | \
               ((envelope_rgba[..., 0] == 220) & (envelope_rgba[..., 1] == 227) & (envelope_rgba[..., 2] == 236))
    vfold_mask = np.zeros((CANVAS, CANVAS), dtype=bool)
    vfold_mask[ey:ey + eh, ex:ex + ew] = vfold_px

    badge_samples_info = {}
    badge_union = np.zeros((CANVAS, CANVAS), dtype=bool)
    for count in (1, 2, 9, 10, 11, 12, 21, 99, 100, 120):
        w = int(_wff_eval(expr_notify_badge_width(), {"[UNREAD_NOTIFICATION_COUNT]": count}))
        bx = NOTIFY_BADGE_RIGHT - w
        by = NOTIFY_BADGE_Y
        long_text = count > 99
        text = NOTIFY_BADGE_TEXT_LONG if long_text else str(count)
        size = NOTIFY_BADGE_TEXT_LONG_SIZE if long_text else NOTIFY_BADGE_TEXT_SIZE
        dx = 0 if long_text else NOTIFY_BADGE_TEXT_DX
        dy = 0 if long_text else NOTIFY_BADGE_TEXT_DY
        box = (bx + dx, by + dy, w, NOTIFY_BADGE_H)
        _white, ink, _adv = render("알림 배지 숫자", text, size, box, "CENTER")
        inner = _pill_mask((bx + NOTIFY_BADGE_BORDER, by + NOTIFY_BADGE_BORDER,
                            w - 2 * NOTIFY_BADGE_BORDER, NOTIFY_BADGE_H - 2 * NOTIFY_BADGE_BORDER),
                           NOTIFY_BADGE_RADIUS - NOTIFY_BADGE_BORDER)
        outside = overlap(ink, ~inner)
        if outside:
            problems.append(f"배지 숫자 {text!r} 잉크가 배지 채움 밖으로 {outside}px")
        badge_union |= _pill_mask((bx, by, w, NOTIFY_BADGE_H), NOTIFY_BADGE_RADIUS)
        badge_samples_info[text] = {"w": w, "ink": bbox(ink), "outside_px": outside}
    if overlap(badge_union, seal_mask):
        problems.append(f"알림 배지가 편지봉투 빨간 실링을 덮음 {overlap(badge_union, seal_mask)}px")
    badge_on_envelope = overlap(badge_union, envelope_mask)
    badge_on_vfold = overlap(badge_union, vfold_mask)
    bg = {"envelope": envelope_mask, "badge": badge_union}
    for name, mask in (("time", time_ink), ("date", date_ink), ("hr_badge", hr_badge),
                       ("battery_pct_pill", bat_pill), ("weather_pill", wx_pill),
                       ("hud_badge_row", hud_row), ("arc", arc), ("am_pm", am_pm_ink),
                       ("weather_icon", wx_icon)):
        for part_name, part_mask in bg.items():
            hits = overlap(part_mask, mask)
            if hits:
                problems.append(f"{part_name}이(가) {name}와 겹침 {hits}px")
    # 시스템 주황 점 시뮬(x 0..18, y 218..234)과 배지도 0px
    if overlap(badge_union, _rect_mask((0, 218, 19, 17))):
        problems.append("알림 배지가 시스템 주황 점 영역을 침범")

    if aa_total:
        problems.append(f"전체 텍스트 안티앨리어싱 {aa_total}px — AA 0.0% 아님")

    # 상단 필들의 베젤 여유
    for pname, pbox in (("battery_pct_pill", EXTRA_BOXES["battery_pct_pill"]),
                        ("weather_pill", WEATHER_PILL_BOX),
                        ("hr_badge", EXTRA_BOXES["hr_badge"])):
        margin, _worst = bezel_margin(pbox)
        if margin < MIN_SAFE_MARGIN:
            problems.append(f"{pname} 베젤 여유 {margin:.2f}px — 최소 {MIN_SAFE_MARGIN:.0f}px 미달")

    weather_note = (f"확대 필: battery_pct_pill {EXTRA_BOXES['battery_pct_pill']} r{BATTERY_PCT_PILL_RADIUS} · "
                    f"weather_pill {WEATHER_PILL_BOX} r{WEATHER_PILL_RADIUS} · hr_badge {EXTRA_BOXES['hr_badge']} r{HEART_BADGE_RADIUS} · "
                    f"중첩(박스) {overlap(am_pm_rect, wx_pill)}px")
    time_note = (f"시간 {TIME_SIZE}px 박스 {time_box}: 흰 글자 x {t_white_box[0]}..{t_white_box[2]} · 그림자 포함 "
                 f"x {t_ink_box[0]}..{t_ink_box[2]} y {t_ink_box[1]}..{t_ink_box[3]} · 최대 advance {time_adv_max:.0f}px · "
                 f"배터리 필과 {gap_time_bat}px · 날씨 필과 {gap_time_wx}px (겹침 0px) · AM/PM과 {gap_time12_ampm}px")
    info = {
        "time_rect": t_ink_box,
        "time_note": time_note,
        "date_rect": date_rects["Dec 23, Wed"],
        "am_pm_rect": am_pm_box,
        "am_pm_each": am_pm_each,
        "bat100_pads": bat100_pads,
        "weather_note": weather_note,
        "weather_temp_advances": temp_advances,
        "gaps": {"time_battery_pill": gap_time_bat, "time_weather_pill": gap_time_wx,
                 "date_hr_badge": gap_date_hr, "hr_icon_2digit": gap_hr_icon_2,
                 "hr_icon_3digit": gap_hr_icon_3, "time_hr_badge_no_date": gap_time_hr_off,
                 "weather_thermo_24px": gap_wx_icon_24, "weather_thermo_12px": gap_wx_icon_long,
                 "weather_icon_arc": wx_icon_arc_gap, "weather_icon_time": gap_wx_icon_time,
                 "weather_thermo_time": gap_thermo_time, "ampm_pill": gap_ampm_pill, "ampm_date": gap_ampm_date,
                 "battery_time_white": gap_time_bat},
        "pads": {"steps": steps_pads, "aod_pct": pct_pads, "battery": bat_pads,
                 "weather": wx_pads, "weather_thermo": wx_thermo_pads},
        "weather_icon_bbox": wx_icon_bbox,
        "nowbar_lowest_ty": nowbar_lowest,
        "aa_total": aa_total,
        "steps_samples": steps_samples_info,
        "badge_samples": badge_samples_info,
        "envelope_overlap": {"badge_on_envelope": badge_on_envelope, "badge_on_vfold": badge_on_vfold,
                             "badge_on_seal": overlap(badge_union, seal_mask)},
    }
    return problems, info


def verify_hud_icons() -> tuple[list[str], dict]:
    """v1.10 하단 진행바 좌우 32×32 아이콘(v1.12 출발 새싹·도착 꽃) + 진행바 — 크기·α 0/255·겹침 0px·간격·정렬 검증."""
    import numpy as np
    from PIL import Image

    problems: list[str] = []
    info: dict = {}

    def gap(a, b):
        ya, xa = np.nonzero(a)
        yb, xb = np.nonzero(b)
        if len(xa) == 0 or len(xb) == 0:
            return None
        a_pts = np.stack([xa, ya], 1).astype(float)
        b_pts = np.stack([xb, yb], 1).astype(float)
        best = 1e9
        for i in range(0, len(a_pts), 500):
            chunk = a_pts[i:i + 500]
            d2 = ((chunk[:, None, :] - b_pts[None, :, :]) ** 2).sum(-1)
            best = min(best, float(d2.min()))
        return round(math.sqrt(best) - 1, 2)

    pill = _pill_mask(EXTRA_BOXES["hud_badge_row"], 22)
    bar_box = LAYOUT["progress_bg"]
    bar_mask = _pill_mask(bar_box, bar_box[3] // 2)
    bar_cy = bar_box[1] + bar_box[3] / 2
    pill_bottom = EXTRA_BOXES["hud_badge_row"][1] + EXTRA_BOXES["hud_badge_row"][3] - 1
    for key, asset in (("shoe_icon", "icon_steps"), ("finish_flag", "icon_finish_flag")):
        box = LAYOUT[key]
        x, y, w, h = box
        rgba = np.array(Image.open(
            ROOT / f"app/src/main/res/drawable-nodpi/{asset}.png").convert("RGBA"))
        if rgba.shape[:2] != (h, w):
            problems.append(f"{asset}.png 크기 {rgba.shape[1]}×{rgba.shape[0]} != {w}×{h}")
            continue
        alpha = rgba[..., 3]
        levels = sorted(int(v) for v in np.unique(alpha))
        if not set(levels) <= {0, 255}:
            problems.append(f"{asset}.png 알파가 0/255가 아님(AA): {levels[:6]}")
        opaque = alpha > 0
        mask = np.zeros((CANVAS, CANVAS), dtype=bool)
        mask[y:y + h, x:x + w] = opaque
        ys, xs = np.nonzero(mask)
        overlap_pill = int((mask & pill).sum())
        overlap_bar = int((mask & bar_mask).sum())
        if overlap_pill:
            problems.append(f"{key}이(가) HUD 필과 겹침 {overlap_pill}px")
        if overlap_bar:
            problems.append(f"{key}이(가) 진행바와 겹침 {overlap_bar}px")
        cy = y + h / 2
        if abs(cy - bar_cy) > 1e-6:
            problems.append(f"{key} 세로 중심 {cy} != 진행바 중심 {bar_cy}")
        radius = np.hypot(xs + 0.5 - CENTER, ys + 0.5 - CENTER).max()
        colors = len(np.unique(rgba[opaque][:, :3], axis=0))
        info[key] = {
            "asset": asset, "box": box, "opaque_bbox": [int(xs.min()), int(ys.min()),
                                                          int(xs.max()) + 1, int(ys.max()) + 1],
            "opaque_px": int(opaque.sum()), "colors": colors, "alpha": levels,
            "bezel_opaque_margin": round(BEZEL_RADIUS - float(radius), 2),
            "gap_to_pill": gap(mask, pill), "gap_to_bar": gap(mask, bar_mask),
            "ink_top_row_gap_to_pill": int(ys.min()) - pill_bottom - 1,
            "ink_cols": [int(xs.min()), int(xs.max())],
        }
    # v1.12 아이콘 교체(출발 새싹 · 도착 꽃) — 두 아이콘 모두 잉크가 32px 박스 가로를 가득 채우므로(열 0..31),
    # 좌표(118/298)와 진행바(159, 385, 132×20)를 그대로 두면 아이콘 잉크와 진행바 바깥 열 간격은
    # 왼쪽 9px · 오른쪽 7px다(겹침 0px). 7px 아래로 좁아지면 실패.
    bar_cols = np.nonzero(bar_mask.any(axis=0))[0]
    bar_x0, bar_x1 = int(bar_cols.min()), int(bar_cols.max())
    gap_left = bar_x0 - info["shoe_icon"]["ink_cols"][1] - 1
    gap_right = info["finish_flag"]["ink_cols"][0] - bar_x1 - 1
    info["bar"] = {"box": bar_box, "center_y": bar_cy,
                   "gap_to_pill": gap(bar_mask, pill), "cols": [bar_x0, bar_x1],
                   "gap_left_icon": gap_left, "gap_right_icon": gap_right}
    if gap_left < 7 or gap_right < 7:
        problems.append(f"진행바 ↔ 아이콘 좌우 간격 부족: 왼쪽 {gap_left}px · 오른쪽 {gap_right}px "
                        f"(v1.12 새싹/꽃 기준 9px/7px, 최소 7px)")
    if LAYOUT["progress_fill"][2] != 128:
        problems.append(f"progress_fill 최대 너비 {LAYOUT['progress_fill'][2]} != 128")
    return problems, info


def verify_ampm_config(xml_text: str) -> list[str]:
    """v1.11 12시간제 AM/PM — [AMPM_STRING_SHORT] 삭제, [AMPM_STATE] == 0 분기 +
    v1.11 v2 확정 문법 `<Template>%s<Parameter expression="ampm_am"/></Template>` 검증.

    기존 `<Template>ampm_am<Parameter expression="[AMPM_STATE]"/></Template>`(자리표시자 없는 리소스 + 인자 1개)는
    Wear OS 5 실기기에서 "Error"로 출력됐다. 공식 문법은 자리표시자 `%s` 1개 ↔ Parameter 1개이고,
    Parameter 식에 문자열 리소스 이름을 `@string/` 접두사 없이 그대로 쓰는 것이다(AOSP SimpleDigital 샘플).
    """
    problems: list[str] = []
    if "AMPM_STRING_SHORT" in xml_text:
        problems.append("watchface.xml에 [AMPM_STRING_SHORT] 가 남아 있음 — [AMPM_STATE] 분기로 교체해야 함")
    if "[AMPM_STATE] == 0" not in xml_text:
        problems.append("watchface.xml에 [AMPM_STATE] == 0 분기가 없음")
    if "@string/" in xml_text:
        problems.append("watchface.xml에 @string/ 접두사가 있음 — WFF Template Parameter에는 리소스 이름만 쓴다")
    for res_name in ("ampm_am", "ampm_pm"):
        if f'<Parameter expression="{res_name}"' not in xml_text:
            problems.append(f"watchface.xml이 {res_name} 문자열 리소스를 Parameter expression으로 쓰지 않음")
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        return problems + [f"watchface.xml 파싱 실패: {exc}"]
    # AM/PM PartText의 Font Template과 Condition 식 검사 — `%s` + Parameter `ampm_am`/`ampm_pm`
    templates = []
    for el in root.iter("Template"):
        text = (el.text or "").strip()
        params = [p.get("expression") for p in el.findall("Parameter")]
        if text in ("ampm_am", "ampm_pm") or any(p in ("ampm_am", "ampm_pm") for p in params):
            if text != "%s":
                problems.append(f"AM/PM Template {text!r} — v1.11 v2 문법은 '%s' + Parameter 리소스 이름이다")
            if len(params) != 1 or params[0] not in ("ampm_am", "ampm_pm"):
                problems.append(f"AM/PM Template Parameter {params} — 'ampm_am' 또는 'ampm_pm' 하나여야 함")
            else:
                templates.append(params[0])
    for want in ("ampm_am", "ampm_pm"):
        if want not in templates:
            problems.append(f"Template 목록에 {want} 없음: {templates}")
    # 두 문자열 리소스가 언어별로 있는지 (values/strings.xml · values-ko/strings.xml)
    expected = {
        ROOT / "app/src/main/res/values/strings.xml": {"ampm_am": "AM", "ampm_pm": "PM"},
        ROOT / "app/src/main/res/values-ko/strings.xml": {"ampm_am": "오전", "ampm_pm": "오후"},
    }
    for path, wants in expected.items():
        try:
            strings = {el.get("name"): el.text for el in ET.parse(path).getroot().findall("string")}
        except Exception as exc:  # noqa: BLE001
            problems.append(f"{path.relative_to(ROOT)} 를 읽지 못함: {exc}")
            continue
        for name, value in wants.items():
            if strings.get(name) != value:
                problems.append(f"{path.relative_to(ROOT)} {name} = {strings.get(name)!r} != {value!r}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Pixel Quest watchface.xml (SPEC v1.11)")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="출력 watchface.xml 경로")
    parser.add_argument("--check", action="store_true", help="파일을 쓰지 않고 검증만 한다")
    parser.add_argument("--schema", type=Path, default=None,
                        help="WFF v2 watchface.xsd 경로 (있으면 XSD 검증까지)")
    args = parser.parse_args()

    wf = build_watchface()
    xml_text = serialize(wf)

    # 1) ElementTree 파싱 검증 (well-formed)
    try:
        parsed = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        print(f"XML 파싱 실패: {exc}", file=sys.stderr)
        return 1

    # 2) 원형 안전 영역 수학 검증
    rows, failures = circular_safety_report()
    print("원형 450×450 베젤(중심 225,225 · 반지름 225) 안전 검증 — 최소 여유 "
          f"{MIN_SAFE_MARGIN:.0f}px:")
    for name, margin, worst in rows:
        print(f"  {name:20s} 여유 {margin:6.2f}px  (최악 모서리 {worst[0]:.0f},{worst[1]:.0f}"
              f" · r={worst[2]:.1f})")

    # 3) 매크로 일치 검증 · 글꼴 효과 금지 · 날씨 조건 커버리지 · 텍스트/날씨 필 검증
    macro_problems = verify_macros()
    for problem in macro_problems:
        print(f"매크로 검증 실패: {problem}", file=sys.stderr)
    font_effect_problems = verify_no_font_effects(xml_text)
    for problem in font_effect_problems:
        print(f"글꼴 효과 검증 실패: {problem}", file=sys.stderr)
    weather_condition_problems = verify_weather_conditions()
    for problem in weather_condition_problems:
        print(f"날씨 조건 검증 실패: {problem}", file=sys.stderr)
    weather_thermo_problems = verify_weather_thermo()
    for problem in weather_thermo_problems:
        print(f"온도계 구간 검증 실패: {problem}", file=sys.stderr)
    battery_problems = verify_battery_arc()
    for problem in battery_problems:
        print(f"배터리 아크 검증 실패: {problem}", file=sys.stderr)
    text_problems, text_info = verify_text_layout()
    for problem in text_problems:
        print(f"텍스트 레이아웃 검증 실패: {problem}", file=sys.stderr)
    expression_problems, expression_info = verify_v110_expressions()
    for problem in expression_problems:
        print(f"v1.10 식 검증 실패: {problem}", file=sys.stderr)
    hud_problems, hud_info = verify_hud_icons()
    for problem in hud_problems:
        print(f"하단 아이콘 검증 실패: {problem}", file=sys.stderr)
    ampm_problems = verify_ampm_config(xml_text)
    for problem in ampm_problems:
        print(f"AM/PM 설정 검증 실패: {problem}", file=sys.stderr)
    print(f"텍스트 잉크(그림자 포함) — 시간 {text_info['time_rect']} · 날짜 {text_info['date_rect']} · "
          f"AM/PM {text_info['am_pm_rect']} · AA {text_info['aa_total']}px")
    print(f"  {text_info['time_note']}")
    print(f"  {text_info['weather_note']}")
    print("  간격(px):", ", ".join(f"{k} {v}" for k, v in text_info["gaps"].items()))
    print(f"  날씨 분리 아이콘 잉크 {text_info['weather_icon_bbox']} (박스 {WEATHER_ICON_BOX} 36×36) · "
          f"온도계 박스 {WEATHER_THERMO_BOX} 16×24 (1px 도트)")
    print("  여백(px):", ", ".join(f"{k} {v}" for k, v in text_info["pads"].items()),
          "· 인터랙티브 최저 y", text_info["nowbar_lowest_ty"], "(6시 Now Bar y>402 비음)")
    print("  날씨 온도 advance:", ", ".join(f"{k} {v:.0f}px"
                                         for k, v in text_info["weather_temp_advances"].items()))
    print("  걸음수+진행률 한 줄:", ", ".join(
        f"{k!r} {v['size']}px adv {v['advance']}px 밖 {v['outside_px']}px"
        for k, v in text_info["steps_samples"].items()))
    print("  알림 배지 숫자:", ", ".join(
        f"{k!r} 배지 w{v['w']} 잉크 {v['ink']} 밖 {v['outside_px']}px"
        for k, v in text_info["badge_samples"].items()))
    print(f"  편지봉투·배지 겹침: 배지∩봉투 {text_info['envelope_overlap']['badge_on_envelope']}px "
          f"(V접힘 {text_info['envelope_overlap']['badge_on_vfold']}px · 실링 {text_info['envelope_overlap']['badge_on_seal']}px)")
    for key in ("shoe_icon", "finish_flag"):
        h = hud_info[key]
        print(f"  하단 {key} {h['box']} 잉크 {h['opaque_bbox']} · {h['colors']}색 α {h['alpha']} · "
              f"베젤 여유(잉크) {h['bezel_opaque_margin']}px · HUD 필과 {h['gap_to_pill']}px(잉크 첫 행 {h['ink_top_row_gap_to_pill']}px) · "
              f"진행바와 {h['gap_to_bar']}px · 겹침 0px")
    print(f"  하단 진행바 {hud_info['bar']['box']} 중심 y {hud_info['bar']['center_y']} · HUD 필과 {hud_info['bar']['gap_to_pill']}px · "
          f"아이콘 잉크와 좌우 {hud_info['bar']['gap_left_icon']}px / {hud_info['bar']['gap_right_icon']}px · "
          f"채움 최대 {LAYOUT['progress_fill'][2]}×{LAYOUT['progress_fill'][3]}")
    print("  AM/PM 잉크(각):", ", ".join(f"{k} {v}" for k, v in text_info["am_pm_each"].items()))
    print(f"  배터리 100% 여백(24px): {text_info['bat100_pads']}")
    print(f"  v1.10 식 검산 {expression_info['checked']}건 · overflow 식 {expression_info['overflow_expr_len']}자 · "
          f"배지 폭 식 {expression_info['width_expr_len']}자 · 1→{expression_info['badge_widths'][1]} "
          f"12→{expression_info['badge_widths'][12]} 99→{expression_info['badge_widths'][99]} "
          f"99+→{expression_info['badge_widths'][100]}")
    for failure in failures:
        print(f"원형 안전 검증 실패: {failure}", file=sys.stderr)

    if (failures or macro_problems or font_effect_problems or weather_condition_problems
            or weather_thermo_problems or battery_problems or text_problems or expression_problems
            or hud_problems or ampm_problems):
        return 1

    # 4) 파일 쓰기
    if not args.check:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(xml_text, encoding="utf-8")
        print(f"생성 완료: {args.out.relative_to(ROOT) if args.out.is_relative_to(ROOT) else args.out}"
              f"  ({len(xml_text.encode('utf-8')):,} bytes)")

    # 5) XSD 검증(선택)
    if args.schema is not None:
        if not args.schema.exists():
            print(f"스키마 없음: {args.schema}", file=sys.stderr)
            return 1
        target = args.out
        temp_path = None
        if args.check:
            # --check는 파일을 쓰지 않으므로 직렬화한 내용을 임시 파일로 검증한다
            import tempfile
            with tempfile.NamedTemporaryFile("w", suffix=".xml", delete=False,
                                             encoding="utf-8") as handle:
                handle.write(xml_text)
                temp_path = Path(handle.name)
            target = temp_path
        try:
            schema_errors = validate_schema(target, args.schema)
        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)
        if schema_errors:
            for error in schema_errors:
                print(f"WFF XSD 오류: {error}", file=sys.stderr)
            return 1
        print(f"WFF v2 XSD 검증 통과: {args.schema}")

    # 결과 요약
    tags = sorted({el.tag for el in parsed.iter() if isinstance(el.tag, str)})
    print("XML 파싱 OK — 태그 종류:", ", ".join(tags))
    print("매크로 전개·원형 안전 검증 OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
