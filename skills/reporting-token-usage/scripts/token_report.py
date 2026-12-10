#!/usr/bin/env python3
"""reporting-token-usage — 작업 디렉토리 기준 전체 세션 토큰 사용량 보고서 (읽기 전용, 표준 라이브러리만).

원본: Claude Code  ${CLAUDE_CONFIG_DIR:-~/.claude}/projects/**.jsonl (서브에이전트 포함)
      Codex        ${CODEX_HOME:-~/.codex}/{sessions,archived_sessions}/**.jsonl
      Gemini CLI   ${GEMINI_CLI_HOME:-~}/.gemini/tmp/<sha256(root)>/chats/*.json(l)
범위: cwd 가 --root(기본 현재 디렉토리) 이하인 모든 세션 · 모든 모델 응답(중복 제거).
분류: 모듈(경로 1단계) · 기능(경로 2단계) · 작업 유형(요청문 규칙) · 작업 단계(도구 호출 성격) · 일·세션·요청.
      --rules rules.json 으로 경로/요청문 → 모듈·기능·작업 유형 규칙을 덧씌운다(에이전트가 코드 분석 후 작성).
출력: <out>/TOKEN-REPORT.md (+ --json 시 TOKEN-REPORT.json). 대화 원문은 요청 요약(앞 80자)만 싣는다(--no-prompts 로 생략).

사용: token_report.py [--root DIR] [--out DIR] [--rules rules.json] [--since YYYY-MM-DD] [--until YYYY-MM-DD]
                      [--current-session ID] [--alias OLD_ROOT ...] [--tz-hours 9] [--top 40] [--json] [--no-prompts]
"""
import argparse, collections, glob, hashlib, json, os, re, sys
from datetime import datetime, timedelta, timezone

F = ("input", "cache_read", "cache_write", "uncached", "output", "reasoning", "total")
WORK_RULES = [  # (유형, 정규식) — 위에서부터 첫 일치. 요청문(사용자 메시지) 기준
    ("토큰 측정·보고", r"토큰|token.?report|사용량"),
    ("기존 모듈 분석", r"분석|파악|구조|살펴|이해|analy[sz]e|review the code|explain"),
    ("기능 전환·이관", r"전환|이관|마이그레이션|migrat|convert|port(ing)?\b|옮겨|재구성"),
    ("오류 수정·안정화", r"오류|에러|버그|수정해|고쳐|안 ?됨|안 ?돼|실패|fix|bug|error|crash|broken|fail"),
    ("UI·화면", r"화면|UI|UX|디자인|레이아웃|css|스타일|페이지|컴포넌트|screen|layout|design"),
    ("시험·검증", r"테스트|시험|검증|test|verify|e2e|qa\b"),
    ("빌드·배포·환경", r"배포|빌드|패키징|도커|docker|compose|deploy|release|build|install|설치|환경"),
    ("문서·보고서", r"문서|보고서|README|docs?\b|가이드|guide|정리해|report|pdf|docx|pptx"),
    ("리뷰·품질", r"리뷰|review|리팩터|refactor|개선|최적화|optimi[sz]"),
    ("조사·설계·계획", r"조사|검토|설계|계획|비교|research|plan|design doc|아키텍처"),
    ("신규 개발", r"구현|개발|추가|만들|생성|작성|implement|add|create|build me|new feature"),
]
CONTINUE = re.compile(r"^\s*(계속|진행|ㅇㅇ|네|예|응|좋아|ok|okay|go|continue|yes|y|proceed)\W*$", re.I)
PHASES = [("구현·수정", re.compile(r"^(Edit|Write|MultiEdit|NotebookEdit|apply_patch|write_file|replace|edit)$", re.I)),
          ("조사·소스 확인", re.compile(r"^(Read|Grep|Glob|LS|read_file|list_directory|glob|search_file_content|WebFetch|WebSearch|web_fetch|google_web_search)$", re.I)),
          ("화면·브라우저 검증", re.compile(r"(chrome|browser|playwright|devtools|cua|screenshot)", re.I)),
          ("하위 에이전트", re.compile(r"^(Task|Agent)$"))]
