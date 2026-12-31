#!/usr/bin/env python3
"""Pixel Quest 도트 에셋 변환기 (SPEC v1.9.1 §12)

    python3 tools/pixelate_assets.py              # 도트화 + 알림 말풍선 생성 + 보고서
    python3 tools/pixelate_assets.py --check      # 파일을 쓰지 않고 현재 상태만 검사

v0.1.5(v1.9)에서 캐릭터·맵 아이콘을 2px 도트로, v1.9.1(v0.1.5 v2)에서 맵 6종을 **3px 도트(28색)** 로 바꿨다.
  1. 맵 6종  map_*.png       450×450 → 150×150 평균 다운샘플 → Median-Cut 28색 → ×3 NEAREST 450×450
     (v1.9.1 3px 재생성은 2px(v1.9) 맵에 다시 돌린 것이 아니라, v0.1.4 원본 450×450에서 한 번에 변환한 것이다 —
      이중 열화 금지. 이미 3px·≤28색이면 SKIP하므로 두 번 실행해도 결과가 같다.)
  2. 캐릭터 13종 character_*.png 52×64 → 26×32 평균 다운샘플 → Median-Cut 16색 → ×2 NEAREST 52×64
     (알파는 평균 128 이상이면 255, 아니면 0으로 이진화 — 안티앨리어싱 0)
  3. 맵 아이콘 6종 icon_map_*.png 96×96 → 48×48 평균 다운샘플 → Median-Cut 32색 → ×2 NEAREST 96×96
  4. AOD 실루엣 aod_character.png — 새 character_idle의 2px 불투명 실루엣을 1색(#8A93A6)으로 다시 그린다.
  5. 알림 말풍선 bubble_notification.png 50×39 — 1px 도트 격자 클래식 타원형(오벌, 초타원 power 2.4) 흰색
     말풍선. #FFFFFF 내부 + #DCE3EC 하단 2px 음영 + #12161D 2px 외곽선 + 우하단 대각선 꼬리, AA 0%(알파 0/255).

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

# v1.9.1 알림 말풍선 — 확정 3안(클래식 타원형 흰색 말풍선 50×39 · 1px 도트 격자 · AA 0)
BUBBLE_W, BUBBLE_H = 50, 39
BUBBLE_BODY_H = 34
BUBBLE_POWER = 2.4
BUBBLE_BORDER = 2      # cells (px)
BUBBLE_SHADE = 2       # cells (px)
BUBBLE_TAIL_ROWS = ((24, 33), (26, 35), (28, 37), (30, 38), (32, 37))  # body row 34..38
BUBBLE_INK = (18, 22, 29, 255)      # #12161D
BUBBLE_WHITE = (255, 255, 255, 255)  # #FFFFFF
BUBBLE_SHADE_COLOR = (220, 227, 236, 255)  # #DCE3EC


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


def build_bubble_notification():
    """v1.9.1 확정 3안 — 50×39 클래식 타원형(오벌) 흰색 말풍선 (1px 도트 격자, AA 0%)."""
    from PIL import Image

    w, h, body_h = BUBBLE_W, BUBBLE_H, BUBBLE_BODY_H
    # 1) 초타원(power 2.4) 본체 실루엣 50×34
    body = [[False] * w for _ in range(body_h)]
    cx, cy = w / 2.0, body_h / 2.0
    for y in range(body_h):
        for x in range(w):
            nx = abs((x + 0.5) - cx) / cx
            ny = abs((y + 0.5) - cy) / cy
            if nx ** BUBBLE_POWER + ny ** BUBBLE_POWER <= 1.0:
                body[y][x] = True
    # 2) 우하단 대각선 꼬리(본체 아래 5행) 합치기
    sil = [[False] * w for _ in range(h)]
    for y in range(body_h):
        for x in range(w):
            sil[y][x] = body[y][x]
    for i, (x0, x1) in enumerate(BUBBLE_TAIL_ROWS):
        for x in range(x0, x1 + 1):
            if 0 <= x < w and body_h + i < h:
                sil[body_h + i][x] = True

    def erode(mask):
        out = [[False] * w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                if mask[y][x] and 0 < x < w - 1 and 0 < y < h - 1 and \
                   mask[y - 1][x] and mask[y + 1][x] and mask[y][x - 1] and mask[y][x + 1]:
                    out[y][x] = True
        return out

    # 3) 2px 외곽선 = 실루엣 − 2회 침식, 내부 = 2회 침식
    inner = sil
    for _ in range(BUBBLE_BORDER):
        inner = erode(inner)
    grid = [[" "] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if inner[y][x]:
                grid[y][x] = "w"
            elif sil[y][x]:
                grid[y][x] = "o"
    # 4) 하단 2px 음영 #DCE3EC — 아래(본체 행 안)가 내부가 아닌 흰 내부 셀
    for y in range(body_h):
        for x in range(w):
            if grid[y][x] != "w":
                continue
            for d in range(1, BUBBLE_SHADE + 1):
                yy = y + d
                if not (0 <= yy < body_h and inner[yy][x]):
                    grid[y][x] = "s"
                    break
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    colors = {"o": BUBBLE_INK, "w": BUBBLE_WHITE, "s": BUBBLE_SHADE_COLOR}
    for y in range(h):
        for x in range(w):
            if grid[y][x] in colors:
                px[x, y] = colors[grid[y][x]]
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

    # v1.9.1 알림 말풍선 — 1px 격자 확정 스프라이트(멱등)
    bubble_path = directory / "bubble_notification.png"
    expected_bubble = build_bubble_notification()
    import numpy as np
    if bubble_path.exists():
        current_bubble = Image.open(bubble_path).convert("RGBA")
        if np.array_equal(np.array(current_bubble), np.array(expected_bubble)):
            rows.append("  SKIP  bubble_notification.png — 이미 v1.9.1 타원형 말풍선 50×39 (3색, AA 0)")
        else:
            if not check:
                expected_bubble.save(bubble_path)
            rows.append("  DOT   bubble_notification.png — v1.9.1 타원형 흰색 말풍선 50×39로 재생성")
    else:
        if not check:
            expected_bubble.save(bubble_path)
        rows.append("  DOT   bubble_notification.png — v1.9.1 타원형 흰색 말풍선 50×39 새로 생성")
    print("\n".join(rows))
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Pixel Quest 도트 에셋 변환기 (SPEC v1.9.1 §12)")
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
