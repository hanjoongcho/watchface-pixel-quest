#!/usr/bin/env python3
"""Pixel Quest 에셋 체크리스트 · 검증 스크립트 (SPEC v1.10 §12)

    python3 tools/check_assets.py            # 검사 + 리포트 (미제작 에셋은 경고)
    python3 tools/check_assets.py --strict   # 미제작 에셋도 오류로 처리 (배포 전용)
    python3 tools/check_assets.py --dir app/src/main/res

검사 항목:
  1. 필수 에셋 체크리스트(SPEC §12 + WFF preview · 폰트)와 존재 여부
  2. PNG 크기(픽셀) 검증
  3. 투명 영역 규칙
       - sky_transparent : 맵 위쪽 10행의 절반 이상이 완전 투명(하늘 비움)
       - sprite          : 네 모서리 중 둘 이상이 완전 투명 + 불투명 픽셀 존재
       - mostly_transparent : 전체 픽셀의 절반 이상이 투명(별·AOD 점선 길 등)
       - aod_low_ink     : 불투명 픽셀 비율 15% 이하(AOD 점등 픽셀 목표)
       - opaque          : 투명도 검사 없음(크기만)
  4. 파일명 규칙: drawable-nodpi의 PNG는 소문자·숫자·밑줄만(`^[a-z][a-z0-9_]*\\.png$`),
     체크리스트에 없는 파일은 경고로 알린다.
  5. watchface.xml이 실제로 참조하는 drawable / 폰트 이름과 체크리스트를 대조한다.
  6. 도트 검증: v1.9.1 맵 6종은 **3px 도트**(3×3 블록 정렬·알파 0/255·≤28색), 캐릭터 13종(≤16색)·
     맵 아이콘 6종(≤32색)·AOD 실루엣(1색)은 **2px 도트**(2×2 블록 정렬·알파 0/255)다(안티앨리어싱 0).
  7. 알림 편지봉투(v1.10): 38×26, 2px 도트 블록 정렬, 알파 0/255(AA 0%), 색은 #FFFFFF·#DCE3EC·#B6C2D1·#E5484D·#B91C1C·#12161D 6색만.

1단계 스캐폴드에서는 아직 그리지 않은 에셋이 많으므로, 없는 파일은 "미제작(pending)"
경고로 묶어 리포트하고 종료 코드는 0이다. 크기·투명 규칙을 어긴 기존 파일은 오류(exit 1).
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRAWABLE_DIR = ROOT / "app" / "src" / "main" / "res" / "drawable-nodpi"
FONT_DIR = ROOT / "app" / "src" / "main" / "res" / "font"
WATCHFACE_XML = ROOT / "app" / "src" / "main" / "res" / "raw" / "watchface.xml"

NAME_RE = re.compile(r"^[a-z][a-z0-9_]*\.png$")


def A(name: str, size: tuple[int, int], rule: str, group: str) -> dict:
    return {"name": name, "size": size, "rule": rule, "group": group}


ASSETS: list[dict] = [
    # 맵 6종 (SPEC §4·§12) — 숲·해변·설산·사막·벚꽃은 하늘 투명, 우주는 배경 포함 가능
    *(A(f"map_{key}.png", (450, 450), "opaque" if key == "space" else "sky_transparent", "맵")
      for key in ("forest", "beach", "snow", "desert", "space", "blossom")),
    # 설정 화면용 맵 아이콘 6종
    *(A(f"icon_map_{key}.png", (96, 96), "sprite", "맵 아이콘")
      for key in ("forest", "beach", "snow", "desert", "space", "blossom")),
    # 캐릭터 (SPEC §6·§12)
    *(A(f"character_walk_{i}.png", (52, 64), "sprite", "캐릭터") for i in range(4)),
    *(A(f"character_run_{i}.png", (52, 64), "sprite", "캐릭터") for i in range(4)),
    *(A(f"character_celebrate_{i}.png", (52, 64), "sprite", "캐릭터") for i in range(4)),
    A("character_idle.png", (52, 64), "sprite", "캐릭터"),
    A("character_shadow.png", (44, 12), "sprite", "캐릭터"),
    # 체크포인트 깃발 · 구름 · 별 · 날씨 아이콘 (SPEC §5·§7·§12)
    A("flag_off.png", (28, 36), "sprite", "깃발"),
    A("flag_on.png", (28, 36), "sprite", "깃발"),
    A("cloud.png", (72, 28), "sprite", "천체"),
    A("stars.png", (450, 240), "mostly_transparent", "천체"),
    # v1.8 WFF [WEATHER.CONDITION] 0~15 + [WEATHER.IS_DAY] 날씨 아이콘 10종 (20×20, 2px 논리 블록)
    *(A(f"weather_{key}.png", (20, 20), "sprite", "날씨")
      for key in ("sunny", "clear_night", "partly_day", "partly_night", "cloudy",
                  "fog", "rain", "snow", "thunderstorm", "windy")),
    # 목표 달성 폭죽 (v1.1: 160×120 → 112×88, 원형 안전)
    *(A(f"confetti_{i}.png", (112, 88), "sprite", "폭죽") for i in range(6)),
    # HUD 아이콘 (v1.1: 숫자 옆 신발 제거 → icon_steps는 진행바 좌측 전용)
    A("icon_steps.png", (24, 24), "sprite", "HUD"),
    A("icon_heart_gray.png", (24, 24), "sprite", "HUD"),
    A("icon_heart_blue.png", (24, 24), "sprite", "HUD"),
    A("icon_heart_green.png", (24, 24), "sprite", "HUD"),
    A("icon_heart_yellow.png", (24, 24), "sprite", "HUD"),
    A("icon_heart_red.png", (24, 24), "sprite", "HUD"),
    A("icon_finish_flag.png", (24, 24), "sprite", "HUD"),
    # AOD (SPEC §13)
    A("aod_character.png", (52, 64), "sprite", "AOD"),
    A("aod_path.png", (450, 450), "aod_low_ink", "AOD"),
    # v1.10 알림 편지봉투 — 9시 방향 고정 38×26 (2px 도트 19×13, 6색, AA 0) — [UNREAD_NOTIFICATION_COUNT] > 0일 때만
    A("icon_notification_envelope.png", (38, 26), "sprite", "알림"),
    # 피커·런처 미리보기 (watch_face_info.xml / AndroidManifest.xml)
    A("preview.png", (450, 450), "opaque", "미리보기"),
]

FONTS = [{"name": "galmuri_11_bold.ttf", "group": "폰트"}]


# v1.9.1 맵 6종 — 3px 도트(3×3 블록 정렬·알파 0/255·≤28색) (SPEC §12)
DOT3_MAX_COLORS: dict[str, int] = {
    f"map_{key}.png": 28 for key in ("forest", "beach", "snow", "desert", "space", "blossom")
}

# v1.9 2px 도트 자산별 허용 불투명 색 수 (SPEC §12). 여기 있는 파일은 2×2 블록 정렬·알파 이진화도 검사한다.
# (v1.9.1에서 맵 6종만 3px로 빠지고 캐릭터 13종·맵 아이콘 6종·AOD 실루엣은 2px 그대로다.)
DOT2_MAX_COLORS: dict[str, int] = {
    **{f"character_{state}_{i}.png": 16 for state in ("walk", "run", "celebrate") for i in range(4)},
    "character_idle.png": 16,
    **{f"icon_map_{key}.png": 32 for key in ("forest", "beach", "snow", "desert", "space", "blossom")},
    "aod_character.png": 1,
}

# v1.10 알림 편지봉투 — 2px 도트 19×13 · AA 0%(알파 0/255) 허용 색 6종
# (#FFFFFF 몸통 · #DCE3EC 접힌 덮개 · #B6C2D1 V 접힘선 · #E5484D 실링 · #B91C1C 실링 음영 · #12161D 외곽선)
ENVELOPE_COLORS = {(255, 255, 255), (220, 227, 236), (182, 194, 209), (229, 72, 77), (185, 28, 28), (18, 22, 29)}


def check_dot(image, block: int, max_colors: int) -> list[str]:
    """block×block 블록 모두 같은 RGBA·알파 0/255·불투명 색 max_colors 이하인지 검사한다."""
    import numpy as np

    a = np.array(image.convert("RGBA"))
    h, w = a.shape[:2]
    problems: list[str] = []
    if h % block or w % block:
        return [f"{w}×{h} 크기가 {block}px 블록으로 나누어떨어지지 않음"]
    cells = a.reshape(h // block, block, w // block, block, 4)
    if not bool((cells == cells[:, :1, :, :1]).all()):
        bad = int((cells != cells[:, :1, :, :1]).any(axis=(1, 3, 4)).sum())
        problems.append(f"{block}px 블록 정렬 위반 {bad}블록 — 안티앨리어싱/비정수 도트")
    alpha_levels = set(np.unique(a[..., 3]).tolist())
    if not alpha_levels <= {0, 255}:
        problems.append(f"알파가 0/255 이진값이 아님: {sorted(alpha_levels)[:6]}")
    opaque = a[a[..., 3] > 0][:, :3]
    colors = len(np.unique(opaque, axis=0)) if len(opaque) else 0
    if colors > max_colors:
        problems.append(f"불투명 색 {colors}색 — {block}px 도트 상한 {max_colors}색 초과")
    return problems


def check_envelope(image) -> list[str]:
    """v1.10 알림 편지봉투 — 2px 도트 블록 정렬 · 알파 0/255(AA 0%) · 색은 6색만."""
    import numpy as np

    problems: list[str] = []
    a = np.array(image.convert("RGBA"))
    h, w = a.shape[:2]
    cells = a.reshape(h // 2, 2, w // 2, 2, 4)
    if not bool((cells == cells[:, :1, :, :1]).all()):
        bad = int((cells != cells[:, :1, :, :1]).any(axis=(1, 3, 4)).sum())
        problems.append(f"2px 블록 정렬 위반 {bad}블록 — 안티앨리어싱/비정수 도트")
    alpha_levels = set(np.unique(a[..., 3]).tolist())
    if not alpha_levels <= {0, 255}:
        problems.append(f"알파가 0/255가 아님(AA 발생): {sorted(alpha_levels)[:6]}")
    opaque = a[a[..., 3] > 0][:, :3]
    colors = {tuple(int(v) for v in c) for c in np.unique(opaque.reshape(-1, 3), axis=0)}
    extra = colors - ENVELOPE_COLORS
    missing = ENVELOPE_COLORS - colors
    if extra:
        problems.append(f"허용하지 않은 색: {sorted(extra)}")
    if missing:
        problems.append(f"빠진 색: {sorted(missing)}")
    return problems


def load_image(path: Path):
    try:
        from PIL import Image  # Pillow: 크기·투명 영역 검사
    except ImportError:  # pragma: no cover
        return None, "Pillow가 없어 이미지 검사를 건너뜁니다 (pip install pillow)"
    image = Image.open(path)
    return image.convert("RGBA"), None


def check_rule(image, rule: str) -> list[str]:
    """이미지 규칙 검사 — 문제 목록을 돌려준다(빈 목록이면 통과)."""
    width, height = image.size
    alpha = list(image.getchannel("A").getdata())
    total = width * height
    problems: list[str] = []

    def corner_alphas():
        px = image.load()
        return [px[0, 0][3], px[width - 1, 0][3], px[0, height - 1][3], px[width - 1, height - 1][3]]

    if rule == "opaque":
        return problems

    if rule == "sky_transparent":
        rows = 10
        band = alpha[: rows * width]
        transparent = sum(1 for a in band if a == 0)
        if transparent < len(band) / 2:
            problems.append(f"위쪽 {rows}행의 투명 픽셀이 절반 미만({transparent}/{len(band)}) — 하늘 영역을 비워야 함")
        return problems

    if rule == "sprite":
        corners = corner_alphas()
        if sum(1 for a in corners if a == 0) < 2:
            problems.append(f"모서리 4곳의 alpha={corners} — 배경이 투명하지 않음")
        if all(a == 0 for a in alpha):
            problems.append("완전 투명 이미지 — 보이는 픽셀이 없음")
        return problems

    if rule == "mostly_transparent":
        transparent = sum(1 for a in alpha if a == 0)
        if transparent < total / 2:
            problems.append(f"투명 픽셀 비율 {transparent / total:.1%} — 절반 이상이어야 함")
        return problems

    if rule == "aod_low_ink":
        opaque = sum(1 for a in alpha if a > 0)
        ratio = opaque / total
        if ratio > 0.15:
            problems.append(f"불투명 픽셀 비율 {ratio:.1%} — AOD 목표 15% 이하 초과")
        if opaque == 0:
            problems.append("완전 투명 이미지 — 점선 길·도착 깃발이 없음")
        return problems

    problems.append(f"알 수 없는 규칙: {rule}")
    return problems


def xml_resource_references() -> tuple[set[str], set[str]]:
    """watchface.xml이 참조하는 drawable 리소스 이름과 폰트 family 이름."""
    drawables: set[str] = set()
    fonts: set[str] = set()
    if not WATCHFACE_XML.exists():
        return drawables, fonts
    root = ET.parse(WATCHFACE_XML).getroot()
    for el in root.iter():
        if el.tag in ("Image", "Thumbnail") and "resource" in el.attrib:
            drawables.add(el.attrib["resource"])
        if el.tag == "Font" and "family" in el.attrib:
            fonts.add(el.attrib["family"])
        if el.tag in ("ListOption", "ListConfiguration", "BooleanConfiguration") and "icon" in el.attrib:
            drawables.add(el.attrib["icon"])
    return drawables, fonts


def main() -> int:
    parser = argparse.ArgumentParser(description="Pixel Quest 에셋 체크리스트 검증")
    parser.add_argument("--dir", type=Path, default=DRAWABLE_DIR,
                        help="drawable-nodpi 디렉터리 (기본: app/src/main/res/drawable-nodpi)")
    parser.add_argument("--font-dir", type=Path, default=FONT_DIR, help="res/font 디렉터리")
    parser.add_argument("--strict", action="store_true",
                        help="미제작(pending) 에셋도 오류로 처리")
    parser.add_argument("--quiet", action="store_true", help="통과 항목은 출력하지 않는다")
    args = parser.parse_args()

    errors: list[str] = []
    pending: list[str] = []
    ok_count = 0
    checked_names = {spec["name"] for spec in ASSETS}

    # 1) 체크리스트 검사
    for spec in ASSETS:
        path = args.dir / spec["name"]
        if not path.exists():
            pending.append(f"[{spec['group']}] {spec['name']} ({spec['size'][0]}×{spec['size'][1]})")
            continue
        if not NAME_RE.match(spec["name"]):
            errors.append(f"{spec['name']}: 파일명 규칙 위반(소문자·숫자·밑줄만)")
        image, note = load_image(path)
        if note:
            errors.append(f"{spec['name']}: {note}")
            continue
        if image.size != spec["size"]:
            errors.append(f"{spec['name']}: 크기 {image.size[0]}×{image.size[1]} — "
                          f"기대값 {spec['size'][0]}×{spec['size'][1]}")
            continue
        rule_problems = check_rule(image, spec["rule"])
        if spec["name"] in DOT3_MAX_COLORS:
            rule_problems = rule_problems + check_dot(image, 3, DOT3_MAX_COLORS[spec["name"]])
        if spec["name"] in DOT2_MAX_COLORS:
            rule_problems = rule_problems + check_dot(image, 2, DOT2_MAX_COLORS[spec["name"]])
        if spec["name"] == "icon_notification_envelope.png":
            rule_problems = rule_problems + check_envelope(image)
        if rule_problems:
            errors.extend(f"{spec['name']}: {problem} (규칙 {spec['rule']})" for problem in rule_problems)
            continue
        ok_count += 1
        if not args.quiet:
            print(f"  OK   [{spec['group']}] {spec['name']} {spec['size'][0]}×{spec['size'][1]} ({spec['rule']})")

    # 2) 폰트
    for font in FONTS:
        path = args.font_dir / font["name"]
        if path.exists():
            ok_count += 1
        else:
            pending.append(f"[{font['group']}] res/font/{font['name']}")

    # 3) 체크리스트에 없는 PNG 파일 (파일명 규칙 포함)
    if args.dir.exists():
        for path in sorted(args.dir.glob("*")):
            if path.name == ".gitkeep":
                continue
            if path.suffix.lower() == ".png" and path.name not in checked_names:
                if NAME_RE.match(path.name):
                    errors.append(f"{path.name}: 체크리스트(SPEC §12)에 없는 파일")
                else:
                    errors.append(f"{path.name}: 파일명 규칙 위반(소문자·숫자·밑줄만)")

    # 4) watchface.xml이 참조하는 리소스 대조
    drawables, fonts = xml_resource_references()
    for name in sorted(drawables):
        if f"{name}.png" not in checked_names:
            errors.append(f"watchface.xml 참조 '{name}' 이(가) 체크리스트에 없습니다")
    for family in sorted(fonts):
        if f"{family}.ttf" not in {font['name'] for font in FONTS}:
            errors.append(f"watchface.xml 참조 폰트 '{family}' 이(가) 체크리스트에 없습니다")

    # 리포트
    print()
    print(f"에셋 체크리스트: 총 {len(ASSETS) + len(FONTS)}개 — 준비 {ok_count}, "
          f"미제작(pending) {len(pending)}, 오류 {len(errors)}")
    if pending:
        print("\n미제작(pending) — 1단계 스캐폴드에서는 정상:")
        for item in pending:
            print(f"  PENDING {item}")
        if args.strict:
            print("\n--strict: 미제작 에셋이 있으면 실패로 처리합니다")
            return 1
    if errors:
        print("\n오류:")
        for item in errors:
            print(f"  ERROR {item}")
        return 1
    print("\n검사 통과 (기존 에셋은 크기·투명 규칙을 모두 만족)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