CMD_PHASE = [("시험·검증", re.compile(r"\b(pytest|go test|cargo test|vitest|jest|playwright|npm (run )?test|pnpm (run )?test|make (test|check|e2e)|unittest|tox|bun test)\b")),
             ("빌드·배포", re.compile(r"\b(docker|compose|make (build|up|deploy|release|install)|npm (install|ci|run build)|pnpm (build|install)|cargo build|go build|pip install|uv (sync|pip)|gradle|xcodebuild|helm|kubectl)\b")),
             ("버전 관리", re.compile(r"\bgit (commit|push|tag|merge|rebase|checkout|switch|add)\b"))]
ABS = re.compile(r"(/[^\s\"'`\\,;:()\[\]<>|{}*?$]+)")


def nfc(s):
    import unicodedata
    return unicodedata.normalize("NFC", s or "")


def inside(p, roots):
    p = nfc(os.path.normpath(p)) if p else ""
    return any(p == r or p.startswith(r + os.sep) for r in roots)


def rel_of(path, roots):
    path = nfc(os.path.normpath(path))
    for r in roots:
        if path == r: return ""
        if path.startswith(r + os.sep): return path[len(r) + 1:]
    return None


def tz_day(ts, tzh):
    try:
        t = datetime.fromisoformat(ts.replace("Z", "+00:00")) + timedelta(hours=tzh)
        return t.strftime("%Y-%m-%d")
    except Exception:
        return "unknown"


def work_type(text, prev, rules):
    t = (text or "").strip()
    if not t or CONTINUE.match(t): return prev
    for rx, label in rules:
        if re.search(rx, t, re.I): return label
    for label, rx in WORK_RULES:
        if re.search(rx, t, re.I): return label
    return "기타·분류 미확인"


def phase_of(tools):
    """tools: [(name, text)] → 작업 단계 하나."""
    if not tools: return "응답만(도구 없음)"
    got = collections.Counter()
    for name, text in tools:
        hit = None
        if name.lower() in ("bash", "exec_command", "shell", "run_shell_command", "exec", "local_shell") or "exec_command" in text:
            for label, rx in CMD_PHASE:
                if rx.search(text): hit = label; break
            hit = hit or "명령 실행·확인"
        else:
            for label, rx in PHASES:
                if rx.search(name): hit = label; break
            if not hit and "*** " in text and ("Update File:" in text or "Add File:" in text): hit = "구현·수정"
        got[hit or "기타 도구"] += 1
    return got.most_common(1)[0][0]


# ------------------------------------------------------------------ 경로 → 모듈·기능
def classify_paths(paths, roots, mod_rules, prev):
    votes = collections.Counter()
    for p in paths:
        r = rel_of(p, roots)
        if r is None: continue
        hit = None
        for rx, mod, feat in mod_rules:
            if re.search(rx, r): hit = (mod, feat or mod); break
        if not hit:
            parts = [x for x in r.split(os.sep) if x]
            if not parts: continue
            if parts[0].startswith(".") and parts[0] not in (".github",): mod = "(설정·메타) " + parts[0]
            elif len(parts) == 1 and (os.path.splitext(parts[0])[1] == "" or os.path.isdir(p)): mod = parts[0]   # 하위 프로젝트 폴더 자체
            elif len(parts) == 1: mod = "(루트 파일)"
            else: mod = parts[0]
            feat = parts[1] if len(parts) > 2 else (os.path.splitext(parts[-1])[0] if len(parts) > 1 else parts[0])
            if len(parts) == 1 and mod == parts[0]: feat = "(모듈 전체)"
            hit = (mod, f"{mod}/{feat}" if mod != "(루트 파일)" else parts[0])
        votes[hit] += 1 if len(r.split(os.sep)) > 1 else 0.5   # 폴더만 언급(cd 등)은 구체 파일 경로보다 약하게
    if votes: return votes.most_common(1)[0][0], True
    return prev, False


def module_of_cwd(cwd, roots):
    r = rel_of(cwd, roots) or ""
    m = r.split(os.sep)[0] if r else ""
    return (m, m) if m else None


