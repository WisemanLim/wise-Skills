---
name: bootstrapping-service-deploy
description: "여러 서비스 저장소를 서버에 받아 Docker·compose·Makefile 로 표준 배포 환경을 부트스트랩한다 — 전체 화면 TUI(기본)·비대화 --cli·--no-run, 구 CLI 판 --classic, gh/PAT 인증. Use for '서비스 배포 환경 구성', '서버 부트스트랩', 'deploy multiple repos with docker compose'."
---

# bootstrapping-service-deploy — 표준 서비스 배포 부트스트랩

Arguments: $ARGUMENTS
> 호스트가 `$ARGUMENTS` 를 치환하지 않으면 요청문에서 대상 경로·옵션을 읽는다.

실행: `SKILL_DIR/scripts/wise <작업> …` (`SKILL_DIR` = 이 SKILL.md 폴더). 터미널에 `wise` 가 링크돼 있으면 그대로 `wise …`.
원본 스크립트: `scripts/dist-ss-tui.sh`, `scripts/dist-standard-service.sh` — 옵션 전체는 `wise help dist` 또는 `references/dist.md`.

```bash
wise dist                                                              # TUI
wise dist -I "<repo-url1> <repo-url2>" --cli                           # 비대화형
wise dist --classic -I "<repo-url>"                                    # 구 CLI 판
```

## 규칙
- `--no-run` 도 저장소 동기화·파일 생성을 할 수 있다 — 무변경 미리보기가 아니다. 대상 서버·저장소를 확인 후 실행.
- 출력·결과물은 지정이 없으면 작업 디렉토리(또는 입력 옆)에 만든다. 출력·오류는 그대로 인용하고 종료 코드를 보고한다.
