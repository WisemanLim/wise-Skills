#!/usr/bin/env node
// wise-Skills CLI — npx installer (macOS · Linux · Windows, no dependencies).
//   npx wise-skills@latest install [--client ids|all|detected] [--scope user|project] [--dir path] [--skills list] [--dry-run] [--force] [-y]
//   npx wise-skills uninstall | list | doctor | zip [dir]
//   npx github:WisemanLim/wise-Skills install      (before an npm release)
// Same client registry as install.sh (skill roots follow REA's SupportedClients.ts, github.com/morluto/rea).
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import readline from "node:readline";
import zlib from "node:zlib";

const PKG_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const SKILLS_DIR = path.join(PKG_ROOT, "skills");
const MARKER = ".wise-skills";
const VERSION = JSON.parse(fs.readFileSync(path.join(PKG_ROOT, "package.json"), "utf8")).version;
const HOME = os.homedir();
const ENV = process.env;
const CFG = ENV.XDG_CONFIG_HOME || path.join(HOME, ".config");
const APPDATA = ENV.APPDATA || "";
// older skill names (wise-Skills 1 · wise-vibe-*) — removed only when we / wise-vibe-skills / wise-vibe-plugin created them
const LEGACY_MARKERS = [".wise-vibe-skills"];
const LEGACY_SKILLS = ["ws-review", "ws-report", "ws-tools", "ws-token-report", "ws-session-backup", "ws-media-report", "ws-career-docs", "ws-dev-prd", "ws-dev-recommend", "ws-dev-scaffold", "ws-dev-implement", "ws-dev-test", "ws-dev-review", "ws-dev-living-doc", "ws-dev-reverse-prd", "ws-dev-ui-design", "ws-dev-standardize", "wvs-review", "wvs-report", "wvs-tools", "wds-prd", "wds-recommend", "wds-scaffold", "wds-implement", "wds-test", "wds-review",
  "wds-living-doc", "wds-reverse-prd", "wds-ui-design", "wds-standardize", "analysis-source", "in-depth-review", "create-guide4junior", "code-review-by-levels", "totally-analysis-based-on-star",
  "convert-to-pdf", "ref-sh", "oss-clone-analysis", "attachment-deep-analysis", "requirement-based-prd", "wise-report-kit"];

const claudeHome = () => ENV.CLAUDE_CONFIG_DIR || path.join(HOME, ".claude");
const shared = () => path.join(HOME, ".agents", "skills");
const CLIENTS = [
  { id: "claude-code", name: "Claude Code", cmds: ["claude"], dirs: () => [claudeHome()], root: () => path.join(claudeHome(), "skills"), proj: ".claude/skills" },
  { id: "claude-desktop", name: "Claude Desktop", cmds: [], dirs: () => ["/Applications/Claude.app", path.join(HOME, "Library/Application Support/Claude"), path.join(CFG, "Claude"), APPDATA && path.join(APPDATA, "Claude")],
    root: () => path.join(claudeHome(), "skills"), proj: null, zip: true },
  { id: "codex", name: "Codex", cmds: ["codex"], dirs: () => [ENV.CODEX_HOME || path.join(HOME, ".codex")], root: shared, proj: ".agents/skills" },
  { id: "cursor", name: "Cursor", cmds: ["cursor", "cursor-agent"], dirs: () => [path.join(HOME, ".cursor")], root: shared, proj: ".agents/skills" },
  { id: "gemini-cli", name: "Gemini CLI", cmds: ["gemini"], dirs: () => [path.join(ENV.GEMINI_CLI_HOME || HOME, ".gemini")],
    root: () => path.join(ENV.GEMINI_CLI_HOME || HOME, ".agents", "skills"), proj: ".agents/skills" },
  { id: "windsurf", name: "Windsurf", cmds: ["windsurf"], dirs: () => [path.join(HOME, ".codeium", "windsurf")], root: shared, proj: ".agents/skills" },
  { id: "devin", name: "Devin", cmds: ["devin"], dirs: () => [path.join(CFG, "devin")], root: shared, proj: ".agents/skills" },
  { id: "opencode", name: "OpenCode", cmds: ["opencode"], dirs: () => [path.join(CFG, "opencode")], root: shared, proj: ".agents/skills" },
  { id: "antigravity", name: "Antigravity", cmds: ["antigravity"], dirs: () => ["/Applications/Antigravity.app", path.join(HOME, ".gemini", "antigravity")],
    root: () => path.join(HOME, ".gemini", "config", "skills"), proj: ".agents/skills" },
  { id: "copilot-cli", name: "GitHub Copilot CLI", cmds: ["copilot"], dirs: () => [path.join(HOME, ".copilot")], root: shared, proj: ".agents/skills" },
  { id: "commandcode", name: "Command Code", cmds: ["commandcode", "command-code"], dirs: () => [path.join(HOME, ".commandcode")], root: shared, proj: ".agents/skills" },
  { id: "grok-build", name: "Grok Build", cmds: ["grok"], dirs: () => [ENV.GROK_HOME || path.join(HOME, ".grok")], root: shared, proj: ".agents/skills" },
  { id: "omp", name: "OMP", cmds: ["omp"], dirs: () => [path.join(HOME, ".omp")], root: shared, proj: ".agents/skills" },
  { id: "vscode", name: "VS Code", cmds: ["code"], dirs: () => [path.join(HOME, ".vscode")], root: shared, proj: ".agents/skills" },
];

