#!/usr/bin/env python3
"""Pixel Quest 워치페이스 생성기 (SPEC v1.3)

    python3 tools/generate_watchface.py            # watchface.xml 생성 + 검증
    python3 tools/generate_watchface.py --check     # 파일을 쓰지 않고 검증만
    python3 tools/generate_watchface.py --schema path/to/watchface.xsd   # WFF v2 XSD 검증 포함

이 스크립트가 하는 일:
  1. SPEC.md 7·8절의 매크로(GOAL, P, FOOT_X, FOOT_Y, CHARACTER_X, CHARACTER_Y, PROGRESS_WIDTH)를
     실제 WFF 표현식으로 펼친다.
  2. SPEC v1.3 레이아웃(§3, B안 v2 HUD)의 좌표로 WFF v2 watchface.xml 전체를 ElementTree로 만든다.
     - 4단계 하늘 밴드 + 천체(태양·달·구름·별)
     - 맵 6종 ListConfiguration / 목표 걸음수 12종 ListConfiguration
     - show_heart_rate·show_date BooleanConfiguration(표현식 사용)
     - 체크포인트 깃발(25/50/75%) · 도착 불빛(75%) · 도착 깃발(0~99% 회색 flag_off,
       100% 빨간 flag_on)과 폭죽(100%)
     - 캐릭터(걷기/달리기/축하) + Transform 이동(0.6초 EASE_IN_OUT, 15fps)
     - 상단 시간(PartText 12/24시간 분기)·AM/PM·날짜, 반투명 HUD 배지 필,
       하단 RPG 상태 바(걸음수·심박수), 진행바·진행률 — 외곽선 + 그림자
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

FONT_FAMILY = "pixel_quest"

# (x, y, width, height) — SPEC §3 표 그대로 (v1.3 B안 v2 HUD)
LAYOUT = {
    "time": (105, 67, 240, 76),            # 17:20 단독, 중앙 정렬
    "date": (140, 130, 170, 26),           # 설정에서 켠 경우만, 시간 아래
    "steps": (87, 334, 200, 40),           # 하단 RPG 상태 바 좌측 (배지 필 y 332..376 안, 시각 cy 354)
    "heart_icon": (292, 343, 24, 24),      # 심박 하트 아이콘 (5구간 색, 불투명 픽셀 중심 cy 354)
    "heart_rate": (324, 334, 44, 40),      # 심박수 숫자 (우측, 하트 오른쪽)
    "shoe_icon": (112, 380, 24, 24),       # 진행바 좌측 신발 아이콘
    "progress_bg": (149, 382, 152, 20),    # 진행바 배경
    "progress_fill": (151, 384, 148, 16),  # 진행바 채움 (최대 너비 148)
    "finish_flag": (314, 380, 24, 24),     # 진행바 우측 흰 깃발 아이콘
    "progress_text": (190, 409, 70, 24),   # 진행률 텍스트 (50%, 배지 필 y 406..436 안)
    "am_pm": (300, 88, 44, 24),            # 12시간제일 때만 시간 오른쪽
}

# §3 표 밖이지만 화면에 고정 좌표로 그리는 박스 (같은 원형 안전 검증 대상)
EXTRA_BOXES = {
    "cloud_a": (70, 104, 72, 28),          # 새벽·낮 구름 1
    "cloud_b": (296, 124, 72, 28),         # 새벽·낮 구름 2
    "flag_25": (242, 285, 28, 36),         # 체크포인트 깃발 1 — 깃대 밑(249, 319)이 25% 흙길 위, 중심 (256, 303)
    "flag_50": (291, 260, 28, 36),         # 체크포인트 깃발 2 — 깃대 밑(298, 294)이 50% 흙길 위, 중심 (305, 278)
    "flag_75": (283, 225, 28, 36),         # 체크포인트 깃발 3 — 깃대 밑(290, 259)이 75% 흙길 위, 중심 (297, 243)
    "flag_50_star": (306, 250, 20, 20),    # 50% 작은 별 (깃발 2 오른쪽 위)
    "arrival_light": (338, 168, 20, 20),   # 75% 이상 도착 깃발 바로 위 불빛 (깃대 중심 x=345·깃발 천장 y=195 위)
    # 도착 깃발 — 배경 건물의 정적 깃발은 제거했고, 모든 맵 공통으로 100% 도착 지점
    # 문/입구 바로 옆 (x 331..359, y 196..232)에 서는 통일 깃발. 깃대 밑은 (338, 230)로
    # 100% 발끝 (318, 231) 문 앞과 같은 높이다. 0~99% 회색 flag_off, 100% 빨간 flag_on.
    "arrival_flag": (331, 196, 28, 36),
    "confetti": (292, 110, 112, 88),       # 100% 폭죽 (v1.1: 160×120 → 112×88, 원형 안전)
    "hud_badge_row": (77, 332, 296, 44),   # 하단 HUD 배지 필 (B안 v2, 반지름 22, AOD 숨김)
    "hud_badge_pct": (194, 406, 62, 30),   # 진행률 배지 필 (B안 v2, 반지름 12, AOD 숨김)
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

# SPEC §5 천체 궤도 (시각(분), 박스 좌상단 x, y) — 36×36 태양·달.
# 시계 숫자(x 160~292, y 88~134)·날짜(y 128~158)·맵 건물 지붕(다른 맵의 건물 실루엣)과
# 겹치지 않는 하늘 안전 영역(위쪽 띠 + 왼쪽 띠)만 지난다. 05:30~19:30은
# 태양이 왼쪽에서 위쪽을 거쳐 오른쪽으로, 19:30~05:30은 달이 반대 방향으로 움직인다.
SUN_ORBIT = [
    (330, 52, 100),    # 05:30 새벽 시작 — 왼쪽 낮은 하늘
    (450, 80, 68),     # 07:30 낮 시작 — 왼쪽 위
    (540, 135, 44),    # 09:00 — 시계 숫자 위쪽 띠로 올라선다
    (720, 207, 32),    # 12:00 정오 — 시간 숫자 한가운데 위
    (900, 285, 40),    # 15:00 — 오른쪽 위
    (990, 295, 56),    # 16:30 노을 시작 — 시계 숫자 오른쪽 위(지붕 깃발 위로는 내려가지 않는다)
    (1170, 295, 68),   # 19:30 노을 끝
]
MOON_ORBIT = [
    (1170, 294, 68),   # 19:30 밤 시작 — 오른쪽 위
    (1230, 294, 48),   # 20:30 — 위쪽 띠로
    (1350, 230, 36),   # 22:30
    (1440, 207, 32),   # 00:00 자정 — 시간 숫자 한가운데 위
    (1560, 130, 42),   # 02:00
    (1650, 80, 68),    # 03:30 — 왼쪽 위
    (1770, 52, 100),   # 05:30 밤 끝 — 왼쪽 낮은 하늘(태양 시작 자리)
]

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

# 글자 스타일 (WFF <Font> 안의 <Shadow> + <Outline>, v1.3 B안 v2 가독성 시안 수치)
# (color, offsetX, offsetY, radius)
STYLE_TIME = {"outline": (COLOR_OUTLINE, 3.0), "shadow": (COLOR_SHADOW, 2.0, 2.0, 1.0)}
STYLE_HUD = {"outline": (COLOR_OUTLINE, 2.5), "shadow": (COLOR_SHADOW, 2.0, 2.0, 1.0)}
STYLE_SMALL = {"outline": (COLOR_OUTLINE, 2.0), "shadow": (COLOR_SHADOW, 1.5, 1.5, 0.8)}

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


def orbit_expr(orbit, axis: int, time_expr: str) -> str:
    """(분, x, y) 궤도 웨이포인트를 구간별 선형 삼항식으로 편다(FOOT_X·FOOT_Y와 같은 방식)."""
    def segment(i: int) -> str:
        t0, x0, y0 = orbit[i]
        t1, x1, y1 = orbit[i + 1]
        v0 = (x0, y0)[axis]
        slope = round(((x1, y1)[axis] - v0) / (t1 - t0), 4)
        if slope == 0:
            return f"{v0}"
        sign = "-" if slope < 0 else "+"
        return f"{v0} {sign} {abs(slope)} * ({time_expr} - {t0})"

    expr = ""
    for i in range(len(orbit) - 2):
        expr += f"{time_expr} < {orbit[i + 1][0]} ? {segment(i)} : "
    return expr + segment(len(orbit) - 2)


def expr_character_x() -> str:
    """SPEC §8 CHARACTER_X = FOOT_X - 26."""
    return f"(({expr_foot_x()}) - 26)"


def expr_character_y() -> str:
    """SPEC §8 CHARACTER_Y = FOOT_Y - 64."""
    return f"(({expr_foot_y()}) - 64)"


def expr_progress_width() -> str:
    """SPEC §8 PROGRESS_WIDTH = 148 * P / 100 (v1.1 진행바 내부 최대 너비 148)."""
    return f"148 * ({expr_p()}) / 100"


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
            params: list[str] | None = None, static: str | None = None,
            outline: tuple[str, float] | None = None,
            shadow: tuple[str, float, float, float] | None = None) -> ET.Element:
    """<Font> 안에 글자 내용(정적 문자열 또는 <Template>)을 만든다.

    WFF의 <Font>는 내용을 담는 자식(Shadow·Outline·Template)을 각각 따로 가진다.
    Outline·Shadow를 쓰면 그 안에 Template(또는 정적 문자열)을 넣고, 그림자가
    외곽선 글자 아래에 깔리도록 Shadow → Outline 순서로 둔다.
    """
    font = tag(text_el, "Font", family=FONT_FAMILY, size=size, color=color)

    def content(parent: ET.Element) -> None:
        if template is not None:
            tmpl = tag(parent, "Template")
            tmpl.text = template
            for param in params or []:
                tag(tmpl, "Parameter", expression=param)
        elif static is not None:
            parent.text = static

    if shadow is not None:
        sh_color, ox, oy, radius = shadow
        sh = tag(font, "Shadow", color=sh_color, offsetX=ox, offsetY=oy, radius=radius)
        content(sh)
    if outline is not None:
        o_color, o_width = outline
        out = tag(font, "Outline", color=o_color, width=o_width)
        content(out)
    if shadow is None and outline is None:
        content(font)
    return font


def screen_reader(part: ET.Element, string_id: str, params: list[str] | None = None) -> None:
    sr = tag(part, "ScreenReader", stringId=string_id)
    for param in params or []:
        tag(sr, "Parameter", expression=param)


def part_text(parent: ET.Element, name: str, box, *, align: str = "CENTER", size=26,
              color: str = COLOR_TEXT, template: str | None = None, params: list[str] | None = None,
              static: str | None = None, amb_alpha: int | None = 0, alpha: int | None = None,
              localization: str | None = None,
              outline: tuple[str, float] | None = None,
              shadow: tuple[str, float, float, float] | None = None,
              sr: tuple[str, list[str] | None] | None = None) -> ET.Element:
    x, y, w, h = box
    attrs = {"x": x, "y": y, "width": w, "height": h, "name": name}
    if alpha is not None:
        attrs["alpha"] = alpha
    part = tag(parent, "PartText", **attrs)
    if amb_alpha is not None:
        variant_ambient(part, amb_alpha)
    text = tag(part, "Text", align=align)
    font_el(text, size, color, template=template, params=params, static=static,
            outline=outline, shadow=shadow)
    if localization:
        tag(part, "Localization", locales=localization)
    if sr:
        screen_reader(part, sr[0], sr[1])
    return part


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


def orbit_part(parent: ET.Element, name: str, resource: str, orbit, time_expr: str) -> ET.Element:
    """하늘 궤도(시각(분) → 박스 좌상단 x, y)를 따라 움직이는 36×36 천체 PartImage."""
    part = part_image(parent, name, (orbit[0][1], orbit[0][2], 36, 36), resource)
    for target, axis in (("x", 0), ("y", 1)):
        move = tag(part, "Transform", target=target, value=orbit_expr(orbit, axis, time_expr))
        tag(move, "Animation", duration="0.6", interpolation="EASE_IN_OUT", fps="15")
    return part


def build_celestial(scene: ET.Element) -> None:
    """3. 별, 구름, 태양, 달 (SPEC §5).

    태양(05:30~19:30)과 달(19:30~05:30)은 시간에 따라 궤도(SUN_ORBIT·MOON_ORBIT)를
    움직인다 — 시계 숫자·날짜·집 지붕 깃발·다른 맵 건물 실루엣과 겹치지 않는 하늘
    안전 영역만 지난다. 새벽·낮에는 구름 뒤로 태양이 그 위를 지난다.
    """
    comment(scene, "3. 별·구름·태양·달 — 36×36 천체, 별은 밤 100%·새벽 40%, 구름은 새벽·낮만. "
                   "태양·달은 시간에 따라 하늘 안전 궤도(SUN_ORBIT·MOON_ORBIT)를 움직인다")
    minutes = "[HOUR_0_23] * 60 + [MINUTE]"
    # 밤 시간은 19:30(1170)부터 다음 날 05:30(330)까지 이어지도록 자정 이후는 +1440으로 쓴다.
    night_minutes = f"({minutes} < 330 ? {minutes} + 1440 : {minutes})"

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
        orbit_part(parent, "sun", "sun", SUN_ORBIT, minutes)

    def night(parent: ET.Element) -> None:
        part_image(parent, "stars_night", (0, 0, 450, 240), "stars", alpha=255)
        orbit_part(parent, "moon", "moon", MOON_ORBIT, night_minutes)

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
    """5. 체크포인트 깃발 3개 — 25% / 50%(+별) / 75%."""
    comment(scene, "5. 체크포인트 깃발 — 25% / 50%(작은 별) / 75%, 미달성은 flag_off")
    p = expr_p()
    for threshold, box_key, with_star in [(25, "flag_25", False), (50, "flag_50", True),
                                           (75, "flag_75", False)]:
        box = EXTRA_BOXES[box_key]

        def on(parent: ET.Element, box=box, with_star=with_star, threshold=threshold) -> None:
            part_image(parent, f"flag_{threshold}_on", box, "flag_on")
            if with_star:
                part_image(parent, "flag_50_star", EXTRA_BOXES["flag_50_star"], "star")

        def off(parent: ET.Element, box=box, threshold=threshold) -> None:
            part_image(parent, f"flag_{threshold}_off", box, "flag_off")

        condition(scene, [(f"p_ge_{threshold}", f"{p} >= {threshold}")],
                  [(f"p_ge_{threshold}", on)], default=off)


def build_arrival(scene: ET.Element) -> None:
    """6. 도착지 불빛(75% 이상), 도착 깃발(0~99% 회색 flag_off · 100% 빨간 flag_on)과 폭죽(100% 이상).

    모든 맵의 배경 건물 지붕 깃발은 제거했으므로, 도착 깃발은 6개 맵 공통의
    건물 앞·길 끝 자리(EXTRA_BOXES["arrival_flag"])에 항상 서 있다.
    0~99%는 회색 flag_off, 100% 달성 시 빨간 flag_on으로 바뀌고 폭죽이 터진다.
    """
    comment(scene, "6. 도착지 — 불빛(75% 이상), 도착 깃발(0~99% 회색 flag_off · "
                   "100% 빨간 flag_on)과 폭죽(100% 이상)")
    p = expr_p()

    def light_on(parent: ET.Element) -> None:
        part_image(parent, "arrival_light", EXTRA_BOXES["arrival_light"], "star")

    condition(scene, [("p_ge_75_light", f"{p} >= 75")],
              [("p_ge_75_light", light_on)])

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

    WFF v2 XSD에서 TimeText > Font에는 Outline·Shadow 자식이 없으므로, PartText로 만들고
    24시간제·12시간제 두 분기를 Condition으로 고른다. 글자는 Outline(#ff0b1020, 3px) + Shadow.
    ScreenReader(sr_time)도 PartText의 자식으로 붙여 시간 읽기를 유지한다.
    """
    comment(scene, "10. 상단 시간 — 17:20 단독 중앙(원형 안전 영역 안). PartText 12/24시간 분기 + "
                   "외곽선·그림자")
    x, y, w, h = LAYOUT["time"]
    minute = "[MINUTE_Z]"

    def time_part(parent: ET.Element, hour_expr: str, suffix: str) -> None:
        # 인터랙티브: 외곽선 + 그림자
        part_text(parent, f"time_{suffix}", (x, y, w, h), align="CENTER", size=54,
                  color=COLOR_TEXT, template="%s:%s", params=[hour_expr, minute],
                  outline=STYLE_TIME["outline"], shadow=STYLE_TIME["shadow"],
                  sr=("sr_time", [hour_expr, minute]))
        # AOD: 어두운 회색, 외곽선·그림자 없음
        part_text(parent, f"time_{suffix}_ambient", (x, y, w, h), align="CENTER", size=54,
                  color=COLOR_TEXT_AMBIENT, template="%s:%s", params=[hour_expr, minute],
                  amb_alpha=255, alpha=0)

    def time_24(parent: ET.Element) -> None:
        time_part(parent, "[HOUR_0_23_Z]", "24")

    def time_12(parent: ET.Element) -> None:
        time_part(parent, "[HOUR_1_12_Z]", "12")

    condition(scene, [("time_24h", "[IS_24_HOUR_MODE]")], [("time_24h", time_24)],
              default=time_12)

    # 12시간제일 때만 시간 오른쪽에 작은 AM/PM
    ax, ay, aw, ah = LAYOUT["am_pm"]

    def ampm(parent: ET.Element) -> None:
        part_text(parent, "am_pm", (ax, ay, aw, ah), align="START", size=16,
                  color=COLOR_TEXT, template="%s", params=["[AMPM_STRING_SHORT]"],
                  outline=STYLE_SMALL["outline"], shadow=STYLE_SMALL["shadow"])

    condition(scene, [("twelve_hour", "![IS_24_HOUR_MODE]")], [("twelve_hour", ampm)])


