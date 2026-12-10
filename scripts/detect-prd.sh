#!/usr/bin/env bash
# SessionStart 훅 (Claude Code 플러그인 · 설치기 --hooks 로 Cursor 에도 등록 가능)
#   PRD.md 가 있으면 다음 단계를 1줄 안내(없으면 침묵). 스캐폴딩 흔적(Makefile/compose)이 있으면 침묵.
#   출력은 stdout → 에이전트 컨텍스트에 추가된다. 조용하게 동작한다.
set -euo pipefail
dir="${CLAUDE_PROJECT_DIR:-${CURSOR_PROJECT_DIR:-$PWD}}"

if [[ -f "${dir}/Makefile" || -f "${dir}/docker-compose.yml" ]]; then exit 0; fi

prd=""
for c in "PRD.md" "prd.md" "docs/PRD.md" "docs/prd.md"; do
  if [[ -f "${dir}/${c}" ]]; then prd="${c}"; break; fi
done

# 범용 스킬 세트이므로 PRD 가 없는 디렉토리에서는 아무것도 출력하지 않는다.
[[ -z "${prd}" ]] && exit 0
echo "[wise-skills] '${prd}' 감지 / detected → recommending-tech-stack(스택·DB 추천) → scaffolding-services(docker compose local/prod) → implementing-prd-epics."
exit 0
