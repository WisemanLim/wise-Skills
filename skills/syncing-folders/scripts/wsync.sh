#!/usr/bin/env bash
# wsync.sh - Wise Sync: 증분 동기화 + 삭제분 .recycle 이동 (멀티 플랫폼)
# wise-Skills: `wise sync ...` 로 실행. exclude 목록은 사용자 파일(EXCL_FILE)에 저장 — 원본의 자기 수정 방식 대체
set -o pipefail

SELF="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/$(basename "${BASH_SOURCE[0]}")"
PROG="${WISE_PROG:-$(basename "$SELF")}"

# ====================== 기본 EXCLUDES (한 줄 1패턴) ======================
default_excludes() {
cat <<'WSYNC_EXCLUDES'
@eaDir
@tmp
.DS_Store
.AppleDouble
#recycle
.Spotlight-V100
.Trashes
.next
node_modules
.pnpm-store
dist
.omc
.gstack
.venv
.pytest_cache
.ruff_cache
.gradle
.idea
ipc
WSYNC_EXCLUDES
}
# =================================================================================================

# 사용자 목록 파일 — 있으면 위 기본값 대신 사용. --add/--del-exclude 는 이 파일만 고친다(설치된 스크립트는 수정하지 않음)
EXCL_FILE="${WISE_SYNC_EXCLUDES:-${XDG_CONFIG_HOME:-$HOME/.config}/wise-skills/wsync-excludes}"
excludes() { if [[ -f "$EXCL_FILE" ]]; then grep -v '^[[:space:]]*$' "$EXCL_FILE"; else default_excludes; fi; }
excl_list() { echo "# $( [[ -f "$EXCL_FILE" ]] && echo "$EXCL_FILE" || echo "기본값 (사용자 파일 없음: $EXCL_FILE)")"; excludes | nl -ba; }
excl_seed() { [[ -f "$EXCL_FILE" ]] && return 0; mkdir -p "$(dirname "$EXCL_FILE")" && default_excludes > "$EXCL_FILE"; }
excl_add() {
  local p; excl_seed || return 1
  for p in "$@"; do
    [[ -z "$p" ]] && continue
    if grep -Fxq -- "$p" <<< "$(excludes)"; then echo "이미 존재: $p"
    else printf '%s\n' "$p" >> "$EXCL_FILE" && echo "추가: $p"; fi
  done
}
excl_del() {
  local p tmp; excl_seed || return 1
  for p in "$@"; do
    if grep -Fxq -- "$p" <<< "$(excludes)"; then
      tmp=$(mktemp) && grep -Fxv -- "$p" "$EXCL_FILE" > "$tmp"; mv "$tmp" "$EXCL_FILE" && echo "삭제: $p"
    else echo "없음: $p"; fi
  done
}
excl_load() {
  EXCL_ARGS=(); local line
  while IFS= read -r line; do
    [[ -n "$line" ]] && EXCL_ARGS+=("--exclude=$line")
  done < <(excludes)
}

usage() {
cat <<EOF
$PROG (Wise Sync) - 증분 동기화 + 삭제분 .recycle 이동 (멀티 플랫폼)

사용법:
  $PROG [--sudo] [--no-recycle] [--detail] [SRC...] [DST] [rsync 옵션...]
  $PROG --list-excludes
  $PROG --add-exclude PATTERN [PATTERN...]
  $PROG --del-exclude PATTERN [PATTERN...]
  $PROG --help

설명:
  SRC/DST       비-옵션 인자 중 마지막이 DST, 나머지는 SRC (여러 개 가능, 글롭 허용).
                생략하면 실행 후 입력받습니다.
  끝 '/' 규칙   SRC 가 'dir/' 이면 dir 의 내용만, 'dir' 이면 DST/dir/ 를 만들어 복사.
  --sudo        root 권한으로 자동 재실행 (sudo $PROG ... 직접 실행도 가능).
  --no-recycle  삭제/이동 처리(1단계) 생략. 원본에 없는 target 파일도 그대로 둠(.recycle 미생성).
  --detail      상세 출력(진행률, 파일별 로그, 환경 정보, 상세 요약). 기본은 에러+한 줄 요약만.
  rsync 옵션    '-'로 시작하는 인자는 rsync로 전달 (생략 시 -a).
                (-h 는 rsync 옵션과 충돌하므로 도움말은 --help 사용)
  exclude 목록  \$WISE_SYNC_EXCLUDES 또는 ~/.config/wise-skills/wsync-excludes (없으면 내장 기본값).

예시:
  $PROG /data/ /mnt/backup -aH                 # data 의 내용만 backup 으로 (최소 출력)
  $PROG --detail /data/ /mnt/backup -aH        # 진행 상황 상세 모니터링
  $PROG ~/.claude ./a/ -a                      # ./a/.claude/ 생성 후 복사
  $PROG ~/Developer/wise-* ./Developer/ -a     # wise-a, wise-b ... 디렉터리째 복사
  $PROG --sudo /etc /backup/ -a -n             # root 권한 dry-run
  $PROG --no-recycle /data/ /backup/ -a        # 추가/수정만 반영, target 파일은 보존
  $PROG user@host:/data /backup -a -e "ssh -p 2222"
  $PROG                                        # 경로를 대화식 입력
  $PROG --add-exclude '*.log' build            # exclude 추가 (따옴표 필수)
  $PROG --del-exclude dist                     # exclude 삭제
  $PROG --list-excludes                        # 현재 목록 확인

동작:
  1단계: 삭제/이동분 -> DST/.recycle (동일 디렉터리 구조)  (--no-recycle 시 생략)
  2단계: 추가/수정분만 증분 반영
  완료 후 신규/수정/삭제 건수와 소요 시간 요약 출력
EOF
}

