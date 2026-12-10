---
name: syncing-folders
description: "두 폴더를 rsync 로 증분 동기화하되 대상에서 사라지거나 덮어쓸 파일을 바로 지우지 않고 DST/.recycle 로 옮겨 보존한다(구 wsync.sh) — 다중 원본·원격(ssh)·sudo·상세 모드·제외 목록 관리·rsync 설치 안내. Use for '폴더 동기화', '백업 동기화', 'rsync', 'mirror a folder safely'."
---

# syncing-folders — 안전한 폴더 동기화

Arguments: $ARGUMENTS
> 호스트가 `$ARGUMENTS` 를 치환하지 않으면 요청문에서 대상 경로·옵션을 읽는다.

실행: `SKILL_DIR/scripts/wise <작업> …` (`SKILL_DIR` = 이 SKILL.md 폴더). 터미널에 `wise` 가 링크돼 있으면 그대로 `wise …`.
원본 스크립트: `scripts/wsync.sh` — 옵션 전체는 `wise help sync` 또는 `references/sync.md`.

```bash
wise sync ./data/ /mnt/backup -aH -n                                   # 미리보기(rsync dry-run)
wise sync ./data/ /mnt/backup -aH                                      # 실행 — 삭제분은 /mnt/backup/.recycle
wise sync --add-exclude '*.log'                                        # 제외 목록에 추가(~/.config/wise-skills/wsync-excludes)
```

## 규칙
- 항상 `-n` 미리보기 결과를 사용자에게 보여 주고 승인 후 실행한다.
- `dir/` 는 내용만, `dir` 은 `DST/dir/` 로 복사된다 — 끝 `/` 를 확인한다.
- `--no-recycle` 은 삭제 처리 단계를 건너뛴다. 원격 경로는 `user@host:/path`.
- 출력·결과물은 지정이 없으면 작업 디렉토리(또는 입력 옆)에 만든다. 출력·오류는 그대로 인용하고 종료 코드를 보고한다.
