# LICENSES

이 폴더는 Pixel Quest 워치페이스에 포함되는 폰트·아이콘·라이브러리 등 제3자 구성요소의 라이선스 원문을 보관합니다. (사양서 16절)

## 보관 규칙

- 캐릭터, 맵, 아이콘은 오리지널 에셋으로 제작한다.
- 유명 게임의 캐릭터, 맵, UI, 효과음을 복제하지 않는다.
- 폰트, 아이콘, 라이브러리 라이선스를 이 폴더에 보관한다.
- 폰트는 숫자 가독성이 좋은 픽셀 폰트를 사용하고, 배포 전에 라이선스 원문을 확인해 원문 파일을 함께 포함한다. 한국어 설정 문자열은 시스템 폰트로 표시해도 된다.
- Android, Wear OS, Galaxy Watch 로고를 스토어 이미지와 설명에 무단으로 사용하지 않는다.

## 현재 상태

- **폰트 — Galmuri11-Bold v2.40.4 (SIL Open Font License 1.1)**: `app/src/main/res/font/galmuri_11_bold.ttf` (v1.9.1에서 `pixel_quest.ttf`에서 리네임). © 2019–2025 Lee Minseo (quiple@quiple.dev) / <https://github.com/quiple/galmuri>. 2026-12-31 v0.1.5에서 GNU Unifont 서브셋을 이 폰트로 교체했다. 사양서 §12가 요구하는 픽셀 스타일 숫자 폰트이고, 네이티브 12px 격자의 정수배(48/24/12px)로만 써서 안티앨리어싱이 없다. fontTools로 `watchface.xml`이 쓰는 107개 코드포인트(ASCII, `°` U+00B0, 한글 `월화수목금토일오전후`)만 남겨 서브셋했고(10,356 bytes), 폰트 name 테이블에 원 저작권·OFL 1.1 표시와 서브셋 설명을 유지했다. 라이선스 원문과 저작권 표시는 [`OFL-1.1-Galmuri.txt`](OFL-1.1-Galmuri.txt)에 있다.
- **맵 6종 · 캐릭터 프레임 · HUD 아이콘 · 천체 · 깃발 · 폭죽 · AOD 실루엣**: 이 저장소를 위해 새로 그린 오리지널 픽셀 아트다(제3자 에셋 없음). 원화는 `design/maps/`, `design/character/`, `design/hud/`에 두며, 최종 리소스는 SPEC v1.9.1 도트 규칙(맵 3px 도트 28색 · 캐릭터 2px 16색 · 맵 아이콘 2px 29~32색 · 알림 말풍선 50×39 1px 도트 3색, `tools/pixelate_assets.py`)으로 `app/src/main/res/drawable-nodpi/`에 내보낸다.
- 사용하는 제3자 라이브러리(런타임): 없음 (WFF v2 리소스 전용, `hasCode="false"`).

## 추가 예정

- [x] 픽셀 숫자 폰트 — Unifont(OFL 1.1) 선정(2026-12-23) → v0.1.5에서 Galmuri11-Bold v2.40.4(OFL 1.1)로 교체, 라이선스 원문·저작권 표시 갱신
- [x] 사용하는 제3자 아이콘·라이브러리가 생기면 해당 라이선스 원문 추가 (현재 없음)
