#!/usr/bin/env python3
"""Pixel Quest 도트 에셋 변환기 (SPEC v1.12 §12)

    python3 tools/pixelate_assets.py              # 도트화 + 편지봉투·온도계·안개 생성 + 보고서
    python3 tools/pixelate_assets.py --check      # 파일을 쓰지 않고 현재 상태만 검사

v0.1.5(v1.9)에서 캐릭터·맵 아이콘을 2px 도트로, v1.9.1(v0.1.5 v2)에서 맵 6종을 **3px 도트(28색)** 로,
v1.10(v0.1.6)에서 알림 편지봉투 44×30(2px 도트 22×15)과 하단 진행바 좌우 아이콘 32×32(등산화·체커 깃발)를,
v1.11(v0.1.7)에서 슬림 도트 온도계 4종을 16×24 (1px 도트)로 바꿨다.
v1.12(v0.1.8)에서 weather_fog.png 36×36(18×18 논리 × 2px 도트)을 구름 + 어긋난 안개선 3줄로 다시 그렸고,
하단 진행바 좌우 32×32 아이콘을 출발 새싹(icon_steps.png) · 도착 꽃(icon_finish_flag.png)으로 바꿨다.
  1. 맵 6종  map_*.png       450×450 → 150×150 평균 다운샘플 → Median-Cut 28색 → ×3 NEAREST 450×450
     (v1.9.1 3px 재생성은 2px(v1.9) 맵에 다시 돌린 것이 아니라, v0.1.4 원본 450×450에서 한 번에 변환한 것이다 —
      이중 열화 금지. 이미 3px·≤28색이면 SKIP하므로 두 번 실행해도 결과가 같다.)
  2. 캐릭터 13종 character_*.png 52×64 → 26×32 평균 다운샘플 → Median-Cut 16색 → ×2 NEAREST 52×64
     (알파는 평균 128 이상이면 255, 아니면 0으로 이진화 — 안티앨리어싱 0)
  3. 맵 아이콘 6종 icon_map_*.png 96×96 → 48×48 평균 다운샘플 → Median-Cut 32색 → ×2 NEAREST 96×96
  4. AOD 실루엣 aod_character.png — 새 character_idle의 2px 불투명 실루엣을 1색(#8A93A6)으로 다시 그린다.
  5. 알림 편지봉투 icon_notification_envelope.png 44×30 — 2px 도트 22×15 격자 편지봉투(6색: #FFFFFF 몸통 ·
     #DCE3EC 접힌 덮개 · #B6C2D1 V 접힘선 · #E5484D 빨간 실링 · #B91C1C 실링 음영 · #12161D 외곽선, AA 0%).
  6. 하단 진행바 좌우 아이콘 32×32 — 16×16 논리 × 2px 도트 직접 작성 스프라이트(α 0/255, AA 0%):
     v1.12(v0.1.8) 확정 시안 — icon_steps.png 출발 새싹(갈색 흙 더미 + 초록 줄기 + 좌우 대칭 입체 잎 2장, 9색)
     · icon_finish_flag.png 도착 꽃(갈색 흙 더미 + 짧은 줄기 + 작은 잎 2장 + 핑크 3톤 꽃잎 8장 + 노란 꽃술, 15색).
     외곽선은 8-이웃 팽창으로 자동 생성한 #12161D(2px)다.
  7. 슬림 도트 온도계 4종 icon_thermometer_{cold,mild,warm,hot}.png 16×24 — 1px 도트(α 0/255, AA 0%),
     슬림 유리관 8px + 둥근 구부 14px + 얇은 중앙 수은 기둥 2px + 우측 유리 안 눈금 + 왼쪽 하이라이트/오른쪽 연회색 음영.
     수은주 색 4구간(≤0 #38BDF8 · 1–19 #4ADE80 · 20–29 #FACC15 · ≥30 #F87171)과 기둥 높이가 구간별로 다르다
     (cold 낮게 → hot 높게).
  8. 안개 아이콘 weather_fog.png 36×36 — 18×18 논리 × 2px 도트 직접 작성 스프라이트(α 0/255, AA 0%, 5색):
     v0.1.7의 밥그릇/접시 모양 안개 덩어리를 확정 A안(구름 #12161D 외곽선 + #FFFFFF/#DCEBFA 음영 +
     아래 어긋난 회색 안개선 3줄 #CBD5E1·#94A3B8, 2px 두께)으로 바꾼다.

이미 목표 도트이고 색 수가 목표 이하인 파일은 그대로 둔다(두 번 실행해도 같은 결과 — 멱등).
픽셀 아트의 길·깃발·다리·집 좌표는 다운샘플이 블록 경계에서만 이뤄지므로 그대로 유지된다.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRAWABLE_DIR = ROOT / "app" / "src" / "main" / "res" / "drawable-nodpi"

MAP_KEYS = ("forest", "beach", "snow", "desert", "space", "blossom")
CHARACTER_NAMES = ("character_idle",) + tuple(
    f"character_{state}_{i}" for state in ("walk", "run", "celebrate") for i in range(4)
)
AOD_SILHOUETTE_COLOR = (138, 147, 166, 255)  # #8A93A6

MAP_BLOCK = 3
MAP_COLORS = 28
CHARACTER_BLOCK = 2
CHARACTER_COLORS = 16
ICON_BLOCK = 2
ICON_COLORS = 32

# v1.10 알림 편지봉투 — 확정 1안(9시 방향 고정 44×30 · 2px 도트 22×15 · 6색 · AA 0)
ENVELOPE_CELL = 2
ENVELOPE_COLS, ENVELOPE_ROWS = 22, 15
ENVELOPE_W, ENVELOPE_H = 44, 30
ENVELOPE_PALETTE = {
    "O": (18, 22, 29, 255),      # #12161D 외곽선
    "W": (255, 255, 255, 255),   # #FFFFFF 몸통
    "F": (220, 227, 236, 255),   # #DCE3EC 접힌 덮개
    "f": (182, 194, 209, 255),   # #B6C2D1 V 접힘선
    "R": (229, 72, 77, 255),     # #E5484D 빨간 실링
    "r": (185, 28, 28, 255),     # #B91C1C 실링 음영
}


def _median_cut_palette(pixels_rgb, n_colors: int):
    from PIL import Image

    strip = Image.fromarray(pixels_rgb.reshape(1, -1, 3).astype("uint8"), "RGB")
    return strip.quantize(colors=n_colors, method=Image.Quantize.MEDIANCUT,
                          dither=Image.Dither.NONE)


def _apply_palette(rgb, pal_img):
    from PIL import Image

    return rgb.quantize(palette=pal_img, dither=Image.Dither.NONE).convert("RGB")


def is_block_aligned(image, block: int = 2) -> bool:
    """모든 block×block 블록이 같은 RGBA 값인지 검사한다."""
    import numpy as np

    a = np.array(image.convert("RGBA"))
    h, w = a.shape[:2]
    if h % block or w % block:
        return False
    cells = a.reshape(h // block, block, w // block, block, 4)
    return bool((cells == cells[:, :1, :, :1]).all())


def opaque_color_count(image) -> int:
    import numpy as np

    a = np.array(image.convert("RGBA"))
    opaque = a[a[..., 3] > 0][:, :3]
    return len(np.unique(opaque, axis=0)) if len(opaque) else 0


def pixelate(image, block: int, n_colors: int, *, binarize_alpha: bool):
    """평균 다운샘플 → Median-Cut 양자화 → NEAREST ×block 업스케일.

    반환: (이미지, 메타딕셔너리). 알파는 binarize_alpha면 평균 128 기준 0/255,
    아니면 블록의 절반 이상이 불투명할 때 255(하늘 투명 영역 유지).
    """
    import numpy as np
    from PIL import Image

    src = image.convert("RGBA")
    w, h = src.size
    if w % block or h % block:
        raise ValueError(f"{w}×{h}는 {block}px 블록으로 나누어떨어지지 않습니다")
    a = np.array(src).astype("float64")
    bh, bw = h // block, w // block
    cells = a.reshape(bh, block, bw, block, 4).transpose(0, 2, 1, 3, 4).reshape(
        bh, bw, block * block, 4)
    alpha = cells[..., 3]
    wsum = alpha.sum(axis=2)
    if binarize_alpha:
        cell_opaque = np.round(wsum / (block * block)) >= 128
    else:
        cell_opaque = (alpha > 0).sum(axis=2) >= (block * block) / 2
    rgb = (cells[..., :3] * alpha[..., None]).sum(axis=2)
    mean_rgb = np.zeros((bh, bw, 3))
    nz = wsum > 0
    mean_rgb[nz] = rgb[nz] / wsum[nz][:, None]
    mean_rgb = np.clip(np.round(mean_rgb), 0, 255).astype("uint8")
    opaque_pixels = mean_rgb[cell_opaque]
    if len(opaque_pixels) == 0:
        raise ValueError("불투명 픽셀이 없는 이미지")
    pal = _median_cut_palette(opaque_pixels, n_colors)
    dummy = mean_rgb.copy()
    dummy[~cell_opaque] = 0
    qn = np.array(_apply_palette(Image.fromarray(dummy, "RGB"), pal))
    qn[~cell_opaque] = 0
    small = Image.fromarray(
        np.dstack([qn, np.where(cell_opaque, 255, 0).astype("uint8")]), "RGBA")
    out = small.resize((w, h), Image.Resampling.NEAREST)
    meta = {
        "input_colors": opaque_color_count(src),
        "palette_size": n_colors,
        "actual_colors": int(len(np.unique(qn[cell_opaque].reshape(-1, 3), axis=0))),
        "cells": [bw, bh],
        "opaque_cells": int(cell_opaque.sum()),
        "binarize_alpha": binarize_alpha,
    }
    return out, meta


def build_aod_character(idle_image):
    """character_idle의 불투명 픽셀을 1색 #8A93A6 실루엣으로 복사한다."""
    import numpy as np
    from PIL import Image

    a = np.array(idle_image.convert("RGBA"))
    out = np.zeros_like(a)
    opaque = a[..., 3] > 0
    out[opaque] = AOD_SILHOUETTE_COLOR
    return Image.fromarray(out, "RGBA")


