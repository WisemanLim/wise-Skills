# wise sync — 상세

## `wise sync` (구 `wsync.sh`, Wise Sync)
rsync 두 단계 실행으로 **백업 대상에서 아무것도 바로 지우지 않는** 증분 동기화.

| 단계 | rsync | 결과 |
|---|---|---|
| 1 | `--delete --backup --backup-dir=DST/.recycle --existing --ignore-existing` | SRC 에서 사라진 파일·덮어쓸 파일 → `DST/.recycle/`(같은 디렉토리 구조) |
| 2 | 기본 `-a` + 사용자 옵션 | 추가·수정분만 반영 |

- 인수: 비옵션 인자 중 마지막이 DST, 나머지가 SRC(여러 개·글롭). 생략하면 대화식으로 묻는다(에이전트에서는 항상 경로를 준다).
- 끝 `/` 규칙: `dir/` = 내용만, `dir` = `DST/dir/` 생성.
- `--detail`(진행률·상세 요약) · `--no-recycle`(1단계 생략) · `--sudo`(root 재실행) · `-n`(rsync dry-run) · `-e "ssh -p 2222"` 등 rsync 옵션 그대로 전달.
- rsync 가 없거나 openrsync/구버전이면 OS 별 설치(brew·apt·dnf·yum·zypper·pacman·apk)를 묻는다.
- 종료 코드 = 두 단계 rsync 종료 코드 중 큰 값. 요약: `[wsync] 신규 N, 수정 N, 디렉터리 N, recycle N | Ns | rc=a/b`.
- 제외 목록: 내장 기본값(`.DS_Store`·`node_modules`·`.venv`·`dist`·`.next`·`.gradle`·`.idea` …). `--add-exclude`/`--del-exclude` 를 처음 쓰면 `~/.config/wise-skills/wsync-excludes`(또는 `$WISE_SYNC_EXCLUDES`)를 기본값으로 만들고 그 파일만 고친다 — 원본은 스크립트 자신을 고쳤지만 설치된 스킬은 업데이트 때 덮어써지므로 바꿨다.

```bash
wise sync ./data/ /mnt/backup -aH -n        # 미리보기
wise sync ./data/ /mnt/backup -aH           # 실행
wise sync --detail ~/Developer/wise-* /Volumes/SSD/Developer/ -a
wise sync user@host:/data /backup -a -e "ssh -p 2222"
wise sync --add-exclude '*.log' build && wise sync --list-excludes
```