REL = re.compile(r"(?<![\w/.:-])((?:\./)?[A-Za-z0-9_@][\w.@-]*/[\w.@/-]+)")
BASE = re.compile(r"""(?:\bcd\s+|"workdir"\s*:\s*")([^\s"'&;|]+)""")


def paths_in(text, cwd=None):
    """절대 경로 + (cd/workdir/cwd 기준) 실제로 존재하는 상대 경로."""
    text = text or ""
    out = [m.rstrip(".") for m in ABS.findall(text)]
    bases = [b for b in BASE.findall(text) if os.path.isabs(b)] + ([cwd] if cwd else [])
    for m in REL.findall(text):
        if "//" in m or m.startswith(("http", "www.")): continue
        m = m[2:] if m.startswith("./") else m
        for b in bases:
            q = os.path.join(b, m.rstrip("."))
            if os.path.exists(q): out.append(q); break
    return out


# ------------------------------------------------------------------ 원본 읽기
def rec(**k):
    r = dict.fromkeys(F, 0); r.update(k); r["total"] = r["input"] + r["output"]; return r


def read_claude(home, roots, notes):
    base = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR", os.path.join(home, ".claude")), "projects")
    enc = [re.sub(r"[^A-Za-z0-9]", "-", r) for r in roots]
    dirs = [d for d in glob.glob(os.path.join(base, "*")) if any(os.path.basename(d).startswith(e) for e in enc)]
    files = [f for d in dirs for f in glob.glob(os.path.join(d, "**", "*.jsonl"), recursive=True)]
    notes.append(("Claude Code", base, len(files)))
    msgs, prompts = {}, []
    for f in files:
        sub = "/subagents/" in f
        with open(f, errors="ignore") as fh:
            for line in fh:
                if '"assistant"' not in line and '"user"' not in line: continue
                try: d = json.loads(line)
                except Exception: continue
                cwd = d.get("cwd")
                if not cwd or not inside(cwd, roots): continue
                sid = d.get("sessionId") or os.path.basename(f)[:-6]
                m = d.get("message") or {}
                if d.get("type") == "user" and not sub and not d.get("isMeta"):
                    c = m.get("content")
                    t = c if isinstance(c, str) else " ".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text") if isinstance(c, list) else ""
                    if t and not t.startswith("<"):
                        prompts.append(("claude", sid, d.get("timestamp", ""), t))
                    continue
                if d.get("type") != "assistant" or not m.get("id"): continue
                u = m.get("usage") or {}
                key = ("claude", m["id"], d.get("requestId", ""))
                e = msgs.setdefault(key, {"host": "Claude Code", "model": m.get("model") or "unknown", "session": sid, "sub": sub,
                                          "ts": d.get("timestamp", ""), "cwd": cwd, "tools": [], "paths": set(),
                                          "u": dict.fromkeys(("i", "cr", "cw", "o"), 0)})
                for k, src in (("i", "input_tokens"), ("cr", "cache_read_input_tokens"), ("cw", "cache_creation_input_tokens"), ("o", "output_tokens")):
                    v = u.get(src)
                    if isinstance(v, int): e["u"][k] = max(e["u"][k], v)
                for c in m.get("content") or []:
                    if isinstance(c, dict) and c.get("type") == "tool_use":
                        inp = c.get("input") or {}
                        txt = json.dumps(inp, ensure_ascii=False)
                        e["tools"].append((c.get("name", ""), txt))
                        for k in ("file_path", "path", "notebook_path"):
                            if isinstance(inp.get(k), str): e["paths"].add(inp[k] if os.path.isabs(inp[k]) else os.path.join(cwd, inp[k]))
                        e["paths"].update(paths_in(inp.get("command", "") if isinstance(inp.get("command"), str) else "", cwd))
    out = []
    for e in msgs.values():
        u = e.pop("u")
        if e["model"] == "<synthetic>" and not any(u.values()): continue
        out.append(rec(**e, input=u["i"] + u["cr"] + u["cw"], cache_read=u["cr"], cache_write=u["cw"], uncached=u["i"], output=u["o"], reasoning=0))
    return out, prompts