// ------------------------------------------------------------------ helpers
const exists = (p) => { try { fs.accessSync(p); return true; } catch { return false; } };
function hasCmd(cmd) {
  const exts = process.platform === "win32" ? (ENV.PATHEXT || ".EXE;.CMD;.BAT").split(";") : [""];
  return (ENV.PATH || "").split(path.delimiter).some((d) => d && exts.some((e) => exists(path.join(d, cmd + e))));
}
const detected = (c) => c.cmds.some(hasCmd) || c.dirs().filter(Boolean).some(exists);
const allSkills = () => fs.readdirSync(SKILLS_DIR).filter((s) => exists(path.join(SKILLS_DIR, s, "SKILL.md"))).sort();

function parseArgs(argv) {
  const o = { cmd: "install", client: "detected", scope: "user", dir: "", skills: "all", dryRun: false, force: false, yes: false, zipDir: "", binDir: "" };
  const a = [...argv];
  if (a[0] && !a[0].startsWith("-")) o.cmd = a.shift();
  while (a.length) {
    let k = a.shift(), v;
    if (k.includes("=")) [k, v] = [k.slice(0, k.indexOf("=")), k.slice(k.indexOf("=") + 1)];
    const need = () => { const x = v ?? a.shift(); if (x === undefined) die(`${k} needs a value`); return x; };
    switch (k) {
      case "--client": o.client = need(); break;
      case "--scope": o.scope = need(); break;
      case "--dir": o.dir = need(); break;
      case "--skills": o.skills = need(); break;
      case "--bin-dir": o.binDir = need(); break;
      case "--desktop-zip": o.zipDir = v ?? (a[0] && !a[0].startsWith("-") ? a.shift() : path.join(HOME, "Downloads", "wise-skills-desktop")); break;
      case "--dry-run": o.dryRun = true; break;
      case "--force": o.force = true; break;
      case "-y": case "--yes": o.yes = true; break;
      case "-h": case "--help": o.cmd = "help"; break;
      case "-v": case "--version": o.cmd = "version"; break;
      default:
        if (o.cmd === "zip" && !k.startsWith("-")) o.zipDir = k; else die(`unknown option: ${k} (see --help)`);
    }
  }
  if (!["user", "project"].includes(o.scope)) die("--scope must be user or project");
  return o;
}
function die(msg) { console.error(`wise-skills: ${msg}`); process.exit(1); }

