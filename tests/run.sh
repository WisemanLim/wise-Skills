#!/usr/bin/env bash
# wise-Skills test harness — skill metadata · syntax · installer parity · install/legacy-cleanup/uninstall · bin link · wise CLI · report kit smoke build
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
pass() { printf 'PASS %s\n' "$1"; }
fail() { printf 'FAIL %s\n' "$1"; exit 1; }

python3 tests/validate_skills.py >/dev/null && pass "skill frontmatter + bundled file references" || fail "skill frontmatter + bundled file references"
bash -n install.sh bin/wise && for f in skills/*/scripts/*.sh; do bash -n "$f"; done && pass "bash syntax" || fail "bash syntax"
if command -v shellcheck >/dev/null; then shellcheck -S warning install.sh bin/wise skills/writing-analysis-reports/scripts/*.sh skills/syncing-folders/scripts/*.sh skills/shortening-filenames/scripts/*.sh skills/*/scripts/wise && pass "shellcheck" || fail "shellcheck"; fi
node --check bin/wise-skills.mjs && pass "node syntax" || fail "node syntax"
python3 -c "import ast,sys; [ast.parse(open(f, encoding='utf-8').read(), f) for f in sys.argv[1:]]" \
  skills/*/scripts/*.py skills/*/templates/*/*.py skills/*/templates/*/ui/*.py skills/*/templates/*/ui/pptx/*.py tests/*.py && pass "python syntax" || fail "python syntax"
K=skills/writing-analysis-reports/scripts
diff -r "$K" skills/writing-prd-documents/scripts >/dev/null && diff -r "$K" skills/summarizing-oss-repos/scripts >/dev/null && cmp -s "$K/docx2pdf.sh" skills/converting-to-pdf/scripts/docx2pdf.sh \
  && for w in skills/*/scripts/wise; do cmp -s bin/wise "$w" || exit 1; done && pass "shared copies identical (report kit ×3 · docx2pdf · wise)" || fail "shared copies identical (report kit ×3 · docx2pdf · wise)"
python3 -B tests/test_history.py && pass "session export adapters, incremental preservation, hooks and locking" || fail "session export adapters, incremental preservation, hooks and locking"
python3 -B tests/test_tools.py && pass "wise file operations and PDF argument forwarding" || fail "wise file operations and PDF argument forwarding"
python3 -B tests/test_hosts.py && pass "14 client installer routes (user/project) and bundled adapter" || fail "14 client installer routes (user/project) and bundled adapter"
python3 -B tests/test_new_skills.py && pass "token report · wise sync/shorten · media prep (no-venv parts)" || fail "token report · wise sync/shorten · media prep (no-venv parts)"

H="$(mktemp -d)"; trap 'rm -rf "$H"' EXIT
mkdir -p "$H/.claude" "$H/.codex"
for sc in user project; do
  diff <(HOME=$H ./install.sh --client all --scope $sc --dry-run 2>/dev/null | grep -E '^  /') \
       <(HOME=$H node bin/wise-skills.mjs install --client all --scope $sc --dry-run 2>/dev/null | grep -E '^  /') && pass "install.sh ⇔ npx destination parity ($sc)" || fail "install.sh ⇔ npx destination parity ($sc)"
done
n=$(ls skills | wc -l | tr -d ' ')
# legacy v0.1 folder installed by us (marker) must be removed; a same-named folder without marker must stay
mkdir -p "$H/.agents/skills/analysis-source" "$H/.agents/skills/ref-sh"
touch "$H/.agents/skills/analysis-source/.wise-skills" "$H/.agents/skills/ref-sh/SKILL.md"
HOME=$H ./install.sh --client claude-code,codex,antigravity --bin-dir "$H/bin" -y >/dev/null 2>&1
for d in "$H/.claude/skills" "$H/.gemini/config/skills"; do [ "$(ls "$d" | wc -l | tr -d ' ')" = "$n" ]; done && pass "install.sh install ($n skills)" || fail "install.sh install ($n skills)"
[ ! -e "$H/.agents/skills/analysis-source" ] && [ -f "$H/.agents/skills/ref-sh/SKILL.md" ] && pass "legacy cleanup removes only marker folders" || fail "legacy cleanup removes only marker folders"
[ "$("$H/bin/wise" version)" = "$(tr -d ' \n' < VERSION)" ] && pass "--bin-dir links wise CLI" || fail "--bin-dir links wise CLI"
HOME=$H ./install.sh --client claude-code,codex,antigravity --bin-dir "$H/bin" --uninstall -y >/dev/null 2>&1
[ "$(ls "$H/.agents/skills")" = "ref-sh" ] && [ -z "$(ls "$H/.claude/skills")" ] && [ ! -e "$H/bin/wise" ] && pass "install.sh uninstall (+ bin link) keeps foreign folders" || fail "install.sh uninstall (+ bin link) keeps foreign folders"
mkdir -p "$H/.agents/skills/wise-report-kit" && touch "$H/.agents/skills/wise-report-kit/.wise-skills"
HOME=$H node bin/wise-skills.mjs install --client codex --skills syncing-folders,converting-to-pdf --bin-dir "$H/bin2" -y >/dev/null 2>&1
[ -f "$H/.agents/skills/syncing-folders/scripts/wise" ] && [ ! -e "$H/.agents/skills/archiving-files" ] && [ ! -e "$H/.agents/skills/wise-report-kit" ] && [ -x "$H/bin2/wise" ] && pass "npx install (skill subset · legacy cleanup · bin link)" || fail "npx install (skill subset · legacy cleanup · bin link)"
HOME=$H node bin/wise-skills.mjs zip "$H/zips" >/dev/null && unzip -tq "$H/zips/writing-prd-documents.zip" >/dev/null && pass "Claude Desktop zip integrity" || fail "Claude Desktop zip integrity"

