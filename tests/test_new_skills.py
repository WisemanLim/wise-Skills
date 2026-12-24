#!/usr/bin/env python3
"""Offline regression for the skills added in wise-Skills 1.0: token report · wise sync/shorten · media prep · career docs."""
import json, os, shutil, subprocess, sys, tempfile, unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SK = os.path.join(ROOT, "skills")
WISE = os.path.join(ROOT, "bin", "wise")


def run(*a, **kw):
    return subprocess.run(a, capture_output=True, text=True, **kw)


class TokenReport(unittest.TestCase):
    def test_claude_codex_dedupe_modules_conservation(self):
        t = tempfile.mkdtemp(); home = os.path.join(t, "home"); ws = os.path.realpath(os.path.join(t, "ws"))
        os.makedirs(os.path.join(ws, "api", "src")); open(os.path.join(ws, "api", "src", "a.py"), "w").close()
        enc = "".join(c if c.isalnum() else "-" for c in ws)
        cdir = os.path.join(home, ".claude", "projects", enc); os.makedirs(cdir)
        u = {"input_tokens": 10, "cache_read_input_tokens": 100, "cache_creation_input_tokens": 5, "output_tokens": 7}
        lines = [
            {"type": "user", "cwd": ws, "sessionId": "s1", "timestamp": "2026-12-01T00:00:00Z", "message": {"role": "user", "content": "api 모듈 오류 수정해줘"}},
            # same message id twice (streaming snapshot) → counted once
            {"type": "assistant", "cwd": ws, "sessionId": "s1", "timestamp": "2026-12-01T00:00:01Z",
             "message": {"id": "m1", "model": "claude-x", "usage": u, "content": [{"type": "tool_use", "name": "Edit", "input": {"file_path": os.path.join(ws, "api/src/a.py")}}]}},
            {"type": "assistant", "cwd": ws, "sessionId": "s1", "timestamp": "2026-12-01T00:00:01Z", "message": {"id": "m1", "model": "claude-x", "usage": u, "content": []}},
            {"type": "assistant", "cwd": "/elsewhere", "sessionId": "s1", "timestamp": "2026-12-01T00:00:02Z", "message": {"id": "m2", "model": "claude-x", "usage": u, "content": []}},
        ]
        open(os.path.join(cdir, "s1.jsonl"), "w").write("\n".join(json.dumps(x) for x in lines) + "\n")
        xdir = os.path.join(home, ".codex", "sessions", "2026", "12", "01"); os.makedirs(xdir)
        cx = [{"type": "session_meta", "payload": {"id": "c1", "cwd": ws}},
              {"type": "turn_context", "payload": {"cwd": ws, "model": "gpt-x"}},
              {"type": "response_item", "timestamp": "2026-12-01T01:00:00Z", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "새 기능 구현"}]}},
              {"type": "response_item", "payload": {"type": "custom_tool_call", "name": "apply_patch", "input": "*** Update File: api/src/a.py"}},
              {"type": "token_usage_record", "timestamp": "2026-12-01T01:00:01Z", "payload": {"response_id": "r1", "usage": {"input_tokens": 200, "cached_input_tokens": 150, "output_tokens": 20, "reasoning_output_tokens": 5}}},
              {"type": "token_usage_record", "timestamp": "2026-12-01T01:00:01Z", "payload": {"response_id": "r1", "usage": {"input_tokens": 200, "cached_input_tokens": 150, "output_tokens": 20}}}]
        open(os.path.join(xdir, "rollout-c1.jsonl"), "w").write("\n".join(json.dumps(x) for x in cx) + "\n")
        p = run(sys.executable, os.path.join(SK, "reporting-token-usage", "scripts", "token_report.py"), "--root", ws, "--home", home, "--out", t, "--json")
        self.assertEqual(p.returncode, 0, p.stderr)
        r = json.loads(p.stdout)
        self.assertEqual(r["conservation"], "PASS")
        self.assertEqual(r["total_tokens"], (115 + 7) + (200 + 20))      # m1 once, m2 out of scope, r1 once
        data = json.load(open(os.path.join(t, "TOKEN-REPORT.json")))
        self.assertEqual({x["module"] for x in data["rows"]}, {"api"})
        self.assertEqual({x["work"] for x in data["rows"]}, {"오류 수정·안정화", "신규 개발"})
        md = open(os.path.join(t, "TOKEN-REPORT.md"), encoding="utf-8").read()
        for h in ("## 5. 모듈별", "## 7. 작업 유형별", "## 10. 작업 항목"): self.assertIn(h, md)
        shutil.rmtree(t)