# ---------- 서브커맨드 ----------
case "${1:-}" in
  --help|help)      usage; exit 0 ;;
  --list-excludes)  excl_list; exit 0 ;;
  --add-exclude)    shift; [[ $# -eq 0 ]] && { usage; exit 1; }; excl_add "$@"; exit 0 ;;
  --del-exclude)    shift; [[ $# -eq 0 ]] && { usage; exit 1; }; excl_del "$@"; exit 0 ;;
esac

# ---------- sudo 처리 ----------
WANT_SUDO=0; ARGS=()
for a in "$@"; do
  if [[ "$a" == "--sudo" ]]; then WANT_SUDO=1; else ARGS+=("$a"); fi
done
if [[ $WANT_SUDO -eq 1 && $EUID -ne 0 ]]; then
  command -v sudo >/dev/null || { echo "sudo 를 찾을 수 없습니다." >&2; exit 1; }
  [[ " ${ARGS[*]} " == *" --detail "* ]] && echo "[sudo] root 권한으로 재실행합니다."
  exec sudo env "PATH=$PATH" "WISE_SYNC_EXCLUDES=$EXCL_FILE" bash "$SELF" "${ARGS[@]}"
fi
set -- "${ARGS[@]}"

# sudo 환경에서 원래 사용자의 HOME
REAL_HOME="$HOME"
if [[ $EUID -eq 0 && -n "${SUDO_USER:-}" ]]; then
  REAL_HOME="$(eval echo "~$SUDO_USER")"
fi
# shellcheck disable=SC2088  # literal "~" argument is matched on purpose
expand_tilde() { case "$1" in "~") echo "$REAL_HOME";; "~/"*) echo "$REAL_HOME/${1#\~/}";; *) echo "$1";; esac; }

