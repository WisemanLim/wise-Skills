#!/usr/bin/env python3
"""tailoring-job-applications 빌더 — content.json → 이력서 · 자기소개서 · 경력기술서 (.docx/.pdf) + 지원 요약 발표자료(.pptx/.pdf).

사용: build_career_docs.py content.json [--out DIR] [--prefix 이름_회사] [--no-pdf] [--lang ko|en] [--font "Apple SD Gothic Neo"]
필요: python-docx, python-pptx (없으면 설치 안내 후 종료) · PDF: LibreOffice(soffice).
content.json 스키마: references/content-schema.md
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile

try:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor, Cm
    from pptx import Presentation
    from pptx.util import Inches, Pt as PPt
    from pptx.dml.color import RGBColor as PRGB
except ImportError:
    sys.exit("ERROR: python-docx · python-pptx 필요 — python3 -m venv .venv && .venv/bin/pip install python-docx python-pptx 후 .venv/bin/python 으로 실행")

ACCENT = RGBColor(0x1F, 0x3A, 0x5F)
EN = {'이력서': 'Resume', '경력기술서': 'Career Statement', '자기소개서': 'Cover Letter', '핵심 역량': 'Core Competencies', '경력': 'Experience', '기술': 'Skills', '학력': 'Education', '자격·수상': 'Certifications and Awards', '분야': 'Area', '기간': 'Period', '학교': 'School', '전공·학위': 'Degree', '회사': 'Company', '직무': 'Role', '요약': 'Summary', '경력 요약': 'Experience Summary', '주요 프로젝트': 'Key Projects', '역할': 'Role', '과제·문제': 'Challenge', '수행 내용': 'Actions', '성과': 'Results', '경력 하이라이트': 'Experience Highlights', '지원 동기와 기여': 'Motivation and Contribution'}
LANG = "ko"


def T(k):
    return EN.get(k, k) if LANG == "en" else k


def sep():
    # 영문은 가운뎃점(·) 금지 — references/english-resume.md
    return " | " if LANG == "en" else "  ·  "


NUM = re.compile(r"\d")


def safe(s):
    return re.sub(r'[\\/:*?"<>|\s]+', "_", s).strip("_")


# ------------------------------------------------------------------ docx helpers
def new_doc(font):
    d = Document()
    for s in d.sections:
        s.top_margin = s.bottom_margin = Cm(1.8); s.left_margin = s.right_margin = Cm(2.0)
    st = d.styles["Normal"]; st.font.name = font; st.font.size = Pt(10.5)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), font)
    for name in ("Title", "Heading 1", "Heading 2", "Heading 3"):
        h = d.styles[name]; h.font.name = font; h.font.color.rgb = ACCENT
        rpr = h.element.get_or_add_rPr(); rpr.get_or_add_rFonts().set(qn("w:eastAsia"), font)
    return d


def fix_fonts(d, font):
    """모든 run 에 글꼴 직접 지정(테마 글꼴 속성 제거) — LibreOffice PDF 변환에서 한글 누락 방지."""
    runs = [r for p in d.paragraphs for r in p.runs]
    runs += [r for t in d.tables for row in t.rows for c in row.cells for p in c.paragraphs for r in p.runs]
    for r in runs:
        rf = r._element.get_or_add_rPr().get_or_add_rFonts()
        for k in list(rf.attrib):
            if k.endswith("Theme"): del rf.attrib[k]
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"): rf.set(qn(a), font)
    return d


def para(d, text, bold=False, size=None, color=None, align=None, space=4):
    p = d.add_paragraph(); r = p.add_run(text); r.bold = bold
    if size: r.font.size = Pt(size)
    if color: r.font.color.rgb = color
    if align: p.alignment = align
    p.paragraph_format.space_after = Pt(space)
    return p


def bullets(d, items):
    for it in items or []:
        d.add_paragraph(it, style="List Bullet")


def table(d, rows, widths=None, header=True):
    t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Light Grid Accent 1"
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = t.cell(i, j); c.text = str(v or "")
            if header and i == 0:
                for r in c.paragraphs[0].runs: r.bold = True
            if widths: c.width = Cm(widths[j])
    d.add_paragraph()
    return t


def header_block(d, c, doc_title):
    a, tg = c["applicant"], c.get("target", {})
    para(d, doc_title, bold=True, size=20, color=ACCENT, space=2)
    para(d, f"{a.get('name', '')}  |  {tg.get('role', '')}" + (f"  @ {tg['company']}" if tg.get("company") else ""), bold=True, size=12, space=2)
    contact = sep().join(x for x in [a.get("email"), a.get("phone")] + list(a.get("links") or []) if x)
    if contact: para(d, contact, size=9, color=RGBColor(0x55, 0x55, 0x55), space=8)


def build_resume(c, font):
    d = new_doc(font); header_block(d, c, T("이력서"))
    if c.get("headline"): para(d, c["headline"], bold=True, size=13, color=ACCENT, space=6)
    if c.get("summary"): para(d, c["summary"], space=8)
    if c.get("competencies"):
        d.add_heading(T("핵심 역량"), 2)
        for x in c["competencies"]:
            p = d.add_paragraph(style="List Bullet"); r = p.add_run(x["name"] + " — "); r.bold = True; p.add_run(x.get("desc", ""))
    if c.get("experience"):
        d.add_heading(T("경력"), 2)
        for e in c["experience"]:
            para(d, f"{e['company']}{' |' if LANG == 'en' else ' ·'} {e.get('role', '')}", bold=True, space=0)
            para(d, e.get("period", ""), size=9, color=RGBColor(0x66, 0x66, 0x66), space=2)
            if e.get("summary"): para(d, e["summary"], space=2)
            bullets(d, e.get("achievements"))
    if c.get("skills"):
        d.add_heading(T("기술"), 2)
        table(d, [[T("분야"), T("기술")]] + [[k, ", ".join(v)] for k, v in c["skills"].items()], [4, 13])
    if c.get("education"):
        d.add_heading(T("학력"), 2)
        table(d, [[T("기간"), T("학교"), T("전공·학위")]] + [[x.get("period", ""), x.get("school", ""), x.get("degree", "")] for x in c["education"]], [4, 6, 7])
    if c.get("certifications"):
        d.add_heading(T("자격·수상"), 2); bullets(d, c["certifications"])
    return d


def build_career(c, font):
    d = new_doc(font); header_block(d, c, T("경력기술서"))
    if c.get("summary"): para(d, c["summary"], space=8)
    rows = [[T("기간"), T("회사"), T("직무"), T("요약")]] + [[e.get("period", ""), e["company"], e.get("role", ""), e.get("summary", "")] for e in c.get("experience", [])]
    if len(rows) > 1:
        d.add_heading(T("경력 요약"), 2); table(d, rows, [3.5, 3.5, 3, 7])
    for e in c.get("experience", []):
        d.add_heading(f"{e['company']} — {e.get('role', '')} ({e.get('period', '')})", 2)
        if e.get("summary"): para(d, e["summary"])
        bullets(d, e.get("achievements"))
        for p in [p for p in c.get("projects", []) if p.get("company") == e["company"]]:
            project(d, p)
    rest = [p for p in c.get("projects", []) if p.get("company") not in {e["company"] for e in c.get("experience", [])}]
    if rest:
        d.add_heading(T("주요 프로젝트"), 2)
        for p in rest: project(d, p)
    return d


def project(d, p):
    d.add_heading(f"{p['name']}" + (f" ({p['period']})" if p.get("period") else ""), 3)
    meta = [[T("역할"), p.get("role", "")], [T("기술"), ", ".join(p.get("stack", []))]]
    table(d, [r for r in meta if r[1]], [3, 14], header=False)
    for label, key in ((T("과제·문제"), "problem"), (T("수행 내용"), "actions"), (T("성과"), "results")):
        v = p.get(key)
        if not v: continue
        para(d, label, bold=True, space=1)
        bullets(d, v) if isinstance(v, list) else para(d, v)


def build_cover(c, font):
    d = new_doc(font); header_block(d, c, T("자기소개서"))
    for sec in c.get("cover_letter", []):
        d.add_heading(sec["heading"], 2)
        for chunk in re.split(r"\n\s*\n", sec.get("body", "")):
            p = para(d, chunk.strip(), space=6); p.paragraph_format.line_spacing = 1.4
    return d


# ------------------------------------------------------------------ pptx
def build_deck(c, font):
    prs = Presentation(); prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]

    def slide(title, lines=None, big=None):
        s = prs.slides.add_slide(blank)
        bar = s.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(0.18)); bar.fill.solid(); bar.fill.fore_color.rgb = PRGB(0x1F, 0x3A, 0x5F); bar.line.fill.background()
        tb = s.shapes.add_textbox(Inches(0.7), Inches(0.5), Inches(12), Inches(1)).text_frame
        tb.text = title; r = tb.paragraphs[0].runs[0]; r.font.size = PPt(30); r.font.bold = True; r.font.name = font; r.font.color.rgb = PRGB(0x1F, 0x3A, 0x5F)
        body = s.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(11.8), Inches(5.3)).text_frame; body.word_wrap = True
        first = True
        if big:
            body.text = big; rr = body.paragraphs[0].runs[0]; rr.font.size = PPt(26); rr.font.name = font; first = False
        for ln in lines or []:
            p = body.paragraphs[0] if first else body.add_paragraph(); first = False
            lvl = 1 if ln.startswith("  ") else 0
            p.text = ("• " if lvl == 0 else "– ") + ln.strip(); p.level = lvl
            for rr in p.runs: rr.font.size = PPt(18 if lvl == 0 else 15); rr.font.name = font
        return s

    a, tg = c["applicant"], c.get("target", {})
    slide(f"{a.get('name', '')} {'|' if LANG == 'en' else '—'} {tg.get('role', '')}", [tg.get("company", ""), *(x for x in [a.get("email"), a.get("phone")] if x)], big=c.get("headline", ""))
    if c.get("competencies"): slide(T("핵심 역량"), [f"{x['name']}: {x.get('desc', '')}" for x in c["competencies"]])
    if c.get("experience"):
        slide(T("경력 하이라이트"), [ln for e in c["experience"] for ln in [f"{e['company']}{' |' if LANG == 'en' else ' ·'} {e.get('role', '')} ({e.get('period', '')})"] + ["  " + x for x in (e.get("achievements") or [])[:3]]])
    for p in (c.get("projects") or [])[:4]:
        res = p.get("results"); res = res if isinstance(res, list) else [res] if res else []
        slide(p["name"], [f"{T('역할')}: {p.get('role', '')}", f"{T('기술')}: {', '.join(p.get('stack', []))}", T("성과") + ":"] + ["  " + x for x in res])
    if c.get("cover_letter"): slide(T("지원 동기와 기여"), [s["heading"] for s in c["cover_letter"]])
    for sl in prs.slides:                                  # 한글(ea) 글꼴 지정
        for sh_ in sl.shapes:
            if not sh_.has_text_frame: continue
            for p in sh_.text_frame.paragraphs:
                for r in p.runs:
                    rpr = r.font._rPr
                    for tag in ("a:latin", "a:ea"):
                        el = rpr.find(qn(tag))
                        if el is None: el = rpr.makeelement(qn(tag), {}); rpr.append(el)
                        el.set("typeface", font)
    return prs


def to_pdf(path, outdir):
    so = shutil.which("soffice") or ("/Applications/LibreOffice.app/Contents/MacOS/soffice" if os.path.exists("/Applications/LibreOffice.app/Contents/MacOS/soffice") else None)
    if not so: return "skip (LibreOffice 없음)"
    prof = tempfile.mkdtemp(prefix="ws-career-lo-")
    r = subprocess.run([so, f"-env:UserInstallation=file://{prof}", "--headless", "--convert-to", "pdf", "--outdir", outdir, path], capture_output=True, text=True, timeout=180)
    shutil.rmtree(prof, ignore_errors=True)
    return "ok" if r.returncode == 0 else "fail: " + r.stderr[-300:]


def lint(c):
    """숫자 없는 성과 문장 목록 — 검토 리포트·최종 점검용."""
    out = []
    for e in c.get("experience", []):
        out += [(e["company"], x) for x in e.get("achievements") or [] if not NUM.search(x)]
    for p in c.get("projects", []):
        res = p.get("results"); res = res if isinstance(res, list) else [res] if res else []
        out += [(p["name"], x) for x in res if not NUM.search(x)]
    return out


# 영문 레주메 문장부호 점검 — references/english-resume.md §1
PUNCT = [
    (re.compile("·"), "가운뎃점(·) → and / 쉼표 / 슬래시"),
    (re.compile(r"\d\s*~\s*\d|~\s*\d"), "물결표(~) → en dash(–)"),
    (re.compile(r"\b\d{4}\.\d{1,2}\b"), "마침표 날짜(2022.03.) → Mar 2022 또는 03/2022"),
    (re.compile(r"[A-Za-z0-9]\("), "괄호 앞 공백 없음 → 'Google (Seoul)'"),
    (re.compile(r"[（），：；「」『』“”‘’]"), "전각·스마트 기호 → 반각 ASCII 로"),
    (re.compile(r"\d\s+[–-]\s+\d|\S\s—\s\S"), "숫자만의 범위(2022 – 2023)·em dash 앞뒤 공백 제거(월 이름이 있는 'Mar 2022 – Dec 2023' 은 허용)"),
]


def punct_lint(c):
    out = []
    def walk(v, path):
        if isinstance(v, str):
            out.extend(f"{path}: {why} <- {v[:60]!r}" for rx, why in PUNCT if rx.search(v))
        elif isinstance(v, list):
            for i, x in enumerate(v): walk(x, f"{path}[{i}]")
        elif isinstance(v, dict):
            for k, x in v.items(): walk(x, f"{path}.{k}")
    walk(c, "$")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("content"); ap.add_argument("--out", default=os.getcwd()); ap.add_argument("--prefix")
    ap.add_argument("--no-pdf", action="store_true"); ap.add_argument("--lang", choices=["ko", "en"], default="ko"); ap.add_argument("--font", default=os.environ.get("WS_FONT") or ("Apple SD Gothic Neo" if sys.platform == "darwin" else "Noto Sans CJK KR"))
    a = ap.parse_args()
    global LANG; LANG = a.lang
    c = json.load(open(a.content, encoding="utf-8"))
    for k in ("applicant", "target"):
        if k not in c: sys.exit(f"ERROR: content.json 에 '{k}' 없음 (references/content-schema.md)")
    out = os.path.abspath(os.path.expanduser(a.out)); os.makedirs(out, exist_ok=True)
    pre = a.prefix or safe("_".join(x for x in [c["applicant"].get("name"), c["target"].get("company")] if x)) or "career"
    made = []
    for title, fn in ((T("이력서"), build_resume), (T("경력기술서"), build_career), (T("자기소개서"), build_cover)):
        p = os.path.join(out, f"{pre}_{title.replace(' ', '-')}.docx"); fix_fonts(fn(c, a.font), a.font).save(p); made.append(p)
    p = os.path.join(out, f"{pre}_{'Summary-Deck' if LANG == 'en' else '지원요약'}.pptx"); build_deck(c, a.font).save(p); made.append(p)
    pdf = {} if a.no_pdf else {os.path.basename(m): to_pdf(m, out) for m in made}
    print(json.dumps({"files": made, "pdf": pdf, "sentences_without_numbers": [f"{k}: {x}" for k, x in lint(c)], "punctuation_issues": punct_lint(c) if LANG == "en" else []}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