class WiseFileTasks(unittest.TestCase):
    def test_sync_recycle_and_excludes(self):
        if not shutil.which("rsync"): self.skipTest("rsync missing")
        t = tempfile.mkdtemp(); src, dst = os.path.join(t, "src"), os.path.join(t, "dst")
        os.makedirs(os.path.join(src, "node_modules")); open(os.path.join(src, "a"), "w").write("1"); open(os.path.join(src, "node_modules", "x"), "w").close()
        env = dict(os.environ, WISE_SYNC_EXCLUDES=os.path.join(t, "excl"))
        self.assertEqual(run("bash", WISE, "sync", src + "/", dst, env=env).returncode, 0)
        self.assertTrue(os.path.exists(os.path.join(dst, "a"))); self.assertFalse(os.path.exists(os.path.join(dst, "node_modules")))
        os.remove(os.path.join(src, "a"))
        run("bash", WISE, "sync", src + "/", dst, env=env)
        self.assertTrue(os.path.exists(os.path.join(dst, ".recycle", "a")))
        run("bash", WISE, "sync", "--add-exclude", "*.log", env=env)
        self.assertIn("*.log", open(os.path.join(t, "excl")).read().split())
        shutil.rmtree(t)

    def test_shorten_dry_run_and_apply(self):
        # 187 bytes with a lower limit: Linux file systems cannot even create names over 255 bytes
        t = tempfile.mkdtemp(); name = "가" * 60 + ".webloc"; open(os.path.join(t, name), "w").close()
        run("bash", WISE, "shorten", "--dry-run", "--max-bytes", "120", t)
        self.assertTrue(os.path.exists(os.path.join(t, name)))
        run("bash", WISE, "shorten", "--max-bytes", "120", t)
        left = os.listdir(t)
        self.assertEqual(len(left), 1); self.assertLessEqual(len(left[0].encode()), 120); self.assertTrue(left[0].endswith(".webloc"))
        shutil.rmtree(t)


class MediaPrep(unittest.TestCase):
    def test_local_clip_with_sidecar_subtitles(self):
        if not shutil.which("ffmpeg"): self.skipTest("ffmpeg missing")
        t = tempfile.mkdtemp(); clip = os.path.join(t, "clip.mp4")
        run("ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "color=red:s=160x120:d=3", "-f", "lavfi", "-i", "color=blue:s=160x120:d=3",
            "-filter_complex", "[0][1]concat=n=2:v=1:a=0[v]", "-map", "[v]", clip)
        open(os.path.join(t, "clip.vtt"), "w").write("WEBVTT\n\n00:00:00.500 --> 00:00:02.000\n첫 장면\n\n00:00:03.500 --> 00:00:05.000\n둘째 장면\n")
        p = run(sys.executable, os.path.join(SK, "analyzing-media", "scripts", "media_prep.py"), clip, "--out", t, "--slug", "Test-Clip", "--every", "2")
        self.assertEqual(p.returncode, 0, p.stderr)
        A = os.path.join(t, "Test-Clip_assets", "part01")
        self.assertIn("[00:00:03] 둘째 장면", open(os.path.join(A, "transcript.md"), encoding="utf-8").read())
        self.assertGreaterEqual(len(os.listdir(os.path.join(A, "frames"))), 2)
        shutil.rmtree(t)


