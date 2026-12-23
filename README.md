# 🎮 Pixel Quest — Wear OS 워치페이스 (제작 준비 중)

레트로 픽셀 게임 스타일의 Wear OS **Watch Face Format(WFF)** 워치페이스. 오늘의 목표 걸음수 달성률에 따라 캐릭터가 좌하단 출발지에서 우상단 도착지까지 6개 월드를 걸어갑니다. 맵은 고정, 하늘만 시간에 따라 새벽·낮·노을·밤으로 변합니다.

<p align="center">
  <img src="docs/images/preview-forest-watch.png" width="320" alt="Pixel Quest — 숲 마을 17:20 노을, 갤럭시 워치 7">
</p>

- **상태:** 2단계 진행 중 — 사양서 **v1.2**(v1.1 원형 안전 보정 · A안 하단 게임 HUD + v1.2 흙길 경로·깃발·해 궤도 보정), 최종 레이아웃 시안 **v4**, 가이드 이미지, `tools/generate_watchface.py` 생성 WFF v2 XML과 함께 **픽셀 에셋 50개**(맵 6종 · 캐릭터 13프레임 · HUD 아이콘 · 천체 · 깃발 · 폭죽 6프레임 · AOD · `preview.png`) 및 Unifont 픽셀 폰트(`pixel_quest.ttf`, OFL 1.1)를 채웠고, Gradle(WFF v2) 프로젝트로 디버그 APK를 빌드할 수 있다. 남은 일은 실기기 검증과 스토어 스크린샷
- **플랫폼:** Wear OS, Watch Face Format(WFF) v2 · 450 × 450 원형 디스플레이
- **사양서:** [`SPEC.md`](SPEC.md) (제작 사양서 v1.2 정본)

## 워치 미리보기

실제 WFF v2 좌표와 최종 에셋으로 450 × 450 화면을 그린 뒤 **갤럭시 워치 7** 바디에 얹은 미리보기입니다. 6개 맵을 서로 다른 시간대(새벽 · 낮 · 노을 · 밤)와 달성률로 담았습니다.

<table>
  <tr>
    <td align="center" width="33%">
      <img src="docs/images/preview-forest.png" width="240" alt="숲 마을 — 08:16 낮"><br>
      <sub><b>숲 마을</b> · 08:16 낮 · 50%</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/images/preview-beach.png" width="240" alt="해변 등대 — 06:20 새벽"><br>
      <sub><b>해변 등대</b> · 06:20 새벽 · 25%</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/images/preview-snow.png" width="240" alt="설산 오두막 — 21:30 밤"><br>
      <sub><b>설산 오두막</b> · 21:30 밤 · 75%</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <img src="docs/images/preview-desert.png" width="240" alt="사막 오아시스 — 18:10 노을"><br>
      <sub><b>사막 오아시스</b> · 18:10 노을 · 90%</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/images/preview-space.png" width="240" alt="우주 기지 — 23:10 밤"><br>
      <sub><b>우주 기지</b> · 23:10 밤 · 40%</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/images/preview-blossom.png" width="240" alt="벚꽃 마을 — 12:30 낮"><br>
      <sub><b>벚꽃 마을</b> · 12:30 낮 · 100%</sub>
    </td>
  </tr>
</table>

각 화면에서 하늘 4단계와 태양·달 궤도, 체크포인트 깃발(25% · 50% · 75%), 심박 구간별 하트 색(초록 60~99 · 노랑 100~119 · 빨강 120 이상), 걷기·달리기(심박 120 이상)·축하(100%) 캐릭터를 확인할 수 있습니다. 맨 위 히어로 이미지는 피커 미리보기 `app/src/main/res/drawable-nodpi/preview.png`(숲 마을 17:20 노을 · 50% · 심박 72)에 갤럭시 워치 7 바디를 씌운 것입니다.

### AOD (앰비언트 모드)

<p align="center">
  <img src="docs/images/preview-aod-watch.png" width="240" alt="Pixel Quest AOD — 17:20 · 50%">
</p>

AOD에서는 맵과 하늘, HUD를 모두 끄고 검은 바탕에 점선 길(`aod_path`)과 캐릭터 실루엣(`aod_character`), 도착 깃발, 상단 시간과 하단 진행률만 어두운 회색으로 남깁니다(켜진 픽셀 15% 이하).

## 확정 레이아웃 시안 (v4 · A안)

사용자가 확정한 최종 레이아웃이다. 상단은 `17:20` 시간 단독 중앙, 하단 진행바 바로 위 1줄 RPG 상태 바에 좌측 걸음수(`5,000 / 10,000`, 신발 아이콘 없음) · 우측 심박수(`❤️ 72`), 그 아래 진행바(신발 아이콘 + 녹색 채움 + 흰 깃발 아이콘)와 `50%`가 놓인다.

