**한국어** | [English](README.md) | [사양서](SPEC.md) | [위키 미러](https://github.com/hanjoongcho/watchface-pixel-quest/wiki/Home-ko)

# 🎮 Pixel Quest — 워치페이스 하나, 여섯 개의 픽셀 세계

[![GitHub Release](https://img.shields.io/github/v/release/hanjoongcho/watchface-pixel-quest?sort=semver&label=release)](https://github.com/hanjoongcho/watchface-pixel-quest/releases)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](./LICENSE)
[![Spec](https://img.shields.io/badge/docs-SPEC-blue)](./SPEC.md)

**갤럭시 워치 7**을 위한 레트로 픽셀 RPG 워치페이스입니다. **맵 스킨 여섯 가지** — **숲 마을**, **해변 등대**, **설산 오두막**, **사막 오아시스**, **우주 기지**, **벚꽃 마을** — 를 워치의 **꾸미기(Customize)** 에서 고릅니다. **Wear OS 5 이상**을 위한 **Watch Face Format(WFF) v2**로 만들었고, 그림은 워치가 직접 그립니다 — APK 안에는 XML, 픽셀 아트 맵 여섯 장, 캐릭터 프레임, 아이콘, 폰트 하나가 전부이고 실행 코드는 없습니다. 오늘의 걸음 목표가 어느 맵에서든 같은 길을 걷는 여정이 되고, 하늘은 새벽·낮·노을·밤 네 단계로 바뀌며 맵은 그대로 남습니다. 맵 여섯 장은 **3px 도트 28색**, 캐릭터 13프레임과 맵 아이콘·날씨 아이콘·온도계는 **2px 도트** 격자로 그리고, 글자는 **Galmuri11-Bold** 12px 격자의 정수배 — 48px / 24px, 드문 긴 값만 12px 폴백 — 만 써서 글자 가장자리에도 안티앨리어싱이 없습니다.

현재 버전은 **0.1.6** (`versionCode 7`)입니다.

## 여섯 개의 맵

각 맵을 하늘 4단계 — **새벽 06:20**(25%), **낮 12:15**(50%), **노을 17:40**(75%), **밤 22:30**(100%) — 로 왼쪽부터 차례로 보여 줍니다. 어느 맵에서든 캐릭터가 같은 길을 따라 좌하단 출발지에서 우상단 도착지로 걸어가고, 세 개의 체크포인트 깃발을 지나 100%에서 폭죽과 함께 도착합니다. 날씨 조건 아이콘은 12시 배터리 아크와 시간 사이에, 상단 오른쪽 날씨 필에는 4색 픽셀 온도계와 온도가 표시됩니다. 데모샷은 HUD 전체가 보이도록 날짜 표시를 켠 상태입니다.

### 숲 마을 (기본)

초록 언덕, 개울 위 나무다리, 길 끝의 빨간 지붕 오두막.

![Pixel Quest — 숲 마을: 새벽 06:20, 낮 12:15, 노을 17:40, 밤 22:30](docs/images/demo-forest.png)

### 해변 등대

모래사장, 나무 부두, 길을 지키는 빨간 줄무늬 등대.

![Pixel Quest — 해변 등대: 새벽 06:20, 낮 12:15, 노을 17:40, 밤 22:30](docs/images/demo-beach.png)

### 설산 오두막

눈 덮인 소나무, 얼어붙은 연못, 창문 불빛이 켜진 통나무집.

![Pixel Quest — 설산 오두막: 새벽 06:20, 낮 12:15, 노을 17:40, 밤 22:30](docs/images/demo-snow.png)

### 사막 오아시스

선인장, 오아시스 물가의 야자수, 천막 캠프.

![Pixel Quest — 사막 오아시스: 새벽 06:20, 낮 12:15, 노을 17:40, 밤 22:30](docs/images/demo-desert.png)

### 우주 기지

수정이 솟은 보라색 지형, 로켓 착륙장, 돔 기지 — 별밤 배경이 맵 아트에 들어 있어 네 시간대 모두 밤처럼 보입니다.

![Pixel Quest — 우주 기지: 새벽 06:20, 낮 12:15, 노을 17:40, 밤 22:30](docs/images/demo-space.png)

### 벚꽃 마을

분홍 벚나무, 연못, 기와지붕 집.

![Pixel Quest — 벚꽃 마을: 새벽 06:20, 낮 12:15, 노을 17:40, 밤 22:30](docs/images/demo-blossom.png)

여섯 맵 모두 같은 길, 체크포인트 깃발 세 개, 도착 건물 문 앞의 도착 깃발과 같은 도착지를 공유하고 지형과 색, 도착 건물만 다릅니다.

## AOD (Always-On Display)

<p align="center">
  <img src="docs/images/preview-aod-watch.png" width="320" alt="Pixel Quest AOD — 17:20, 50%">
</p>

AOD(앰비언트 모드)에서는 검은 바탕에 점선 길, 정지 실루엣, 도착 깃발, 어두운 시간과 진행률만 남습니다 — 켜진 픽셀 15% 이하를 목표로 합니다. 배터리 게이지와 `%` 필, 12시 날씨 아이콘, 날씨 필과 온도계, 날짜, 심박수 행, 걸음수, 알림 편지봉투는 숨겨집니다.

## 핵심 특징

- **걸음수로 걷는 여정** — 목표에 다가갈수록 캐릭터가 `0%`(하단 HUD 바로 위)에서 `100%`(도착 건물 문 앞)까지 길을 따라 이동하고, 진행바가 함께 차면서 반올림한 진행률은 걸음수 줄의 괄호 안에 표시됩니다.
- **캐릭터 상태** — 걷기 6fps, 심박수 120 이상일 때 달리기 10fps, 100%에서 폭죽과 축하 애니메이션, AOD에서는 정지 실루엣.
- **하늘 4단계** — 새벽 05:30–07:29, 낮 07:30–16:29, 노을 16:30–19:29, 밤 19:30–05:29. 새벽(40%)과 밤에는 별, 새벽과 낮에는 구름이 보입니다. 우주 기지는 별밤 배경을 맵에 그대로 담습니다.
- **체크포인트** — 25% · 50% · 75%에서 깃발이 켜지고, 모든 맵의 도착 건물 앞에 서 있는 회색 도착 깃발이 100%에서 빨갛게 변하며 폭죽과 축하 애니메이션이 나타납니다.
- **HUD** — 상단 중앙에는 시간만 48px 픽셀 글씨로 표시하고(기기의 12/24시간 설정을 따르며 12시간제일 때만 작은 12px `AM`/`PM`, 한국어는 `오전`/`오후`), 날짜를 켜면 시간 아래 24px로 한국어·영어 날짜가 놓입니다. 날짜 아래 중앙에는 심박수 행(24px 하트와 `72` 또는 `--`)이 미니 다크 필 위에 오며 날짜를 끄면 시간 바로 아래로 올라갑니다. 하트 색이 심박 구간을 나타냅니다: 파랑 1–59, 초록 60–99, 노랑 100–119, 빨강 120 이상, 측정 불가면 회색. 세 자리 심박수는 `199`까지 24px, `200`부터 12px 폴백입니다.
- **걸음수** — 하단 RPG 상태 바에는 걸음수·목표·진행률이 24px 글씨로 다크 필 위에 한 줄로 놓이고 — `5,000/10,000 (50%)` — 바로 아래에 진행바가 이어집니다. 진행바 아래는 비워 두어 6시 방향 Now Bar가 가리지 않습니다. 24px로 280px 상자를 넘는 줄(예: `20,000/20,000 (100%)`)은 12px로 줄입니다.
- **상단 배터리 게이지** — 상단 테두리를 따라 도는 `<Arc>` 게이지(±33°)가 배터리 잔량만큼 세 가지 색으로 차오릅니다: 20% 이하 빨강, 21–50% 노랑, 51% 이상 초록. 왼쪽 끝 아래 미니 다크 필 위에 24px `%` 숫자가 흰색으로 표시됩니다(20% 이하는 밝은 빨강, `100%`는 12px 폴백).
- **날씨·온도** — 워치에 날씨 데이터가 있으면 12시 배터리 아크와 시간 사이에 36 × 36 픽셀 조건 아이콘(16 × 16 논리 픽셀 × 2px 도트 + 2px `#12161D` 외곽선, `[WEATHER.CONDITION]` 0~15 모든 값 · 맑음·구름 조금은 낮/밤 구분)이 놓이고, 상단 오른쪽에는 배터리 필과 좌우 대칭인 미니 다크 필이 14 × 20 4색 픽셀 온도계와 24px 온도(`12°`, `24°`, `-9°`; `-12°`·`100°`처럼 네 글자가 되는 값은 24px에서 12px로 줄여 상자에 맞춤)를 보여 줍니다. 온도계 수은주 색이 온도 구간을 나타냅니다: 0° 이하 파랑, 1–19° 초록, 20–29° 노랑, 30° 이상 빨강. 날씨 데이터가 없으면 숨습니다.
- **도트 아트와 칼도트 글씨** — 맵 여섯 장은 안티앨리어싱 없는 3×3 픽셀 블록(3px 도트, 28색), 캐릭터 13프레임(2px, 16색, 알파 128 이진화), 맵 아이콘 여섯 개(2px, 29~32색), 날씨 아이콘 10종(2px, 36 × 36)과 온도계 4종(2px, 14 × 20)은 2×2 픽셀 블록으로 그렸고, 모든 글자 크기는 Galmuri11-Bold 12px 격자의 정수배라 글자 가장자리도 칼도트입니다.
- **알림 편지봉투** — 읽지 않은 알림이 있으면 9시 방향 고정 자리에 2px 도트 편지봉투(38×26, `#FFFFFF` 몸통·`#DCE3EC` 접힌 덮개·`#B6C2D1` V 접힘선·`#E5484D`/`#B91C1C` 실링·`#12161D` 외곽선)가 뜨고, 우상단 모서리에 빨간 개수 배지(`#12161D` 외곽 2px·`#E5484D` 채움·상단 `#F87171`·하단 `#991B1B` 1px·흰 숫자 12px — `1`은 폭 14px에서 `99+` 32px까지 자릿수에 맞춰 넓어짐)가 붙습니다. 왼쪽 시스템 주황 점과 겹치지 않고, 알림이 없거나 AOD에서는 숨습니다.
- **AOD(앰비언트 모드)** — 검은 바탕에 점선 길, 정지 실루엣, 도착 깃발, 어두운 시간과 진행률만 남습니다. 켜진 픽셀 15% 이하를 목표로 합니다.
- **언어** — 한국어·영어 시계 문자열, 날짜 형식, TalkBack 설명.
- **v1에서 넣지 않는 것** — 컴플리케이션 슬롯, 알림 내용 표시, 진동, 별도 컴패니언 앱, 날짜별 기록.

## 사용자 설정

워치의 **꾸미기(Customize)** 에서 다음 순서로 고릅니다:

| 설정 | 선택지 | 기본값 |
| --- | --- | --- |
| 맵 스킨 | 숲 마을, 해변 등대, 설산 오두막, 사막 오아시스, 우주 기지, 벚꽃 마을 | 숲 마을 (`0`) |
| 목표 걸음수 | 시스템 목표 (`[STEP_GOAL]`) 또는 3,000 / 4,000 / 5,000 / 6,000 / 7,000 / 8,000 / 9,000 / 10,000 / 12,000 / 15,000 / 20,000보 | 시스템 목표 (`0`) |
| 심박수 표시 | 켜기 / 끄기 | 켜기 |
| 날짜 표시 | 켜기 / 끄기 | 끄기 |

## 다운로드

[![Download APK](https://img.shields.io/badge/Download-APK-FF6B35)](https://github.com/hanjoongcho/watchface-pixel-quest/releases/latest)

- 최신 APK는 [GitHub Releases](https://github.com/hanjoongcho/watchface-pixel-quest/releases/latest)의 [`watchface-pixel-quest-0.1.6.apk`](https://github.com/hanjoongcho/watchface-pixel-quest/releases/download/v0.1.6/watchface-pixel-quest-0.1.6.apk)입니다. 최신 릴리스는 [v0.1.6](https://github.com/hanjoongcho/watchface-pixel-quest/releases/tag/v0.1.6)이고, 첫 정식 서명 릴리스는 [v0.1.1](https://github.com/hanjoongcho/watchface-pixel-quest/releases/tag/v0.1.1)입니다.
- 릴리스는 SemVer `v*` 태그로 배포합니다. 태그를 푸시하면 GitHub Actions가 서명된 릴리스 APK를 빌드해 GitHub Release에 첨부하고, **Actions → Release APK → Run workflow**로 직접 실행할 수도 있습니다.
- 필요한 것: 갤럭시 워치 7, 또는 **Wear OS 5 이상** 아무 워치 (WFF 버전 2, `minSdk 34`).

## 워치에 설치하기

1. **워치에서**: `설정 → 워치 정보 → 소프트웨어 정보`에서 **소프트웨어 버전**을 다섯 번 탭한 뒤, `설정 → 개발자 옵션 → 무선 디버깅`을 켜고 **새 기기와 페어링**(코드가 나오는 화면은 열어 둡니다).
2. **같은 Wi-Fi의 PC에서**:

   ```bash
   adb pair 192.168.0.42:37251      # 페어링 IP:포트, 이어서 6자리 코드 입력
   adb connect 192.168.0.42:40001   # 무선 디버깅 화면의 IP:포트
   adb install -r watchface-pixel-quest-0.1.6.apk
   ```

3. **워치에서**: 현재 워치페이스를 길게 누르고 끝까지 스와이프 → **워치페이스 추가** → **Pixel Quest**를 고른 뒤, **꾸미기**에서 맵·목표 걸음수·심박수·날짜를 정합니다.

폰만 있을 때의 설치 방법(무선 ADB 앱 또는 워치의 **다운로드됨** 목록), 페어링 포트와 연결 포트의 차이, 업데이트까지 같은 방식이며 Octocat의 [워치 설치 가이드](https://github.com/hanjoongcho/watchface-octocat/blob/main/docs/watch-installation.ko.md)에 정리되어 있습니다.

## 문서

자세한 내용은 [`SPEC.md`](SPEC.md)(한국어, 제작 사양서 정본)와 `design/`·`docs/` 폴더에 있습니다: 모든 좌표·색·에셋 크기, WFF v2 XML과 포맷 규칙, 검사 도구, 제작 가이드. 이 저장소의 파일이 정본이며 [위키](https://github.com/hanjoongcho/watchface-pixel-quest/wiki/Home-ko)는 같은 내용을 빠르게 볼 수 있게 옮겨 둔 미러입니다. AI 에이전트의 작업 규칙은 [`AGENTS.md`](AGENTS.md)에 있습니다. 이 README는 소개와 다운로드·설치만 담습니다.

| 문서 | 내용 |
| --- | --- |
| [`SPEC.md`](SPEC.md) | 제품 결정, px 크기를 담은 450 × 450 레이아웃, 맵 6종, 하늘 4단계, 캐릭터 상태와 경로, 목표 걸음수 공식과 체크포인트, 심박 구간, 날씨 아이콘, 사용자 설정, 레이어, 에셋, AOD, 메모리, 접근성, 라이선스, QA 매트릭스 |
| [`AGENTS.md`](AGENTS.md) | AI 에이전트 작업 규칙: 정본(SSOT) 문서 구분, 생성 파일, 변경 전 실행할 검사 |
| [`design/guides/guide_450x450.png`](design/guides/guide_450x450.png) | 원형 베젤(r = 225)과 안전 원(r = 215) 위에 그린 v1.10 좌표 가이드 |
| [`tools/`](tools/) | `generate_watchface.py`(`res/raw/watchface.xml` 생성·검증), `generate_guide.py`, `check_assets.py`, `pixelate_assets.py`(맵 3px·캐릭터 2px 도트 변환 + 알림 편지봉투 생성) |
| [`LICENSES/`](LICENSES/README.md) | 폰트·아이콘·라이브러리 라이선스 — 현재 Galmuri11-Bold(SIL OFL 1.1)이고 제3자 아트는 없음 |

## 직접 빌드하기

```bash
python3 tools/generate_watchface.py     # res/raw/watchface.xml 다시 생성 — XML 직접 수정 금지
./gradlew assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

Gradle 빌드에는 JDK 17과 Android SDK `platforms;android-35`가 필요합니다.

## 크레딧

- **폰트:** Galmuri11-Bold v2.40.4 (© 2019–2025 Lee Minseo, [quiple/galmuri](https://github.com/quiple/galmuri)), SIL Open Font License 1.1 — [`LICENSES/OFL-1.1-Galmuri.txt`](LICENSES/OFL-1.1-Galmuri.txt). APK의 사본은 워치페이스가 쓰는 107개 코드포인트(ASCII, `°`, `월화수목금토일`, `오전`, `오후`)만 남겨 서브셋했습니다.
- **픽셀 아트:** 맵, 캐릭터 프레임, HUD 아이콘, 날씨 아이콘, 온도계, 깃발, 폭죽, AOD 실루엣은 모두 이 저장소를 위해 새로 그린 오리지널 아트입니다 — 제3자 에셋 없음. 맵은 3px 도트 28색, 캐릭터·맵 아이콘은 2px 도트로 `tools/pixelate_assets.py`가 변환하고 알림 편지봉투 스프라이트도 이 도구가 생성합니다.
- **개인정보:** 개인정보를 수집하지 않습니다. 걸음수와 심박수는 기기 안에서 표시 목적으로만 사용합니다.
- **코드와 XML:** 이 저장소와 같은 GPL-3.0.