def _envelope_grid() -> list[str]:
    """22×15 셀(44×30px) 편지봉투 — 외곽 1셀(2px), V 접힘(b/g), 4×3셀(8×6px) 빨간 실링."""
    W, H = ENVELOPE_COLS, ENVELOPE_ROWS
    g = [["." for _ in range(W)] for _ in range(H)]
    for x in range(1, W - 1):
        g[0][x] = "O"
        g[H - 1][x] = "O"
    for y in range(1, H - 1):
        g[y][0] = "O"
        g[y][W - 1] = "O"
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            g[y][x] = "W"
    tip_y = 8
    for y in range(1, tip_y):
        lb, rb = y, W - 1 - y
        for x in range(lb, rb + 1):
            g[y][x] = "f" if x in (lb, rb) else "F"
    for x, ch in ((9, "f"), (10, "F"), (11, "F"), (12, "f")):
        g[tip_y][x] = ch
    seal = ("RRRR", "RRRr", "rrrr")
    for dy, row in enumerate(seal):
        for dx, ch in enumerate(row):
            g[9 + dy][9 + dx] = ch
    return ["".join(row) for row in g]


def build_notification_envelope():
    """v1.10 확정 1안 — 44×30 편지봉투 (2px 도트 22×15, 6색, AA 0%)."""
    from PIL import Image

    img = Image.new("RGBA", (ENVELOPE_W, ENVELOPE_H), (0, 0, 0, 0))
    px = img.load()
    for cy, row in enumerate(_envelope_grid()):
        for cx, ch in enumerate(row):
            color = ENVELOPE_PALETTE.get(ch)
            if color is None:
                continue
            for dy in range(ENVELOPE_CELL):
                for dx in range(ENVELOPE_CELL):
                    px[cx * ENVELOPE_CELL + dx, cy * ENVELOPE_CELL + dy] = color
    return img


