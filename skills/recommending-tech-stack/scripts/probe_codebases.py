#!/usr/bin/env python3
"""유사 코드베이스 실측 — references/reference-codebases.json 의 저장소마다 GitHub ★·주 언어·라이선스·최근 push·archived 를 조회한다.

사용: probe_codebases.py [--domain finance] [--update] [--add owner/repo --to <domain> --what "설명"] [--json]
  --update  조회 값으로 JSON 의 stars/language/license/pushed/archived/measured_at 을 갱신(없는 저장소는 missing 표시)
  --add     후보 저장소를 실측 후 해당 도메인 목록에 추가(실존 확인된 것만)
조회: `gh api`(인증 시 시간당 5,000회) → 없으면 api.github.com 익명(시간당 60회). 표준 라이브러리만.
"""
import argparse, datetime, json, os, shutil, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "references", "reference-codebases.json")


def gh(repo):
    if shutil.which("gh"):
        p = subprocess.run(["gh", "api", f"repos/{repo}"], capture_output=True, text=True)
        if p.returncode == 0: return json.loads(p.stdout)
        if "Not Found" in p.stderr or "404" in p.stderr: return None
    try:
        req = urllib.request.Request(f"https://api.github.com/repos/{repo}", headers={"User-Agent": "wise-skills-probe", "Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req, timeout=20) as r: return json.load(r)
    except Exception:
        return None


def measure(repo):
    d = gh(repo)
    if not d: return {"missing": True}
    return {"repo": d["full_name"], "stars": d["stargazers_count"], "language": d.get("language"),
            "license": (d.get("license") or {}).get("spdx_id"), "pushed": (d.get("pushed_at") or "")[:10],
            "archived": d.get("archived", False), "missing": False}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--domain"); ap.add_argument("--update", action="store_true"); ap.add_argument("--json", action="store_true")
    ap.add_argument("--add"); ap.add_argument("--to"); ap.add_argument("--what", default=""); ap.add_argument("--data", default=DATA)
    a = ap.parse_args()
    data = json.load(open(a.data, encoding="utf-8"))
    today = datetime.date.today().isoformat()
    if a.add:
        if not a.to or a.to not in data["domains"]: sys.exit(f"--to <domain> 필요 (가능: {', '.join(data['domains'])})")
        m = measure(a.add)
        if m["missing"]: sys.exit(f"저장소 없음(실존 미확인): {a.add} — 추가하지 않음")
        lst = data["domains"][a.to]["codebases"]
        if any(x["repo"].lower() == m["repo"].lower() for x in lst): sys.exit(f"이미 있음: {m['repo']}")
        lst.append({**{k: v for k, v in m.items() if k != "missing"}, "what": a.what, "measured_at": today})
        json.dump(data, open(a.data, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(f"추가: {m['repo']} ★{m['stars']:,} ({m['language']})"); return
    rows = []
    for dom, dv in data["domains"].items():
        if a.domain and dom != a.domain: continue
        for x in dv["codebases"]:
            m = measure(x["repo"])
            if m["missing"]:
                x["missing"] = True; rows.append((dom, x["repo"], "MISSING", "", "", "")); continue
            if a.update:
                x.update({k: v for k, v in m.items() if k != "missing"}, measured_at=today); x.pop("missing", None)
            rows.append((dom, m["repo"], f"{m['stars']:,}", m["language"] or "-", m["license"] or "-", m["pushed"] + (" (archived)" if m["archived"] else "")))
    if a.update:
        data["meta"]["measured_at"] = today
        json.dump(data, open(a.data, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if a.json: print(json.dumps(rows, ensure_ascii=False)); return
    print("| 도메인 | 저장소 | ★ | 언어 | 라이선스 | 최근 push |\n|---|---|---:|---|---|---|")
    for r in rows: print("| " + " | ".join(r) + " |")
    miss = [r[1] for r in rows if r[2] == "MISSING"]
    if miss: print(f"\n실존 확인 실패 {len(miss)}건: {', '.join(miss)} — 목록에서 빼거나 이름을 고친다", file=sys.stderr)


if __name__ == "__main__":
    main()
