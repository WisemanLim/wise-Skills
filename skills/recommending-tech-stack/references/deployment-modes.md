# 배포 형태 — 인터넷망 · 하이브리드 · 폐쇄망

추천 표에 **배포 형태** 행을 넣고, 아래 해당 절의 체크리스트를 `COMPLIANCE.md`/추천 결과에 붙인다.
도구 실측(★·라이선스·archived)은 `python3 scripts/probe_codebases.py --domain airgap-toolchain` (2026-12-09 기준 표는 `reference-codebases.json`).

## 0. 형태 판정

| 형태 | 정의 | 고르는 신호 | 대표 업종(기본값, `language-matrix.json` `domain_hints`) |
|---|---|---|---|
| **인터넷망** (`internet`) | 개발·빌드·운영이 모두 인터넷에 연결. 퍼블릭 클라우드·SaaS·외부 API 자유 사용 | B2C·SaaS, 규제 데이터 없음 또는 클라우드 허용 | commerce · ict-saas · edtech · media-gaming · hospitality |
| **하이브리드** (`hybrid`) | 인터넷 구간(고객 채널·개발)과 내부망 구간(원장·민감 데이터·제어)을 **망연계**로 분리 | "망분리", "내부망", "고객 앱은 외부", 금융 CDE, 병원 EMR | finance · healthcare · logistics · agriculture · construction |
| **폐쇄망** (`closed`) | 운영망(때로는 개발망까지)이 인터넷과 물리·논리적으로 단절. 반입은 승인된 매체·망연계 솔루션으로만 | 공공 업무망(N2SF C·S 등급), 국방, 공장 OT, 전력·가스 제어망 | govtech · manufacturing · energy-utilities |

국내 근거(시행일·세부 요건은 `--trends` 로 재확인):
- **국가망보안체계(N2SF)** — 업무 정보를 C(기밀)·S(민감)·O(공개)로 분류해 등급별 통제. C·S 는 업무망(폐쇄/하이브리드), O 는 인터넷·클라우드(CSAP) 허용. 2026 KISA 도입 지원사업 진행 중.
- **전자금융감독규정(2025-02-05 개정)** — 망분리 위험기반 예외. 비핵심·무(無)개인신용정보 워크로드는 클라우드/SaaS 조건부 허용 → 금융은 하이브리드가 기본.
- **보안적합성 검증·CC 인증(국가정보원)** — 공공 납품 보안 제품은 별도 인증 대상. 개발 표준이 아니라 납품 요건으로 PRD 에 기록.
- **스마트공장·OT** — 퍼듀(Purdue) 모델 L0~L3 폐쇄, IT-OT 경계 DMZ.

## 1. 언어별 아티팩트 반입 전략 (폐쇄망·하이브리드 내부 구간)

| 언어 | 산출물 | 의존성 반입 | 난이도 | 메모 |
|---|---|---|---|---|
| **Go** | 정적 단일 바이너리 + distroless 이미지 | `go mod vendor` 또는 Athens(GOPROXY) 미러, `GOFLAGS=-mod=vendor`, `GONOSUMDB`/`GOFLAGS` 내부 설정 | 낮음 | 이미지 1개로 반입 끝 |
| **Rust** | 정적 바이너리(musl) | `cargo vendor` → `.cargo/config.toml` source replacement | 낮음 | panamax 미러는 유지보수 느림(2024-06 이후 push 없음) — vendor 우선 |
| **TypeScript/Node** | 번들(esbuild/`next build` standalone) + node 런타임 이미지 | Verdaccio 미러 또는 `pnpm fetch` 오프라인 스토어 반입, lockfile 고정 | 중간~높음 | 네이티브 애드온(sharp, bcrypt 등)은 대상 OS/아키텍처로 미리 빌드 |
| **Python** | wheel 묶음 + 이미지 | `pip download -r requirements.txt --platform …` 또는 devpi/pypiserver, uv `--offline` | 높음 | CUDA·과학 패키지는 플랫폼별 wheel, 모델 가중치는 별도 반입 |
| **Java/Kotlin** | fat jar / jlink 런타임 | Nexus(Maven·Gradle 프록시) 미러, Gradle offline | 중간 | 전자정부 표준프레임워크는 내부 저장소 제공본 사용 |
| **C#** | self-contained publish | NuGet 로컬 피드 | 중간 | |
| **C/C++** | 정적 링크 바이너리 | vcpkg/conan 바이너리 캐시 벤더링 | 중간 | |

