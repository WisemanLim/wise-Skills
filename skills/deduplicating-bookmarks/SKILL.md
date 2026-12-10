---
name: deduplicating-bookmarks
description: "Chrome 북마크 파일(Bookmarks JSON)에서 중복 URL 을 폴더 단위 또는 전역으로 제거한다 — URL 정규화, url/url-title 기준, 백업(.bak), dry-run. Use for '북마크 중복 제거', 'Chrome bookmarks dedupe'."
---

# deduplicating-bookmarks — Chrome 북마크 중복 제거

Arguments: $ARGUMENTS
> 호스트가 `$ARGUMENTS` 를 치환하지 않으면 요청문에서 대상 경로·옵션을 읽는다.

실행: `SKILL_DIR/scripts/wise <작업> …` (`SKILL_DIR` = 이 SKILL.md 폴더). 터미널에 `wise` 가 링크돼 있으면 그대로 `wise …`.
원본 스크립트: `scripts/chrome-bookmarks-dedup.sh` — 옵션 전체는 `wise help bookmarks` 또는 `references/bookmarks.md`.

```bash
wise bookmarks -i ~/Library/Application\ Support/Google/Chrome/Default/Bookmarks --dry-run # 미리보기
wise bookmarks -i Bookmarks -o Bookmarks.clean --mode global           # 결과를 별도 파일로
```

## 규칙
- Chrome 을 종료한 뒤 실행한다. `-o` 가 없으면 원본을 교체하므로(.bak 생성) 먼저 `--dry-run`.
- 출력·결과물은 지정이 없으면 작업 디렉토리(또는 입력 옆)에 만든다. 출력·오류는 그대로 인용하고 종료 코드를 보고한다.
