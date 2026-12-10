---
name: cleaning-os-junk
description: ".DS_Store·._*·__pycache__·Thumbs.db 같은 OS·도구 임시 파일과 폴더를 찾아 지운다 — 사용자 패턴(-D/-F/-E), dry-run, 확인 생략(-y). Use for '임시 파일 정리', '.DS_Store 지우기', 'clean junk files'."
---

# cleaning-os-junk — OS 임시 파일 정리

Arguments: $ARGUMENTS
> 호스트가 `$ARGUMENTS` 를 치환하지 않으면 요청문에서 대상 경로·옵션을 읽는다.

실행: `SKILL_DIR/scripts/wise <작업> …` (`SKILL_DIR` = 이 SKILL.md 폴더). 터미널에 `wise` 가 링크돼 있으면 그대로 `wise …`.
원본 스크립트: `scripts/cleanup-meta.sh` — 옵션 전체는 `wise help clean` 또는 `references/clean.md`.

```bash
wise clean . --dry-run                                                 # 지울 목록 확인
wise clean . -y                                                        # 실행
```

## 규칙
- 반드시 `--dry-run` 목록을 보여 주고 승인 후 `-y` 로 실행한다.
- 출력·결과물은 지정이 없으면 작업 디렉토리(또는 입력 옆)에 만든다. 출력·오류는 그대로 인용하고 종료 코드를 보고한다.
