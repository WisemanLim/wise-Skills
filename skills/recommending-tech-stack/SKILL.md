---
name: recommending-tech-stack
description: >
  PRD.md 와 기본 선택(언어·FE/BE·팀 규모·업종 KSIC·배포 형태)으로 언어·패키지매니저·프레임워크·prod DB·실행방식을
  추천한다. 배포 형태(인터넷망·하이브리드·폐쇄망)와 성능·보안·확장성·바이브 코딩(AI 에이전트) 적합도·폐쇄망 반입 용이성·국내 인력을
  가중 점수화하고(1군 Rust·Go·TypeScript), TIOBE·GitHub Octoverse·업종별 유사 오픈소스 코드베이스(★ 실측)를 근거로 역할별(웹·API·코어·워커·ML·엣지) 언어를 고른다. 실행은 docker compose 전용, 모드는 local(SQLite 기본, 필요 시 --local-db)/prod(PostgreSQL 기본·MySQL·MariaDB·SQLite).
  서비스가 여러 repo 면 workspace(통합관리 root) + 서브 repo(--workspace), SSR 없는 콘솔은 react-spa 를 함께 추천.
  업종(KSIC 대분류) 입력 시 규제·데이터등급 오버레이 반영. "스택 추천", "어떤 언어/프레임워크",
  "기술스택 결정", "DB 선택", "stack recommendation" 요청 시 사용. 추천 확정 후 scaffolding-services 로 이어진다.
license: Internal
compatibility: Claude Code · Cursor 2.4+ · Antigravity 2.0+ · GitHub Copilot · Codex. 웹 검색(--trends)은 선택.
metadata:
  version: "2.0.0"
  source: "github.com/WisemanLim/pub-wise-dev-std (stack-advisor + /recommend 통합)"
argument-hint: "[node|python|go|rust|java|csharp|cpp|bio-rag|mobile|ios|android|flutter|react-native] [업종] [--mode internet|hybrid|closed] [--focus performance,security,scalability,vibe] [--team ts,java] [--db postgres|mysql|mariadb|sqlite] [--trends] [--out]"
allowed-tools: Read Glob Grep Bash WebSearch WebFetch
---

# recommending-tech-stack — 스택 추천 / Stack recommendation

> **경로 규칙**: `SKILL_DIR` = 이 SKILL.md 가 있는 폴더(Claude Code 는 `${CLAUDE_SKILL_DIR}`).
> 데이터: `SKILL_DIR/references/profiles/*.yaml`(스택) · `SKILL_DIR/references/domains/*.yaml`(업종) ·
> `SKILL_DIR/references/language-matrix.json`(언어 점수·근거·TIOBE·우선순위·역할·업종별 배포 형태 힌트) ·
> `SKILL_DIR/references/reference-codebases.json`(업종·플랫폼별 유사 오픈소스 ★ 실측) ·
> `SKILL_DIR/references/deployment-modes.md`(인터넷망·하이브리드·폐쇄망 체크리스트) ·
> `SKILL_DIR/references/trends-cache.yaml`(버전·규제 시행일 캐시).
> 스크립트: `scripts/rank_stack.py`(가중 순위·역할별 추천·유사 코드베이스 표) · `scripts/probe_codebases.py`(★ 재실측·후보 추가) · `scripts/refresh-trends.sh`.
>
> 인자: `$ARGUMENTS` (Claude Code 치환 — 다른 도구에서는 사용자가 함께 적은 인자).

이 스킬은 추천 **로직과 근거**를 담는다. 구체적 데이터는 두 축으로 분리된다:
- **스택(무엇으로 만드나)**: `references/profiles/*.yaml`
- **업종/업태(어떤 도메인이라 무엇을 더 지키나)**: `references/domains/*.yaml`

둘은 **직교**한다. 추천은 항상 **프로파일 × 도메인** 으로 해석한다.
새 `*.yaml` 한 개를 추가하면 자동 반영된다(코드 수정 불필요).

## 0. 작업 순서 (always)

