---
name: archiving-files
description: "폴더·파일을 tar.gz 로 압축한다 — .git·node_modules·빌드 산출물 등 기본 제외 규칙, 크기 분할(--split 2048m), 압축 후 원본 삭제(--remove), dry-run. Use for '압축', 'tar.gz 만들기', 'archive this folder'."
---

# archiving-files — tar.gz 압축

Arguments: $ARGUMENTS
> 호스트가 `$ARGUMENTS` 를 치환하지 않으면 요청문에서 대상 경로·옵션을 읽는다.

실행: `SKILL_DIR/scripts/wise <작업> …` (`SKILL_DIR` = 이 SKILL.md 폴더). 터미널에 `wise` 가 링크돼 있으면 그대로 `wise …`.
원본 스크립트: `scripts/archive-tgz.sh` — 옵션 전체는 `wise help archive` 또는 `references/archive.md`.

```bash
wise archive -F out.tar.gz ./src                                       # 압축(출력 경로 생략 시 작업 디렉토리)
wise archive --split 2048m -F big.tar.gz ./data                        # 2GB 단위 분할
```

## 규칙
- `--remove` 는 원본을 지운다 — 사용자 확인 없이 쓰지 않는다. 먼저 `--dry-run`.
- GNU tar(macOS `gtar`) 가 필요하다.
- 출력·결과물은 지정이 없으면 작업 디렉토리(또는 입력 옆)에 만든다. 출력·오류는 그대로 인용하고 종료 코드를 보고한다.