## 2. 형태별 체크리스트

### 2.1 인터넷망
- [ ] 퍼블릭 레지스트리 사용 시에도 lockfile 고정 + SCA(Trivy/Dependabot) + SBOM(syft) 생성
- [ ] 클라우드 관리형 DB·오브젝트 스토리지 사용 가능 — 이식성 필요 시 S3 호환 API 로 추상화
- [ ] AI 코딩 보조(Claude Code·Codex·Copilot 등) 제약 없음 — 비밀정보·고객 데이터는 프롬프트에 넣지 않는 규칙만

### 2.2 하이브리드
- [ ] **구간 정의**: 인터넷 구간(고객 앱·BFF·CDN) / 내부 구간(원장·민감 데이터·관리자) / 망연계 구간(단방향 전송·파일 교환)
- [ ] 내부 구간 서비스는 **아웃바운드 인터넷 없이** 동작 — 외부 API·라이선스 서버·텔레메트리 의존 제거(빌드 시 `--no-telemetry`·`NEXT_TELEMETRY_DISABLED=1` 등)
- [ ] 레지스트리 2단: 인터넷 구간에서 스캔·서명(cosign) 후 내부 Harbor 로 **복제 또는 반입**
- [ ] 동일 이미지 다이제스트를 두 구간에 배포(빌드는 한 번) — 구간별 설정은 env/secret 으로만
- [ ] 데이터 등급별 저장 위치 표(`data_classes` → 구간) 를 COMPLIANCE.md 에 기록
- [ ] AI 코딩: 인터넷 구간(개발망)에서는 상용 에이전트, 내부 구간 코드·데이터는 반출 금지 → 내부 작업은 설치형 모델(아래 2.3)

### 2.3 폐쇄망
- [ ] **반입 번들 표준**: `release/bundle-<ver>/` = 이미지 tar(`docker save`) + SBOM(CycloneDX) + 서명 + 체크섬 + 취약점 리포트(Trivy 오프라인 DB) + 설치 스크립트 — `scaffolding-services` 의 `release.sh build` 산출물(멀티아키 tar.gz + sha256)을 기본으로 확장
- [ ] **내부 개발 인프라**: Gitea(Git + Actions 호환) 또는 GitLab CE · Woodpecker CI · Harbor(이미지) · Nexus 또는 언어별 미러(Verdaccio·devpi·Athens) · Trivy DB 오프라인 갱신
- [ ] **오브젝트 스토리지**: MinIO 는 2026-04 이후 **archived** — 신규는 SeaweedFS(★36k, Apache-2.0) · RustFS(★37k, Apache-2.0) · Ceph RGW 중 선택
- [ ] **시간·인증서**: 내부 NTP, 사설 CA(인증서 갱신 자동화), 외부 OCSP/CRL 의존 제거
- [ ] **AI 코딩(바이브 코딩) 폐쇄망 운용**: 상용 클라우드 에이전트는 사용 불가 → (a) 설치형 모델 서버 vLLM(GPU) / Ollama·llama.cpp(소형) + IDE 연결 Continue·Tabby, 또는 (b) 인터넷 개발망에서 개발하고 산출물만 반입. 폐쇄망 가중치에서 `vibe_coding` 을 낮추고 `airgap` 을 높인 이유
- [ ] 업데이트 주기·반입 승인 절차(누가, 어떤 매체로, 어떤 검사)를 운영 문서에 명시
- [ ] 단일 바이너리 언어(Go·Rust)를 우선 — Node/Python 은 반입 번들·네이티브 의존 점검 시험을 `testing_additions` 에 추가

## 3. 스캐폴딩 연계

| 형태 | `scaffolding-services` 에 넘길 것 | 생성/추가 문서 |
|---|---|---|
| internet | 기본 | — |
| hybrid | `--workspace`(구간별 서비스 분리) + 구간 표 | COMPLIANCE.md 구간·데이터 등급 표, DEPLOY-PROD-GUIDE 의 망연계 절 |
| closed | 위 + 오프라인 반입 번들 요구 | DEPLOY-PROD-GUIDE 의 반입 번들·내부 미러 절, test 에 "인터넷 차단 상태 기동" 시험 |

폐쇄망 기동 시험 예: 네트워크 없는 compose(`networks: { default: { internal: true } }`)에서 `make prod-all` → 헬스체크 PASS.
