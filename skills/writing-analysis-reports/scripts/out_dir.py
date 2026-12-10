#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""wise report kit 출력 폴더 결정 규칙 (정본) — repos · deep · prd 공통.

  기본                → <root> (= 스킬을 실행한 작업 디렉토리)
  --out-dir 지정 시   → 그 폴더(상대 경로면 <root> 기준, 없으면 만든다)

요청문에 나오는 특정 폴더(예: "Miscellaneous-Data/…", "Need-to-be-organized-into-PRD 이하")는 예시일 뿐이다 —
사용자가 --out-dir 로 명시했을 때만 그 폴더를 쓴다.
산출물(<Title>.docx/.pdf, <Brand>_..._PRD.docx/.pdf)과 자산 폴더(<Title>_assets/, <Brand>_assets/)는 결정된 폴더에 함께 둔다.

사용: out_dir.py deep|prd|repos [--root DIR] [--out-dir DIR]     → 결정된 절대 경로 한 줄 출력
"""
import argparse, os

MODES = ("deep", "prd", "repos")


def resolve(mode, root=".", out_dir=None):
    root = os.path.abspath(os.path.expanduser(root))
    if not out_dir:
        return root
    p = os.path.expanduser(out_dir)
    p = os.path.abspath(p if os.path.isabs(p) else os.path.join(root, p))
    os.makedirs(p, exist_ok=True)
    return p


def report_candidates(name, root="."):
    """분석 보고서 이름 → 존재하는 <root>/<name>.docx|pdf 경로 목록."""
    root = os.path.abspath(os.path.expanduser(root))
    stem = name[:-5] if name.endswith(".docx") else name[:-4] if name.endswith(".pdf") else name
    return [p for p in (os.path.join(root, stem + e) for e in (".docx", ".pdf")) if os.path.isfile(p)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=MODES)
    ap.add_argument("--root", default=".")
    ap.add_argument("--out-dir")
    a = ap.parse_args()
    print(resolve(a.mode, a.root, a.out_dir))


if __name__ == "__main__":
    main()