def read_codex(home, roots, notes):
    base = os.environ.get("CODEX_HOME", os.path.join(home, ".codex"))
    files = sorted(glob.glob(os.path.join(base, "sessions", "**", "*.jsonl"), recursive=True) +
                   glob.glob(os.path.join(base, "archived_sessions", "**", "*.jsonl"), recursive=True))
    notes.append(("Codex", base, len(files)))
    keys = [r.encode() for r in roots]
    out, prompts, seen = [], [], set()
    for f in files:
        try: raw = open(f, "rb").read()
        except OSError: continue
        if not any(k in raw for k in keys): continue
        sid, cwd, model, tools, paths = os.path.basename(f)[:-6], None, "unknown", [], set()
        compacted = False
        for line in raw.decode("utf-8", "ignore").splitlines():
            try: d = json.loads(line)
            except Exception: continue
            t, p = d.get("type"), d.get("payload") or {}
            if t == "session_meta": sid = p.get("id") or sid; cwd = p.get("cwd") or cwd
            elif t == "turn_context": cwd = p.get("cwd") or cwd; model = p.get("model") or model
            elif t == "compacted": compacted = True
            elif t == "response_item":
                pt = p.get("type")
                if pt == "message" and p.get("role") == "user" and cwd and inside(cwd, roots):
                    txt = "".join(c.get("text", "") for c in p.get("content") or [] if isinstance(c, dict))
                    if txt and not txt.lstrip().startswith(("<", "# AGENTS.md")): prompts.append(("codex", sid, d.get("timestamp", ""), txt))
                elif pt in ("function_call", "custom_tool_call", "local_shell_call"):
                    txt = p.get("arguments") or p.get("input") or json.dumps(p.get("action") or {}, ensure_ascii=False)
                    txt = txt if isinstance(txt, str) else json.dumps(txt, ensure_ascii=False)
                    tools.append((p.get("name", pt), txt)); paths.update(paths_in(txt, cwd))
                    for m in re.findall(r"\*\*\* (?:Update|Add|Delete) File: (\S+)", txt):
                        paths.add(m if os.path.isabs(m) else os.path.join(cwd or "", m))
            elif t == "token_usage_record":
                rid = p.get("response_id") or f"{sid}:{d.get('ordinal')}"
                u = p.get("usage") or {}
                if rid in seen or not cwd or not inside(cwd, roots):
                    tools, paths = [], set(); continue
                seen.add(rid)
                i, cr, cw = u.get("input_tokens", 0) or 0, u.get("cached_input_tokens", 0) or 0, u.get("cache_write_input_tokens", 0) or 0
                out.append(rec(host="Codex", model="compaction" if compacted else model, session=sid, sub=False, ts=d.get("timestamp", ""),
                               cwd=cwd, tools=tools, paths=paths, input=i, cache_read=cr, cache_write=cw,
                               uncached=max(i - cr - cw, 0), output=u.get("output_tokens", 0) or 0, reasoning=u.get("reasoning_output_tokens", 0) or 0))
                tools, paths, compacted = [], set(), False
    return out, prompts