# output-folder rule (repos · deep · prd): default = working dir (<root>); --out-dir wins; report lookup by name in <root>
O="$H/outrule"; mkdir -p "$O/with/Miscellaneous-Data" "$O/without"
od() { python3 skills/writing-prd-documents/scripts/out_dir.py "$@"; }
[ "$(od deep --root "$O/with")" = "$O/with" ] && [ "$(od prd --root "$O/without")" = "$O/without" ] \
  && [ "$(cd "$O/without" && python3 "$OLDPWD/skills/writing-prd-documents/scripts/out_dir.py" deep)" = "$(cd "$O/without" && pwd -P)" ] \
  && [ "$(od prd --root "$O/without" --out-dir x/y)" = "$O/without/x/y" ] && pass "out_dir rule (default cwd · --out-dir)" || fail "out_dir rule (default cwd · --out-dir)"
echo r > "$O/without/Rep.pdf"
python3 skills/writing-prd-documents/scripts/prd_intake.py Rep --root "$O/without" --assets "$O/a1" --no-fetch >/dev/null
grep -q '"type": "report"' "$O/a1/research/inputs.json" && pass "prd report lookup by name (<root>)" || fail "prd report lookup by name (<root>)"

# assets pruning: keep code/research/inputs · drop venv/cache/clone/figures · requirements.txt + ASSETS.md · idempotent · refuse without final docx
P="$H/prune"; A="$P/Rep_assets"; mkdir -p "$A/.venv/lib" "$A/__pycache__" "$A/clone/.git" "$A/research" "$A/inputs" "$A/sample/out" "$P/Bare_assets"
echo x > "$A/.venv/lib/big"; echo x > "$A/__pycache__/a.pyc"; echo x > "$A/clone/a.py"; echo x > "$A/fig_a.png"; echo x > "$A/reel.mp4"; echo x > "$A/run.log"
echo 'print(1)' > "$A/build_report.py"; echo '# r1' > "$A/research/r1_x.md"; echo x > "$A/inputs/IN-01.png"; echo '{}' > "$A/sample/out/r.json"; echo d > "$P/Rep.docx"
pr() { python3 skills/writing-prd-documents/scripts/prune_assets.py "$@"; }
pr "$A" >/dev/null && [ -f "$A/build_report.py" ] && [ -f "$A/research/r1_x.md" ] && [ -f "$A/inputs/IN-01.png" ] && [ -f "$A/sample/out/r.json" ] \
  && [ ! -e "$A/.venv" ] && [ ! -e "$A/__pycache__" ] && [ ! -e "$A/clone" ] && [ ! -e "$A/fig_a.png" ] && [ ! -e "$A/reel.mp4" ] && [ ! -e "$A/run.log" ] \
  && grep -q python-docx "$A/requirements.txt" && grep -q '재빌드' "$A/ASSETS.md" && pr "$A" | grep -q 'nothing to prune' && grep -q 'fig_a.png' "$A/ASSETS.md" \
  && ! pr "$P/Bare_assets" >/dev/null 2>&1 && ! pr "$P" >/dev/null 2>&1 && pass "prune_assets (keep · drop · requirements/ASSETS.md · idempotent · refusal)" || fail "prune_assets (keep · drop · requirements/ASSETS.md · idempotent · refusal)"

W=bin/wise
[ "$($W version)" = "$(tr -d ' \n' < VERSION)" ] && $W list >/dev/null && $W help clean >/dev/null && ! $W nope >/dev/null 2>&1 && pass "wise CLI dispatch" || fail "wise CLI dispatch"

PY="${WS_TEST_PY:-}"
if [ -z "$PY" ]; then PY="$(bash skills/writing-prd-documents/scripts/setup_env.sh "$H/venv" | tail -1)"; fi
"$PY" tests/smoke_kit.py >/dev/null && pass "kit smoke build (docx/pptx/pdf + check_report)" || fail "kit smoke build (docx/pptx/pdf + check_report)"
"$PY" tests/smoke_deep.py >/dev/null && pass "deep build (--out-dir · default cwd · md/site input without image · missing block)" || fail "deep build (--out-dir · default cwd · md/site input without image · missing block)"
python3 tests/smoke_research.py >/dev/null && pass "research depth gate (shallow → FAIL · rich → PASS · --unit · sample/no-sample · missing unit)" || fail "research depth gate (shallow → FAIL · rich → PASS · --unit · sample/no-sample · missing unit)"
"$PY" tests/smoke_prd.py >/dev/null && pass "prd smoke (multi-input intake · RQ trace · gates pass/fail)" || fail "prd smoke (multi-input intake · RQ trace · gates pass/fail)"
"$PY" tests/smoke_ui.py >/dev/null && pass "UI design smoke (standard builder · form check · builder/marker enforcement · FR gate)" || fail "UI design smoke (standard builder · form check · builder/marker enforcement · FR gate)"
"$PY" -B tests/test_new_skills.py CareerDocs >/dev/null 2>&1 && pass "career docs build (docx/pptx + no-number lint)" || fail "career docs build (docx/pptx + no-number lint)"
bash tests/test_scaffold.sh >/dev/null && pass "dev scaffold matrix (profiles × DB)" || fail "dev scaffold matrix (profiles × DB)"
bash tests/test_extract.sh >/dev/null && pass "dev PRD multi-document extract" || fail "dev PRD multi-document extract"
python3 scripts/build_docs.py --check >/dev/null && pass "docs catalog covers every skill" || fail "docs catalog covers every skill"
echo "ALL TESTS PASSED"
