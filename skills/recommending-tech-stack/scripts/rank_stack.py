#!/usr/bin/env python3
"""언어·스택 순위 산정 — references/language-matrix.json × 업종 × 배포 형태(인터넷/하이브리드/폐쇄망) × 중점(성능/보안/확장/바이브 코딩).

사용: rank_stack.py [--domain finance] [--mode internet|hybrid|closed] [--focus security,performance]
                    [--team typescript,java] [--ml] [--no-priority] [--json] [--out STACK-RECOMMENDATION.md]
출력: ① 가중치 ② 언어 순위(근거 점수·우선순위 가산·팀 보유 가산) ③ 역할별 추천 언어·프로파일
      ④ 업종 유사 코드베이스(★·언어·라이선스, archived 경고) ⑤ 배포 형태별 체크리스트 포인터. 표준 라이브러리만.
"""
import argparse, json, os, sys

REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references")
CRIT = ("performance", "security", "scalability", "vibe_coding", "airgap", "talent_kr")
MODES = {"internet": "인터넷망", "hybrid": "하이브리드", "closed": "폐쇄망"}
TEAM_BONUS = 0.25   # 팀이 이미 쓰는 언어 — 전환 비용 절감


def load(name): return json.load(open(os.path.join(REF, name), encoding="utf-8"))


def weights(M, mode, focus):
    w = dict(M["weights"]["default"])
    for k, v in M["weights"]["mode_delta"].get(mode, {}).items(): w[k] = w.get(k, 0) + v
    for f in focus:
        for k, v in M["weights"]["focus_delta"].get(f, {}).items(): w[k] = w.get(k, 0) + v
    w = {k: max(v, 0.0) for k, v in w.items()}
    s = sum(w.values()) or 1
    return {k: round(v / s, 4) for k, v in w.items()}


def rank(M, w, team, priority=True, only=None):
    out = []
    tie = M["priority_policy"]["tie_break"]
    for lid, L in M["languages"].items():
        if only is not None and lid not in only: continue
        base = sum(w[c] * L["scores"][c] for c in CRIT)
        pb = M["priority_policy"]["bonus"].get(lid, 0) if priority else 0
        tb = TEAM_BONUS if lid in team else 0
        out.append({"id": lid, "title": L["title"], "base": round(base, 3), "priority_bonus": pb, "team_bonus": tb,
                    "total": round(base + pb + tb, 3), "scores": L["scores"], "profiles": L["profiles"], "roles": L["roles"]})
    out.sort(key=lambda x: (-x["total"], tie.index(x["id"]) if x["id"] in tie else 99))
    return out


def role_picks(M, w, team, priority, roles):
    """역할마다 가중치를 보정(weight_delta)해 후보 언어만 다시 순위화한다 — 코어는 성능, API 는 바이브 코딩·인력 쪽으로."""
    picks = []
    for rid in roles:
        R = M["roles"][rid]
        rw = dict(w)
        for k, v in R.get("weight_delta", {}).items(): rw[k] = max(rw.get(k, 0) + v, 0.0)
        s = sum(rw.values()) or 1; rw = {k: v / s for k, v in rw.items()}
        r = rank(M, rw, team, priority, only=set(R["candidates"]))
        picks.append({"role": rid, "title": R["title"], "pick": r[0]["id"], "alt": r[1]["id"] if len(r) > 1 else None,
                      "score": r[0]["total"], "alt_score": r[1]["total"] if len(r) > 1 else None,
                      "profile": M["languages"][r[0]["id"]]["profiles"][0], "rule": R.get("rule", "")})
    return picks


def codebases(C, domain, langs, n=6):
    d = C["domains"].get(domain)
    if not d: return []
    cb = sorted(d["codebases"], key=lambda x: -x["stars"])
    return cb[:n]


