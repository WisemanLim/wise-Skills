# wise-Skills

**코딩 에이전트용 스킬 31개 · 서브에이전트 1개 · 터미널 CLI `wise`.**
스킬 하나가 작업 하나를 맡는다(`/analyzing-media`, `/reporting-token-usage` …). 모드를 파라미터로 고르는 대신 **이름만 보고 고를 수 있는 작업 단위 스킬**로 나눴다 — [Anthropic Agent Skills 작성 지침](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/best-practices)의 이름 규칙(소문자·하이픈·동명사형, 예: `processing-pdfs`)과 [anthropics/skills](https://github.com/anthropics/skills)·[skills.sh](https://skills.sh) 의 "한 스킬 = 한 일" 관례를 따른다.
Claude Code, Claude Desktop, Codex(ChatGPT), Cursor, Gemini CLI, Antigravity, Windsurf, Devin, OpenCode, GitHub Copilot CLI, Command Code, Grok Build, OMP, VS Code 에 설치된다.

📘 **스킬별 설명서(HTML)**: [`docs/html/index.html`](docs/html/index.html) — 분류·검색·스킬마다 사용 예·산출물·대체 가능한 기본/오픈소스 기능 · [English README](README.en.md)

> **공통 출력 규칙** — 모든 스킬은 결과물을 **스킬을 실행한 작업 디렉토리(워크스페이스)** 에 만든다. 요청문·예시 속 특정 폴더(예: `~/wise-Analysis-Repos/Miscellaneous-Data`, `…/Temporary`)는 예시이며, 출력 위치는 `--out-dir <dir>`(일부 스킬 `--out`)로 바꾼다.

---

## 목차
1. [빠른 시작](#1-빠른-시작)
2. [설치](#2-설치)
3. [스킬 카탈로그](#3-스킬-카탈로그)
4. [사용 예](#4-사용-예)
5. [기본 제공·오픈소스 스킬로 대체 가능성](#5-기본-제공오픈소스-스킬로-대체-가능성)
6. [요구 환경 · 문제 해결](#6-요구-환경--문제-해결)
7. [이전 이름 대응](#7-이전-이름-대응)
8. [저장소 구조 · 개발](#8-저장소-구조--개발)
9. [출처](#9-출처)

---

## 1. 빠른 시작

```bash
# 1) 설치 — 셋 중 하나
npx skills add WisemanLim/wise-Skills                                     # skills CLI: 스킬·에이전트를 골라 설치
npx skills add WisemanLim/wise-Skills --skill reporting-token-usage       # 필요한 스킬만
curl -fsSL https://raw.githubusercontent.com/WisemanLim/wise-Skills/main/install.sh | bash -s -- --bin-dir ~/.local/bin   # 감지된 모든 에이전트 + wise CLI

# 2) 에이전트를 새 세션으로 다시 시작

# 3) 사용 (Claude Code 예)
/reporting-token-usage                             # 이 디렉토리에서 진행된 모든 세션의 토큰 사용 보고서
/analyzing-media https://www.youtube.com/watch?v=…  # 영상 분석 + 회의록 요약
/tailoring-job-applications 이력서.docx 공고URL     # 공고 맞춤 이력서·자기소개서·경력기술서
wise sync ./data/ /Volumes/Backup/data -a -n       # 터미널: 증분 동기화 미리보기
```

호출 방법: Claude Code `/<스킬>` · 플러그인 설치 시 `/wise-skills:<스킬>` · Codex `$<스킬>` · 그 밖의 에이전트는 "**analyzing-media 스킬로 이 영상 분석해줘**"처럼 스킬 이름과 요청을 함께 말한다. 에이전트는 각 스킬의 `description` 으로 알맞은 스킬을 스스로 고르기도 한다.

---

## 2. 설치

### 2.1 방법
| 방법 | 명령 | 언제 |
|---|---|---|
| **skills CLI** | `npx skills add WisemanLim/wise-Skills` (전역 `-g` · 일부 `--skill <이름>` · 에이전트 `-a claude-code` · 목록 `--list` · 비대화 `-y`) | Node 22.20+. [skills.sh](https://skills.sh) 생태계 표준. 스킬 폴더만 설치(`wise` CLI 링크·서브에이전트는 설치 스크립트로) |
| **설치 스크립트** (권장) | `curl -fsSL https://raw.githubusercontent.com/WisemanLim/wise-Skills/main/install.sh \| bash` | macOS · Linux · Windows(Git Bash/WSL). Node 불필요. 감지된 에이전트 전부 + `--bin-dir` 로 `wise` + Claude Code 서브에이전트 + 이전 이름 정리 |
| **npx 설치기** | `npx github:WisemanLim/wise-Skills install` (npm 배포 후 `npx wise-skills@latest install`) | Node 18+. 설치 스크립트와 같은 옵션 · `doctor` · `zip` |
| **Claude Code 플러그인** | `/plugin marketplace add WisemanLim/wise-Skills` → `/plugin install wise-skills@wise-skills` | Claude Code 전용. `/wise-skills:<스킬>` 네임스페이스, 서브에이전트·SessionStart 훅 포함 |
| **Claude Desktop(채팅)** | `npx wise-skills zip` 또는 `install.sh --desktop-zip` → Settings › Capabilities › Skills 에서 `<스킬>.zip` 업로드 | 코드 실행 기능 필요 |
| **팀 저장소 표준 배포** | `/standardizing-agent-setup --tool all` | 프로젝트에 `AGENTS.md` 관리 블록 + 개발 라이프사이클 스킬을 도구별 경로로 |
| **수동** | `git clone` 후 `skills/<이름>/` 을 에이전트 스킬 폴더로 복사 | 오프라인·사내망 |

**비공개 저장소**이면 `raw.githubusercontent.com` 이 토큰 없는 `curl` 에 404 를 준다:
```bash
gh auth login
gh api -H "Accept: application/vnd.github.raw" repos/WisemanLim/wise-Skills/contents/install.sh | bash -s -- --bin-dir ~/.local/bin
# 또는  gh repo clone WisemanLim/wise-Skills && cd wise-Skills && ./install.sh --bin-dir ~/.local/bin
```
`npx skills add` 는 기존 git 인증(`gh auth setup-git`)으로 비공개 저장소도 받는다.

### 2.2 설치 스크립트 옵션 (npx 설치기도 동일)
| 옵션 | 기본값 | 설명 |
|---|---|---|
| `--client <ids>` | `detected` | 쉼표 목록 · `all` · `detected`(없으면 Claude Code + 공유 폴더) |
| `--scope user\|project` | `user` | `project` = 현재 폴더 `.claude/skills` · `.agents/skills` (팀 저장소 공유) |
| `--dir <path>` | — | 임의 스킬 폴더 |
| `--skills <list>` | 전체 | 예: `analyzing-media,converting-to-pdf` (`--list` 로 전체 이름 확인) |
| `--bin-dir <dir>` | — | `wise` CLI 링크(예 `~/.local/bin`) — 유틸리티 스킬이 하나 이상 설치될 때. 이전 `wvs` 링크는 정리 |
| `--desktop-zip [dir]` | `~/Downloads/wise-skills-desktop` | Claude Desktop 업로드용 zip |
| `--ref <tag>` · `--link` · `--source <path>` | `main` | 버전 고정 · 로컬 체크아웃 링크/복사(개발용) |
| `--force` · `--dry-run` · `--list` · `--uninstall` · `-y` | — | 덮어쓰기 · 계획만 · 목록 · 제거 · 질문 없이 |

### 2.3 에이전트별 설치 위치
| `--client` | 에이전트 | user 범위 | project 범위 |
|---|---|---|---|
| `claude-code` | Claude Code | `${CLAUDE_CONFIG_DIR:-~/.claude}/skills` (+ `agents/dev-architect.md`) | `./.claude/skills` |
| `claude-desktop` | Claude Desktop | zip 업로드 + `~/.claude/skills`(Code 탭) | — |
| `antigravity` | Google Antigravity | `~/.gemini/config/skills` | `./.agents/skills` |
| `gemini-cli` | Gemini CLI | `${GEMINI_CLI_HOME:-~}/.agents/skills` | `./.agents/skills` |
| `codex` `cursor` `windsurf` `devin` `opencode` `copilot-cli` `commandcode` `grok-build` `omp` `vscode` | Codex · Cursor · Windsurf · Devin · OpenCode · Copilot CLI · Command Code · Grok Build · OMP · VS Code | `~/.agents/skills` (공유) | `./.agents/skills` |

### 2.4 업데이트 · 제거
```bash
curl -fsSL https://raw.githubusercontent.com/WisemanLim/wise-Skills/main/install.sh | bash -s -- -y                      # 업데이트 = 재실행
curl -fsSL https://raw.githubusercontent.com/WisemanLim/wise-Skills/main/install.sh | bash -s -- --uninstall --bin-dir ~/.local/bin -y
npx skills remove analyzing-media                                                                                        # skills CLI 로 설치한 경우
```
설치기는 스킬 폴더에 `.wise-skills` 표식을 남기고 **표식이 있는 폴더만** 교체·삭제한다. 이전 이름(`ws-*` 1.x, `wvs-*`, `wds-*`)으로 설치된 폴더는 설치 시 자동 정리한다(사용자가 만든 같은 이름 폴더는 건드리지 않음).

---

## 3. 스킬 카탈로그

스킬별 상세(이럴 때 · 입력 · 산출물 · 사용 예 · 대안)는 [HTML 설명서](docs/html/index.html)에 있다. 카탈로그 원본: [`docs/catalog.json`](docs/catalog.json).

### 3.1 저장소 분석·리뷰 — 결과는 작업 디렉토리의 `.review/`
| 스킬 | 하는 일 | 산출물 |
|---|---|---|
| [`analyzing-repositories`](docs/html/analyzing-repositories.html) | 목적·구조·스택·아키텍처·테스트·보안·문서·성숙도 8단계 분석, 여러 저장소 비교(`-O`) | `REVIEW.md` |
| [`auditing-commercial-readiness`](docs/html/auditing-commercial-readiness.html) | 라이선스 감사(AGPL·BUSL·GPL 전파)·보안·커뮤니티·ISO 5230 · 5단계 상용화 위험 등급 | `REVIEW-InDepth.md` |
| [`writing-onboarding-guides`](docs/html/writing-onboarding-guides.html) | 주니어 온보딩 + 구현·확장 가이드(한·영) | `GUIDE4Junior.md` · `GUIDE4ImpMethod.md` |
| [`explaining-code-by-level`](docs/html/explaining-code-by-level.html) | 독자 수준(R0 비전공 ~ R4 아키텍트)별 파일·라인 단위 코드 해설 | `CODE-REVIEW-LvN/` |
| [`triaging-starred-repos`](docs/html/triaging-starred-repos.html) | GitHub 스타 목록 전체 일괄·증분 분석(카테고리·랭크 버킷) | 저장소별 리뷰 문서 + 종합 |

### 3.2 조사 보고서·PRD — docx/pdf(+pptx), `_assets/` 에 재빌드 코드 보존
| 스킬 | 하는 일 | 산출물 |
|---|---|---|
| [`summarizing-oss-repos`](docs/html/summarizing-oss-repos.html) | 도구 목록 인포그래픽 → 저장소 매핑·분류별 clone·실측 → 요약 보고서 | `<Project>/Summary-Repos.docx/.pdf` |
| [`writing-analysis-reports`](docs/html/writing-analysis-reports.html) | 첨부 이미지·md·사이트 → 패키지/개념별 조사·저장소/논문 검증·참조 구현 → 40쪽+ 보고서(품질 게이트) | `<제목>.docx/.pdf` |
| [`writing-prd-documents`](docs/html/writing-prd-documents.html) | 보고서·요구사항 md·UI 시안·링크 → RQ↔FR 100% 추적 PRD + 화면설계서 | `<Brand>_…_PRD.docx/.pdf` · `<Brand>_UI_Design.pptx/.pdf` |

### 3.3 콘텐츠·문서 작성
| 스킬 | 하는 일 | 산출물 |
|---|---|---|
| [`analyzing-media`](docs/html/analyzing-media.html) | 영상(YouTube 시리즈·로컬)·음원 → 자막/whisper 전사 + 장면 캡처 → 단계별 캡처·상세 설명 보고서 + 회의록 요약 | `<English-Title>.md` + `_assets/` |
| [`brief-analysis`](docs/html/brief-analysis.html) | 첨부 이미지·md·사이트 → 상세 분석 전 예비 분석: 항목 인벤토리·저장소 실존 확인·규모/위험·`writing-analysis-reports` 권장 옵션 | `<Title>-brief.md` |
| [`tailoring-job-applications`](docs/html/tailoring-job-applications.html) | 기본 서류 + 공고(JD) → 7개 규칙 적용 이력서·자기소개서·경력기술서 | `.docx/.pdf` × 3 + 지원요약 `.pptx/.pdf` + 검토리포트 |

### 3.4 세션·사용량
| 스킬 | 하는 일 | 산출물 |
|---|---|---|
| [`reporting-token-usage`](docs/html/reporting-token-usage.html) | 작업 디렉토리의 모든 Claude Code·Codex·Gemini CLI 세션 토큰을 도구·모델·모듈·기능/화면·작업 유형(분석·전환·수정·신규 개발…)·단계·일·세션·요청별로 분류 | `TOKEN-REPORT.md` |
| [`backing-up-sessions`](docs/html/backing-up-sessions.html) | 세션 히스토리를 프로젝트별 Markdown 으로 증분·보존 백업, SessionEnd 자동 훅 | `session-history/` |

### 3.5 개발 라이프사이클 — 서브에이전트 `dev-architect` 가 전체 흐름 수행
`drafting-dev-prd → recommending-tech-stack → scaffolding-services → implementing-prd-epics` (+ 필요할 때 나머지)

| 스킬 | 하는 일 |
|---|---|
| [`drafting-dev-prd`](docs/html/drafting-dev-prd.html) | 기획 문서 여러 개 + 설문(배포 형태 포함) → 개발 착수용 `PRD.md`(출처 표기), `--stack` 이면 유사 서비스·코드베이스 조사 + 권장 스택 초안 |
| [`recommending-tech-stack`](docs/html/recommending-tech-stack.html) | PRD × 업종(KSIC 규제) × 배포 형태(인터넷망·하이브리드·폐쇄망) → 성능·보안·확장성·바이브 코딩·폐쇄망 반입·인력 가중 점수로 역할별 언어(1군 Rust·Go·TypeScript) + 프레임워크·DB, TIOBE·GitHub·유사 오픈소스(★ 실측) 근거 |
| [`scaffolding-services`](docs/html/scaffolding-services.html) | docker compose 골격(local SQLite / prod RDBMS)·모바일·다중 서비스 workspace |
| [`implementing-prd-epics`](docs/html/implementing-prd-epics.html) | Epic 루프: 구현 → `test/impl/NN` → 수정, README 현행화 |
| [`testing-implementation`](docs/html/testing-implementation.html) | 시험 시나리오 → 실행 → 수정 → `result.md` |
| [`reviewing-implementation`](docs/html/reviewing-implementation.html) | 공식 `/code-review`·`/security-review` + 레벨별 라인 리뷰 + 라이선스 등급 |
| [`updating-living-docs`](docs/html/updating-living-docs.html) | 요구 변경 → PRD·README·시험 문서 전체 현행화 |
| [`reverse-engineering-prd`](docs/html/reverse-engineering-prd.html) | 기존 소스 → PRD 역도출 |
| [`designing-ui-ux`](docs/html/designing-ui-ux.html) | 국내 레퍼런스·KWCAG 2.2·플랫폼 델타 UI 설계 |
| [`standardizing-agent-setup`](docs/html/standardizing-agent-setup.html) | 팀 저장소에 `AGENTS.md` + 개발 스킬 배포 |

### 3.6 파일·배포 유틸리티 — 터미널에서는 `wise <작업>`
| 스킬 | `wise` | 하는 일 |
|---|---|---|
| [`converting-to-pdf`](docs/html/converting-to-pdf.html) | `wise pdf` | Markdown(Mermaid·한글)·docx·pptx → PDF |
| [`syncing-folders`](docs/html/syncing-folders.html) | `wise sync` | rsync 증분 동기화, 삭제·덮어쓸 파일은 `DST/.recycle` 로 보존 |
| [`shortening-filenames`](docs/html/shortening-filenames.html) | `wise shorten` | 255바이트 넘는 파일명(기본 `*.webloc`) 단축 |
| [`archiving-files`](docs/html/archiving-files.html) | `wise archive` | tar.gz 압축(제외 규칙·분할) |
| [`cleaning-os-junk`](docs/html/cleaning-os-junk.html) | `wise clean` | `.DS_Store`·`__pycache__` 등 정리 |
| [`deduplicating-bookmarks`](docs/html/deduplicating-bookmarks.html) | `wise bookmarks` | Chrome 북마크 중복 제거 |
| [`deploying-mobile-apps`](docs/html/deploying-mobile-apps.html) | `wise deploy ios\|android` | TestFlight · Google Play 업로드 |
| [`bootstrapping-service-deploy`](docs/html/bootstrapping-service-deploy.html) | `wise dist` | 여러 서비스 저장소 → Docker·compose 배포 환경 |

`wise doctor`(도구 점검) · `wise list`(작업 ↔ 스킬, 설치 여부) · `wise help <작업>`. `wise` 는 유틸리티 스킬마다 같은 사본이 들어 있어, 그중 일부만 설치해도 설치된 작업은 동작한다.

---

## 4. 사용 예

```text
# 저장소 분석·리뷰
/analyzing-repositories ./a ./b -O --pdf
/auditing-commercial-readiness ./vendor/some-oss
/explaining-code-by-level ./src --reader 0

# 보고서·PRD
/brief-analysis                                                         (도식 첨부 — 상세 분석 전 예비 분석)
/writing-analysis-reports --title "OCR+PDF Extractors"                          (도식 첨부)
/writing-prd-documents docs/requirements.md ui-mock.png https://github.com/langgenius/dify
/summarizing-oss-repos --categories "Model & Data Security"                      (인포그래픽 첨부)

# 영상 분석 — 1편·2편을 한 문서로, 영어 파일명, 지정 폴더
/analyzing-media https://www.youtube.com/watch?v=G1JkA_W-dYM https://www.youtube.com/watch?v=OuiJiD18ndU --out-dir ~/Developer/wise-Analysis-Repos/Temporary
/analyzing-media meeting-2026-12-01.m4a --minutes-only

# 공고 맞춤 지원 서류
/tailoring-job-applications ./my-resume.docx ./career.pdf https://careers.example.com/jobs/123 --role "백엔드 엔지니어"
/tailoring-job-applications resume.md jd.txt --from "QA 엔지니어" --role "SDET"

# 사용량·세션
/reporting-token-usage --since 2026-11-01 --alias ~/Developer/old-path
/backing-up-sessions --agent claude-code --install-hook

# 개발 흐름
/drafting-dev-prd 기획서.pdf 기획서-ui-design.pdf --domain commerce
/recommending-tech-stack python commerce --db postgres
/recommending-tech-stack govtech --mode closed --team java       # 폐쇄망·Java 보유 팀
/scaffolding-services python-fastapi --db postgres --extras redis
/implementing-prd-epics

# 유틸리티 (에이전트: /syncing-folders … · 터미널: wise …)
wise pdf REPORT.md -C
wise sync ./data/ /mnt/backup -aH -n
wise shorten --dry-run
```

---

## 5. 기본 제공·오픈소스 스킬로 대체 가능성

각 에이전트에 같은 기능이 이미 있으면 그것을 써도 된다. 판정은 [백서 *자체 개발 Skill의 공식 지원 Skill 전환 연구*](docs/MIGRATION-wise-vibe.md) 5장 기준 — **대체**(공식이 동등 이상) · **위임**(겹치는 부분은 공식에 맡기고 고유 부분만 유지) · **유지**(공식 대응 없음). 2026-12 기준이며 기본 기능은 버전마다 바뀌므로 각 에이전트 `/help` 로 확인한다.

### 5.1 스킬별 대응표
| wise-Skills | Claude Code | Gemini CLI / Antigravity | Cursor | Codex (ChatGPT) | 오픈소스 스킬·도구 | 판정 · 선택 기준 |
|---|---|---|---|---|---|---|
| `analyzing-repositories` · `writing-onboarding-guides` | `/init`(CLAUDE.md) | `/init`(GEMINI.md) | `/init` 류 | `/init`(AGENTS.md) | — | **위임** — `/init` 은 에이전트용 컨텍스트. 사람용 분석·한영 온보딩 문서는 이 스킬 |
| `auditing-commercial-readiness` | `/security-review` · `security-guidance` | security 확장(`/security:analyze`) | Bugbot 보안 규칙 | `/review` | — | **위임** — 취약점은 공식. **라이선스 전파·ISO 5230·상용화 등급**은 유지 |
| `explaining-code-by-level` · `reviewing-implementation` | `/code-review` · `pr-review-toolkit` · `/simplify` | code-review 확장 | Bugbot | `/review` | — | **위임** — PR 결함 탐지는 공식. 독자 수준별 교육·인수인계 문서는 유지 |
| `triaging-starred-repos` | — | — | — | — | — | **유지** — 수백~수천 저장소 일괄·증분 |
| `summarizing-oss-repos` · `writing-analysis-reports` | Research · `deep-research` | Deep Research | — | Deep research | — | **부분** — 조사 요약만이면 대체. clone·GitHub/arXiv 실측 검증·품질 게이트·docx 양식은 이 스킬 |
| `writing-prd-documents` · `drafting-dev-prd` | `doc-coauthoring` · AskUserQuestion | `/grill-me` · `/plan` | Plan 모드 | Plan 모드 | PRD 템플릿 스킬 다수 | **유지** — RQ↔FR 100% 추적·화면설계서·KSIC KPI/NFR |
| `analyzing-media` | — | Gemini 앱 YouTube 요약(웹) | — | — | [didntwatch](https://github.com/ewro/didntwatch) · [Hermes youtube-content](https://hermes-agent.nousresearch.com/docs/user-guide/skills/bundled/media/media-youtube-content) · [mrecek/skills yt-transcript](https://github.com/mrecek/skills) (`npx skills add mrecek/skills --skill yt-transcript`) · [ZeroPointRepo/youtube-skills](https://cdn.jsdelivr.net/gh/ZeroPointRepo/youtube-skills@main/README.md) | **부분** — 자막 요약만이면 오픈소스로 충분. 장면 캡처·단계별 상세 설명·회의록·whisper·로컬 음원은 이 스킬 |
| `brief-analysis` | — | — | — | — | — | **유지** — 첨부 요약은 일반 대화로 대체 가능. 항목 인벤토리·저장소 실존 확인·상세 분석 권장 옵션은 이 스킬 |
| `tailoring-job-applications` | `docx`·`pptx`·`pdf` 스킬(형식) | — | — | — | [varunr89/resume-tailoring-skill](https://skills.sh/varunr89/resume-tailoring-skill/resume-tailoring) (`npx skills add varunr89/resume-tailoring-skill`) · [reactive-resume resume-tailor](https://www.skills.sh/reactive-resume/skills/resume-tailor) · [resumasher](https://earino.github.io/resumasher/) | **부분** — 영문 ATS 이력서 하나면 대체. 한국어 3종 동시·7개 규칙·docx/pptx/pdf 는 이 스킬 |
| `reporting-token-usage` | `/usage` · `/cost` | `/stats` | 계정 대시보드 | `/status` | [ccusage](https://github.com/ryoppippi/ccusage) (`npx ccusage@latest`, `npx @ccusage/codex@latest`) · [tokenusage](https://docs.rs/crate/tokenusage/1.5.1) · [cctrail](https://pypi.org/project/cctrail/) | **부분** — 일/월/세션 합계·비용이면 ccusage 로 대체. 디렉토리 범위 + 모듈·기능·작업 유형 분류는 이 스킬 |
| `backing-up-sessions` | `/export` | `/chat save` | — | `codex resume` | — | **유지** — 여러 세션 증분·보존 백업 |
| `recommending-tech-stack` · `scaffolding-services` | `/init` 은 CLAUDE.md 만 | — | — | — | 인기도 지표: [TIOBE](https://www.tiobe.com/tiobe-index/) · [GitHub Octoverse](https://github.blog/news-insights/octoverse/octoverse-a-new-developer-joins-github-every-second-as-ai-leads-typescript-to-1/) | **유지** — 업종 규제·배포 형태·AI 코딩 적합도를 함께 점수화하는 공식 기능 없음. 인기도 지표는 근거 중 하나로만 사용 |
| `implementing-prd-epics` | `ralph-loop` · `/loop` · `feature-dev` | Antigravity `/goal` · `/plan` | Background Agent | `codex exec` | — | **위임** — 반복 엔진은 공식. Epic 계획표·차수 규약·BLOCKED 처리는 유지 |
| `testing-implementation` | `webapp-testing` · `/verify` · `/run` | `/browser` | Browser 서브에이전트 | — | Playwright | **위임** — E2E·UI 검증은 공식 |
| `designing-ui-ux` | `frontend-design` · `theme-factory` | — | — | — | — | **위임** — 국내 레퍼런스·KWCAG·플랫폼 델타만 유지 |
| `updating-living-docs` · `reverse-engineering-prd` | `claude-md-management`(부분) · `/init`(부분) | — | — | — | — | **유지** |
| `standardizing-agent-setup` | AGENTS.md 네이티브(`@AGENTS.md`) · `/import` | AGENTS.md 네이티브 | AGENTS.md · `.claude/skills` 판독 | AGENTS.md 네이티브 | `npx skills add` | **재설계 완료** — 규칙 복사 대신 AGENTS.md 1개 + 스킬 정본 |
| `converting-to-pdf` | `pdf`·`docx`·`pptx` 스킬 | — | — | — | pandoc · LibreOffice | **부분 대체** — 일반 PDF 생성·편집은 `pdf` 스킬. Mermaid + 한글 + xelatex 품질은 이 스킬 |
| `syncing-folders` · `archiving-files` · `cleaning-os-junk` · `shortening-filenames` · `deduplicating-bookmarks` | — | — | — | — | rsync `--backup-dir` · rclone · tar · `find -delete` · 브라우저 확장 | **대체 가능** — 안전장치(.recycle·dry-run)·규칙 묶음이 필요하면 이 스킬 |
| `deploying-mobile-apps` · `bootstrapping-service-deploy` | — | — | — | — | fastlane · Xcode Cloud · Gradle Play Publisher · `gh` + `docker compose` | **대체 가능** — CI/CD 가 있으면 기존 도구 |

### 5.2 공식 스킬 함께 설치 (위임 대상, 선택)
```text
# Claude Code
/plugin marketplace add anthropics/skills
/plugin install document-skills@anthropic-agent-skills        # pdf · docx · pptx · xlsx
/plugin install example-skills@anthropic-agent-skills         # webapp-testing · frontend-design · skill-creator …
/plugin install pr-review-toolkit@claude-plugins-official     # reviewing-implementation 위임 대상
/plugin install ralph-loop@claude-plugins-official            # implementing-prd-epics 반복 엔진

# 모든 에이전트 (skills CLI)
npx skills add anthropics/skills --skill pdf --skill docx --skill pptx
npx ccusage@latest daily                                      # 토큰 합계·비용만 빠르게
```
위임 판정 스킬은 공식 스킬이 있으면 호출하고, 없으면 자체 최소 절차로 폴백한다 — 공식 스킬이 없는 에이전트에서도 동작한다.

---

## 6. 요구 환경 · 문제 해결

| 스킬 | 필요 도구 | 점검 |
|---|---|---|
| 보고서·PRD 3종 · `tailoring-job-applications` | `python3`(빌드 시 venv 에 python-docx · python-pptx · matplotlib · pymupdf), LibreOffice(`soffice`), 보고서는 `git` · `gh` | `npx wise-skills doctor` |
| `analyzing-media` | `ffmpeg`·`ffprobe`, URL 이면 `yt-dlp`, 자막 없으면 `mlx_whisper`·`whisper`·`whisper-cli`·`faster-whisper` 중 하나 | `wise doctor` |
| `reporting-token-usage` · `backing-up-sessions` | Python 3.9+ 표준 라이브러리 | — |
| 유틸리티 | pdf: pandoc·xelatex·mmdc·Noto Sans CJK KR / sync: rsync / archive: gtar / deploy: Xcode·fastlane / dist: git·gh·Docker | `wise doctor` |
| 개발 라이프사이클 | Docker + Compose v2, bash 3.2+ | `make preflight` |

| 증상 | 해결 |
|---|---|
| 스킬이 안 보임 | 에이전트를 **새 세션**으로 재시작. `npx wise-skills doctor` 로 설치 위치 확인 |
| `curl … install.sh` 404 | 저장소 비공개 → 2.1 의 `gh api …` |
| PDF 한글이 비어 보임 | LibreOffice 가 시스템 한글 글꼴을 못 찾는 상태 — `WS_FONT="<설치된 글꼴>"`, Noto Sans CJK KR 설치, LibreOffice 재설치(cask 판). docx 는 정상이므로 Word/Pages 로 PDF 저장도 가능 |
| `보고서 툴킷(scripts)을 찾을 수 없습니다` | `export WS_KIT=<스킬폴더>/writing-analysis-reports/scripts` (보고서 스킬 3종은 같은 툴킷 사본을 가진다) |
| `wise: skill not installed: …` | 그 작업의 스킬만 빠진 것 — `npx skills add WisemanLim/wise-Skills --skill <이름>` |
| 영상 다운로드 실패 | `yt-dlp -U` 후 재시도. 로그인이 필요한 영상은 사용자 확인 후 `--cookies-from-browser` |
| 토큰 보고서가 비어 있음 | 다른 경로에서 작업했다면 `--alias <이전 경로>`. 출력의 원본 파일 수 확인 |
| Windows 에서 `wise` | Git Bash/WSL 에서 `bash <스킬폴더>/converting-to-pdf/scripts/wise …` |

---

## 7. 이전 이름 대응

| 이전 (wise-Skills 1.x · wise-vibe-skills · wise-vibe-plugin · 스크립트) | wise-Skills 2 |
|---|---|
| `ws-review --level 1` · `wvs-review` / `analysis-source` | `analyzing-repositories` |
| `ws-review --only commercial` / `in-depth-review` | `auditing-commercial-readiness` |
| `ws-review --only guide` / `create-guide4junior` | `writing-onboarding-guides` |
| `ws-review --only code --reader N` / `code-review-by-levels` | `explaining-code-by-level --reader N` |
| `ws-review --stars` / `totally-analysis-based-on-star` | `triaging-starred-repos` |
| `ws-report repos` · `wvs-report repos` / `oss-clone-analysis` | `summarizing-oss-repos` |
| `ws-report deep` · `wvs-report deep` / `attachment-deep-analysis` | `writing-analysis-reports` |
| `ws-report prd` · `wvs-report prd` / `requirement-based-prd` | `writing-prd-documents` |
| `ws-media-report` | `analyzing-media` |
| `ws-career-docs` | `tailoring-job-applications` |
| `ws-token-report` · `ALL-TOKEN-REPORT_scripts` · `workspace_token_audit.py` | `reporting-token-usage` |
| `ws-session-backup` · `wvs-report sess-bak` | `backing-up-sessions` (Claude 훅 자동 교체) |
| `ws-dev-prd` · `wds-prd` | `drafting-dev-prd` |
| `ws-dev-recommend` · `wds-recommend` | `recommending-tech-stack` |
| `ws-dev-scaffold` · `wds-scaffold` | `scaffolding-services` |
| `ws-dev-implement` · `wds-implement` | `implementing-prd-epics` |
| `ws-dev-test` · `wds-test` | `testing-implementation` |
| `ws-dev-review` · `wds-review` | `reviewing-implementation` |
| `ws-dev-living-doc` · `wds-living-doc` | `updating-living-docs` |
| `ws-dev-reverse-prd` · `wds-reverse-prd` | `reverse-engineering-prd` |
| `ws-dev-ui-design` · `wds-ui-design` | `designing-ui-ux` |
| `ws-dev-standardize` · `wds-standardize` | `standardizing-agent-setup` |
| 에이전트 `stack-architect` · `ws-dev-architect` | 에이전트 `dev-architect` |
| `ws-tools pdf` · `wvs pdf` · `/convert-to-pdf` | `converting-to-pdf` (`wise pdf`) |
| `wsync.sh` | `syncing-folders` (`wise sync`, 제외 목록 `~/.config/wise-skills/wsync-excludes`) |
| `shorten_webloc_filenames.sh` | `shortening-filenames` (`wise shorten`) |
| `archive-tgz.sh` · `cleanup-meta.sh` · `chrome-bookmarks-dedup.sh` | `archiving-files` · `cleaning-os-junk` · `deduplicating-bookmarks` |
| `deploy-ios-testflight.sh` · `deploy-android-play.sh` | `deploying-mobile-apps` (`wise deploy ios\|android`) |
| `dist-ss-tui.sh` · `dist-standard-service.sh` | `bootstrapping-service-deploy` (`wise dist [--classic]`) |
| 환경 변수 `WVS_*` · 자산 표식 `.wvs_kit` | `WS_*` · `.ws_kit` |

---

## 8. 저장소 구조 · 개발

```
install.sh                  curl | bash 설치기 (14개 에이전트, 이전 이름 정리, wise 링크, Claude 서브에이전트)
bin/wise-skills.mjs         npx 설치기 (install · uninstall · list · doctor · zip)
bin/wise                    터미널 진입점 원본 (유틸리티 스킬마다 scripts/wise 로 같은 사본)
.claude-plugin/             Claude Code 플러그인·마켓플레이스 매니페스트
agents/dev-architect.md     개발 흐름 서브에이전트
hooks/ · scripts/           SessionStart 훅(PRD 감지 시 안내) · build_docs.py(HTML 설명서 생성)
skills/<31개>/              SKILL.md · references/ · scripts/ · templates/ · assets/ — 각 스킬은 단독 설치로 동작(자급식)
docs/catalog.json           스킬 카탈로그 정본(분류·요약·사용 예·대안) → docs/html/*.html
tests/                      run.sh — 메타데이터·문법·shellcheck·공유 사본 동일성·설치기·스모크 빌드·신규 스킬 회귀·카탈로그 일치
```
- **설계**: `SKILL.md` 는 짧은 라우터, 세부 절차는 실행 시 `references/` 에서 읽는다(필요한 만큼만 컨텍스트 사용). 결정적인 작업(집계·캡처·빌드·동기화)은 스크립트가, 판단·작성은 에이전트가 맡는다.
- **자급식 스킬**: 보고서 3종은 같은 툴킷(`scripts/`)을, 유틸리티 8종은 같은 `wise` 를 각자 사본으로 가진다 — 일부만 설치해도 동작한다. 사본 동일성은 `tests/run.sh` 가 검사한다(원본을 고치면 모든 사본에 복사).
- **스킬 추가**: `skills/<동명사-이름>/SKILL.md` → `docs/catalog.json` 에 항목 추가 → `python3 scripts/build_docs.py` → `bash tests/run.sh`.
- **릴리스**: `VERSION` · `package.json` · `.claude-plugin/*.json` · `bin/wise`(+사본)의 버전을 함께 올림 → 테스트 → 태그.

---

## 9. 출처
- 스킬 작성·배포 관례: [Agent Skills best practices](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/best-practices) · [anthropics/skills](https://github.com/anthropics/skills) · [vercel-labs/skills (npx skills)](https://raw.githubusercontent.com/vercel-labs/skills/HEAD/README.md) · [Introducing skills](https://vercel.com/changelog/introducing-skills-the-open-agent-skills-ecosystem) · [REA client registry](https://github.com/morluto/rea)
- 공식 기능: [Claude Code commands](https://code.claude.com/docs/en/commands) · [Codex CLI slash commands](https://developers.openai.com/codex/cli/slash-commands) · [Gemini CLI commands](https://geminicli.com/docs/reference/commands) · [Cursor Bugbot](https://docs.cursor.com/bugbot) · 백서 *WhitePaper-wise-dev-std-Official-Skill-Mapping* (TR-2026-10)
- 오픈소스 대안: [ccusage](https://github.com/ryoppippi/ccusage) · [tokenusage](https://docs.rs/crate/tokenusage/1.5.1) · [cctrail](https://pypi.org/project/cctrail/) · [didntwatch](https://github.com/ewro/didntwatch) · [Hermes youtube-content](https://hermes-agent.nousresearch.com/docs/user-guide/skills/bundled/media/media-youtube-content) · [mrecek/skills](https://github.com/mrecek/skills) · [ZeroPointRepo/youtube-skills](https://cdn.jsdelivr.net/gh/ZeroPointRepo/youtube-skills@main/README.md) · [varunr89/resume-tailoring-skill](https://skills.sh/varunr89/resume-tailoring-skill/resume-tailoring) · [reactive-resume resume-tailor](https://www.skills.sh/reactive-resume/skills/resume-tailor) · [resumasher](https://earino.github.io/resumasher/) — 설치 전 각 저장소의 라이선스·코드를 확인한다.
- 라이선스: 아직 지정하지 않았다. 공개 배포 전에 `LICENSE` 를 추가한다.
