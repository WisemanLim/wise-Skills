---
name: shortening-filenames
description: "UTF-8 255바이트를 넘는 긴 파일명(기본 macOS *.webloc 웹 위치 파일)을 앞부분 + 원래 이름 해시 10자리로 줄여 복사·동기화·압축 오류를 막는다(구 shorten_webloc_filenames.sh). Use for '파일명이 너무 길다', 'File name too long', 'webloc 이름 줄이기'."
---

# shortening-filenames — 긴 파일명 단축

Arguments: $ARGUMENTS
> 호스트가 `$ARGUMENTS` 를 치환하지 않으면 요청문에서 대상 경로·옵션을 읽는다.

실행: `SKILL_DIR/scripts/wise <작업> …` (`SKILL_DIR` = 이 SKILL.md 폴더). 터미널에 `wise` 가 링크돼 있으면 그대로 `wise …`.
원본 스크립트: `scripts/shorten-names.sh` — 옵션 전체는 `wise help shorten` 또는 `references/shorten.md`.

```bash
wise shorten --dry-run                                                 # 현재 디렉토리 이하 *.webloc 미리보기
wise shorten /Volumes/Dev/proj 'docs/.links'                           # 루트 + 하위 경로
wise shorten --pattern '*' ./downloads                                 # 모든 파일 대상
```

## 규칙
- 먼저 `--dry-run` 결과를 보여 주고 승인 후 실행한다.
- 같은 이름이 이미 있으면 건너뛴다. 루트 기본값은 작업 디렉토리.
- 출력·결과물은 지정이 없으면 작업 디렉토리(또는 입력 옆)에 만든다. 출력·오류는 그대로 인용하고 종료 코드를 보고한다.