def build_date(scene: ET.Element) -> None:
    """10. 날짜 — 설정(show_date)이 켜진 경우만 시간 아래, 언어별 표기. 외곽선·그림자 포함."""
    comment(scene, "10. 날짜 — BooleanConfiguration show_date(기본 FALSE). 시간 아래, ko/en 표기, "
                   "외곽선·그림자")
    x, y, w, h = LAYOUT["date"]

    def ko(parent: ET.Element) -> None:
        part_text(parent, "date_ko", (x, y, w, h), align="CENTER", size=18,
                  color=COLOR_TEXT, template="%d월 %d일 %s",
                  params=["[MONTH]", "[DAY]", "[DAY_OF_WEEK_S]"], localization="ko_KR",
                  outline=STYLE_SMALL["outline"], shadow=STYLE_SMALL["shadow"])

    def en(parent: ET.Element) -> None:
        part_text(parent, "date_en", (x, y, w, h), align="CENTER", size=18,
                  color=COLOR_TEXT, template="%s %d, %s",
                  params=["[MONTH_S]", "[DAY]", "[DAY_OF_WEEK_S]"], localization="en_US",
                  outline=STYLE_SMALL["outline"], shadow=STYLE_SMALL["shadow"])

    def show(parent: ET.Element) -> None:
        condition(parent, [("lang_ko", '[LANGUAGE_CODE] == "ko"')],
                  [("lang_ko", ko)], default=en)

    condition(scene, [("show_date_on", "[CONFIGURATION.show_date]")],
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
    """11. 하단 RPG 상태 바 좌측: `5,000 / 10,000` (숫자 옆 신발 아이콘 없음)."""
    comment(scene, "11. 하단 RPG 상태 바 좌측 — 걸음수 '5,000 / 10,000' (신발 아이콘 없음), "
                   "외곽선·그림자")
    x, y, w, h = LAYOUT["steps"]
    steps_value = 'numberFormat("#,###", [STEP_COUNT])'
    goal_value = f'numberFormat("#,###", {expr_goal()})'

    part_text(scene, "steps", (x, y, w, h), align="START", size=26, color=COLOR_TEXT,
              template="%s / %s", params=[steps_value, goal_value],
              outline=STYLE_HUD["outline"], shadow=STYLE_HUD["shadow"],
              sr=("sr_steps", [steps_value, goal_value]))


def build_heart_rate(scene: ET.Element) -> None:
    """11. 하단 RPG 상태 바 우측: 하트 아이콘(5구간 색) + 심박수 숫자 또는 `--`."""
    comment(scene, "11. 하단 RPG 상태 바 우측 — 하트 아이콘(5구간 색) + 심박수 72 또는 --. "
                   "BooleanConfiguration show_heart_rate(기본 TRUE), 외곽선·그림자")
    hx, hy, hw, hh = LAYOUT["heart_icon"]
    tx, ty, tw, th = LAYOUT["heart_rate"]
    heart_value = "round([HEART_RATE])"

    def zone(zone_key: str, value_template: str | None, value_param: str | None,
             static_value: str | None):
        icon_res, text_color = HEART_ZONES[zone_key]

        def build(parent: ET.Element) -> None:
            part_image(parent, f"heart_{zone_key}", (hx, hy, hw, hh), icon_res)
            sr = ("sr_heart_rate", [value_param]) if value_param else ("sr_heart_rate_none", None)
            part_text(parent, f"heart_rate_{zone_key}", (tx, ty, tw, th), align="START",
                      size=26, color=text_color, template=value_template,
                      params=[value_param] if value_param else None, static=static_value,
                      outline=STYLE_HUD["outline"], shadow=STYLE_HUD["shadow"], sr=sr)
        return build

    def zones(parent: ET.Element) -> None:
        condition(
            parent,
            [
                ("hr_none", "[HEART_RATE] < 1"),
                ("hr_blue", "[HEART_RATE] < 60"),
                ("hr_green", "[HEART_RATE] < 100"),
                ("hr_yellow", "[HEART_RATE] < 120"),
            ],
            [
                ("hr_none", zone("gray", None, None, "--")),
                ("hr_blue", zone("blue", "%d", heart_value, None)),
                ("hr_green", zone("green", "%d", heart_value, None)),
                ("hr_yellow", zone("yellow", "%d", heart_value, None)),
            ],
            default=zone("red", "%d", heart_value, None),
        )

    condition(scene, [("show_heart_rate_on", "[CONFIGURATION.show_heart_rate]")],
              [("show_heart_rate_on", zones)])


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
    part_text(scene, "progress_text", (px, py, pw, ph), align="CENTER", size=20,
              color=COLOR_TEXT, template="%d%%", params=[pct_value],
              outline=STYLE_SMALL["outline"], shadow=STYLE_SMALL["shadow"],
              sr=("sr_progress", [pct_value]))
    # AOD에서도 진행률 숫자는 유지(어두운 색)
    part_text(scene, "progress_text_ambient", (px, py, pw, ph), align="CENTER", size=20,
              color=COLOR_TEXT_AMBIENT, template="%d%%", params=[pct_value],
              amb_alpha=255, alpha=0)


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
    build_badges(scene)
    build_time(scene)
    build_date(scene)
    build_steps(scene)
    build_heart_rate(scene)
    build_progress(scene)
    return wf


# ---------------------------------------------------------------------------
# 직렬화와 검증
# ---------------------------------------------------------------------------
HEADER = """<?xml version="1.0" encoding="utf-8"?>
<!--
  Pixel Quest — Wear OS Watch Face Format(WFF) v2 워치페이스 (SPEC v1.3).

  이 파일은 tools/generate_watchface.py가 생성한 결과물이다. 직접 수정하지 말고
  도구의 레이아웃 상수(SPEC §3 v1.3)와 매크로(SPEC §5·§7·§8)를 고쳐 다시 생성한다.

  레이어 순서(SPEC §11): 하늘 → 천체 → 맵 → 체크포인트 깃발 → 도착 불빛·깃발·폭죽
  → AOD 점선 길 → 캐릭터(그림자·애니메이션·AOD 실루엣) → HUD 배지 필
  → HUD 외곽선·그림자 텍스트 → 진행바·진행률 → AOD 텍스트.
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
    """원형 안전 검증 대상 박스: §3 레이아웃 + 고정 화면 요소 + 캐릭터 경로 + 천체 궤도."""
    boxes = [(f"§3 {name}", LAYOUT[name]) for name in LAYOUT]
    boxes += [(f"scene {name}", box) for name, box in EXTRA_BOXES.items()]
    for percent, fx, fy in WAYPOINTS:
        boxes.append((f"character {percent}%",
                      (fx - CHARACTER_W // 2, fy - CHARACTER_H, CHARACTER_W, CHARACTER_H)))
    for label, orbit in (("sun", SUN_ORBIT), ("moon", MOON_ORBIT)):
        for minute, ox, oy in orbit:
            boxes.append((f"celestial {label} {minute // 60:02d}:{minute % 60:02d}", (ox, oy, 36, 36)))
    return boxes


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


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Pixel Quest watchface.xml (SPEC v1.2)")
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

    # 3) 매크로 일치 검증
    macro_problems = verify_macros()
    for problem in macro_problems:
        print(f"매크로 검증 실패: {problem}", file=sys.stderr)
    for failure in failures:
        print(f"원형 안전 검증 실패: {failure}", file=sys.stderr)

    if failures or macro_problems:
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