1. `references/profiles/` 와 `references/domains/` 의 YAML 목록을 읽는다 (Glob + Read). `_schema.md` 는 형식 참고.
2. 작업 디렉터리에 `PRD.md`(또는 `prd.md`, `docs/PRD.md`)가 있으면 읽어 요구사항·**업종**을 파악한다.
3. **업종(KSIC 대분류) 해석** — §1.5 매핑표로 도메인 오버레이를 고른다. PRD/사용자 입력의 업종
   키워드를 `domains/*.yaml` 의 `keywords`/`ksic_section` 과 매칭. 모르면 §1.5 표를 보여주고 1번 질문.
   업종 불명/순수 SW = `ict-saas`(J) 베이스라인.
4. **배포 형태 판정**(§1.6) — PRD·사용자 입력의 망분리·내부망·폐쇄망 신호, 없으면 업종 기본값(`domain_hints.mode`)을 쓰고 한 줄로 알린다.
5. **언어 순위·역할별 추천**(§1, §1.8) — `python3 "$SKILL_DIR/scripts/rank_stack.py" --domain <id> --mode <m> [--focus …] [--team …] [--ml]` 를 실행해 근거 점수·우선순위 가산·역할별 선택을 받는다. 이어서 §2 결정 매트릭스로 **프로파일**을 고른다(도메인 `recommended_profiles` 가점 포함).
6. **유사 코드베이스 조사**(§1.9) — 스크립트 표의 업종 저장소를 확인하고, PRD 의 서비스 유형에 더 가까운 오픈소스가 있으면 `gh search repos`/웹 검색으로 찾아 `python3 "$SKILL_DIR/scripts/probe_codebases.py" --add <owner/repo> --to <domain>` 로 **실측 후에만** 추가한다.
7. 부족한 정보는 **한 번에 묶어** 질문한다(언어 1순위·팀 보유 언어, FE/BE 범위, 팀 규모, **업종**, **배포 형태**, **prod DB**).
8. 추천 결과를 표로 제시한다(선택/대안/근거/수정 포인트) + **도메인 오버레이 요약** + **배포 형태 체크리스트**(`references/deployment-modes.md`). `--out` 이면 작업 디렉토리에 `STACK-RECOMMENDATION.md` 로 저장(`rank_stack.py --out` 결과 + 프로파일 표 + 오버레이).
9. 사용자가 확정하면 **scaffolding-services** 로 넘긴다(`<profile> --db <engine> [--extras ..] [--domain ..]`). 도메인 오버레이는 `COMPLIANCE.md` 로 출력.
10. 프론트엔드가 포함되면 **designing-ui-ux** §3 디자인 스택 델타를 한 행으로 덧붙인다.

## 1.5 업종(KSIC 대분류) → 도메인 오버레이 매핑

근거: `.doc` 의 KSIC·ISIC·NACE·NAICS 통합표(21 대분류). KSIC 를 canonical 로 사용.