# v1.12(v0.1.8) 하단 진행바 좌우 32×32 아이콘 — 확정 시안: 출발 새싹 · 도착 꽃
#   16×16 논리 × 2px 도트 + 8-이웃 자동 외곽선 #12161D(2px), α 0/255 · AA 0px.
#   격자는 work/iconmock/sf_art.py · sf_build2.py의 확정 시안 그대로다.
HUD_ICON_CELL = 2
HUD_ICON_SIZE = 16
HUD_ICON_PALETTE = {
    "K": (18, 22, 29, 255),      # #12161D 외곽선
    "L": (140, 226, 86, 255),    # #8CE256 연두 하이라이트
    "G": (74, 190, 84, 255),     # #4ABE54 초록
    "D": (32, 132, 66, 255),     # #208442 진초록 (잎맥·음영)
    "S": (58, 176, 80, 255),     # #3AB050 줄기 밝은 초록
    "s": (28, 118, 62, 255),     # #1C763E 줄기 어두운 초록
    "H": (190, 128, 66, 255),    # #BE8042 흙 하이라이트
    "B": (140, 90, 46, 255),     # #8C5A2E 흙 중간
    "b": (94, 56, 26, 255),      # #5E381A 흙 어두움
    "P": (246, 122, 168, 255),   # #F67AA8 꽃잎 베이스
    "p": (255, 170, 202, 255),   # #FFAACA 꽃잎 하이라이트
    "d": (198, 62, 124, 255),    # #C63E7C 꽃잎 음영·경계
    "Y": (255, 214, 64, 255),    # #FFD640 꽃술 노랑
    "y": (255, 244, 150, 255),   # #FFF496 꽃술 하이라이트
    "o": (214, 150, 20, 255),    # #D69614 꽃술 어두움
}
# 아래 세 줄 흙 더미 — 새싹·꽃 공통 (행 12..14)
_HUD_SOIL_ROWS = {
    12: (4, "HHHBBBBb"),
    13: (3, "HBHBBbBBbb"),
    14: (2, "BBbBBbBbbbbb"),
}
# 새싹 잎 (왼쪽 절반 — 오른쪽은 x → 15−x 거울)
_SPROUT_LEAF = {
    (1, 1): "L", (1, 2): "L", (1, 3): "L", (1, 4): "L",
    (2, 1): "L", (2, 2): "L", (2, 3): "L", (2, 4): "G", (2, 5): "G",
    (3, 1): "G", (3, 2): "L", (3, 3): "L", (3, 4): "D", (3, 5): "L", (3, 6): "G",
    (4, 2): "G", (4, 3): "L", (4, 4): "D", (4, 5): "D", (4, 6): "D",
    (5, 3): "D", (5, 4): "G", (5, 5): "G", (5, 6): "D",
    (6, 5): "D", (6, 6): "D",
}
# 꽃 머리 (행 1..9, 외곽선 없이 — 8-이웃 팽창으로 K 외곽선을 자동으로 두른다)
_FLOWER_HEAD = [
    "......ppPP......",
    "...pPdPPPPdPp...",
    "..pPPdPPPPdPPp..",
    ".ppPddyyYYddPpp.",
    ".ppPPdyyYYdPPPp.",
    ".PPPddYYooddPPP.",
    "..PPPdPPPPdPPP..",
    "..dPPdPPPPdPPd..",
    "......PPdd......",
]
# 꽃 아래 작은 잎 (왼쪽 절반 — 오른쪽은 x → 15−x 거울)
_FLOWER_LEAF = {
    (10, 2): "L", (10, 3): "L", (10, 4): "G",
    (11, 3): "D", (11, 4): "G", (11, 5): "G",
}


