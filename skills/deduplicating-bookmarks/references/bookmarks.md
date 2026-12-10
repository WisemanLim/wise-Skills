# wise bookmarks — 상세

### chrome-bookmarks-dedup.sh — Chrome 북마크 중복 제거

```bash
./chrome-bookmarks-dedup.sh -i ~/Library/Application\ Support/Google/Chrome/Default/Bookmarks
./chrome-bookmarks-dedup.sh -i Bookmarks -o Bookmarks.clean --mode global
./chrome-bookmarks-dedup.sh -i Bookmarks --in-place --dry-run
```

- python3 기본 내장만 사용 (추가 설치 없음), macOS bash 3.2 호환
- 폴더 구조 유지, `type=url` 항목만 중복 검사
- `--mode folder`: 폴더 내 중복 제거 (기본) / `--mode global`: 전체 중복 제거
- `--key url-title`: URL + 제목 조합으로 중복 판단 (기본: URL만)
- `--normalize`: URL 정규화 후 비교 (trailing slash 등)
- `--in-place`: 원본 파일 덮어쓰기 (자동 `.bak` 백업)