![숲 마을 최종 시안 v4 (A안 하단 게임 HUD)](design/concepts/forest_mockup_v4.png)

v1.2 좌표를 원형 베젤(r=225) · 안전 여유 원(r=215) 위에 그린 제작 가이드 `design/guides/guide_450x450.png`. 모든 박스는 베젤 안쪽 **최소 10px 여유**(r ≤ 215)를 수학적으로 검증했다.

![v1.2 450×450 가이드 이미지](design/guides/guide_450x450.png)

## 초기 컨셉 시안

> ⚠️ 아래 이미지는 최종 에셋 제작 전에 방향을 잡기 위한 **컨셉 시안**입니다. 최종 픽셀 아트는 사양서 기준으로 레이어를 분리해 오리지널로 다시 그렸고, 실제 모습은 위 **워치 미리보기**에 있습니다(사양서 4절·12절).

| 컨셉 시안 1 — 숲 마을 · 해변 등대 · 설산 오두막 | 컨셉 시안 2 — 사막 오아시스 · 우주 기지 · 벚꽃 마을 |
| --- | --- |
| ![숲 마을, 해변 등대, 설산 오두막 컨셉 시안](design/concepts/maps-1-forest-beach-snow.webp) | ![사막 오아시스, 우주 기지, 벚꽃 마을 컨셉 시안](design/concepts/maps-2-desert-space-blossom.webp) |

## 핵심 사양 요약

- **맵 스킨 6종 (설정에서 선택):** 숲 마을(`0`) · 해변 등대(`1`) · 설산 오두막(`2`) · 사막 오아시스(`3`) · 우주 기지(`4`) · 벚꽃 마을(`5`). 모든 맵이 같은 길 좌표·도착지 좌표를 공유한다.
- **하늘 4단계:** 새벽 05:30~07:29 / 낮 07:30~16:29 / 노을 16:30~19:29 / 밤 19:30~05:29. 맵과 분리된 레이어로 시간만 따라 바뀐다(우주 맵은 별 밝기·행성 빛만 변화).
- **캐릭터 이동:** 목표 걸음수 대비 달성률 `0~100%`에 따라 맵의 흙길 중심선을 따라 이동(0%는 하단 HUD 바로 위 흙길 `(203,350)`, 100%는 도착 건물 문 앞 `(318,231)`). 걷기(6fps) / 심박 120 이상 달리기(10fps) / 100% 축하(폭죽) / AOD 정지 실루엣.
- **하늘 천체:** 태양(05:30~19:30)과 달(19:30~05:30)이 시간에 따라 하늘 안전 영역의 궤도를 움직여 시계 숫자·날짜·집 지붕 깃발과 겹치지 않는다(v1.2).
- **목표 걸음수 (설정):** 시스템 목표(기본, `[STEP_GOAL]`) + 프리셋 11종(3,000 / 4,000 / 5,000 / 6,000 / 7,000 / 8,000 / 9,000 / 10,000 / 12,000 / 15,000 / 20,000보).
- **HUD (v1.1):** 상단 시간 단독 중앙(`17:20`) · 하단 RPG 상태 바 좌측 걸음수 `5,000 / 10,000`(신발 아이콘 없음) · 우측 하트 아이콘 + 심박수 `72` 또는 `--`(하트 색 5구간) · 진행바 좌측 신발 아이콘 · 우측 흰 깃발 아이콘 · 아래 진행률 `50%`. 날짜는 기본 숨김(설정으로 표시).
- **사용자 설정 4종:** 맵 스킨 · 목표 걸음수 · 심박수 표시(기본 ON) · 날짜 표시(기본 OFF).
- **체크포인트 깃발 3개:** 25% / 50% / 75%에서 활성화, 100%에서 도착 깃발·폭죽·축하 애니메이션.
- **v1에서 넣지 않는 것:** 컴플리케이션 슬롯, 날씨, 알림, 진동, 별도 컴패니언 앱, 날짜별 기록 저장.
- **메모리 예상:** 인터랙티브 약 5.9MB(한도 100MB) / AOD 10MB 이하. AOD는 점등 픽셀 15% 이하 목표.

## 저장소 구조

사양서 17절 구조입니다.