def _blank_hud_grid() -> list[list[str]]:
    return [["." for _ in range(HUD_ICON_SIZE)] for _ in range(HUD_ICON_SIZE)]


def _dilate8(mask: list[list[bool]]) -> list[list[bool]]:
    """8-이웃 팽창 — 외곽선 1 논리 셀(2px) 계산용."""
    n = HUD_ICON_SIZE
    out = [[False] * n for _ in range(n)]
    for y in range(n):
        for x in range(n):
            if not mask[y][x]:
                continue
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < n and 0 <= nx < n:
                        out[ny][nx] = True
    return out


def _paint_part(canvas: list[list[str]], part: list[list[str]]) -> None:
    """part의 불투명 셀 바깥 1셀을 K 외곽선으로 두른 뒤 part를 그대로 덮는다."""
    mask = [[part[y][x] != "." for x in range(HUD_ICON_SIZE)] for y in range(HUD_ICON_SIZE)]
    outline = _dilate8(mask)
    for y in range(HUD_ICON_SIZE):
        for x in range(HUD_ICON_SIZE):
            if outline[y][x] and not mask[y][x]:
                canvas[y][x] = "K"
    for y in range(HUD_ICON_SIZE):
        for x in range(HUD_ICON_SIZE):
            if mask[y][x]:
                canvas[y][x] = part[y][x]


def _soil_part() -> list[list[str]]:
    part = _blank_hud_grid()
    for r, (c0, text) in _HUD_SOIL_ROWS.items():
        for i, ch in enumerate(text):
            part[r][c0 + i] = ch
    return part


def _sprout_grid() -> list[list[str]]:
    """출발 새싹 — 흙 더미 + 초록 줄기(행 5..12) + 좌우 대칭 입체 잎 2장."""
    canvas = _blank_hud_grid()
    _paint_part(canvas, _soil_part())
    stem = _blank_hud_grid()
    for r in range(5, 13):
        stem[r][7] = "S"
        stem[r][8] = "s"
    _paint_part(canvas, stem)
    left = _blank_hud_grid()
    for (r, x), ch in _SPROUT_LEAF.items():
        left[r][x] = ch
    _paint_part(canvas, left)
    right = _blank_hud_grid()
    for (r, x), ch in _SPROUT_LEAF.items():
        right[r][HUD_ICON_SIZE - 1 - x] = ch
    _paint_part(canvas, right)
    return canvas