# ---------- 인자 파싱 ----------
# 값을 따로 받는 rsync 옵션 (다음 인자를 값으로 취급)
VAL_OPTS=" -e -f -T --rsh --exclude --include --filter --exclude-from --include-from --rsync-path --port --bwlimit --timeout --chmod --chown --usermap --groupmap --compare-dest --link-dest --copy-dest --temp-dir --log-file --partial-dir --iconv --max-size --min-size --files-from --password-file --suffix "
POS=(); USER_OPTS=(); END_OPTS=0; NO_RECYCLE=0; VERBOSE=0
while [[ $# -gt 0 ]]; do
  a="$1"; shift
  if [[ $END_OPTS -eq 0 && "$a" == "--" ]]; then END_OPTS=1
  elif [[ $END_OPTS -eq 0 && "$a" == "--no-recycle" ]]; then NO_RECYCLE=1
  elif [[ $END_OPTS -eq 0 && "$a" == "--detail" ]]; then VERBOSE=1
  elif [[ $END_OPTS -eq 0 && "$a" == -* ]]; then
    USER_OPTS+=("$a")
    if [[ "$VAL_OPTS" == *" $a "* && $# -gt 0 ]]; then USER_OPTS+=("$1"); shift; fi
  else POS+=("$a"); fi
done
[[ ${#USER_OPTS[@]} -eq 0 ]] && USER_OPTS=(-a)

SRCS=(); DST=""
if   [[ ${#POS[@]} -ge 2 ]]; then
  DST="${POS[${#POS[@]}-1]}"; SRCS=("${POS[@]:0:${#POS[@]}-1}")
elif [[ ${#POS[@]} -eq 1 ]]; then SRCS=("${POS[0]}")
fi

say() { [[ $VERBOSE -eq 1 ]] && echo "$@"; return 0; }
ask() { local r; read -r -p "$1 [y/N] " r; [[ "$r" =~ ^[Yy]$ ]]; }

# ---------- OS 감지 / 설치 ----------
detect_os() {
  case "$(uname -s)" in
    Darwin) OS=mac ;;
    Linux)  grep -qi microsoft /proc/version 2>/dev/null && OS=wsl || OS=linux ;;
    MINGW*|MSYS*|CYGWIN*) OS=windows ;;
    *) OS=unknown ;;
  esac
}
brew_bin() {
  command -v brew 2>/dev/null && return
  local b; for b in /opt/homebrew/bin/brew /usr/local/bin/brew; do [[ -x "$b" ]] && { echo "$b"; return; }; done
}
install_rsync() {
  local SUDO=""; [[ $EUID -ne 0 ]] && command -v sudo >/dev/null && SUDO=sudo
  case "$OS" in
    mac)
      local B; B="$(brew_bin)"
      [[ -z "$B" ]] && { echo "Homebrew 필요: https://brew.sh" >&2; return 1; }
      if [[ $EUID -eq 0 ]]; then
        [[ -z "${SUDO_USER:-}" ]] && { echo "root 로는 brew 실행 불가. 일반 사용자로 먼저 'brew install rsync' 하세요." >&2; return 1; }
        sudo -u "$SUDO_USER" -H "$B" install rsync
      else "$B" install rsync; fi ;;
    linux|wsl)
      if   command -v apt-get >/dev/null; then $SUDO apt-get update && $SUDO apt-get install -y rsync
      elif command -v dnf     >/dev/null; then $SUDO dnf install -y rsync
      elif command -v yum     >/dev/null; then $SUDO yum install -y rsync
      elif command -v zypper  >/dev/null; then $SUDO zypper install -y rsync
      elif command -v pacman  >/dev/null; then $SUDO pacman -S --noconfirm rsync
      elif command -v apk     >/dev/null; then $SUDO apk add rsync
      else echo "지원되는 패키지 매니저 없음" >&2; return 1; fi ;;
    windows)
      if command -v pacman >/dev/null; then pacman -S --noconfirm rsync
      else echo "MSYS2(pacman) 또는 WSL 사용 권장." >&2; return 1; fi ;;
    *) echo "미지원 OS" >&2; return 1 ;;
  esac
}
flavor() {
  command -v rsync >/dev/null || { echo none; return; }
  local v; v=$(rsync --version 2>&1 | head -2)
  if   grep -qi openrsync <<<"$v"; then echo openrsync
  elif grep -Eq 'version (3|4)\.' <<<"$v"; then echo gnu
  else echo old; fi
}

detect_os
# Homebrew rsync 우선 (sudo 의 secure_path 로 빠지는 경우 대비)
for d in /opt/homebrew/bin /usr/local/bin; do
  [[ -x "$d/rsync" ]] && PATH="$d:$PATH"
done
export PATH
say "[OS] $OS (uid=$EUID)"
FL=$(flavor)
if [[ "$FL" == none ]]; then
  ask "rsync가 설치되어 있지 않습니다. 설치할까요?" || { echo "중단" >&2; exit 1; }
  install_rsync || exit 1; hash -r; FL=$(flavor)
elif [[ "$FL" == openrsync || "$FL" == old ]]; then
  echo "[경고] $FL 감지: --info=progress2 미지원, --delete+--backup(.recycle) 동작 불안정." >&2
  if [[ "$OS" == mac ]] && ask "Homebrew rsync 3.x를 설치할까요?"; then
    if install_rsync; then
      hash -r; B="$(brew_bin)"; [[ -n "$B" ]] && PATH="$(dirname "$B"):$PATH"; export PATH
      FL=$(flavor)
    fi
  fi
  [[ "$FL" != gnu ]] && { ask ".recycle 기능이 동작하지 않을 수 있습니다. 계속할까요?" || exit 1; }
fi
say "[rsync] $(command -v rsync) ($FL)"

# ---------- Source/Target ----------
if [[ ${#SRCS[@]} -eq 0 ]]; then
  read -r -p "Source 경로(끝 '/' 유무가 동작을 결정): " s; SRCS=("$s")
fi
[[ -z "$DST" ]] && read -r -p "Target 경로: " DST
[[ -z "${SRCS[0]}" || -z "$DST" ]] && { echo "Source/Target 필요" >&2; exit 1; }

for i in "${!SRCS[@]}"; do SRCS[$i]="$(expand_tilde "${SRCS[$i]}")"; done
DST="$(expand_tilde "$DST")"
[[ "$DST" != "/" ]] && DST="${DST%/}"

for s in "${SRCS[@]}"; do
  if [[ "$s" != *:* && ! -e "$s" ]]; then echo "Source 없음: $s" >&2; exit 1; fi
  if [[ "$s" == */ ]]; then say "[SRC] $s  -> 내용만 복사 -> $DST/"
  else say "[SRC] $s  -> 디렉터리째 복사 -> $DST/$(basename "$s")/"; fi
done
if [[ "$DST" != *:* ]]; then
  if [[ $NO_RECYCLE -eq 1 ]]; then mkdir -p "$DST" || exit 1
  else mkdir -p "$DST/.recycle" || exit 1; fi
fi

# ---------- 옵션 구성 ----------
# 상세: 진행률 표시. 최소: 진행률 없이 통계/변경 목록만 내부 로그로 수집(요약 계산용)
if [[ $VERBOSE -eq 1 ]]; then
  # shellcheck disable=SC2054  # comma list is one rsync argument
  if [[ "$FL" == gnu ]]; then MON=(--info=progress2,stats2 --out-format='%i %n%L' -h)
  else MON=(--progress --stats --out-format='%i %n%L'); fi
else
  if [[ "$FL" == gnu ]]; then MON=(--info=stats2 --out-format='%i %n%L')
  else MON=(--stats --out-format='%i %n%L'); fi
fi
excl_load
COMMON=("${USER_OPTS[@]}" --exclude='/.recycle/' "${EXCL_ARGS[@]}" "${MON[@]}")

LOG1=$(mktemp); LOG2=$(mktemp); ERR=$(mktemp)
trap 'rm -f "$LOG1" "$LOG2" "$ERR"' EXIT

# run_rsync LOGFILE args... -> RC 에 종료코드 저장
run_rsync() {
  local log="$1"; shift
  if [[ $VERBOSE -eq 1 ]]; then
    rsync "$@" 2>&1 | tee "$log"; RC=${PIPESTATUS[0]}
  else
    rsync "$@" >"$log" 2> >(tee -a "$ERR" >&2); RC=$?
    sleep 0.1   # process substitution(tee) 종료 대기
  fi
}

START=$(date +%s)

if [[ $NO_RECYCLE -eq 1 ]]; then
  say "== 1단계: 건너뜀 (--no-recycle: target 파일 삭제/이동 안 함) =="
  RC1=0
else
  say "== 1단계: 삭제/이동분 -> $DST/.recycle =="
  run_rsync "$LOG1" "${COMMON[@]}" --delete --backup --backup-dir="$DST/.recycle" \
        --existing --ignore-existing "${SRCS[@]}" "$DST/"
  RC1=$RC
fi

say "== 2단계: 추가/수정분 증분 반영 =="
run_rsync "$LOG2" "${COMMON[@]}" "${SRCS[@]}" "$DST/"
RC2=$RC

# ---------- 요약 ----------
END=$(date +%s)
NEW=$(grep -Ec '^[<>]f\+{9}' "$LOG2")
UPD=$(grep -E '^[<>]f' "$LOG2" | grep -Evc '^[<>]f\+{9}')
NDIR=$(grep -Ec '^cd\+{9}' "$LOG2")
DEL=$(grep -Eci 'deleting|backed up' "$LOG1")
BYTES=$(grep -i 'total transferred file size' "$LOG2" | tail -1)

if [[ $VERBOSE -eq 1 ]]; then
  echo; echo "================ 동기화 요약 ================"
  printf "신규 파일 : %s\n수정 파일 : %s\n신규 디렉터리: %s\n" "$NEW" "$UPD" "$NDIR"
  if [[ $NO_RECYCLE -eq 1 ]]; then echo ".recycle 이동(삭제): 건너뜀 (--no-recycle)"
  else printf ".recycle 이동(삭제): %s\n" "$DEL"; fi
  [[ -n "$BYTES" ]] && echo "$BYTES"
  printf "소요 시간 : %ss\n종료코드  : 1단계=%s, 2단계=%s\n" "$((END-START))" "$RC1" "$RC2"
  [[ $NO_RECYCLE -eq 0 ]] && echo "Recycle  : $DST/.recycle"
else
  if [[ $NO_RECYCLE -eq 1 ]]; then DELTXT="삭제처리 생략"; else DELTXT="recycle $DEL"; fi
  echo "[wsync] 신규 $NEW, 수정 $UPD, 디렉터리 $NDIR, $DELTXT | $((END-START))s | rc=$RC1/$RC2"
fi

if [[ $RC1 -ne 0 || $RC2 -ne 0 ]]; then
  echo "[오류] rsync 실패 (1단계=$RC1, 2단계=$RC2). 상세 확인은 --detail 로 재실행하세요." >&2
fi
exit $(( RC1 > RC2 ? RC1 : RC2 ))