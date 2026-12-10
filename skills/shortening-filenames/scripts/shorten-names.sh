#!/bin/bash
# 긴 파일명(기본 *.webloc)을 UTF-8 바이트 기준 MAX_BYTES(255) 이하로 줄입니다 — 줄인 이름 끝에 원래 이름의 sha256 10자리를 붙여 충돌을 막습니다.
# 사용법: wise shorten [--dry-run] [--pattern GLOB] [--max-bytes N] [루트_경로(기본: 현재 디렉터리)] [하위_검색_경로]
# 예:    wise shorten --dry-run                                  # 현재 디렉터리 이하 *.webloc 미리보기
# 예:    wise shorten /Volumes/Developer/wise-SeCuardian 'SeCuardian-Marketplace/.docs'
# 예:    wise shorten --pattern '*' ./downloads                  # 모든 파일 대상
# 환경변수 DRY_RUN=1 · MAX_BYTES=N 도 지원(원본 호환).

set -u

MAX_BYTES=${MAX_BYTES:-255}
DRY_RUN=${DRY_RUN:-0}
PATTERN='*.webloc'
POS=()
while [ $# -gt 0 ]; do
  case "$1" in
    -n|--dry-run) DRY_RUN=1 ;;
    --pattern) PATTERN=${2:?--pattern 값 필요}; shift ;;
    --max-bytes) MAX_BYTES=${2:?--max-bytes 값 필요}; shift ;;
    -h|--help) sed -n '2,7p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) POS+=("$1") ;;
  esac
  shift
done
ROOT=${POS[0]:-.}
SUBPATH=${POS[1]:-.}

SEARCH_ROOT="$ROOT/$SUBPATH"

if [ ! -d "$ROOT" ]; then
  printf '오류: 루트 디렉터리가 없습니다: %s\n' "$ROOT" >&2
  exit 1
fi

if [ ! -d "$SEARCH_ROOT" ]; then
  printf '오류: 검색 디렉터리가 없습니다: %s\n' "$SEARCH_ROOT" >&2
  exit 1
fi

byte_len() {
  LC_ALL=C printf '%s' "$1" | wc -c | tr -d '[:space:]'
}

make_short_name() {
  local name="$1" stem ext suffix candidate limit i ch bytes

  if [[ "$name" == *.* && "$name" != .* ]]; then
    stem=${name%.*}
    ext=.${name##*.}
  else
    stem=$name
    ext=
  fi

  suffix="-$(printf "%s" "$name" | { command -v shasum >/dev/null && shasum -a 256 || sha256sum; } | cut -c1-10)"
  limit=$((MAX_BYTES - $(byte_len "$suffix") - $(byte_len "$ext")))

  if [ "$limit" -lt 1 ]; then
    printf '오류: 확장자와 해시 접미사가 너무 깁니다: %s\n' "$name" >&2
    return 1
  fi

  candidate=
  i=0
  while [ "$i" -lt "${#stem}" ]; do
    ch=${stem:i:1}
    bytes=$(byte_len "$candidate$ch")
    [ "$bytes" -le "$limit" ] || break
    candidate+=$ch
    i=$((i + 1))
  done

  printf '%s%s%s' "$candidate" "$suffix" "$ext"
}

find "$SEARCH_ROOT" -type f -name "$PATTERN" -print0 |
while IFS= read -r -d '' file; do
  dir=$(dirname "$file")
  base=$(basename "$file")
  bytes=$(byte_len "$base")

  [ "$bytes" -le "$MAX_BYTES" ] && continue

  new_base=$(make_short_name "$base") || exit 1
  target="$dir/$new_base"

  if [ -e "$target" ]; then
    printf '건너뜀(대상 파일 존재): %s\n' "$target" >&2
    continue
  fi

  printf '%4d -> %4d bytes\n  %s\n  %s\n' \
    "$bytes" "$(byte_len "$new_base")" "$file" "$target"

  if [ "$DRY_RUN" != "1" ]; then
    mv -- "$file" "$target"
  else
    printf '  (dry-run: 변경 안 함)\n'
  fi
done