def _flower_grid() -> list[list[str]]:
    """도착 꽃 — 흙 더미 + 작은 잎 2장 + 짧은 줄기(행 9..12) + 8장 꽃잎 핑크 3톤 + 노란 꽃술."""
    canvas = _blank_hud_grid()
    _paint_part(canvas, _soil_part())
    leaf_l = _blank_hud_grid()
    for (r, x), ch in _FLOWER_LEAF.items():
        leaf_l[r][x] = ch
    _paint_part(canvas, leaf_l)
    leaf_r = _blank_hud_grid()
    for (r, x), ch in _FLOWER_LEAF.items():
        leaf_r[r][HUD_ICON_SIZE - 1 - x] = ch
    _paint_part(canvas, leaf_r)
    stem = _blank_hud_grid()
    for r in range(9, 13):
        stem[r][7] = "S"
        stem[r][8] = "s"
    _paint_part(canvas, stem)
    head = _blank_hud_grid()
    for i, row in enumerate(_FLOWER_HEAD, start=1):
        head[i] = list(row)
    mask = [[head[y][x] != "." for x in range(HUD_ICON_SIZE)] for y in range(HUD_ICON_SIZE)]
    outline = _dilate8(mask)
    for y in range(HUD_ICON_SIZE):
        for x in range(HUD_ICON_SIZE):
            if outline[y][x] and not mask[y][x]:
                head[y][x] = "K"
    for y in range(HUD_ICON_SIZE):
        for x in range(HUD_ICON_SIZE):
            if head[y][x] != ".":
                canvas[y][x] = head[y][x]
    return canvas


HUD_ICON_GRIDS = {"icon_steps": _sprout_grid, "icon_finish_flag": _flower_grid}


def build_hud_icon(name: str):
    """32×32 HUD 아이콘 (16×16 논리 × 2px 도트, α 0/255 · AA 0)."""
    from PIL import Image

    rows = HUD_ICON_GRIDS[name]()
    assert len(rows) == HUD_ICON_SIZE and all(len(row) == HUD_ICON_SIZE for row in rows), name
    img = Image.new("RGBA", (HUD_ICON_SIZE * HUD_ICON_CELL, HUD_ICON_SIZE * HUD_ICON_CELL), (0, 0, 0, 0))
    px = img.load()
    for cy, row in enumerate(rows):
        for cx, ch in enumerate(row):
            color = HUD_ICON_PALETTE.get(ch)
            if color is None:
                continue
            for dy in range(HUD_ICON_CELL):
                for dx in range(HUD_ICON_CELL):
                    px[cx * HUD_ICON_CELL + dx, cy * HUD_ICON_CELL + dy] = color
    return img


# v1.11 슬림 도트 온도계 4종 — 16×24 (1px 도트 · α 0/255 · AA 0px)
#   참고 이미지(슬림하고 긴 유리관 + 아래 둥근 구부 + 얇은 중앙 수은 기둥 + 우측 유리 안 눈금 +
#   밝은 회색/연회색 반사 음영)를 1px 격자로 그린다. 관은 8px(외곽선 포함) · 구부는 14×10 · 수은 기둥 2px.
THERMO_W, THERMO_H = 16, 24
THERMO_PALETTE = {
    "D": (18, 22, 29, 255),      # #12161D 외곽선
    "G": (241, 245, 249, 255),   # #F1F5F9 밝은 유리
    "S": (203, 213, 225, 255),   # #CBD5E1 연회색 음영
    "W": (255, 255, 255, 255),   # #FFFFFF 하이라이트
}
THERMO_MERCURY = {
    "icon_thermometer_cold": ((56, 189, 248, 255), "cold"),   # #38BDF8 ≤ 0°
    "icon_thermometer_mild": ((74, 222, 128, 255), "mild"),   # #4ADE80 1–19°
    "icon_thermometer_warm": ((250, 204, 21, 255), "warm"),   # #FACC15 20–29°
    "icon_thermometer_hot": ((248, 113, 113, 255), "hot"),    # #F87171 ≥ 30°
}
# 수은 기둥 꼭대기 행 (관 부분 행 1..13) — 구간별로 높이가 다르다: cold 낮게 → hot 높게
THERMO_COLUMN_TOP = {"cold": 8, "mild": 6, "warm": 3, "hot": 1}
THERMO_TICK_ROWS = (2, 5, 8, 11)          # 우측 유리 안 눈금 (cols 9..10)
_THERMO_BULB_TOP = 14                     # 구부 행 14..23 (10행) — 관은 행 0..13
_THERMO_BULB_SHAPE = [(3, 12), (2, 13), (1, 14), (1, 14), (1, 14), (1, 14), (1, 14), (2, 13), (3, 12), (4, 11)]
_THERMO_BALL_SHAPE = {1: (6, 9), 2: (5, 10), 3: (4, 11), 4: (4, 11), 5: (4, 11), 6: (4, 11), 7: (5, 10), 8: (6, 9)}


