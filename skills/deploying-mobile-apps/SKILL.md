---
name: deploying-mobile-apps
description: "모바일 앱을 스토어 테스트 트랙에 올린다 — iOS: Xcode archive → TestFlight(빌드 번호 +1, App Store Connect API Key) · Android: Gradle → Google Play(fastlane, versionCode +1, 기본 internal 트랙). Use for 'TestFlight 업로드', 'Play 스토어 배포', 'deploy iOS/Android build'."
---

# deploying-mobile-apps — iOS·Android 스토어 배포

Arguments: $ARGUMENTS
> 호스트가 `$ARGUMENTS` 를 치환하지 않으면 요청문에서 대상 경로·옵션을 읽는다.

실행: `SKILL_DIR/scripts/wise <작업> …` (`SKILL_DIR` = 이 SKILL.md 폴더). 터미널에 `wise` 가 링크돼 있으면 그대로 `wise …`.
원본 스크립트: `scripts/deploy-ios-testflight.sh`, `scripts/deploy-android-play.sh` — 옵션 전체는 `wise help deploy` 또는 `references/deploy.md`.

```bash
wise deploy ios ./app                                                  # TestFlight (최초 1회 API Key 설정 → .deploy-ios.env)
wise deploy android ./app                                              # Google Play internal 트랙
```

## 규칙
- dry-run 이 없다 — 대상 프로젝트·버전·트랙을 사용자에게 확인한 뒤 실행한다.
- `.deploy-*.env`·`*.p8`·서비스 계정 JSON 이 `.gitignore` 에 있는지 확인한다.
- 출력·결과물은 지정이 없으면 작업 디렉토리(또는 입력 옆)에 만든다. 출력·오류는 그대로 인용하고 종료 코드를 보고한다.
