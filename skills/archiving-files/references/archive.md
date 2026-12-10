# wise archive — 상세

### archive-tgz.sh — tar.gz 아카이브 생성

```bash
./archive-tgz.sh [OPTIONS] <파일/디렉터리...>
./archive-tgz.sh -F output.tar.gz ./src
./archive-tgz.sh --split 2048m ./large-dir   # 2GB 단위 분할
./archive-tgz.sh --dry-run ./project          # 실제 압축 없이 목록만 확인
```

- GNU tar(`gtar`) 사용, macOS bash 3.2 호환
- `.DS_Store`, `node_modules`, `.git`, 빌드 아티팩트 등 자동 제외
- `--split <크기>`: 지정 크기 단위로 분할 아카이브 생성
- `--remove`: 아카이브 성공 후 원본 삭제
- `--dry-run`: 실행 없이 대상 목록만 출력