def md(args, M, C, w, ranked, picks, cbs, hint):
    mode = args.mode
    L = []
    L.append(f"# 스택 추천 — {args.domain or '업종 미지정'} · {MODES[mode]}\n")
    if hint: L.append(f"> 업종 힌트: 기본 배포 형태 **{MODES[hint['mode']]}** (대안: {', '.join(MODES[m] for m in hint.get('alt_modes', [])) or '—'}) · 중점 {', '.join(hint.get('focus', []))} — {hint.get('note', '')}\n")
    L.append("## 1. 가중치\n\n| " + " | ".join(M["criteria"]) + " |\n|" + "---:|" * len(M["criteria"]))
    L.append("| " + " | ".join(f"{w[c]:.2f}" for c in M["criteria"]) + " |\n")
    L.append("## 2. 언어 순위\n\n| 순위 | 언어 | 근거 점수 | 우선순위 가산 | 팀 가산 | 합계 | 성능 | 보안 | 확장 | 바이브 | 폐쇄망 | 국내 인력 | 프로파일 |\n|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for i, r in enumerate(ranked, 1):
        s = r["scores"]
        L.append(f"| {i} | {r['title']} | {r['base']:.2f} | {r['priority_bonus']:+.2f} | {r['team_bonus']:+.2f} | **{r['total']:.2f}** | "
                 + " | ".join(str(s[c]) for c in CRIT) + f" | {', '.join('`' + p + '`' for p in r['profiles'])} |")
    L.append("\n> 근거 점수 = Σ(가중치 × 1~5점). 우선순위 가산은 wise-Skills 표준(1군 Rust·Go·TypeScript) — 근거와 분리해 표시한다. 점수 근거는 `references/language-matrix.json` 의 `why`.\n")
    L.append("## 3. 역할별 추천 (폴리글랏 — 역할마다 가중치 보정 후 후보 언어만 비교)\n\n| 역할 | 추천 | 대안 | 프로파일 | 규칙 |\n|---|---|---|---|---|")
    for p in picks:
        alt = f"{M['languages'][p['alt']]['title']} ({p['alt_score']:.2f})" if p['alt'] else '—'
        L.append(f"| {p['title']} | **{M['languages'][p['pick']]['title']}** ({p['score']:.2f}) | {alt} | `{p['profile']}` | {p['rule']} |")
    if cbs:
        L.append(f"\n## 4. 유사 코드베이스 — {C['domains'][args.domain]['title']} (★ 실측 {C['meta']['measured_at']})\n\n| 저장소 | 무엇 | 언어 | ★ | 라이선스 | 비고 |\n|---|---|---|---:|---|---|")
        for x in cbs:
            note = "⚠ archived — 신규 채택 금지" if x.get("archived") else ("AGPL/GPL — SaaS·배포 시 소스 공개 의무 검토" if str(x.get("license", "")).startswith(("AGPL", "GPL")) else "")
            L.append(f"| [{x['repo']}](https://github.com/{x['repo']}) | {x['what']} | {x['language']} | {x['stars']:,} | {x['license']} | {note} |")
    L.append(f"\n## 5. 배포 형태 — {MODES[mode]}\n\n`references/deployment-modes.md` 의 **{MODES[mode]}** 체크리스트(아티팩트 반입·미러·CI·AI 코딩 보조·서명/SBOM)를 추천 표에 붙인다.")
    if mode == "closed": L.append("폐쇄망 도구 실측표: `probe_codebases.py --domain airgap-toolchain`.")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--domain"); ap.add_argument("--mode", choices=list(MODES))
    ap.add_argument("--focus", default="", help="performance,security,scalability,vibe 중 쉼표 목록")
    ap.add_argument("--team", default="", help="팀이 이미 쓰는 언어 id 쉼표 목록 (예: typescript,java)")
    ap.add_argument("--roles", default="", help="역할 id 쉼표 목록 (web,api,core,worker,ml,edge,mobile) — 기본: 업종 힌트")
    ap.add_argument("--ml", action="store_true", help="ML·데이터·RAG 역할 포함")
    ap.add_argument("--no-priority", action="store_true", help="우선순위 가산 없이 근거 점수만")
    ap.add_argument("--json", action="store_true"); ap.add_argument("--out")
    a = ap.parse_args()
    M, C = load("language-matrix.json"), load("reference-codebases.json")
    if a.domain and a.domain not in M["domain_hints"] and a.domain not in C["domains"]:
        sys.exit(f"알 수 없는 업종: {a.domain} (가능: {', '.join(M['domain_hints'])})")
    hint = M["domain_hints"].get(a.domain or "", {})
    a.mode = a.mode or hint.get("mode", "internet")
    focus = [f for f in (a.focus.split(",") if a.focus else hint.get("focus", [])) if f]
    bad = [f for f in focus if f not in M["weights"]["focus_delta"]]
    if bad: sys.exit(f"알 수 없는 focus: {bad}")
    team = [t for t in a.team.split(",") if t]
    unknown = [t for t in team if t not in M["languages"]]
    if unknown: sys.exit(f"알 수 없는 언어 id: {unknown} (가능: {', '.join(M['languages'])})")
    roles = [r for r in (a.roles.split(",") if a.roles else hint.get("roles", ["web", "api"])) if r]
    if a.ml and "ml" not in roles: roles.append("ml")
    w = weights(M, a.mode, focus)
    cand = {l for r in roles for l in M["roles"][r]["candidates"]}
    ranked = rank(M, w, team, not a.no_priority, only=cand)
    picks = role_picks(M, w, team, not a.no_priority, roles)
    cbs = codebases(C, a.domain, [r["id"] for r in ranked]) if a.domain else []
    if a.json:
        print(json.dumps({"domain": a.domain, "mode": a.mode, "focus": focus, "weights": w, "ranking": ranked, "roles": picks,
                          "codebases": cbs}, ensure_ascii=False, indent=1)); return
    text = md(a, M, C, w, ranked, picks, cbs, hint)
    if a.out:
        p = os.path.abspath(a.out); open(p, "w", encoding="utf-8").write(text); print(f"saved: {p}")
    else:
        print(text)


if __name__ == "__main__":
    main()
