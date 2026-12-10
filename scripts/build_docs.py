#!/usr/bin/env python3
"""docs/catalog.json → docs/html/index.html + docs/html/<skill>.html (스킬 설명서, 외부 의존 없음).

사용: python3 scripts/build_docs.py [--check]   (--check: 카탈로그와 skills/ 폴더가 일치하는지만 검사)
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = json.load(open(os.path.join(ROOT, "docs", "catalog.json"), encoding="utf-8"))
OUT = os.path.join(ROOT, "docs", "html")
VERSION = open(os.path.join(ROOT, "VERSION")).read().strip()
REPO = "WisemanLim/wise-Skills"
e = html.escape

CSS = """
:root{--bg:#fbfbfa;--fg:#1d1f23;--muted:#5d6470;--line:#e3e5e8;--card:#ffffff;--accent:#1f4e8c;--accent-weak:#e8eef8;--code:#f3f4f6;--chip:#eef0f3}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#121418;--fg:#e7e9ee;--muted:#9aa3b2;--line:#2a2f37;--card:#181b21;--accent:#7fb0ff;--accent-weak:#1c2a40;--code:#1f232a;--chip:#232831}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.65 -apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Noto Sans KR","Segoe UI",sans-serif}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:1080px;margin:0 auto;padding:32px 16px 64px}
header h1{margin:0 0 4px;font-size:28px;letter-spacing:-.01em}
header p{margin:0;color:var(--muted)}
nav.toc{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0 8px}
nav.toc a{background:var(--chip);border-radius:999px;padding:4px 12px;font-size:13px;color:var(--fg)}
input#q{width:100%;padding:10px 14px;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--fg);font-size:15px;margin:12px 0 4px}
section{margin-top:36px}
section h2{font-size:20px;margin:0 0 2px}
section .lead{color:var(--muted);margin:0 0 14px;font-size:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}
.card{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;color:var(--fg)}
.card:hover{border-color:var(--accent);text-decoration:none}
.card .n{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:13.5px;color:var(--accent)}
.card .t{font-weight:600;margin:2px 0 6px}
.card .s{font-size:13.5px;color:var(--muted);display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
pre,code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:13px}
pre{background:var(--code);border-radius:10px;padding:12px 14px;overflow-x:auto;margin:8px 0}
code{background:var(--code);border-radius:5px;padding:1px 5px}
pre code{background:none;padding:0}
table{width:100%;border-collapse:collapse;font-size:14px;margin:8px 0}
th,td{border-bottom:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
th{color:var(--muted);font-weight:600;font-size:13px}
.box{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin:14px 0}
.badge{display:inline-block;background:var(--accent-weak);color:var(--accent);border-radius:6px;padding:1px 8px;font-size:12px;margin-right:6px}
ul{margin:6px 0 6px 20px;padding:0}
.crumb{font-size:13px;color:var(--muted);margin-bottom:12px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:12px}
@media (max-width:720px){.two{grid-template-columns:1fr}header h1{font-size:23px}}
footer{margin-top:48px;color:var(--muted);font-size:12.5px}
"""


def page(title, body, desc=""):
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><style>{CSS}</style></head>
<body><div class="wrap">{body}
<footer>wise-Skills {VERSION} · 이 문서는 <code>docs/catalog.json</code> 에서 <code>scripts/build_docs.py</code> 로 생성된다.</footer></div></body></html>
"""


def frontmatter_desc(name):
    s = open(os.path.join(ROOT, "skills", name, "SKILL.md"), encoding="utf-8").read()
    m = re.search(r'^description:\s*"(.*)"\s*$', s, re.M)
    if m: return m.group(1)
    m = re.search(r"^description:\s*[>|]-?\s*\n((?:[ \t]+.*\n)+)", s, re.M)
    return " ".join(l.strip() for l in m.group(1).splitlines()) if m else ""


def ul(items): return "<ul>" + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"


def index(cats, skills):
    toc = "".join(f'<a href="#{c["id"]}">{e(c["title"])} · {sum(s["cat"] == c["id"] for s in skills)}</a>' for c in cats)
    secs = ""
    for c in cats:
        cards = "".join(
            f'<a class="card" href="{s["name"]}.html" data-k="{e((s["name"] + " " + s["title"] + " " + s["summary"] + " " + " ".join(s["when"])).lower())}">'
            f'<div class="n">{e(s["name"])}</div><div class="t">{e(s["title"])}</div><div class="s">{e(s["summary"])}</div></a>'
            for s in skills if s["cat"] == c["id"])
        secs += f'<section id="{c["id"]}"><h2>{e(c["title"])} <span class="badge">{e(c["en"])}</span></h2><p class="lead">{e(c["desc"])}</p><div class="grid">{cards}</div></section>'
    install = f"""<div class="box"><b>설치</b>
<pre><code>npx skills add {REPO}                          # skills CLI — 원하는 스킬·에이전트 선택
npx skills add {REPO} --skill analyzing-media  # 스킬 하나만
curl -fsSL https://raw.githubusercontent.com/{REPO}/main/install.sh | bash -s -- --bin-dir ~/.local/bin
/plugin marketplace add {REPO}                 # Claude Code 플러그인 → /plugin install wise-skills@wise-skills</code></pre>
<span class="badge">출력 규칙</span>모든 스킬은 결과물을 <b>스킬을 실행한 작업 디렉토리</b>에 만든다. 예시 속 특정 폴더는 예시이며 <code>--out-dir</code> 로 바꾼다.
<br><span class="badge">호출</span>Claude Code <code>/스킬명</code> · 플러그인 <code>/wise-skills:스킬명</code> · Codex <code>$스킬명</code> · 그 밖의 에이전트는 "스킬명 스킬로 …" 라고 요청. 유틸리티는 터미널에서 <code>wise &lt;작업&gt;</code>.</div>"""
    script = """<script>const q=document.getElementById('q');q.addEventListener('input',()=>{const v=q.value.trim().toLowerCase();document.querySelectorAll('.card').forEach(c=>{c.style.display=!v||c.dataset.k.includes(v)?'':'none'});document.querySelectorAll('section').forEach(s=>{s.style.display=[...s.querySelectorAll('.card')].some(c=>c.style.display!=='none')?'':'none'})});</script>"""
    body = f"""<header><h1>wise-Skills 스킬 안내서</h1><p>코딩 에이전트용 스킬 {len(skills)}개 · 서브에이전트 1개 · 터미널 CLI <code>wise</code> — Claude Code · Codex · Cursor · Gemini CLI · Antigravity 외 14개 에이전트</p></header>
{install}<nav class="toc">{toc}</nav><input id="q" type="search" placeholder="스킬 검색 — 예: 토큰, 영상, PDF, 라이선스" aria-label="스킬 검색">{secs}{script}"""
    return page("wise-Skills 스킬 안내서", body, "wise-Skills 스킬 카탈로그")


def detail(s, cats, skills):
    c = next(x for x in cats if x["id"] == s["cat"])
    alt = "".join(f'<tr><td>{e(a["by"])}</td><td>{e(a["what"])}</td><td>{e(a.get("note", ""))}</td></tr>' for a in s["alternatives"])
    ex = "\n".join(s["examples"])
    cli = f'<p><span class="badge">터미널</span><code>{e(s["cli"])} …</code> (설치기 <code>--bin-dir</code> 로 <code>wise</code> 링크 시)</p>' if s.get("cli") else ""
    sib = " · ".join(f'<a href="{x["name"]}.html">{e(x["name"])}</a>' for x in skills if x["cat"] == s["cat"] and x["name"] != s["name"])
    body = f"""<div class="crumb"><a href="index.html">스킬 안내서</a> › <a href="index.html#{c['id']}">{e(c['title'])}</a></div>
<header><h1><code style="font-size:.8em">{e(s['name'])}</code></h1><p>{e(s['title'])} <span class="badge">{e(c['en'])}</span>{'<span class="badge">이전: ' + e(s['old']) + '</span>' if s.get('old') else ''}</p></header>
<div class="box">{e(s['summary'])}</div>
<div class="two"><div class="box"><b>이럴 때</b>{ul(s['when'])}</div><div class="box"><b>입력·옵션</b>{ul(s['inputs'])}</div></div>
<div class="box"><b>산출물</b> <span class="badge">기본 위치: 작업 디렉토리</span>{ul(s['outputs'])}</div>
<div class="box"><b>사용 예</b><pre><code>{e(ex)}</code></pre>{cli}
<b>이 스킬만 설치</b><pre><code>npx skills add {REPO} --skill {e(s['name'])}
curl -fsSL https://raw.githubusercontent.com/{REPO}/main/install.sh | bash -s -- --skills {e(s['name'])}</code></pre></div>
<div class="box"><b>기본 제공·오픈소스 대안</b><table><tr><th>제공</th><th>기능·스킬</th><th>판단</th></tr>{alt}</table></div>
<div class="box"><b>에이전트가 보는 설명(description)</b><p style="font-size:13.5px;color:var(--muted)">{e(frontmatter_desc(s['name']))}</p>
<p>절차 원문: <a href="../../skills/{e(s['name'])}/SKILL.md"><code>skills/{e(s['name'])}/SKILL.md</code></a></p></div>
<p style="font-size:13.5px">같은 분류: {sib or '—'}</p>"""
    return page(f"{s['name']} — wise-Skills", body, s["summary"])


def main():
    cats, skills = CAT["categories"], CAT["skills"]
    have = sorted(d for d in os.listdir(os.path.join(ROOT, "skills")) if os.path.isfile(os.path.join(ROOT, "skills", d, "SKILL.md")))
    listed = sorted(s["name"] for s in skills)
    if have != listed:
        sys.exit(f"catalog mismatch — missing in catalog: {sorted(set(have) - set(listed))} · unknown: {sorted(set(listed) - set(have))}")
    bad = [s["name"] for s in skills if s["cat"] not in {c["id"] for c in cats}]
    if bad: sys.exit(f"unknown category: {bad}")
    if "--check" in sys.argv: print(f"catalog ok ({len(skills)} skills)"); return
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith(".html"): os.remove(os.path.join(OUT, f))
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(index(cats, skills))
    for s in skills:
        open(os.path.join(OUT, s["name"] + ".html"), "w", encoding="utf-8").write(detail(s, cats, skills))
    print(f"wrote {len(skills) + 1} pages → {os.path.relpath(OUT, ROOT)}/")


if __name__ == "__main__":
    main()
