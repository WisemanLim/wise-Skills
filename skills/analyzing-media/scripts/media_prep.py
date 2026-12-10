#!/usr/bin/env python3
"""analyzing-media 준비 단계 — 영상/음원 입력 → 메타데이터 · 자막/전사(타임스탬프) · 장면 캡처 · 인덱스.

입력: URL(YouTube 등 yt-dlp 지원 사이트) 또는 로컬 영상/음원 파일. 여러 개 = 시리즈(1편, 2편 …) 순서대로.
출력: <out>/<slug>_assets/
        partNN/meta.json        제목·채널·길이·업로드일·URL·챕터
        partNN/transcript.md    [hh:mm:ss] 문장 (자막 우선 → 없으면 whisper 전사)
        partNN/frames/*.jpg      장면 전환 캡처(+ 일정 간격 보충), 파일명 = 시각
        partNN/frames.tsv       시각(초) · hh:mm:ss · 파일
        INDEX.json              전체 요약(제목, slug, 파트별 길이·캡처 수·전사 출처)
slug: 제목(시리즈면 1편 제목의 공통 부분)을 영어/ASCII 로 — 공백 등은 '-'. --slug 로 직접 지정 가능(에이전트가 영어 제목을 정해 넘긴다).

도구: yt-dlp · ffmpeg/ffprobe (필수, URL 은 yt-dlp) · 전사: mlx_whisper | whisper | whisper-cli(whisper.cpp) | faster-whisper (자막이 없을 때만).
사용: media_prep.py <url|file>... [--out DIR] [--slug NAME] [--lang ko] [--scene 0.35] [--every 60] [--max-frames 80] [--keep-media]
"""
import argparse, glob, json, os, re, shutil, subprocess, sys, unicodedata


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def need(tool):
    if not shutil.which(tool):
        sys.exit(f"ERROR: {tool} 가 필요합니다 — macOS: brew install {tool} · Debian: apt-get install {tool} · pip: pip install {tool}")


def slugify(text):
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    t = re.sub(r"[^A-Za-z0-9.+#]+", "-", t).strip("-.")
    return re.sub(r"-{2,}", "-", t)[:120] or "media-report"


def hms(sec):
    sec = int(round(sec)); return f"{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


def vtt_to_lines(path):
    """VTT/SRT → [(sec, text)] — 자동 자막의 누적 중복 줄 제거."""
    out, last, t0 = [], "", None
    for block in re.split(r"\n\s*\n", open(path, encoding="utf-8", errors="ignore").read()):
        m = re.search(r"(\d+):(\d+):(\d+)[.,](\d+)\s+-->", block) or re.search(r"(\d+):(\d+)[.,](\d+)\s+-->", block)
        if not m: continue
        g = [int(x) for x in m.groups()]
        t0 = g[0] * 3600 + g[1] * 60 + g[2] if len(g) == 4 else g[0] * 60 + g[1]
        lines = [re.sub(r"<[^>]+>", "", l).strip() for l in block.splitlines()[block.splitlines().index(next(l for l in block.splitlines() if "-->" in l)) + 1:]]
        for l in lines:
            if l and l != last and not (out and l in out[-1][1]):
                out.append((t0, l)); last = l
    return out


def transcribe(media, work, lang):
    """자막이 없을 때 — 설치된 whisper 계열 하나로 전사. [(sec, text)] 또는 None."""
    os.makedirs(work, exist_ok=True)
    wav = os.path.join(work, "audio.wav")
    sh(["ffmpeg", "-y", "-i", media, "-vn", "-ac", "1", "-ar", "16000", wav])
    tries = []
    if shutil.which("mlx_whisper"):
        tries.append(["mlx_whisper", wav, "--language", lang, "--output-format", "vtt", "--output-dir", work])
    if shutil.which("whisper"):
        tries.append(["whisper", wav, "--language", lang, "--output_format", "vtt", "--output_dir", work, "--model", "small"])
    if shutil.which("whisper-cli") and os.environ.get("WHISPER_CPP_MODEL"):
        tries.append(["whisper-cli", "-m", os.environ["WHISPER_CPP_MODEL"], "-l", lang, "-ovtt", "-of", os.path.join(work, "audio"), wav])
    for cmd in tries:
        if sh(cmd).returncode == 0:
            v = sorted(glob.glob(os.path.join(work, "*.vtt")))
            if v: return vtt_to_lines(v[0]), cmd[0]
    try:
        from faster_whisper import WhisperModel  # noqa
        segs, _ = WhisperModel("small", compute_type="int8").transcribe(wav, language=lang)
        return [(s.start, s.text.strip()) for s in segs], "faster-whisper"
    except Exception:
        return None, None


