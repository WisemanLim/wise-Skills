# wise-Skills

**31 agent skills · 1 subagent · terminal CLI `wise`** — one skill per task, named in the gerund style recommended by Anthropic's Agent Skills best practices (`analyzing-media`, `reporting-token-usage` …) instead of one skill with mode parameters.
Works with Claude Code, Claude Desktop, Codex, Cursor, Gemini CLI, Antigravity, Windsurf, Devin, OpenCode, Copilot CLI, Command Code, Grok Build, OMP and VS Code.
Skill guide (HTML): [`docs/html/index.html`](docs/html/index.html) · full Korean guide: [README.md](README.md).

> **Output rule** — every skill writes into the **working directory it runs in**; folders in examples are examples only. Change it with `--out-dir` (`--out`).

## Install
```bash
npx skills add WisemanLim/wise-Skills                                   # skills CLI (Node 22.20+), pick skills/agents
npx skills add WisemanLim/wise-Skills --skill analyzing-media           # one skill
curl -fsSL https://raw.githubusercontent.com/WisemanLim/wise-Skills/main/install.sh | bash -s -- --bin-dir ~/.local/bin
/plugin marketplace add WisemanLim/wise-Skills                          # Claude Code plugin → /plugin install wise-skills@wise-skills
```

## Catalog
| Group | Skills |
|---|---|
| Repository analysis & review | `analyzing-repositories` · `auditing-commercial-readiness` · `writing-onboarding-guides` · `explaining-code-by-level` · `triaging-starred-repos` |
| Research reports & PRDs | `summarizing-oss-repos` · `writing-analysis-reports` · `writing-prd-documents` |
| Media & personal documents | `analyzing-media` (video/audio → captioned step report + meeting minutes) · `brief-analysis` (quick pre-analysis before a deep report) · `tailoring-job-applications` (JD-tailored resume, cover letter, career description) |
| Sessions & usage | `reporting-token-usage` (all sessions in this directory by module / feature / work type) · `backing-up-sessions` |
| Development lifecycle | `drafting-dev-prd` → `recommending-tech-stack` → `scaffolding-services` → `implementing-prd-epics` · `testing-implementation` · `reviewing-implementation` · `updating-living-docs` · `reverse-engineering-prd` · `designing-ui-ux` · `standardizing-agent-setup` · subagent `dev-architect` |
| File & deploy utilities (`wise <task>`) | `converting-to-pdf` · `syncing-folders` · `shortening-filenames` · `archiving-files` · `cleaning-os-junk` · `deduplicating-bookmarks` · `deploying-mobile-apps` · `bootstrapping-service-deploy` |

## Built-in and open-source alternatives
Use a built-in when it covers the need: Anthropic `pdf`/`docx`/`pptx` skills, `/code-review` · `/security-review` · Bugbot · Codex `/review`, `ralph-loop` · `/loop` · Antigravity `/goal`, `webapp-testing`, `frontend-design`, [ccusage](https://github.com/ryoppippi/ccusage), YouTube transcript skills ([didntwatch](https://github.com/ewro/didntwatch), [mrecek/skills](https://github.com/mrecek/skills)), resume skills ([varunr89/resume-tailoring-skill](https://skills.sh/varunr89/resume-tailoring-skill/resume-tailoring)). Per-skill mapping: [README.md §5](README.md#5-기본-제공오픈소스-스킬로-대체-가능성) and each HTML page.

## Develop
Add `skills/<gerund-name>/SKILL.md` → add it to `docs/catalog.json` → `python3 scripts/build_docs.py` → `bash tests/run.sh`.
