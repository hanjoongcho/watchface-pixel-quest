#!/usr/bin/env python3
"""Pixel Quest 450×450 가이드 이미지 생성기 (SPEC v1.7 §3)

    python3 tools/generate_guide.py

design/guides/guide_450x450.png 를 만든다. 레이아웃 좌표는 tools/generate_watchface.py 의
LAYOUT · EXTRA_BOXES · WAYPOINTS 를 그대로 가져오므로, 가이드와 watchface.xml 은
항상 같은 v1.7 좌표를 쓴다.

그리는 내용:
  · 원형 베젤 r=225(흰 원), 안전 여유 10px 선 r=215(노란 원)
  · 하늘 4밴드 경계(70/60/55/55)와 격자 50px
  · HUD·진행바 박스와 배지 필(§3 v1.7), 날짜 아래 중앙 심박수 행(날짜 ON/OFF 두 자리),
    상단 <Arc> 배터리 게이지·% 미니 필, 알림 말풍선 경로
  · 천체, 체크포인트 깃발, 도착지, 캐릭터 경로와 50% 캐릭터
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
    for key in ("flag_25", "flag_50", "flag_75", "flag_50_star", "arrival_light",
                "arrival_flag"):
        fill_box(gw.EXTRA_BOXES[key], "#FF5A5A" if "light" not in key and "star" not in key
                 else "#FFD166", 60)
    fill_box(gw.EXTRA_BOXES["confetti"], "#FF78FF", 46)
    for key in ("hud_badge_row", "hud_badge_pct", "hr_badge", "hr_badge_wide",
                "battery_pct_pill"):
        fill_box(gw.EXTRA_BOXES[key], "#0F172A", 120)
    bubble_boxes = []
    for pct, fx, fy in gw.WAYPOINTS:
        if pct in (0, 50, 100):
            box = (fx + gw.BUBBLE_DX, fy + gw.BUBBLE_DY, gw.BUBBLE_W, gw.BUBBLE_H)
            bubble_boxes.append((pct, box))
            fill_box(box, "#FDE047", 80)
    for key in ("time", "date", "steps", "heart_icon", "heart_rate", "heart_icon_wide",
                "heart_rate_wide", "shoe_icon", "progress_bg", "progress_fill", "finish_flag",
                "progress_text", "am_pm"):
        fill_box(gw.LAYOUT[key], HUD_COLORS[key], 60)
    # v1.7 show_date OFF일 때 심박수 행이 올라가는 자리 (Group Transform y −34)
    for key in ("hr_badge", "hr_badge_wide"):
        bx, by, bw, bh = gw.EXTRA_BOXES[key]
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

    # 천체 — 태양(SUN_ORBIT)·달(MOON_ORBIT) 궤도 웨이포인트 36×36 박스
    for orbit, color, label in ((gw.SUN_ORBIT, "#FFBE6E", "sun orbit"),
                                (gw.MOON_ORBIT, "#FFEB78", "moon orbit")):
        for minute, ox, oy in orbit:
            draw.rectangle([ox, oy, ox + 36, oy + 36], outline=rgba(color, 160), width=1)
        first_minute, fx, fy = orbit[0]
        draw.text((fx - 8, fy + 38), f"{label} {first_minute // 60:02d}:{first_minute % 60:02d}",
                  font=font_small, fill=rgba(color, 255))
    for key, label in (("cloud_a", "cloud 72×28"), ("cloud_b", "cloud 72×28")):
        outline_box(gw.EXTRA_BOXES[key], "#BDEEFF", label)

    # 체크포인트 깃발
    for key, label in (("flag_25", "FLAG 25%"), ("flag_50", "FLAG 50%"),
                       ("flag_75", "FLAG 75%")):
        outline_box(gw.EXTRA_BOXES[key], "#FF5A5A")
        x, y, w, h = gw.EXTRA_BOXES[key]
        draw.text((x - 2, y - 10), label, font=font_small, fill=(255, 170, 170, 255))
    outline_box(gw.EXTRA_BOXES["flag_50_star"], "#FFD166")
    outline_box(gw.EXTRA_BOXES["arrival_light"], "#FFD166", "light", label_pos=(360, 171))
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
    outline_box(gw.EXTRA_BOXES["hud_badge_pct"], "#CBD5E1", "r12", label_pos=(259, 420))
    tx_, ty_, tw_, th_ = gw.LAYOUT["time"]
    dx_, dy_, dw_, dh_ = gw.LAYOUT["date"]
    ax_, ay_, aw_, ah_ = gw.LAYOUT["am_pm"]
    outline_box(gw.LAYOUT["time"], HUD_COLORS["time"],
                f"TIME {tx_},{ty_} {tw_}×{th_} {gw.TIME_SIZE}px")
    outline_box(gw.LAYOUT["date"], HUD_COLORS["date"],
                f"DATE {dx_},{dy_} {dw_}×{dh_} {gw.DATE_SIZE}px")
    outline_box(gw.LAYOUT["am_pm"], HUD_COLORS["am_pm"], f"AM/PM {ax_},{ay_}")
    outline_box(gw.LAYOUT["steps"], HUD_COLORS["steps"], "STEPS 85,334 280×40 CENTER")
    # v1.7 심박수 행 — 날짜 아래 중앙(2자리 / 3자리 두 레이아웃) 과 날짜 OFF 자리(아래 상자)
    for key, label in (("hr_badge", "HR 필 191,170 68×30 r15"),
                       ("hr_badge_wide", "HR 필(3자리) 187,170 78×30")):
        outline_box(gw.EXTRA_BOXES[key], "#CBD5E1", label, label_pos=(gw.EXTRA_BOXES[key][0] + 2, 201))
        bx, by, bw, bh = gw.EXTRA_BOXES[key]
        outline_box((bx, by + gw.HEART_ROW_DY_NO_DATE, bw, bh), "#94A3B8",
                    "HR 날짜 OFF y−34", label_pos=(bx + 2, by + gw.HEART_ROW_DY_NO_DATE - 10))
    outline_box(gw.LAYOUT["heart_icon"], HUD_COLORS["heart_icon"], "♥ 199,174")
    outline_box(gw.LAYOUT["heart_rate"], HUD_COLORS["heart_rate"], "HR 226,167 26×32",
                label_pos=(252, 187))
    outline_box(gw.LAYOUT["heart_icon_wide"], HUD_COLORS["heart_icon"], "♥ 195,174 3자리",
                label_pos=(160, 156))
    outline_box(gw.LAYOUT["heart_rate_wide"], HUD_COLORS["heart_rate"], "HR 220,167 38×32",
                label_pos=(220, 156))
    outline_box(gw.LAYOUT["shoe_icon"], HUD_COLORS["shoe_icon"], "112,380", label_pos=(104, 405))
    outline_box(gw.LAYOUT["progress_bg"], HUD_COLORS["progress_bg"], "BAR 149,382 152×20",
                label_pos=(232, 371))
    outline_box(gw.LAYOUT["progress_fill"], HUD_COLORS["progress_fill"],
                "fill 151,384 max 148×16", label_pos=(153, 385))
    outline_box(gw.LAYOUT["finish_flag"], HUD_COLORS["finish_flag"], "314,380", label_pos=(300, 405))
    outline_box(gw.LAYOUT["progress_text"], HUD_COLORS["progress_text"], "50% 190,409 70×24")

    # v1.6 상단 <Arc> 배터리 게이지 — 중심(225,225) ±33°, 트랙 R203.5 9px / 테두리 R204 14px
    cx_ = cy_ = gw.CENTER
    for radius, color, width in ((gw.BATTERY_TRACK_R, "#58CBD5E1", 2),
                                 (gw.BATTERY_BORDER_R, "#960B1020", 1)):
        draw.arc([cx_ - radius, cy_ - radius, cx_ + radius, cy_ + radius],
                 -gw.BATTERY_ARC_HALF - 90, gw.BATTERY_ARC_HALF - 90,
                 fill=rgba(color, 220), width=width)
    draw.text((150, 16), "BATTERY ARC ±33° R203.5 9px (border R204 14px)", font=font_small,
              fill=(255, 255, 255, 240))
    bx_, by_, bw_, bh_ = gw.BATTERY_PCT_BOX
    outline_box(gw.BATTERY_PCT_BOX, "#FFFFFF", f"BAT % 20px {bx_},{by_} {bw_}×{bh_} r10")

    # v1.6 알림 말풍선 — (FOOT_X-14, FOOT_Y-86, 28×22), 0% · 50% · 100% 자리
    for pct, box in bubble_boxes:
        outline_box(box, "#FDE047", f"BUBBLE {pct}% 28×22", label_pos=(box[0] + 2, box[1] + 2))

    # 안전 여유 원(r=215)과 베젤(r=225)
    cx = cy = gw.CENTER
    safe_r = gw.BEZEL_RADIUS - gw.MIN_SAFE_MARGIN
    draw.ellipse([cx - safe_r, cy - safe_r, cx + safe_r, cy + safe_r],
                 outline=(255, 220, 100, 190), width=1)
    draw.text((8, 226), "bezel r=225", font=font_small, fill=(255, 220, 100, 255))
    draw.text((8, 236), "safe r=215 (10px margin)", font=font_small, fill=(255, 220, 100, 255))
    draw.text((8, 246), "SPEC v1.7 · 450×450", font=font_small, fill=(255, 220, 100, 255))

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
    "progress_text": "#64FFC8", "am_pm": "#FFFF8C",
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