def read_gemini(home, roots, notes):
    base = os.path.join(os.environ.get("GEMINI_CLI_HOME", home), ".gemini", "tmp")
    files = []
    for r in roots:
        h = hashlib.sha256(r.encode()).hexdigest()
        files += glob.glob(os.path.join(base, h, "chats", "**", "*.json*"), recursive=True)
    notes.append(("Gemini CLI", base, len(files)))
    out, prompts = [], []
    for f in files:
        try:
            txt = open(f, errors="ignore").read()
            docs = [json.loads(txt)] if f.endswith(".json") else [json.loads(l) for l in txt.splitlines() if l.strip()]
        except Exception:
            continue
        msgs = []
        for d in docs:
            msgs += d.get("messages", []) if isinstance(d, dict) and "messages" in d else [d]
        sid = os.path.basename(f).rsplit(".", 1)[0]
        for m in msgs:
            if not isinstance(m, dict): continue
            if m.get("type") == "user":
                c = m.get("content"); t = c if isinstance(c, str) else json.dumps(c, ensure_ascii=False)
                prompts.append(("gemini", sid, m.get("timestamp", ""), t)); continue
            tk = m.get("tokens")
            if m.get("type") != "gemini" or not isinstance(tk, dict): continue
            tools = [(c.get("name", ""), json.dumps(c.get("args") or {}, ensure_ascii=False)) for c in m.get("toolCalls") or [] if isinstance(c, dict)]
            paths = {p for _, t in tools for p in paths_in(t)}
            i, cr = (tk.get("input") or 0) + (tk.get("tool") or 0), tk.get("cached") or 0
            out.append(rec(host="Gemini CLI", model=m.get("model") or "unknown", session=sid, sub=False, ts=m.get("timestamp", ""),
                           cwd=roots[0], tools=tools, paths=paths, input=i, cache_read=cr, cache_write=0, uncached=max(i - cr, 0),
                           output=(tk.get("output") or 0) + (tk.get("thoughts") or 0), reasoning=tk.get("thoughts") or 0))
    return out, prompts


# ------------------------------------------------------------------ 보고서
def n(x): return f"{x:,}"
def pct(a, b): return f"{a / b * 100:.1f}%" if b else "—"


