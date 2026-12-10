---
name: backing-up-sessions
description: "에이전트 세션 히스토리 증분 백업 — Claude Code·Codex·Gemini CLI 의 로컬 세션(대화·도구 입출력·서브에이전트·메모리)을 --agent 로 골라 프로젝트별 MD + INDEX.md 로 보존 병합(삭제·compact·수정 후에도 기존 기록 유지), 누락 검사, Claude SessionEnd 자동 훅. 기본 출력은 작업 디렉토리의 session-history/. 구 wvs-report sess-bak. Use for '세션 히스토리 백업', '대화내용 백업', 'session history backup', 'export sessions'."
---

# backing-up-sessions — 세션 히스토리 증분 백업

Arguments: $ARGUMENTS
> 호스트가 `$ARGUMENTS` 를 치환하지 않으면 요청문에서 에이전트·출력 폴더를 읽는다.

`KIT` = 이 SKILL.md 옆 `scripts/`. Python 3.9+ 표준 라이브러리만 쓴다.

## 1. 실행
1. **`--agent` 를 반드시 명시** — 현재 호스트(`claude-code` · `codex` · `gemini-cli`) 또는 사용자가 지정한 대상. 미지원 호스트를 Claude 경로로 대체하지 않는다.
2. **출력 폴더(OUT)** — 기본은 **작업 디렉토리의 `session-history/`**. 사용자가 폴더를 지정하면 그 폴더. (스크립트를 인수 없이 직접 부르면 에이전트 설정 루트의 `session-history` 를 쓰지만, 이 스킬에서는 항상 OUT 을 넘긴다.)
3. 실행 후 JSON 결과의 `agent · source · out · projects · source_sessions · files_updated · missing · preserved_projects` 를 보고한다. `missing: 0` 이어야 완료다. 원본 세션 수가 0 이면 "빈 원본"이라고 말한다.

```bash
python3 -I "$KIT/export_history.py" "$PWD/session-history" --agent codex
python3 -I "$KIT/export_history.py" "$PWD/session-history" --agent claude-code
python3 -I "$KIT/export_history.py" ./backup --agent gemini-cli --src ./copied-gemini-tmp
python3 -I "$KIT/export_history.py" --list-agents                                   # 지원 포맷·경로 확인만
python3 -I "$KIT/export_history.py" "$PWD/session-history" --agent claude-code --install-hook   # 세션 종료 시 자동(Claude, POSIX)
```

| 인수 | 의미 |
|---|---|
| `[OUT]` | 출력 폴더 — 이 스킬의 기본값 `./session-history` |
| `--agent <name>` | `claude-code` · `codex` · `gemini-cli` (스크립트 기본 `auto`는 명확할 때만 판별) |
| `--src <dir>` | 원본 루트 재정의 |
| `--list-agents` | 지원 포맷·실제 경로·훅 지원 여부만 출력 |
| `--install-hook` / `--uninstall-hook` | Claude Code SessionEnd 훅 등록/제거(구 `wvs-report sess-bak` 훅도 교체) |

## 2. 규칙
- OUT 은 원본 세션 트리 밖에 둔다. 손상된 JSONL 은 건너뛰지 않고 중단하며 기존 백업은 바뀌지 않는다.
- 대화·도구 출력의 민감정보는 자동 제거하지 않는다 — OUT 을 공유·커밋하기 전에 사용자에게 알린다.
- 지원 포맷·보존 규칙·경계 조건 전문: `references/formats.md`.
- 토큰 사용량 집계는 `reporting-token-usage` 가 같은 원본을 읽어 별도로 한다(이 백업 폴더는 집계 원본이 아니다).