```
app/src/main/AndroidManifest.xml   WFF v2 번들 설정 (hasCode=false, format.version=2)
app/src/main/res/raw/             watchface.xml — tools/generate_watchface.py가 생성 (직접 수정 금지)
app/src/main/res/drawable-nodpi/  맵 6종 · 캐릭터 · 아이콘 · 천체 · 폭죽 · AOD · preview.png (49 PNG)
app/src/main/res/font/            pixel_quest.ttf (GNU Unifont 서브셋, OFL 1.1)
app/src/main/res/values/          strings.xml (영어)
app/src/main/res/values-ko/       strings.xml (한국어)
app/src/main/res/xml/             watch_face_info.xml
app/build.gradle.kts              AGP 9.0.0 · WFF v2 (enableKotlin=false, compileSdk 35, minSdk 34)
tools/                            generate_watchface.py · generate_guide.py · check_assets.py
design/maps/                      맵 원화 6종 (*_source.png)
design/character/                 캐릭터 스프라이트 시트 원화 (walk · run · celebrate)
design/hud/                       HUD 아이콘 · 천체 · 깃발 · 폭죽 · 그림자 참고 시트
design/concepts/                  컨셉 시안 2장 + 확정 시안 forest_mockup_v4.png
design/guides/                    guide_450x450.png (v1.2 좌표 가이드)
docs/images/                      README 워치 스킨 미리보기 8장 (540 × 540, 갤럭시 워치 7 바디 합성)
LICENSES/                         폰트 · 아이콘 · 라이브러리 라이선스 보관
SPEC.md                           제작 사양서 v1.2
```

## 도구

```bash
python3 tools/generate_watchface.py      # watchface.xml 생성 + XML 파싱 · 원형 안전(≥10px) · 매크로 수치 검증
python3 tools/generate_guide.py          # design/guides/guide_450x450.png 다시 그리기
python3 tools/check_assets.py            # 에셋 체크리스트 · 크기 · 투명 영역 · 파일명 검사 (--strict: 배포 전용)
./gradlew assembleDebug                  # WFF v2 디버그 APK 빌드 (app/build/outputs/apk/debug/app-debug.apk)
```

- `generate_watchface.py`는 SPEC 7·8절의 `GOAL`·`P`·`FOOT_X`·`FOOT_Y`·`CHARACTER_X`·`CHARACTER_Y`·`PROGRESS_WIDTH` 매크로를 실제 WFF 식으로 펼치고, 4단계 하늘 · 6개 맵 · 12개 목표 · `show_heart_rate`/`show_date` · AOD 레이어까지 포함한 `watchface.xml`을 만든다.
- `--schema path/to/watchface.xsd`를 주면 공식 WFF v2 XSD 검증도 실행한다.
- `check_assets.py --strict`는 채워진 50개 에셋(49 PNG + 폰트 1)의 크기 · 투명 규칙 · watchface.xml 참조를 모두 검사한다.
- Gradle 빌드는 JDK 17 · Android SDK `platforms;android-35`가 필요하다(CI `.github/workflows/build-apk.yml`가 디버그 APK를 아티팩트로 올린다).

## 제작 단계 체크리스트 (사양서 19절)

- [x] 1. 길 중심선과 HUD 안전 영역을 그린 450 × 450 가이드 이미지 — `design/guides/guide_450x450.png` + WFF 골격
- [x] 2. 숲 마을 맵 1종과 캐릭터 걷기 애니메이션 — 맵 6종·걷기/달리기/축하/대기 13프레임 제작 완료(실기기 확인 남음)
- [ ] 3. 하늘 4단계와 시간 조건 구현 — WFF XML에 반영됨(실기기 확인 남음)
- [ ] 4. 목표 설정, 진행률 계산, 캐릭터 이동, 진행바 구현 — WFF XML에 반영됨(실기기 확인 남음)
- [ ] 5. 실제 워치에서 걸음수 · 시스템 목표 · 심박수 · AOD 검증
- [x] 6. 나머지 맵 5종 제작 — 해변 등대 · 설산 오두막 · 사막 오아시스 · 우주 기지 · 벚꽃 마을
- [x] 7. 체크포인트, 폭죽, 축하 애니메이션, 설정 아이콘 — 에셋 제작 완료(실기기 확인 남음)
- [ ] 8. 한국어 · 영어 문자열과 접근성 설명 — 문자열 골격 반영, 실기기 TalkBack 확인 남음
- [ ] 9. WFF validator, 메모리 평가, QA 매트릭스 통과
- [ ] 10. 스토어용 스크린샷 (맵 6종 × 낮 · 노을 · 밤)

## 라이선스

- 폰트 · 아이콘 · 라이브러리 라이선스 원문은 [`LICENSES/`](LICENSES/README.md)에 보관합니다.
- 캐릭터 · 맵 · 아이콘은 오리지널 에셋으로 제작하며, 유명 게임의 캐릭터 · 맵 · UI · 효과음을 복제하지 않습니다.
- `Pixel Quest`는 가칭이며 배포 전 상표 검색을 진행합니다.
- 개인정보를 수집하지 않습니다. 걸음수 · 심박수는 기기 안에서 표시 목적으로만 사용합니다.