function selectedSkills(o) {
  if (o.skills === "all") return allSkills();
  const out = o.skills.split(",").map((s) => s.trim()).filter(Boolean);
  out.forEach((s) => exists(path.join(SKILLS_DIR, s, "SKILL.md")) || die(`unknown skill: ${s} (try list)`));
  return out;
}
function selectedClients(o) {
  if (o.client === "all") return CLIENTS;
  if (o.client === "detected") {
    const d = CLIENTS.filter(detected);
    return d.length ? d : CLIENTS.filter((c) => ["claude-code", "codex"].includes(c.id));
  }
  return o.client.split(",").map((id) => CLIENTS.find((c) => c.id === id.trim()) || die(`unknown client: ${id} (try list)`));
}
function rootOf(c, o) {
  if (o.scope === "project") return c.proj ? path.resolve(c.proj) : null;
  return c.root();
}
function destinations(o) {
  if (o.dir) return [path.resolve(o.dir)];
  return [...new Set(selectedClients(o).map((c) => rootOf(c, o)).filter(Boolean))];
}
async function confirm(o, q) {
  if (o.yes || !process.stdin.isTTY) return true;
  const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
  const a = await new Promise((r) => rl.question(`${q} [Y/n] `, r)); rl.close();
  return !/^n/i.test(a.trim());
}
function copyDir(src, dst) {
  fs.mkdirSync(dst, { recursive: true });
  for (const e of fs.readdirSync(src, { withFileTypes: true })) {
    if ([".DS_Store", "__pycache__", ".venv"].includes(e.name)) continue;
    const s = path.join(src, e.name), d = path.join(dst, e.name);
    if (e.isDirectory()) copyDir(s, d);
    else { fs.copyFileSync(s, d); fs.chmodSync(d, fs.statSync(s).mode); }
  }
}

// ------------------------------------------------------------------ zip (Claude Desktop upload; deflate, no deps)
const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
const crc32 = (b) => { let c = 0xffffffff; for (const x of b) c = CRC[(c ^ x) & 0xff] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
function walk(dir, base = dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
    if ([".DS_Store", "__pycache__", ".venv", MARKER].includes(e.name)) return [];
    const p = path.join(dir, e.name);
    return e.isDirectory() ? walk(p, base) : [p];
  });
}
function writeZip(srcDir, prefix, out) {
  const locals = [], centrals = []; let off = 0;
  for (const f of walk(srcDir)) {
    const name = Buffer.from(path.posix.join(prefix, path.relative(srcDir, f).split(path.sep).join("/")));
    const data = fs.readFileSync(f), comp = zlib.deflateRawSync(data), crc = crc32(data);
    const lh = Buffer.alloc(30); lh.writeUInt32LE(0x04034b50, 0); lh.writeUInt16LE(20, 4); lh.writeUInt16LE(0x0800, 6); lh.writeUInt16LE(8, 8);
    lh.writeUInt32LE(0, 10); lh.writeUInt32LE(crc, 14); lh.writeUInt32LE(comp.length, 18); lh.writeUInt32LE(data.length, 22); lh.writeUInt16LE(name.length, 26);
    const ch = Buffer.alloc(46); ch.writeUInt32LE(0x02014b50, 0); ch.writeUInt16LE(20, 4); ch.writeUInt16LE(20, 6); ch.writeUInt16LE(0x0800, 8); ch.writeUInt16LE(8, 10);
    ch.writeUInt32LE(0, 12); ch.writeUInt32LE(crc, 16); ch.writeUInt32LE(comp.length, 20); ch.writeUInt32LE(data.length, 24); ch.writeUInt16LE(name.length, 28); ch.writeUInt32LE(off, 42);
    locals.push(lh, name, comp); centrals.push(ch, name); off += 30 + name.length + comp.length;
  }
  const cd = Buffer.concat(centrals), end = Buffer.alloc(22);
  end.writeUInt32LE(0x06054b50, 0); end.writeUInt16LE(centrals.length / 2, 8); end.writeUInt16LE(centrals.length / 2, 10); end.writeUInt32LE(cd.length, 12); end.writeUInt32LE(off, 16);
  fs.writeFileSync(out, Buffer.concat([...locals, cd, end]));
}
function buildZips(o, dir) {
  if (o.dryRun) return console.log(`  would write Claude Desktop zips → ${dir}`);
  fs.mkdirSync(dir, { recursive: true });
  for (const s of selectedSkills(o)) writeZip(path.join(SKILLS_DIR, s), s, path.join(dir, `${s}.zip`));
  console.log(`  ✓ Claude Desktop zips → ${dir} (Settings › Capabilities › Skills › Upload; enable Code execution)`);
}