def agg(rows, keyf):
    d = collections.OrderedDict()
    for r in rows:
        k = keyf(r); a = d.setdefault(k, dict.fromkeys(F + ("calls",), 0))
        for f in F: a[f] += r[f]
        a["calls"] += 1
    return d


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=os.getcwd()); ap.add_argument("--out"); ap.add_argument("--rules")
    ap.add_argument("--alias", action="append", default=[], help="과거 경로(이동 전 위치)도 같은 작업으로 포함")
    ap.add_argument("--since"); ap.add_argument("--until"); ap.add_argument("--current-session")
    ap.add_argument("--tz-hours", type=float, default=9.0); ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--home", default=os.path.expanduser("~")); ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-prompts", action="store_true"); ap.add_argument("--name", default="TOKEN-REPORT")
    a = ap.parse_args()
    roots = [nfc(os.path.realpath(os.path.expanduser(x))) for x in [a.root] + a.alias]
    out_dir = os.path.abspath(os.path.expanduser(a.out or a.root)); os.makedirs(out_dir, exist_ok=True)
    rules = json.load(open(a.rules, encoding="utf-8")) if a.rules else {}
    mod_rules = [(x["match"], x["module"], x.get("feature")) for x in rules.get("modules", [])]
    wt_rules = [(x["match"], x["type"]) for x in rules.get("work_types", [])]

    notes, rows, prompts = [], [], []
    for fn in (read_claude, read_codex, read_gemini):
        r, p = fn(a.home, roots, notes); rows += r; prompts += p
    day = lambda ts: tz_day(ts, a.tz_hours)
    if a.since: rows = [r for r in rows if day(r["ts"]) >= a.since]; prompts = [p for p in prompts if day(p[2]) >= a.since]
    if a.until: rows = [r for r in rows if day(r["ts"]) <= a.until]; prompts = [p for p in prompts if day(p[2]) <= a.until]
    if not rows:
        sys.exit(f"사용 기록 없음: {roots[0]} (원본: " + ", ".join(f"{h} {c}개 파일" for h, _, c in notes) + ")")

    # 요청(작업 항목) 연결: 세션별 시간순으로 직전 사용자 요청에 귀속
    by_sess = collections.defaultdict(list)
    for host, sid, ts, t in prompts: by_sess[sid].append((ts, t))
    for v in by_sess.values(): v.sort()
    rows.sort(key=lambda r: (r["session"], r["ts"]))
    state = {}
    for r in rows:
        s = state.setdefault(r["session"], {"wt": "기타·분류 미확인", "item": None, "mf": None, "pi": -1})
        ps = by_sess.get(r["session"], [])
        while s["pi"] + 1 < len(ps) and ps[s["pi"] + 1][0] <= r["ts"]:
            s["pi"] += 1; t = ps[s["pi"]][1]
            s["wt"] = work_type(t, s["wt"], wt_rules)
            if not CONTINUE.match(t.strip()): s["item"] = (r["session"], ps[s["pi"]][0], " ".join(t.split())[:80])
        mf, seen = classify_paths(r["paths"], roots, mod_rules, s["mf"])
        mod, feat = mf or (None, None)
        if seen: s["mf"] = (mod, feat)
        elif not s["mf"]: (mod, feat) = s["mf"] = module_of_cwd(r["cwd"], roots) or ("(경로 미관측)", "(경로 미관측)")
        r.update(module=mod, feature=feat, work=s["wt"], item=s["item"] or (r["session"], "", "(요청 미관측)"),
                 phase="컨텍스트 압축" if r["model"] == "compaction" else phase_of(r["tools"]), day=day(r["ts"]))

    T = agg(rows, lambda r: "all")["all"]; tot = T["total"]
    L = []; w = L.append
    cols = "| 호출 | 입력 합계 | 캐시 읽기 | 캐시 쓰기 | 비캐시 입력 | 출력 | 추론 | 합계 | 비중 |"
    sep = "|---:|---:|---:|---:|---:|---:|---:|---:|---:|"

    def table(title_cols, d, limit=None, base=tot):
        w("| " + " | ".join(title_cols) + " " + cols); w("|" + "---|" * len(title_cols) + sep[1:])
        items = sorted(d.items(), key=lambda kv: -kv[1]["total"])
        for k, v in items[:limit]:
            k = k if isinstance(k, tuple) else (k,)
            w("| " + " | ".join(str(x) for x in k) + f" | {n(v['calls'])} | {n(v['input'])} | {n(v['cache_read'])} | {n(v['cache_write'])} | "
              f"{n(v['uncached'])} | {n(v['output'])} | {n(v['reasoning'])} | **{n(v['total'])}** | {pct(v['total'], base)} |")
        if limit and len(items) > limit: w(f"\n> 상위 {limit}개만 표시 (전체 {len(items)}개).")
        w("")

    hosts = agg(rows, lambda r: r["host"]); mods = agg(rows, lambda r: r["module"]); days = agg(rows, lambda r: r["day"])
    sess = agg(rows, lambda r: r["session"]); first = min(r["ts"] for r in rows); last = max(r["ts"] for r in rows)
    w(f"# {os.path.basename(roots[0])} 토큰 사용 보고서 (TOKEN-REPORT)\n")
    w(f"> 작성 {datetime.now().strftime('%Y-%m-%d')} · 대상 `{roots[0]}`" + (" (+과거 경로 " + ", ".join(f"`{x}`" for x in roots[1:]) + ")" if roots[1:] else "")
      + f" · 관측 {first[:19]}Z ~ {last[:19]}Z · 일자 기준 UTC{a.tz_hours:+g}h · 단위 토큰 수, 호출 = 모델 응답 건수\n")
    w("## 1. 요약\n")
    w(f"- 총 **{n(tot)} 토큰**(입력 {n(T['input'])} + 출력 {n(T['output'])}), 모델 호출 {n(T['calls'])}건, 세션 {len(sess)}개"
      f"({', '.join(f'{h} {len({r['session'] for r in rows if r['host'] == h})}' for h in hosts)}), 사용자 요청 {len({r['item'] for r in rows})}개.")
    w("- 도구별: " + " · ".join(f"{h} **{n(v['total'])}**({pct(v['total'], tot)})" for h, v in sorted(hosts.items(), key=lambda kv: -kv[1]['total'])) + ".")
    w(f"- 입력 중 캐시 읽기 {pct(T['cache_read'], T['input'])} · 비캐시 입력 {n(T['uncached'])} · 캐시 쓰기 {n(T['cache_write'])} · 추론(보고된 값) {n(T['reasoning'])}.")
    md = max(days.items(), key=lambda kv: kv[1]["total"]); mm = max(mods.items(), key=lambda kv: kv[1]["total"])
    w(f"- 일 최대 {md[0]} {n(md[1]['total'])} · 모듈 최대 `{mm[0]}` {pct(mm[1]['total'], tot)}.")
    if a.current_session:
        c = sess.get(a.current_session)
        w(f"- 현재 세션 `{a.current_session}`: " + (f"{n(c['total'])} 토큰({pct(c['total'], tot)}), 호출 {n(c['calls'])}건." if c else "기록 없음(아직 기록 전이거나 ID 불일치)."))
    w("\n## 2. 수집 범위와 방법\n\n| 원본 | 위치 | 후보 파일 | 대상 호출 |\n|---|---|---:|---:|")
    for h, p, c in notes: w(f"| {h} | `{p.replace(a.home, '~')}` | {c} | {n(hosts.get(h, {}).get('calls', 0))} |")
    w("\n- 읽기 전용. 대화 원문·명령·추론 본문은 싣지 않는다" + ("(요청 요약도 생략)." if a.no_prompts else "(요청 앞 80자만 작업 항목 이름으로 사용)."))
    w("- Claude Code: assistant 메시지 `usage` 를 message id 로 중복 제거(스트리밍 스냅샷은 항목별 최대). 입력 합계 = input + cache_read + cache_creation. thinking 은 출력에 포함(분리 보고 없음 → 추론 0).")
    w("- Codex: `token_usage_record.usage` 를 response_id 로 중복 제거. input 은 캐시 포함 값, 추론 = reasoning_output_tokens(출력의 부분집합). 압축 직후 호출은 모델 `compaction`.")
    w("- Gemini CLI: 메시지 `tokens`(input+tool, cached, output+thoughts) — `<sha256(root)>` 프로젝트 폴더만.")
    w("- **모듈/기능**: 응답의 도구 호출에 나온 파일 경로(대상 경로 이하)를 1단계(모듈)·2단계(기능)로 묶고 최다 1개에 전량 귀속(비례 분할 없음). 경로가 없으면 같은 세션의 직전 모듈 승계." + (" `--rules` 규칙 우선 적용." if mod_rules else ""))
    w("- **작업 유형**: 사용자 요청문 규칙 분류(\"계속/진행\" 같은 짧은 승인은 이전 유형 유지) — 추정값. **작업 단계**: 그 응답의 도구 호출 성격.")
    chk = all(sum(v["total"] for v in agg(rows, k).values()) == tot for k in (lambda r: r["host"], lambda r: r["module"], lambda r: r["work"], lambda r: r["day"]))
    w(f"- 검증: 모든 차원 합계 = 총계 보존 **{'PASS' if chk else 'FAIL'}**.\n")
    w("## 3. 도구(호스트)별\n"); table(["도구"], hosts)
    w("## 4. 모델별\n"); table(["도구", "모델"], agg(rows, lambda r: (r["host"], r["model"])))
    w("### 4-1. 모델 × 모듈\n"); table(["모델", "모듈"], agg(rows, lambda r: (r["model"], r["module"])), a.top)
    w("## 5. 모듈별 (컴포넌트·라이브러리·서브 프로젝트)\n"); table(["모듈"], mods)
    w("### 5-1. 도구 × 모듈\n"); table(["도구", "모듈"], agg(rows, lambda r: (r["host"], r["module"])), a.top)
    w("## 6. 모듈 × 기능/화면 (작업 상세)\n")
    w("### 6-1. 기능/화면 전체\n"); table(["기능"], agg(rows, lambda r: r["feature"]), a.top)
    for i, (m, mv) in enumerate(sorted(mods.items(), key=lambda kv: -kv[1]["total"]), 2):
        sub = [r for r in rows if r["module"] == m]
        w(f"### 6-{i}. {m} — 기능별 (비중은 이 모듈 내)\n"); table(["기능", "작업 유형"], agg(sub, lambda r: (r["feature"], r["work"])), 25, mv["total"])
    w("## 7. 작업 유형별 (분석 · 전환 · 수정 · 신규 개발 …)\n"); table(["작업 유형"], agg(rows, lambda r: r["work"]))
    w("### 7-1. 모듈 × 작업 유형\n"); table(["모듈", "작업 유형"], agg(rows, lambda r: (r["module"], r["work"])), a.top)
    w("### 7-2. 작업 단계(도구 호출 성격)별\n"); table(["작업 단계"], agg(rows, lambda r: r["phase"]))
    w("### 7-3. 작업 유형 × 작업 단계\n"); table(["작업 유형", "작업 단계"], agg(rows, lambda r: (r["work"], r["phase"])), a.top)
    w("### 7-4. 메인/하위 에이전트\n"); table(["구분"], agg(rows, lambda r: "하위 에이전트" if r["sub"] else "메인"))
    w("## 8. 일별\n"); table(["일자"], collections.OrderedDict(sorted(days.items())))
    w("### 8-1. 일별 × 도구\n"); table(["일자", "도구"], agg(rows, lambda r: (r["day"], r["host"])))
    w("### 8-2. 일별 × 모듈\n"); table(["일자", "모듈"], agg(rows, lambda r: (r["day"], r["module"])), a.top)
    w("## 9. 세션별\n")
    smeta = {r["session"]: (r["host"], r["day"]) for r in sorted(rows, key=lambda r: r["ts"], reverse=True)}
    table(["세션", "도구", "시작일"], agg(rows, lambda r: (("▶ " if r["session"] == a.current_session else "") + r["session"][:13], *smeta[r["session"]])))
    w(f"## 10. 작업 항목 상위 {a.top} (사용자 요청 단위)\n")
    items = agg(rows, lambda r: r["item"]); w("| 순위 | 일자 | 요청 | 주 모듈 | 작업 유형 | 호출 | 합계 | 비중 |\n|---:|---|---|---|---|---:|---:|---:|")
    for i, (k, v) in enumerate(sorted(items.items(), key=lambda kv: -kv[1]["total"])[:a.top], 1):
        sub = [r for r in rows if r["item"] == k]
        mm_ = collections.Counter(r["module"] for r in sub).most_common(1)[0][0]; wt = collections.Counter(r["work"] for r in sub).most_common(1)[0][0]
        txt = "(생략)" if a.no_prompts else k[2].replace("|", "\\|")
        w(f"| {i} | {day(k[1]) if k[1] else '—'} | {txt} | {mm_} | {wt} | {n(v['calls'])} | {n(v['total'])} | {pct(v['total'], tot)} |")
    w("\n## 11. 평균·참고 지표\n")
    w(f"- 호출당 평균 {n(tot // max(T['calls'], 1))} 토큰 · 요청당 평균 {n(tot // max(len(items), 1))} · 세션당 평균 {n(tot // max(len(sess), 1))}.")
    w(f"- 출력/입력 비 {T['output'] / max(T['input'], 1) * 100:.2f}% · 캐시 읽기 비중 {pct(T['cache_read'], T['input'])}.\n")
    w("## 12. 한계\n")
    w("- 모듈·기능·작업 유형은 경로·요청문 규칙에 따른 추정 귀속이다. 정확도를 높이려면 코드 구조를 분석해 `--rules` 규칙 파일을 만든 뒤 다시 실행한다.")
    w("- 원본 로그가 삭제·압축(.zst)되었거나 다른 컴퓨터에서 작업한 세션은 포함되지 않는다. 비용(금액)은 계산하지 않는다.")
    w("- Cursor·Windsurf 등 로컬 사용량 기록을 남기지 않는 도구는 측정 대상이 아니다.")
    path = os.path.join(out_dir, a.name + ".md")
    open(path, "w", encoding="utf-8").write("\n".join(L) + "\n")
    if a.json:
        keep = ("host", "model", "session", "sub", "ts", "day", "module", "feature", "work", "phase") + F
        json.dump({"root": roots, "total": T, "rows": [{k: r[k] for k in keep} for r in rows]}, open(os.path.join(out_dir, a.name + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(json.dumps({"report": path, "total_tokens": tot, "calls": T["calls"], "sessions": len(sess), "modules": len(mods), "conservation": "PASS" if chk else "FAIL"}, ensure_ascii=False))
    return 0 if chk else 1


if __name__ == "__main__":
    sys.exit(main())