def thermometer_grid(tier: str) -> list[list[str]]:
    """슬림 도트 온도계 16×24 격자 — . 투명 · D 외곽 · W 하이라이트 · G 유리 · S 음영 · M 수은."""
    width, height = THERMO_W, THERMO_H
    bulb_top = _THERMO_BULB_TOP
    tube_last = bulb_top - 1
    g = [["." for _ in range(width)] for _ in range(height)]
    # 외곽선: 관 위쪽 둥근 캡 (행 0 cols 6..9, 행 1 외곽 5·10) + 관 몸통 외곽 4·11
    for x in range(6, 10):
        g[0][x] = "D"
    g[1][5] = "D"
    g[1][10] = "D"
    for y in range(2, tube_last + 1):
        g[y][4] = "D"
        g[y][11] = "D"
    # 외곽선: 구부 (행별 좌우 끝 1px, 마지막 행은 바닥 전체)
    bulb_spans = {bulb_top + i: span for i, span in enumerate(_THERMO_BULB_SHAPE)}
    for y, (x0, x1) in bulb_spans.items():
        if y == height - 1:
            for x in range(x0, x1 + 1):
                g[y][x] = "D"
        else:
            g[y][x0] = "D"
            g[y][x1] = "D"
    # 관 유리: 5=W 하이라이트 · 6..9=G · 10=S 음영
    for y in range(1, tube_last + 1):
        for x in range(5, 11):
            g[y][x] = "W" if x == 5 else ("S" if x == 10 else "G")
    # 구부 유리: 왼쪽 2열 W · 오른쪽 2열 S · 가운데 G
    for y, (x0, x1) in bulb_spans.items():
        if y == height - 1:
            continue
        for x in range(x0 + 1, x1):
            if x <= x0 + 2:
                g[y][x] = "W"
            elif x >= x1 - 2:
                g[y][x] = "S"
            else:
                g[y][x] = "G"
    # 수은: 기둥 (cols 7..8) + 방울 (8px 원)
    for y in range(THERMO_COLUMN_TOP[tier], bulb_top + 1):
        for x in (7, 8):
            if g[y][x] in ("G", "W", "S"):
                g[y][x] = "M"
    for dy, (bx0, bx1) in _THERMO_BALL_SHAPE.items():
        y = bulb_top + dy
        for x in range(bx0, bx1 + 1):
            if g[y][x] in ("G", "W", "S"):
                g[y][x] = "M"
    # 우측 유리 안 눈금 (cols 9..10)
    for y in THERMO_TICK_ROWS:
        if g[y][9] in ("G", "S", "M"):
            g[y][9] = "D"
            if g[y][10] == "S":
                g[y][10] = "D"
    return g


