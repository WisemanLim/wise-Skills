# wise deploy — 상세

## 앱 배포

### deploy-ios-testflight.sh — iOS TestFlight 배포

```bash
./deploy-ios-testflight.sh /path/to/ios-project
./deploy-ios-testflight.sh /path/to/ios-project --reconfigure
./deploy-ios-testflight.sh /path/to/ios-project --reuse-archive
```

- 최초 1회: App Store Connect **API Key** 입력 (`.p8` 경로 / Key ID / Issuer ID)
  → `<root>/.deploy-ios.env` 저장, 이후 자동 재사용
- 빌드 번호 자동 +1 (`agvtool`)
- 빌드 설정(스킴·번들ID·버전) 자동 감지
- `--reuse-archive`: 재컴파일 없이 서명/업로드만 재시도
- 필요 환경: macOS + Xcode

> API Key 역할은 **Admin 또는 App Manager** 필요 (Developer 역할은 export 단계 오류)  
> 발급: App Store Connect → Users and Access → Integrations → App Store Connect API

### ExportOptions.plist

`deploy-ios-testflight.sh` 가 사용하는 Xcode archive export 설정 파일.  
`method: app-store`, `signingStyle: automatic` 기본값.

### deploy-android-play.sh — Android Google Play 배포

```bash
./deploy-android-play.sh /path/to/android-project
./deploy-android-play.sh /path/to/android-project --reconfigure
```

- 최초 1회: **서비스 계정 JSON 키** 경로 + 트랙 입력
  → `<root>/.deploy-android.env` 저장, 이후 자동 재사용
- `versionCode` 자동 +1
- 기본 트랙 `internal`
- 필요 환경: JDK, fastlane (없으면 자동 설치 시도), Play App Signing 등록된 앱

> 서비스 계정 키: Play Console → 사용자 및 권한 → Google Cloud 서비스 계정 JSON

**공통 주의사항**
- `.deploy-ios.env`, `.deploy-android.env` 는 자격증명 포함 → **git 커밋 금지** (`.gitignore` 추가 권장)
- 로그: `<root>/build/logs/`
- 외부 테스터 배포·심사는 업로드 후 콘솔에서 별도 진행

---
