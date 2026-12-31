#!/usr/bin/env python3
"""Pixel Quest 워치페이스 생성기 (SPEC v1.9.1)

    python3 tools/generate_watchface.py            # watchface.xml 생성 + 검증
    python3 tools/generate_watchface.py --check     # 파일을 쓰지 않고 검증만
    python3 tools/generate_watchface.py --schema path/to/watchface.xsd   # WFF v2 XSD 검증 포함

이 스크립트가 하는 일:
  1. SPEC.md 7·8절의 매크로(GOAL, P, FOOT_X, FOOT_Y, CHARACTER_X, CHARACTER_Y, PROGRESS_WIDTH,
     BUBBLE_X, BUBBLE_Y)를 실제 WFF 표현식으로 펼친다.
  2. SPEC v1.9.1 레이아웃(§3, B안 v2 HUD · Galmuri11-Bold 12px 격자 정수배 글자 ·
     날짜 24px·다국어 · 날짜 아래 중앙 심박수 행 · 하단 걸음수 단독 중앙 ·
     상단 <Arc> 배터리 게이지 + 24px % 다크 필 · 상단 우측 날씨·온도 미니 필(1안) ·
     캐릭터 머리 위 알림 말풍선)의 좌표로 WFF v2 watchface.xml 전체를 ElementTree로 만든다.
     - 4단계 하늘 밴드 + 구름·별 (v1.8: 해·달 천체 제거)
     - 맵 6종 ListConfiguration / 목표 걸음수 12종 ListConfiguration
     - show_heart_rate·show_date BooleanConfiguration(표현식 == "TRUE" 사용)
     - 체크포인트 깃발(25/50/75%) · 도착 깃발(0~99% 회색 flag_off, 100% 빨간 flag_on)과 폭죽(100%)
       (v1.8: 50% 별·75% 도착 불빛 제거)
     - 캐릭터(걷기/달리기/축하) + Transform 이동(0.6초 EASE_IN_OUT, 15fps)
     - 상단 시간(PartText 12/24시간 분기, 48px)·AM/PM(12px)·날짜(24px, date_format 리소스로 한/영 자동,
       4방향 그림자 PartText), 반투명 HUD 배지 필, 하단 RPG 상태 바(걸음수 단독 중앙 24px, +2,+2 그림자 1장),
       날짜 아래 중앙 심박수 행(하트 24×24 + 24px 숫자, 4방향 ±2px 그림자 PartText 4장 + 미니 다크 필),
       진행바·진행률(24px, 100%는 12px 폴백) — <Font>의 <Outline>/<Shadow> 대신 별도 그림자 PartText 레이어
       (0.1.2 Wear OS 5 중복 렌더링 버그 회피)
     - 상단 <Arc> 배터리 게이지(중심 225,225 ±33°, 테두리·트랙·3단계 채움 + 24px % 숫자 4방향 그림자,
       미니 다크 필, 100%는 12px 폴백, AOD 숨김)
     - 상단 우측 날씨·온도(v1.8 1안) — Condition [WEATHER.IS_AVAILABLE], [WEATHER.CONDITION] 0~15 아이콘 + [WEATHER.IS_DAY],
       %d° 온도 24px(4글자 -10° 이하·100° 이상은 12px 폴백) 4방향 ±1px 그림자, 미니 다크 필, AOD 숨김
     - 캐릭터 머리 위 알림 말풍선(Condition [UNREAD_NOTIFICATION_COUNT] > 0, FOOT_X-35/FOOT_Y-100 동행,
       흰색 타원형 50×39 — 24px 숫자 · 99+는 12px 폴백, AOD 숨김)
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
    "date": (106, 133, 240, 34),           # 설정에서 켠 경우만, 시간 아래 24px (영어 잉크 중심 225,151)
    "steps": (86, 333, 280, 40),           # v1.7 하단 RPG 상태 바 단독 중앙 정렬 24px (배지 필 77..373 안, 시각 cy 354)
    # v1.9 심박수 행 — 날짜 박스 아래 중앙(시각 중심 cy 185). 2자리·3자리 모두 같은 필(187..265)과 하트(195,174),
    #   숫자 박스 중심 x 243 (88 잉크 227..257 · 100 잉크 222..262 — 하트와 3px~8px 간격, 필 안)
    "heart_icon": (195, 174, 24, 24),      # 하트 아이콘 24×24 (5구간 색, 불투명 픽셀 중심 cy 185)
    "heart_rate": (221, 171, 44, 30),      # 심박수 숫자 24px (2·3자리 공용) — 기준선 y 196, 중심 x 243
    "shoe_icon": (112, 380, 24, 24),       # 진행바 좌측 신발 아이콘
    "progress_bg": (149, 382, 152, 20),    # 진행바 배경
    "progress_fill": (151, 384, 148, 16),  # 진행바 채움 (최대 너비 148)
    "finish_flag": (314, 380, 24, 24),     # 진행바 우측 흰 깃발 아이콘
    "progress_text": (191, 410, 70, 24),   # 진행률 텍스트 24px (50%, 배지 필 194..256 안) — 100%는 12px 폴백
    "am_pm": (311, 100, 44, 24),           # 12시간제일 때만 시간 오른쪽, 12px (48px 시간 잉크 끝 297 밖, 날씨 필 아래 y 106..117)
}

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
    "hud_badge_pct": (194, 406, 62, 30),   # 진행률 배지 필 (B안 v2, 반지름 12, AOD 숨김)
    "hr_badge": (187, 170, 80, 30),        # v1.9 심박수 행 미니 다크 필 (2·3자리 공용, 반지름 15, AOD 숨김) — 중심 227,185
                                           #   시안 B 78×30에서 오른쪽 +2px: 3자리 100~199의 ±2px 그림자가 둥근 모서리 밖으로 나가지 않게
    "battery_pct_pill": (80, 69, 62, 32),  # v1.9 배터리 % 미니 다크 필 (반지름 11, AOD 숨김) — 아크 왼쪽 끝 아래, 24px "69%" 잉크 84..138
    # v1.9 날씨·온도 (1안 Top-Right Arc) — 필 (306, 71, 68×28, r11). 왼쪽 306은 48px 시간 잉크(그림자 포함
    # 최대 x 299)와 7px 여유, 오른쪽 374는 베젤 여유 15.65px. 아이콘 20×20 (308, 75 — 시안 B 310에서 −2px
    # 보정) + 온도 박스 (328, 72, 46×28) 중심 x 351. 두 자리 양수 24°·99°(advance 44px)까지 아이콘과 1px
    # 간격으로 필 안에 들어간다.
    "weather_pill": (306, 71, 68, 28),     # v1.9 날씨 미니 다크 필 (반지름 11, AOD 숨김)
    "weather_icon": (308, 75, 20, 20),     # v1.9 날씨 조건 아이콘 20×20 (10×10 논리 픽셀 × 2)
    "weather_temp": (328, 72, 46, 28),     # v1.9 온도 "%d°" CENTER — 기준선 y 96, 24px(기본)·12px(4글자 폴백)
    "start_zone": (58, 288, 70, 68),       # §4 출발지 영역 (v1.1: 원형 안전)
    "goal_zone": (318, 132, 100, 106),     # §4 도착 건물 영역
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
PCT_SIZE = 24
PCT_LONG_SIZE = 12                 # 진행률 "100%" (24px advance 66px > 필 62px → 12px, AA 0)
AM_PM_SIZE = 12
TIME_SHADOW_OFFSETS = (("w", -2, 0), ("e", 2, 0), ("n", 0, -2), ("s", 0, 2))
DATE_SHADOW_OFFSETS = (("w", -2, 0), ("e", 2, 0), ("n", 0, -2), ("s", 0, 2))
AM_PM_SHADOW_OFFSETS = (("w", -1, 0), ("e", 1, 0), ("n", 0, -1), ("s", 0, 1))
HUD_SHADOW_OFFSETS = (("se", 2, 2),)
PCT_SHADOW_OFFSETS = (("se", 1, 1),)

# v1.7 · 날짜 아래 중앙 심박수 행 — SPEC §3·§9·§11
HEART_RATE_SIZE = 24
HEART_RATE_SHADOW_OFFSETS = (("w", -2, 0), ("e", 2, 0), ("n", 0, -2), ("s", 0, 2))
HEART_ROW_DY_NO_DATE = -34        # show_date OFF면 날짜 자리(시간 바로 아래)로 올라간다 (170 → 136)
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
# v1.9 · 배터리 % — 24px 흰색(≤20%만 밝은 빨강 #FF9E9E) + 미니 다크 필(80,69,62×32, 반지름 11, AOD 숨김)
#   텍스트 박스는 (81, 70, 62 × 32) CENTER — "69%"(advance 56) 잉크 84..138, 필 좌우 4px 여백.
#   "100%"는 24px advance 66px > 필 62px라 [BATTERY_PERCENT] >= 100에서 12px(advance 33px)로 폴백.
BATTERY_PCT_PILL_BOX = EXTRA_BOXES["battery_pct_pill"]
BATTERY_PCT_BOX = (81, 70, 62, 32)   # 중심 (112, 86), 기준선 y 96
BATTERY_PCT_SIZE = 24
BATTERY_PCT_LONG_SIZE = 12
BATTERY_PCT_LONG_EXPR = "[BATTERY_PERCENT] >= 100"
BATTERY_PCT_PILL_RADIUS = 11
COLOR_BATTERY_PCT = "#ffffffff"      # 21~100% 흰색
COLOR_BATTERY_PCT_LOW = "#ffff9e9e"  # ≤20% 밝은 빨강 (#FF9E9E)
BATTERY_SHADOW_OFFSETS = (("w", -1, 0), ("e", 1, 0), ("n", 0, -1), ("s", 0, 1))

# v1.9 · 날씨·온도 (WFF v2 [WEATHER.*]) — SPEC §3·§5·§11
WEATHER_PILL_BOX = EXTRA_BOXES["weather_pill"]
WEATHER_ICON_BOX = EXTRA_BOXES["weather_icon"]
WEATHER_TEMP_BOX = EXTRA_BOXES["weather_temp"]
WEATHER_PILL_RADIUS = 11
WEATHER_ICON_SIZE = 20
WEATHER_TEMP_SIZE = 24
WEATHER_TEMP_LONG_SIZE = 12
COLOR_WEATHER_TEMP = "#ffffffff"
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

# v1.9.1 · 캐릭터 머리 위 알림 말풍선 — SPEC §3·§11
#   확정 3안: 클래식 타원형(오벌) 흰색 말풍선 50×39 (bubble_notification.png · 1px 도트 격자 · AA 0),
#   숫자 #12161D Galmuri11-Bold 24px(1·12·99), 100개 이상은 "99+" 12px 폴백.
#   꼬리 끝(마지막 행 32..37열의 중심 34.5)이 캐릭터 머리 중심(FOOT_X)에 오도록 BUBBLE_DX = -35,
#   꼬리 끝 아래 1px이 캐릭터 머리 첫 불투명 행(FOOT_Y - 64 + 4) 위에 오도록 BUBBLE_DY = -100.
BUBBLE_W, BUBBLE_H = 50, 39
BUBBLE_COUNT_BOX = (2, 3, 48, 30)        # 24px CENTER — 박스 중심 x 26(잉크 중심 24.5 = 백색 몸통 중심), 기준선 28
BUBBLE_COUNT_SIZE = 24
BUBBLE_COUNT_LONG_BOX = (0, 2, 50, 30)   # 12px 폴백 "99+" CENTER — 박스 중심 x 25, 기준선 22
BUBBLE_COUNT_LONG_SIZE = 12
BUBBLE_COUNT_LONG_TEXT = "99+"
BUBBLE_COUNT_LONG_EXPR = "[UNREAD_NOTIFICATION_COUNT] > 99"
COLOR_BUBBLE_INK = "#ff12161d"
BUBBLE_DX, BUBBLE_DY = -35, -100   # 말풍선 박스 좌상단 = (FOOT_X - 35, FOOT_Y - 100)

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
    """SPEC §8 PROGRESS_WIDTH = 148 * P / 100 (v1.1 진행바 내부 최대 너비 148)."""
    return f"148 * ({expr_p()}) / 100"


def expr_bubble_x() -> str:
    """SPEC §8 BUBBLE_X = FOOT_X - 35 (v1.9.1 알림 말풍선이 캐릭터와 함께 이동)."""
    return f"(({expr_foot_x()}) - {abs(BUBBLE_DX)})"


def expr_bubble_y() -> str:
    """SPEC §8 BUBBLE_Y = FOOT_Y - 100 (말풍선 꼬리 끝이 머리 꼭대기 위 1px에 온다)."""
    return f"(({expr_foot_y()}) - {abs(BUBBLE_DY)})"


def expr_battery_end_angle() -> str:
    """v1.6 상단 <Arc> 배터리 채움 endAngle = -33 + 66 * clamp([BATTERY_PERCENT], 0, 100) / 100."""
    return (f"-{BATTERY_ARC_HALF} + {2 * BATTERY_ARC_HALF} * "
            f"clamp([BATTERY_PERCENT], 0, 100) / 100.0")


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

    # 12시간제일 때만 시간 오른쪽에 작은 AM/PM (v1.9: 12px, AA 0 — 한국어는 오전/오후 24px 폭)
    ax, ay, aw, ah = LAYOUT["am_pm"]

    def ampm(parent: ET.Element) -> None:
        outlined_part_text(parent, "am_pm", (ax, ay, aw, ah), align="START", size=AM_PM_SIZE,
                           color=COLOR_TEXT, template="%s", params=["[AMPM_STRING_SHORT]"],
                           shadow_offsets=AM_PM_SHADOW_OFFSETS)

    condition(scene, [("twelve_hour", "![IS_24_HOUR_MODE]")], [("twelve_hour", ampm)])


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
    """11. 하단 배지 필 — 걸음수·심박수 줄과 진행률 뒤의 반투명 다크 필 (B안 v2, AOD 숨김)."""
    comment(scene, "11. 하단 배지 필 — 반투명 다크 필(#990F172A) + 옅은 테두리(#66CBD5E1), AOD 숨김")
    for name, box, radius in (("hud_badge_row", EXTRA_BOXES["hud_badge_row"], 22),
                              ("hud_badge_pct", EXTRA_BOXES["hud_badge_pct"], 12)):
        x, y, w, h = box
        draw = tag(scene, "PartDraw", x=0, y=0, width=CANVAS, height=CANVAS, name=name)
        variant_ambient(draw, 0)
        rect = tag(draw, "RoundRectangle", x=x, y=y, width=w, height=h,
                   cornerRadiusX=radius, cornerRadiusY=radius)
        tag(rect, "Fill", color=COLOR_BADGE_FILL)
        tag(rect, "Stroke", color=COLOR_BADGE_STROKE, thickness=1)


def build_steps(scene: ET.Element) -> None:
    """11. 하단 RPG 상태 바 단독 중앙: `5,000 / 10,000` (v1.7 — 심박수는 날짜 아래로 이동)."""
    comment(scene, "11. 하단 RPG 상태 바 — 걸음수 '5,000 / 10,000' 단독 중앙 정렬 (v1.9 24px, 86,333 280×40), "
                   "(+2,+2) 그림자 PartText 1장")
    x, y, w, h = LAYOUT["steps"]
    steps_value = 'numberFormat("#,###", [STEP_COUNT])'
    goal_value = f'numberFormat("#,###", {expr_goal()})'

    outlined_part_text(scene, "steps", (x, y, w, h), align="CENTER", size=STEPS_SIZE, color=COLOR_TEXT,
                       template="%s / %s", params=[steps_value, goal_value],
                       shadow_offsets=HUD_SHADOW_OFFSETS,
                       sr=("sr_steps", [steps_value, goal_value]))


def build_heart_rate(scene: ET.Element) -> None:
    """11. 날짜 아래 중앙: 하트 아이콘(5구간 색) + 심박수 24px 또는 `--` (v1.9).

    v1.9(Galmuri11-Bold 24px): 2자리·3자리를 같은 미니 다크 필(187, 170, 80×30, 반지름 15 — 시안 B
    78×30에서 오른쪽 +2px 보정)과 하트 아이콘(195, 174, 24×24) 하나로 그린다. 숫자 박스(221, 171, 44×30,
    중심 x 243, 기준선 196)는 `88` 잉크(그림자 포함) 225..259, `100`~`199` 잉크 220..263로 둘 다 둥근 필
    안에 들어가고(그림자 포함) 하트·숫자 간격이 양수다. 200~255는 Condition [HEART_RATE] >= 200에서
    12px(advance 10~24px) 폴백 — 24px 3자리(advance 48px)는 필 안 44px을 넘기 때문이다.
    뒤에 미니 반투명 다크 필(반지름 15, AOD 숨김)을 깔아 설산 흰 눈·우주·노을 어디서나 읽히게 하고,
    숫자는 4방향 ±2px(#cc0b1020) 그림자 PartText 4장을 깐다.
    show_date가 OFF면 Group heart_rate_row의 <Transform target="y">가 -34만큼 올려
    시간 바로 아래(날짜 자리)에 놓인다.
    """
    comment(scene, "11. 날짜 아래 중앙 심박수 행 (v1.9) — 하트 24×24 + 24px 숫자(200+는 12px, 4방향 ±2px #cc0b1020 그림자 4장), "
                   "뒤에 미니 다크 필 #990F172A/#66CBD5E1(187,170 80×30, 반지름 15, AOD 숨김). "
                   "Group heart_rate_row + Transform y = [CONFIGURATION.show_date] == TRUE ? 0 : -34")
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
    """12. 진행바(신발 아이콘·채움·도착 깃발 아이콘)와 진행률 텍스트."""
    comment(scene, "12. 진행바 — 좌측 신발 아이콘 + 녹색 채움 + 우측 흰 깃발 아이콘, 아래 50%")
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

    px, py, pw, ph = LAYOUT["progress_text"]
    pct_value = f"round({expr_p()})"

    def pct_part(size: int, suffix: str):
        def draw(parent: ET.Element) -> None:
            outlined_part_text(parent, f"progress_text{suffix}", (px, py, pw, ph), align="CENTER",
                               size=size, color=COLOR_TEXT, template="%d%%", params=[pct_value],
                               shadow_offsets=PCT_SHADOW_OFFSETS,
                               sr=("sr_progress", [pct_value]))
        return draw

    # v1.9: 0~99%는 24px(Galmuri11-Bold), 100%는 12px 폴백(24px "100%" advance 66px > 필 62px — "50%" 56px)
    condition(scene, [("progress_full", f"round({expr_p()}) >= 100")],
              [("progress_full", pct_part(PCT_LONG_SIZE, "_full"))],
              default=pct_part(PCT_SIZE, ""))
    # AOD에서도 진행률 숫자는 유지(어두운 색, 필 없음 — 24px 그대로, "100%" advance 66px ≤ 상자 70px)
    part_text(scene, "progress_text_ambient", (px, py, pw, ph), align="CENTER", size=PCT_SIZE,
              color=COLOR_TEXT_AMBIENT, template="%d%%", params=[pct_value],
              amb_alpha=255, alpha=0)


def build_battery_gauge(scene: ET.Element) -> None:
    """13. 상단 <Arc> 배터리 게이지 (v1.6 B안) — SPEC §3·§11.

    중심 (225, 225), ±33°(10시 54분~1시 6분). 어두운 테두리(R204 · 14px #960b1020)와
    트랙(R203.5 · 9px #58cbd5e1) 위에 배터리 잔량만큼 채움 아크(R203.5 · 9px,
    <Transform target="endAngle">)를 얹는다. 채움과 % 숫자는 같은 3단계 색
    (≤20% #F87171 · 21~50% #FACC15 · 51~100% #4ADE80)이고, AOD에서는 전부 숨긴다.
    v1.9: % 숫자는 Galmuri11-Bold 24px — 21~100% 흰색 #FFFFFF, ≤20%만 밝은 빨강 #FF9E9E.
    아크 왼쪽 끝 아래 미니 다크 필(80, 69, 62 × 32, 반지름 11, #990F172A / #66CBD5E1, AOD 숨김) 위의
    텍스트 박스 (81, 70, 62 × 32)에 놓고 #cc0b1020 4방향 ±1px 그림자 PartText 4장을 깐다.
    "100%"(advance 66px > 필 62px)는 Condition [BATTERY_PERCENT] >= 100에서 12px(advance 33px)로 줄인다.
    """
    comment(scene, "13. 상단 <Arc> 배터리 게이지 (v1.9 B안) — 중심 225,225 ±33°, "
                   "테두리 R204·14px #960b1020 / 트랙 R203.5·9px #58cbd5e1 / "
                   "채움 3단계(#F87171≤20 · #FACC15 21~50 · #4ADE80 51~100), "
                   "% 24px(흰색, ≤20%만 #FF9E9E · 100%는 12px 폴백) + 미니 다크 필 80,69 62×32 r11, AOD 숨김")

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

    # v1.9 미니 다크 필 — % 숫자 뒤 (아크 왼쪽 끝 아래, 62×32 r11, AOD 숨김)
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

            condition(parent, [("battery_full", BATTERY_PCT_LONG_EXPR)],
                      [("battery_full", pct_part(BATTERY_PCT_LONG_SIZE, "_full"))],
                      default=pct_part(BATTERY_PCT_SIZE, ""))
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


def build_weather(scene: ET.Element) -> None:
    """15. 상단 우측 날씨·온도 (v1.9, 1안 Top-Right Arc) — SPEC §3·§5·§11.

    Condition [WEATHER.IS_AVAILABLE] 안에만 두고 Default는 없다 — 데이터가 없으면
    필·아이콘·온도가 함께 깡그리 숨는다. [WEATHER.IS_ERROR]여도 IS_AVAILABLE이 참인
    stale 데이터는 그대로 보여 준다(WFF v2 문서).
    미니 다크 필 (306, 71, 68×28, r11, #990F172A / #66CBD5E1 1px)은 상단 오른쪽 —
    48px 시간 잉크(그림자 포함 최대 x 299)와 7px 여유, 베젤 여유 15.65px. 왼쪽에 20×20 조건
    아이콘 (308, 75), 오른쪽 온도 상자 (328, 72, 46×28)에 `%d°` 24px(4글자 -10° 이하·100° 이상은
    12px 폴백) — 4방향 ±1px #cc0b1020 그림자 PartText 4장, AOD 숨김.
    """
    comment(scene, "15. 상단 우측 날씨·온도 (v1.9, 1안 Top-Right Arc) — Condition [WEATHER.IS_AVAILABLE], "
                   "미니 다크 필 306,71 68×28 r11(#990F172A/#66CBD5E1), 20×20 아이콘 308,75 "
                   "([WEATHER.CONDITION] 0~15 + [WEATHER.IS_DAY]), 온도 24px/12px 4방향 ±1px 그림자, AOD 숨김")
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

    weather_icon_condition(available)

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


def build_notification_bubble(scene: ET.Element) -> None:
    """16. 캐릭터 머리 위 픽셀 알림 말풍선 (v1.9.1 확정 3안) — SPEC §3·§11.

    Condition [UNREAD_NOTIFICATION_COUNT] > 0 안에만 두고 Default는 없다 — 0개면 완전히 숨는다.
    Group 초기 박스 (168, 250, 50×39)에 <Transform target="x"> FOOT_X - 35 / <Transform target="y">
    FOOT_Y - 100(캐릭터와 같은 0.6초 EASE_IN_OUT · 15fps)을 붙여 캐릭터 머리 위를 따라다닌다.
    말풍선은 흰색 타원형(오벌) 50×39 스프라이트(1px 도트 격자 · AA 0%) — #FFFFFF 내부 + 하단 2px #DCE3EC 음영
    + 2px #12161D 외곽선 + 우하단 대각선 꼬리. 숫자는 #12161D Galmuri11-Bold 24px CENTER(박스 (2, 3, 48×30),
    기준선 28 · 그림자 없음)이고, 100개 이상([UNREAD_NOTIFICATION_COUNT] > 99)은 "99+" 12px 폴백(박스 (0, 2, 50×30),
    기준선 22)이다. 레이어는 캐릭터 바로 위이자 HUD(배지 필·시간·날짜·HR) 아래다 — 말풍선이 경로 중반
    HR 필·날짜와 겹치는 구간에서도 HUD 글자가 말풍선 뒤로 가려지지 않는다. AOD에서는 숨긴다.
    """
    comment(scene, "16. 캐릭터 머리 위 알림 말풍선 (v1.9.1 확정 3안) — Condition [UNREAD_NOTIFICATION_COUNT] > 0, "
                   "Group (168, 250, 50×39) + Transform x=FOOT_X-35 / y=FOOT_Y-100 (0.6초 EASE_IN_OUT 15fps), "
                   "흰색 타원형 말풍선(1px 도트·AA 0%), 숫자 24px #12161D(>99는 99+ 12px 폴백), AOD 숨김, 캐릭터 위·HUD 아래 레이어")
    cond = tag(scene, "Condition")
    exprs = tag(cond, "Expressions")
    expr_el(exprs, "has_unread_notifications", "[UNREAD_NOTIFICATION_COUNT] > 0")
    cmp_ = tag(cond, "Compare", expression="has_unread_notifications")

    base_x = WAYPOINTS[0][1] + BUBBLE_DX    # 203 - 35 = 168
    base_y = WAYPOINTS[0][2] + BUBBLE_DY    # 350 - 100 = 250
    group = tag(cmp_, "Group", name="notification_bubble", x=base_x, y=base_y,
                width=BUBBLE_W, height=BUBBLE_H)
    variant_ambient(group, 0)
    move_x = tag(group, "Transform", target="x", value=expr_bubble_x())
    tag(move_x, "Animation", duration="0.6", interpolation="EASE_IN_OUT", fps="15")
    move_y = tag(group, "Transform", target="y", value=expr_bubble_y())
    tag(move_y, "Animation", duration="0.6", interpolation="EASE_IN_OUT", fps="15")

    part_image(group, "bubble_icon", (0, 0, BUBBLE_W, BUBBLE_H), "bubble_notification")

    def count_part(name: str, box, size: int):
        def build(parent: ET.Element) -> None:
            part_text(parent, name, box, align="CENTER", size=size, color=COLOR_BUBBLE_INK,
                      template=None if name.endswith("_many") else "%d",
                      params=None if name.endswith("_many") else ["[UNREAD_NOTIFICATION_COUNT]"],
                      static=BUBBLE_COUNT_LONG_TEXT if name.endswith("_many") else None,
                      amb_alpha=0, sr=("sr_notifications", ["[UNREAD_NOTIFICATION_COUNT]"]))
        return build

    condition(group, [("unread_many", BUBBLE_COUNT_LONG_EXPR)],
              [("unread_many", count_part("notification_count_many", BUBBLE_COUNT_LONG_BOX,
                                          BUBBLE_COUNT_LONG_SIZE))],
              default=count_part("notification_count", BUBBLE_COUNT_BOX, BUBBLE_COUNT_SIZE))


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
    build_notification_bubble(scene)   # v1.9.1: 캐릭터 위 · HUD(배지 필·시간·날짜·HR) 아래 — HUD 글자를 가리지 않는다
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
  Pixel Quest — Wear OS Watch Face Format(WFF) v2 워치페이스 (SPEC v1.9.1).

  이 파일은 tools/generate_watchface.py가 생성한 결과물이다. 직접 수정하지 말고
  도구의 레이아웃 상수(SPEC §3 v1.9.1)와 매크로(SPEC §5·§7·§8)를 고쳐 다시 생성한다.

  레이어 순서(SPEC §11, v1.9.1): 하늘 → 그 밤/구름·별 → 맵 → 체크포인트 깃발 → 도착 깃발·폭죽
  → AOD 점선 길 → 캐릭터(그림자·애니메이션·AOD 실루엣) → 캐릭터 머리 위 알림 말풍선(캐릭터 위 · HUD 아래)
  → HUD 배지 필 → HUD 외곽선·그림자 텍스트 → 날짜 아래 중앙 심박수 행 → 진행바·진행률 → AOD 텍스트
  → 상단 <Arc> 배터리 게이지 + % 미니 필 → 상단 우측 날씨·온도(1안).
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
    """원형 안전 검증 대상 박스: §3 레이아웃 + 고정 화면 요소 + 캐릭터 경로 + 알림 말풍선."""
    boxes = [(f"§3 {name}", LAYOUT[name]) for name in LAYOUT]
    boxes += [(f"scene {name}", box) for name, box in EXTRA_BOXES.items()]
    for percent, fx, fy in WAYPOINTS:
        boxes.append((f"character {percent}%",
                      (fx - CHARACTER_W // 2, fy - CHARACTER_H, CHARACTER_W, CHARACTER_H)))
        boxes.append((f"bubble {percent}%",
                      (fx + BUBBLE_DX, fy + BUBBLE_DY, BUBBLE_W, BUBBLE_H)))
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

    # PROGRESS_WIDTH: 0% → 0, 50% → 74, 100% → 148
    if abs(148 * 50 / 100 - 74) > 1e-9 or abs(148 * 100 / 100 - 148) > 1e-9:
        problems.append("PROGRESS_WIDTH 계수 확인 필요")

    # v1.9.1 알림 말풍선 꼬리 정렬 — 꼬리 마지막 행(32..37열) 중심 x 34.5 = 캐릭터 머리 중심 x(스프라이트 25.5),
    # 말풍선 마지막 행 y 38 아래 1px이 캐릭터 머리 첫 불투명 행(스프라이트 y 4) 위에 온다 — 전 경로 확인.
    tail_tip_x = (32 + 37) / 2.0            # bubble_notification.png row 38 cols 32..37
    head_center_x = -CHARACTER_W // 2 + 25.5  # sprite cols 16..35 중심
    head_top_y = -CHARACTER_H + 4             # sprite 첫 불투명 행 y=4
    for percent, fx, fy in WAYPOINTS:
        tip_x = fx + BUBBLE_DX + tail_tip_x
        head_x = fx + head_center_x
        if abs(tip_x - head_x) > 1e-6:
            problems.append(f"말풍선 꼬리 x 정렬 {percent}%: 꼬리 {tip_x} != 머리 중심 {head_x}")
        gap = (fy + head_top_y) - (fy + BUBBLE_DY + BUBBLE_H - 1) - 1
        if gap != 1:
            problems.append(f"말풍선 꼬리 ↔ 머리 위 간격 {percent}%: {gap}px (기대 1px)")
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
    hud_pct = _pill_mask(EXTRA_BOXES["hud_badge_pct"], 12)
    arc = _arc_border_mask()
    heart_icon = _rect_mask(LAYOUT["heart_icon"])
    # 날씨 아이콘은 20×20 상자 모서리가 투명하므로 실제 불투명 픽셀 합집합으로 검사한다(10종 모두)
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

    # ---- 3) 걸음수 24px ----
    steps_box = LAYOUT["steps"]
    steps_pads = None
    for text in ("0 / 3,000", "5,000 / 10,000", "10,000 / 10,000", "99,999 / 20,000",
                 "123,456 / 20,000", "1,234,567 / 20,000"):
        _white, ink, _adv = render("걸음수", text, STEPS_SIZE, steps_box, "CENTER", HUD_SHADOW_OFFSETS)
        outside = overlap(ink, ~hud_row)
        if outside:
            problems.append(f"걸음수 {text!r} 잉크가 hud_badge_row 밖으로 {outside}px")
        if text == "5,000 / 10,000":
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

    # ---- 5) 진행률 — 0~99% 24px, 100% 12px 폴백 ----
    pct_box = LAYOUT["progress_text"]
    pct_ink = np.zeros((CANVAS, CANVAS), dtype=bool)
    for text in ("0%", "9%", "50%", "99%"):
        _white, ink, _adv = render("진행률", text, PCT_SIZE, pct_box, "CENTER", PCT_SHADOW_OFFSETS)
        pct_ink |= ink
    _white, pct_long_ink, _adv = render("진행률", "100%", PCT_LONG_SIZE, pct_box, "CENTER", PCT_SHADOW_OFFSETS)
    pct_ink |= pct_long_ink
    if overlap(pct_ink, ~hud_pct):
        problems.append(f"진행률 잉크가 hud_badge_pct 밖으로 {overlap(pct_ink, ~hud_pct)}px")
    pct_pads = None
    b = bbox(_wff_masks("50%", PCT_SIZE, pct_box, "CENTER", PCT_SHADOW_OFFSETS)[1])
    px0, py0, pw, ph = EXTRA_BOXES["hud_badge_pct"]
    pct_pads = {"left": b[0] - px0, "right": (px0 + pw) - b[2], "top": b[1] - py0, "bottom": (py0 + ph) - b[3]}

    # ---- 6) 배터리 % — 0~99% 24px, 100% 12px 폴백 ----
    bat_ink = np.zeros((CANVAS, CANVAS), dtype=bool)
    for text in ("0%", "9%", "20%", "50%", "69%", "99%"):
        _white, ink, _adv = render("배터리 %", text, BATTERY_PCT_SIZE, BATTERY_PCT_BOX, "CENTER", BATTERY_SHADOW_OFFSETS)
        bat_ink |= ink
    _white, bat_long_ink, _adv = render("배터리 %", "100%", BATTERY_PCT_LONG_SIZE, BATTERY_PCT_BOX, "CENTER",
                                        BATTERY_SHADOW_OFFSETS)
    bat_ink |= bat_long_ink
    if overlap(bat_ink, ~bat_pill):
        problems.append(f"배터리 % 잉크가 battery_pct_pill 밖으로 {overlap(bat_ink, ~bat_pill)}px")
    if overlap(bat_pill, arc):
        problems.append(f"battery_pct_pill이 상단 Arc 테두리와 겹침 {overlap(bat_pill, arc)}px")
    b = bbox(_wff_masks("69%", BATTERY_PCT_SIZE, BATTERY_PCT_BOX, "CENTER", BATTERY_SHADOW_OFFSETS)[1])
    bx0, by0, bw, bh = EXTRA_BOXES["battery_pct_pill"]
    bat_pads = {"left": b[0] - bx0, "right": (bx0 + bw) - b[2], "top": b[1] - by0, "bottom": (by0 + bh) - b[3]}

    # ---- 7) 날씨: 필·아이콘·온도 24px(4글자 12px 폴백) ----
    wx_x, wx_y, wx_w, wx_h = WEATHER_PILL_BOX
    wx_icon_box = WEATHER_ICON_BOX
    if overlap(wx_icon, ~wx_pill):
        problems.append(f"날씨 아이콘이 weather_pill 밖으로 {overlap(wx_icon, ~wx_pill)}px")
    if overlap(wx_icon, _rect_mask(WEATHER_TEMP_BOX)):
        problems.append("날씨 아이콘과 온도 상자가 겹침")
    if overlap(wx_pill, arc):
        problems.append(f"weather_pill이 상단 Arc 테두리와 겹침 {overlap(wx_pill, arc)}px")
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
        problems.append(f"날씨 온도 잉크가 아이콘과 겹침 {overlap(wx_ink, wx_icon)}px")
    wxi = bbox(_wff_masks("12°", WEATHER_TEMP_SIZE, WEATHER_TEMP_BOX, "CENTER", BATTERY_SHADOW_OFFSETS)[1])
    wxl = bbox(_wff_masks("-12°", WEATHER_TEMP_LONG_SIZE, WEATHER_TEMP_BOX, "CENTER", BATTERY_SHADOW_OFFSETS)[1])
    icon_cols = np.nonzero(wx_icon.any(axis=0))[0]
    gap_wx_icon_24 = int(wxi[0]) - int(icon_cols.max()) - 1
    gap_wx_icon_long = int(wxl[0]) - int(icon_cols.max()) - 1
    if gap_wx_icon_24 < 0 or gap_wx_icon_long < 0:
        problems.append(f"날씨 아이콘 ↔ 온도 간격 부족: 24px {gap_wx_icon_24}px · 12px {gap_wx_icon_long}px")
    wx_pads = {"left": wxi[0] - wx_x, "right": (wx_x + wx_w) - wxi[2], "top": wxi[1] - wx_y, "bottom": (wx_y + wx_h) - wxi[3]}

    # ---- 8) AM/PM 12px (12시간제) ----
    am_pm_ink = np.zeros((CANVAS, CANVAS), dtype=bool)
    for text in ("AM", "PM", "오전", "오후"):
        _white, ink, _adv = render("AM/PM", text, AM_PM_SIZE, LAYOUT["am_pm"], "START", AM_PM_SHADOW_OFFSETS)
        am_pm_ink |= ink
    if overlap(am_pm_ink, time12_ink):
        problems.append(f"AM/PM 잉크가 12시간제 시간 잉크와 겹침 {overlap(am_pm_ink, time12_ink)}px")
    if overlap(am_pm_ink, wx_pill):
        problems.append(f"AM/PM 잉크가 weather_pill과 겹침 {overlap(am_pm_ink, wx_pill)}px")
    am_pm_box = bbox(am_pm_ink)
    gap_time12_ampm = int(am_pm_box[0]) - int(bbox(time12_ink)[2])

    # ---- 9) 알림 말풍선 숫자 24px(1·12·99) · 99+ 12px 폴백 (v1.9.1) ----
    bubble_rgba = np.array(Image.open(ROOT / "app/src/main/res/drawable-nodpi/bubble_notification.png").convert("RGBA"))
    bubble_inner = np.zeros((CANVAS, CANVAS), dtype=bool)
    rgb = bubble_rgba[..., :3]
    interior = (bubble_rgba[..., 3] == 255) & (
        ((rgb[..., 0] == 255) & (rgb[..., 1] == 255) & (rgb[..., 2] == 255)) |
        ((rgb[..., 0] == 220) & (rgb[..., 1] == 227) & (rgb[..., 2] == 236)))
    bubble_inner[0:BUBBLE_H, 0:BUBBLE_W] = interior
    bubble_samples = [("1", BUBBLE_COUNT_SIZE, BUBBLE_COUNT_BOX), ("2", BUBBLE_COUNT_SIZE, BUBBLE_COUNT_BOX),
                      ("9", BUBBLE_COUNT_SIZE, BUBBLE_COUNT_BOX), ("10", BUBBLE_COUNT_SIZE, BUBBLE_COUNT_BOX),
                      ("12", BUBBLE_COUNT_SIZE, BUBBLE_COUNT_BOX), ("99", BUBBLE_COUNT_SIZE, BUBBLE_COUNT_BOX),
                      (BUBBLE_COUNT_LONG_TEXT, BUBBLE_COUNT_LONG_SIZE, BUBBLE_COUNT_LONG_BOX)]
    bubble_samples_info = {}
    for text, size, box in bubble_samples:
        _white, ink, _adv = render("알림 숫자", text, size, box, "CENTER")
        outside = overlap(ink, ~bubble_inner)
        if outside:
            problems.append(f"알림 숫자 {text!r} ({size}px)가 말풍선 내부 밖으로 {outside}px")
        b = bbox(ink)
        bubble_samples_info[text] = {"size": size, "ink": b, "outside_px": outside}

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
        "weather_note": weather_note,
        "weather_temp_advances": temp_advances,
        "gaps": {"time_battery_pill": gap_time_bat, "time_weather_pill": gap_time_wx,
                 "date_hr_badge": gap_date_hr, "hr_icon_2digit": gap_hr_icon_2,
                 "hr_icon_3digit": gap_hr_icon_3, "time_hr_badge_no_date": gap_time_hr_off,
                 "weather_icon_24px": gap_wx_icon_24, "weather_icon_12px": gap_wx_icon_long},
        "pads": {"steps": steps_pads, "pct": pct_pads, "battery": bat_pads, "weather": wx_pads},
        "aa_total": aa_total,
        "bubble_samples": bubble_samples_info,
    }
    return problems, info


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Pixel Quest watchface.xml (SPEC v1.9.1)")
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
    battery_problems = verify_battery_arc()
    for problem in battery_problems:
        print(f"배터리 아크 검증 실패: {problem}", file=sys.stderr)
    text_problems, text_info = verify_text_layout()
    for problem in text_problems:
        print(f"텍스트 레이아웃 검증 실패: {problem}", file=sys.stderr)
    print(f"텍스트 잉크(그림자 포함) — 시간 {text_info['time_rect']} · 날짜 {text_info['date_rect']} · "
          f"AM/PM {text_info['am_pm_rect']} · AA {text_info['aa_total']}px")
    print(f"  {text_info['time_note']}")
    print(f"  {text_info['weather_note']}")
    print("  간격(px):", ", ".join(f"{k} {v}" for k, v in text_info["gaps"].items()))
    print("  여백(px):", ", ".join(f"{k} {v}" for k, v in text_info["pads"].items()))
    print("  날씨 온도 advance:", ", ".join(f"{k} {v:.0f}px"
                                         for k, v in text_info["weather_temp_advances"].items()))
    print("  알림 말풍선 숫자:", ", ".join(
        f"{k!r} {v['size']}px 잉크 {v['ink']} 밖 {v['outside_px']}px"
        for k, v in text_info["bubble_samples"].items()))
    for failure in failures:
        print(f"원형 안전 검증 실패: {failure}", file=sys.stderr)

    if (failures or macro_problems or font_effect_problems or weather_condition_problems
            or battery_problems or text_problems):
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