def build_thermometer(name: str):
    """16×24 슬림 도트 온도계 (1px 도트 · α 0/255 · AA 0px)."""
    from PIL import Image

    mercury, tier = THERMO_MERCURY[name]
    palette = dict(THERMO_PALETTE, M=mercury)
    img = Image.new("RGBA", (THERMO_W, THERMO_H), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(thermometer_grid(tier)):
        for x, ch in enumerate(row):
            color = palette.get(ch)
            if color is not None:
                px[x, y] = color
    return img


# v1.12(v0.1.8) weather_fog.png 36×36 — 18×18 논리 × 2px 도트 (α 0/255 · AA 0px)
#   확정 A안: 12시 구름 + 아래 어긋난 얇은 안개선 3줄(2px), 밥그릇/접시 제거.
#   팔레트는 v1.10 날씨 팔레트뿐 — #12161D 외곽선 · #FFFFFF 구름 · #DCEBFA 아래 음영 · #CBD5E1/#94A3B8 안개선.
WEATHER_FOG_CELL = 2
WEATHER_FOG_GRID = [
    "..................",
    "......KKKKKKKK....",
    "....KKKWWWWWWKKK..",
    "..KKKWWWWWWWWWWKK.",
    ".KKWWWWWWWWWWWWWKK",
    "KKWWWWWWWWWWWWWWWK",
    "KWWWWWWWWWWWWWWWWK",
    "KWWWWWWWWWWWWWWSSK",
    "KKSSSSSSSSSSSSSSKK",
    ".KKKKKKKKKKKKKKKK.",
    "..................",
    "..LLLLLLLLLLLL....",
    "..................",
    ".....DDDDDDDDDDDD.",
    "..................",
    ".LLLLLLLLL........",
    "..................",
    "..................",
]
WEATHER_FOG_PALETTE = {
    "K": (18, 22, 29, 255),      # #12161D 외곽선
    "W": (255, 255, 255, 255),   # #FFFFFF 구름
    "S": (220, 235, 250, 255),   # #DCEBFA 구름 아래 음영
    "L": (203, 213, 225, 255),   # #CBD5E1 안개선
    "D": (148, 163, 184, 255),   # #94A3B8 안개선(가운데, 살짝 어둡게)
}


def build_weather_fog():
    """36×36 weather_fog — 18×18 논리 × 2px 도트 · 5색 · α 0/255 · AA 0px."""
    from PIL import Image

    assert len(WEATHER_FOG_GRID) == 18 and all(len(row) == 18 for row in WEATHER_FOG_GRID)
    img = Image.new("RGBA", (18 * WEATHER_FOG_CELL, 18 * WEATHER_FOG_CELL), (0, 0, 0, 0))
    px = img.load()
    for cy, row in enumerate(WEATHER_FOG_GRID):
        for cx, ch in enumerate(row):
            color = WEATHER_FOG_PALETTE.get(ch)
            if color is None:
                continue
            for dy in range(WEATHER_FOG_CELL):
                for dx in range(WEATHER_FOG_CELL):
                    px[cx * WEATHER_FOG_CELL + dx, cy * WEATHER_FOG_CELL + dy] = color
    return img


def process(directory: Path, *, check: bool) -> list[str]:
    from PIL import Image

    problems: list[str] = []
    rows: list[str] = []

    def handle(name: str, block: int, n_colors: int, binarize_alpha: bool) -> Image.Image | None:
        path = directory / f"{name}.png"
        if not path.exists():
            problems.append(f"{name}.png 없음")
            return None
        image = Image.open(path).convert("RGBA")
        import numpy as np
        alpha_levels = set(np.unique(np.array(image.getchannel("A"))).tolist())
        already = (is_block_aligned(image, block)
                   and opaque_color_count(image) <= n_colors
                   and alpha_levels <= {0, 255})
        if already:
            rows.append(f"  SKIP  {name}.png — 이미 {block}px 도트 ({opaque_color_count(image)}색)")
            return image
        out, meta = pixelate(image, block, n_colors, binarize_alpha=binarize_alpha)
        if not check:
            out.save(path)
        rows.append(f"  DOT   {name}.png — {meta['input_colors']}색 → {meta['actual_colors']}색 "
                    f"({meta['cells'][0]}×{meta['cells'][1]} 셀, 불투명 {meta['opaque_cells']}셀, "
                    f"알파 이진화={'예' if binarize_alpha else '아니오'})")
        return out

    for key in MAP_KEYS:
        handle(f"map_{key}", MAP_BLOCK, MAP_COLORS, False)
    idle = None
    for name in CHARACTER_NAMES:
        result = handle(name, CHARACTER_BLOCK, CHARACTER_COLORS, True)
        if name == "character_idle":
            idle = result
    for key in MAP_KEYS:
        handle(f"icon_map_{key}", ICON_BLOCK, ICON_COLORS, False)

    aod_path = directory / "aod_character.png"
    if idle is not None and aod_path.exists():
        aod = Image.open(aod_path).convert("RGBA")
        if is_block_aligned(idle, CHARACTER_BLOCK):
            expected = build_aod_character(idle)
            import numpy as np
            if np.array_equal(np.array(aod), np.array(expected)):
                rows.append("  SKIP  aod_character.png — 이미 character_idle 2px 실루엣")
            else:
                if not check:
                    expected.save(aod_path)
                rows.append("  DOT   aod_character.png — character_idle 2px 실루엣을 1색 #8A93A6으로 재생성")

    # v1.10 알림 편지봉투 — 2px 도트 22×15 확정 스프라이트(멱등)
    envelope_path = directory / "icon_notification_envelope.png"
    expected_envelope = build_notification_envelope()
    import numpy as np
    if envelope_path.exists():
        current_envelope = Image.open(envelope_path).convert("RGBA")
        if np.array_equal(np.array(current_envelope), np.array(expected_envelope)):
            rows.append("  SKIP  icon_notification_envelope.png — 이미 v1.10 편지봉투 44×30 (2px 도트, 6색, AA 0)")
        else:
            if not check:
                expected_envelope.save(envelope_path)
            rows.append("  DOT   icon_notification_envelope.png — v1.10 편지봉투 44×30로 재생성")
    else:
        if not check:
            expected_envelope.save(envelope_path)
        rows.append("  DOT   icon_notification_envelope.png — v1.10 편지봉투 44×30 새로 생성")

    # v1.12 하단 진행바 좌우 아이콘 32×32 — 출발 새싹 · 도착 꽃(멱등)
    for name in HUD_ICON_GRIDS:
        icon_path = directory / f"{name}.png"
        expected_icon = build_hud_icon(name)
        if icon_path.exists():
            current_icon = Image.open(icon_path).convert("RGBA")
            if np.array_equal(np.array(current_icon), np.array(expected_icon)):
                rows.append(f"  SKIP  {name}.png — 이미 v1.12 32×32 (16×16 논리 × 2px, AA 0)")
            else:
                if not check:
                    expected_icon.save(icon_path)
                rows.append(f"  DOT   {name}.png — v1.12 32×32로 재생성")
        else:
            if not check:
                expected_icon.save(icon_path)
            rows.append(f"  DOT   {name}.png — v1.12 32×32 새로 생성")
    # v1.11 슬림 도트 온도계 4종 16×24 (1px 도트 · AA 0) — 멱등
    for name in THERMO_MERCURY:
        thermo_path = directory / f"{name}.png"
        expected_thermo = build_thermometer(name)
        if thermo_path.exists():
            current_thermo = Image.open(thermo_path).convert("RGBA")
            if current_thermo.size == expected_thermo.size and \
                    np.array_equal(np.array(current_thermo), np.array(expected_thermo)):
                rows.append(f"  SKIP  {name}.png — 이미 v1.11 슬림 온도계 16×24 (1px 도트, AA 0)")
            else:
                if not check:
                    expected_thermo.save(thermo_path)
                rows.append(f"  DOT   {name}.png — v1.11 슬림 온도계 16×24로 재생성")
        else:
            if not check:
                expected_thermo.save(thermo_path)
            rows.append(f"  DOT   {name}.png — v1.11 슬림 온도계 16×24 새로 생성")
    # v1.12 안개 아이콘 36×36 (18×18 논리 × 2px 도트 · 5색 · AA 0) — 멱등
    fog_path = directory / "weather_fog.png"
    expected_fog = build_weather_fog()
    if fog_path.exists():
        current_fog = Image.open(fog_path).convert("RGBA")
        if current_fog.size == expected_fog.size and \
                np.array_equal(np.array(current_fog), np.array(expected_fog)):
            rows.append("  SKIP  weather_fog.png — 이미 v1.12 안개 36×36 (18×18 논리 × 2px, 5색, AA 0)")
        else:
            if not check:
                expected_fog.save(fog_path)
            rows.append("  DOT   weather_fog.png — v1.12 구름 + 안개선 3줄 36×36로 재생성")
    else:
        if not check:
            expected_fog.save(fog_path)
        rows.append("  DOT   weather_fog.png — v1.12 구름 + 안개선 3줄 36×36 새로 생성")
    print("\n".join(rows))
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Pixel Quest 도트 에셋 변환기 (SPEC v1.12 §12)")
    parser.add_argument("--dir", type=Path, default=DRAWABLE_DIR, help="drawable-nodpi 디렉터리")
    parser.add_argument("--check", action="store_true", help="파일을 쓰지 않고 검사만 한다")
    args = parser.parse_args()
    problems = process(args.dir, check=args.check)
    if problems:
        for p in problems:
            print(f"오류: {p}", file=sys.stderr)
        return 1
    print("도트 변환/검사 완료")
    return 0


if __name__ == "__main__":
    sys.exit(main())
