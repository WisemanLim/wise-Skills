# wise clean — 상세

### cleanup-meta.sh — OS 임시 파일/디렉터리 삭제

```bash
./cleanup-meta.sh [OPTIONS] [TARGET_DIR]
./cleanup-meta.sh ./project --dry-run
./cleanup-meta.sh . -y
```

- macOS bash 3.2 호환
- `.DS_Store`, `__pycache__`, `Thumbs.db` 등 OS 임시 파일 자동 포함
- `--dry-run`: 삭제 없이 대상 목록만 출력
- `-y, --yes`: 확인 없이 즉시 삭제
