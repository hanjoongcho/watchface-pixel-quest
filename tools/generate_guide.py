#!/usr/bin/env python3
"""Pixel Quest 450×450 가이드 이미지 생성기 (SPEC v1.11 §3)

    python3 tools/generate_guide.py

design/guides/guide_450x450.png 를 만든다. 레이아웃 좌표는 tools/generate_watchface.py 의
LAYOUT · EXTRA_BOXES · WAYPOINTS 를 그대로 가져오므로, 가이드와 watchface.xml 은
항상 같은 v1.11 좌표를 쓴다.

그리는 내용:
  · 원형 베젤 r=225(흰 원), 안전 여유 10px 선 r=215(노란 원)
  · 하늘 4밴드 경계(70/60/55/55)와 격자 50px
  · HUD·진행바 박스와 배지 필(§3 v1.11), 날짜 아래 중앙 심박수 행(날짜 ON/OFF 두 자리),
    상단 <Arc> 배터리 게이지·% 미니 필(74×32 — 100%까지 24px), 상단 우측 날씨·온도 미니 필(v1.11 슬림 도트 온도계 16×24 +
    온도 24px), 12시 아크·시간 사이 36×36 분리 날씨 아이콘, 9시 알림 편지봉투·배지
  · 체크포인트 깃발 3개·도착지, 캐릭터 경로와 50% 캐릭터 (v1.8: 해·달 천체·50% 별·75% 불빛 제거)
  · v1.10: 6시 Now Bar(y > 402) 비음 — 진행률 필·텍스트 삭제(걸음수 한 줄로 통합), AOD 전용 진행률만 남김
  · 끝으로 원형 안전 여유를 수학적으로 다시 계산해 출력한다(0px 잘림 확인).
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_watchface as gw  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "design" / "guides" / "guide_450x450.png"

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def load_font(size: int):
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def rgba(hex_color: str, alpha: int = 255):
    value = hex_color.lstrip("#")
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16), alpha


def box_rect(box):
    x, y, w, h = box
    return [x, y, x + w, y + h]


def build_guide() -> Image.Image:
    width = height = gw.CANVAS
    base = Image.new("RGBA", (width, height), (18, 22, 30, 255))

    # ---- 반투명 레이어: 하늘 밴드 · 격자 · 박스 채우기 -------------------------
    layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    band_y = 0
    for color, band_height in zip(gw.SKY_BANDS["day"], gw.BAND_HEIGHTS):
        ld.rectangle([0, band_y, width - 1, band_y + band_height - 1], fill=rgba(color, 34))
        ld.line([(0, band_y + band_height), (width - 1, band_y + band_height)],
                fill=(255, 255, 255, 70), width=1)
        band_y += band_height
    for v in range(50, gw.CANVAS, 50):
        ld.line([(v, 0), (v, height - 1)], fill=(255, 255, 255, 26), width=1)
        ld.line([(0, v), (width - 1, v)], fill=(255, 255, 255, 26), width=1)

    def fill_box(box, color: str, alpha: int = 54):
        ld.rectangle(box_rect(box), fill=rgba(color, alpha))

    fill_box(gw.EXTRA_BOXES["start_zone"], "#50DC78")
    fill_box(gw.EXTRA_BOXES["goal_zone"], "#FFA050")
    for key in ("cloud_a", "cloud_b"):
        fill_box(gw.EXTRA_BOXES[key], "#BDEEFF", 40)
    for key in ("flag_25", "flag_50", "flag_75", "arrival_flag"):
        fill_box(gw.EXTRA_BOXES[key], "#FF5A5A", 60)
    fill_box(gw.EXTRA_BOXES["confetti"], "#FF78FF", 46)
    for key in ("hud_badge_row", "hr_badge", "battery_pct_pill", "weather_pill"):
        fill_box(gw.EXTRA_BOXES[key], "#0F172A", 120)
    fill_box(gw.EXTRA_BOXES["weather_icon"], "#FFD24A", 60)
    fill_box(gw.EXTRA_BOXES["weather_thermo"], "#38BDF8", 90)
    fill_box(gw.ENVELOPE_BOX, "#FFFFFF", 70)
    fill_box((gw.NOTIFY_BADGE_RIGHT - 38, gw.NOTIFY_BADGE_Y, 38, gw.NOTIFY_BADGE_H), "#E5484D", 80)
    fill_box(gw.AOD_PCT_BOX, "#8A93A6", 60)
    for key in ("time", "date", "steps", "heart_icon", "heart_rate", "shoe_icon",
                "progress_bg", "progress_fill", "finish_flag", "am_pm"):
        fill_box(gw.LAYOUT[key], HUD_COLORS[key], 60)
    # v1.7 show_date OFF일 때 심박수 행이 올라가는 자리 (Group Transform y −34)
    bx, by, bw, bh = gw.EXTRA_BOXES["hr_badge"]
    fill_box((bx, by + gw.HEART_ROW_DY_NO_DATE, bw, bh), "#64748B", 70)
    half = gw.WAYPOINTS[5]
    fill_box((half[1] - gw.CHARACTER_W // 2, half[2] - gw.CHARACTER_H, gw.CHARACTER_W, gw.CHARACTER_H),
             "#00FFC8", 70)
    image = Image.alpha_composite(base, layer)

    # ---- 진한 선과 글자: 원본 이미지에 직접 그린다 ----------------------------
    draw = ImageDraw.Draw(image)
    font = load_font(9)
    font_small = load_font(8)

    def outline_box(box, color: str, label: str = "", *, label_pos: tuple | None = None):
        x, y, w, h = box
        draw.rectangle([x, y, x + w, y + h], outline=rgba(color, 235), width=1)
        if label:
            tx, ty = label_pos if label_pos else (x + 2, y + 1)
            draw.text((tx, ty), label, font=font_small, fill=rgba(color, 255))

    # 하늘 밴드 경계 수치
    band_y = 0
    for band_height, label_x in zip(gw.BAND_HEIGHTS, (80, 44, 22, 12)):
        band_y += band_height
        draw.text((label_x, band_y - 10), f"sky y={band_y}", font=font_small,
                  fill=(220, 235, 255, 220))

    # §4 영역
    outline_box(gw.EXTRA_BOXES["start_zone"], "#50DC78", "START", label_pos=(62, 290))
    outline_box(gw.EXTRA_BOXES["goal_zone"], "#FFA050", "GOAL", label_pos=(322, 134))

    # 구름 (v1.8: 해·달 천체 궤도는 제거됐다)
    for key, label in (("cloud_a", "cloud 72×28"), ("cloud_b", "cloud 72×28")):
        outline_box(gw.EXTRA_BOXES[key], "#BDEEFF", label)

    # 체크포인트 깃발
    for key, label in (("flag_25", "FLAG 25%"), ("flag_50", "FLAG 50%"),
                       ("flag_75", "FLAG 75%")):
        outline_box(gw.EXTRA_BOXES[key], "#FF5A5A")
        x, y, w, h = gw.EXTRA_BOXES[key]
        draw.text((x - 2, y - 10), label, font=font_small, fill=(255, 170, 170, 255))
    outline_box(gw.EXTRA_BOXES["arrival_flag"], "#FF5A5A", "flag", label_pos=(333, 235))
    outline_box(gw.EXTRA_BOXES["confetti"], "#FF78FF", "CONFETTI 112×88 (v1.1)",
                label_pos=(294, 112))

    # 캐릭터 경로와 10% 지점
    points = [(fx, fy) for _p, fx, fy in gw.WAYPOINTS]
    draw.line(points, fill=(255, 240, 90, 240), width=3)
    for percent, fx, fy in gw.WAYPOINTS:
        draw.ellipse([fx - 3, fy - 3, fx + 3, fy + 3], fill=(255, 255, 255, 255),
                     outline=(255, 120, 0, 255))
        if percent in (0, 20, 40, 60, 80, 100):
            draw.text((fx - 9, fy + 4), f"{percent}%", font=font_small, fill=(255, 240, 150, 255))
    outline_box((half[1] - gw.CHARACTER_W // 2, half[2] - gw.CHARACTER_H, gw.CHARACTER_W, gw.CHARACTER_H),
                "#00FFC8", "52×64 @50%", label_pos=(half[1] - 20, half[2] - gw.CHARACTER_H - 10))

    # HUD 박스 (SPEC §3 v1.3)
    outline_box(gw.EXTRA_BOXES["hud_badge_row"], "#CBD5E1", "BADGE ROW 77,332 296×44 r22")
    tx_, ty_, tw_, th_ = gw.LAYOUT["time"]
    dx_, dy_, dw_, dh_ = gw.LAYOUT["date"]
    ax_, ay_, aw_, ah_ = gw.LAYOUT["am_pm"]
    outline_box(gw.LAYOUT["time"], HUD_COLORS["time"],
                f"TIME {tx_},{ty_} {tw_}×{th_} {gw.TIME_SIZE}px")
    outline_box(gw.LAYOUT["date"], HUD_COLORS["date"],
                f"DATE {dx_},{dy_} {dw_}×{dh_} {gw.DATE_SIZE}px")
    outline_box(gw.LAYOUT["am_pm"], HUD_COLORS["am_pm"], f"AM/PM {ax_},{ay_}")
    outline_box(gw.LAYOUT["steps"], HUD_COLORS["steps"],
                f"STEPS 86,333 280×40 {gw.STEPS_SIZE}px `5,000/10,000 (50%)`"
                f" (24px≥ adv>280→{gw.STEPS_LONG_SIZE}px)")
    # v1.9 심박수 행 — 날짜 아래 중앙(2·3자리 공용 필) 과 날짜 OFF 자리(아래 상자)
    hx, hy, hw, hh = gw.EXTRA_BOXES["hr_badge"]
    outline_box(gw.EXTRA_BOXES["hr_badge"], "#CBD5E1", f"HR 필 {hx},{hy} {hw}×{hh} r{gw.HEART_BADGE_RADIUS}",
                label_pos=(hx + 2, 201))
    outline_box((hx, hy + gw.HEART_ROW_DY_NO_DATE, hw, hh), "#94A3B8",
                "HR 날짜 OFF y−34", label_pos=(hx + 2, hy + gw.HEART_ROW_DY_NO_DATE - 10))
    outline_box(gw.LAYOUT["heart_icon"], HUD_COLORS["heart_icon"], "♥ 195,174")
    outline_box(gw.LAYOUT["heart_rate"], HUD_COLORS["heart_rate"], "HR 221,171 44×30",
                label_pos=(248, 156))
    outline_box(gw.LAYOUT["shoe_icon"], HUD_COLORS["shoe_icon"], "118,379 32×32", label_pos=(100, 412))
    outline_box(gw.LAYOUT["progress_bg"], HUD_COLORS["progress_bg"], "BAR 159,385 132×20",
                label_pos=(214, 374))
    outline_box(gw.LAYOUT["progress_fill"], HUD_COLORS["progress_fill"],
                "fill 161,387 max 128×16", label_pos=(162, 389))
    outline_box(gw.LAYOUT["finish_flag"], HUD_COLORS["finish_flag"], "298,379 32×32", label_pos=(292, 412))
    # v1.10 AOD 전용 진행률 (인터랙티브 숨김) — 6시 Now Bar(y > 402)는 인터랙티브에서 빈다
    outline_box(gw.AOD_PCT_BOX, "#8A93A6", "AOD-only 50% (interactive α=0)", label_pos=(188, 438))

    # v1.6 상단 <Arc> 배터리 게이지 — 중심(225,225) ±33°, 트랙 R203.5 9px / 테두리 R204 14px
    cx_ = cy_ = gw.CENTER
    for radius, color, width in ((gw.BATTERY_TRACK_R, "#58CBD5E1", 2),
                                 (gw.BATTERY_BORDER_R, "#960B1020", 1)):
        draw.arc([cx_ - radius, cy_ - radius, cx_ + radius, cy_ + radius],
                 -gw.BATTERY_ARC_HALF - 90, gw.BATTERY_ARC_HALF - 90,
                 fill=rgba(color, 220), width=width)
    draw.text((150, 16), "BATTERY ARC ±33° R203.5 9px (border R204 14px)", font=font_small,
              fill=(255, 255, 255, 240))
    bx_, by_, bw_, bh_ = gw.EXTRA_BOXES["battery_pct_pill"]
    outline_box(gw.EXTRA_BOXES["battery_pct_pill"], "#FFFFFF",
                f"BAT % {gw.BATTERY_PCT_SIZE}px {bx_},{by_} {bw_}×{bh_} r{gw.BATTERY_PCT_PILL_RADIUS} (0~100% 24px)")
    tx2, ty2, tw2, th2 = gw.BATTERY_PCT_BOX
    outline_box(gw.BATTERY_PCT_BOX, "#94A3B8", f"bat text {tx2},{ty2} {tw2}×{th2}")

    # v1.10 추가(B안) 날씨·온도계 분리 — 12시 36×36 아이콘 (207, 41) + 우상단 필 안 4색 도트 온도계 14×20 + 온도 24px
    wx_, wy_, ww_, wh_ = gw.WEATHER_PILL_BOX
    outline_box(gw.WEATHER_PILL_BOX, "#FDE047",
                f"WEATHER {wx_},{wy_} {ww_}×{wh_} r{gw.WEATHER_PILL_RADIUS} · thermo {gw.WEATHER_THERMO_BOX[2]}×{gw.WEATHER_THERMO_BOX[3]} {gw.WEATHER_THERMO_BOX[0]},{gw.WEATHER_THERMO_BOX[1]} · temp {gw.WEATHER_TEMP_SIZE}px {gw.WEATHER_TEMP_BOX[0]},{gw.WEATHER_TEMP_BOX[1]}",
                label_pos=(wx_ - 6, wy_ + wh_ + 2))
    ix_, iy_, iw_, ih_ = gw.EXTRA_BOXES["weather_icon"]
    outline_box(gw.EXTRA_BOXES["weather_icon"], "#FFD24A", f"weather {iw_}×{ih_} {ix_},{iy_}", label_pos=(ix_ + iw_ + 3, iy_ + 2))
    outline_box(gw.EXTRA_BOXES["weather_thermo"], "#38BDF8", "")
    outline_box(gw.EXTRA_BOXES["weather_temp"], "#FFFFFF", "")

    # v1.10 9시 방향 고정 알림 편지봉투 + 우상단 빨간 배지 — Transform 없음, 주황 점(x 0..18) 회피
    outline_box(gw.ENVELOPE_BOX, "#FFFFFF", f"ENVELOPE {gw.ENVELOPE_BOX[0]},{gw.ENVELOPE_BOX[1]} {gw.ENVELOPE_BOX[2]}×{gw.ENVELOPE_BOX[3]}",
                label_pos=(gw.ENVELOPE_BOX[0] + gw.ENVELOPE_BOX[2] + 4, gw.ENVELOPE_BOX[1] - 2))
    outline_box((gw.NOTIFY_BADGE_RIGHT - 38, gw.NOTIFY_BADGE_Y, 38, gw.NOTIFY_BADGE_H), "#E5484D",
                "BADGE right 66, y 188 28px, w 22/24/30/32/38/32", label_pos=(8, 168))
    draw.text((8, 180), "system dot x 0..18, y 218..234", font=font_small, fill=(253, 186, 116, 255))
    draw.rectangle([0, 218, 18, 234], outline=(245, 130, 32, 150))

    # 안전 여유 원(r=215)과 베젤(r=225)
    cx = cy = gw.CENTER
    safe_r = gw.BEZEL_RADIUS - gw.MIN_SAFE_MARGIN
    draw.ellipse([cx - safe_r, cy - safe_r, cx + safe_r, cy + safe_r],
                 outline=(255, 220, 100, 190), width=1)
    draw.text((8, 226), "bezel r=225", font=font_small, fill=(255, 220, 100, 255))
    draw.text((8, 236), "safe r=215 (10px margin)", font=font_small, fill=(255, 220, 100, 255))
    draw.text((8, 246), "SPEC v1.11 · 450×450 · Galmuri11-Bold", font=font_small, fill=(255, 220, 100, 255))

    # 원 밖은 검게 (실제 원형 디스플레이처럼) — 베젤 테두리는 마스킹 뒤에 다시 그린다
    mask = Image.new("L", (gw.CANVAS, gw.CANVAS), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, gw.CANVAS - 1, gw.CANVAS - 1], fill=255)
    black = Image.new("RGBA", (gw.CANVAS, gw.CANVAS), (0, 0, 0, 255))
    result = Image.composite(image, black, mask)
    ImageDraw.Draw(result).ellipse([0, 0, gw.CANVAS - 1, gw.CANVAS - 1],
                                   outline=(255, 255, 255, 255), width=2)
    return result


HUD_COLORS = {
    "time": "#FFFF8C", "date": "#C8C8FF", "steps": "#64D2FF",
    "heart_icon": "#FF788C", "heart_rate": "#FF788C",
    "heart_icon_wide": "#FF788C", "heart_rate_wide": "#FF788C",
    "shoe_icon": "#64FFC8", "progress_bg": "#64FFC8",
    "progress_fill": "#A8FFE0", "finish_flag": "#FFFFFF",
    "am_pm": "#FFFF8C",
}


def main() -> int:
    rows, failures = gw.circular_safety_report()
    worst = min(rows, key=lambda row: row[1])
    print(f"원형 안전 검증: {len(rows)}개 박스 — 최소 여유 {worst[1]:.2f}px ({worst[0]})")
    for name, margin, corner in rows:
        if margin < 20:  # 여유가 작은 항목만 눈에 띄게
            print(f"  {name:20s} 여유 {margin:5.2f}px  (모서리 {corner[0]:.0f},{corner[1]:.0f}"
                  f" · r={corner[2]:.1f})")
    if failures:
        for failure in failures:
            print(f"실패: {failure}", file=sys.stderr)
        return 1
    image = build_guide()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUT)
    print(f"생성 완료: {OUT.relative_to(ROOT)} ({image.size[0]}×{image.size[1]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