def capture(video, fdir, duration, scene, every, max_frames):
    """장면 전환(select=gt(scene,X)) 캡처 + 간격 보충 → [(sec, file)] (최대 max_frames, 균등 추림)."""
    os.makedirs(fdir, exist_ok=True)
    p = sh(["ffmpeg", "-hide_banner", "-i", video, "-vf", f"select='gt(scene,{scene})',showinfo,scale=1280:-2",
            "-vsync", "vfr", "-q:v", "3", os.path.join(fdir, "s_%04d.jpg")])
    times = [float(x) for x in re.findall(r"pts_time:([0-9.]+)", p.stderr)]
    shots = list(zip(times, sorted(glob.glob(os.path.join(fdir, "s_*.jpg")))))
    have = [t for t, _ in shots]
    t = 0.0
    while t < duration:                                    # 간격 보충: 장면 캡처가 없는 구간
        if not any(abs(t - h) < every / 2 for h in have):
            f = os.path.join(fdir, f"i_{int(t):06d}.jpg")
            sh(["ffmpeg", "-y", "-ss", str(t), "-i", video, "-frames:v", "1", "-vf", "scale=1280:-2", "-q:v", "3", f])
            if os.path.exists(f): shots.append((t, f))
        t += every
    shots.sort()
    if len(shots) > max_frames:
        keep = {round(i * (len(shots) - 1) / (max_frames - 1)) for i in range(max_frames)}
        for i, (_, f) in enumerate(shots):
            if i not in keep: os.remove(f)
        shots = [s for i, s in enumerate(shots) if i in keep]
    out = []
    for sec, f in shots:                                   # 파일명 = 시각
        nf = os.path.join(fdir, f"{hms(sec).replace(':', '-')}.jpg")
        if f != nf:
            if os.path.exists(nf): os.remove(f); continue
            os.rename(f, nf)
        out.append((sec, nf))
    return out