class CareerDocs(unittest.TestCase):
    def test_build_and_lint(self):
        try:
            import docx, pptx  # noqa
        except ImportError:
            self.skipTest("python-docx/python-pptx missing (run with WS_TEST_PY venv)")
        t = tempfile.mkdtemp(); c = os.path.join(t, "c.json")
        json.dump({"applicant": {"name": "홍길동"}, "target": {"company": "예시", "role": "백엔드"}, "headline": "h",
                   "experience": [{"company": "A", "role": "r", "period": "2020", "achievements": ["MTTR 6시간→20분", "품질 개선"]}],
                   "cover_letter": [{"heading": "지원 동기", "body": "본문"}]}, open(c, "w"), ensure_ascii=False)
        p = run(sys.executable, os.path.join(SK, "tailoring-job-applications", "scripts", "build_career_docs.py"), c, "--out", t, "--no-pdf")
        self.assertEqual(p.returncode, 0, p.stderr)
        r = json.loads(p.stdout)
        self.assertEqual(len(r["files"]), 4); self.assertEqual(r["sentences_without_numbers"], ["A: 품질 개선"])
        e = os.path.join(t, "e.json")
        json.dump({"applicant": {"name": "Hong"}, "target": {"company": "Ex", "role": "Engineer"}, "headline": "Planning·Ops",
                   "experience": [{"company": "Google(Seoul)", "role": "r", "period": "2022~2023", "achievements": ["Cut MTTR 6h to 20m"]},
                                  {"company": "B", "role": "r", "period": "Mar 2022 – Dec 2023", "achievements": ["Cut cost 20%"]}]}, open(e, "w"))
        p = run(sys.executable, os.path.join(SK, "tailoring-job-applications", "scripts", "build_career_docs.py"), e, "--out", t, "--no-pdf", "--lang", "en")
        self.assertEqual(p.returncode, 0, p.stderr)
        r = json.loads(p.stdout); iss = "\n".join(r["punctuation_issues"])
        self.assertTrue(all(k in iss for k in ("가운뎃점", "물결표", "괄호")), iss)
        self.assertNotIn("Dec 2023", iss)
        self.assertTrue(any(f.endswith("_Resume.docx") for f in r["files"]))
        shutil.rmtree(t)


class StackRanking(unittest.TestCase):
    R = os.path.join(SK, "recommending-tech-stack")

    def rank(self, *a):
        p = run(sys.executable, os.path.join(self.R, "scripts", "rank_stack.py"), *a, "--json")
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)

    def test_data_integrity(self):
        M = json.load(open(os.path.join(self.R, "references", "language-matrix.json"), encoding="utf-8"))
        C = json.load(open(os.path.join(self.R, "references", "reference-codebases.json"), encoding="utf-8"))
        profiles = {f[:-5] for f in os.listdir(os.path.join(self.R, "references", "profiles")) if f.endswith(".yaml")}
        domains = {f[:-5] for f in os.listdir(os.path.join(self.R, "references", "domains")) if f.endswith(".yaml") and not f.startswith("_")}
        for lid, L in M["languages"].items():
            self.assertEqual(set(L["scores"]), set(M["criteria"]), lid)
            self.assertTrue(all(1 <= v <= 5 for v in L["scores"].values()), lid)
            self.assertTrue(set(L["profiles"]) <= profiles, (lid, L["profiles"]))
        self.assertAlmostEqual(sum(M["weights"]["default"].values()), 1.0, places=6)
        self.assertEqual(set(M["domain_hints"]), domains)                 # every domain overlay has a deployment hint
        self.assertTrue(domains <= set(C["domains"]))                     # … and reference codebases
        for r in (x for d in C["domains"].values() for x in d["codebases"]):
            self.assertTrue(r["repo"].count("/") == 1 and isinstance(r["stars"], int), r)

    def test_mode_role_and_policy(self):
        internet, closed = self.rank("--domain", "ict-saas", "--mode", "internet"), self.rank("--domain", "ict-saas", "--mode", "closed")
        self.assertGreater(closed["weights"]["airgap"], internet["weights"]["airgap"])
        self.assertLess(closed["weights"]["vibe_coding"], internet["weights"]["vibe_coding"])
        roles = {p["role"]: p["pick"] for p in self.rank("--domain", "finance")["roles"]}
        self.assertEqual(roles["web"], "typescript"); self.assertEqual(roles["ml"], "python")
        self.assertIn(roles["core"], ("rust", "go")); self.assertIn(roles["api"], ("go", "typescript", "rust"))
        self.assertNotIn("swift", [r["id"] for r in self.rank("--domain", "finance")["ranking"]])   # mobile-only langs excluded without mobile role
        team = self.rank("--domain", "ict-saas", "--team", "java")
        self.assertEqual(next(r for r in team["ranking"] if r["id"] == "java")["team_bonus"], 0.25)
        plain = self.rank("--no-priority")
        self.assertTrue(all(r["priority_bonus"] == 0 for r in plain["ranking"]))
        self.assertTrue(self.rank("--domain", "media-gaming")["codebases"])
        p = run(sys.executable, os.path.join(self.R, "scripts", "rank_stack.py"), "--domain", "nope")
        self.assertNotEqual(p.returncode, 0)


if __name__ == "__main__":
    unittest.main()
