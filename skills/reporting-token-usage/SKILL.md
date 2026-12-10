---
name: reporting-token-usage
description: "작업 디렉토리 기준 토큰 사용량 보고서(TOKEN-REPORT.md) — 현재 세션뿐 아니라 이 디렉토리에서 진행된 모든 Claude Code·Codex·Gemini CLI 세션(서브에이전트 포함)의 모델 응답 usage 를 중복 없이 모아, 도구·모델·모듈(컴포넌트·라이브러리·서브 프로젝트)·기능/화면·작업 유형(기존 모듈 분석·기능 전환·오류 수정·신규 개발·UI·시험·문서·배포…)·작업 단계·일·세션·요청별로 상세 분류한다. 코드 구조를 분석해 분류 규칙(rules.json)을 만들어 정확도를 높인다. Use for '토큰 사용량', '토큰 리포트', 'TOKEN-REPORT', 'token usage by module', '작업별 사용량 정리'."
---

# reporting-token-usage — 작업 디렉토리 토큰 사용 보고서

Arguments: $ARGUMENTS
> 호스트가 `$ARGUMENTS` 를 치환하지 않으면 요청문에서 기간·출력 폴더·과거 경로를 읽는다.

`KIT` = 이 SKILL.md 옆 `scripts/`. Python 3.9+ 표준 라이브러리만 쓰며 원본 로그를 **읽기만** 한다.

## 1. 인수
| 인수 | 기본값 | 의미 |
|---|---|---|
| `--root <dir>` | 작업 디렉토리 | 측정 대상. cwd 가 이 경로 이하인 세션만 집계 |
| `--out <dir>` | 작업 디렉토리 | 보고서 위치 (`TOKEN-REPORT.md`, `--json` 시 `TOKEN-REPORT.json`) |
| `--alias <old>` | — | 폴더를 옮기기 전 경로(여러 번) — 같은 작업으로 합산 |
| `--since` · `--until` | 전체 | `YYYY-MM-DD` (일자 기준 `--tz-hours`, 기본 +9 KST) |
| `--current-session <id>` | — | 현재 세션 표시·요약 한 줄 (Claude Code: 세션 JSONL 파일명) |
| `--rules <json>` | — | 분류 규칙(아래 3) |
| `--name` · `--top` · `--no-prompts` | `TOKEN-REPORT` · 40 · off | 파일명 · 상위 N · 요청 요약 생략 |

## 2. 절차
1. **1차 실행** — 기본 규칙으로 바로 만든다.
   ```bash
   python3 "$KIT/token_report.py" --json [--current-session <id>]
   ```
   출력 JSON 의 `conservation` 이 `PASS`(모든 분류 합계 = 총계)여야 한다. 기록이 없으면 원본 위치·파일 수를 보고하고 멈춘다.
2. **코드 구조 분석 → 분류 규칙 작성** — 작업 디렉토리의 모듈 경계를 직접 확인한다(워크스페이스 매니페스트 `package.json` workspaces·`pnpm-workspace.yaml`·`settings.gradle`·`go.work`·`Cargo.toml [workspace]`·`pyproject`, 하위 `.git`, `apps/ packages/ services/ libs/` 등). 1차 보고서의 `(모듈 전체)`·`(경로 미관측)`·`기타·분류 미확인`·과도하게 큰 기능 행을 보고 `rules.json` 을 쓴다:
   ```json
   {"modules": [
      {"match": "^Worktro-AgentOG/apps/web/(src/)?(app|pages)/([^/]+)", "module": "Worktro-AgentOG", "feature": "web 화면"},
      {"match": "^Worktro-AgentOG/packages/([^/]+)", "module": "Worktro-AgentOG", "feature": "공용 라이브러리"}],
    "work_types": [
      {"match": "이관|Legacy|기존 화면을 .* 로", "type": "기능 전환·이관"}]}
   ```
   - `match` = 대상 경로 기준 **상대 경로** 정규식(위에서부터 첫 일치). 화면(라우트·페이지·Activity·ViewController)은 화면 단위 feature 로 나눈다.
   - `work_types` 는 요청문 정규식 → 유형. 기본 유형: 기존 모듈 분석 · 기능 전환·이관 · 오류 수정·안정화 · UI·화면 · 시험·검증 · 빌드·배포·환경 · 문서·보고서 · 리뷰·품질 · 조사·설계·계획 · 신규 개발 · 토큰 측정·보고.
   - 규칙 파일은 보고서 옆 `TOKEN-REPORT.rules.json` 으로 저장해 다음 측정에 재사용한다.
3. **2차 실행** — `--rules TOKEN-REPORT.rules.json` 로 다시 만든다. `기타·분류 미확인`·`(경로 미관측)` 비중을 1차와 비교해 보고한다.
4. **보고** — 경로, 총 토큰, 도구별 비중, 상위 모듈 3개·작업 유형 3개, 현재 세션 사용량, 분류 한계 1줄.

## 3. 보고서 구성 (`TOKEN-REPORT.md`)
1 요약 · 2 수집 범위와 방법(원본·중복 제거·귀속 규칙·합계 검증) · 3 도구별 · 4 모델별(+모델×모듈) · 5 모듈별(+도구×모듈) · 6 모듈×기능/화면(모듈마다 기능×작업 유형) · 7 작업 유형별(+모듈×유형, 작업 단계, 유형×단계, 메인/하위 에이전트) · 8 일별(+일×도구, 일×모듈) · 9 세션별(현재 세션 ▶) · 10 요청 단위 상위 N · 11 평균 지표 · 12 한계.
열: 호출 · 입력 합계 · 캐시 읽기 · 캐시 쓰기 · 비캐시 입력 · 출력 · 추론 · 합계 · 비중.

## 4. 규칙
- 원본: Claude Code `~/.claude/projects`(서브에이전트 포함) · Codex `~/.codex/sessions`·`archived_sessions` · Gemini CLI `~/.gemini/tmp/<sha256(root)>`. 세션 백업본(`session-history`)은 중복이므로 읽지 않는다.
- 귀속은 추정이다 — 보고서에 "규칙 추정값"임을 남기고, 금액 환산은 요청이 있을 때만 별도 단가표와 함께 한다.
- 대화 원문은 싣지 않는다(요청 앞 80자만 작업 항목 이름). 외부 공유용이면 `--no-prompts`.