def prep_part(src, pdir, a):
    os.makedirs(pdir, exist_ok=True)
    meta, subs, media = {"source": src}, None, src
    if re.match(r"^https?://", src):
        need("yt-dlp")
        j = sh(["yt-dlp", "-J", "--no-playlist", src])
        if j.returncode != 0: sys.exit(f"ERROR: yt-dlp 메타데이터 실패: {src}\n{j.stderr[-800:]}")
        info = json.loads(j.stdout)
        meta.update({k: info.get(k) for k in ("id", "title", "channel", "uploader", "upload_date", "duration", "webpage_url", "description", "chapters", "language")})
        sh(["yt-dlp", "--no-playlist", "--skip-download", "--write-subs", "--write-auto-subs", "--sub-langs", f"{a.lang}.*,{a.lang},en.*,en",
            "--sub-format", "vtt", "-o", os.path.join(pdir, "sub.%(ext)s"), src])
        vtts = sorted(glob.glob(os.path.join(pdir, "sub*.vtt")), key=lambda p: (f".{a.lang}" not in p, "orig" not in p, p))
        if vtts: subs = (vtt_to_lines(vtts[0]), "자막:" + os.path.basename(vtts[0]))
        media = os.path.join(pdir, "media.mp4")
        d = sh(["yt-dlp", "--no-playlist", "-f", "bv*[height<=720]+ba/b[height<=720]/b", "--merge-output-format", "mp4", "-o", media, src])
        if d.returncode != 0 or not os.path.exists(media): sys.exit(f"ERROR: 영상 다운로드 실패: {src}\n{d.stderr[-800:]}")
    else:
        if not os.path.isfile(src): sys.exit(f"ERROR: 파일 없음: {src}")
        meta["title"] = os.path.splitext(os.path.basename(src))[0]
        side = [p for p in glob.glob(os.path.splitext(src)[0] + "*") if p.endswith((".vtt", ".srt"))]
        if side: subs = (vtt_to_lines(side[0]), "자막:" + os.path.basename(side[0]))
    pr = sh(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type", "-of", "json", media])
    pj = json.loads(pr.stdout or "{}")
    dur = float(pj.get("format", {}).get("duration") or meta.get("duration") or 0)
    has_video = any(s.get("codec_type") == "video" for s in pj.get("streams", []))
    meta.update(duration=dur, has_video=has_video)
    if not subs or not subs[0]:
        lines, eng = transcribe(media, os.path.join(pdir, "_whisper"), a.lang)
        subs = (lines, "전사:" + eng) if lines else ([], "없음 — whisper 계열 미설치(pip install mlx-whisper | openai-whisper | faster-whisper)")
    with open(os.path.join(pdir, "transcript.md"), "w", encoding="utf-8") as f:
        f.write(f"# {meta.get('title')}\n\n> 출처: {meta.get('webpage_url') or src} · 길이 {hms(dur)} · 전사 출처: {subs[1]}\n\n")
        f.writelines(f"[{hms(t)}] {x}\n" for t, x in subs[0])
    frames = capture(media, os.path.join(pdir, "frames"), dur, a.scene, a.every, a.max_frames) if has_video else []
    with open(os.path.join(pdir, "frames.tsv"), "w", encoding="utf-8") as f:
        f.write("sec\ttime\tfile\n"); f.writelines(f"{s:.1f}\t{hms(s)}\t{os.path.relpath(p, pdir)}\n" for s, p in frames)
    meta.update(transcript_source=subs[1], transcript_lines=len(subs[0]), frames=len(frames))
    json.dump(meta, open(os.path.join(pdir, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not a.keep_media and media != src:
        for p in [media] + glob.glob(os.path.join(pdir, "_whisper", "audio.wav")): os.path.exists(p) and os.remove(p)
    return meta


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+"); ap.add_argument("--out", default=os.getcwd()); ap.add_argument("--slug")
    ap.add_argument("--lang", default="ko"); ap.add_argument("--scene", type=float, default=0.35)
    ap.add_argument("--every", type=float, default=60.0, help="장면 캡처가 없는 구간의 보충 간격(초)")
    ap.add_argument("--max-frames", type=int, default=80); ap.add_argument("--keep-media", action="store_true")
    a = ap.parse_args()
    need("ffmpeg"); need("ffprobe")
    out = os.path.abspath(os.path.expanduser(a.out)); os.makedirs(out, exist_ok=True)
    tmp = os.path.join(out, ".media_prep_tmp"); parts = []
    for i, src in enumerate(a.inputs, 1):
        parts.append(prep_part(src, os.path.join(tmp, f"part{i:02d}"), a))
    slug = a.slug or slugify(parts[0].get("title") or "")
    if not a.slug and len(slug) < 8: slug = "media-" + (parts[0].get("id") or slugify(os.path.basename(a.inputs[0])) or "report")   # 비 ASCII 제목 — 에이전트가 --slug 로 영어 제목을 주는 것이 원칙
    A = os.path.join(out, slug + "_assets")
    if os.path.exists(A): shutil.rmtree(A)
    os.rename(tmp, A)
    idx = {"slug": slug, "report": os.path.join(out, slug + ".md"), "assets": A,
           "parts": [{"part": i, "title": p.get("title"), "url": p.get("webpage_url") or p.get("source"), "duration": hms(p["duration"]),
                      "frames": p["frames"], "transcript": p["transcript_source"], "lines": p["transcript_lines"]} for i, p in enumerate(parts, 1)]}
    json.dump(idx, open(os.path.join(A, "INDEX.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(idx, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