| KSIC | 업태 | 도메인 오버레이 | NAICS |
|---|---|---|---|
| **K** | 금융·보험 | `finance` | 52 |
| **L** | 부동산 | `finance`(proptech 정산) 또는 `ict-saas` + PostGIS | 53 |
| **Q** | 보건·의료·사회복지 | `healthcare` (+연구 RAG 시 `bio-rag-research`) | 62 |
| **G** | 도소매 | `commerce` | 44-45/42 |
| **H** | 운수·창고 | `logistics` | 48-49 |
| **C** | 제조 | `manufacturing` | 31-33 |
| **O** | 공공행정·국방 | `govtech` | 92 |
| **P** | 교육 | `edtech` | 61 |
| **R** | 예술·스포츠·여가 | `media-gaming` | 71 |
| **J** | 정보통신 | `ict-saas` (**기본 베이스라인**) | 51 |
| **M** | 전문·과학·기술(R&D) | `bio-rag-research` 또는 `ict-saas` | 54 |
| **A** | 농림어업 | `agriculture` (스마트팜·푸드테크) | 11 |
| **F** | 건설 | `construction` (ConTech/BIM) | 23 |
| **I** | 숙박·음식 | `hospitality` (O2O 예약·주문) | 72 |
| **D**/**E** | 전기·가스 / 수도·환경 | `energy-utilities` (유틸리티·에너지, OT) | 22 |
| 그 외 (B,N,S,T,U) | — | `ict-saas` 베이스 + PRD 근거로 델타 | — |

규칙: 다른 업종도 SW 활동 자체는 J 로 이중분류되므로 **`ict-saas` 가 항상 베이스라인**이고,
업종 오버레이는 그 위에 규제·데이터등급·선호스택 **델타**를 얹는 방식으로 읽는다.
한 프로젝트가 복수 업종이면(예: 헬스+핀테크) 두 오버레이를 합집합으로 적용하되 더 강한 규제를 우선.

## 1. 우선순위 언어 — 근거 점수 + 표준 우선순위 (2026-12 개정)

언어는 6개 기준(1~5점)의 가중 합으로 비교하고, wise-Skills 표준 우선순위를 **별도 가산**으로 더한다(근거와 정책을 섞지 않고 표에 따로 보인다). 데이터·근거: `references/language-matrix.json`.

| 기준 | 뜻 | Rust | Go | TS(Node) | Python | Java |
|---|---|---:|---:|---:|---:|---:|
| 성능 | 처리량·지연·메모리 | 5 | 4 | 3 | 2 | 4 |
| 보안 | 메모리·타입 안전, 공급망 | 5 | 4 | 3 | 3 | 4 |
| 확장성 | 동시성·수평 확장·유지보수 | 5 | 5 | 3 | 2 | 4 |
| 바이브 코딩 | AI 에이전트 활용도 | 3 | 4 | 5 | 5 | 4 |
| 폐쇄망 | 반입·미러 용이성 | 5 | 5 | 2 | 2 | 3 |
| 국내 인력 | 채용·유지보수 | 2 | 3 | 5 | 5 | 5 |
| 우선순위 가산 | 표준 정책 | +0.35 | +0.35 | +0.35 | +0.10 | 0 |

- **1군 Rust·Go·Node(TypeScript)** — 신규 서비스 기본. TS 는 웹·API·BFF(프론트와 언어 공유, GitHub 최다 언어 → AI 학습 데이터 최대), Go 는 API·워커·인프라(단순·일관 → AI 출력 편차 작음, 단일 바이너리), Rust 는 코어·엣지(메모리 안전·최고 성능, 컴파일러가 AI 오류를 차단하나 반복이 느림).
- **2군 Python** — ML·데이터·RAG 역할 전용(생태계 독보적). 일반 API 는 1군 우선.
- **3군 Java/Kotlin·C#·C/C++** — 조건부: 공공 전자정부 표준프레임워크·금융 코어 incumbent(Java), MS·Unity 생태계(C#), 네이티브 모듈(C/C++). 팀 보유 언어면 `--team` 으로 가산(+0.25).
- **바이브 코딩 근거**: 소규모 과제 벤치(Claude Code, 15개 언어×20회)에서 Python·JS 가 가장 빠르고 Go 40/40·Rust 38/40(1.5배 시간), TS 는 타입 검사로 느리지만 40/40. 대규모 코드에선 타입·컴파일러 피드백이 에이전트 수정의 안전망이라 TS·Go 를 높게, Rust 는 "느리지만 컴파일되면 안전"으로 평가한다. 토큰 비용은 Python 대비 Rust 1.07~1.57×(arXiv 2607.22807).
- **인기도 근거**: TIOBE 2026-12 — Python #1(22.49%) · C #2 · Java #3 · C++ #4 · C# #5 · JavaScript #6 · **Rust #9(역대 최고)** · **Go #13** · TypeScript #42(JS 와 분리 집계라 과소). GitHub Octoverse — TypeScript 2025-08 이후 기여자 수 1위, Rust 성장률 최고(+162%).
- 가중치는 **배포 형태**(폐쇄망: 폐쇄망 +0.2·바이브 −0.1)와 **중점**(`--focus performance|security|scalability|vibe`, 업종 기본값 있음)에 따라 바뀐다. 역할별로 다시 보정한다(코어: 성능·확장 ↑ / API: 바이브·인력 ↑ / 엣지: 성능·폐쇄망 ↑).
- 동점이면 TypeScript → Go → Rust → Python → Java 순.

## 1.6 배포 형태 — 인터넷망 · 하이브리드 · 폐쇄망

`references/deployment-modes.md` 가 정본. 요약:

| 형태 | 언어 선택에 미치는 영향 | 업종 기본값 |
|---|---|---|
| 인터넷망 | 제약 없음 — 바이브 코딩·인력 비중 그대로 | commerce · ict-saas · edtech · media-gaming · hospitality |
| 하이브리드 | 내부 구간 서비스는 아웃바운드 없이 동작해야 함, 이미지 반입 2단 레지스트리 | finance · healthcare · logistics · agriculture · construction |
| 폐쇄망 | 단일 바이너리(Go·Rust) 가산, Node/Python 은 반입 번들·네이티브 의존 시험 추가, AI 코딩은 설치형 모델(vLLM·Ollama + Continue/Tabby) | govtech(N2SF C·S) · manufacturing(OT) · energy-utilities(제어망) |

폐쇄망 오브젝트 스토리지는 MinIO(2026 archived) 대신 SeaweedFS·RustFS·Ceph RGW. 형태가 PRD 에 없으면 업종 기본값을 쓰고 그 사실을 표에 적는다.

## 1.8 역할별(폴리글랏) 추천

한 서비스에 언어 하나를 강제하지 않는다. `rank_stack.py` 가 역할마다 후보 언어만 다시 비교한다.

| 역할 | 후보 | 기본 결과(인터넷·중점 없음) |
|---|---|---|
| 웹 프론트 | TypeScript 고정 | Next.js / react-spa |
| API·BFF | TS · Go · Rust · Java · Kotlin · C# · Python | Go 또는 TS(팀·SaaS) |
| 코어(결제·매칭·스트리밍) | Go · Rust · Java · C++ | Rust(대안 Go) |
| 워커·배치 | Go · Rust · Python · Java | Go/Rust |
| ML·데이터·RAG | Python 고정 | python-fastapi / bio-rag-research |
| 엣지·OT 게이트웨이 | Rust · C++ · Go | Rust |
| 모바일 | §1.10 | — |

역할이 2개 이상이면 `workspace` + 서브 repo 로 나누는 구성을 함께 제안한다(작은 팀은 언어 수를 2개 이하로 제한 권고).

## 1.9 유사 코드베이스 조사 (근거 보강)

1. `rank_stack.py --domain <id>` 의 ④ 표 — 업종별 대표 오픈소스(★·언어·라이선스·archived). 전체: `references/reference-codebases.json`(15개 분류 · 2026-12-09 실측, `platform`=업종 공통 빌딩블록, `airgap-toolchain`=폐쇄망 도구).
2. PRD 의 서비스 형태(예: "예약 O2O", "PG 연동 결제")로 `gh search repos "<키워드>" --sort stars --limit 10` 또는 웹 검색 → 상위 후보를 `probe_codebases.py --add <owner/repo> --to <domain> --what "<설명>"` 로 실측 추가(실존·★ 확인된 것만).
3. 해석 규칙: ★는 인지도 지표일 뿐 품질 보증이 아니다. **같은 문제를 푼 주요 코드베이스의 언어 분포**를 언어 순위의 보조 근거로 표에 적는다(예: 결제 오케스트레이션 hyperswitch=Rust, 원장 formance=Go, 커머스 medusa/vendure=TS). archived 는 신규 채택 금지, AGPL/GPL 은 SaaS·배포 시 소스 공개 의무를 경고한다.
4. 갱신: `probe_codebases.py --update`(전체 ★ 재실측, measured_at 갱신).

## 1.10 모바일 앱 결정 (kind: mobile)

PRD/요청이 **모바일 앱**(iOS/Android/앱/스토어/푸시/오프라인 등)이면 `kind: mobile` 프로파일을 후보로 본다.
서버 프로파일과 **직교**한다 — 앱은 모바일 프로파일, API 가 필요하면 서버 프로파일을 **추가로** 추천(아래 백엔드 결합).

후보(모두 `kind: mobile`):

| 프로파일 | 언어 | 타깃 | 고를 때 |
|---|---|---|---|
| `flutter-app` | Dart | iOS+Android | 단일 코드베이스 + 픽셀 단위 커스텀 UI, Dart 자산 |
| `react-native-app` | TS/JS (Expo) | iOS+Android | React/JS 팀 자산·웹 로직 공유, OTA 반복 |
| `ios-swiftui` | Swift | iOS | iOS 전용/우선, OS 최신 API·네이티브 성능, HIG |
| `android-compose` | Kotlin | Android | Android 전용/우선, 최신 API·네이티브 성능, Material You |

결정 순서:
1. **단일 플랫폼만?** iOS 전용 → `ios-swiftui`, Android 전용 → `android-compose`.
2. **iOS+Android 동시 + 네이티브 극한 아님?** → 크로스플랫폼.
   - 팀이 React/TS → `react-native-app`. 그 외/디자인 일관성 우선 → `flutter-app`(기본 권장).
3. **양 플랫폼 + OS 최신 API/성능 극한·시스템 통합(위젯/워치/AR/센서)** → 네이티브 2종 분리(`ios-swiftui` + `android-compose`).
4. 사용자 입력에 플랫폼·팀 언어가 없으면 **한 번에 질문**(타깃 플랫폼, 네이티브 vs 크로스, 팀 언어, 백엔드 필요 여부).

**백엔드 결합** (앱 단독이 기본):
- 앱만이면 모바일 프로파일 1개로 끝.
- API 가 필요하면 서버 프로파일(`python-fastapi`/`node-next-nest`/`go-gin`)을 **별도 추천**하고,
  모노레포로 묶을 때는 `extends:`(예: `react-native-app` + `node-next-nest` → `apps/mobile/`+`apps/api/`)를 안내.
- 모바일은 서버 DB·compose 가 **아니라** 온디바이스 저장(SwiftData/Room/Drift/expo-sqlite)
  + 페어링 API + **Fastlane→TestFlight/Play** 배포다. 추천 표는 이 축으로 출력(§8 모바일 표).

## 2. 결정 매트릭스 (점수화)

각 후보 프로파일에 대해 가산:
- PRD 키워드 매칭 (`when_to_use` 일치 +2 / 항목, `avoid_when` 일치 -3 / 항목)
- 사용자 1순위 언어 == profile.languages.primary → +3
- `rank_stack.py` 역할별 추천 언어(API·코어 역할) == profile.languages.primary → +3 (대안 언어 +1)
- FE 필요 && profile.layers.frontend != null → +1
- **업종 도메인 오버레이의 `recommended_profiles`** 에 들어있으면 가점:
  1순위 +4, 2순위 +3, 3순위 +2, 4순위 +1 (도메인이 선호하는 스택을 끌어올림)
- 도메인이 규제/연구/RAG → bio-rag-research +4
- 팀 규모: Small 은 monorepo·단순 프로파일 가점, Large 는 분리형(bio-rag-research, 멀티서비스) 가점

최고점 프로파일을 1순위로, 차순위를 대안으로 제시.
**업종 오버레이는 스택을 교체하지 않고 편향**한다 — 사용자가 다른 스택을 골라도 도메인의
규제·데이터등급·인프라·시험 델타(§8 도메인 요약)는 그대로 적용한다.

## 3. 패키지 매니저 선택 (원본 §4, 사용자 요구)

| 언어 | 1순위 | 대안 | 규칙 |
|---|---|---|---|
| Python | **uv** | pip | uv: 빠른 resolver + venv 통합. pyproject.toml + uv.lock. pip 은 제약 환경만 |
| Node | **pnpm** | npm | monorepo=pnpm workspaces. yarn/bun 승인제 |
| Go | go modules | — | go.mod/go.sum |
| Rust | cargo | — | Cargo workspace |

## 4. 모드 매트릭스 (local / prod) — wise-skills 표준

| 모드 | DB | compose | 이미지 스테이지 | 핵심 |
|---|---|---|---|---|
| local | **SQLite 기본** (`--local-db <db>` 예외: RLS·테넌트 격리 등 SQLite 로 검증 불가한 시험) | `docker-compose.yml` + `docker-compose.local.yml` + `.env.local` (+ `compose/db.yml`) | `dev` | 소스 바인드·핫리로드 |
| prod | **`--db`**: postgres(기본) · mysql · mariadb · sqlite | `docker-compose.yml` + `docker-compose.prod.yml` + `.env.prod` | `runtime` | RDBMS 컨테이너 + 헬스체크, 시크릿은 주입 |

prod DB 선택 규칙:
- 기본 **PostgreSQL** — 신규 서비스·JSON/전문검색·확장(pgvector/PostGIS/Timescale)이 필요하면 고정.
- **MySQL / MariaDB** — 기존 운영 자산·DBA 역량·레거시 연계가 MySQL 계열일 때. MariaDB 는 오픈소스 거버넌스 선호 시.
- **SQLite(prod)** — 단일 노드·저트래픽·임베디드 운영만. 동시 쓰기·수평 확장 요구가 있으면 비권장.
- 도메인 `stack_overrides.database` 가 특정 엔진(예: 원장=PostgreSQL)을 요구하면 그것을 우선하고 근거 표기.
- `bio-rag-research` 는 pgvector 때문에 PostgreSQL 고정.
- 추가 인프라(redis·kafka·rabbitmq·mongodb·memcached)는 `--extras` 로 제안(필요 근거가 PRD 에 있을 때만).

## 5. 실행 방식 — docker compose 전용

- 실행은 **항상 docker compose** — `make local-all` / `make prod-all` (Makefile 이 compose 파일·env 파일·프로젝트명을 고정).
- 호스트 프로세스 매니저(PM2·honcho·goreman·overmind·forever)는 **사용하지 않는다**. 여러 프로세스는 compose 서비스로 나눈다.
- 언어 툴체인은 호스트에 필요 없다(빌드·테스트도 dev 컨테이너). K8s/Helm 은 prod 확장 옵션으로만 언급.
- 모바일은 예외 — 앱은 시뮬레이터/에뮬레이터, API 는 별도 서버 프로파일(compose).

## 6. 레이어 표준 요약 (원본 §1~5)

- Frontend: Next.js(App Router) + React + TS + Tailwind, Vitest+Playwright, Storybook
- Backend: NestJS / FastAPI / Gin / Axum, ORM=Prisma/SQLAlchemy/GORM/SQLx
- DB: local=SQLite(기본, `--local-db` 예외), prod=PostgreSQL(기본)/MySQL/MariaDB/SQLite, 선택 Redis(`--extras`), 벡터=PGVector, 그래프=Neo4j
- 다중 repo: `workspace` 프로파일(통합관리 root — release.sh·배포 시험·DEPLOY-PROD-GUIDE) + 각 서브 repo `--workspace <ws>`. 웹 콘솔(SSR 불필요) = `react-spa`
- Ops: GitHub Actions(`make preflight` → `make test` → prod 이미지 빌드), Docker Compose(local/prod), (확장) K8s+Helm, SonarQube+Sentry
- App: Flutter/React Native + Fastlane + Firebase, 데스크톱=Tauri(Rust)

## 6.5 시험 표준 / Testing standard (필수 / required)

모든 프로파일은 **testing-implementation 스킬**의 시험 표준을 포함한다 / every profile includes the test-runner standard.
- 위치 / location: 프로젝트 루트 `test/`.
- 영역 / areas: `test/dev-env/`(표준 환경 검증 1회), `test/impl/<Nth>/`(구현마다, 차수 자동 증가).
- 사이클 / cycle: 시나리오 작성 → 시험 진행 → 오류 시 수정·재시험 → 시험결과 작성.
  scenario → run → fix & retest on failure → write result.
- 러너 / runner: profile.testing.framework (Vitest+Playwright / pytest / go test / cargo test / Ragas).
- 추천 표에 시험 러너를 한 행으로 포함 / include the test runner as a row in the recommendation table.

## 7. 최신 트렌드/규제 반영 (선택) — 캐시 우선 / cache-first

사용자가 "현재 트렌드/최신 버전" 또는 `--trends` 를 요구하면 **캐시를 먼저 읽고, stale 일 때만 WebSearch**:

1. **캐시 읽기** — `references/trends-cache.yaml` 의 `runtimes`/`frameworks`/`datastores`/`regulations`.
   `meta.last_updated + meta.ttl_days` 로 신선도 판정(또는 `SKILL_DIR/scripts/refresh-trends.sh` 실행 → FRESH/STALE).
2. **FRESH** 면 캐시 값을 그대로 사용(버전 핀·규제 시행일). `verify: true` 항목 중 사용자가 콕 집은 것만 선택 재확인.
3. **STALE**(TTL 초과) 거나 캐시에 없는 항목이면 WebSearch 로 확인:
   - 프레임워크 메이저 (Next.js, FastAPI, NestJS, Flutter, Expo SDK 등), 런타임 LTS (Node LTS, Python 안정).
   - **업종 규제 최신화** — 도메인 `korea_regulations` 의 `since`/시행일·`references` 재확인(전자금융감독규정·마이데이터·CSAP/N2SF·확률공개·PCI-DSS 등).
   - 변경분은 출처와 함께 `references/trends-cache.yaml`(+ 해당 `profiles`/`domains`)에 반영 제안하고, `SKILL_DIR/scripts/refresh-trends.sh --set-updated TODAY` 로 스탬프 안내.
표준 자체는 고정하되 **버전 핀·규제 시행일**만 트렌드에 맞춘다. 근거 출처를 함께 표기.

## 8. 출력 형식

추천은 항상 아래 표 + 도메인 요약으로 마무리:

| 항목 | 선택 | 대안 | 근거 / 수정 포인트 |
|---|---|---|---|
| 업종(KSIC) | `<도메인 id>` (KSIC <섹션>) | — | §1.5 매핑, 오버레이 근거 |
| 배포 형태 | 인터넷망 / 하이브리드 / 폐쇄망 | … | §1.6 — PRD 근거 또는 업종 기본값 |
| 언어(역할별) | 웹 TS · API Go · 코어 Rust … | … | `rank_stack.py` 점수(근거·가산 분리) |
| 유사 코드베이스 | `<owner/repo>` ★N (언어) … | … | §1.9 — 같은 문제를 푼 OSS 의 언어 분포 |
| 바이브 코딩 | 상용 에이전트 / 설치형 모델 | … | 배포 형태에 따라(§1.6) |
| 패키지매니저 | … | … | … |
| 프론트 | … | … | … |
| 백엔드 | … | … | … |
| DB(local / prod) | sqlite / postgres | mysql · mariadb · sqlite | §4 선택 규칙 + 도메인 `stack_overrides` |
| 추가 인프라 | (없음) | redis · kafka … | `--extras`, PRD 근거 있을 때만 |
| 실행방식 | docker compose (local/prod) | — | §5 — 호스트 프로세스 매니저 없음 |
| 시험러너 / test | … | … | test/dev-env + test/impl/<Nth> + 도메인 `testing_additions` |
| 프로파일 | `<id>` | `<id>` | … |

이어서 **도메인 오버레이 요약**(해당 업종 `domains/<id>.yaml` 기준):

> **업종**: `<title>` (KSIC `<section>` · ISIC/NACE/NAICS 병기)
> **한국 규제(1순위)**: `korea_regulations` 핵심 3~5개 (시행일 포함)
> **국제 기준**: `global_compliance`
> **데이터 등급**: `data_classes` (규제대상/민감 위주)
> **인프라 델타**: `infra_patterns` / `stack_overrides`
> **개발환경 특수**: `dev_env_special`
> **추가 시험**: `testing_additions`
> **출처**: `references`

그리고: "이 추천으로 스캐폴딩하려면 **scaffolding-services** `<profile-id> --db <engine>` 을 실행하세요
(Claude Code: `/wise-skills:scaffolding-services …`, 그 외 도구: `/scaffolding-services …`).
도메인 규제·데이터등급은 스캐폴딩 시 `COMPLIANCE.md` 로 생성됩니다."

### 모바일(`kind: mobile`) 출력 형식
모바일 프로파일을 추천할 때는 서버용 표 대신 아래 표를 쓴다(DB/compose 행 제외):

| 항목 | 선택 | 대안 | 근거 |
|---|---|---|---|
| 종류 | 모바일 앱(`kind: mobile`) | — | PRD 모바일 요구 |
| 타깃 플랫폼 | iOS+Android / iOS / Android | — | §1.10 결정 |
| 언어 | Dart / Swift / Kotlin / TS | … | 팀 자산·네이티브 여부 |
| 패키지/빌드 | pub / SwiftPM / Gradle / pnpm(Expo) | … | 프로파일 `package_managers` |
| UI | Flutter / SwiftUI / Compose / RN | … | `layers.frontend` |
| 온디바이스 저장 | Drift/SwiftData/Room/expo-sqlite | … | `database.local_store` |
| 빌드 플레이버 | local / prod → flavor+api_base+서명 | … | `environments`(모바일 의미) |
| 실행 | 시뮬레이터/에뮬레이터 (`run_methods`) | … | Xcode/Android Studio/flutter run |
| 배포 | Fastlane → TestFlight / Play | … | `ops.deploy` |
| 시험러너 | XCTest / JUnit+Espresso / flutter test / Jest+Detox | … | test/dev-env + test/impl/<Nth> |
| 백엔드(선택) | 별도 서버 프로파일 또는 `extends` | — | API 필요 시에만 |
| 프로파일 | `<mobile-id>` | `<id>` | — |

이어서: "API 가 필요하면 서버 프로파일도 함께 추천합니다(모노레포는 `extends`). 스캐폴딩:
**scaffolding-services** `<mobile-id>` — 컨테이너/compose 대신 Fastlane lane + local/prod 플레이버 설정을 생성합니다."

## 9. 인자 해석

- 언어/프로파일 힌트(node/python/go/rust/java/csharp/cpp/bio-rag) → 후보 가중치(+3).
- 모바일 힌트(mobile/ios/android/flutter/react-native, PRD 의 앱/스토어/푸시/오프라인) → §1.10.
- 업종 힌트(finance/healthcare/… 또는 KSIC 1글자) → §1.5 도메인 오버레이.
- `--db <engine>` → prod DB 고정(§4 규칙과 충돌하면 근거와 함께 경고만).
- `--trends` → §7 캐시 우선 확인.
- `--mode internet|hybrid|closed` → §1.6 배포 형태 고정(없으면 PRD 신호 → 업종 기본값).
- `--focus performance,security,scalability,vibe` → 가중치 중점(없으면 업종 기본값).
- `--team <언어 id,…>` → 팀 보유 언어 가산(+0.25, 전환 비용). `--ml` → ML 역할 추가.
- `--out` → 작업 디렉토리에 `STACK-RECOMMENDATION.md` 저장(다른 위치는 `--out <path>`).
- `custom` → `../scaffolding-services/references/custom-flow.md` 의 대화형 선택을 추천 단계에서 수행.

규칙: 추측 금지 — profiles · domains · language-matrix · reference-codebases 데이터와 PRD 근거만. 점수는 근거(`why`)와 함께 보고하고, 우선순위 가산은 근거 점수와 분리해 보인다. 트렌드/규제/★ 반영 시 출처·측정일 표기. 기본은 표 출력만, `--out` 일 때만 작업 디렉토리에 파일을 쓴다.