// ------------------------------------------------------------------ commands
function list(o) {
  console.log(`wise-Skills ${VERSION} — ${SKILLS_DIR}\n\nSkills:`);
  allSkills().forEach((s) => console.log(`  - ${s}`));
  console.log(`\nClients (scope=${o.scope}):`);
  for (const c of CLIENTS) console.log(`  ${c.id.padEnd(15)} ${c.name.padEnd(20)} ${(detected(c) ? "detected" : "-").padEnd(9)} ${rootOf(c, o) || "(zip upload)"}`);
}
async function install(o) {
  const roots = destinations(o), skills = selectedSkills(o), clients = selectedClients(o);
  console.log(`wise-Skills ${VERSION} · install · scope=${o.scope} · clients: ${clients.map((c) => c.id).join(" ")}`);
  console.log(`skills: ${skills.join(" ")}\ndestinations:\n${roots.map((r) => "  " + r).join("\n")}`);
  if (!o.dryRun && !(await confirm(o, "Install now?"))) die("cancelled");
  for (const root of roots) {
    for (const s of skills) {
      const dst = path.join(root, s);
      if (exists(dst) && !exists(path.join(dst, MARKER)) && !o.force) { console.warn(`warn: skip ${dst} (exists, not installed by wise-Skills; use --force)`); continue; }
      if (o.dryRun) { console.log(`  would copy ${s} → ${dst}`); continue; }
      fs.rmSync(dst, { recursive: true, force: true });
      copyDir(path.join(SKILLS_DIR, s), dst);
      fs.writeFileSync(path.join(dst, MARKER), `name=${s}\nversion=${VERSION}\nsource=npm:wise-skills\ninstalled=${new Date().toISOString()}\n`);
      console.log(`  ✓ ${s} → ${dst}`);
    }
    installAgents(o, root);
    for (const s of LEGACY_SKILLS) {            // remove older folders we created; never touch others
      const d = path.join(root, s);
      if (!isOursLegacy(d)) continue;
      if (o.dryRun) console.log(`  would remove legacy ${d} (superseded by wise-Skills 2)`);
      else { fs.rmSync(d, { recursive: true, force: true }); console.log(`  ✗ legacy ${s} removed (superseded by wise-Skills 2)`); }
    }
    if (root.endsWith(path.join(".claude", "skills"))) {
      const cmdDir = path.join(path.dirname(root), "commands");
      const found = LEGACY_SKILLS.filter((s) => exists(path.join(cmdDir, `${s}.md`)));
      if (found.length) console.warn(`warn: legacy slash commands in ${cmdDir}: ${found.join(" ")} — superseded by wise-Skills (keep or remove them yourself)`);
    }
  }
  if (o.binDir && roots.length) linkBin(o, roots[0]);
  const zipDir = o.zipDir || (clients.some((c) => c.zip) ? path.join(HOME, "Downloads", "wise-skills-desktop") : "");
  if (zipDir) buildZips(o, zipDir);
  if (!o.dryRun) console.log("\nDone. Restart running agents (new session). Check tools: npx wise-skills doctor.");
}
function isOursLegacy(d) {
  if (!exists(d)) return false;
  if ([MARKER, ...LEGACY_MARKERS].some((m) => exists(path.join(d, m)))) return true;
  const sk = path.join(d, "SKILL.md");
  return path.basename(d).startsWith("wds-") && exists(sk) && /wise-dev-std|wise-vibe/.test(fs.readFileSync(sk, "utf8"));
}
const agentDirOf = (root) => (root.endsWith(path.join(".claude", "skills")) ? path.join(path.dirname(root), "agents") : "");
function installAgents(o, root) {
  const ad = agentDirOf(root), src = path.join(PKG_ROOT, "agents");
  if (!ad || !exists(src)) return;
  for (const f of fs.readdirSync(src).filter((f) => f.endsWith(".md"))) {
    const dst = path.join(ad, f);
    if (exists(dst) && !fs.readFileSync(dst, "utf8").includes("wise-skills") && !o.force) { console.warn(`warn: skip agent ${dst} (not ours)`); continue; }
    if (o.dryRun) { console.log(`  would copy agent ${f} → ${ad}`); continue; }
    fs.mkdirSync(ad, { recursive: true }); fs.copyFileSync(path.join(src, f), dst); console.log(`  ✓ agent ${f.replace(/\.md$/, "")} → ${ad}`);
  }
}
function uninstallAgents(o, root) {
  const ad = agentDirOf(root);
  if (!ad || !exists(ad)) return;
  for (const f of ["dev-architect.md", "ws-dev-architect.md"]) {
    const p = path.join(ad, f);
    if (!exists(p) || !fs.readFileSync(p, "utf8").includes("wise-skills")) continue;
    if (o.dryRun) console.log(`  would remove ${p}`); else { fs.rmSync(p); console.log(`  ✗ removed ${p}`); }
  }
}
function linkBin(o, root) {
  const dst = path.join(path.resolve(o.binDir), "wise");
  const src = exists(root) ? fs.readdirSync(root).map((s) => path.join(root, s, "scripts", "wise"))
    .find((p) => exists(p) && fs.readFileSync(p, "utf8").includes("wise-Skills 터미널 진입점")) : undefined;   // any utility skill carries it
  if (process.platform === "win32") return console.warn(`warn: --bin-dir is for macOS/Linux; on Windows run: bash "${src}"`);
  if (o.dryRun) return console.log(`  would link ${dst} → ${src || "<utility skill>/scripts/wise"}`);
  if (!src) return console.warn(`warn: --bin-dir: no utility skill (converting-to-pdf, syncing-folders …) installed in ${root} — skip`);
  fs.mkdirSync(path.dirname(dst), { recursive: true });
  let isLink = false; try { isLink = fs.lstatSync(dst).isSymbolicLink(); } catch { /* absent */ }
  if (exists(dst) && !isLink) return console.warn(`warn: ${dst} exists and is not a symlink — skip`);
  if (isLink) fs.unlinkSync(dst);
  fs.symlinkSync(src, dst); console.log(`  ✓ wise → ${dst}`);
  const old = path.join(path.dirname(dst), "wvs");   // wise-vibe-skills CLI link → dangling after legacy cleanup
  try { if (fs.lstatSync(old).isSymbolicLink() && fs.readlinkSync(old).endsWith(path.join("wvs-tools", "scripts", "wvs"))) { fs.unlinkSync(old); console.log("  ✗ old wvs link removed (now: wise)"); } } catch { /* absent */ }
  if (!(ENV.PATH || "").split(path.delimiter).includes(path.dirname(dst))) console.warn(`warn: ${path.dirname(dst)} is not on PATH — add it to your shell profile`);
}
async function uninstall(o) {
  const roots = destinations(o);
  if (!o.dryRun && !(await confirm(o, `Remove wise-Skills from ${roots.join(", ")}?`))) die("cancelled");
  for (const root of roots) {
    uninstallAgents(o, root);
    if (!exists(root)) continue;
    let n = 0;
    for (const s of fs.readdirSync(root)) {
      const d = path.join(root, s);
      if (!exists(path.join(d, MARKER))) continue;
      if (o.dryRun) console.log(`  would remove ${d}`); else { fs.rmSync(d, { recursive: true, force: true }); console.log(`  ✗ removed ${d}`); }
      n++;
    }
    if (!n) console.log(`  (nothing installed in ${root})`);
  }
  if (o.binDir) {
    const dst = path.join(path.resolve(o.binDir), "wise");
    try { if (fs.lstatSync(dst).isSymbolicLink() && fs.readlinkSync(dst).endsWith(path.join("scripts", "wise"))) {
      if (o.dryRun) console.log(`  would remove ${dst}`); else { fs.unlinkSync(dst); console.log(`  ✗ removed ${dst}`); } } } catch { /* absent */ }
  }
}
function doctor() {
  const probe = (cmd, args) => { try { return execFileSync(cmd, args, { encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).split("\n")[0].trim(); } catch { return null; } };
  const soffice = hasCmd("soffice") || exists("/Applications/LibreOffice.app/Contents/MacOS/soffice");
  const rows = [
    ["python3", probe(process.platform === "win32" ? "python" : "python3", ["--version"]), "보고서 빌드(docx·그림)"],
    ["uv", probe("uv", ["--version"]), "선택 — venv 가속"],
    ["git", probe("git", ["--version"]), "저장소 클론"],
    ["gh", probe("gh", ["--version"]), "GitHub 실측 — `gh auth login` 권장"],
    ["gh auth", probe("gh", ["auth", "status"]) !== null ? "ok" : null, "미인증이면 익명 API(시간당 60회)"],
    ["soffice", soffice ? "ok" : null, "docx/pptx → PDF (LibreOffice)"],
    ["pandoc", probe("pandoc", ["--version"]), "convert-to-pdf · 기존 docx 읽기"],
    ["yt-dlp", probe("yt-dlp", ["--version"]), "analyzing-media — 영상 URL"],
    ["ffmpeg", probe("ffmpeg", ["-version"]), "analyzing-media — 캡처·오디오"],
    ["whisper", ["mlx_whisper", "whisper", "whisper-cli"].find((c) => hasCmd(c)) || null, "analyzing-media — 자막 없을 때 전사"],
    ["rsync", probe("rsync", ["--version"]), "syncing-folders"],
  ];
  console.log(`wise-Skills ${VERSION} doctor (${process.platform}/${process.arch})`);
  for (const [k, v, why] of rows) console.log(`  ${(v ? "ok " : "-- ").padEnd(4)}${k.padEnd(9)} ${(v || "missing").slice(0, 40).padEnd(42)} ${why}`);
  console.log("\nInstalled:");
  for (const c of CLIENTS) {
    const r = c.root(); const n = exists(r) ? fs.readdirSync(r).filter((s) => exists(path.join(r, s, MARKER))).length : 0;
    console.log(`  ${c.id.padEnd(15)} ${detected(c) ? "detected" : "-       "} ${String(n).padStart(2)} skills  ${r}`);
  }
}
const HELP = `wise-skills ${VERSION}
Usage: npx wise-skills [install|uninstall|list|doctor|zip] [options]
  --client <ids|all|detected>  claude-code claude-desktop codex cursor gemini-cli windsurf devin opencode antigravity copilot-cli commandcode grok-build omp vscode
  --scope user|project  --dir <path>  --skills <skill,...>  --desktop-zip [dir]  --bin-dir <dir>  --dry-run  --force  -y
  zip [dir]   build per-skill zips for Claude Desktop (Settings › Capabilities › Skills)`;

const o = parseArgs(process.argv.slice(2));
switch (o.cmd) {
  case "install": await install(o); break;
  case "uninstall": await uninstall(o); break;
  case "list": list(o); break;
  case "doctor": doctor(); break;
  case "zip": buildZips(o, o.zipDir || path.join(HOME, "Downloads", "wise-skills-desktop")); break;
  case "version": console.log(VERSION); break;
  case "help": console.log(HELP); break;
  default: die(`unknown command: ${o.cmd}\n${HELP}`);
}
